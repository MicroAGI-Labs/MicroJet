#pragma once
#include "Model.h"
#include "Terrain.h"
#include "../core/PropertyBus.h"
#include "Roads.h"
#include <thread>
// Parked cars, trucks and ground equipment: instanced 3D models at the places where the aerial photo shows them.
// Models: aircraft/common/ground/props (props.glb + props.json, made by build.py); places: <world>/props.bin (pipeline/place_props.py).
class Props{ public: Props(Ctx&,Terrain&,const std::string&world); ~Props();
    void update(double3 cam,const float4 pl[5],float zoom,double time,float hour,float night,bool cut); int drawn=0; Roads roads;/*moving traffic*/ bool showTraffic=true; bool ok=false;
    void drawGBuffer(id<MTLRenderCommandEncoder>,id<MTLBuffer> fb,id<MTLDepthStencilState>);
    void drawShadow(id<MTLRenderCommandEncoder>,double3 cam,double3 centre,float radius,const float4x4&vp,bool aircraftOnly=false);
private: Ctx&c;Terrain&t;PropertyBus bus;std::unique_ptr<AircraftModel> m;struct Kind{int node[4]={-1,-1,-1,-1};float len=4.5f,vis=4.5f;bool big=false;/*aircraft*/};std::vector<Kind> kinds;std::vector<float> lenK;std::vector<int> kCar,kVan,kTruck,kBus;std::vector<uint8_t> gone;/*photographed on a road with moving traffic*/
    struct Item{float x,y,hd,sc;uint32_t col;uint16_t kind,flags;};struct Cell{double e,n;uint32_t first,count;};std::vector<Item> it;std::vector<Cell> cells;std::vector<uint8_t> cb;/*cell with aircraft*/std::vector<simd_float3> gz;/*height, slope x y*/std::vector<std::atomic<int>> st;/*0 none 1 asked 2 ready*/
    struct Draw{int kind,lod;uint32_t first,n;};std::vector<Draw> dl;std::vector<std::vector<PropI>> bk;id<MTLBuffer> ib[3],sb[3];int k=0;size_t sUsed=0;id<MTLRenderPipelineState> ps,psS;
    std::thread th;std::mutex mx;std::condition_variable cv;std::vector<int> jobs;bool quit=false;void worker();void emit(id<MTLRenderCommandEncoder>,const Draw&,bool sh);
};
