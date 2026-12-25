#include "common.h"
struct TV{float4 pos[[position]];float3 P;float2 uv;float mo;uint inst[[flat]];};
inline float hTile(texture2d_array<float> H,float4 uv,uint s,float b,float sc,float2 t){return H.sample(sLin,uv.xy+t*uv.zw,s).r*65535.0*sc+b;}
struct TerrRes{texture2d_array<float> img[[id(0)]];};
vertex TV vs_terrain(uint vid[[vertex_id]],uint iid[[instance_id]],constant Frame&f[[buffer(0)]],const device TerrainInst*I[[buffer(1)]],const device packed_float3*V[[buffer(2)]],texture2d_array<float> H[[texture(0)]],texture2d_array<float> A[[texture(1)]]){
  TerrainInst n=I[iid];float3 v=V[vid];float2 t=v.xy;const float G=64;float2 xy=n.org+t*n.size;
  float h0=hTile(H,n.geoUV,n.geoS,n.hs.x,n.hs.y,float2(t.x,1-t.y));float3 q=float3(xy,h0-f.camAbs.z);float d=length(q);float m=saturate((d-n.morph.x)*n.morph.y);
  float2 g=t*G;float2 fr=fract(g*.5)*2;t-=fr/G*m;xy=n.org+t*n.size;float2 tt=float2(t.x,1-t.y);
  h0=hTile(H,n.geoUV,n.geoS,n.hs.x,n.hs.y,tt);float h1=hTile(H,n.geoUVp,n.geoSp,n.hs.z,n.hs.w,tt);float h=mix(h0,h1,m);
  float can=mix(A.sample(sLin,n.geoUV.xy+tt*n.geoUV.zw,n.geoS).r,A.sample(sLin,n.geoUVp.xy+tt*n.geoUVp.zw,n.geoSp).r,m)*63.75;
  h+=can*.72*smoothstep(f.treeFar*.765,f.treeFar*1.103,d);                                             // distant forests keep their volume
  h-=v.z*n.size*.035;TV o;float3 P=float3(xy,h-f.camAbs.z-curv(xy));o.P=P;o.uv=tt;o.mo=m;o.pos=f.viewProjJ*float4(P,1);o.inst=iid;return o;}
struct GB{float4 a[[color(0)]];float4 n[[color(1)]];float2 mv[[color(2)]];float4 e[[color(3)]];};
inline float2 motion(float4 c,float4 p){float2 a=c.xy/c.w,b=p.xy/p.w;return (b-a)*float2(.5,-.5);}
/*things that stand still: their movement in the picture follows from the place alone; what a corner does not carry, the graphics chip need not keep*/
inline float2 motionS(constant Frame&f,float3 P){return motion(f.viewProj*float4(P,1),f.prevViewProj*float4(P+f.camDelta.xyz,1));}
inline float3 tileN(texture2d_array<float> H,float4 uv,uint s,float sc,float2 t,float size){float2 px=1.0/2072.0;float2 u=uv.xy+t*uv.zw;float sp=size/(uv.z*2072.0);  // metres per height texel
  float e=1.0;float l=H.sample(sLin,u-float2(px.x*e,0),s).r,r=H.sample(sLin,u+float2(px.x*e,0),s).r,d=H.sample(sLin,u+float2(0,px.y*e),s).r,p=H.sample(sLin,u-float2(0,px.y*e),s).r;return normalize(float3((l-r)*65535*sc,(d-p)*65535*sc,2*e*sp));}
inline float vnoise(float2 p){float2 i=floor(p),f=fract(p);f=f*f*(3-2*f);return mix(mix(hash12(i),hash12(i+float2(1,0)),f.x),mix(hash12(i+float2(0,1)),hash12(i+1),f.x),f.y);}
struct Det{float3 c;float3 n;float r;};
inline Det detS(texture2d_array<float> C,texture2d_array<float> N,float2 uv,uint l){Det d;float4 a=C.sample(sRep,uv,l);float3 b=N.sample(sRep,uv,l).rgb;d.c=a.rgb;d.n=float3(b.xy*2-1,0);d.n.z=1;d.r=b.z;return d;}
constant float3 DMEAN[8]={float3(.105,.125,.045),float3(.20,.185,.165),float3(.24,.22,.195),float3(.10,.10,.10),float3(.33,.32,.30),float3(.78,.80,.84),float3(.09,.075,.05),float3(.15,.11,.075)};
fragment GB fs_terrain(TV i[[stage_in]],constant Frame&f[[buffer(0)]],const device TerrainInst*I[[buffer(1)]],constant float4*dm[[buffer(2)]],texture2d_array<float> H[[texture(0)]],texture2d_array<float> A[[texture(1)]],texture2d_array<float> img[[texture(2)]],texture2d_array<float> DC[[texture(3)]],texture2d_array<float> DN[[texture(4)]]){
  TerrainInst n=I[i.inst];float2 t=saturate(i.uv);const float dist=length(i.P),zabs=i.P.z+f.camAbs.z+curv(i.P.xy);const float2 absXY=n.absOrg+float2(i.uv.x,1-i.uv.y)*n.size;
  float3 c0=img.sample(sAniso,n.imgUV.xy+t*n.imgUV.zw,n.imgS).rgb,c1=img.sample(sAniso,n.imgUVp.xy+t*n.imgUVp.zw,n.imgSp).rgb;float3 c=mix(c0,c1,i.mo);
  float4 at=mix(A.sample(sLin,n.geoUV.xy+t*n.geoUV.zw,n.geoS),A.sample(sLin,n.geoUVp.xy+t*n.geoUVp.zw,n.geoSp),i.mo);
  float3 N=normalize(mix(tileN(H,n.geoUV,n.geoS,n.hs.y,t,n.size),tileN(H,n.geoUVp,n.geoSp,n.hs.w,t,n.size),i.mo));
  float px=dist*f.up.w*2/f.renderSize.y; // metres per pixel
  float l=lum(c);float mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b));float sat=(mx-mn)/(mx+.001);float exg=(2*c.g-c.r-c.b)/(c.r+c.g+c.b+.001);
  float slope=1-N.z;float snow=smoothstep(.36,.55,l)*smoothstep(.22,.08,sat)*smoothstep(1500.0,2300.0,zabs);
  float water=at.g;float paved=at.a*(1-snow);float rock=saturate(max(at.b,smoothstep(.22,.42,slope)*smoothstep(.12,.02,exg)))*(1-snow);float veg=saturate((1-rock)*(1-paved)*(1-snow));float fore=saturate(at.r*63.75/6.0)*veg;
  {float3 k=orthoAlb(c);/*bare rock is darker than an aerial photo stretched for viewing shows it: gneiss .15-.2, limestone .25-.35*/k*=mix(1.0,.60,rock*(1-fore)*smoothstep(.09,.26,lum(k)));c=mix(k,c,snow);l=lum(c);
   {/*alpine meadows: the photos are from August, the flight is not*/float g=(1-f.season.x)*veg*(1-fore)*smoothstep(900.0,1500.0,zabs)*smoothstep(2900.0,2300.0,zabs)*smoothstep(-.02,.06,exg)*.38;c=mix(c,float3(.80,1.13,.50)*l,g);c=mix(c,float3(1.24,1.02,.60)*l,f.season.x*veg*(1-fore)*.62);}}
  {float g=(2*c.g-c.r-c.b)/(c.r+c.g+c.b+.001);float w=fore*saturate((.10-g)*8)*smoothstep(2100.0,1700.0,zabs);float L=lum(c);c=mix(c,float3(.62,1.12,.36)*(L*.75+.006),w*.8);}
  {/*the forest seen from afar continues the colour of the trees that stand nearer*/float w=saturate(fore*1.6-.3)*(1-snow)*smoothstep(700.0,2200.0,dist);float L=clamp(lum(c)*1.25,.050,.085);float bl=smoothstep(1500.0,800.0,zabs)*.55;float3 fc=mix(float3(.80,1.10,.46),float3(1.45,1.0,.30),f.season.y*(1-f.season.z)*max(bl,.25));fc=mix(fc,float3(1.12,.98,.76)*.85,f.season.z*bl);c=mix(c,fc*L,w*.8);}
  float rough=mix(.93,.62,snow);GB o;float3 Nd=N;
  float da=saturate(1.15-px/.30);
  if(da>0&&water<.5){float2 q=absXY;float3 k=0;float3 dn=0;float rr=0,w=0;float br=vnoise(q*.35)*.7+vnoise(q*1.3)*.3;
    uint g=fore>.4?6:0;float wg=veg,wr=rock,wp=paved,ws=snow;
    {/*colourless grey ground that no map marks as paved (road shoulders, yards, gravel) is not grass: judged on a blurred photo so that single pixels do not flicker between both*/float3 b=img.sample(sAniso,n.imgUV.xy+t*n.imgUV.zw,n.imgS,bias(2.5)).rgb;float bx=max(b.r,max(b.g,b.b)),bn=min(b.r,min(b.g,b.b));float gy=smoothstep(.24,.13,(bx-bn)/(bx+.001))*smoothstep(.030,.008,(2*b.g-b.r-b.b)/(b.r+b.g+b.b+.001))*smoothstep(.10,.18,lum(b))*(1-fore)*smoothstep(1900.0,1500.0,zabs);wp+=wg*gy;wg*=1-gy;}
    if(wg>.02){Det a=detS(DC,DN,q/2.7,g),b=detS(DC,DN,(q.yx*float2(1,-1))/11.3+.37,g);float3 m=dm[g].rgb;Det d3=detS(DC,DN,(q*float2(.83,.56)+q.yx*float2(-.56,.83))/47.0+.13,g);float3 z=mix(a.c,b.c,.35+.3*br)/m;float zb=lum(b.c)/lum(m),zd=lum(d3.c)/lum(m);z*=clamp(1+(zb-1)*.9+(zd-1)*.8,.35,2.0);k+=wg*z;dn+=wg*(a.n+b.n*.6)*float3(1,1,.5);rr+=wg*.92;w+=wg;}
    if(wr>.02){uint L=rock>.6&&slope>.12?1:2;Det a;float3 an=abs(N);if(slope>.3){float2 u1=an.x>an.y?float2(q.y,zabs):float2(q.x,zabs);a=detS(DC,DN,u1/7.0,L);Det b=detS(DC,DN,u1/43.0,L);a.c=a.c*.5+b.c*.5;float3 tx=an.x>an.y?float3(0,1,0):float3(1,0,0);float3 pn=(a.n+b.n*1.3);dn+=wr*(tx*pn.x+float3(0,0,1)*pn.y)*1.1;}else{a=detS(DC,DN,q/6.1,L);dn+=wr*a.n;}k+=wr*a.c/dm[L].rgb;rr+=wr*.88;w+=wr;}
    if(wp>.02){uint L=l>.30?4:3;Det a=detS(DC,DN,q/3.1,L),b=detS(DC,DN,q/19.0,L);k+=wp*mix(a.c,b.c,.4)/dm[L].rgb;dn+=wp*a.n*.8;rr+=wp*.84;w+=wp;}
    if(ws>.02){Det a=detS(DC,DN,q/4.0,5);k+=ws*a.c/dm[5].rgb;dn+=ws*a.n;rr+=ws*.6;w+=ws;}
    if(w>0){k/=w;dn/=w;rr/=w;k=mix(float3(lum(k)),k,.35);c*=mix(float3(1),clamp(k,.25,2.6),da*.85);Nd=normalize(N+float3(dn.xy,dn.z*step(.3,slope))*da*mix(.55,.3,paved));rough=mix(rough,rr,da);}
  }else if(rock>.05&&px<4){float3 an=abs(N);float2 u1=slope>.3?(an.x>an.y?float2(absXY.y,zabs):float2(absXY.x,zabs)):absXY;float fa=rock*saturate(1-px/4);Det b=detS(DC,DN,u1/43.0,1),b2=detS(DC,DN,u1/190.0,1);float3 k=(b.c+b2.c)*.5/dm[1].rgb;c*=mix(float3(1),clamp(float3(lum(k)),.4,1.9),fa*.55);float3 tx=an.x>an.y?float3(0,1,0):float3(1,0,0);float2 pn=(b.n.xy+b2.n.xy)*fa*.6;Nd=normalize(N+(slope>.3?tx*pn.x+float3(0,0,1)*pn.y:float3(pn,0)));}
  if(fore>.2){float w=fore*saturate(px/2.0)*.5;float2 s=float2(vnoise(absXY*.14),vnoise(absXY*.14+57))-.5;Nd=normalize(Nd+float3(s*1.1,0)*fore*saturate(1-px/14)*step(1200.0,dist));}
  // seasonal / weather snow
  if(zabs>f.snowLine-900&&f.snowLine<8000){/*height above the snow line: north faces keep it lower, the sun clears south faces; steep rock sheds it; broken up into patches near the line*/
    float n1=vnoise(absXY*.0065)-.5,n2=vnoise(absXY*.031+19)-.5,n3=(vnoise(absXY*.17+7)-.5)*saturate(1.4-px/3);float hi=smoothstep(500.0,1400.0,zabs-f.snowLine);
    float e=zabs-f.snowLine+N.y*430+n1*330+n2*240+n3*130-slope*mix(620.0,260.0,hi);float sn=smoothstep(-45.0,45.0,e)*smoothstep(mix(.40,.56,hi),mix(.24,.34,hi),slope+(n2+n3)*.16)*(1-water);c=mix(c,float3(.80,.83,.88)*(.9+.1*vnoise(absXY*2)),sn*mix(1.0,.35,fore));rough=mix(rough,.6,sn);}
  // rain: darker surfaces; on tarmac and concrete a water film with puddles that mirrors the sky and the aircraft
  float film=0;if(f.wetness>0){float wt=f.wetness*(1-snow)*step(f.snowLine,1e9);if(f.snowLine<8000)wt*=1-smoothstep(f.snowLine-120,f.snowLine+100,zabs);float fd=saturate(1.3-px/1.5);float pu=mix(.45,smoothstep(.44,.60,vnoise(absXY*.11)*.6+vnoise(absXY*.53)*.4),fd);film=wt*smoothstep(.35,.8,paved);c*=mix(1.0,mix(.62,.52,pu*film),wt*(1-.4*veg));rough=mix(rough,mix(.30,.055,pu),film);Nd=normalize(mix(Nd,N,film*mix(.72,1.0,pu)));}
  float id=1;if(water>.5){id=2;Nd=N;rough=.05;}
  /*far away a gap between the trees shows foliage lower down, not the bare floor: light it like crowns, with the sun shadow taken at crown height*/
  else if(fore>.35&&snow<.3&&smoothstep(700.0,1900.0,dist)>hash12(floor(i.pos.xy)*1.37+3.1)){id=3;film=saturate(at.r*63.75*.95/16.0);}
  o.a=float4(c,id/255.0);o.n=float4(octE(Nd),rough,id==2?0:film);o.mv=motionS(f,i.P);
  // night: street-lit built-up areas
  float urb=paved*f.night;if(urb>.01)urb*=litGround(f,i.P.xy);float3 em=float3(1.0,.66,.34)*urb*1.3e-4*(.35+.65*vnoise(absXY*.03))*smoothstep(2200.0,1200.0,zabs);o.e=float4(c*em*f.preExposure*3,1);return o;}
// ------------------------------------------------ depth clipmaps (top-down height + albedo)
struct CV{float4 pos[[position]];float2 uv;uint inst[[flat]];};
vertex CV vs_clip(uint vid[[vertex_id]],uint iid[[instance_id]],const device TerrainInst*I[[buffer(1)]],constant float4&c[[buffer(2)]]){float2 t=float2(vid&1,vid>>1);CV o;float2 p=(I[iid].org+t*I[iid].size-c.xy)/c.z*2-1;o.pos=float4(p,.5,1);o.uv=float2(t.x,1-t.y);o.inst=iid;return o;}
struct CO2{float h[[color(0)]];float4 c[[color(1)]];};
fragment CO2 fs_clip(CV i[[stage_in]],const device TerrainInst*I[[buffer(1)]],texture2d_array<float> H[[texture(0)]],texture2d_array<float> A[[texture(1)]],texture2d_array<float> img[[texture(2)]]){TerrainInst n=I[i.inst];CO2 o;float4 a=A.sample(sLin,n.geoUV.xy+i.uv*n.geoUV.zw,n.geoS);float cn=a.r*63.75;o.h=hTile(H,n.geoUV,n.geoS,n.hs.x,n.hs.y,i.uv)+(cn>.8?cn*.8:0);float3 c=img.sample(sLinM,n.imgUV.xy+i.uv*n.imgUV.zw,n.imgS).rgb;o.c=float4(mix(c,float3(.02,.05,.06),step(.5,a.g)*.8),a.g>.5?1:max(a.a,step(.8,cn))*.45);/*alpha: 1 water, up to .45 paved or under trees*/return o;}
struct ShP{uint clip;uint y0;uint pad0,pad1;float4 sun;};
kernel void cs_sunheight(texture2d_array<float,access::write> o[[texture(0)]],texture2d_array<float> H[[texture(1)]],constant Frame&f[[buffer(0)]],constant ShP&p[[buffer(1)]],constant Clip*cl[[buffer(2)]],uint2 id0[[thread_position_in_grid]]){
  uint2 id=uint2(id0.x,id0.y+p.y0);float R=o.get_width();uint c=p.clip;float2 u=(float2(id)+.5)/R;float2 P=cl[c].orgRel+float2(u.x,1-u.y)*cl[c].size;float h0=H.sample(sLin,u,c).r;
  float3 s=p.sun.xyz;float el=max(s.z,.004)/max(length(s.xy),1e-4);float2 dir=normalize(s.xy+1e-6);float best=-1e5,wd=.3;float t=cl[c].texel*.75;
  for(int i=0;i<110;i++){float2 q=P+dir*t;uint k=c;float2 v;for(;k<NCLIP;k++){v=(q-cl[k].orgRel)/cl[k].size;if(all(v>.002)&&all(v<.998)&&cl[k].texel>t*.004)break;}if(k>=NCLIP){k=NCLIP-1;v=(q-cl[k].orgRel)/cl[k].size;if(any(v<0)||any(v>1))break;}
    float hh=H.sample(sLin,float2(v.x,1-v.y),k).r;float z=hh-t*el-t*t/(2*RE);if(z>best){best=z;wd=t*.0093*(1+el*el);}t+=max(cl[c].texel*.8,t*.062);if(z<-3000&&hh<best-200&&t*el>5200)break;}
  if(s.z<-.01)best=1e5;
  // sky visibility (large-scale ambient occlusion)
  float vis=0;for(int a=0;a<8;a++){float an=(a+.5*hash12(float2(id)))*PI/4;float2 e=float2(cos(an),sin(an));float mt=0;float x=cl[c].texel*1.5;for(int j=0;j<7;j++){float2 v=(P+e*x-cl[c].orgRel)/cl[c].size;if(any(v<0)||any(v>1))break;mt=max(mt,(H.sample(sLin,float2(v.x,1-v.y),c).r-h0)/x);x*=2.1;}vis+=1-sq(mt)/(1+sq(mt));}
  best=clamp(best,-60000.0,60000.0);const float hi=floor(best/32)*32;/*half numbers hold no exact height above 2 km: whole steps of 32 m in x, the rest in w; blending works on both alike*/o.write(float4(hi,wd,vis/8,best-hi),id,0);}

// ------------------------------------------------ grass: instanced tufts around the camera, placed by a world-locked hash
struct GrP{int cx,cy;float rx,ry;float cell;uint n;float r0,r1;uint blades;float hgt,wid,pad;};
struct GV{float4 pos[[position]];float3 c;float3 n;float4 cur,prev;float hh;};
inline uint gpcg(uint v){uint s=v*747796405u+2891336453u;uint w=((s>>((s>>28u)+4u))^s)*277803737u;return (w>>22u)^w;}
inline float gh(thread uint&h){h=gpcg(h);return float(h>>8)/16777216.0;}
vertex GV vs_grass(uint vid[[vertex_id]],uint iid[[instance_id]],constant Frame&f[[buffer(0)]],constant GrP&p[[buffer(1)]],texture2d_array<float> CH[[texture(0)]],texture2d_array<float> CA[[texture(1)]]){
  GV o;o.pos=float4(0,0,-1,1);o.c=0;o.n=float3(0,0,1);o.cur=o.prev=float4(0,0,0,1);o.hh=0;int ix=iid%p.n,iy=iid/p.n;uint h=gpcg(uint(p.cx+ix)*73856093u^gpcg(uint(p.cy+iy)*19349663u+p.blades));
  float2 xy=float2(p.rx,p.ry)+(float2(ix,iy)+float2(gh(h),gh(h)))*p.cell;float d=length(xy);if(d<p.r0*.88||d>p.r1)return o;float2 hf=normalize(f.fwd.xy+1e-5);if(d>4&&dot(xy/d,hf)<.15&&f.fwd.z>-.8)return o;
  float keep=smoothstep(p.r0*.88,p.r0,d+.001)*(1-smoothstep(p.r1*(p.r1>100?.42:.78),p.r1,d));if(gh(h)>keep)return o;float far=smoothstep(22.0,75.0,d);/*far tufts melt into the ground they stand on*/
  float2 u=(xy-f.clip[0].orgRel)/f.clip[0].size;if(any(u<.002)||any(u>.998))return o;u.y=1-u.y;float4 a=CA.sample(sLinM,u,0,level(0));if(a.a>.12)return o;float3 c=a.rgb;float l=lum(c);float exg=(2*c.g-c.r-c.b)/(c.r+c.g+c.b+.001);
  float gmx=max(c.r,max(c.g,c.b));float veg=smoothstep(-.015,.05,exg)*smoothstep(.36,.26,l)*max(smoothstep(.12,.22,(gmx-min(c.r,min(c.g,c.b)))/(gmx+.001)),smoothstep(.02,.05,exg));if(gh(h)>veg)return o;float z=CH.sample(sLin,u,0).r;if(f.snowLine<8000&&z>f.snowLine)return o;c=orthoAlb(c);
  uint b=vid/9,k=vid%9;float2 off=float2(gh(h),gh(h))*0;uint hb=gpcg(h+b*977u);off=(float2(gh(hb),gh(hb))-.5)*p.cell*1.5;xy+=off;float an=gh(hb)*6.2832,ln=.25+gh(hb)*.75;float2 dir=float2(cos(an),sin(an));
  float px=d*f.up.w*2/f.renderSize.y;float pat=vnoise((float2(p.cx+ix,p.cy+iy)*p.cell)*.21);float H=p.hgt*(.45+.75*gh(hb))*(.55+.9*pat);float w=max(p.wid,px*.85)*(.7+.6*gh(hb));
  const float2 T[9]={float2(-1,0),float2(1,0),float2(-.8,.5),float2(-.8,.5),float2(1,0),float2(.8,.5),float2(-.8,.5),float2(.8,.5),float2(0,1)};float2 t=T[k];float g=t.y;
  float3 P0=float3(xy,z-f.camAbs.z);P0.z-=curv(xy);float2 vd=normalize(xy+1e-4);float2 side=normalize(mix(float2(-dir.y,dir.x),float2(-vd.y,vd.x)*(dot(float2(-dir.y,dir.x),float2(-vd.y,vd.x))<0?-1:1),.65));
  float sway=sin(f.time*2.1+xy.x*.0+float(p.cx+ix)*p.cell*.6+float(p.cy+iy)*p.cell*.35)*.05+.04*sin(f.time*5.3+an);float3 P=P0+float3(side*t.x*w*.5+dir*(ln*g*g*H*.7)+float2(sway)*g*H,g*H*(1-.18*ln*g)-.015);
  float v=mix(.82,.94,far)+mix(.36,.12,far)*gh(hb);float3 dry=float3(1.18,1.02,.72);o.c=c*v*mix(float3(1),dry,gh(hb)*.5*(1-.7*far))*mix(mix(.62,.90,far),mix(1.42,1.10,far),g);o.n=normalize(float3((dir*.35+side*t.x*.25)*(1-.85*far),1));o.hh=max(g,far*.85);o.pos=f.viewProjJ*float4(P,1);o.cur=f.viewProj*float4(P,1);o.prev=f.prevViewProj*float4(P+f.camDelta.xyz,1);return o;}
fragment GB fs_grass(GV i[[stage_in]]){GB o;o.a=float4(i.c,1/255.0);o.n=float4(octE(normalize(i.n)),.82,0);o.mv=motion(i.cur,i.prev);o.e=float4(0,0,0,mix(.55,1.0,i.hh));return o;}
