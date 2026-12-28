// Rewinding a flight: once a second everything that belongs to the flight is noted (the flight model saves itself, FlightModel::save); after a crash, or at any time, the flight goes on from one of these moments.
// The last minute is kept second by second, before that every fifth second up to five minutes. Scenery, displays and sounds follow the values by themselves.
#include "Sim.h"
struct Sim::Moment{
  double simTime,utc;int day;double gearLever;std::shared_ptr<const void> fdm;PropertyBus b;CamMode mode;int view;double yaw,pitch,fov;
#define KEEP(X) X(route) X(routeActive) X(planCrz) X(planNm) X(planUnsafe) X(planArr) X(todSaid) X(ils) X(ilsAuto) X(minAuto) X(minWas) X(strip) X(water) X(toPlan) X(perfT) X(easy) X(atWas) X(msgT) X(bgT) X(bgIce) X(leverTo) X(apT) X(clbT) X(floorWas) X(apSay) X(apFresh) X(pAp) X(pAt) X(pSm) X(pCa) X(pLa) X(pVe) \
  X(panels) X(bursts) X(wakeCmd) X(wakeT) X(hailT) X(hazT) X(ash) X(tp) X(tug) X(es) X(prep) X(prepT) X(tugV) X(taxiT) X(lined) X(flown) X(mapRoute) X(cp) X(tadT) X(rainK) X(lrw) X(exits) X(exitAt) X(exitHand) X(tgt) X(wx) X(wetT) X(mirror) X(last) X(badT) X(easyBack) X(destPicked) X(chDone)
#define X(m) decltype(Sim::m) m;
  KEEP(X)
#undef X
};
bool Sim::lost()const{return bus.get("sim/crash")>.5||bus.get("sim/accident")>.5;}
void Sim::remember(){
  if(!fdm||!ready)return;if(bus.get("dmg/any")<.5)badT=-1;else if(badT<0)badT=simTime;if(lost()||readyIn>0)return;if(!past.empty()&&simTime<past.back()->simTime)past.clear();if(!past.empty()&&simTime-past.back()->simTime<1)return;auto m=std::make_shared<Moment>();if(!(m->fdm=fdm->save()))return;
  m->simTime=simTime;m->utc=utc;m->day=day;m->gearLever=gearLever;m->b.valuesFrom(bus);m->mode=mode;m->view=view;m->yaw=yaw;m->pitch=pitch;m->fov=fov;
#define X(q) m->q=q;
  {std::lock_guard<std::mutex> l(mapM);KEEP(X)}
#undef X
  past.push_back(m);
  /*older than a minute: every fifth second is enough*/
  for(size_t i=1;i+1<past.size()&&simTime-past[i]->simTime>62;)if(past[i+1]->simTime-past[i-1]->simTime<5.5)past.erase(past.begin()+(long)i);else i++;
  while(past.size()>2&&simTime-past.front()->simTime>306)past.pop_front();}
/* a loss counts from the first damage, not from the end of the slide */
static double lossAt(double end,double bad){return bad>=0&&end-bad<150?bad:end;}
double Sim::rewindable()const{return past.empty()?0:std::max(0.0,(lost()?lossAt(past.back()->simTime,badT):simTime)-past.front()->simTime);}
// seconds counted from now, after a loss from the moment before it; goes to the oldest moment when there is not that much
bool Sim::rewind(double sec){
  if(rp)replayEnd();  if(past.empty()||!fdm)return false;const bool dead=lost();const double t=(dead?lossAt(past.back()->simTime,badT):simTime)-std::max(0.0,sec);size_t k=past.size();while(k>1&&past[k-1]->simTime>t+.01)k--;auto m=past[k-1];past.resize(k);
  bus.rewind(m->b,{"ui/","cfg/","radio/","sim/paused"});if(!fdm->load(m->fdm))return false;simTime=m->simTime;utc=m->utc;day=m->day;gearLever=m->gearLever;
#define X(q) q=m->q;
  {std::lock_guard<std::mutex> l(mapM);KEEP(X)}
#undef X
  env.qnh_hPa=wx.qnh;env.isa_dev_C=wx.isa;fdm->setEnvironment(env);fx.clear();if(ac&&!noGpu)wreck.clear(*ac);headA=headV=d3(0,0,0);boltSeq=bus.get("dmg/lightning-seq");lastTd=bus.get("sim/touchdown-seq");flashT=0;timeScale=1;paused=false;focus.clear();
  if(dead){/*back to the view the pilot had*/if(m->mode==CamMode::Ahead||m->mode==CamMode::HeadUp)cycle(m->mode);else{setView(m->mode==CamMode::Cockpit||m->mode==CamMode::External||m->mode==CamMode::Wing?m->view:0);if(m->mode==CamMode::Cockpit){yaw=m->yaw;pitch=m->pitch;fov=m->fov;}}}cut=true;havePrev=false;tapeCut(false);for(auto&q:scr)q.due=0;readyIn=3;readyT=0;updateSun();return true;}
