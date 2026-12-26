#include "Roads.h"
#include <sys/mman.h>
#include <fcntl.h>
#include <unistd.h>
#include <algorithm>
#include <fstream>
#include <atomic>
#include <dispatch/dispatch.h>
using namespace world;
static const double CS=512;/*edge of a grid cell*/
Roads::~Roads(){if(map)munmap(map,mapN);}
Roads::Roads(const std::string&w,bool still_):still(still_){std::ifstream f(w+"/traffic.bin",std::ios::binary);if(!f)return;static_assert(sizeof(Pt)==20&&sizeof(Chain)==48,"");struct{char m[4];uint32_t nc,np,nh,ni;}h;f.read((char*)&h,20);if(!f||memcmp(h.m,"TRF1",4))return;ch.resize(h.nc);hide.resize(h.nh);items=h.ni;f.read((char*)ch.data(),h.nc*sizeof(Chain));const size_t o=20+h.nc*sizeof(Chain);f.seekg((std::streamoff)(o+h.np*sizeof(Pt)));f.read((char*)hide.data(),h.nh*4);if(!f){ch.clear();hide.clear();return;}if(still){ch.clear();return;}mapN=o+h.np*sizeof(Pt);const int fd=::open((w+"/traffic.bin").c_str(),O_RDONLY);map=fd<0?MAP_FAILED:mmap(nullptr,mapN,PROT_READ,MAP_PRIVATE,fd,0);if(fd>=0)::close(fd);if(map==MAP_FAILED){map=nullptr;ch.clear();hide.clear();return;}pt.p=(const Pt*)((const char*)map+o);pt.n=h.np;
  int mx=0,my=0;for(auto&p:pt){mx=std::max(mx,p.x);my=std::max(my,p.y);}nx=(int)(mx/(CS*100))+1;ny=(int)(my/(CS*100))+1;auto id=[&](const Pt&p){return (uint32_t)(std::max(0,(int)(p.y/(CS*100)))*nx+std::max(0,(int)(p.x/(CS*100))));};
  std::vector<std::pair<uint32_t,Run>> r;for(uint32_t c=0;c<h.nc;c++){auto&q=ch[c];if(q.n<2||q.first+(size_t)q.n>pt.size())continue;uint32_t a=q.first,e=q.first+q.n-1;while(a<e){uint32_t k=id(pt[a]),b=a+1;while(b<e&&id(pt[b])==k)b++;r.push_back({k,{c,a,b-a+1}});a=b;}}
  std::stable_sort(r.begin(),r.end(),[](auto&a,auto&b){return a.first<b.first;});cell.assign((size_t)nx*ny+1,0);run.reserve(r.size());for(auto&q:r){cell[q.first+1]++;run.push_back(q.second);}for(size_t i=1;i<cell.size();i++)cell[i]+=cell[i-1];ok=!run.empty();fprintf(stderr,"roads: %u routes, %.0f MB\n",h.nc,pt.size()*sizeof(Pt)/1e6);}
static inline uint32_t mix(uint32_t h){h^=h>>16;h*=0x7feb352dU;h^=h>>15;h*=0x846ca68bU;return h^h>>16;}
static bool inView(const float4 pl[5],float3 ce,float r){for(int i=0;i<5;i++)if(simd_dot(pl[i].xyz,ce)+pl[i].w<-r*(fabsf(pl[i].x)+fabsf(pl[i].y)+fabsf(pl[i].z)))return false;return true;}
void Roads::update(double3 cam,const float4 pl[5],float zoom,double time,float hour,float night,const std::vector<float>&len,const std::vector<int>&kc,const std::vector<int>&kv,const std::vector<int>&kt,const std::vector<int>&kb,bool cut){cars.clear();lights.clear();static const bool none=getenv("SKY_NOCARS")!=nullptr;/*for comparisons*/if(!ok||none||kc.empty())return;
  double dt=last<0||cut?0:std::clamp(time-last,0.0,.5);last=time;
  static const float day[25]={.10,.06,.05,.05,.08,.24,.58,.92,.92,.78,.72,.76,.78,.76,.80,.88,.98,1.,.90,.66,.46,.36,.28,.18,.10};hour=fmodf(hour+48,24);int hi=(int)hour;float busy=day[hi]+(day[hi+1]-day[hi])*(hour-hi);bool truckBan=hour>=22||hour<5;/*night-time driving ban for lorries*/
  static const uint32_t paint[12]={0xe6e6e6,0xe6e6e6,0xdcdcda,0x1c1a1a,0x1c1a1a,0x2b2826,0x6e6a66,0x8c8a88,0xb4b2b0,0x6a4a2c,0x2a22a0,0x4a5a30};/*b g r*/
  float zf=std::clamp(zoom,1.f,4.f),far=3600*zf,farL=night>.04f?16000.f*std::min(zf,2.f):0,R=std::max(far,farL);double lx=cam.x-OE,ly=cam.y-ON;int x0=std::max(0,(int)floor((lx-R)/CS)),x1=std::min(nx-1,(int)floor((lx+R)/CS)),y0=std::max(0,(int)floor((ly-R)/CS)),y1=std::min(ny-1,(int)floor((ly+R)/CS));if(x0>x1||y0>y1)return;
  std::vector<uint32_t> cs;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){uint32_t k=(uint32_t)(y*nx+x);if(cell[k]==cell[k+1])continue;double dx=(x+.5)*CS-lx,dy=(y+.5)*CS-ly,d=sqrt(dx*dx+dy*dy)-CS*.71;if(d>R)continue;float zc=(float)(pt[run[cell[k]].first].z-cam.z);if(zc<-R||!inView(pl,simd_make_float3((float)dx,(float)dy,zc),420))continue;cs.push_back(k);}
  const size_t NJ=8;if(cs.empty())return;struct Out{std::vector<Car> c;std::vector<PointLight> l;};static Out out[NJ];Out*outp=out;const uint32_t*csp=cs.data();size_t nc=cs.size();std::atomic<size_t> next{0};auto*nx_=&next;
  auto job=^(size_t j){Out&o=outp[j];o.c.clear();o.l.clear();while(true){size_t a=nx_->fetch_add(6);if(a>=nc)break;for(size_t q=a;q<std::min(nc,a+6);q++)for(uint32_t ri=cell[csp[q]];ri<cell[csp[q]+1];ri++){const Run&r=run[ri];const Chain&c=ch[r.chain];const Pt*P=&pt[r.first];float ta=P[0].t,tb=P[r.n-1].t;uint8_t dm=0;for(uint32_t i=0;i<r.n;i++)dm=std::max(dm,P[i].d);if(dm==0)continue;
    {double dx=P[0].x*.01-lx,dy=P[0].y*.01-ly;float dz=(float)(P[0].z-cam.z),d=(float)sqrt(dx*dx+dy*dy+dz*dz);if(d>R+760||!inView(pl,simd_make_float3((float)dx,(float)dy,dz),30+(float)std::min(740.0,40.0*(tb-ta)*.9)))continue;}
    for(int dir=0;dir<(c.one?1:2);dir++)for(int l=0;l<c.nl;l++){double F=c.fac[l],t0=(dir?c.T-tb:ta)*F,t1=(dir?c.T-ta:tb)*F,h=c.h,now=time+4.0e5+(mix(r.chain*2u+dir)&1023);long long k0=(long long)ceil((now-t1)/h-.5),k1=(long long)floor((now-t0)/h);
      for(long long k=k0;k<=k1;k++){uint32_t s=mix((uint32_t)k*2654435761u^mix(r.chain*8u+dir*4u+l+77u));double tau=now-(k+.5*((s>>8&1023)/1024.0))*h;if(tau<t0||tau>=t1)continue;float t=(float)(dir?c.T-tau/F:tau/F);
        const Pt*e=std::upper_bound(P,P+r.n,t,[](float v,const Pt&p){return v<p.t;});int i=(int)std::clamp<ptrdiff_t>(e-P-1,0,r.n-2);const Pt&A=P[i],&B=P[i+1];if((A.fl|B.fl)&1)continue;if((s&255)>=A.d*busy)continue;
        float u=std::clamp((t-A.t)/std::max(B.t-A.t,1e-4f),0.f,1.f);double ex=(A.x+(B.x-(double)A.x)*u)*.01-lx,ey=(A.y+(B.y-(double)A.y)*u)*.01-ly;float z=(float)(A.z+(B.z-A.z)*u-cam.z);int16_t dh=(int16_t)(uint16_t)(B.hd-A.hd);if(dh>16383||dh<-16383)dh=0;float hd=(A.hd+dh*u)*(float)(M_PI/32767)+(dir?(float)M_PI:0);float ch_=cosf(hd),sh=sinf(hd);ex+=sh*c.off[l];ey-=ch_*c.off[l];
        float d=(float)sqrt(ex*ex+ey*ey+z*z);if(d>R)continue;float ds=hypotf((B.x-A.x)*.01f,(B.y-A.y)*.01f),v=ds/std::max(B.t-A.t,1e-3f)/(float)F;z+=d*.0005f;/*far away the ground is drawn coarser*/float3 p=simd_make_float3((float)ex,(float)ey,z);
        uint32_t s2=mix(s+0x9e3779b9u);int kd;uint32_t w=s2&255;bool tr=c.cls!=0||l==0;if(w<14&&tr&&!truckBan&&!kt.empty()){kd=kt[(s2>>8)%kt.size()];}else if(w<18&&c.cls>=2&&c.cls<5&&!kb.empty())kd=kb[(s2>>8)%kb.size()];else if(w<44&&!kv.empty())kd=kv[(s2>>8)%kv.size()];else kd=kc[(s2>>8)%kc.size()];
        float L=len[kd];if(!inView(pl,p,L*.6f+1))continue;float lim=far*(L>7?1.4f:1.f);
        if(d<lim){Car q;float g=(B.z-A.z)/std::max(ds,.5f)*(dir?-1:1);g=std::clamp(g,-.2f,.2f);float n=1/sqrtf(1+g*g);uint32_t col=!kb.empty()&&kd==kb.front()?((s2>>24&1)?0x10b4f0u:0x2830b0u):L>7||(L>5&&(s2>>24)<170)?paint[(s2>>16)%3]:paint[(s2>>16)%12];q.o={p.x,p.y,p.z,hd,-g*ch_*n,-g*sh*n,col,1,(float)(v*dt)*ch_,(float)(v*dt)*sh};q.kind=kd;q.r=d;o.c.push_back(q);}
        if(d<farL){float3 V=-p/d;float a=V.x*ch_+V.y*sh;bool front=a>0;float zl=L>7?.85f:.68f,hw=L>7?1.0f:.66f;float el=-p.z/d*(180/(float)M_PI);float I=front?50+170*expf(-el*el/10):9;/*candela: dipped beams send little light upwards*/float3 dirv=simd_make_float3(front?ch_:-ch_,front?sh:-sh,front?-.02f:0);uint32_t cl;if(front)cl=(s2>>20&3)?0xffe1f4ffu:0xffffece1u;else cl=0xff1018ffu;
          auto add=[&](float yy,float in,float size){PointLight k{};float f=(front?.48f:-.49f)*L;float3 q=p+simd_make_float3(ch_*f-sh*yy,sh*f+ch_*yy,zl);k.p={q.x,q.y,q.z};k.intensity=in;k.dir={dirv.x,dirv.y,dirv.z};k.cone=-.05f;k.col=cl;k.size=size;k.kind=0;o.l.push_back(k);};
          if(d<420){add(hw,I*.5f,.09f);add(-hw,I*.5f,.09f);}else add(0,I,.16f);
          if(d>140){/*the lit road ahead of the car*/PointLight k{};float3 q=p+simd_make_float3(ch_*(L*.5f+11),sh*(L*.5f+11),.4f);k.p={q.x,q.y,q.z};k.intensity=26;k.dir={0,0,1};k.cone=-.2f;k.col=0xffe0f0ffu;k.size=4.2f;k.kind=5;if(d<9000)o.l.push_back(k);}}
      }}}}};
  dispatch_apply(NJ,dispatch_get_global_queue(QOS_CLASS_USER_INTERACTIVE,0),job);for(auto&o:out){cars.insert(cars.end(),o.c.begin(),o.c.end());lights.insert(lights.end(),o.l.begin(),o.l.end());}
  static bool dbg=getenv("SKY_ROADS");static int fc=0;if(dbg&&++fc%30==0)fprintf(stderr,"roads: %zu cells %zu cars %zu lights\n",nc,cars.size(),lights.size());}
