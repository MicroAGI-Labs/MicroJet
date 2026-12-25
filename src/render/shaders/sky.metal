#include "common.h"
kernel void cs_transmittance(texture2d<float,access::write> o[[texture(0)]],constant Frame&f[[buffer(0)]],uint2 id[[thread_position_in_grid]]){
  float2 uv=(float2(id)+.5)/float2(o.get_width(),o.get_height());float H=sqrt(Rt*Rt-Rg*Rg),rho=H*uv.y,r=sqrt(rho*rho+Rg*Rg);float a=Rt-r,b=rho+H,d=a+uv.x*(b-a);float mu=d==0?1:clamp((H*H-rho*rho-d*d)/(2*r*d),-1.0,1.0);
  float3 t=0;const int N=48;float dt=d/N;for(int i=0;i<N;i++){float x=(i+.5)*dt;float h=sqrt(r*r+x*x+2*r*mu*x)-Rg;t+=medium(h,f).ext*dt;}o.write(float4(exp(-t),1),id);}
kernel void cs_multiscatter(texture2d<float,access::write> o[[texture(0)]],texture2d<float> T[[texture(1)]],constant Frame&f[[buffer(0)]],uint2 id[[thread_position_in_grid]]){
  float2 uv=float2(id)/float2(o.get_width()-1,o.get_height()-1);float mu=uv.x*2-1,h=max(.005,uv.y*uv.y*(Rt-Rg-.01));float3 sun=float3(sqrt(1-mu*mu),0,mu),p0=float3(0,0,Rg+h);
  float3 L=0,F=0;const int S=8;for(int i=0;i<S;i++)for(int j=0;j<S;j++){float th=2*PI*(i+.5)/S,c=1-2*(j+.5)/S,s=sqrt(1-c*c);float3 d=float3(cos(th)*s,sin(th)*s,c);
    float tg=raySph(p0,d,Rg),tt=raySph(p0,d,Rt);bool g=tg>0;float tm=g?tg:tt;const int N=20;float3 thr=1;float dt=tm/N;for(int k=0;k<N;k++){float3 p=p0+d*((k+.5)*dt);float r=length(p);Med m=medium(r-Rg,f);float3 st=exp(-m.ext*dt);float3 in=(1-st)/max(m.ext,1e-7);
      float ms=dot(p,sun)/r;float3 tr=raySph(p,sun,Rg)>0?float3(0):sunTr(T,r-Rg,ms);L+=thr*m.sca*tr*in/(4*PI);F+=thr*m.sca*in;thr*=st;}
    if(g){float3 p=p0+d*tg;float ms=dot(normalize(p),sun);L+=thr*sunTr(T,0,ms)*max(ms,0.0)*.25/PI;}}
  L/=S*S;F/=S*S;o.write(float4(L/(1-F),1),id);}
#include "skyfn.h"
kernel void cs_skyview(texture2d<float,access::write> o[[texture(0)]],texture2d<float> T[[texture(1)]],texture2d<float> M[[texture(2)]],constant Frame&f[[buffer(0)]],uint2 id[[thread_position_in_grid]]){
  float2 uv=(float2(id)+.5)/float2(o.get_width(),o.get_height());float h=max(f.camAbs.z*.001,.002),r=Rg+h;float hor=-acos(clamp(Rg/r,0.0,1.0));float v=1-uv.y;float lat=v>=.5?hor+sq((v-.5)*2)*(PI/2-hor):hor-sq((.5-v)*2)*(hor+PI/2);
  float az=uv.x*uv.x*PI;float2 s=normalize(f.sunDir.xy+1e-6);float2 dxy=float2(s.x*cos(az)-s.y*sin(az),s.y*cos(az)+s.x*sin(az));float3 d=float3(dxy*cos(lat),sin(lat));
  float3 p0=float3(0,0,r);float tg=raySph(p0,d,Rg),tt=raySph(p0,d,Rt);float tm=tg>0?tg:tt;const int N=40;float3 L=0,thr=1;float pt=0;
  float cs=dot(d,f.sunDir.xyz),cm=dot(d,f.moonDir.xyz);
  for(int k=0;k<N;k++){float t=tm*sq((k+1.0)/N),dt=t-pt;float3 p=p0+d*(pt+dt*.5);pt=t;float rr=length(p);Med m=medium(rr-Rg,f);float3 st=exp(-m.ext*dt);float3 in=(1-st)/max(m.ext,1e-7);
    float ms=dot(p,f.sunDir.xyz)/rr;float3 tr=raySph(p,f.sunDir.xyz,Rg)>0?float3(0):sunTr(T,rr-Rg,ms);
    float mm=dot(p,f.moonDir.xyz)/rr;float3 trm=raySph(p,f.moonDir.xyz,Rg)>0?float3(0):sunTr(T,rr-Rg,mm);
    float3 S=f.sunE.rgb*(tr*(m.ray*phR(cs)+m.mie*phM(cs))+msLUT(M,rr-Rg,ms)*m.sca)+f.moonE.rgb*(trm*(m.ray*phR(cm)+m.mie*phM(cm))+msLUT(M,rr-Rg,mm)*m.sca);
    L+=thr*S*in;thr*=st;}
  if(tg>0){float3 n=normalize(p0+d*tg);float ms=dot(n,f.sunDir.xyz);L+=thr*(f.sunE.rgb*sunTr(T,0,ms)*max(ms,0.0)*.12/PI);}
  o.write(float4(L,1),id);}
kernel void cs_aerial(texture3d<float,access::write> oS[[texture(0)]],texture3d<float,access::write> oT[[texture(1)]],texture2d<float> T[[texture(2)]],texture2d<float> M[[texture(3)]],texture2d_array<float> S[[texture(4)]],texture2d<float> C[[texture(5)]],constant Frame&f[[buffer(0)]],uint2 id[[thread_position_in_grid]]){
  uint W=oS.get_width(),H=oS.get_height(),D=oS.get_depth();float3 d=normalize(viewRay(f,(float2(id)+.5)/float2(W,H)));float h0=max(f.camAbs.z*.001,.002);float3 p0=float3(0,0,Rg+h0);float3 L=0,thr=1;float pt=0;float cs=dot(d,f.sunDir.xyz),cm=dot(d,f.moonDir.xyz);float j=ign(float2(id),f.frameIndex);
  float phr=phR(cs),phm=phM(cs),phrm=phR(cm),phmm=phM(cm);
  for(uint k=0;k<D;k++){float te=320.0*pow((k+1.0)/D,2.5);const int N=k<8?1:2;float dt=(te-pt)/N;for(int q=0;q<N;q++){float t=pt+(q+j)*dt;float3 p=p0+d*t;float rr=length(p),hh=rr-Rg;if(hh>99)continue;Med m=medium(hh,f);float3 st=exp(-m.ext*dt),in=(1-st)/max(m.ext,1e-7);float ms=dot(p,f.sunDir.xyz)/rr,mm=dot(p,f.moonDir.xyz)/rr;
      float3 Pm=d*t*1000;float sh=1;if(f.sunDir.z>-.05){sh=terrainSun(f,S,Pm);sh*=cloudShadow(f,C,Pm);}
      float3 tr=raySph(p,f.sunDir.xyz,Rg)>0?float3(0):sunTr(T,hh,ms);float3 trm=sunTr(T,hh,mm)*step(0.0,mm);
      float3 am=msLUT(M,hh,ms);/*below a closed cloud deck the haze is lit by grey cloud light, not by blue sky*/float ud=smoothstep(.6,.97,f.cloudCover)*(1-smoothstep(f.cloudBase-150,f.cloudBase+500,hh*1000));am=mix(am*mix(1.0,.6,f.cloudCover),float3(lum(am))*float3(.56,.59,.62),ud);float3 sR=mix(m.ray,float3(lum(m.ray)),ud*.75)+m.mie;
      float3 Sx=f.sunE.rgb*(sh*tr*(m.ray*phr+m.mie*phm)+am*sR)+f.moonE.rgb*(trm*(m.ray*phrm+m.mie*phmm)+msLUT(M,hh,mm)*m.sca);
      L+=thr*Sx*in;thr*=st;}
    pt=te;oS.write(float4(L*f.preExposure,1),uint3(id,k));oT.write(float4(thr,1),uint3(id,k));}}
