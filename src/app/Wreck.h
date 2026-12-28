#pragma once
#include "../render/Renderer.h"
#include "../core/PropertyBus.h"
#include <list>
class Effects;
// What the damage model (src/fdm/Damage.cpp) breaks becomes visible here: nodes vanish from the aircraft and fall as pieces with their own mass, air drag and tumbling; cut planes, scrape and burn marks, flames, smoke, leaks and sparks.
// Which nodes belong to what: "wreck" in aircraft.json (fragment damage.json). Without that block nothing is shown, the physics still works.
class Wreck{ public:
    void load(const json&cfg,const AircraftModel&);void clear(AircraftModel&);
    void step(PropertyBus&,AircraftModel&,Effects&,HeightQuery&,double3 P,const simd_double3x3&R,double3 wind,double snowLine,double dt);   // after the flight model, before AircraftModel::animate
    void settle(PropertyBus&b,AircraftModel&ac,Effects&fx,HeightQuery&hq,double3 P,const simd_double3x3&R,double3 wind,double snowLine){/*replay that begins with a broken aircraft: what is gone is gone, without pieces in the air*/clear(ac);evSeq=(int)std::max(0.,std::min(1e9,b.get("dmg/ev-seq")));for(int k=0;k<4;k++)bang[k]=1e9;step(b,ac,fx,hq,P,R,wind,snowLine,0);pieces.clear();dots.clear();}
    void build(SceneIn&,const PropertyBus&);                                    // pieces, scars, sparks, light of the flames
    size_t count()const{return pieces.size();}double3 follow()const{return pieces.empty()?d3(0,0,0):pieces.back().pos;}
private:
    struct Cut{std::string prop;simd_float3 ax;double end=0;bool front=false,leak=false;double kgm=1000,cd=1;std::vector<int> nodes;double cur=99,seed=0;};
    struct Part{std::string prop,fire;double mn=.5,kg=100;bool each=false;std::vector<int> nodes;bool on=true;};
    struct Piece{int id;AircraftModel::Pose pose;double3 c,half,pos,vel,om,cp;simd_double3x3 R;double m=100,cd=1,burn=0,age=0,rest=0;bool down=false;};
    struct Tyre{std::string prop;int node;simd_float3 c;float r;};struct Mark{std::string scrape,burn;double3 p,h;double k=0;};struct Fire{std::string prop,alive;double3 p;double size,acc=0;};struct Leak{std::string prop;double3 p;double acc=0;};struct Spark{std::string prop;double3 p;double spread=0;bool split=false;double acc=0;};struct Dot{double3 p,v;float age,life,i;};
    std::vector<Cut> cuts;std::vector<Part> parts;std::vector<Tyre> tyres;std::vector<Mark> marks;std::vector<Fire> fires;std::vector<Leak> leaks;std::vector<Spark> sparks;std::vector<double3> engs;std::list<Piece> pieces;std::vector<Dot> dots;std::string glassProp;double3 glassAt;double glass=0;
    std::vector<std::pair<double3,double>> glow;int evSeq=0;double3 mainAt=d3(33.3,5.3,-5.8),noseAt=d3(4.6,0,-5.8),doorAt=d3(18.9,3,-.4);double bang[4]={0,0,0,0},nextId=0,first=0,last=0;bool any=false;double time=0;uint32_t rs=7;double rf(){rs=rs*1664525u+1013904223u;return (rs>>8)/16777216.;}double rs1(){return rf()*2-1;}
    void spawn(AircraftModel&,const std::vector<int>&nodes,const Cut*c,double lo,double hi,double kg,double cd,double burn,double3 P,const simd_double3x3&R,double3 vel,double3 om);
    void event(const std::string&,PropertyBus&,Effects&,double3 P,const simd_double3x3&R,double3 vel);
};
