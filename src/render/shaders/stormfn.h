#pragma once
// Thunderstorm cells: a tower of boiling cloud that leans with the wind, an anvil under the tropopause and a curtain of rain below. The same cells drive the physics, the radar and the co-pilot (src/fdm/Air.cpp).
struct Tw{float2 c;float R,top,body,anv,rain,base;float3 seed;float2 dir;};
inline Tw tower(constant Frame&f,int i){Tw w;float4 a=f.storm[i],b=f.stormB[i];w.c=a.xy;w.R=a.z;w.top=b.x;w.body=b.y;w.anv=b.z;w.rain=b.w;w.base=a.w;float h=fract(a.z*.173);w.seed=float3(h*9000,fract(h*37.7)*9000,fract(h*91.3)*9000);w.dir=f.stormC.zw;return w;}
inline float twReach(thread const Tw&w){return w.R*(1.95+3.4*w.anv);}
// density relative to SIG; gap = safe distance to the cloud when outside
inline float towerDens(constant Frame&f,CT t,thread const Tw&w,float3 P,float z,float lod,int detail,thread float&gap){
  float H=w.top-w.base,h=(z-w.base)/H;gap=1e4;if(h<-.03||h>1.06){gap=max(150.0,h<0?w.base-z:z-w.top);return 0;}
  float2 p=P.xy-w.c;float2 pb=p-w.dir*w.R*.55*h*h;float r=length(pb);float k=0;
  // the outline is never round: the angle around the axis and the height push it in and out, a flanking line of smaller towers grows on the side the wind comes from
  float rise=f.time*2.2;float3 q=float3(p,z)+w.seed;float4 g0=t.base.sample(sRep3,(float3(p,z*.55)+w.seed*1.7)/float3(24000,24000,24000),level(1));float big=(g0.r-.42)*1.5+(g0.g-.56)*1.3;
  float cum=0;/*distance inside the convective body*/
  if(w.body>.01){float rb=w.R*mix(1.02,.66,smoothstep(0.0,.34,h));rb*=1+.34*w.anv*smoothstep(.55,.90,h);/*it spreads as it nears the lid*/float cr=saturate((h-.76)/.24);rb*=sqrt(max(0.0,1-cr*cr*mix(1.0,.75,w.anv)));
    float2 fl=p+w.dir*w.R*(.95+.25*h);float hf=mix(.62,.34,fract(w.seed.x*.01));float rf=w.R*.62*sqrt(max(0.0,1-h*h/(hf*hf)));float A=w.R*.34;
    float sd=max(min(rb-r,(w.top-z)*.9),(rf-length(fl)));sd+=big*w.R*.42;sd-=(1-w.body)*w.R*1.1;
    if(sd<-A*1.05)gap=min(gap,-sd-A*.8);else{float4 n=t.base.sample(sRep3,(q-float3(0,0,rise))/float3(10500,10500,9000),level(lod));float bl=n.g*.60+n.b*.27+n.a*.13;sd+=(bl-.56)*A*2.7*smoothstep(-.02,.10,h);
      if(sd>-260&&sd<420){float4 m=t.base.sample(sRep3,(q-float3(0,0,rise*1.3)).yxz/3300.0,level(lod));sd+=(m.g*.55+m.b*.28+m.a*.17-.56)*560;if(detail>0&&sd>-90&&sd<260){float4 d=t.det.sample(sRep3,(q-float3(0,0,rise*1.6))/820.0,level(max(0.0,lod-.5)));sd+=(d.r*.55+d.g*.28+d.b*.17-.55)*190;if(detail>1){float4 v=t.det.sample(sRep3,(q-float3(0,0,rise*2))/260.0,level(0));sd+=(v.r*.6+v.g*.4-.55)*95;if(detail>2)sd+=(t.det.sample(sRep3,(q-float3(0,0,rise*2.4))/71.0,level(0)).r-.55)*30;}}}
      sd=min(sd,(z-w.base)*1.4+20*sin(p.x*.004)*sin(p.y*.0037));gap=min(gap,max(25.0,-sd*.7));cum=sd;k=saturate(sd/85)*mix(.35,1.0,saturate(sd/500))*w.body;}}
  // anvil: ice drawn out by the wind, thick over the tower and thinning to torn streaks; it hangs lower near the tower. When the tower is gone it is left over as a veil
  if(w.anv>.01&&h>.52){float2 pa=p-w.dir*w.R*1.0*w.anv;float al=dot(pa,w.dir),ac=dot(pa,float2(-w.dir.y,w.dir.x));float Ra=w.R*(.85+1.55*w.anv)*(1+big*.95);float ra=length(float2(al>0?al/1.9:al/1.05,ac/(1+.22*saturate(al/w.R*.4))));float e=saturate(ra/max(Ra,1.0));float old=1-w.body;
    float dn=H*mix(.23,.012,sqrt(e))*(1-.55*old),upt=H*mix(.045,.015,e);float zc=w.top-H*(.055-.02*e);float sa=min((Ra-ra)*.45,z>zc?upt-(z-zc):dn-(zc-z));
    if(sa<-650)gap=min(gap,-sa-480);else{float3 qa=float3(al/13000,ac/2900,z/5200)+w.seed*.0007;float4 n=t.base.sample(sRep3,qa,level(lod));float4 n2=t.base.sample(sRep3,float3(pa/7000,z/4200)+w.seed*.0003,level(lod));float fb=n.g*.5+n.b*.3+n.a*.2;sa+=(fb-.58)*1500*mix(.55,1.35,e)+(n2.r-.45)*900*mix(.8,1.3,e)-old*220;if(detail>0){float4 m=t.det.sample(sRep3,float3(al/2600,ac/900,z/900),level(lod));sa+=(m.r*.6+m.g*.4-.55)*300;}
      gap=min(gap,max(60.0,-sa*.6));k=max(k,saturate(sa/600)*mix(.42,.05,pow(e,.7))*w.anv*mix(1.0,.30,old));}}
  return k*smoothstep(0.0,.08,max(w.body,w.anv));}
inline float odTower(constant Frame&f,CT t,thread const Tw&w,float3 P,float3 s,float lod,float j){float od=0,st=80,x=0,g;for(int i=0;i<5;i++){float3 q=P+s*(x+st*(.3+.4*j));float z=zAt(f,q);if(z>w.top*1.03)break;od+=towerDens(f,t,w,q,z,lod+i*.5,0,g)*st;x+=st;st*=1.95;}return od*SIG;}
// interval of the ray P=d*x inside a vertical cylinder
inline float2 cylHit(float3 d,float2 c,float R){float a=dot(d.xy,d.xy),b=dot(d.xy,c),k=dot(c,c)-R*R;if(a<1e-7)return k<0?float2(0,1e9):float2(1,-1);float D=b*b-a*k;if(D<=0)return float2(1,-1);D=sqrt(D);return float2((b-D)/a,(b+D)/a);}
