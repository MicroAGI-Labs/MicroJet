#pragma once
#include "Common.h"
#include "ShaderTypes.h"
#include <vector>
#include <string>
// Moving road traffic. <world>/traffic.bin (pipeline/bake_roads.py) holds routes: points every 12 m at most with the travel time from the start.
// Every lane is a timetable without end: car k leaves at k*headway (plus a little chance) and is where a car that long under way has to be. Nothing is simulated or stored, only what is near is worked out.
struct PropI{float x,y,z,hd;float nx,ny;uint32_t col;float sc;float vx,vy;};   // camera-relative place, heading (rad from east), ground slope, paint, length factor, way since the last frame : same struct in model.metal
class Roads{ public: explicit Roads(const std::string&world,bool still=false);~Roads();Roads(const Roads&)=delete;bool ok=false;
    struct Car{PropI o;int kind;float r;};std::vector<Car> cars;std::vector<PointLight> lights;std::vector<uint32_t> hide;uint32_t items=0;bool still=false;/*tablet and phone: no moving cars, only the list of photographed ones to leave out*//*photographed vehicles on these roads, and the number of all in props.bin*/
    void update(double3 cam,const float4 pl[5],float zoom,double time,float hour,float night,const std::vector<float>&len,const std::vector<int>&cars,const std::vector<int>&vans,const std::vector<int>&trucks,const std::vector<int>&buses,bool cut);
private: struct Pt{int32_t x,y;float z,t;uint8_t d,fl;int16_t hd;};struct Chain{uint32_t first,n;float h;uint8_t one,cls,nl,pad;float off[3],fac[3],T,len;};struct Run{uint32_t chain,first,n;};
    struct Span{const Pt*p=nullptr;size_t n=0;const Pt&operator[](size_t i)const{return p[i];}size_t size()const{return n;}const Pt*begin()const{return p;}const Pt*end()const{return p+n;}} pt;/*180 MB for the whole country: read from the file as needed, not kept in memory*/void*map=nullptr;size_t mapN=0;std::vector<Chain> ch;std::vector<Run> run;std::vector<uint32_t> cell;int nx=0,ny=0;double last=-1;
};
