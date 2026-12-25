#pragma once
inline float rem(float v,float a,float b,float c,float d){return c+(v-a)/(b-a)*(d-c);}
// ------------------------------------------------ density
struct CT{texture3d<float> base,det;texture2d<float> wx;/*coverage map made by cs_weather for the current cover*/texture2d<float> rel;};
constant float WX=65536.0;
constant float2 RELO=float2(2030569.6-2500000,141139.2-1100000);constant float RELS=1677721.6; // relief map: south-west corner relative to camAbsBig, size
inline float2 cxy(constant Frame&f,float2 rel){return rel+f.cloudOrg+f.windOffset;}
// over high ground the air has to rise further before it condenses: the cloud base follows the regional relief (rel = terrain height averaged over about 15 km)
inline float liftAt(constant Frame&f,CT t,float2 rel){if(f.cloudLiftMax<1)return 0;float2 u=(f.camAbsBig.xy+rel-RELO)/RELS;float r=t.rel.sample(sLin,float2(u.x,1-u.y),level(0)).r;float x=r+1000-f.cloudBase;return f.cloudLiftK*(x>400?x:x<-400?0:(x+400)*(x+400)/1600);}
inline float cellK(float cover){return 1-smoothstep(.58,.85,cover);} // 1 = single fair-weather cumulus, 0 = layers
inline float covAt(constant Frame&f,CT t,float2 xy,thread float&ty){float4 w=t.wx.sample(sRep,xy/WX,level(0));ty=w.g;float c=f.cloudCover;float r=w.r,br=cellK(c);return saturate((r-(1-c)*.86+.05)/(max(.12,.42-.25*c)+.16*br));}
inline float cloudDens(constant Frame&f,CT t,float3 P,float z,bool cheap,float lod){
  float th=f.cloudTop-f.cloudBase;float2 xy=cxy(f,P.xy);float ty;float cov=covAt(f,t,xy,ty);if(cov<=.001)return 0;
  float bz=f.cloudBase+liftAt(f,t,P.xy)+(ty-.5)*120;float top=mix(.32,1.0,saturate(ty*.55+cov*.6+f.stormy*.4-.12));{/*single cumulus: a dome, low at the edge of the cell and highest in its middle*/float br=cellK(f.cloudCover)*(1-f.stormy);top=mix(top,mix(.12,1.0,saturate(cov*(.46+.78*ty))),br);}float h=(z-bz)/(th*top);if(h<=0||h>=1)return 0;
  float prof=smoothstep(0.0,.09,h)*saturate((1-h)*mix(3.2,1.7,ty));               // flat base, billowing top
  float3 q=float3(xy,z);q.xy+=h*float2(260,120);                                       // shear
  float4 n=t.base.sample(sRep3,q/float3(5200,5200,4600),level(lod));float fb=n.g*.625+n.b*.25+n.a*.125;float b=saturate(rem(n.r,fb-1,1,0,1));
  float cvh=cov*mix(1.0,saturate(1.22-h),.7*(1-f.stormy*.6));float d=saturate(rem(b*prof,1-cvh*.98,1,0,1))*mix(cvh,1.0,.25);if(d<=0)return 0;
  if(!cheap){float4 e=t.det.sample(sRep3,(q+float3(0,0,-f.time*1.2))/760.0,level(max(0.0,lod)));float df=e.r*.625+e.g*.25+e.b*.125;float m=mix(df*.7,1-df,saturate(h*6));d=saturate(rem(d,m*mix(.62,.40,cov*(1-h)),1,0,1));
    if(lod<.5){float4 e2=t.det.sample(sRep3,q/140.0,level(0));float df2=e2.r*.6+e2.g*.4;d=saturate(rem(d,mix(df2*.6,1-df2,saturate(h*6))*.24*(1-lod*2),1,0,1));}}
  return d*mix(.5,1.25,saturate(h*1.6))*f.cloudDensity;}                              // relative 0..1; extinction = d*SIG
constant float SIG=.055; // 1/m
inline float2 shell(float cz,float dz,float h){ // t of crossing altitude h: cz+dz t+(1-dz²)t²/2R=h
  float a=(1-dz*dz)/(2*RE),b=dz,c=cz-h;if(a<1e-12)return float2(-c/b,1e9);float D=b*b-4*a*c;if(D<0)return float2(-1,-1);D=sqrt(D);return float2((-b-D)/(2*a),(-b+D)/(2*a));}
inline float zAt(constant Frame&f,float3 P){return P.z+f.camAbs.z+curv(P.xy);}
inline float odSun(constant Frame&f,CT t,float3 P,float3 s,float lod,float j){float od=0,st=45,x=0;for(int i=0;i<6;i++){float3 q=P+s*(x+st*(.3+.4*j));float z=zAt(f,q);if(z>f.cloudTop+f.cloudLiftMax)break;od+=cloudDens(f,t,q,z,i>1||lod>1.2,lod+i*.4)*st;x+=st;st*=1.85;}return od*SIG;}
inline float3 shSky(constant Frame&f,float3 n){return max(float3(0),f.sh[0].rgb*.282095+f.sh[1].rgb*.488603*n.y+f.sh[2].rgb*.488603*n.z+f.sh[3].rgb*.488603*n.x);}
// Share of the direct sun that spreads through a closed deck: grazing light hardly reaches its top, and the marched path towards the sun is too short to show that.
inline float grazing(constant Frame&f){return mix(1.0,saturate((f.sunDir.z+.012)/.15),smoothstep(.12,.80,f.cloudCover)*step(-.12,f.sunDir.z));}
// Light of the clear sky on top of a cloud layer. Below a closed deck the measured sky (shSky) is only the deck itself: its own colour would feed back and turn it brown at low sun.
inline float3 skyAbove(constant Frame&f,float3 up){float w=smoothstep(.12,.80,f.cloudCover)*step(-.10,f.sunDir.z);if(w<=0)return up;const float K[8]={.0004,.0012,.007,.024,.045,.068,.100,.140};/*diffuse / direct light outside the atmosphere at sun elevations -4 -2 0 3 7 15 30 60*/const float X[8]={-4,-2,0,3,7,15,30,60};
  float e=asin(clamp(f.sunDir.z,-1.0,1.0))*57.2958;int i=0;while(i<6&&e>X[i+1])i++;float k=exp2(mix(log2(K[i]),log2(K[i+1]),saturate((e-X[i])/(X[i+1]-X[i]))));float3 c=mix(float3(.62,1.0,1.95),float3(.80,1.0,1.42),smoothstep(0.0,25.0,e));return mix(up,f.sunE.rgb*k*c/PI,w);}
// low sun: its light has crossed other clouds far outside the short march. The cloud shadow map holds the optical depth of the whole slanted path through the layer
inline float odFar(constant Frame&f,texture2d<float> C,float3 P,float z,float3 s){float w=smoothstep(.34,.14,s.z);if(w<=0)return 0;float sz=max(s.z,.06);float2 q=P.xy+s.xy/sz*(f.cloudBase-60-z);float2 u=(q-f.cloudShadowOrg)/f.cloudShadowSize;if(any(u<.01)||any(u>.99))return 0;
  float4 c=C.sample(sLin,float2(u.x,1-u.y),level(0));float a=saturate((c.x-z)/max(c.x-f.cloudBase,60.0));return w*c.z*a;}/*c.x: height at which the ray to the sun leaves the clouds: no shadow there, all of it at the base*/
