#pragma once
#include "Sim.h"
#include "Input.h"
#include <functional>
// Flying with the fingers (tablet): thrust lever on the left, stick on the right, rudder below it and the few buttons that are needed all the time.
// All sizes in points of the interface, y down. The labels are drawn by Ui::drawTouch, the parts that move by the renderer (Knob), so that a moving
// stick does not redraw the interface.
class TouchPad{public:
    struct Btn{int key;bool shift=false;const char*name;double x=0,y=0,w=66,h=50;int mode=0;/*0 press, 1 held down, 2 long press = with shift*/};
    std::vector<Btn> btn;std::function<void(int key,bool shift)> onKey;/*keys the game itself handles (menu)*/bool shown=false,fingersOn=false;double vw=0,vh=0,inset=0;/*free at both sides*/uint32_t seq=0;/*changes when the labels must be drawn again*/
    struct Box{double x,y,w,h;};Box lever{},rud{};double sx=0,sy=0,sr=98;/*stick*/double out=0,R=0,P=0,Y=0;bool ground=false,still=false,roll=false,/*fast on the runway: the button for the reversers*/near=false,slow=false;/*nearly standing: the place of CLIP belongs to the parking brake*//*close to a screen: only the way back*/static constexpr int BACK=1000,DEST=1001,REV=1002,CLIP=1003,TOGA=17,TRIM_UP=116,TRIM_DN=121;bool trims=false;/*the electric trim is in the pilot's own hands*/bool has(const Btn&b)const{return near?b.key==BACK||b.key==53:b.key==BACK?false:b.key==TRIM_UP||b.key==TRIM_DN?trims:b.key==REV?roll:b.key==35?slow:b.key==CLIP?!slow:b.key==42?still:true;}double topW()const{/*room the buttons in the upper right corner need*/double x=vw;for(auto&b:btn)if(b.y<30&&has(b))x=std::min(x,b.x);return vw-x;}/*parking brake and pushback only where they make sense*/
    void layout(double w,double h);
    bool begin(int id,double x,double y,Sim&,Input&,double now);void move(int id,double x,double y,Sim&);void end(int id,Sim&,Input&,double now);void drop(Sim&,Input&);
    void update(Sim&,Input&,double now,bool show,bool close);
    void knobs(std::vector<Knob>&,double tla)const;
    static inline bool plain=false;/*Boeing: no detents between idle and full, the slot is divided evenly*/static double toLever(double tla),toTla(double u);/*0..1 along the slot <-> lever: -1 full reverse, 0 idle, .70 CL, .85 FLX, 1 TOGA*/
private:struct F{int id;int what;/*0 lever 1 stick 2 rudder 3 button*/int b=-1;double x0,y0,v0,t0;bool done=false;double want=0;/*lever: where the finger is, also when the aircraft does not allow it yet*/};std::vector<F> f;double lastTla=-9,revTo=9,was=0,gndT=0,airT=0;bool flown=false;void press(int b,bool shift,bool down,Sim&,Input&);
};
