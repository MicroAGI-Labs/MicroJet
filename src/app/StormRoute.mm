// How the co-pilot stays out of thunderstorms: cells within radar range are circles to keep clear of; if one lies on the flight plan, waypoints around it are put in ("LL.." as on the
// real flight plan page), with a safe height over the terrain. If a cell sits on the final approach the aircraft holds until it is gone, or goes somewhere else.
#include "Sim.h"
#include <algorithm>
#include <cmath>
namespace {
struct Q{double e,n;};struct Disc{double e,n,r;};
double ln(Q a,Q b){return hypot(b.e-a.e,b.n-a.n);}
bool crosses(Q a,Q b,const Disc&d){const double L=std::max(1.0,ln(a,b)),ux=(b.e-a.e)/L,uy=(b.n-a.n)/L,s=std::clamp((d.e-a.e)*ux+(d.n-a.n)*uy,0.0,L);return hypot(a.e+ux*s-d.e,a.n+uy*s-d.n)<d.r;}
bool crosses(Q a,Q b,const std::vector<Disc>&v){for(auto&d:v)if(crosses(a,b,d))return true;return false;}
}
// Cells that will still be alive when the aircraft gets there. What the radar cannot show yet, a young tower, the crew sees through the window.
static std::vector<Disc> alive(const fdm::StormField&s,Q p,double v,double t,double reach,double k,double m){std::vector<Disc> r;for(auto&c:s.cells(p.e,p.n,t,reach)){const double d=hypot(c.x-p.e,c.y-p.n);if(c.stage+d/v/2100<.93)r.push_back({c.x,c.y,k*c.R+m});}return r;}
bool Sim::stormOn(double e0,double n0,double e1,double n1,double after)const{if(wx.storm<.1)return false;const Q a{e0,n0},b{e1,n1};const double L=ln(a,b);for(auto&c:storms.cells((e0+e1)/2,(n0+n1)/2,simTime,L/2+12000))if(c.stage+after/2100<.93&&crosses(a,b,Disc{c.x,c.y,1.15*c.R+1200}))return true;return false;}
/* 0 nothing to do, 1 the flight plan was changed, 2 the approach is blocked: holding */
int Sim::avoidWeather(){auto&b=bus;const int N=(int)route.size();if(wx.storm<.1||N<4||routeActive>=N-2)return 0;
  const double v=std::max(110.0,b.get("vel/gs-kt")*.5144),alt=b.get("pos/alt-msl-ft"),trk=b.get("att/track-true-deg")*M_PI/180;const double3 A=acPos();const Q P{A.x,A.y},ci{route[N-3].e,route[N-3].n},fi{route[N-2].e,route[N-2].n},rw{route[N-1].e,route[N-1].n};
  auto D=alive(storms,P,v,simTime,130000,1.4,4300);/*about 5 NM from the core*/
  for(auto&d:D){const double q=hypot(d.e-P.e,d.n-P.n);if(q<d.r)d.r=q*.93;}/*too close already: only not closer*/
  const double toCi=ln(P,ci),eta=toCi/v;const bool low=cp.desc>0||cp.phase==6;bool blocked=stormOn(ci.e,ci.n,rw.e,rw.n,eta+120)&&toCi<75000;
  for(auto&d:D){if(hypot(d.e-ci.e,d.n-ci.n)<d.r)d.r=std::max(500.0,hypot(d.e-ci.e,d.n-ci.n)*.93);}
  /*the plan without earlier detours*/std::vector<int> S;bool det=false,hold=false;for(int i=routeActive;i<=N-3;i++){const bool l=route[i].ident.rfind("LL",0)==0,h=route[i].ident.rfind("HP",0)==0;det|=l;hold|=h;if(!l&&!h)S.push_back(i);}
  auto legs=[&](bool all){Q a=P;for(int i=routeActive;i<=N-3;i++){if(!all&&std::find(S.begin(),S.end(),i)==S.end())continue;const Q q{route[i].e,route[i].n};if(crosses(a,q,D))return true;a=q;}return false;};
  if(blocked){if(hold&&routeActive<N-4)return 2;}else if(!hold){if(!det&&!legs(true))return 0;if(det&&!legs(true)&&legs(false))return 0;}
  auto need=[&](Q a,Q q){return terrainMax(a.e,a.n,q.e,q.n)/.3048+1300;};const double cei=std::max(planCrz,alt),climb=low?0:230;
  std::vector<Waypoint> R;auto put=[&](Q q,const std::string&id,double al,int ph){Waypoint w;w.ident=id;wgsFromLv95(q.e,q.n,w.lat,w.lon);w.altFt=al;w.phase=ph;R.push_back(w);};put(P,"PPOS",0,low?2:1);int no=1;Q at=P;double gone=0;
  auto way=[&](Q g)->bool{/*shortest way from "at" to g around the circles: points on them, straight lines between, nothing lower than the aircraft can be there*/
    std::vector<Q> V{at,g};for(auto&d:D)if(hypot(d.e-at.e,d.n-at.n)<ln(at,g)+40000)for(int k=0;k<10;k++){const double a=k*M_PI/5,r=d.r*1.09;const Q q{d.e+sin(a)*r,d.n+cos(a)*r};bool in=false;for(auto&o:D)in|=hypot(o.e-q.e,o.n-q.n)<o.r;if(!in)V.push_back(q);}
    for(Q c:{at,g})for(double r:{11000.,22000.,38000.})for(int k=0;k<12;k++){const double a=k*M_PI/6;const Q q{c.e+sin(a)*r,c.n+cos(a)*r};bool in=false;for(auto&o:D)in|=hypot(o.e-q.e,o.n-q.n)<o.r;if(!in)V.push_back(q);}
    /*a point inside the circle the aircraft needs to turn cannot be reached, it would go round it for ever*/const double turnR=v*v/(9.81*tan(25*M_PI/180))+3*v;auto near=[&](Q q){const double x=(q.e-P.e)*cos(trk)-(q.n-P.n)*sin(trk),y=(q.e-P.e)*sin(trk)+(q.n-P.n)*cos(trk);return hypot(fabs(x)-turnR,y)<turnR*1.05;};bool strict=gone<=0;
    const int M=(int)V.size();std::vector<std::pair<int,int>> bad;const bool toCI=ln(g,ci)<10;
    for(int turn=0;turn<60;turn++){std::vector<double> c(M,1e18);std::vector<int> from(M,-1);std::vector<char> done(M,0);c[0]=0;
      for(;;){int u=-1;for(int i=0;i<M;i++)if(!done[i]&&c[i]<1e17&&(u<0||c[i]<c[u]))u=i;if(u<0||u==1)break;done[u]=1;for(int w=1;w<M;w++){if(done[w]||std::find(bad.begin(),bad.end(),std::make_pair(u,w))!=bad.end())continue;double L=ln(V[u],V[w]);if(L<3500&&w!=1)continue;if(crosses(V[u],V[w],D))continue;if(!u&&strict&&near(V[w]))continue;const double az=atan2(V[w].e-V[u].e,V[w].n-V[u].n),pr=u?atan2(V[u].e-V[from[u]].e,V[u].n-V[from[u]].n):gone>0?az:trk,dt=fabs(remainder(az-pr,2*M_PI));if(u&&dt>1.75)continue;const double k=c[u]+L+5000*dt*dt;if(k<c[w]){c[w]=k;from[w]=u;}}}
      if(c[1]>1e17){if(strict){strict=false;continue;}return false;}std::vector<int> path;for(int i=1;i>=0;i=from[i])path.push_back(i);std::reverse(path.begin(),path.end());bool ok=true;double s=gone;
      for(size_t i=1;i<path.size()&&ok;i++){const Q a=V[path[i-1]],q=V[path[i]];if(need(a,q)>std::min(cei,alt+climb*s/1852)+200||(toCI&&i+1==path.size()&&need(a,q)>route[N-3].altFt+350)){bad.push_back({path[i-1],path[i]});ok=false;}s+=ln(a,q);}
      if(!ok)continue;
      for(size_t i=1;i+1<path.size();i++){const Q a=V[path[i-1]],q=V[path[i]],z=V[path[i+1]];char id[8];snprintf(id,sizeof id,"LL%02d",no++);/*on the way down the detour gets the height of a 3 degree path to the approach, never less than the terrain needs*/const double path=route[N-3].altFt+290*std::max(0.0,ln(q,ci)*1.05/1852-3),h=ceil(std::max(path,std::max(need(a,q),need(q,z)))/100)*100;const bool end=route[N-3].altFt>0&&h<planCrz-1500&&h<std::max(alt,planCrz)-1500;put(q,id,end?h:0,end?2:1);}
      gone=s;at=g;return true;}
    return false;};
  if(blocked&&toCi<48000){/*hold: a racetrack in clear air near here, at a safe height*/double bs=1e18;Q bc{};double ba=0,bh=0;for(double r:{14000.,22000.,32000.})for(int k=0;k<16;k++){const double a=k*M_PI/8;const Q c{ci.e+sin(a)*r,ci.n+cos(a)*r};bool in=false;for(auto&d:D)in|=hypot(d.e-c.e,d.n-c.n)<d.r+7500;if(in)continue;const double h=std::max(terrainMax(c.e-7500,c.n-6000,c.e+7500,c.n-6000),terrainMax(c.e-7500,c.n+6000,c.e+7500,c.n+6000))/.3048+1300;/*with room for wide turns*/if(h>std::max(alt,9000.0)||need(c,ci)>std::max(h,(double)route[N-3].altFt)+350)continue;const double s=ln(P,c)*.7+ln(c,ci)+std::max(0.0,h-route[N-3].altFt)*4;if(s<bs){bs=s;bc=c;ba=atan2(c.e-P.e,c.n-P.n);bh=h;}}
    if(bs<1e17){const double ux=sin(ba),uy=cos(ba);const Q h[4]={{bc.e-ux*4600-uy*3600,bc.n-uy*4600+ux*3600},{bc.e+ux*4600-uy*3600,bc.n+uy*4600+ux*3600},{bc.e+ux*4600+uy*3600,bc.n+uy*4600-ux*3600},{bc.e-ux*4600+uy*3600,bc.n-uy*4600-ux*3600}};if(!hold)way(h[0]);const double hh=ceil(std::max(bh,(double)route[N-3].altFt)/100)*100;for(int l=0;l<2;l++)for(int i=0;i<4;i++)put(h[i],"HP"+std::to_string(i+1),hh,2);for(int i=N-3;i<N;i++)R.push_back(route[i]);setRoute(R);routeActive=1;b.set("nav/route/active",1);cp.minAlt=hh;return 2;}}
  for(size_t k=0;k<S.size();k++){const Q q{route[S[k]].e,route[S[k]].n};if(S[k]!=N-3)for(auto&d:D)if(hypot(d.e-q.e,d.n-q.n)<d.r){S[k]=-1;break;}if(S[k]<0)continue;const bool own=k>0&&S[k-1]==S[k]-1;/*a leg of the flight plan is safe already; every new one is checked*/if(crosses(at,q,D)||(!own&&(need(at,q)>std::min(cei,alt+climb*gone/1852)+200||(S[k]==N-3&&need(at,q)>route[N-3].altFt+350)))){if(!way(q))return blocked?2:0;}else{gone+=ln(at,q);at=q;}R.push_back(route[S[k]]);}
  R.push_back(route[N-2]);R.push_back(route[N-1]);if((int)R.size()==N-routeActive+1&&!det&&!hold)return blocked?2:0;
  setRoute(R);routeActive=1;b.set("nav/route/active",1);return blocked?2:1;}
/* Highest terrain (ft) in the next seconds of flight along the present track. */
double Sim::groundAhead(double sec){const double3 A=acPos();const double v=bus.get("vel/gs-kt")*.5144*sec,vx=bus.get("vel/wx-mps"),vy=bus.get("vel/wy-mps"),k=std::max(1.0,hypot(vx,vy));return terrainMax(A.x,A.y,A.x+vx/k*v,A.y+vy/k*v,true)/.3048;}
/* Terrain warning system: seconds until the present flight path comes too close to the ground of the terrain data base; 0 = clear for a minute. The clearance asked for shrinks towards a runway,
   and a climbing aircraft is only warned about ground it will not climb over. */
double Sim::terrainAhead(){auto&b=bus;const double3 A=acPos();const double vx=b.get("vel/wx-mps"),vy=b.get("vel/wy-mps"),v=hypot(vx,vy),vz=b.get("vel/wz-mps");if(v<50||!ren)return 0;double rw=1e9;for(auto&r:nav.ends)if(r.len>1000)rw=std::min(rw,runwayDist(r,A.x,A.y));
  double bk=b.get("nav/gpws/turn-deg");bk+=.35*(b.get("att/roll-deg")-bk);b.set("nav/gpws/turn-deg",bk);double w=v>60&&fabs(bk)>4?std::clamp(9.81*tan(bk*M_PI/180)/v,-.12,.12):0;/*along the turn it is flying (a gust that lifts a wing for a second is no turn), 90 degrees at most*/
  double left=1.57;const double ld=fabs(b.get("nav/ils/loc-dev")),gd=fabs(b.get("nav/ils/gs-dev"));if(w!=0&&b.get("nav/ils/loc-valid")>.5&&b.get("nav/ils/gs-valid")>.5&&ld<1&&gd<1){/*on the beams of an approach the turn ends on the course of the runway; a small bank there is a correction, not a turn*/const double dc=remainder(b.get("nav/ils/course-true-deg")*M_PI/180-atan2(vx,vy),2*M_PI);if(dc*w>0&&fabs(dc)<1.75)left=fabs(dc);else if(ld<.35&&gd<.5&&fabs(bk)<16)w=0;}const bool open=left==1.57;
  double px=A.x,py=A.y,a=atan2(vx,vy);
  for(int i=1;i<=30;i++){const double t=i*2;if(w!=0){const double q=std::min(fabs(w)*2,left);left-=q;a+=copysign(q,w);if(left<=1e-6&&open)break;/*nobody knows where a turn ends: nothing is said about the time after a quarter circle*/}px+=sin(a)*v*2;py+=cos(a)*v*2;const double e=px,n=py,z=A.z+vz*t;double g;if(!ren->terrain.hq.sample(e,n,g,nullptr,nullptr,7/*a point every 26 m; the finest level would read thirty tiles at once*/))continue;const double d=(rw-v*t)/1852,cl=std::clamp((d-1.5)*22,0.0,vz<-2?150.0:210.0);if(cl>0&&z-g<cl){static const bool lg=getenv("SKY_TERRLOG");if(lg)printf("[terrain] %.1f s: ground %.0f ft, %.0f ft below the path in %.0f s, %.1f NM to the runway, bank %.1f, %.0f ft/min\n",simTime,g/.3048,(z-g)/.3048,t,d,bk,vz*196.85);return t;}}
  return 0;}
/* Can the aircraft climb over everything on the first 25 NM of a new route from where it is now? (230 ft per NM) */
bool Sim::routeSafe(const std::vector<Waypoint>&w){const double3 A=acPos();double s=0,e=A.x,n=A.y;const double alt=A.z/.3048;for(auto&p:w){double pe,pn;lv95FromWgs(p.lat,p.lon,pe,pn);const double L=std::max(1.0,hypot(pe-e,pn-n));for(double a=0;a<L&&s+a<46000;a+=6000){const double b=std::min(L,a+6000);if(terrainMax(e+(pe-e)*a/L,n+(pn-n)*a/L,e+(pe-e)*b/L,n+(pn-n)*b/L)/.3048+800>alt+230*(s+a)/1852)return false;}s+=L;e=pe;n=pn;if(s>46000)break;}return true;}
