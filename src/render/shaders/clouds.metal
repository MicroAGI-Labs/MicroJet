#include "common.h"
#include "cloudfn.h"
// ------------------------------------------------ tileable noise generation
inline uint3 pcg3(uint3 v){v=v*1664525u+1013904223u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;v^=v>>16u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;return v;}
inline float3 h33(int3 p,int per,uint s){uint3 q=uint3(((p%per)+per)%per)+s*uint3(17,59,83);return float3(pcg3(q)>>8)/float(1<<24);}
inline float perlin(float3 p,int per,uint s){int3 i=int3(floor(p));float3 f=fract(p),u=f*f*f*(f*(f*6-15)+10);float r=0;for(int k=0;k<8;k++){int3 o=int3(k&1,(k>>1)&1,k>>2);float3 g=normalize(h33(i+o,per,s)*2-1);float w=mix(1-u.x,u.x,float(o.x))*mix(1-u.y,u.y,float(o.y))*mix(1-u.z,u.z,float(o.z));r+=w*dot(g,f-float3(o));}return r;}
inline float worley(float3 p,int per,uint s){int3 i=int3(floor(p));float3 f=fract(p);float d=1;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){int3 o=int3(x,y,z);float3 q=float3(o)+h33(i+o,per,s)-f;d=min(d,dot(q,q));}return 1-sqrt(d);}
inline float pfbm(float3 p,int per,int oct,uint s){float a=1,r=0,n=0;for(int i=0;i<oct;i++){r+=a*perlin(p,per,s+i);n+=a;a*=.5;p*=2;per*=2;}return r/n;}
inline float wfbm(float3 p,int per,uint s){return worley(p,per,s)*.625+worley(p*2,per*2,s+1)*.25+worley(p*4,per*4,s+2)*.125;}
kernel void cs_noise_base(texture3d<float,access::write> o[[texture(0)]],uint3 id[[thread_position_in_grid]]){float3 p=(float3(id)+.5)/float(o.get_width());float pf=saturate(pfbm(p*4,4,6,7)*1.1+.5);float w=wfbm(p*4,4,31);float pw=saturate(rem(pf,0,1,w,1));o.write(float4(pw,wfbm(p*6,6,51),wfbm(p*12,12,71),wfbm(p*24,24,91)),id);}
kernel void cs_noise_detail(texture3d<float,access::write> o[[texture(0)]],uint3 id[[thread_position_in_grid]]){float3 p=(float3(id)+.5)/float(o.get_width());float a=wfbm(p*4,4,11),b=wfbm(p*8,8,12),c=wfbm(p*14,14,13);o.write(float4(a,b,c,a*.625+b*.25+c*.125),id);}
kernel void cs_noise_weather(texture2d<float,access::write> o[[texture(0)]],uint2 id[[thread_position_in_grid]]){float2 p=(float2(id)+.5)/float(o.get_width());
  float big=pfbm(float3(p*5,.5),5,4,3)*1.2+.5;float w=wfbm(float3(p*18,.3),18,5);float w2=wfbm(float3(p*7,.7),7,15);float cov=saturate(big*.5+w*.35+w2*.32-.1);
  float ty=saturate(pfbm(float3(p*9,3.5),9,3,33)*1.4+.5);float2 wp=p+float2(pfbm(float3(p*6,1.2),6,4,60),pfbm(float3(p*6,7.7),6,4,61))*.085;float ci=saturate(pfbm(float3(wp.x*4,wp.y*26,9.1),2,1,1)*0+pfbm(float3(wp*float2(12,36),2.),12,6,77)*1.5+.36)*saturate(pfbm(float3(wp*7,5.),7,5,99)*2.3+.40);
  float mid=saturate(wfbm(float3(wp*46,.2),46,42)*1.35-.35)*saturate(big*1.6-.45);o.write(float4(cov,ty,mid,ci),id);}
// coverage (r) and cloud type (g) for the current weather: fair-weather cumulus breaks up into single cells one to two kilometres wide inside the larger patches
kernel void cs_weather(texture2d<float,access::write> o[[texture(0)]],texture2d<float> W[[texture(1)]],constant Frame&f[[buffer(0)]],uint2 id[[thread_position_in_grid]]){float2 u=(float2(id)+.5)/float(o.get_width());float4 w=W.sample(sRep,u,level(0)),q=W.sample(sRep,u*5+.31,level(0));float br=cellK(f.cloudCover);o.write(float4(w.r+(q.r-.5)*.70*br,mix(w.g,q.g,.5*br),0,1),id);}
#include "skyfn.h"
#include "stormfn.h"
struct CshP{uint y0,pad;float2 org;};/*the map is made in strips: first row, corner of the map*/
kernel void cs_cloudshadow(texture2d<float,access::write> o[[texture(0)]],texture3d<float> B[[texture(1)]],texture3d<float> D[[texture(2)]],texture2d<float> W[[texture(3)]],texture2d<float> RL[[texture(4)]],texture2d<float> WC[[texture(5)]],constant Frame&f[[buffer(0)]],constant CshP&job[[buffer(1)]],uint2 id0[[thread_position_in_grid]]){const uint2 id=uint2(id0.x,id0.y+job.y0);
  CT t{B,D,WC,RL};float2 u=(float2(id)+.5)/float2(o.get_width());float2 q=job.org+float2(u.x,1-u.y)*f.cloudShadowSize;float3 s=f.sunDir.xyz;float sz=max(s.z,.06);float3 d=normalize(float3(s.xy,sz));
  float th=f.cloudTop+f.cloudLiftMax-f.cloudBase+100,x0=0;int N=f.cloudLiftMax>600?44:28;
  if(f.cloudLiftMax>300&&sz>.3){/*high sun: only the part of the path inside the local cloud layer*/float2 g=s.xy/sz;float lf=liftAt(f,t,q);lf=liftAt(f,t,q+g*(lf+.5*(f.cloudTop-f.cloudBase)));float sl=120+.12*(f.cloudTop-f.cloudBase)/sz;float lo=max(lf-sl,0.0),hi=min(lf+f.cloudTop-f.cloudBase+100+sl,th);x0=lo/d.z;th=hi-lo;N=28;}
  float len=min(th/d.z,20000.0);float dt=len/N,od=0,first=-1,wsum=0;for(int i=N-1;i>=0;i--){float x=x0+(i+.5)*dt;float z=f.cloudBase-60+x*d.z;float3 P=float3(q+d.xy*x,z-f.camAbs.z-curv(q));float k=cloudDens(f,t,P,z,true,1.5)*SIG*dt;if(k>.002&&first<0)first=z;od+=k;wsum+=k>.002?dt:0;}
  float odT=0;for(int c=0;c<int(f.stormC.x);c++){/*shadow of the storm towers*/Tw w=tower(f,c);float3 sd=float3(s.xy/sz,1);float2 h=cylHit(sd,w.c-q,twReach(w));float a=max(h.x,0.0),b=min(h.y,w.top-w.base);if(b<=a)continue;float g,ds=(b-a)/9,o=0;for(int i=0;i<9;i++){float zz=a+(i+.5)*ds;float2 xy=q+sd.xy*zz;o+=towerDens(f,t,w,float3(xy,w.base+zz-f.camAbs.z-curv(xy)),w.base+zz,3,0,g);}odT+=o*ds/max(d.z,.1)*SIG+w.rain*2*exp(-dot(q-w.c,q-w.c)/(w.R*w.R*.4));}if(odT>.05){if(first<0)first=f.cloudBase;od+=odT;wsum=max(wsum,400.0);}
  float ci=W.sample(sRep,(cxy(f,q)+s.xy/sz*6500)/WX/1.7,level(1)).a*f.cirrus*.35;o.write(float4(first<0?f.cloudBase:first,(od+ci)/max(wsum*d.z,60.0),od*.8+ci,1),id);}
struct StormOut{float3 L;float T;float ds,dw;};
// all cells the ray meets, nearest first
inline StormOut storms(constant Frame&f,CT t,texture2d<float> TR,texture2d_array<float> SH,texture3d<float> aS,texture3d<float> aT,float3 d,float tmax,float2 uv,float jit,float3 E,float3 ld,float cs,bool day){
  StormOut o{float3(0),1,0,0};int n=int(f.stormC.x);if(n<=0)return o;const float cz=f.camAbs.z;int id[5];float en[5];int m=0;
  for(int i=0;i<n;i++){float R=f.storm[i].z*(1.95+3.4*f.stormB[i].z);float2 h=cylHit(d,f.storm[i].xy,R);if(h.y<=max(h.x,0.0)||h.x>tmax)continue;/*height of the ray there*/float a=max(h.x,0.0),b=min(h.y,tmax);float za=cz+d.z*a+curv(d.xy*a),zb=cz+d.z*b+curv(d.xy*b);if(max(za,zb)<0||min(za,zb)>f.stormB[i].x*1.05)continue;
    int k=min(m,4);if(m>=5&&en[4]<=a)continue;while(k>0&&en[k-1]>a){en[k]=en[k-1];id[k]=id[k-1];k--;}en[k]=a;id[k]=i;m=min(m+1,5);}
  if(m==0)return o;float3 up=skyAbove(f,shSky(f,float3(0,0,1))),dn=shSky(f,float3(0,0,-1));float ph0=mix(phHG(cs,.8),phHG(cs,-.2),.3),ph1=mix(phHG(cs,.45),phHG(cs,-.12),.4),ph2=phHG(cs,.15);
  for(int c=0;c<m&&o.T>.015;c++){Tw w=tower(f,id[c]);
    {/*cloud*/float2 h=cylHit(d,w.c,twReach(w));float x=max(h.x,0.0),t1=min(h.y,tmax);/*skip to the heights of the cloud*/float za=cz+d.z*x+curv(d.xy*x);if(za<w.base-60&&d.z>0)x+=(w.base-60-za)/max(d.z,.002)*.9;else if(za>w.top*1.02&&d.z<0)x+=(za-w.top*1.02)/max(-d.z,.002)*.9;
      bool fst=true;for(int i=0;i<110&&x<t1&&o.T>.015;i++){float st=max(14.0,min(x*.0085,30+x*.0028));float3 P=d*x;float z=zAt(f,P);float lod=clamp(log2(max(x,1.0)/14000.0),0.0,3.0),g;float k=towerDens(f,t,w,P,z,lod,x<3500?3:x<12000?2:1,g);if(k<=.002){x+=max(st,g*(fst?mix(.7,1.0,jit):.85));fst=false;continue;}
        float tr=exp(-k*SIG*st);float od=odTower(f,t,w,P,ld,lod,jit);float h01=saturate((z-w.base)/(w.top-w.base));float3 sT=sunTr(TR,z*.001,ld.z+sqrt(max(0.0,2*z/RE))*.5);float ts=day?terrainSun(f,SH,P):1;
        float3 sun=E*sT*ts*(exp(-od)*ph0+.50*exp(-od*.32)*ph1+.20*(.46*exp(-od*.24)+.42/(1+.13*od))*(.75+ph2*3.1));float pw=1-exp(-k*12-.5);sun*=mix(pw,1.0,saturate(cs*.5+.7));
        float am=mix(.30,1.0,smoothstep(0.0,.55,h01))*(1-.42*saturate(k));float3 A=(up*mix(.30,1.0,h01)+dn*mix(.60,.18,h01))*am*.42;
        A+=f.flash.w*float3(.75,.85,1.25)*(exp(-length(P-f.flash.xyz)/1500)*1.6+.25*exp(-length(P-f.flash.xyz)/5000));
        float q=o.T*(1-tr);o.L+=(sun+A)*q;o.ds+=x*q;o.dw+=q;o.T*=tr;x+=st;fst=false;}}
    if(w.rain>.02&&o.T>.02){/*rain below the base*/float R=w.R*.95;float2 h=cylHit(d,w.c-w.dir*w.R*.12,R);float x0=max(h.x,0.0),x1=min(h.y,tmax);if(d.z>1e-4)x1=min(x1,(w.base+150-cz)/d.z);else if(cz>w.base+150)x0=max(x0,(cz-w.base-150)/max(-d.z,1e-4));if(x1>x0){const int N=8;float dt=(x1-x0)/N,od=0,xs=0;for(int i=0;i<N;i++){float x=x0+(i+jit)*dt;float3 P=d*x;float z=zAt(f,P);float2 p=P.xy-w.c+w.dir*(w.R*.12+(w.base-z)*.18);float r=length(p)/R;float4 s=t.base.sample(sRep3,float3((p+w.seed.xy)/float2(5200),z/42000),level(clamp(log2(max(x,1.0)/14000.0),0.0,3.0)));float k=exp(-r*r*3.2)*saturate((1-r)*3)*(.12+3.4*s.g*s.g*s.g+.5*saturate(s.r-.3))*w.rain*1.9e-3*mix(1.0,.72,saturate((w.base-z)/1200));od+=k*dt;xs+=x*k*dt;}
        if(od>.001){xs/=od;float tr=exp(-od);float3 P=d*xs;float3 S=(up*.30+dn*.34)*.25+E*sunTr(TR,max(zAt(f,P),10.0)*.001,ld.z)*.009*(1+3*ph1)*(day?1:.6)+f.flash.w*float3(.75,.85,1.25)*.12*exp(-length(P-f.flash.xyz)/6000);float q=o.T*(1-tr);o.L+=S*q;o.ds+=xs*q;o.dw+=q;o.T*=tr;}}}}
  o.T=o.T<.03?0:o.T*1.0309-.0309;if(o.dw>0){o.ds/=o.dw;float3 q=float3(uv,pow(clamp(o.ds*.001/320,0.0,1.0),.4));o.L=o.L*f.preExposure*aT.sample(sLin,q).rgb+aS.sample(sLin,q).rgb*(1-o.T);}return o;}
inline float farDepth(constant Frame&f,texture2d<float> dep,float2 uv){const uint2 fp=uint2(uv*f.renderSize),m=uint2(f.renderSize)-1;return min(min(dep.read(fp).r,dep.read(min(fp+uint2(1,0),m)).r),min(dep.read(min(fp+uint2(0,1),m)).r,dep.read(min(fp+uint2(1,1),m)).r));}
kernel void cs_clouds(texture2d<float,access::write> oC[[texture(0)]],texture2d<float,access::write> oD[[texture(1)]],texture2d<float> dep[[texture(2)]],texture3d<float> B[[texture(3)]],texture3d<float> DT[[texture(4)]],texture2d<float> W[[texture(5)]],
  texture2d<float> TR[[texture(6)]],texture2d<float> MS[[texture(7)]],texture2d_array<float> SH[[texture(8)]],texture3d<float> aS[[texture(9)]],texture3d<float> aT[[texture(10)]],texture2d<float> RL[[texture(11)]],texture2d<float> CS[[texture(12)]],texture2d<float> WC[[texture(13)]],constant Frame&f[[buffer(0)]],constant uint&half_[[buffer(1)]],uint2 gid[[thread_position_in_grid]]){
  /*every second pixel per picture (checkerboard); cs_cloudtemporal fills in the rest*/const bool half1=half_&1u;const float cs_=half_&2u?1.45:1;/*tablet: longer steps*/const uint2 id=half1?uint2(gid.x*2+((gid.y+f.frameIndex)&1u),gid.y):gid;if(id.x>=oC.get_width())return;
  CT t{B,DT,WC,RL};const float ctop=f.cloudTop+f.cloudLiftMax;float2 sz=float2(oC.get_width(),oC.get_height()),uv=(float2(id)+.5)/sz;float3 r=viewRay(f,uv);float rl=length(r);float3 d=r/rl;
  // farthest scene depth in the 2x2 footprint
  float dz=farDepth(f,dep,uv);float tmax=dz>0?f.fwd.w/dz*rl:1e9;
  if(f.interior>.5&&tmax<4){/*flight deck: cs_light shows no cloud in front of it*/oC.write(float4(0,0,0,1),id);oD.write(float4(1e6,tmax,0,0),id);if(half1){const uint2 o=uint2(id.x^1u,id.y);if(o.x<oC.get_width()){const float2 u2=(float2(o)+.5)/sz;const float z2=farDepth(f,dep,u2);oD.write(float4(1e6,z2>0?min(f.fwd.w/z2*length(viewRay(f,u2)),1e6):1e6,0,0),o);}}return;}
  
  float cz=f.camAbs.z;float3 L=0;float T=1,ds=0,dw=0;float3 s=f.sunDir.xyz;bool day=s.z>-.12;float3 ld=day?s:f.moonDir.xyz;float3 E=day?f.sunE.rgb:f.moonE.rgb;float cs=dot(d,ld);float jit=ign(float2(id),f.frameIndex);
  float2 a=shell(cz,d.z,f.cloudBase-80),b=shell(cz,d.z,ctop);float t0,t1;
  if(cz<f.cloudBase-80){t0=a.y>0?(a.x>0?a.x:a.y):-1;t1=b.y>0?(b.x>0?b.x:b.y):0;if(d.z<0&&a.y<0)t0=-1;}
  else if(cz>ctop){t0=b.x>0?b.x:-1;t1=a.x>0?a.x:b.y;}
  else{t0=0;t1=d.z<0&&a.x>0?a.x:(b.x>0?b.x:b.y);}
  t1=min(t1,min(tmax,140000.0));
  if(f.cloudCover>.01&&t0>=0&&t1>t0){
    float x=t0;float3 sunT=0;float ph0=mix(phHG(cs,.8),phHG(cs,-.2),.3),ph1=mix(phHG(cs,.45),phHG(cs,-.12),.4),ph2=phHG(cs,.15);
    float gz=grazing(f);float3 up=skyAbove(f,shSky(f,float3(0,0,1))),dn=shSky(f,float3(0,0,-1));int empty=0;float st=0;bool fst=true;
    for(int i=0;i<150&&x<t1&&T>.03;i++){
      float fine=max(30.0,x*.0090)*cs_;float coarse=fine*(empty>14?4.6:3.2);st=empty>4?coarse:fine;if(fst){x+=st*jit;fst=false;}
      float3 P=d*x;float z=zAt(f,P);float lod=clamp(log2(max(x,1.0)/9000.0),0.0,3.5);
      if(empty>4&&f.cloudLiftMax>1){/*outside the local cloud layer: jump towards it*/float lf=liftAt(f,t,P.xy);float g=max(z-f.cloudTop-lf,f.cloudBase-80+lf-z);if(g>0){x+=max(coarse,g/(abs(d.z)+.12)*.8);continue;}}
      float k=cloudDens(f,t,P,z,empty>4,lod);
      if(k<=0){empty++;x+=st;continue;}
      if(empty>4&&k<.16*f.cloudDensity){x+=st*.45;continue;}/*thin fringe that the fine structure eats away*/
      if(empty>4){empty=0;x=max(t0,x-coarse*.75);continue;}empty=0;
      float ext=k*SIG*(1+0*z);float tau=ext*st;float tr=exp(-tau);
      float od=max(odSun(f,t,P,ld,lod,jit),odFar(f,CS,P,z,ld));float h=saturate((z-f.cloudBase-liftAt(f,t,P.xy))/(f.cloudTop-f.cloudBase));
      float3 sT=sunTr(TR,z*.001,ld.z+sqrt(max(0.0,2*z/RE))*.0);float ts=day?terrainSun(f,SH,P):1;
      float3 sun=E*sT*ts*(exp(-od)*ph0+.52*exp(-od*.32)*ph1+.22*(.42*exp(-od*.26)+.58*gz/(1+.13*od))*(.75+ph2*3.1));
      float powder=1-exp(-k*14-.6);sun*=mix(powder,1.0,saturate(cs*.5+.7));
      float amb=mix(.42,1.0,h)*(1-.45*saturate(k));float3 A=(up*mix(.35,1.0,h)+dn*mix(.75,.2,h))*amb*.42;/*sky and ground light scattered many times inside*/
      A+=f.flash.w*float3(.7,.8,1.2)*exp(-length(P-f.flash.xyz)/4000);
      float3 S=(sun+A);float w=T*(1-tr);L+=S*w;ds+=x*w;dw+=w;T*=tr;x+=st;}
    // an overcast deck goes on beyond the marched distance: close the gap above the horizon with its mean colour
    {float dn2=smoothstep(.86,.97,f.cloudCover);/*seen at a flat angle the gaps of a closed deck overlap*/float far=smoothstep(mix(110000.0,11000.0,dn2),mix(140000.0,32000.0,dn2),t1)*smoothstep(.55,.92,f.cloudCover)*step(cz,f.cloudTop);if(far>0){float3 A=(up*.42+dn*.68)*.62/PI*.55+E*sunTr(TR,f.cloudBase*.001,ld.z)*.21*gz/(1+.13*f.cloudDensity*(f.cloudTop-f.cloudBase)*SIG*.55)*.8;/*same light as the underside of the marched deck*/float w=T*far;L+=A*w;ds+=mix(9e4,min(9e4,t0+.12*(t1-t0)),dn2)*w;dw+=w;T*=1-far;}}
    if(T<.03)L/=1-T;T=T<.03?0:T*1.0309-.0309;
    if(dw>0){float m=ds/dw;float3 q=float3(uv,pow(clamp(m*.001/320,0.0,1.0),.4));L=L*f.preExposure*aT.sample(sLin,q).rgb+aS.sample(sLin,q).rgb*(1-T);ds=m;}}
  {/*thunderstorm towers: a layer of their own, in front of or behind the other clouds*/StormOut q=storms(f,t,TR,SH,aS,aT,d,tmax,uv,jit,E,ld,cs,day);if(q.dw>0){if(dw<=0){L=q.L;T=q.T;ds=q.ds;dw=1;}else{float a=1-T,b=(1-q.T),fr=smoothstep(-.30,.30,(ds-q.ds)/min(ds,q.ds));/*which is in front: both reach through a range of distances, so the change is gradual*/L=mix(L+q.L*T,q.L+L*q.T,fr);ds=mix(mix(q.ds,ds,a/max(a+b*T,1e-3)),mix(ds,q.ds,b/max(b+a*q.T,1e-3)),fr);T*=q.T;}}}
  // high cirrus sheet
  float hc=9200;float2 c=shell(cz,d.z,hc);float tc=cz<hc?c.y:c.x;if(f.cirrus>.01&&tc>0&&tc<tmax&&tc<260000&&T>.01){float3 P=d*tc;float2 xy=cxy(f,P.xy);float w=W.sample(sRep,xy/WX/1.7,level(clamp(log2(tc/30000),0.0,4.0))).a;float w2=W.sample(sRep,xy.yx/WX/.43,level(1)).a;float w3=W.sample(sRep,xy/WX/.29+.37,level(clamp(log2(tc/20000),0.0,4.0))).a;float o=w*(.35+.4*w2+.7*w3)*f.cirrus*.8;o*=smoothstep(260000.0,120000.0,tc);float a2=1-exp(-o/max(abs(d.z)+.08,.1)*.55);
    float3 col=(E*sunTr(TR,hc*.001,ld.z)*(phHG(cs,.75)*.9+.11)+shSky(f,float3(0,0,1))/PI*.5)*f.preExposure;float3 q=float3(uv,pow(clamp(tc*.001/320,0.0,1.0),.4));col=col*aT.sample(sLin,q).rgb+aS.sample(sLin,q).rgb;bool behind=!(dw>0)||tc>ds;if(behind){L+=T*a2*col;}else L=L*(1-a2)+a2*col;T*=1-a2;if(dw<=0){ds=tc;dw=1;}}
  oC.write(float4(L,T),id);oD.write(float4(dw>0?ds:1e6,min(tmax,1e6),0,0),id);
  if(half_){const uint2 o=uint2(id.x^1u,id.y);if(o.x<oC.get_width()){const float2 u2=(float2(o)+.5)/sz;const float z2=farDepth(f,dep,u2);oD.write(float4(dw>0?ds:1e6,z2>0?min(f.fwd.w/z2*length(viewRay(f,u2)),1e6):1e6,0,0),o);}}}
kernel void cs_cloudtemporal(texture2d<float,access::write> oC[[texture(0)]],texture2d<float> c[[texture(1)]],texture2d<float> cd[[texture(2)]],texture2d<float> h[[texture(3)]],constant Frame&f[[buffer(0)]],constant uint&half_[[buffer(1)]],uint2 id[[thread_position_in_grid]]){
  const uint pr=(id.x+id.y+f.frameIndex)&1u;const bool gap=half_&&pr;float2 sz=float2(oC.get_width(),oC.get_height()),uv=(float2(id)+.5)/sz;float4 x=c.read(id);float t=1e9,nn=0,z0=cd.read(id).g;if(f.interior>.5&&z0<4){oC.write(float4(0,0,0,1),id);return;}float4 m1=0,m2=0,near4=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){if(half_&&((pr+uint(i+j+2))&1u))continue;/*not worked out in this picture*/uint2 q=uint2(clamp(int2(id)+int2(i,j),int2(0),int2(sz)-1));float2 z=cd.read(q).rg;if(gap)near4+=c.read(q)*.25;if(abs(1/z.y-1/z0)>.2/z0+2e-6)continue;/*another surface: the aircraft in front of the cloud must not leave a ghost*/float4 v=c.read(q);m1+=v;m2+=v*v;nn+=1;t=min(t,z.r);}
  if(nn<1){m1=gap?near4:x;m2=0;nn=1;t=min(t,1e6);}else{m1/=nn;m2=sqrt(max(m2/nn-m1*m1,0.0));}if(gap)x=m1;float3 P=normalize(viewRay(f,uv))*clamp(t,2500.0,300000.0)/*inside a cloud nothing has a shape that could be followed*/+f.camDelta.xyz;float4 pc=f.prevViewProj*float4(P,1);float2 pu=projUV(pc);float a=.06;if(any(pu<0)||any(pu>1)||pc.w<=0||f.frameIndex<2)a=1;float4 hv=h.sample(sLin,pu);hv=clamp(hv,m1-m2*2.2-.002,m1+m2*2.2+.002);
  float mv=length((pu-uv)*sz);a=max(a,saturate(mv*.004));oC.write(mix(hv,x,a),id);}
