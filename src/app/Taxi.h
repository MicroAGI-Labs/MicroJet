#pragma once
#include <simd/simd.h>
#include <string>
#include <vector>
#include <array>
#include <unordered_map>
struct RunwayEnd;
// Taxiways and stands of the large airports (data/world/taxi.json, made by pipeline/bake_taxi.py from OpenStreetMap). Points are LV95 metres.
struct TaxiNet{
    struct Stand{std::string ref;simd_double2 p;double hdg;int join;std::vector<simd_double2> line;};            // p: stop mark of the nose wheel, line: from the taxiway to p
    struct Edge{int a,b;std::string name;double len;simd_double2 d;};
    struct Apt{std::vector<simd_double2> node;std::vector<Edge> edge;std::vector<std::vector<int>> adj;std::vector<Stand> stands;bool built(simd_double2 p)const{/*inside a terminal building*/for(auto&t:term){bool in=false;for(size_t i=0,j=t.size()-1;i<t.size();j=i++)if((t[i].y>p.y)!=(t[j].y>p.y)&&p.x<(t[j].x-t[i].x)*(p.y-t[i].y)/(t[j].y-t[i].y)+t[i].x)in=!in;if(in)return true;}return false;}size_t nUse=0;/*the first nUse are offered for departure and preferred after landing*/std::vector<std::vector<simd_double2>> term;};
    std::unordered_map<std::string,Apt> apts;std::unordered_map<uint64_t,char> pav;bool paved(double e,double n)const{return pav.count((uint64_t)(uint32_t)(int)(e/8)<<32|(uint32_t)(int)(n/8))>0;}/*8 m cells of taxiways and stands*/bool load(const std::string&file);const Apt*find(const std::string&a)const{auto i=apts.find(a);return i==apts.end()?nullptr:&i->second;}
    struct From{int node;simd_double2 dir;double cost;simd_double2 p;};                                           // a way into the network: reaches `node` from `p`, moving along `dir`
    struct Found{bool ok=false;double cost=0;int from=-1;std::vector<int> nodes,ids;std::vector<std::string> via;};typedef std::vector<std::pair<int,int>> Ban;            // turns that turned out too tight: (from directed edge, to directed edge)
    template<class G>Found search(const Apt&,const std::vector<From>&,const Ban&,G goal)const;                               // goal(node, direction of travel) -> extra cost, < 0 when it is no goal
};
struct TaxiPlan{bool ok=false,arrival=false;std::string apt,goal,via;const RunwayEnd*rw=nullptr;int stand=-1;std::vector<simd_double2> pts,push;std::vector<double> z;size_t at=0,pat=0;double len=0;};   // pts every 3 m for the nose wheel, push every 2 m for the main gear
