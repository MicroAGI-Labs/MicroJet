#pragma once
#include "../render/Renderer.h"
#include "../core/PropertyBus.h"
#include <deque>
/*how much of the bending of the wing tip a place on the wing has (same curve as in the models)*/inline double wingBend(double y,double tipY){const double r=.095*tipY+.2,e=std::min(1.,std::max(0.,(fabs(y)-r)/(tipY+2-r)));return e*e*(6-4*e+e*e)/3;}
struct WeatherSet;
// Everything the aircraft leaves in the air: contrails, flap-edge and tip vortices, tyre smoke, spray from wet or snowy runways, jet heat haze. Also rain drift and wiper state for the glass.
class Effects{ public:
    void load(const json&cfg);void clear();
    void step(PropertyBus&b,const WeatherSet&w,double3 P,const simd_double3x3&R,double dt);
    void build(SceneIn&s,const PropertyBus&b,const WeatherSet&w,double elevAcft,double realDt,const class Traffic*tr=nullptr);
    void puff(double3 p,double3 v,float life,float r0,float r1,float tau,float drag,simd_float3 col,float heat=0,float rise=0){puffs.push_back({p,v,0,life,r0,r1,tau,rf()*9,drag,col,heat,rise});}/*heat > 0: flame*/
    void stream(size_t id,double3 p,float k,double dt){if(lk.size()<=id)lk.resize(id+1);trail(lk[id],p,k,1.6,dt);}/*continuous mist, e.g. leaking fuel; call every step*/
private: struct Pt{double3 p;float age,k;double arc;};struct Trail{std::deque<Pt> q;double3 last;bool on=false;double arc=0;};struct Puff{double3 p,v;float age,life,r0,r1,tau,seed,drag;simd_float3 col;float heat=0,rise=0;};
    struct Src{double3 pos,dir;float r;std::string prop;};std::vector<Src> jets;std::vector<double3> edge,tips;std::vector<Trail> con,vor,lk;std::vector<Puff> puffs;double3 wheel[3],engAt[4]={{26,-10.5,-2.8},{26,10.5,-2.8},{26,-10.5,-2.8},{26,10.5,-2.8}};double lastTd=0,screech=0,emit=0,vt=0;/*vt: clock of the intake vortices*/float tdK=0;double3 rainOff={0,0,0},wind={0,0,0};
    struct W{double3 pivot,axis,tip;float swing,r0,r1;std::string prop,pos;double ph=0,rate=0,on=0,hold=0,shed=0,shot=0;/*rain repellent: how well the pane sheds water; button before*/};std::vector<W> wip;uint32_t rnd=1;float rf(){rnd=rnd*1664525u+1013904223u;return (rnd>>8)/16777216.f;}
    void trail(Trail&t,double3 p,float k,double gap,double dt);
};
