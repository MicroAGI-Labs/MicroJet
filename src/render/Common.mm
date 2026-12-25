#include "Common.h"
#include <fstream>
#include <sstream>
#include <set>
#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <sys/mman.h>
#include <execinfo.h>
#include <dlfcn.h>
#include <cxxabi.h>
#include <map>
#include <algorithm>
void lv95FromWgs(double lat,double lon,double&e,double&n){double p=(lat*3600-169028.66)/10000,l=(lon*3600-26782.5)/10000;
  e=2600072.37+211455.93*l-10938.51*l*p-0.36*l*p*p-44.54*l*l*l; n=1200147.07+308807.95*p+3745.25*l*l+76.63*p*p-194.56*l*l*p+119.79*p*p*p;}
void wgsFromLv95(double e,double n,double&lat,double&lon){ // Newton on the forward polynomial so the pair is exactly invertible
  double y=(e-2600000)/1e6,x=(n-1200000)/1e6; double l=2.6779094+4.728982*y+0.791484*y*x+0.1306*y*x*x-0.0436*y*y*y, p=16.9023892+3.238272*x-0.270978*y*y-0.002528*x*x-0.0447*y*y*x-0.0140*x*x*x; lat=p*100/36;lon=l*100/36;
  for(int i=0;i<4;i++){double e0,n0,e1,n1,e2,n2;const double h=1e-5;lv95FromWgs(lat,lon,e0,n0);lv95FromWgs(lat+h,lon,e1,n1);lv95FromWgs(lat,lon+h,e2,n2);double a=(e1-e0)/h,b=(e2-e0)/h,c=(n1-n0)/h,d=(n2-n0)/h,D=a*d-b*c;double de=e-e0,dn=n-n0;lat+=(de*d-b*dn)/D;lon+=(a*dn-c*de)/D;}}
double gridConvergenceDeg(double lat,double lon){double e0,n0,e1,n1;lv95FromWgs(lat,lon,e0,n0);lv95FromWgs(lat+1e-4,lon,e1,n1);return atan2(e1-e0,n1-n0)*180/M_PI;}
static std::string slurp(const std::string&p){std::ifstream f(p);if(!f)fprintf(stderr,"cannot read %s: %s\n",p.c_str(),strerror(errno));std::stringstream s;s<<f.rdbuf();return s.str();}
static void expand(const std::string&dir,const std::string&file,std::set<std::string>&seen,std::string&out){ if(!seen.insert(file).second)return;std::string p=file=="ShaderTypes.h"?dir+"/../"+file:dir+"/"+file;std::istringstream s(slurp(p));std::string l;int n=0;out+="#line 1 \""+file+"\"\n";
  while(std::getline(s,l)){n++;auto k=l.find("#include \"");if(k==0){std::string f=l.substr(10,l.find('"',10)-10);expand(dir,f,seen,out);out+="#line "+std::to_string(n+1)+" \""+file+"\"\n";}else if(l.find("#pragma once")==std::string::npos)out+=l+"\n";}}
id<MTLLibrary> Ctx::lib(const std::string&file){auto it=libs.find(file);if(it!=libs.end())return it->second;std::string src;std::set<std::string> seen;expand(shaderDir.empty()?root+"/src/render/shaders":shaderDir,file,seen,src);NSError*e=nil;MTLCompileOptions*o=[MTLCompileOptions new];o.languageVersion=MTLLanguageVersion3_2;o.mathMode=MTLMathModeFast;
  id<MTLLibrary> l=[dev newLibraryWithSource:@(src.c_str()) options:o error:&e];if(!l){fprintf(stderr,"SHADER %s\n%s\n",file.c_str(),e.localizedDescription.UTF8String);exit(3);}libs[file]=l;return l;}
id<MTLComputePipelineState> Ctx::cs(const std::string&file,const std::string&fn){auto k=file+":"+fn;auto it=cps.find(k);if(it!=cps.end())return it->second;NSError*e=nil;id<MTLFunction> f=[lib(file) newFunctionWithName:@(fn.c_str())];if(!f){fprintf(stderr,"no function %s\n",k.c_str());exit(3);}id<MTLComputePipelineState> p=[dev newComputePipelineStateWithFunction:f error:&e];if(!p){fprintf(stderr,"PIPE %s %s\n",k.c_str(),e.localizedDescription.UTF8String);exit(3);}cps[k]=p;return p;}
id<MTLRenderPipelineState> Ctx::rp(const std::string&file,const std::string&vs,const std::string&fs,std::vector<MTLPixelFormat> col,MTLPixelFormat depth,int blend,int samples){MTLRenderPipelineDescriptor*d=[MTLRenderPipelineDescriptor new];d.vertexFunction=[lib(file) newFunctionWithName:@(vs.c_str())];if(fs.size())d.fragmentFunction=[lib(file) newFunctionWithName:@(fs.c_str())];
  for(size_t i=0;i<col.size();i++){auto a=d.colorAttachments[i];a.pixelFormat=col[i];if(blend){a.blendingEnabled=YES;a.sourceRGBBlendFactor=MTLBlendFactorOne;a.sourceAlphaBlendFactor=MTLBlendFactorOne;a.destinationRGBBlendFactor=blend==1?MTLBlendFactorOneMinusSourceAlpha:MTLBlendFactorOne;a.destinationAlphaBlendFactor=a.destinationRGBBlendFactor;}}
  d.depthAttachmentPixelFormat=depth;d.rasterSampleCount=samples;NSError*e=nil;id<MTLRenderPipelineState> p=[dev newRenderPipelineStateWithDescriptor:d error:&e];if(!p){fprintf(stderr,"RPIPE %s/%s %s\n",vs.c_str(),fs.c_str(),e.localizedDescription.UTF8String);exit(3);}return p;}
void*bigAlloc(size_t n){if(n<(1u<<20))return malloc(n);void*p=mmap(nullptr,n,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANON,-1,0);if(p==MAP_FAILED)throw std::bad_alloc();return p;}
void bigFree(void*p,size_t n){if(n<(1u<<20))free(p);else munmap(p,n);}
std::shared_ptr<const uint8_t> mapFile(const std::string&f,size_t*n){const int fd=::open(f.c_str(),O_RDONLY);if(fd<0)return nullptr;struct stat s;void*p=fstat(fd,&s)||!s.st_size?MAP_FAILED:mmap(nullptr,(size_t)s.st_size,PROT_READ,MAP_PRIVATE,fd,0);::close(fd);if(p==MAP_FAILED)return nullptr;const size_t z=(size_t)s.st_size;if(n)*n=z;return {(const uint8_t*)p,[z](const uint8_t*q){munmap((void*)q,z);}};}
void Ctx::add(id<MTLAllocation> a){if(resid&&a)[resid addAllocation:a];}
void Ctx::forget(){if(resid){[resid removeAllAllocations];[resid commit];}}
void Ctx::memList(){std::map<std::string,std::pair<double,int>> m;double all=0;for(id a in resid.allAllocations){const double mb=[a allocatedSize]/1e6;all+=mb;char q[160];if([a conformsToProtocol:@protocol(MTLTexture)]){id<MTLTexture> t=a;snprintf(q,sizeof q,"texture %4dx%-4d x%d layers %d mips %d format %d",(int)t.width,(int)t.height,(int)t.depth,(int)t.arrayLength,(int)t.mipmapLevelCount,(int)t.pixelFormat);}else if([a conformsToProtocol:@protocol(MTLAccelerationStructure)])snprintf(q,sizeof q,"ray tracing structures");else{const NSString*l=[a label];if(l.length)snprintf(q,sizeof q,"buffer %s",l.UTF8String);else snprintf(q,sizeof q,"buffer of %.1f MB",mb<1?ceil(mb*10)/10:round(mb));}auto&e=m[q];e.first+=mb;e.second++;}
  std::vector<std::pair<double,std::string>> v;for(auto&k:m){char q[220];snprintf(q,sizeof q,"%8.1f MB %5d x %s",k.second.first,k.second.second,k.first.c_str());v.push_back({k.second.first,q});}std::sort(v.rbegin(),v.rend());fprintf(stderr,"graphics memory listed %.0f MB, in use by the program %.0f MB\n",all,dev.currentAllocatedSize/1e6);for(size_t i=0;i<v.size()&&i<60;i++)fprintf(stderr,"  %s\n",v[i].second.c_str());}
id<MTLTexture> Ctx::tex2D(MTLPixelFormat f,int w,int h,int mips,MTLTextureUsage u,int arr,MTLStorageMode sm,MTLTextureType force){MTLTextureDescriptor*d=[MTLTextureDescriptor new];d.pixelFormat=f;d.width=w;d.height=h;d.mipmapLevelCount=mips;d.usage=u;d.storageMode=sm;d.textureType=arr?MTLTextureType2DArray:MTLTextureType2D;if((int)force!=99)d.textureType=force;if(arr)d.arrayLength=arr;id<MTLTexture> t=[dev newTextureWithDescriptor:d];if(!t){fprintf(stderr,"texture alloc failed %d x %d x %d\n",w,h,arr);exit(3);}add(t);return t;}
id<MTLTexture> Ctx::tex3D(MTLPixelFormat f,int w,int h,int dd,int mips){MTLTextureDescriptor*d=[MTLTextureDescriptor new];d.textureType=MTLTextureType3D;d.pixelFormat=f;d.width=w;d.height=h;d.depth=dd;d.mipmapLevelCount=mips;d.usage=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;d.storageMode=MTLStorageModePrivate;id<MTLTexture> t=[dev newTextureWithDescriptor:d];add(t);return t;}
id<MTLBuffer> Ctx::buf(size_t n,const void*data){id<MTLBuffer> b=data?[dev newBufferWithBytes:data length:n options:MTLResourceStorageModeShared]:[dev newBufferWithLength:n options:MTLResourceStorageModeShared];{static const bool dbg=getenv("SKY_MEM");if(dbg&&n>4000000){void*s[3];char q[64];if(backtrace(s,3)>1){Dl_info i;if(dladdr(s[1],&i)&&i.dli_sname){int st;char*d=abi::__cxa_demangle(i.dli_sname,nullptr,nullptr,&st);snprintf(q,sizeof q,"%.0f MB made in %.40s",n/1e6,d?d:i.dli_sname);b.label=@(q);free(d);}}}}add(b);return b;}
