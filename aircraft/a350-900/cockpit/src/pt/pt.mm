// Small Metal ray-traced reference renderer for previews.  usage: pt scene.bin out.raw   (scene.bin written by pv.py)
#import <Metal/Metal.h>
#import <Foundation/Foundation.h>
#include <simd/simd.h>
#include <vector>
#include <cstdio>
struct Mat{ simd_float4 base,emis; float rough,metal,nscale,alpha; int tb,tr,tn,te; int kind,p0,p1,p2; };   // kind 1 = additive transparent display (HUD)
struct Params{ simd_float4 eye,r,u,f,sun,sunc; int W,H,spp,bounces; float exposureSky; int frame,nmat,ntex; simd_float4 lampPos[16],lampCol[16],lampDir[16]; int nl,pad0,pad1,pad2; };
static const char*SRC=R"METAL(
#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal; using namespace raytracing;
struct Mat{ float4 base,emis; float rough,metal,nscale,alpha; int tb,tr,tn,te; int kind,p0,p1,p2; };
struct Params{ float4 eye,r,u,f,sun,sunc; int W,H,spp,bounces; float exposureSky; int frame,nmat,ntex; float4 lampPos[16],lampCol[16],lampDir[16]; int nl,pad0,pad1,pad2; };
struct TexTab{ array<texture2d<float>,96> t [[id(0)]]; };
static uint pcg(thread uint&s){ s=s*747796405u+2891336453u; uint w=((s>>((s>>28u)+4u))^s)*277803737u; return (w>>22u)^w; }
static float rnd(thread uint&s){ return float(pcg(s)>>8)*(1.0/16777216.0); }
static float3 sky(float3 d,float4 sun,float k){ float h=d.z; float3 z=float3(.30,.42,.66),hz=float3(.80,.86,.93); float cl=.5+.5*sin(d.x*3.1+1.7*sin(d.y*2.3+d.z*4.))*cos(d.y*2.7+1.3*sin(d.x*3.7));  float3 s=mix(mix(hz,z,pow(saturate(h),.5)),float3(.95,.96,.98),.45*smoothstep(.45,.9,cl)*smoothstep(.03,.3,h)); float3 g=mix(float3(.30,.33,.30),float3(.50,.60,.72),exp(-max(-h,0.f)*9.)); float3 c=h>0?s:g;
  float a=saturate(dot(d,sun.xyz)); c+=float3(1.,.85,.65)*(.35*pow(a,8.f)+1.2*pow(a,90.f)); 
  if(h<0.f){ float2 q=d.xy/max(-h,.02f)*3.; float2 i=floor(q); float n=fract(sin(dot(i,float2(12.98,78.23)))*43758.5); c*=mix(1.f,.72f+.5f*n,saturate(-h*3.f)); }
  return c*k; }
static float3 cosHemi(float3 n,thread uint&s){ float a=6.2831853*rnd(s),z=1-2*rnd(s),r=sqrt(max(0.f,1-z*z)); return normalize(n+float3(r*cos(a),r*sin(a),z)+1e-5); }
kernel void pt(uint2 gid[[thread_position_in_grid]],constant uint&y0[[buffer(10)]],constant Params&P[[buffer(0)]],const device packed_float3*pos[[buffer(1)]],const device packed_float3*nrm[[buffer(2)]],const device packed_float2*uv[[buffer(3)]],const device uint*idx[[buffer(4)]],const device ushort*tm[[buffer(5)]],const device Mat*M[[buffer(6)]],device float4*out[[buffer(7)]],primitive_acceleration_structure as[[buffer(8)]],constant TexTab&T[[buffer(9)]]){
  uint2 id=gid+uint2(0,y0); constexpr sampler S(filter::linear,mip_filter::linear,address::repeat,max_anisotropy(16)); uint s=(id.x*1973u+id.y*9277u+uint(P.frame)*26699u)|1u; pcg(s); float3 acc=0; intersector<triangle_data> I; I.assume_geometry_type(geometry_type::triangle); I.force_opacity(forced_opacity::opaque);
  for(int q=0;q<P.spp;q++){ float2 j=(float2(id)+float2(rnd(s),rnd(s)))/float2(P.W,P.H)*2-1; ray r; r.origin=P.eye.xyz; r.direction=normalize(P.f.xyz+P.r.xyz*j.x-P.u.xyz*j.y); r.min_distance=.02; r.max_distance=1e5; float3 th=1,L=0; bool spec=true; int pass=0; float cone=length(P.u.xyz)*2/P.H, dist=0;
    for(int b=0;b<=P.bounces;b++){ auto h=I.intersect(r,as); if(h.type==intersection_type::none){ L+=th*sky(r.direction,P.sun,P.exposureSky); break; }
      uint t=h.primitive_id; uint3 k=uint3(idx[t*3],idx[t*3+1],idx[t*3+2]); float2 w=h.triangle_barycentric_coord; float3 bc=float3(1-w.x-w.y,w); float3 A=pos[k.x],B=pos[k.y],C=pos[k.z]; float3 N=normalize(float3(nrm[k.x])*bc.x+float3(nrm[k.y])*bc.y+float3(nrm[k.z])*bc.z); float3 Ng=normalize(cross(B-A,C-A)); float2 u0=uv[k.x],u1=uv[k.y],u2=uv[k.z],U=u0*bc.x+u1*bc.y+u2*bc.z; Mat m=M[tm[t]];
      dist+=h.distance; float3 p=r.origin+r.direction*h.distance; float uvd=sqrt(abs((u1-u0).x*(u2-u0).y-(u2-u0).x*(u1-u0).y)/max(length(cross(B-A,C-A)),1e-12)); float foot=dist*cone*uvd*(b==0?1.:3.); 
      auto lod=[&](int i){ return log2(max(foot*sqrt(float(T.t[i].get_width())*float(T.t[i].get_height())),1e-6))-.35; };
      float3 base=m.base.rgb; if(m.tb>=0)base*=T.t[m.tb].sample(S,U,level(lod(m.tb))).rgb; float3 em=m.emis.rgb; if(m.te>=0){float4 e=T.t[m.te].sample(S,U,level(lod(m.te))); em*=e.rgb;}
      if(m.kind==1){ L+=th*em; r.origin=p+r.direction*1e-4; r.min_distance=0; if(++pass<12)b--; continue; }
      if(m.alpha<1&&rnd(s)>m.alpha+.9*pow(1-abs(dot(r.direction,N)),5.f)*(1-m.alpha)){ r.origin=p+r.direction*1e-4; r.min_distance=0; if(++pass<12)b--; continue; }
      float3 v=-r.direction; if(dot(Ng,v)<0)Ng=-Ng; if(dot(N,v)<0){ N=-N; if(dot(N,Ng)<0)N=Ng; } float ro=m.rough,me=m.metal,ao=1; if(m.tr>=0){float3 q3=T.t[m.tr].sample(S,U,level(lod(m.tr))).rgb; ro*=q3.g; me*=q3.b;}
      if(m.tn>=0){ float2 d1=u1-u0,d2=u2-u0; float det=d1.x*d2.y-d2.x*d1.y; if(abs(det)>1e-14){ float3 t3=((B-A)*d2.y-(C-A)*d1.y)/det; float3 bt=((C-A)*d1.x-(B-A)*d2.x)/det; t3=normalize(t3-N*dot(t3,N)); float hs=dot(cross(N,t3),bt)<0?-1:1; float3 b3=cross(N,t3)*hs; float3 n=T.t[m.tn].sample(S,U,level(lod(m.tn))).xyz*2-1; n.xy*=m.nscale; float3 n2=normalize(t3*n.x-b3*n.y*-1.+N*n.z); if(dot(n2,v)>.02)N=n2; } }
      ro=clamp(ro,.045f,1.f); L+=th*em*(b==0||spec?1.:1.); float3 F0=mix(float3(.04),base,me),df=base*(1-me); float nv=max(dot(N,v),1e-3); float a2=pow(ro,4.f);
      auto brdf=[&](float3 l){ float nl=dot(N,l); if(nl<=0)return float3(0); float3 H=normalize(l+v); float nh=saturate(dot(N,H)); float d=nh*nh*(a2-1)+1; float D=a2/(3.14159*d*d); float gk=ro*ro*.5; float G=.25/((nv*(1-gk)+gk)*(nl*(1-gk)+gk)); float3 F=F0+(1-F0)*pow(1-saturate(dot(H,v)),5.f); return (df*(1-F)/3.14159+min(D*G,60.f)*F)*nl; };
      // sun + lamps
      { float3 l=normalize(P.sun.xyz+.0047*float3(rnd(s)-.5,rnd(s)-.5,rnd(s)-.5)*2); float3 f=brdf(l); if(any(f>0)&&dot(Ng,l)>0){ ray z; z.origin=p+Ng*2e-4; z.direction=l; z.min_distance=0; z.max_distance=1e5; float3 vis=1; for(int g=0;g<4;g++){ auto o=I.intersect(z,as); if(o.type==intersection_type::none)break; Mat om=M[tm[o.primitive_id]]; if(om.alpha<1||om.kind==1){ vis*=(1-om.alpha*(om.kind!=1)); z.origin+=z.direction*(o.distance+1e-4);} else {vis=0;break;} } L+=th*f*P.sunc.rgb*vis; } }
      if(P.nl>0){ int i=min(int(rnd(s)*P.nl),P.nl-1); float3 lp=P.lampPos[i].xyz+.03*float3(rnd(s)-.5,rnd(s)-.5,0); float3 d=lp-p; float d2=dot(d,d),dl=sqrt(d2); float3 l=d/dl; float cd=dot(-l,P.lampDir[i].xyz); float sp=smoothstep(P.lampDir[i].w,mix(P.lampDir[i].w,1.f,.5f),cd); float3 f=brdf(l)*sp; if(any(f>0)&&dot(Ng,l)>0){ ray z; z.origin=p+Ng*2e-4; z.direction=l; z.min_distance=0; z.max_distance=max(dl-.05,.001); intersector<triangle_data> Y; Y.accept_any_intersection(true); if(Y.intersect(z,as).type==intersection_type::none) L+=th*f*P.lampCol[i].rgb/max(d2,.01f)*P.nl; } }
      // next direction
      float3 Fr=F0+(max(float3(1-ro),F0)-F0)*pow(1-nv,5.f); float ps=clamp(max(Fr.x,max(Fr.y,Fr.z)),.08f,1.f); if(me>.9)ps=1; float3 d;
      if(rnd(s)<ps){ float e1=rnd(s),e2=rnd(s); float ct=sqrt((1-e1)/(1+(a2-1)*e1)),st=sqrt(max(0.f,1-ct*ct)),ph=6.2831853*e2; float3 up=abs(N.z)<.9?float3(0,0,1):float3(1,0,0); float3 tx=normalize(cross(up,N)),ty=cross(N,tx); float3 H=normalize(tx*st*cos(ph)+ty*st*sin(ph)+N*ct); d=reflect(-v,H); if(dot(d,Ng)<=0)break; th*=Fr/ps; spec=true; }
      else { d=cosHemi(N,s); if(dot(d,Ng)<=0)break; th*=df*(1-Fr)/(1-ps); spec=false; }
      if(b>2){ float pc=min(.95f,max(th.x,max(th.y,th.z))); if(rnd(s)>pc)break; th/=pc; }
      r.origin=p+Ng*2e-4; r.direction=d; r.min_distance=0; }
    acc+=min(L,float3(P.frame>=0?24.:1e9)); }
  out[id.y*P.W+id.x]+=float4(acc/P.spp,1); }
)METAL";
#include "../../../../../src/core/GpuGuard.h"
int main(int c,char**v){ @autoreleasepool{ gpuguard::exclusive(20); NSData*D=[NSData dataWithContentsOfFile:@(v[1])]; const uint8_t*p=(const uint8_t*)D.bytes; int h[8]; memcpy(h,p,32); p+=32; int nv=h[0],nt=h[1],nm=h[2],nx=h[3],passes=h[4]; Params P; memcpy(&P,p,sizeof P); p+=sizeof P;
  id<MTLDevice> d=MTLCreateSystemDefaultDevice(); id<MTLCommandQueue> q=[d newCommandQueue]; NSError*er=nil; auto B=[&](size_t n){id<MTLBuffer> b=[d newBufferWithBytes:p length:n options:MTLResourceStorageModeShared];p+=(n+15)/16*16;return b;};
  id<MTLBuffer> bp=B(nv*12ul),bn=B(nv*12ul),bu=B(nv*8ul),bi=B(nt*12ul),bm=B(nt*2ul),bM=B(nm*sizeof(Mat)); std::vector<id<MTLTexture>> tx; id<MTLCommandBuffer> cb=[q commandBuffer]; id<MTLBlitCommandEncoder> be=[cb blitCommandEncoder];
  for(int i=0;i<nx;i++){ int t[4]; memcpy(t,p,16); p+=16; MTLTextureDescriptor*x=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:t[2]?MTLPixelFormatRGBA8Unorm_sRGB:MTLPixelFormatRGBA8Unorm width:t[0] height:t[1] mipmapped:YES]; x.usage=MTLTextureUsageShaderRead; id<MTLTexture> z=[d newTextureWithDescriptor:x]; [z replaceRegion:MTLRegionMake2D(0,0,t[0],t[1]) mipmapLevel:0 withBytes:p bytesPerRow:t[0]*4]; p+=(size_t)t[0]*t[1]*4; if(z.mipmapLevelCount>1)[be generateMipmapsForTexture:z]; tx.push_back(z); }
  [be endEncoding]; gpuguard::begin(); [cb commit]; [cb waitUntilCompleted]; gpuguard::end();
  MTLAccelerationStructureTriangleGeometryDescriptor*g=[MTLAccelerationStructureTriangleGeometryDescriptor descriptor]; g.vertexBuffer=bp; g.vertexStride=12; g.vertexFormat=MTLAttributeFormatFloat3; g.indexBuffer=bi; g.indexType=MTLIndexTypeUInt32; g.triangleCount=nt; g.opaque=YES; MTLPrimitiveAccelerationStructureDescriptor*a=[MTLPrimitiveAccelerationStructureDescriptor descriptor]; a.geometryDescriptors=@[g]; auto sz=[d accelerationStructureSizesWithDescriptor:a]; id<MTLAccelerationStructure> as=[d newAccelerationStructureWithSize:sz.accelerationStructureSize]; id<MTLBuffer> sc=[d newBufferWithLength:sz.buildScratchBufferSize options:MTLResourceStorageModePrivate]; cb=[q commandBuffer]; auto ae=[cb accelerationStructureCommandEncoder]; [ae buildAccelerationStructure:as descriptor:a scratchBuffer:sc scratchBufferOffset:0]; [ae endEncoding]; gpuguard::begin(); [cb commit]; [cb waitUntilCompleted]; gpuguard::end(); gpuguard::pace(cb.GPUEndTime-cb.GPUStartTime);
  MTLCompileOptions*co=[MTLCompileOptions new]; id<MTLLibrary> lib=[d newLibraryWithSource:@(SRC) options:co error:&er]; if(!lib){ fprintf(stderr,"%s\n",er.localizedDescription.UTF8String); return 1; } id<MTLFunction> fn=[lib newFunctionWithName:@"pt"]; id<MTLComputePipelineState> ps=[d newComputePipelineStateWithFunction:fn error:&er]; if(!ps){fprintf(stderr,"%s\n",er.localizedDescription.UTF8String);return 1;}
  id<MTLArgumentEncoder> an=[fn newArgumentEncoderWithBufferIndex:9]; id<MTLBuffer> ab=[d newBufferWithLength:an.encodedLength options:0]; [an setArgumentBuffer:ab offset:0]; for(int i=0;i<96;i++)[an setTexture:tx[i<nx?i:0] atIndex:i];
  id<MTLBuffer> out=[d newBufferWithLength:(size_t)P.W*P.H*16 options:0]; memset(out.contents,0,out.length);
  // one sample per pixel and pass, in horizontal bands whose height adapts to ~90 ms per command buffer: the desktop always gets the GPU in between
  double worst=0,total=0; int rows=16; for(int f=0;f<passes;f++) for(uint32_t y=0;y<(uint32_t)P.H;){ @autoreleasepool{ P.frame=f; uint32_t n=std::min<uint32_t>(rows,P.H-y); gpuguard::begin(); cb=[q commandBuffer]; auto e=[cb computeCommandEncoder]; [e setComputePipelineState:ps]; [e setBytes:&P length:sizeof P atIndex:0]; [e setBytes:&y length:4 atIndex:10];
    id<MTLBuffer> bb[]={bp,bn,bu,bi,bm,bM,out}; for(int i=0;i<7;i++)[e setBuffer:bb[i] offset:0 atIndex:i+1]; [e setAccelerationStructure:as atBufferIndex:8]; [e setBuffer:ab offset:0 atIndex:9]; for(auto&t:tx)[e useResource:t usage:MTLResourceUsageRead]; [e useResource:as usage:MTLResourceUsageRead];
    [e dispatchThreads:MTLSizeMake(P.W,n,1) threadsPerThreadgroup:MTLSizeMake(8,8,1)]; [e endEncoding]; [cb commit]; [cb waitUntilCompleted]; gpuguard::end(); if(cb.error){fprintf(stderr,"%s\n",cb.error.localizedDescription.UTF8String);return 1;}
    double g=cb.GPUEndTime-cb.GPUStartTime; worst=std::max(worst,g); total+=g; gpuguard::pace(g); y+=n; double k=.09/std::max(g,1e-4); rows=std::max(8,std::min(P.H,(int)(rows*std::min(2.,std::max(.25,k))))); } }
  printf("pt: %.1f s gpu, longest command buffer %.0f ms\n",total,worst*1000);
  [[NSData dataWithBytesNoCopy:out.contents length:out.length freeWhenDone:NO] writeToFile:@(v[2]) atomically:NO]; } return 0; }
