#pragma once
// What whoever flies has to know about the type: the notches of the flap lever and the order in which they are used, who moves the thrust levers, whether a yoke moves the elevator directly.
// Everything comes from the aircraft's own data (fdm.json); without Boeing data it is an Airbus: flap levers 0 1 2 3 FULL, thrust levers in detents.
#include <algorithm>
#include <cmath>
#include <string>
#include <vector>
#include "../../third_party/single/json.hpp"
#include "../core/PropertyBus.h"
struct Handling{
  bool bo=false,cable=false,at=true;/*autothrottle fitted*/double flK=1;/*Airbus: stick needed in the flare, as a multiple of what the A350 needs*/std::vector<std::string> names{"0","1","2","3","FULL"};std::vector<double> vfe;
  std::vector<int> to{1,2,3},/*take-off settings, in the order of the tables in takeoff.json*/out{1,2,3,4};/*notches used one after the other on an approach*/int gearAt=3;/*the gear is down before this notch; also the go-around setting*/int land=4;
  void load(const nlohmann::json&f){*this=Handling{};if(f.contains("gains"))flK=18/f["gains"].value("flare_stick",18.0);if(!f.contains("boeing"))return;const auto&s=f.at("surfaces");const auto&p=f.at("speeds").at("boeing");bo=true;cable=f["boeing"].value("kind",std::string("cable"))=="cable";names=s.at("lever_name").get<std::vector<std::string>>();vfe=f.at("limits").at("vfe_lever_kt").get<std::vector<double>>();
    const auto t=p.at("takeoff").get<std::vector<int>>();to.assign(t.begin(),t.begin()+std::min<size_t>(3,t.size()));land=p.value("landing_default",(int)names.size()-1);out=s.value("approach_det",std::vector<int>{});if(out.empty())for(int k=1;k<=land;k++)out.push_back(k);gearAt=s.value("gear_det",out.size()>1?out[out.size()-2]:land);at=!f.contains("autoflight_data")||f["autoflight_data"].value("autothrottle",f["autoflight_data"].value("style",std::string("737"))!="727");}
  int last()const{return(int)names.size()-1;}
  int notch(const PropertyBus&b)const{return std::clamp((int)std::lround(b.get("controls/flaps")),0,last());}
  const std::string&name(double f)const{return names[(size_t)std::clamp((int)std::lround(f),0,last())];}
  std::string say(int n)const{const std::string&q=name(n);return bo?q=="UP"?"Flaps up":"Flaps "+q:n==0?"Flaps up":q=="FULL"?"Flaps full":"Flaps "+q;}
  // the next one further out, or in, among those that crews use; without one the notch itself
  int next(int n)const{for(int q:out)if(q>n)return q;return n;}
  int prev(int n)const{int r=0;for(int q:out)if(q<n)r=std::max(r,q);return n>0?r:0;}
  double limit(int n)const{return n>0&&(size_t)n<vfe.size()?vfe[(size_t)n]:0;}
  double man(const PropertyBus&b,int n)const{return b.get("spd/man-"+std::to_string(n));}/*Boeing: manoeuvring speed of the notch: reached, the next one further in may be selected*/
  int index(int n)const{for(size_t k=0;k<to.size();k++)if(to[k]==n)return(int)k+1;return 0;}/*1..3 of the take-off table*/
  bool follow(const PropertyBus&b)const{return bo&&b.get("ap/lever-follow")>.5;}/*the autothrottle moves the levers*/
  double climb(const PropertyBus&b)const{return bo?b.get("eng/lever-clb"):.70;}double full(const PropertyBus&b)const{return bo?b.get("eng/lever-ga"):1;}
};
// a pilot at the yoke of an aircraft whose elevator follows the hand: he asks himself for a pitch rate and holds what it takes; wheel into the wind as long as needed
struct YokeHand{
  double pit=0,bI=0,rI=0,age=9;bool on=false;
  void release(){on=false;}
  /*firm: landing, the bank follows at once; cross: wheel against the pedals while they line the nose up*/void hold(PropertyBus&b,double th,double ph,double dt,double up=3,double down=-2.5,double gain=.8,bool firm=false,double cross=0){auto cl=[](double v,double a,double z){return std::max(a,std::min(z,v));};if(!on){on=true;pit=b.get("controls/pitch");bI=pit;rI=b.get("controls/roll");}
    const double q=b.get("att/q-dps"),qc=cl(gain*(th-b.get("att/pitch-deg")),down,up);bI=cl(bI+.16*(qc-q)*dt,-.6,.8);pit+=cl(cl(bI+.13*(qc-q),-.8,1)-pit,-2.2*dt,2.2*dt);b.set("controls/pitch",pit);
    const double e=ph-b.get("att/roll-deg");rI=cl(rI+(firm?.02:.035)*e*dt,-.6,.6);b.set("controls/roll",cl(rI+(firm?.10:.06)*e-(firm?.05:.03)*b.get("att/p-dps")+cross,-.9,.9));}
};
