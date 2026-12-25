#pragma once
// Take-off performance of the crew's tablet: looks up the balanced field length and the engine-out climb that the flight model itself flew (fdm/takeoff.json,
// tools/takeoff_table.sh) and gives the flap setting and the highest assumed (FLEX) temperature that this runway allows today.
#include <algorithm>
#include <cmath>
#include <fstream>
#include <string>
#include <vector>
#include "../../third_party/single/json.hpp"
struct TakeoffPlan{int flaps=0;double flexC=0;/*0 = TOGA*/double needM=0,haveM=0,grad=0,maxT=0;bool ok=false;const char*why="";};
struct TakeoffPerf{
  std::vector<double> alt,isa,mass;std::vector<std::vector<std::vector<std::vector<double>>>> len,grad;bool ok()const{return !len.empty();}
  bool load(const std::string&f){std::ifstream i(f);if(!i)return false;try{auto j=nlohmann::json::parse(i);j.at("alt_ft").get_to(alt);j.at("isa").get_to(isa);j.at("mass_t").get_to(mass);j.at("len").get_to(len);j.at("grad").get_to(grad);}catch(...){len.clear();}return ok();}
  static std::pair<size_t,double> at(const std::vector<double>&v,double x,bool up){size_t i=0;while(i+2<v.size()&&x>v[i+1])i++;double f=(x-v[i])/(v[i+1]-v[i]);return {i,std::max(0.0,up?f:std::min(1.0,f))};}
  double look(const std::vector<std::vector<std::vector<std::vector<double>>>>&T,int c,double a,double t,double m)const{auto A=at(alt,a,true),I=at(isa,t,false),M=at(mass,m,true);double r=0;for(int p=0;p<8;p++){const size_t i=p&1,j=(p>>1)&1,k=(p>>2)&1;const double w=(i?A.second:1-A.second)*(j?I.second:1-I.second)*(k?M.second:1-M.second);if(w!=0)r+=w*T[(size_t)c][A.first+i][I.first+j][M.first+k];}return r;}
  struct Day{double pAltFt=0,elevFt=0,isaC=0,headKt=0,slopePct=0,wet=0,lenM=3000;bool snow=false,gusty=false;};
  // half of the headwind and one and a half times the tailwind count (CS-25.105); wet and snow factors and the slope factor are estimates
  static double factor(const Day&d){const double w=d.headKt>0?.5*d.headKt:1.5*d.headKt;return pow(1-std::clamp(w,-22.0,30.0)/150,2)*(1+(d.slopePct>0?.07:.03)*std::clamp(d.slopePct,-2.0,2.0))*(d.snow?1.3:1+.15*std::clamp(d.wet,0.0,1.0));}
  // flaps 1..3 fixes the setting, 0 finds the best one
  TakeoffPlan plan(double massT,const Day&d,int flaps=0,int prefer=2)const{TakeoffPlan b;b.haveM=d.lenM;if(!ok())return b;const double k=factor(d),t0=15-1.98*d.elevFt/1000,oat=t0+d.isaC;double bs=-1e9;for(int c=0;c<(int)len.size()&&c<3;c++){if(flaps&&c+1!=flaps)continue;auto L=[&](double t){return look(len,c,d.pAltFt,t,massT)*k;};auto G=[&](double t){return look(grad,c,d.pAltFt,t,massT);};auto good=[&](double t){return L(t)<=d.lenM&&G(t)>=2.4;};
      TakeoffPlan q;q.haveM=d.lenM;q.flaps=c+1;q.ok=good(d.isaC);double use=d.isaC;if(q.ok&&!d.snow&&!d.gusty){const double lo=std::max(t0+15,oat)+3;for(double T=floor(t0+isa.back());T>=lo;T--)if(good(T-t0)){q.flexC=T;use=T-t0;break;}}q.needM=L(use);q.grad=G(use);q.why=q.ok?"":G(d.isaC)<2.4?"climb":"runway";
      double lo=mass.front(),hi=mass.back()+10;for(int n=0;n<24;n++){const double m=(lo+hi)/2;(look(len,c,d.pAltFt,d.isaC,m)*k<=d.lenM&&look(grad,c,d.pAltFt,d.isaC,m)>=2.4?lo:hi)=m;}q.maxT=lo;
      const double s=(q.ok?1000+q.flexC:q.maxT)+(c+1==prefer?1.5:0);if(s>bs){bs=s;b=q;}}return b;}
};
