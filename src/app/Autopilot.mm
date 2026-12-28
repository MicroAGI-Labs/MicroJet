// The pilot's side of the autopilot: requests from the keys, the cockpit and the on-screen panel, the thrust levers that go with them, and what is said about the result.
#include "Sim.h"
#include <cmath>
static std::string fmq(const char*f,double v){char q[96];snprintf(q,sizeof q,f,v);return q;}
// speed the autothrust works towards, as text
static std::string speedText(PropertyBus&b){const bool m=b.get("ap/spd-managed")>.5;if(!m&&b.get("ap/spd-is-mach")>.5)return fmq("Mach %.2f",b.get("ap/target-mach"));return fmq("%.0f knots",m?b.get("ap/speed-target-kt"):b.get("ap/target-spd-kt"));}
static std::string altText(PropertyBus&b){return fmq("%.0f ft",b.get("ap/target-alt-ft"));}
static std::string hdgText(PropertyBus&b){return fmq("%03.0f°",b.get("ap/target-hdg-deg"));}
// set a target and take it at once: what turning and pulling the knob does
void Sim::apSelect(int w,double v){auto&b=bus;auto rng=[&](double lo,double hi){v=std::max(lo,std::min(hi,v));};
  switch(w){case 0:if(b.get("ap/spd-is-mach")>.5){rng(.40,.95);b.set("ap/target-mach",std::round(v*100)/100);break;}rng(100,399);b.set("ap/target-spd-kt",std::round(v));if(b.get("ap/spd-managed")>.5)b.set("ap/cmd/spd-pull",1);break;
    case 1:v=fmod(std::round(v)+720,360);b.set("ap/target-hdg-deg",v);if(b.str("ap/fma/lat")!="HDG"&&b.str("ap/fma/lat")!="TRACK")b.set("ap/cmd/hdg-pull",1);break;
    case 2:rng(100,43000);b.set("ap/target-alt-ft",std::round(v/100)*100);break;
    case 3:rng(-6000,6000);v=std::round(v/100)*100;if(b.get("ap/trk-fpa")>.5)b.set("ap/trk-fpa",0);b.set("ap/target-vs-fpm",v);if(b.str("ap/fma/vert").rfind("V/S",0)!=0)b.set("ap/cmd/vs-pull",1);break;}}
// the pilot takes over from the co-pilot: with the stick, the levers, the autopilot buttons or its panel
void Sim::yourControls(){if(cp.phase)setCopilot(false,bus.get("ap/ap1")+bus.get("ap/ap2")>.5?"You have control. The autopilot is still on":"You have control");}
// a hand on the thrust levers: the co-pilot leaves them alone; levers held at idle end the full thrust of the stall protection
void Sim::leverHand(bool pull){auto&b=bus;yourControls();leverTo=-1;const auto&t=b.str("ap/fma/thrust");if(pull&&b.get("controls/tla-1")<=.02&&(t=="A.FLOOR"||t=="TOGA LK"))b.set("ap/cmd/athr-disconnect",1);}
// autopilot 1 or autothrust on and off, with everything that has to be right for it
void Sim::apSwitch(int w){auto&b=bus;yourControls();const bool wow=b.get("gear/left/wow")>.5||b.get("gear/right/wow")>.5;
  if(w==0){const bool on=b.get("ap/ap1")+b.get("ap/ap2")>.5;b.set(on?"ap/cmd/disconnect":"ap/cmd/ap1",1);apT=.3;apSay=on?0:1;if(!on&&easy.on&&!wow&&b.get("ap/athr")<.5)b.set("ap/cmd/athr",1);}
  else{const bool on=b.get("ap/athr")>.5;if(!on){b.set("ap/cmd/athr",1);apT=.3;apSay=2;}else if(wow||b.get("ap/athr-active")<.5)b.set("ap/cmd/athr-disconnect",1);else{/*as with the button on the levers: they are put where the thrust is now, so that nothing jumps*/const double m=b.get("ap/lever-match");b.set("ap/cmd/athr-disconnect",1);leverTo=-1;setLevers(b,m);}}}
void Sim::apUpdate(double dt){auto&b=bus;auto g=[&](const char*p){return b.get(p);};if(dt<=0||!ready)return;const bool wow=g("gear/left/wow")>.5||g("gear/right/wow")>.5,mine=!cp.phase;const double tla=g("controls/tla-1");
  // autothrust asked for in the air: it only works with the levers in the climb detent, so they go there (above the thrust reduction height; at take-off they stay where they are)
  if(!H.bo&&g("ap/cmd/athr")>.5&&g("ap/athr")<.5&&!wow&&mine&&tla>-.01){const bool high=g("pos/ra-ft")>1000||tla<.6;if(high&&std::fabs(tla-.70)>.01){leverTo=.70;if(tla<.05)setLevers(b,.05);}}
  if(leverTo>=0){const double n=tla<leverTo?std::min(leverTo,tla+dt*.9):std::max(leverTo,tla-dt*.9);setLevers(b,n);if(n==leverTo){leverTo=-1;b.setStr("ui/click-type","lever-detent");b.set("ui/click-seq",g("ui/click-seq")+1);}}
  if(H.bo){/*with an easy flight or a co-pilot the other pilot trims, sets the tanks and quiets the warnings; the setting can change who trims, on every device alike*/const bool help=easy.on||cp.phase;b.set("ap/assist",help);}/*the same on the A330 and A340 after an engine failure: the feet of the other pilot hold the rudder (their settings do not show who trims)*/b.set("fbw/trim-help",cp.phase||trim==1||(easy.on&&(trim==0||!H.bo)));
  // keyboard-only flying: the levers follow by themselves
  const bool at=g("ap/athr")>.5;if(easy.on&&atWas&&!at&&g("ap/athr-inhibit")<.5)b.set("ap/athr-inhibit",2);atWas=at;/*switched off by hand: full thrust does not bring it back, only the pilot does*/
  /*a message from the controllers rings every 15 s until somebody answers it: with a second pilot flying or helping, that pilot does*/
  msgT=g("atc/msg-pending")>.5&&(easy.on||cp.phase)?msgT+dt:0;if(msgT>8){b.set("atc/ack",1);msgT=0;}
  if(easy.on&&at&&leverTo<0&&!wow&&g("pos/ra-ft")>100&&b.str("ap/fma/msg")=="LVR CLB")leverTo=.70;
  /*landing by hand with autothrust: a Boeing closes its levers itself, on an Airbus the pilot has to do it at the call RETARD. In an easy flight the other pilot does*/
  if(easy.on&&mine&&!H.bo&&!wow&&g("ap/athr-active")>.5&&g("ap/ap1")+g("ap/ap2")<.5&&g("pos/ra-ft")<20&&g("vel/vs-fpm")<0&&g("controls/gear")>.5&&tla>.02&&tla<.75&&leverTo<0){leverTo=0;say("RETARD: levers to idle",3);}
  // the other pilot silences the warning of an autopilot that went off by itself (with X, the button on the stick, or MASTER WARN it is quiet at once)
  if(g("ap/off-warn")>1.5&&g("ap/off-time")>(easy.on||cp.phase?3:8))b.set("ap/off-ack",1);
  {/*why there is suddenly full thrust, and how to end it*/const bool fl=b.str("ap/fma/thrust")=="A.FLOOR";if(fl&&!floorWas&&mine)say(c.budget.tablet?"Too slow: the aircraft gives full thrust by itself. Touch the thrust lever to take over":"Too slow: the aircraft gives full thrust by itself. Levers to idle ( S ) take over",7);floorWas=fl;}
  // what has changed, in words
  const int ap=(int)(g("ap/ap1")+g("ap/ap2")+.5),sm=g("ap/spd-managed")>.5;const std::string la=b.str("ap/fma/lat"),ve=b.str("ap/fma/vert"),th=b.str("ap/fma/thrust");const bool ca=g("ap/appr-armed")>.5;
  if(apFresh){apFresh=false;pAp=ap;pAt=at;pSm=sm;pCa=ca;pLa=la;pVe=ve;return;}if(!mine){pAp=ap;pAt=at;pSm=sm;pCa=ca;pLa=la;pVe=ve;apT=0;return;}
  auto kind=[](const std::string&v){return v.rfind("V/S",0)==0?std::string("V/S"):v;};
  const std::string AT=H.bo?"Autothrottle":"Autothrust";
  if(apT>0&&(apT-=dt)<=0){
    if(apSay==0)say(ap?"The autopilot stays on":"Autopilot off: you fly",3);
    else if(apSay==1){if(!ap)say(wow?"The autopilot works after take-off":std::fabs(g("att/roll-deg"))>44?"Autopilot: level the wings first":b.str("fbw/law")=="DIRECT"?"Autopilot not available in direct law":g("fbw/high-aoa-prot")>.5?"Autopilot: lower the nose first":"Autopilot not available yet: climb above 100 ft",4);
      else say("Autopilot on: "+(la=="NAV"?std::string("flight plan"):la.rfind("LOC",0)==0?std::string("localizer"):"heading "+hdgText(b))+", "+(kind(ve)=="V/S"?fmq("%+.0f ft/min to ",g("ap/target-vs-fpm"))+altText(b):ve.rfind("ALT",0)==0?"holds the altitude":ve.rfind("G/S",0)==0?"glide slope":altText(b))+(at?", "+speedText(b):""),5);}
    else if(H.bo)say(!at?(g("controls/at-arm")>.5?"Autothrottle armed":"Autothrottle not ready"):"Autothrottle on: "+speedText(b),4);
    else say(!at?wow?"Autothrust arms itself with take-off thrust (T)":g("fail/athr")>.5||g("sys/eng/n1-mode")>.5?"Autothrust not available":"Autothrust: engines or guidance computers not ready":g("ap/athr-active")>.5?"Autothrust on: holds "+speedText(b)+(sm?" (managed)":""):"Autothrust armed: it takes over with the levers at climb ( S )",4);
    pAp=ap;pAt=at;pSm=sm;}
  else if(apT<=0){
    if(pAp&&!ap)say("Autopilot off: you fly",4);else if(pAt&&!at&&!wow)say(AT+" off: you have the thrust",4);
    else if(!wow&&pSm!=sm)say(sm?(H.bo?"Speed from the flight computer: ":"Managed speed: ")+speedText(b):"Selected speed: "+speedText(b)+(at?"":". "+AT+" is off ( N )"),3);
    else if(!wow&&pLa!=la&&(la=="HDG"||la=="TRACK"))say("Heading "+hdgText(b),3);else if(!wow&&pLa!=la&&la=="NAV")say("Following the flight plan",3);
    else if(!wow&&kind(pVe)!=kind(ve)&&(ve=="OP CLB"||ve=="CLB"))say("Climbing to "+altText(b),3);else if(!wow&&kind(pVe)!=kind(ve)&&(ve=="OP DES"||ve=="DES"))say("Descending to "+altText(b),3);
    else if(!wow&&kind(pVe)!=kind(ve)&&kind(ve)=="V/S")say(fmq("Vertical speed %+.0f ft/min",g("ap/target-vs-fpm")),3);
    else if(pCa!=ca)say(ca?(b.str("nav/ils/airport").empty()?std::string("Approach armed"):"Approach armed: "+b.str("nav/ils/airport")+" "+b.str("nav/ils/runway")):"Approach mode off",3);
    pAp=ap;pAt=at;pSm=sm;}
  pCa=ca;pLa=la;pVe=ve;
  // armed but not working: the levers are not where it needs them
  if(at&&!easy.on&&!wow&&b.str("ap/fma/msg")=="LVR CLB"){if((clbT+=dt)>12){clbT=-20;say(tla>.72?"Levers back to climb ( S ): then autothrust holds the speed":"Levers forward to climb ( W ): autothrust is limited",4);}}else clbT=8;
}
