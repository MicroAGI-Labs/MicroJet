// Makes the small scenery for a tablet from the large one (tools/pack_world.sh). Formats: src/render/PackedWorld.h
#import <Foundation/Foundation.h>
#include "../src/render/PackedWorld.h"
#include "../third_party/astc-encoder/Source/astcenc.h"
#include <compression.h>
#include <dirent.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <map>
#include <mutex>
#include <random>
#include <string>
#include <thread>
#include <algorithm>
using pw::Bytes;
struct R{uint8_t typ,L;uint16_t file;uint32_t x,y,size;uint64_t off;};static_assert(sizeof(R)==24,"");
static std::string S,D;static std::vector<std::string> F;static std::vector<R> r;
static double tsz(int L){return 51.2*(double)(1u<<L);}
static bool readAt(const std::string&f,Bytes&o,uint64_t off,size_t n){const int fd=open(f.c_str(),O_RDONLY);if(fd<0)return false;struct stat s;if(!n){fstat(fd,&s);n=(size_t)s.st_size;}o.resize(n);const bool ok=pread(fd,o.data(),n,(off_t)off)==(ssize_t)n;close(fd);return ok;}
static bool unastc(const uint8_t*in,int w,uint8_t*out){static thread_local astcenc_context*c=nullptr;if(!c){astcenc_config g{};if(astcenc_config_init(ASTCENC_PRF_LDR_SRGB,6,6,1,60,ASTCENC_FLG_DECOMPRESS_ONLY,&g)||astcenc_context_alloc(&g,1,&c,nullptr))return false;}void*d=out;astcenc_image im{};im.dim_x=im.dim_y=(unsigned)w;im.dim_z=1;im.data_type=ASTCENC_TYPE_U8;im.data=&d;const astcenc_swizzle z{ASTCENC_SWZ_R,ASTCENC_SWZ_G,ASTCENC_SWZ_B,ASTCENC_SWZ_1};const bool ok=!astcenc_decompress_image(c,in,(size_t)((w+5)/6)*((w+5)/6)*16,&im,&z,0);astcenc_decompress_reset(c);return ok;}
static bool geoRaw(const Bytes&in,float hdr[4],std::vector<uint16_t>&h,std::vector<uint8_t>&at){const int N=259*259;if(in.size()<24)return false;memcpy(hdr,in.data(),16);uint32_t lh,la;memcpy(&lh,&in[16],4);memcpy(&la,&in[20],4);Bytes t(N*4);if(24ull+lh+la>in.size()||compression_decode_buffer(t.data(),N*2,&in[24],lh,nullptr,COMPRESSION_ZLIB)!=(size_t)N*2)return false;h.resize(N);for(int i=0;i<N;i++)h[i]=(uint16_t)(t[i]|t[N+i]<<8);for(int y=1;y<259;y++)h[y*259]=(uint16_t)(h[y*259]+h[(y-1)*259]);for(int y=0;y<259;y++)for(int x=1;x<259;x++)h[y*259+x]=(uint16_t)(h[y*259+x]+h[y*259+x-1]);
  if(compression_decode_buffer(t.data(),N*4,&in[24+lh],la,nullptr,COMPRESSION_ZLIB)!=(size_t)N*4)return false;at.resize(N*4);for(int i=0;i<N;i++)for(int c=0;c<4;c++)at[i*4+c]=t[c*N+i];return true;}
struct Opt{double q0=.75,q=.45,qFar=.4,fine=12,exact=4,near=15,step=.05,stepFar=.1;int sample=0,jobs=12;} O;
// ---- distance to an airport: the finest photos exist only there
static std::vector<std::pair<double,double>> apt;
static double aptKm(int L,uint32_t x,uint32_t y){const double s=tsz(L),e=(x+.5)*s,n=(y+.5)*s;double b=1e18;for(auto&a:apt){const double dx=std::max(0.,fabs(a.first-e)-s/2),dy=std::max(0.,fabs(a.second-n)-s/2);b=std::min(b,dx*dx+dy*dy);}return sqrt(b)/1000;}
struct Item{R r;std::string path;int kind=0;/*0 tile, 2 buildings, 3 lights*/};
static std::vector<std::array<double,3>> around;/*-around e,n,km: fine levels only there*/
static bool wanted(const R&a){if(around.empty()||a.typ==3||(a.typ<2&&a.L>=6))return true;const double s=tsz(a.L),e=(a.x+.5)*s+2030569.6,n=(a.y+.5)*s+141139.2;for(auto&c:around)if(hypot(e-c[0],n-c[1])<c[2]*1000+s*.71)return true;return false;}
static bool convert(const Item&it,Bytes&o){Bytes b;const R&a=it.r;if(!wanted(a))return false;if(a.typ==0&&a.L<=2&&aptKm(a.L,a.x,a.y)>O.fine)return false;/*40 cm a point can only be seen from below 500 m*/if(it.kind==2||it.kind==3){const size_t sz=it.kind==2?20:0;uint8_t head[32]={};Bytes all;uint32_t n=0;bool any=false;
    for(const char*sub:{"bld","brg"}){if(it.kind==3)sub="lights";if(!readAt(S+"/"+sub+"/"+it.path,b,0,0)||b.size()<32){if(it.kind==3)return false;continue;}uint32_t k;memcpy(&k,&b[4],4);const size_t rs=it.kind==2?sz:(k?(b.size()-32)/k:0);if(!k||b.size()<32+k*rs)continue;
      if(!any)memcpy(head,b.data(),32);else{float lo,hi,l2,h2;memcpy(&lo,head+24,4);memcpy(&hi,head+28,4);memcpy(&l2,&b[24],4);memcpy(&h2,&b[28],4);lo=std::min(lo,l2);hi=std::max(hi,h2);memcpy(head+24,&lo,4);memcpy(head+28,&hi,4);}
      any=true;n+=k;all.insert(all.end(),b.begin()+32,b.begin()+32+(long)(k*rs));if(it.kind==3)break;}
    if(!any)return false;memcpy(head+4,&n,4);o=pw::packRecords(head,32,all.data(),all.size()/n,n);return true;}
  if(!readAt(S+"/pak/"+F[a.file],b,a.off,a.size))return false;
  if(a.typ==0){Bytes p(528*528*4);if(!unastc(b.data(),528,p.data()))return false;o=pw::packPhoto(p.data(),a.L<=1?O.q0:a.L==2?O.q:O.qFar);return !o.empty();}
  const double km=aptKm(a.L,a.x,a.y);if(a.L==3&&km>O.near)return false;/*away from the airports one point every 3 m is enough*/
  if(a.L<=4&&km<=O.exact){o=b;return true;}/*what wheels may touch stays exact*/
  float hd[4];std::vector<uint16_t> h;std::vector<uint8_t> at;if(!geoRaw(b,hd,h,at))return false;const float st=(float)(a.L<=3?O.step:a.L<=5?O.stepFar:O.stepFar*2);const float range=hd[1]*65535;o=pw::packGround(hd,h,at,std::max(st,range/30000),4);return true;}
int main(int ac,char**av){@autoreleasepool{if(ac<3){fprintf(stderr,"packworld <large scenery> <small scenery> [-n tiles to try] [-q quality] [-q0 quality at airports] [-near km] [-exact km] [-fine km] [-around e,n,km ...] [-j threads]\n");return 2;}S=av[1];D=av[2];for(int i=3;i+1<ac;i+=2){const std::string k=av[i];const double v=atof(av[i+1]);if(k=="-n")O.sample=(int)v;else if(k=="-q")O.q=v;else if(k=="-q0")O.q0=v;else if(k=="-near")O.near=v;else if(k=="-exact")O.exact=v;else if(k=="-j")O.jobs=(int)v;else if(k=="-step")O.step=v;else if(k=="-stepfar")O.stepFar=v;else if(k=="-qfar")O.qFar=v;else if(k=="-fine")O.fine=v;else if(k=="-around"){std::array<double,3> c;if(sscanf(av[i+1],"%lf,%lf,%lf",&c[0],&c[1],&c[2])==3)around.push_back(c);}}
  FILE*f=fopen((S+"/index.bin").c_str(),"rb");uint32_t nf,nt;if(!f||fread(&nf,4,1,f)!=1||fread(&nt,4,1,f)!=1)return 1;for(uint32_t i=0;i<nf;i++){uint32_t l;if(fread(&l,4,1,f)!=1||l>4096)return 1;std::string s(l,0);if(fread(&s[0],1,l,f)!=l)return 1;F.push_back(s);}r.resize(nt);if(fread(r.data(),sizeof(R),nt,f)!=nt)return 1;fclose(f);
  {std::map<std::pair<int,int>,int> c;for(auto&a:r)if(a.typ==0&&a.L==0)c[{(int)(a.x>>4),(int)(a.y>>4)}]++;for(auto&k:c)if(k.second>=8)apt.push_back({(k.first.first+.5)*tsz(4),(k.first.second+.5)*tsz(4)});fprintf(stderr,"%zu squares of 819 m belong to airports\n",apt.size());}
  std::vector<Item> all;for(auto&a:r)all.push_back({a,"",0});
  for(int k:{2,3}){std::map<std::string,int> names;for(const char*sub:{"bld","brg","lights"}){if((k==3)!=!strcmp(sub,"lights"))continue;DIR*d=opendir((S+"/"+sub).c_str());if(!d)continue;while(auto*e=readdir(d)){int x,y;char ext[8];if(sscanf(e->d_name,"%d_%d.%3s",&x,&y,ext)==3&&!strcmp(ext,"bin"))names[e->d_name]=1;}closedir(d);}for(auto&n:names){Item it;it.kind=k;it.path=n.first;int x,y;sscanf(n.first.c_str(),"%d_%d",&x,&y);it.r={(uint8_t)k,(uint8_t)(k==2?5:7),0,(uint32_t)x,(uint32_t)y,0,0};all.push_back(it);}}
  /*neighbours together in the file: by size class, then along squares*/auto key=[](const R&a){const int s=std::max(0,9-(int)a.L);return std::make_tuple(a.L>=9?0:1,a.x>>s,a.y>>s,a.typ,a.L,a.y,a.x);};std::sort(all.begin(),all.end(),[&](const Item&a,const Item&b){return key(a.r)<key(b.r);});
  if(O.sample){std::mt19937 g(1);std::shuffle(all.begin(),all.end(),g);}const size_t total=all.size(),todo=O.sample?std::min<size_t>((size_t)O.sample,total):total;
  mkdir(D.c_str(),0755);mkdir((D+"/pak").c_str(),0755);std::vector<std::string> names;std::vector<R> out;int fd=-1;uint64_t at=0;std::mutex mx;std::atomic<size_t> next{0},bad{0};struct St{uint64_t in=0,out=0;size_t n=0,gone=0;};std::map<std::pair<int,int>,St> st;const double t0=CFAbsoluteTimeGetCurrent();const size_t B=O.sample?16:64;std::atomic<size_t> done{0};
  std::vector<std::thread> th;for(int j=0;j<O.jobs;j++)th.emplace_back([&]{for(size_t a;(a=next.fetch_add(B))<todo;){std::vector<std::pair<R,Bytes>> got;St loc;std::map<std::pair<int,int>,St> ls;for(size_t i=a;i<std::min(todo,a+B);i++){@autoreleasepool{Bytes o;const Item&it=all[i];auto&q=ls[{it.r.typ,it.r.L}];uint64_t in=it.r.size;if(it.kind){struct stat s;for(const char*sub:{"bld","brg","lights"})if((it.kind==3)==!strcmp(sub,"lights")&&!stat((S+"/"+sub+"/"+it.path).c_str(),&s))in+=(uint64_t)s.st_size;}q.in+=in;q.n++;if(convert(it,o)){q.out+=o.size();got.push_back({it.r,std::move(o)});}else{q.gone++;if(wanted(it.r)&&!(it.r.typ==1&&it.r.L==3)&&!(it.r.typ==0&&it.r.L<=2)&&it.kind==0)bad++;}}}
      std::lock_guard<std::mutex> l(mx);for(auto&k:ls){auto&q=st[k.first];q.in+=k.second.in;q.out+=k.second.out;q.n+=k.second.n;q.gone+=k.second.gone;}
      if(!O.sample){for(auto&g:got){if(fd<0||at>(1500ull<<20)){if(fd>=0)close(fd);char q[32];snprintf(q,32,"p%03zu.pak",names.size());names.push_back(q);fd=open((D+"/pak/"+q).c_str(),O_CREAT|O_TRUNC|O_WRONLY,0644);at=0;}R e=g.first;e.file=(uint16_t)(names.size()-1);e.size=(uint32_t)g.second.size();e.off=at;if(write(fd,g.second.data(),g.second.size())!=(ssize_t)g.second.size()){fprintf(stderr,"cannot write\n");_exit(1);}at+=g.second.size();out.push_back(e);}}
      const size_t d=done.fetch_add(std::min(todo,a+B)-a);if(!O.sample&&d/20000!=(d+B)/20000)fprintf(stderr,"%zu of %zu, %.0f min\n",d,todo,(CFAbsoluteTimeGetCurrent()-t0)/60);}});for(auto&t:th)t.join();if(fd>=0)close(fd);
  const double k=(double)total/todo;double si=0,so=0;for(auto&q:st){printf("%-9s level %2d  %7zu of %7.0f  %6.2f GB -> %6.2f GB  (%.0f -> %.0f kB each%s)\n",q.first.first==0?"photos":q.first.first==1?"ground":q.first.first==2?"buildings":"lights",q.first.second,q.second.n,q.second.n*k,q.second.in*k/1e9,q.second.out*k/1e9,q.second.in/1e3/q.second.n,q.second.out/1e3/std::max<size_t>(1,q.second.n-q.second.gone),q.second.gone?(", "+std::to_string(q.second.gone*100/q.second.n)+"% left out").c_str():"");si+=q.second.in*k;so+=q.second.out*k;}
  printf("all %.1f GB -> %.1f GB, %zu errors, %.0f s\n",si/1e9,so/1e9,bad.load(),CFAbsoluteTimeGetCurrent()-t0);
  if(!O.sample){FILE*o=fopen((D+"/index.tmp").c_str(),"wb");const uint32_t n1=(uint32_t)names.size(),n2=(uint32_t)out.size();fwrite(&n1,4,1,o);fwrite(&n2,4,1,o);for(auto&s:names){const uint32_t l=(uint32_t)s.size();fwrite(&l,4,1,o);fwrite(s.data(),1,l,o);}fwrite(out.data(),sizeof(R),out.size(),o);fclose(o);rename((D+"/index.tmp").c_str(),(D+"/index.bin").c_str());}
  return bad?1:0;}}
