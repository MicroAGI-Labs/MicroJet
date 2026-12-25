#pragma once
#include "Sim.h"
#include "Input.h"
#include <functional>
struct Settings{int quality=2;float volume=.8f;bool hdr=true;bool hud=true;bool units=false;float detail=3;bool steer=true;bool vignette=true;bool autoRes=true;bool traffic=true;bool damage=true;bool simple=false;/*keyboard-only flying in every flight*/bool flip=false;/*arrow down = nose down*/bool maleVoice=false;/*voice of the automatic callouts*/int failures=0;/*random failures: 0 off 1 realistic 2 frequent*/};
class Ui{public:
    Ui(Ctx&);~Ui();void resize(int w,int h,double scale);id<MTLTexture> tex()const{return t;}void encode(id<MTLCommandBuffer>);
    enum Page{None,Main,Fly,SettingsPage,Controls,Pause,Crash,Loading,About,Failures,Planes};Page page=Main;bool menu()const{return page!=None;}
    void frame(Sim&,Input&,Settings&,double dt);bool dirty=true;
    // mouse in points, y down
    double mx=-1,my=-1;bool pressed=false,held=false,released=false;double wheel=0;std::string hoverTip;double progress=0;std::string loadText;class TouchPad*pad=nullptr;/*tablet*/
    std::function<void(const StartState&,const WeatherSet&,double utc)> onStart;std::function<void()> onQuit,onResume,onRestart,onSettings,onWatch;std::function<void(const std::string&)> onLive;std::string liveInfo;struct Plane{std::string id,name,engine,sub;double len=66.8,half=32.4,rx=26.6,tx=41.6,sx=60.6,sy=64.6,sh=9.4,wide=5.96;std::vector<std::pair<double,double>> eng;};std::vector<Plane> planes;std::string planeWait;Page planeBack=Main;std::string aircraftId;std::function<void(const std::string&)> onAircraft;
    StartState st;WeatherSet wx;double utc=7.5;int month=6;int wxIdx=2;int scen=-1;static const std::vector<WeatherSet>&presets();double fps=0,gpu=0;
    double inset=0;/*free at both sides: the camera and the round corners of a phone*/
private: Ctx&c;int W=0,H=0;double s=2,vw=0,vh=0;id<MTLBuffer> b[3];CGContextRef g[3]={};int k=0;id<MTLTexture> t;bool up=false;double now=0;int aptScroll=0;double lastHud=0;std::string hudWas,hudSig(Sim&,Input&,Settings&);std::string lastMsg;int hot=0,active=0,idc=0;bool lastEmpty=false;uint64_t sig=0;
    CGContextRef C;void text(const std::string&,double x,double y,double size,CGColorRef,int align=0,double weight=.0,bool mono=false,double maxW=0);double tw(const std::string&,double size,double weight,bool mono=false);void panel(double x,double y,double w,double h,double a=.62,double r=14);bool button(const std::string&,double x,double y,double w,double h,bool sel=false,bool primary=false,const std::string&sub="");bool slider(const std::string&,double x,double y,double w,double&v,double lo,double hi,const std::string&val);bool in(double x,double y,double w,double h)const{return mx>=x&&mx<x+w&&my>=y&&my<y+h;}
    void drawMain(Sim&,Settings&),drawFly(Sim&,Settings&),drawSettings(Sim&,Settings&),drawControls(Sim&),drawPause(Sim&),drawCrash(Sim&),drawLoading(),logo(double x,double y,double h,int al),drawAbout(),drawPlanes(),drawFailures(Sim&,Settings&),drawHud(Sim&,Input&,Settings&),drawTouch(Sim&),drawEasy(Sim&),drawAp(Sim&);bool destList=false;double apR[4]={};/*where the autopilot panel is*/int edit=-1;/*number being typed on it*/std::string typed;double repT=0;int repId=0;public:bool over()const{return page==None&&apR[2]>0&&in(apR[0],apR[1],apR[2],apR[3]);}bool typing()const{return page==None&&edit>=0;}void type(Sim&,unsigned short code,const std::string&ch);void stopTyping(){edit=-1;typed="";}private:std::string bestRunway(Sim&,const std::string&);Page back=Main;
};
