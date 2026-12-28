#pragma once
#include "../render/Renderer.h"
#include "../core/PropertyBus.h"
#include "../fdm/Air.h"
#include "../fdm/Ash.h"
struct WeatherSet;
// Other airliners in the sky: overflights at their cruising levels and a few on their way up or down. They keep clear of the player (as controllers would arrange),
// leave contrails where the air is cold enough, carry their lights, and feed the TCAS picture (properties tcas/...).
class Traffic{ public:
    bool on=true;
    void restart(uint32_t s){a.clear();seed=s;fresh=true;}
    void step(PropertyBus&b,const WeatherSet&w,double3 P,double dt);
    void vapor(std::vector<Vapor>&O,double3 C,const WeatherSet&w)const;      // contrails, positions relative to the camera C
    void build(SceneIn&s,double t)const;                                     // the three nearest aircraft as models, the lights of all
    struct Brief{double3 p;double hdg,tas,vs;int id;};std::vector<Brief> brief()const{std::vector<Brief> o;for(auto&t:a)o.push_back({t.p,t.hdg,t.tas,t.vs,t.id});return o;}void show(PropertyBus&b,const std::vector<Brief>&v,double dt);/*replay: these aircraft, dt seconds later*/
    bool wakeNear=false;fdm::P3 wake(const fdm::P3&q,double turb)const{fdm::P3 r;for(auto&t:a)if(t.near){auto w=t.w.wind(q,T0,turb);r.x+=w.x;r.y+=w.y;r.z+=w.z;}return r;}/*trailing vortices of the others*/
    void place(double3 P,double trk,double hdg,double dist,double brg,double dAlt);     // tests: one aircraft at a fixed place beside the player
private:
    struct T{double3 p;double hdg,tas,vs,tgt;int id;double3 v;double avoid=0,ta=0;fdm::WakeTrail w;double wt=0;bool near=false;};double T0=0;std::vector<T> a;double3 wind={0,0,0},vP={0,0,0},lastP;bool have=false,fresh=true;uint32_t seed=1;uint32_t rnd=1;int nextId=1;double taT=0;
    double rf(){rnd=rnd*1664525u+1013904223u;return (rnd>>8)/16777216.0;}void spawn(double3 P,double r0,double r1);void vel(T&t){t.v=d3(sin(t.hdg)*t.tas*.99+wind.x,cos(t.hdg)*t.tas*.99+wind.y,t.vs);}
};
