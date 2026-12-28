#include "Sim.h"
/* Fast forward: 1, 2, 10 or 100 times. Nothing is left out or made simpler: the same physics, co-pilot, weather and recorder run in the same small steps, only more of them for every picture
   (Sim::step, in slices of a tenth of a second). After every slice somebody looks whether anything happened that a pilot has to see to; then time runs normally again at once, with a sound of its own
   (sim/time-back-seq, tools/audio/time_back.py) and the reason on the screen. */
static constexpr double NM_DEST=18;
bool Sim::tooFast()const{return timeScale>2&&bus.get("pos/ra-ft")>1500;}
/* what is on all the time: with one of these time does not run faster than k; "" = nothing */
std::string Sim::whyNormal(double k)const{auto g=[&](const char*p){return bus.get(p);};const bool wow=g("gear/left/wow")>.5||g("gear/right/wow")>.5,ap=g("ap/ap1")+g("ap/ap2")>.5;const double ra=g("pos/ra-ft"),vs=g("vel/vs-fpm");
  if(lost())return "the aircraft is lost";
  if(!wow){if(g("warn/stall")>.5||g("warn/shaker")>.5||g("warn/alpha-floor")>.5)return "stall warning";if(g("fbw/high-aoa-prot")>.5||g("warn/airspeed-low")>.5)return "too slow";
    if(g("warn/overspeed")>.5||g("warn/clacker")>.5||g("fbw/high-speed-prot")>.5)return "overspeed";
    if(g("warn/windshear")>.5||g("warn/ws-ahead")>.5)return "windshear";if(g("warn/pull-up")>.5||g("warn/terrain")>.5||g("warn/too-low-terrain")>.5||g("warn/sink-rate")>.5)return "ground warning";
    if(g("warn/glideslope")>.5)return "below the glide path";if(!cp.phase&&(g("warn/gear-not-down")>.5||g("warn/gear-horn")>.5))return "the landing gear is not down";if(g("warn/bank-angle")>.5||fabs(g("att/roll-deg"))>45)return "steep bank";
    if(g("att/pitch-deg")>25||g("att/pitch-deg")<-12)return "unusual attitude";if(g("acc/nz")>1.8||g("acc/nz")<.3)return ap||cp.phase?"severe turbulence":"high load";
    if(ra<1500&&vs<-200)return "the landing";}
  else if(g("warn/config")>.5||g("warn/to-horn")>.5)return "not set for take-off";
  if(g("warn/fire")>.5||g("warn/bell")>.5)return "fire warning";if(g("tcas/ta")>.5)return "traffic close by";
  if(k>1&&k<=2)return "";if(k>2&&!cp.phase){if(!wow&&!ap)return "switch on the autopilot or the co-pilot first";if(wow&&g("vel/gs-kt")>1)return "the aircraft is rolling";}return "";}
/* what has changed since a moment ago */
std::string Sim::whatHappened(){auto g=[&](const char*p){return bus.get(p);};auto&f=fast;Fast n;const int en=std::max(1,(int)g("cfg/engines"));for(int i=1;i<=en;i++)n.eng+=g(("eng/"+std::to_string(i)+"/running").c_str())>.5;
  n.ap=g("ap/ap1")+g("ap/ap2")>.5;n.at=g("ap/athr-active")>.5;n.cp=cp.phase!=0;{const bool raw=g("warn/master-warn")>.5;/*the co-pilot switches the autopilot off for the landing or the roll-out: its warning is no news*/n.off=f.on&&n.cp&&f.ap&&!n.ap?simTime:f.off;n.cpOff=n.cp&&(simTime-n.off<3||(f.cpOff&&raw));n.warn=raw&&!n.cpOff&&!(n.cp&&g("warn/gear-not-down")>.5);}/*the co-pilot puts the gear down in good time*/if(g("pos/ra-ft")>400&&g("vel/ias-kt")<g("spd/vls")-5)n.slow=f.slow>=0?f.slow:simTime;/*a moment below the lowest speed while flaps come in is nothing*/n.caut=g("warn/master-caut")>.5;n.dmg=g("dmg/log-seq");n.tod=todSaid;n.law=bus.str("fbw/law");n.dest=g("nav/dist-to-dest-nm");n.alert=g("warn/alt-alert")>.5;
  const std::string lat=bus.str("ap/fma/lat");n.loc=lat.rfind("LOC",0)==0||lat.find("VOR/LOC")!=std::string::npos||lat.rfind("LAND",0)==0;double z;n.land=!ren||ren->terrain.hq.sample(g("pos/world-x"),g("pos/world-y"),z,nullptr,nullptr,7);n.on=true;
  /*a second fault while the caution lamp is still lit (the 727 flies with one): any line that was not there before*/bool more=false;if(!f.on)ambSeen.clear();if(!f.on||(n.caut&&navN%12==0))for(int i=0;i<20;i++){const std::string l=bus.str("ecam/line/"+std::to_string(i));if(l.rfind("AMBER|",0)==0&&l.find("SPEEDBRAKE")==std::string::npos/*pulled by the co-pilot himself*/&&std::find(ambSeen.begin(),ambSeen.end(),l)==ambSeen.end()){ambSeen.push_back(l);more=f.caut;}}
  std::string w;const bool air=g("gear/left/wow")<.5&&g("gear/right/wow")<.5;
  if(f.on){if(n.dmg>f.dmg){/*the last line of the report says what*/std::string r=bus.str("dmg/report");while(!r.empty()&&r.back()=='\n')r.pop_back();if(const auto i=r.rfind('\n');i!=std::string::npos)r=r.substr(i+1);if(const auto q=r.find("  ");q!=std::string::npos&&q<8)r=r.substr(q+2);/*without the time*/w=r.empty()||r.size()>70?"something broke":r;}else if(n.eng<f.eng&&air)w="an engine has stopped";else if(f.cp&&!n.cp)w="the co-pilot has let go";else if(f.ap&&!n.ap&&!n.cp)w="autopilot off";else if(n.slow>=0&&simTime-n.slow>5&&air)w="too slow";else if(n.law!=f.law&&air&&!f.law.empty())w="flight controls: "+n.law+" law";
    else if(n.warn&&!f.warn)w="master warning";else if((n.caut&&!f.caut)||more)w="master caution";else if(f.at&&!n.at&&air&&!n.cp)w="autothrust off";else if(f.land&&!n.land)w="the landscape ends here";else if(n.alert&&!f.alert&&!n.cp)w="off the selected altitude";
    else if(!n.cp&&air&&timeScale>2){/*the pilot has something to do now*/if(n.tod>f.tod&&n.tod==1)w="time to descend";else if(n.loc&&!f.loc)w="on the localizer: flaps and gear";else if(n.dest>0&&n.dest<=NM_DEST&&f.dest>NM_DEST)w=std::to_string((int)NM_DEST)+" NM to go: prepare the approach";}}
  f=n;return w;}
/* called after every slice: "" = go on */
std::string Sim::timeWatch(){const std::string a=whyNormal(1),b=whatHappened();return !a.empty()?a:!b.empty()?b:whyNormal(timeScale);}
void Sim::setTime(double k){k=k<1.5?1:k<5?2:k<50?10:100;fast=Fast{};if(k>1){const std::string w=whyNormal(k);if(!w.empty()){if(timeScale>k)timeScale=1;say(k>2&&whyNormal(2).empty()?std::to_string((int)k)+"× not now: "+w:"Not faster now: "+w,4);return;}whatHappened();}
  if(k!=timeScale)say(k>1?"Time runs "+std::to_string((int)k)+" times faster":"Normal time",2);timeScale=k;timeReal=k;}
void Sim::normalTime(const std::string&why,const std::string&said){timeScale=timeReal=1;fast=Fast{};bus.set("sim/time-back-seq",bus.get("sim/time-back-seq")+1);timeFlash=realTime+5;/*what was said in the same moment tells more than the reason: what to set for the descent, why the co-pilot stops*/const bool more=!said.empty()&&(why=="time to descend"||why=="the co-pilot has let go");say(more?said:"Normal time: "+why,more?9:5);static const bool log=getenv("SKY_SOUNDLOG");if(log)fprintf(stderr,"[time] %.1f s  normal again: %s\n",bus.get("sim/time-s"),why.c_str());}
