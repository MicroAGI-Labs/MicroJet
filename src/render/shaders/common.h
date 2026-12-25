#pragma once
#include "ShaderTypes.h"
#include <metal_raytracing>
using namespace raytracing;
constexpr sampler sLin(filter::linear, address::clamp_to_edge);
constexpr sampler sLinM(filter::linear, mip_filter::linear, address::clamp_to_edge);
constexpr sampler sAniso(filter::linear, mip_filter::linear, address::clamp_to_edge, max_anisotropy(8));
constexpr sampler sRep(filter::linear,mip_filter::linear,address::repeat,max_anisotropy(8));
constexpr sampler sRep3(filter::linear, mip_filter::linear, address::repeat);
constexpr sampler sPt(filter::nearest, address::clamp_to_edge);
constexpr sampler sCmp(filter::linear, address::clamp_to_edge, compare_func::greater_equal);
constant float PI=3.14159265359;
constant float RE=6371000.0;
inline float sq(float x){return x*x;}
inline float lum(float3 c){return dot(c,float3(.2126,.7152,.0722));}
inline float hash1(uint n){n=(n<<13)^n;n=n*(n*n*15731u+789221u)+1376312589u;return float(n&0x7fffffffu)/float(0x7fffffff);}
inline uint pcg(uint v){uint s=v*747796405u+2891336453u;uint w=((s>>((s>>28u)+4u))^s)*277803737u;return (w>>22u)^w;}
inline float2 hash22(float2 p){float3 q=fract(float3(p.xyx)*float3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
inline float hash12(float2 p){float3 q=fract(float3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
inline float ign(float2 p,uint f){p+=5.588238*float(f%64u);return fract(52.9829189*fract(dot(p,float2(.06711056,.00583715))));}
inline float3x3 basisOf(float3 n){float s=n.z>=0?1:-1;float a=-1/(s+n.z),b=n.x*n.y*a;return float3x3(float3(1+s*n.x*n.x*a,s*b,-s*n.x),float3(b,s+n.y*n.y*a,-n.y),n);}
inline float2 octE(float3 n){n/=abs(n.x)+abs(n.y)+abs(n.z);float2 o=n.z>=0?n.xy:(1-abs(n.yx))*select(float2(-1),float2(1),n.xy>=0);return o*.5+.5;}
inline float3 octD(float2 e){e=e*2-1;float3 n=float3(e,1-abs(e.x)-abs(e.y));float t=saturate(-n.z);n.xy+=select(float2(t),float2(-t),n.xy>=0);return normalize(n);}
// view ray for uv in [0,1], y down.  P = ray * near/depth
// 0 on a runway and its taxiways, 1 away from the airfield strips: only aprons and towns are lit at night
inline float litGround(constant Frame&f,float2 p){float k=1;for(int i=0;i<8;i++){float2 a=f.rwy[i].xy,b=f.rwy[i].zw-a,q=p-a;float L2=max(dot(b,b),1.0);float t=clamp(dot(q,b)/L2,0.0,1.0);k=min(k,smoothstep(150.0,240.0,length(q-b*t)));}return k;}
inline float3 viewRay(constant Frame&f,float2 uv){float2 n=float2(uv.x*2-1,1-uv.y*2);return f.fwd.xyz+f.right.xyz*(n.x*f.right.w)+f.up.xyz*(n.y*f.up.w);}
inline float2 projUV(float4 c){float2 n=c.xy/c.w;return float2(n.x*.5+.5,.5-n.y*.5);}
// Aerial photos are printed with lifted shadows and little contrast. Back to reflectance: woods .03-.05, meadows .08-.15, concrete .3 and more; more colour in the greens and roofs, concrete neutral
inline float3 orthoAlb(float3 c){float l=max(dot(c,float3(.2126,.7152,.0722)),1e-4);float t=l<.36?.36*pow(l/.36,1.30):.36+(l-.36)/(1+(l-.36)*1.1);c*=t/l;return max(mix(float3(t),c,(1.0+.26*smoothstep(.02,.18,(c.g-c.r)/t)+.18*smoothstep(.25,.6,(c.r-c.g)/t))*mix(1.0,.70,smoothstep(.22,.55,t))),0.0);}
inline float curv(float2 xy){return dot(xy,xy)/(2*RE);}
// ---------------- atmosphere (km) -----------------------------------------------------------------
constant float Rg=6371.0, Rt=6471.0;
struct Med{float3 sca,ext;float3 ray;float mie;};
inline Med medium(float h,constant Frame&f){Med m;float r=exp(-max(h,0.0)/8.0),mi=exp(-max(h,0.0)/1.2)*f.haze,o=max(0.0,1-abs(h-25)/15);
  float bl=f.fogDensity*exp(-max(h-f.fogHeight,0.0)/.12)*(h<f.fogHeight+1?1:0);
  m.ray=float3(5.802,13.558,33.1)*1e-3*r;m.mie=3.996e-3*mi+bl;m.sca=m.ray+m.mie;m.ext=m.ray+4.44e-3*mi+bl+float3(.65,1.881,.085)*1e-3*o;return m;}
inline float2 trUV(float r,float mu){float H=sqrt(Rt*Rt-Rg*Rg),rho=sqrt(max(0.0,r*r-Rg*Rg));float d=max(0.0,-r*mu+sqrt(max(0.0,r*r*(mu*mu-1)+Rt*Rt)));float a=Rt-r,b=rho+H;return float2((d-a)/(b-a),rho/H);}
inline float3 sunTr(texture2d<float> T,float h,float mu){float r=Rg+clamp(h,.001,99.9);float mh=-sqrt(max(0.0,1-sq(Rg/r)));/*horizon seen from this height*/return T.sample(sLin,trUV(r,max(mu,mh))).rgb*smoothstep(mh-.0055,mh+.0045,mu);}
inline float phR(float c){return 3/(16*PI)*(1+c*c);}
inline float phHG(float c,float g){float d=1+g*g-2*g*c;return (1-g*g)/(4*PI*d*sqrt(d));}
inline float phM(float c){return mix(phHG(c,.8),phHG(c,.35),.25);}
inline float raySph(float3 o,float3 d,float R){float b=dot(o,d),c=dot(o,o)-R*R,D=b*b-c;if(D<0)return -1;D=sqrt(D);float t0=-b-D,t1=-b+D;return t0>0?t0:(t1>0?t1:-1);}
inline float2 skyUV(float3 d,float h,float3 sun){ // non-linear latitude around the horizon
  float r=Rg+h;float hor=-acos(clamp(Rg/r,0.0,1.0));float lat=asin(clamp(d.z,-1.0,1.0));float v;
  if(lat>=hor){float t=(lat-hor)/(PI/2-hor);v=.5+.5*sqrt(t);}else{float t=(hor-lat)/(hor+PI/2);v=.5-.5*sqrt(t);}
  float2 a=normalize(d.xy+1e-6),s=normalize(sun.xy+1e-6);float c=clamp(dot(a,s),-1.0,1.0);return float2(sqrt(acos(c)/PI),1-v);}
inline float3 skyLUT(texture2d<float> S,float3 d,constant Frame&f){float n=f.night*f.night; // airglow, integrated starlight and the towns' glow near the horizon
  return S.sample(sLin,skyUV(d,max(f.camAbs.z*.001,.002),f.sunDir.xyz)).rgb+n*(float3(.40,.60,1.0)*8.5e-6+float3(1.0,.70,.46)*1.3e-5*exp(-abs(d.z)*7.0)*exp(-f.camAbs.z/6000));}
