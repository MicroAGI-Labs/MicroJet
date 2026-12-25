#include "Traffic.h"
#include "Sim.h"
#include <algorithm>
static double sst(double a,double b,double x){x=std::min(1.0,std::max(0.0,(x-a)/(b-a)));return x*x*(3-2*x);}
static const double FT=.3048,NM=1852,KT=.514444;
static double fpmMs(double f){return f*FT/60;}
void Traffic::spawn(double3 P,double r0,double r1){T t{};double q=rf()*2*M_PI,r=sqrt(r0*r0+(r1*r1-r0*r0)*rf());t.p=d3(P.x+sin(q)*r,P.y+cos(q)*r,0);
  // everybody passes somewhere within 35 nm of the player
  double q2=rf()*2*M_PI,r2=rf()*35*NM;double dx=P.x+sin(q2)*r2-t.p.x,dy=P.y+cos(q2)*r2-t.p.y;t.hdg=atan2(dx,dy);bool east=sin(t.hdg)>=0;
  // semicircular cruising levels: odd eastbound, even westbound
  int fl=(east?290:280)+20*(int)(rf()*7);double k=rf();t.vs=0;t.tas=(438+rf()*46)*KT;double now=fl;if(k<.16){now=180+rf()*90;t.vs=fpmMs(1500+rf()*900);t.tas=(390+rf()*40)*KT;}else if(k<.32){now=250+rf()*60;fl=170+10*(int)(rf()*4);t.vs=-fpmMs(1500+rf()*900);t.tas=(390+rf()*50)*KT;}
  t.tgt=fl*100*FT;t.p.z=now*100*FT;t.id=nextId++;vel(t);a.push_back(t);}
void Traffic::place(double3 P,double trk,double hdg,double dist,double brg,double dAlt){T t{};t.hdg=hdg;double q=trk+brg;t.p=d3(P.x+sin(q)*dist,P.y+cos(q)*dist,P.z+dAlt);t.tgt=t.p.z;t.vs=0;t.tas=std::max(120.0,simd_length(vP-wind));t.id=nextId++;t.avoid=1e9;vel(t);a.push_back(t);}
void Traffic::step(PropertyBus&b,const WeatherSet&w,double3 P,double dt){T0+=std::max(0.0,dt);wakeNear=false;if(!on){if(!a.empty()){a.clear();b.set("tcas/count",0);}return;}if(dt<=0)return;
  if(fresh){fresh=false;b.set("dbg/cpa-nm",99);have=false;taT=0;vP=d3(0,0,0);rnd=seed*7919u+17u;for(int i=0;i<8;i++)rf();for(int i=0;i<13;i++)spawn(P,14*NM,58*NM);}
  wind=d3(b.get("air/wind-e-mps"),b.get("air/wind-n-mps"),0);if(have){double3 v=(P-lastP)/dt;if(simd_length(v)<450)vP+=(v-vP)*std::min(1.0,dt*2);}lastP=P;have=true;
  bool wow=b.get("gear/left/wow")>.5;int mode=b.get("controls/ovhd/tcas-off")>.5||b.get("sys/surv/tcas-off")>.5||b.get("com/xpdr-stby")>.5?0:(int)(b.get("controls/tcas-mode")+.5);struct S{double d;int i;int lev;};std::vector<S> sh;
  for(size_t i=0;i<a.size();i++){auto&t=a[i];double3 r=t.p-P,rv=t.v-vP;double d=simd_length(d3(r.x,r.y,0)),v2=rv.x*rv.x+rv.y*rv.y,tc=v2>1?-(r.x*rv.x+r.y*rv.y)/v2:0;
    if(t.avoid<=0&&!wow&&d<45*NM&&tc>0&&tc<260){double hx=r.x+rv.x*tc,hy=r.y+rv.y*tc,z=r.z+rv.z*tc;if(hypot(hx,hy)<6*NM&&fabs(z)<1000*FT*.95){/*separation: change level early, the shorter way out*/double me=P.z+vP.z*tc;t.tgt=me+(z>=0?1:-1)*1150*FT;if(t.tgt<5200)t.tgt=me+1150*FT;t.vs=(t.tgt>t.p.z?1:-1)*fpmMs(1900);t.avoid=tc+60;}}
    if(t.avoid>0&&t.avoid<1e8)t.avoid-=dt;if(t.vs!=0&&(t.tgt-t.p.z)*t.vs<=0)t.vs=0;vel(t);t.p+=t.v*dt;
    {/*wake: a wide-body of 230 t, one node a second, only where it can matter*/if(d<40000&&fabs(r.z)<2500){if(t.w.n.empty())t.w=fdm::WakeTrail::behind(230000,62,t.tas,1.225*pow(std::max(.05,1-2.2558e-5*t.p.z),4.256));if((t.wt-=dt)<=0){t.wt=1;t.w.add({t.p.x,t.p.y,t.p.z-2},t.v.x-wind.x,t.v.y-wind.y,T0);}t.w.step(T0,dt,w.turb,wind.x,wind.y,-1e4);t.near=false;for(auto&n:t.w.n)if(fabs(n.p.z-P.z)<120&&hypot(n.p.x-P.x,n.p.y-P.y)<450){t.near=wakeNear=true;break;}}else if(!t.w.n.empty()){t.w.n.clear();t.near=false;}}
    // TCAS II picture: proximate below 6 nm and 1200 ft, traffic advisory by time to go (or 0.8 nm) and 850 ft
    double rn=d/NM,dz=r.z/FT,cl=d>1?-(r.x*rv.x+r.y*rv.y)/d:0,tau=cl>1?(d-.35*NM)/cl:1e9;int lev=rn<6&&fabs(dz)<1200?1:0;if(rn<12&&(tau<35||rn<.8)&&(fabs(dz)<850||(dz*rv.z<0&&fabs(dz)/std::max(1.0,fabs(rv.z)/FT)<35))){t.ta=6;}t.ta-=dt;if(t.ta>0)lev=2;if(rn<60)sh.push_back({d,(int)i,lev});if(!wow&&t.avoid<1e8&&fabs(dz)<900&&rn<b.get("dbg/cpa-nm")){b.set("dbg/cpa-nm",rn);b.set("dbg/cpa-ft",dz);}}
  int n=0;bool ta=false;std::sort(sh.begin(),sh.end(),[](const S&x,const S&y){return x.d<y.d;});if(mode>=2)for(auto&q:sh){if(n>=16)break;auto&t=a[q.i];std::string k="tcas/"+std::to_string(n++)+"/";b.set(k+"x-nm",(t.p.x-P.x)/NM);b.set(k+"y-nm",(t.p.y-P.y)/NM);b.set(k+"rel-ft",(t.p.z-P.z)/FT);b.set(k+"vs-fpm",t.v.z/FT*60);b.set(k+"level",wow?0:q.lev);ta|=q.lev==2&&!wow;}b.set("tcas/count",n);b.set("tcas/ta",ta);
  taT-=dt;if(ta&&taT<=0&&b.get("pos/ra-ft")>400){b.setStr("callout/request","TRAFFIC TRAFFIC");b.set("callout/request-now",1);taT=30;}else if(!ta&&taT<10)taT=std::min(taT,0.0);
  for(size_t i=0;i<a.size();)if(hypot(a[i].p.x-P.x,a[i].p.y-P.y)>66*NM)a.erase(a.begin()+i);else i++;while(a.size()<13)spawn(P,55*NM,62*NM);}
void Traffic::vapor(std::vector<Vapor>&O,double3 C,const WeatherSet&w)const{double life=16+110*sst(.15,.75,w.cirrus);static const float A[]={.12f,.6f,1.5f,3,5,8,12,18,26,36,48,62,78,96,114,126};
  for(auto&t:a){double T=15+w.isa-6.5*std::min(t.p.z,11000.0)/1000,k=sst(-38,-45,T),d=simd_length(t.p-C);k*=1-sst(80e3,104e3,d);if(k<.02)continue;double3 f=simd_normalize(d3(t.v.x-wind.x,t.v.y-wind.y,t.v.z)),sd=simd_normalize(d3(f.y,-f.x,0)),air=t.v-wind;bool two=d<9000;
    for(int e=two?-1:0;e<=1;e+=2)for(int i=0;i+1<16&&A[i]<life;i++){auto R=[&](float g){float r=.85f+1.45f*sqrtf(g)+.035f*g;return two?r:sqrtf(r*r+60);};auto D=[&](float g){float tau=(two?1.25f:2.1f)*(float)k*(float)(sst(.06,.30,g)*(1-sst(life*.45,life,g)))/(1+g*.014f);return tau/(1.772f*R(g));};
        auto at=[&](float g){return t.p-f*30.0+sd*(e*10.5)-air*(double)g+d3(0,0,g<50?-1.5*g:-75-.2*(g-50));};float da=D(A[i]),dc=D(A[i+1]);if(da+dc<1e-4f)continue;double3 p=at(A[i])-C,q=at(A[i+1])-C;pf3 pa={(float)p.x,(float)p.y,(float)p.z},pb={(float)q.x,(float)q.y,(float)q.z};O.push_back({pa,R(A[i]),pb,R(A[i+1]),da,dc,(float)fmod(-A[i]*t.tas-t.id*911.0+500000,5000.0),0,{1,1,1},(float)std::min(.8,.25+A[i]*.05)});}}}
void Traffic::build(SceneIn&s,double time)const{s.traffic.clear();const double U=1/69000.;struct N{double d;const T*t;};std::vector<N> n;for(auto&t:a)n.push_back({simd_length(t.p-s.cam.pos),&t});std::sort(n.begin(),n.end(),[](const N&x,const N&y){return x.d<y.d;});
  for(size_t i=0;i<n.size();i++){auto&t=*n[i].t;double gam=atan2(t.v.z,t.tas),th=gam+2.3*M_PI/180;double3 f=d3(sin(t.hdg)*cos(th),cos(t.hdg)*cos(th),sin(th)),r=simd_normalize(d3(f.y,-f.x,0)),u=simd_cross(r,f);simd_double3x3 R;R.columns[0]=-f;R.columns[1]=r;R.columns[2]=u;/*package frame: x aft, y right, z up*/
    if(i<3&&n[i].d*tan(s.cam.fovY*.5)<9000&&n[i].d<40000)s.traffic.push_back({t.id,t.p,R});if(n[i].d>90e3)continue;double ph=t.id*.37;
    auto L=[&](double3 p,double3 dir,double cone,simd_float3 c,double I,float size){double3 q=t.p+simd_mul(R,p)-s.cam.pos,dw=simd_mul(R,dir);PointLight l{};l.p={(float)q.x,(float)q.y,(float)q.z};l.intensity=(float)(I*U);l.dir={(float)dw.x,(float)dw.y,(float)dw.z};l.cone=cone>=175?-1.f:cosf(cone*.5*M_PI/180);l.col=(uint32_t)(sqrtf(c.x)*255)|((uint32_t)(sqrtf(c.y)*255)<<8)|((uint32_t)(sqrtf(c.z)*255)<<16);l.size=size;s.sprites.push_back(l);};
    double tm=fmod(time+ph,1.15),tb=fmod(time+ph*1.7,1.1);if(tm<.045||(tm>.13&&tm<.175)){simd_float3 w=simd_make_float3(.92f,.96f,1);L(d3(41.8,30.2,1.6),d3(0,1,0),180,w,14000,.05f);L(d3(41.8,-30.2,1.6),d3(0,-1,0),180,w,14000,.05f);L(d3(64.9,0,.85),d3(1,0,0),160,w,9000,.05f);}
    if(tb<.09){simd_float3 c=simd_make_float3(1,.03f,.02f);L(d3(13.8,0,3.15),d3(0,0,1),180,c,1800,.05f);L(d3(30.2,0,-3.7),d3(0,0,-1),180,c,1800,.05f);}
    L(d3(41.5,29.7,1.56),d3(-.7433,.669,0),110,simd_make_float3(.02f,1,.25f),120,.04f);L(d3(41.5,-29.7,1.56),d3(-.7433,-.669,0),110,simd_make_float3(1,.03f,.02f),120,.04f);L(d3(64.76,0,1.84),d3(1,0,0),140,simd_make_float3(1,.96f,.9f),60,.04f);
    if(t.p.z<10000*FT)for(int k=-1;k<2;k+=2)L(d3(23.1,4*k,-1.5),d3(-.9927,.095*k,-.0745),16,simd_make_float3(1,.965f,.9f),450000,.2f);}}
