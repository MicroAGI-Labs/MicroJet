#include "common.h"
// Temporal anti-aliasing + upscaling. Input: jittered HDR frame at render size. History: display size, tone-weighted, alpha = accumulated sample weight.
struct TaaPc{float2 inSize,outSize,jitter;float expRatio;uint reset;float nearP,calm;};
inline float3 toY(float3 c){return float3(.25*c.r+.5*c.g+.25*c.b,.5*(c.r-c.b),-.25*c.r+.5*c.g-.25*c.b);}
inline float3 fromY(float3 c){float t=c.x-c.z;return float3(t+c.y,c.x+c.z,t-c.y);}
inline float3 tmi(float3 c){return c/(1+max(c.r,max(c.g,c.b)));}
inline float3 tmo(float3 c){return c/max(1-max(c.r,max(c.g,c.b)),1.0/600);}
inline float4 histCR(texture2d<float> h,float2 uv,float2 sz){float2 p=uv*sz,c=floor(p-.5)+.5,f=p-c;float2 w0=f*(-.5+f*(1-.5*f)),w1=1+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2-1.5*f)),w3=f*f*(-.5+.5*f),w12=w1+w2;float2 t0=(c-1)/sz,t3=(c+2)/sz,t12=(c+w2/w12)/sz;
  float4 r=h.sample(sLin,float2(t12.x,t0.y))*w12.x*w0.y+h.sample(sLin,float2(t0.x,t12.y))*w0.x*w12.y+h.sample(sLin,t12)*w12.x*w12.y+h.sample(sLin,float2(t3.x,t12.y))*w3.x*w12.y+h.sample(sLin,float2(t12.x,t3.y))*w12.x*w3.y;float k=w12.x*w0.y+w0.x*w12.y+w12.x*w12.y+w3.x*w12.y+w12.x*w3.y;return max(r/k,0.0);}
// The internal resolution changed: light, reflections and clouds that were built up over many pictures go over to the new size (else everything lit by them would start again from noise: a flash, worst in the cabin).
kernel void cs_carry(texture2d<float> s[[texture(0)]],texture2d<float,access::write> o[[texture(1)]],constant uint&pt[[buffer(0)]],uint2 id[[thread_position_in_grid]]){float2 uv=(float2(id)+.5)/float2(o.get_width(),o.get_height());o.write(pt?s.sample(sPt,uv):s.sample(sLin,uv),id);}
inline float3 sq3(float3 a){return a*a;}
// The small picture made ready once for cs_taau, which looks at each of its points many times: tone-weighted YCoCg, a = root of the depth (keeps the order and fits into 16 bit)
kernel void cs_taaprep(texture2d<float,access::write> o[[texture(0)]],texture2d<float> C[[texture(1)]],texture2d<float> D[[texture(2)]],uint2 id[[thread_position_in_grid]]){float3 c=C.read(id).rgb;c=select(c,float3(0),!isfinite(c));o.write(float4(toY(tmi(max(c,0.0))),sqrt(D.read(id).r)),id);}
kernel void cs_taau(texture2d<float> C[[texture(0)]],texture2d<float> D[[texture(1)]],texture2d<float> M[[texture(2)]],texture2d<float> H[[texture(3)]],texture2d<float,access::write> Ho[[texture(4)]],texture2d<float,access::write> O[[texture(5)]],texture2d<float> A[[texture(6)]],texture2d<float> P[[texture(7)]],constant TaaPc&p[[buffer(0)]],uint2 id[[thread_position_in_grid]]){
  if(any(float2(id)>=p.outSize))return;float2 uv=(float2(id)+.5)/p.outSize;float2 x=uv*p.inSize;int2 mx=int2(p.inSize)-1;float2 xj=x+p.jitter;int2 i0=int2(floor(xj));float up=p.outSize.x/p.inSize.x;
  float3 m1=0,m2=0,mn=1e9,mxc=-1e9,acc=0;float zb=-1;int2 zi=i0;/*the weights are products of one factor for the column and one for the row*/const float2 e0=float2(i0)+.5-p.jitter-x;const float3 ax=sq3(e0.x+float3(-1,0,1)),ay=sq3(e0.y+float3(-1,0,1)),rx=exp(-2.2*ax),ry=exp(-2.2*ay),gx=exp(-.6*ax),gy=exp(-.6*ay);
  const float wmax=exp(-2.0*up*up*(min(ax.x,min(ax.y,ax.z))+min(ay.x,min(ay.y,ay.z)))),W=(rx.x+rx.y+rx.z)*(ry.x+ry.y+ry.z),sw=(gx.x+gx.y+gx.z)*(gy.x+gy.y+gy.z);
  for(int j=0;j<3;j++)for(int i=0;i<3;i++){const int2 q=clamp(i0+int2(i-1,j-1),int2(0),mx);const float4 v=C.read(uint2(q));const float3 c=v.rgb;acc+=c*(rx[i]*ry[j]);const float3 cg=c*(gx[i]*gy[j]);m1+=cg;m2+=c*cg;mn=min(mn,c);mxc=max(mxc,c);if(v.a>zb){zb=v.a;zi=q;}}
  float3 cur=acc/W;m1/=sw;m2/=sw;float3 sd=sqrt(max(m2-m1*m1,0.0));float2 mv=M.read(uint2(zi)).xy;float2 hu=uv+mv;float spd=length(mv*p.outSize);
  float4 h=histCR(H,hu,p.outSize);bool ok=p.reset==0&&all(hu>0)&&all(hu<1)&&all(isfinite(h));float3 res=cur;float wa=.35;
  if(ok){float3 hl=tmo(h.rgb)*p.expRatio;float3 hy=toY(tmi(hl));float gam=mix(1.75,1.0,saturate(spd*.12));float3 lo=max(mn,m1-gam*sd),hi=min(mxc,m1+gam*sd);lo=min(lo,cur);hi=max(hi,cur);
    // clip towards the neighbourhood centre
    float3 ce=(lo+hi)*.5,ex=(hi-lo)*.5+1e-4;float3 v=hy-ce,a=abs(v/ex);float k=max(a.x,max(a.y,a.z));float3 hc=k>1?ce+v/k:hy;float rej=saturate((k-1)*.6);
    // Outside skin of the aircraft: gaps around flaps, slats and doors are narrower than a picture point and are hit only now and then. What was seen of them must not be thrown away each time, or their edges look torn.
    if(k>1){float own=abs(A.read(uint2(zi)).a*255-5)<.5?.82*(1-smoothstep(.7,7.0,spd)):0;
      // Scenery far away: roofs, trees and field edges smaller than a picture point are hit only by some of the shifted samples. Thrown away and found again every few pictures they glitter, even when nothing moves. Kept, unless something nearer (wing, window frame) was in front of them a picture ago.
      if(p.calm>0){const float mt=A.read(uint2(zi)).a*255,zr=D.read(uint2(zi)).r,dz=p.nearP/max(zr,1e-9);if(zr>0&&mt>.5&&mt<4.5&&abs(mt-2)>.5&&dz>250){float pz=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)pz=max(pz,P.sample(sPt,hu+float2(i,j)*1.5/p.inSize).r);if(pz<zr*1.6)own=p.calm*smoothstep(250.0,700.0,dz)*(1-smoothstep(1.5,9.0,spd));}}
      hc=mix(hc,hy,own);rej*=1-own;}
    float wh=min(h.a,mix(14.0,7.0,saturate(spd*.05)))*(1-.75*rej);float wc=max(wmax,.03);res=(hc*wh+cur*wc)/(wh+wc);wa=min(wh+wc,16.0);}
  float3 t=clamp(fromY(res),0.0,.9985);Ho.write(float4(t,wa),id);O.write(float4(tmo(t),1),id);}
