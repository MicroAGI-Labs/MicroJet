#include "common.h"
#include "skyfn.h"
// Contrails, vortices, spray, tyre smoke and jet heat haze: soft volumes with a Gaussian cross-section, integrated exactly along the view ray
// (no billboards: the camera can fly through them and they meet the ground and the aircraft softly). Rain and snow in the air.
struct VV{float4 pos[[position]];uint id[[flat]];};
inline float4 projV(constant Frame&f,float3 P){return f.viewProjJ*float4(P,1);}
vertex VV vs_vapor(uint vid[[vertex_id]],uint iid[[instance_id]],constant Frame&f[[buffer(0)]],const device Vapor*L[[buffer(1)]]){
  Vapor v=L[iid];float3 A=float3(v.a),B=float3(v.b);bool pf=v.kind==1||v.kind==3;if(pf)B=A;A.z-=curv(A.xy);B.z-=curv(B.xy);float ra=v.ra,rb=pf?v.ra:v.rb;VV o;o.id=iid;o.pos=float4(0,0,-1,1);
  float za=dot(A,f.fwd.xyz),zb=dot(B,f.fwd.xyz);const float zn=.4;if(za<zn&&zb<zn){if(max(za+2*ra,zb+2*rb)<zn)return o;float3 m=za>zb?A:B;A=B=m+f.fwd.xyz*(zn-max(za,zb));ra=rb=max(ra,rb);}
  else if(za<zn){float t=(zn-za)/(zb-za);A=mix(A,B,t);ra=mix(ra,rb,t);}else if(zb<zn){float t=(zn-zb)/(za-zb);B=mix(B,A,t);rb=mix(rb,ra,t);}
  float4 ca=projV(f,A),cb=projV(f,B);float2 S=f.renderSize*.5;float2 pa=ca.xy/ca.w*S,pb=cb.xy/cb.w*S;float k=2.15/f.up.w*S.y;float Ra=min(ra/ca.w*k+1.5,4*S.x),Rb=min(rb/cb.w*k+1.5,4*S.x);
  float2 d=pb-pa;float l=length(d);d=l>.5?d/l:float2(1,0);float2 n=float2(-d.y,d.x);bool e=(vid>>1)!=0;float sd=(vid&1)?1:-1;/*parallel sides that hold both discs*/float R=max(Ra,Rb);if(l>2*R)R=e?Rb:Ra;
  float2 q=e?pb+d*Rb+n*sd*R:pa-d*Ra+n*sd*R;o.pos=float4(q/S,.5,1);return o;}
inline float erfA(float x){float y=x*x;return sign(x)*sqrt(max(0.0,1-exp(-y*(1.2732395+.147*y)/(1+.147*y))));}
fragment float4 fs_vapor(VV i[[stage_in]],constant Frame&f[[buffer(0)]],const device Vapor*L[[buffer(1)]],constant LightGPU*lights[[buffer(2)]],texture2d<float> dep[[texture(0)]],texture2d<float> TR[[texture(1)]],texture2d_array<float> SH[[texture(2)]],texture2d<float> CS[[texture(3)]],texture3d<float> aS[[texture(4)]],texture3d<float> aT[[texture(5)]],texture3d<float> ND[[texture(6)]],texture2d<float> scene[[texture(7)]],texture2d<float> CL[[texture(8)]],texture2d<float> CD[[texture(9)]]){
  Vapor v=L[i.id];float2 uv=i.pos.xy/f.renderSize;float3 rr=viewRay(f,uv-f.jitter/f.renderSize);float rl=length(rr);float3 D=rr/rl;float dz=dep.read(uint2(i.pos.xy)).r;float tm=dz>0?rl*f.fwd.w/dz:1e9;
  float3 A=float3(v.a);A.z-=curv(A.xy);float tau,tc;float3 np;
  if(v.kind==1||v.kind==3){tc=max(dot(D,A),0.0);float3 q=D*tc-A;float r=v.ra;tau=v.da*max(0.0,exp(-dot(q,q)/(r*r))-.0105)*.8862*r*(erfA((tm-tc)/r)-erfA(-tc/r));np=float3(q.xy/r*.35+v.arc,q.z/r*.35+f.time*.05);}
  else{float3 B=float3(v.b);B.z-=curv(B.xy);float3 u=B-A;float Ln=max(length(u),1e-3);u/=Ln;float b=dot(D,u),s2=max(1-b*b,1e-5),da=dot(D,A),ua=dot(u,A);tc=(da-b*ua)/s2;float s=(b*da-ua)/s2;float w=saturate(s/Ln);float r=mix(v.ra,v.rb,w),rho=mix(v.da,v.db,w);
    float lo=0,hi=tm;if(abs(b)<1e-4){if(s<0||s>Ln)discard_fragment();}else{float t0=tc-s/b,t1=tc+(Ln-s)/b;lo=max(lo,min(t0,t1));hi=min(hi,max(t0,t1));}if(hi<=lo)discard_fragment();
    float3 q=D*tc-(A+u*s);float k=sqrt(s2)/r;tau=rho*exp(-dot(q,q)/(r*r))*.8862/k*(erfA(k*(hi-tc))-erfA(k*(lo-tc)));tc=clamp(tc,lo,hi);
    float3 e1=normalize(cross(u,abs(u.z)<.9?float3(0,0,1):float3(1,0,0))),e2=cross(u,e1);np=float3((v.arc+clamp(s,0.0,Ln))/50.0,dot(q,e1)/r*.22+.3,dot(q,e2)/r*.22);}
  if(tau<.002)discard_fragment();
  float cz=CD.sample(sPt,uv).r,hid=mix(1.0,CL.sample(sLin,uv).a,smoothstep(cz*.5,cz*1.5,tc)); /*clouds in front: they were drawn before*/
  if(v.kind==2){/*hot jet: the view is bent by the turbulent density field*/float3 q=np*float3(5.5,.75,.75);float t=f.time;float2 n=ND.sample(sRep3,q+float3(-t*1.1,t*.21,0),level(2)).rg-ND.sample(sRep3,q.yzx+float3(.4,-t*1.0,t*.17),level(2)).gr;float a=1-exp(-tau*2.5);float2 u2=uv+n*float2(1,f.renderSize.x/f.renderSize.y)*.0028/f.right.w*a*v.noise*saturate((tm-tc)/tm);/*a ray bent by about 1 mrad: what lies close behind the jet hardly moves*/
    float d2=dep.sample(sPt,u2).r;float z2=d2>0?f.fwd.w/d2:1e9;if(z2<tc*.98)u2=uv;return float4(scene.sample(sLin,u2).rgb,1)*saturate(a*3);}
  if(v.kind==3){/*flame: hot thin gas, torn by turbulence that rises with it; db = heat 1..0*/float t=f.time;float3 q=np*.42+float3(t*.07,-t*.22,t*.05);float a=ND.sample(sRep3,q,level(2)).r,b=ND.sample(sRep3,q*2.3+float3(.3,-t*.5,.1),level(2)).g;float n=saturate((a*.68+b*.32-.34)*2.9);tau*=.12+n*2.0;float al=1-exp(-tau);float h=saturate(n*.75+v.db*.55-.18);float3 c=mix(float3(.75,.10,.012),mix(float3(1,.36,.055),float3(1,.80,.42),saturate(h*2-1)),saturate(h*2));return float4(c*(.10+.95*h*h)*v.noise*al*f.preExposure,al*.55)*hid;}
  float n1=ND.sample(sRep3,np,level(0)).r,n2=ND.sample(sRep3,np*float3(.2,1,1)+.37,level(1)).g;float nz=n1*.55+n2*.45;tau*=mix(1.0,smoothstep(.18,.72,nz)*1.9,v.noise);
  float al=1-exp(-tau);float3 P=D*tc;float Alt=max(P.z+f.camAbs.z+curv(P.xy),1.0);bool dayl=f.sunDir.z>-.07;float3 s=dayl?f.sunDir.xyz:f.moonDir.xyz;float3 E=(dayl?f.sunE.rgb:f.moonE.rgb)*sunTr(TR,Alt*.001,s.z+sqrt(2*Alt/RE)*.6);if(dayl)E*=terrainSun(f,SH,P+float3(0,0,2))*cloudShadow(f,CS,P);
  float c=dot(D,s);float3 Lr=E*(phHG(c,.78)*.42+.115)+.55*(shE(f,float3(0,0,1))+shE(f,float3(0,0,-1)));
  for(uint k=0;k<f.numLights;k++){LightGPU l=lights[k];if(l.extra.w>.5)continue;float3 q=l.posR.xyz-P;float d2=dot(q,q);if(d2>l.posR.w*l.posR.w)continue;q/=sqrt(d2);float cn=smoothstep(l.dirCos.w,l.extra.x,dot(-q,l.dirCos.xyz));Lr+=l.color.rgb*cn/max(d2,1.0)*(phHG(dot(D,q),.6)+.03);}
  float3 col=Lr*float3(v.col)*al*f.preExposure;float3 q=float3(uv,pow(clamp(tc*.001/320,0.0,1.0),.4));if(tc>60)col=col*aT.sample(sLin,q).rgb+aS.sample(sLin,q).rgb*al;return float4(col,al)*hid;}
// ------------------------------------------------ rain and snow in the air: drops in a 32 m box that wraps around the camera, drawn as motion-blurred streaks
struct RV{float4 pos[[position]];float2 q;float3 c;float a;};
vertex RV vs_rain(uint vid[[vertex_id]],uint iid[[instance_id]],constant Frame&f[[buffer(0)]],constant LightGPU*lights[[buffer(2)]],texture2d<float> dep[[texture(0)]]){
  RV o;o.pos=float4(0,0,-1,1);o.a=0;o.c=0;o.q=0;uint h=pcg(iid*3+1);float3 r=float3(h&1023,(h>>10)&1023,(h>>20)&1023)/1024.0;r+=float3(pcg(h)&1023,(pcg(h)>>10)&1023,(pcg(h)>>20)&1023)/1048576.0;bool snow=f.rainOff.w>.5;
  const float W=32;float3 P=(fract(r+(f.rainOff.xyz-f.camAbs.xyz)/W)-.5)*W;if(snow){float a=f.time*.9+r.x*40;P+=float3(sin(a),cos(a*.8),0)*.12;}float d=length(P);float zc=dot(P,f.fwd.xyz);if(zc<(f.interior>.5?2.6:.5)||d>W*.5)return o;
  float3 v=f.rainVel.xyz*f.glass.z;if(snow)v*=.8;float3 T=P-v;if(dot(T,f.fwd.xyz)<.35)T=P+(T-P)*((zc-.35)/max(zc-dot(T,f.fwd.xyz),1e-3));float4 a=projV(f,P),b=projV(f,T);float2 S=f.renderSize*.5;float2 pa=a.xy/a.w*S,pb=b.xy/b.w*S;float2 u=pb-pa;float l=length(u);u=l>.01?u/l:float2(0,1);float2 n=float2(-u.y,u.x);
  float w0=(snow?.0045:.0016)/a.w/f.up.w*S.y,w=max(w0,.65);bool e=(vid>>1)!=0;float sd=(vid&1)?1:-1;float2 q=(e?pb+u*w:pa-u*w)+n*sd*w;if(max(abs(pa.x)/S.x,abs(pa.y)/S.y)>1.6)return o;
  float2 uv=float2(pa.x/S.x*.5+.5,.5-pa.y/S.y*.5);if(all(uv>0)&&all(uv<1)){float dz=dep.sample(sPt,uv,level(0)).r;if(dz>0&&f.fwd.w/dz<zc)return o;}
  float cov=(w0/w)*min(1.0,(2*w0+1)/(l+2*w0+1)*(snow?3.0:16.0));o.a=saturate(cov*(snow?1.6:1.0))*smoothstep(W*.5,W*.3,d);o.q=float2(sd,0);float3 E=f.sunDir.z>-.05?f.sunE.rgb*.10*(1-.9*f.cloudCover):0;float3 L=.8*(shE(f,float3(0,0,1))*.7+shE(f,-normalize(P))*.5)+E*.4;
  for(uint k=0;k<f.numLights;k++){LightGPU l2=lights[k];if(l2.extra.w>.5)continue;float3 z=l2.posR.xyz-P;float d2=dot(z,z);if(d2>l2.posR.w*l2.posR.w)continue;z/=sqrt(d2);L+=l2.color.rgb*smoothstep(l2.dirCos.w,l2.extra.x,dot(-z,l2.dirCos.xyz))/max(d2,1.0)*.12;}
  o.c=L*f.preExposure;o.pos=float4(q/S,.5,1);return o;}
fragment float4 fs_rain(RV i[[stage_in]]){float a=i.a*(1-i.q.x*i.q.x);return float4(i.c*a,a*.6);}
