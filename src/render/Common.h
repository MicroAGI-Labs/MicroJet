#pragma once
#import <Metal/Metal.h>
#import <Foundation/Foundation.h>
#include <simd/simd.h>
#include <string>
#include <vector>
#include <unordered_map>
#include <functional>
#include <memory>
#include <future>
#include <cmath>
#include "ShaderTypes.h"
#include "../../third_party/single/json.hpp"
using json = nlohmann::json;
// Lists that are big for a moment while loading: straight from the system and straight back, because malloc keeps such blocks (it counts as memory of the game).
void* bigAlloc(size_t n); void bigFree(void*,size_t n); std::shared_ptr<const uint8_t> mapFile(const std::string& f,size_t* n);/*the file itself, or unpacked from <f>.lz (the small packages, tools/squeeze.py)*/ uint8_t* unpackFile(const std::string& f,size_t* n);/*<f>.lz in memory of its own (munmap), nullptr if there is none*/ size_t fileBytes(const std::string& root,const std::string& f);/*size of a picture, also of one that was left out because its packed form is there; 0: no such file*/
template<class T> struct BigA { using value_type=T; BigA()=default; template<class U> BigA(const BigA<U>&){} T*allocate(size_t n){return (T*)bigAlloc(n*sizeof(T));} void deallocate(T*p,size_t n){bigFree(p,n*sizeof(T));} template<class U> bool operator==(const BigA<U>&)const{return true;} };
template<class T> using BigVec=std::vector<T,BigA<T>>;
typedef simd_double3 double3; typedef simd_double3x3 double3x3;
inline double3 d3(double x,double y,double z){return simd_make_double3(x,y,z);}
inline float3 f3(double3 v){return simd_make_float3((float)v.x,(float)v.y,(float)v.z);}
inline float4 f4(double3 v,float w){return simd_make_float4((float)v.x,(float)v.y,(float)v.z,w);}
// World quadtree constants (pipeline/common.py)
namespace world { constexpr double BASE=51.2, OE=2030569.6, ON=141139.2; constexpr int TOP=15; inline double tsize(int L){return BASE*(double)(1u<<L);} }
// WGS84 <-> LV95 (swisstopo approximate formulas, ~1 m, smooth) ; origin of our tangent world
void lv95FromWgs(double latDeg,double lonDeg,double&e,double&n);
void wgsFromLv95(double e,double n,double&latDeg,double&lonDeg);
double gridConvergenceDeg(double latDeg,double lonDeg);   // true north -> grid north (deg, + = grid north is east of true north)
/* How much memory the picture may use. A tablet has 8 to 16 GB for everything, so there the pools and maps are smaller; the aircraft is the same. MICROJET_TABLET=1 tries it on the Mac. */
struct Budget { bool tablet=false,phone=false;/*a phone is also a tablet, with less around the aircraft*/ int tiles=2048,clipRes=4096,sunRes=2048; float trees=6800,houses=11000; };
struct Ctx {
    Budget budget;
    id<MTLDevice> dev; id<MTLCommandQueue> q; std::string root,shaderDir;/*empty: src/render/shaders below the root*/ id<MTLResidencySet> resid=nil;
    std::unordered_map<std::string,id<MTLComputePipelineState>> cps; std::unordered_map<std::string,id<MTLLibrary>> libs;
    id<MTLLibrary> lib(const std::string& file); id<MTLLibrary> build(const std::string& file)const; std::unordered_map<std::string,std::shared_future<id<MTLLibrary>>> pre; void ahead();/*compile all files in the background while the aircraft loads*/ id<MTLComputePipelineState> cs(const std::string& file,const std::string& fn);
    id<MTLRenderPipelineState> rp(const std::string& file,const std::string& vs,const std::string& fs,std::vector<MTLPixelFormat> col,MTLPixelFormat depth,int blend=0,int samples=1); // blend 1 = premultiplied over, 2 = additive
    void memList();/*SKY_MEM=1: what the graphics memory is used for, printed with "bench"*/
    id<MTLTexture> tex2D(MTLPixelFormat f,int w,int h,int mips=1,MTLTextureUsage u=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite|MTLTextureUsageRenderTarget,int arr=0,MTLStorageMode sm=MTLStorageModePrivate,MTLTextureType force=(MTLTextureType)99);
    id<MTLTexture> tex3D(MTLPixelFormat f,int w,int h,int d,int mips=1);
    id<MTLBuffer> buf(size_t n,const void* data=nullptr); void add(id<MTLAllocation> a);void forget();/*the flight is over: let go of all its graphics memory (what is bound directly, like the interface, needs no entry)*/
};
inline void dispatch(id<MTLComputeCommandEncoder> e,id<MTLComputePipelineState> p,int w,int h=1,int d=1){[e setComputePipelineState:p];[e dispatchThreads:MTLSizeMake(w,h,d) threadsPerThreadgroup:(d>1?MTLSizeMake(4,4,4):h>1?MTLSizeMake(8,8,1):MTLSizeMake(64,1,1))];}
