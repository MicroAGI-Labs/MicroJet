#pragma once
#include "Terrain.h"
#include <deque>
// Trees (GPU scattered from the canopy-height map), buildings (baked), light sprites (baked + dynamic).
class Scenery{ public: Scenery(Ctx&,Terrain&,const std::string&world); ~Scenery();
    float treeDist=6800,bldDist=11000; int treesDrawn=0,bldDrawn=0;void relieve(float k){/*short of memory or too hot: woods and houses reach only k times as far, and spare memory is given back*/const float a=std::max(1800.f,c.budget.trees*k),b=std::max(3000.f,c.budget.houses*k);if(a==treeDist&&b==bldDist)return;trim|=a<treeDist;treeDist=a;bldDist=b;}bool trim=false;uint32_t trimAt=0;
    void update(id<MTLCommandBuffer>,double3 cam,uint32_t frame,const float4 pl[5],float zoom);float treeFar=6800;float pxRad=900;/*pixels per radian of the picture*/
    void drawGBuffer(id<MTLRenderCommandEncoder>,id<MTLBuffer> fb,size_t off,double3 cam,const float4 pl[5],id<MTLTexture> dc,id<MTLTexture> dn);
    void drawGrass(id<MTLRenderCommandEncoder>,id<MTLBuffer> fb,size_t off,double3 cam,float agl,id<MTLTexture> clipH,id<MTLTexture> clipA,const float4 pl[5]);float grass=1; // near-field grass, 0 switches it off
    void drawShadow(id<MTLRenderCommandEncoder>,id<MTLBuffer> fb,size_t off,double3 cam,uint32_t casc,double3 centre,float radius,const float4x4&vp);
    void drawLights(id<MTLRenderCommandEncoder>,id<MTLBuffer> fb,size_t off,double3 cam,const float4 pl[5],id<MTLTexture> depth,id<MTLTexture> aT,float night,const std::vector<PointLight>&dyn);
    size_t treeTiles()const{return trees.size();}
private: Ctx&c;Terrain&t;std::string dir;
    /*share of the trees that is drawn at a distance; the rest grows wider, so that the wood stays closed*/float share(float d)const{return c.budget.tablet?(d<900?1:std::max(.34f,1-(d-900)/3000)):d<2200?1:std::max(.45f,1-(d-2200)/5200);}
    struct TT{id<MTLBuffer> inst,cnt;int n=-1;uint32_t frame=0,use=0;double3 org;float zlo=0,zhi=4900,base=0,scale=0;bool fine=false;};std::unordered_map<uint64_t,TT> trees;std::vector<TT> pool;id<MTLTexture> atC,atN;id<MTLBuffer> spB;
    struct BT{id<MTLBuffer> v;uint32_t n=0,nb[5]={};/*nb[k]: vertices of the triangles wider than BW[k] metres; they come first*/double3 org;float lo=0,hi=0;int state=0;uint32_t use=0;};std::unordered_map<uint64_t,BT> bld;struct LT{id<MTLBuffer> v;uint32_t n=0,nAlways=0;double3 org;int state=0;uint32_t use=0;};std::unordered_map<uint64_t,LT> lts;std::unordered_map<uint64_t,int> bHave,lHave;
    std::thread th;std::mutex mx;std::condition_variable cv;bool quit=false;std::deque<std::pair<int,uint64_t>> jobs;std::vector<std::pair<uint64_t,BT>> doneB;std::vector<std::pair<uint64_t,LT>> doneL;void worker();
    id<MTLRenderPipelineState> psT,psTs,psB,psBs,psL,psG;id<MTLDepthStencilState> ds,dsN;id<MTLBuffer> dynB[3];int di=0;uint32_t fr=0;id<MTLBuffer> quad;
    static uint64_t K(uint32_t x,uint32_t y){return ((uint64_t)x<<32)|y;}
};
