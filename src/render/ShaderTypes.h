// Shared between C++ and Metal.
#pragma once
#ifdef __METAL_VERSION__
#include <metal_stdlib>
using namespace metal;
#define CONSTANT constant
typedef packed_float3 pf3;
#else
#include <simd/simd.h>
#include <stdint.h>
typedef simd_float2 float2; typedef simd_float3 float3; typedef simd_float4 float4; typedef simd_float4x4 float4x4; typedef simd_uint4 uint4; typedef simd_uint2 uint2; typedef uint32_t uint;
struct pf3 { float x, y, z; };
#endif
#define NCLIP 5
#define NCASC 4
#define CLIP_RES 4096
struct Clip { float2 orgRel; float size; float texel; float2 snapAbs; float2 pad; };         // orgRel: camera-relative SW corner
struct Scar { float4 p; float4 r; };                                                             // place on the aircraft + amount 0..1, half size + kind (0 scraped, 1 burnt)
struct Frame {
  float4x4 viewProj, viewProjJ, prevViewProj;       // camera-relative
  float4 right, up, fwd;                            // .w = tan half fov x, tan half fov y, near
  float4 prevRight, prevUp, prevFwd;
  float4 camDelta;                                  // cam - prevCam
  float4 camAbs;                                    // camera world position modulo 8192 m (xy), z = altitude MSL
  float4 camAbsBig;                                 // camera world xy - region origin (low precision, metres), z alt
  float4 sunDir, sunE;                              // direction TO sun, irradiance at TOA (rgb)
  float4 moonDir, moonE;
  float2 renderSize, displaySize; float2 jitter, prevJitter;
  float time, dt; uint frameIndex; float preExposure;
  float exposure, edrMax, fovY, night;              // night 0 day..1 night
  // weather
  float cloudCover, cloudBase, cloudTop, cloudDensity; float cirrus, haze, fogDensity, fogHeight; float precip, wetness, snowLine, cloudLiftK;
  float2 windOffset; float2 cloudShadowOrg; float cloudShadowSize; float turbidity; float lightning; float stormy;
  float2 cloudOrg; float treeFar, cloudLiftMax;                      // camera world xy modulo cloud tiling
  Clip clip[NCLIP]; Clip shClip[NCLIP];
  float4x4 cascVP[NCASC]; float4 cascInfo[NCASC];   // x = far range, y = texel world size
  float4x4 acInv;                                   // camera-relative -> aircraft frame
  float4 acPos;                                     // aircraft position camera-relative, w = bounding radius (0 none)
  uint numLights; uint flags; float interior; float cabinLight;
  float lateScr, sharpIn; float clearing, padS;            // 1: the light of the cockpit screens is added to the finished picture at full size (fs_screen) | flight deck: texture level finer (< 0) than one texel per shown point
  float4 rtK;                                       // x = exposure now / in the last frame, for the ray-tracing results kept from it
  float4 sh[9];                                     // sky irradiance SH (rgb)
  float4 rainOff;                                   // accumulated fall/wind drift of the drops modulo 32 m (xyz), w = 1 snow
  float4 rainVel;                                   // drop velocity relative to the camera (m/s, xyz), w = intensity 0..1
  float4 glass;                                     // x = rain on the windscreen 0..1, y = airspeed m/s, z = shutter time s, w = moisture on the inside 0..1
  float4 wipA[2], wipB[2], wipC[2], wipD[2];        // wipers (aircraft frame): pivot + swing rad | axis + phase | blade pivot + period s | D.w = seconds since switched on | E.xy = blade range along the arm, z = rain repellent on that pane
  float4 wipE[2];
  float4 season;                                    // x = grass dull and brown 0..1, y = autumn leaves, z = broadleaf trees and larches bare
  float4 crack;                                     // shattered windscreen: centre (aircraft frame), w = amount
  Scar scar[12]; uint4 scars;                       // x = number
  float4 storm[24], stormB[24];                     // thunderstorm cells, nearest first: camera-relative xy, radius, cloud base (m MSL) | top (m MSL), tower 0..1, anvil 0..1, rain 0..1
  float4 stormC;                                    // x number of cells, zw direction the wind blows to aloft
  float4 rwy[8];                                    // nearest runways, both ends camera-relative (unused ones far away): no street or flood light there
  float4 eyeOff;                                    // this camera minus the origin of the aircraft acceleration structure (external cameras, w = 1 there)
  float4 ash[4];                                    // volcanic ash, see shaders/ashfn.h
  float4 flash;                                     // lightning inside a cloud: camera-relative position, brightness
};
struct Vapor { pf3 a; float ra; pf3 b; float rb; float da, db; float arc, kind; pf3 col; float noise; };        // soft volume along a..b (Gaussian radius ra..rb, density da..db 1/m) ; kind 0 segment, 1 puff, 2 heat haze, 3 flame
struct TerrainInst { float2 org; float size; uint level; float4 imgUV, imgUVp, geoUV, geoUVp; uint imgS, imgSp, geoS, geoSp; float4 hs; /*base,scale,baseP,scaleP*/ float2 morph; float2 absOrg; };
struct ModelInst { float4x4 m, mPrev; float4 nrm0, nrm1, nrm2; uint material; float flexL, flexR, flexLp; float flexRp; float alpha; uint flags; uint node; float4 up; /*direction in which the wings flex*/ float4 cut, cutAx; };   // flags: 1 interior, 2 people, 4 broken (only the part with cut.x < dot(cutAx, L) < cut.y is there, cutAx.w = seed), 8 own aircraft (scars), 16 torn tyre (cutAx.xyz = hub, cut.x = radius of the rim, cut.y = of the tyre)
struct Vtx { pf3 p; pf3 n; float u, v; float u1, v1; };
struct RTInst { uint firstIndex; uint vertexBase; uint material; uint flags; };
struct LightGPU { float4 posR; float4 dirCos; float4 color; float4 extra; };                  // pos cam-rel + radius, dir + cos outer, rgb intensity, (cosInner, flare size, onAircraft)
struct TreeInst { ushort x,y,z,h,w,pack; uint tint; };   // x, y: 1/65535 of the tile; z: number of the height map; h, w: cm
struct BldVtx { short x, y; unsigned short z; unsigned char kind, seed; short nx, ny; short u, v; uint col; };   // xy: 1/32 m rel tile centre , z: 1/10 m
struct BldTile { float4 org; };
struct PointLight { pf3 p; float intensity; pf3 dir; float cone; uint col; float size; uint kind; float pad; };
