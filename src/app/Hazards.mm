// What the air can do to an aircraft: supercooled cloud water (ice), thunderstorm cells with hail and downbursts, and the wakes of other aircraft. The formulas are in src/fdm/Air.cpp;
// here they are placed into the world, tied to the weather, and given to the flight model, to the weather radar and to the windshear warning.
#include "Sim.h"
#include <algorithm>
#include <cmath>
static double cl(double x,double a,double b){return std::max(a,std::min(b,x));}
WindSample Sim::hazardWind(double e,double n,double alt,double agl,const WindSample&in)const{
  WindSample w=in;const double T=15+wx.isa-6.5*std::min(alt,11000.0)/1000,lift=ren?ren->terrain.cloudLift(e,n,wx.base,wx.cover):0,b=wx.base+lift,t=wx.top+lift,liquid=cl((T+38)/28,0,1);
  if(wx.cover>.05&&alt>b&&alt<t){/*water rises with the height above the cloud base; broken cloud counts with the share of the sky it covers*/const double q=std::min(.0008*(alt-b),.8)*(wx.cover>.8?.6:.6*wx.cover);w.lwc=q*liquid;w.mvd=18+14*wx.precip;}
  if(wx.fog>.3&&agl<120){w.lwc=std::max(w.lwc,.15*wx.fog*liquid);w.mvd=std::min(w.mvd,15.0);}
  if(wx.storm>.1){const auto a=storms.at(e,n,alt,agl,T,simTime);w.e+=a.wind.x;w.n+=a.wind.y;w.u+=a.wind.z;w.turb=std::min(1.5,std::max(w.turb,a.turb));if(a.lwc>w.lwc){w.lwc=a.lwc*liquid;w.mvd=35;}w.iwc=a.iwc;w.hail=a.hail;w.storm=a.core;}
  for(auto&m:bursts){const auto v=m.wind(e,n,agl,simTime);w.e+=v.x;w.n+=v.y;w.u+=v.z;}
  if(hailT>0){w.hail=std::max(w.hail,.8);w.lwc=std::max(w.lwc,1.5*liquid);w.turb=std::max(w.turb,.6);}
  w.ash=ash.at(e,n,alt);if(w.ash>0)w.turb=std::max(w.turb,.25);
  w.vortex=traffic.wakeNear||wakeT>0;return w;}
double Sim::radarEcho(double e,double n)const{return wx.storm>.1?storms.at(e,n,wx.base,1000,0,simTime,true).dbz:0;}
void Sim::hazards(double dt){auto&b=bus;const double3 P0=acPos();storms.storm=wx.storm;storms.base=wx.base+(ren?ren->terrain.cloudLift(P0.x,P0.y,wx.base,wx.cover):0);storms.top=std::max(11000.0,(double)wx.top);{/*rain falls from the cells, only drizzle between them*/double r=wx.precip;if(wx.storm>.1)r=std::max(.06,cl((storms.at(P0.x,P0.y,std::min(P0.z,(double)wx.base),1000,0,simTime,true).dbz-12)/34,0,1)*wx.precip*1.25);rainK=rainK<0?r:rainK+(r-rainK)*std::min(1.0,dt/2.5);b.set("env/rain",std::min(1.0,rainK));}const double3 P=acPos();const double vx=b.get("vel/wx-mps"),vy=b.get("vel/wy-mps"),v=std::max(1.0,hypot(vx,vy));
  auto once=[&](const char*k){if(b.get(k)<.5)return false;b.set(k,0);return true;};
  if(once("fail/microburst")){fdm::Microburst m;const double d=1200+v*14;m.x=P.x+vx/v*d;m.y=P.y+vy/v*d;m.R=900;m.umax=19;m.t0=simTime-m.grow*.6;m.hold=200;bursts.push_back(m);}
  if(once("fail/ash")){/*the near side is a quarter of a minute ahead; it reaches from far below to 1500 m above, or from 700 m above the ground for an aircraft that is still low*/ash=fdm::AshCloud{};ash.on=true;ash.hx=vx/v;ash.hy=vy/v;if(v<30){const double h=b.get("att/hdg-grid-deg")*M_PI/180;ash.hx=sin(h);ash.hy=cos(h);}const double d=std::max(3500.0,v*15)+ash.L;ash.x=P.x+ash.hx*d;ash.y=P.y+ash.hy*d;const bool low=b.get("pos/ra-ft")<6000;ash.z0=low?P.z+700:std::max(P.z-4500,2600.0);ash.z1=low?P.z+7000:P.z+1500;}
  if(ash.on){ash.x+=b.get("air/wind-e-mps")*dt;ash.y+=b.get("air/wind-n-mps")*dt;if(hypot(ash.x-P.x,ash.y-P.y)>160000)ash.on=false;}
  if(once("fail/hail"))hailT=35;hailT=std::max(0.0,hailT-dt);
  if(once("fail/wake")){/*the trail of an A380 that crossed at a small angle a minute ago, eight seconds ahead*/const double tas=std::max(70.0,b.get("vel/tas-kt")*.5144),rho=1.225*pow(std::max(.05,1-2.2558e-5*P.z),4.256),a=atan2(vx,vy)+(arc4random()%2?1:-1)*7*M_PI/180,hx=sin(a),hy=cos(a),vz=b.get("vel/wz-mps");wakeCmd=fdm::WakeTrail::behind(480000,79.75,tas,rho);const double sink=wakeCmd.sinkRate(60,wx.turb)*8,cx=P.x+vx*8,cy=P.y+vy*8,cz=P.z+vz*8+sink;for(int i=-25;i<=25;i++){const double s=i*.4*v;wakeCmd.n.push_back({{cx+hx*s+hy*.5*wakeCmd.b0,cy+hy*s-hx*.5*wakeCmd.b0,cz+vz*s/v},hx,hy,simTime-60});}wakeT=25;}
  if(wakeT>0){wakeT-=dt;wakeCmd.step(simTime,dt,wx.turb,0,0,-1e4)/*it is met where it was laid*/;if(wakeT<=0)wakeCmd.n.clear();}
  if((tadT-=dt)<=0){tadT=.5;{/*what the ground proximity computer knows from its runway data base: nearest runway, and airports with a steep approach*/double d=1e18,h=0,st=0;const RunwayEnd*q=nullptr;for(auto&r:nav.ends)if(r.len>1067/*3500 ft*/){const double a=hypot(r.e-P.x,r.n-P.y);if(a<d)d=a,q=&r;}if(q){h=(P.z-q->z)/.3048;if(d<18520)for(auto&r:nav.ends)if(r.apt==q->apt)st=std::max({st,r.gs,r.papi});}b.set("nav/gpws/rwy-nm",d/1852);b.set("nav/gpws/rwy-ft",h);b.set("nav/gpws/steep-deg",st);}b.set("nav/terrain-ahead-s",b.get("gear/left/wow")>.5||b.get("gear/right/wow")>.5?0:terrainAhead());}
  bursts.erase(std::remove_if(bursts.begin(),bursts.end(),[&](const fdm::Microburst&m){return m.over(simTime);}),bursts.end());
  if((hazT-=dt)<=0){hazT=.25;int l=0;double d=0;if(wx.storm>.1||!bursts.empty()){std::vector<fdm::Microburst> q=bursts;if(wx.storm>.1)for(auto&c:storms.cells(P.x,P.y,simTime,16000))q.push_back(c.burst);if(!q.empty()){double hx=vx/v,hy=vy/v;if(v<20){const double h=b.get("att/hdg-grid-deg")*M_PI/180;hx=sin(h);hy=cos(h);}l=fdm::shearAhead(q,P.x,P.y,hx,hy,simTime,b.get("gear/left/wow")<.5&&b.get("controls/flaps")>2.5,&d);}}b.set("wx/shear-ahead",l);b.set("wx/shear-ahead-nm",l?d/1852:0);}}
