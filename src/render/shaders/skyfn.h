#pragma once
inline float3 msLUT(texture2d<float> M,float h,float mu){return M.sample(sLin,float2(mu*.5+.5,sqrt(saturate(h/(Rt-Rg))))).rgb;}
// ---- height-field sun shadow lookup (see clip.metal) -----
inline float terrainSun(constant Frame&f,texture2d_array<float> S,float3 P){ // P camera-relative (with curvature)
  float z=P.z+f.camAbs.z+curv(P.xy);for(uint c=0;c<NCLIP;c++){float2 u=(P.xy-f.shClip[c].orgRel)/f.shClip[c].size;if(all(u>.004)&&all(u<.996)){float4 h=S.sample(sLin,float2(u.x,1-u.y),c);float2 s=float2(h.x+h.w,h.y);return smoothstep(-1.0,1.0,(z-s.x)/max(s.y,.2));}}return 1;}
inline float cloudShadow(constant Frame&f,texture2d<float> C,float3 P){ // projected along the sun onto the cloud-base plane
  float z=P.z+f.camAbs.z+curv(P.xy);float3 s=f.sunDir.xyz;float sz=max(s.z,.06);float2 q=P.xy+s.xy/sz*(f.cloudBase-60-z);float2 u=(q-f.cloudShadowOrg)/f.cloudShadowSize;if(any(u<0)||any(u>1))return 1-.6*f.cloudCover*f.cloudCover;
  float4 c=C.sample(sLin,float2(u.x,1-u.y));float t=max(0.0,c.x-z);float od=min(c.z,c.y*t);return exp(-od)*.93+.07*exp(-od*.2);}
inline float3 shE(constant Frame&f,float3 n){ // irradiance / PI
  float3 r=f.sh[0].rgb*.886227+2*.511664*(f.sh[1].rgb*n.y+f.sh[2].rgb*n.z+f.sh[3].rgb*n.x)+2*.429043*(f.sh[4].rgb*n.x*n.y+f.sh[5].rgb*n.y*n.z+f.sh[7].rgb*n.x*n.z)+f.sh[6].rgb*(.743125*n.z*n.z-.247708)+.429043*f.sh[8].rgb*(n.x*n.x-n.y*n.y);return max(r,float3(0))/PI;}
