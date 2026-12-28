#pragma once
#include "Sim.h"
#import <GameController/GameController.h>
#include <TargetConditionals.h>
#if !TARGET_OS_IPHONE
#include <IOKit/hid/IOHIDLib.h>
#endif
#include <set>
// keyboard + mouse yoke + gamepad (GameController) + any USB flight stick / throttle (IOHID) -> controls/*
class Input{public:explicit Input(bool devices=true);~Input();
    std::set<int> down;double3 lookDelta;bool mouseYoke=false;std::function<void()> onYoke;/*Shift+Y on a Boeing: control columns shown or not*/double mx=0,my=0;bool shift=false;double sens=1;bool flipPitch=false;bool steerHelp=true;/*keeps the aircraft on the runway centreline while the pilot gives no rudder*/std::string stickName;
    bool touchOn=false,touchYHeld=false;double touchR=0,touchP=0,touchY=0;/*stick and rudder on the screen of a tablet*/
    void key(Sim&,unsigned short code,NSString*chars,bool isDown,bool repeat);void update(Sim&,double dt);void releaseAll(){down.clear();}void look(Sim&);void fly(Sim&,double dt),watch(Sim&,double dt);/*replay: only the camera*/
    std::string help()const;
private:double rol=0,pit=0,yaw=0,trimHeld=0;double tla[2]={0,0};bool rudGnd=true;/*the rudder key was pressed on the ground*/bool revKey=false;/*the reversers were opened with a key that is held*/bool latched=false;double latchT=0;int lastDet=0;bool padPrev[16]={};struct Ax{double v=0;bool have=false;bool moved=false;double first=-9;};Ax ax[8];int btn=0,btnPrev=0;int hat=-1;
#if !TARGET_OS_IPHONE
    IOHIDManagerRef hid=nullptr;static void hidCb(void*,IOReturn,void*,IOHIDValueRef);static void hidAdd(void*,IOReturn,void*,IOHIDDeviceRef);
#endif
    bool pitPadRev()const;
};
void thrustTo(Sim&,double);
