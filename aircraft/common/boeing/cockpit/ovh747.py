"""747-400 overhead panels: three columns (left: inertial units, electrics, hydraulics, lights; middle: engines, fire, fuel, ice; right: cabin air), behind them the maintenance panel and the circuit breakers.
Panel coordinates mm as read when looking up: x to the right, y = 0 at the rear edge, growing towards the windshield."""
from lay747 import *
import ovh777 as Q,gauges as G; use(Q)
from ovh777 import FY,on,off,demand,OF,BAR,WORDS
from ped777 import knob_loft
C1,W1,C2,W2,C3,W3=2.,188.,191.,258.,450.,188.
def front(p,x0,w,y0):
    xs=np.linspace(x0,x0+w,7); p.poly_mod([(x0,y0),(x0+w,y0)]+[(x,FY(x)-2) for x in xs[::-1]],[(x0+4.4,y0+4.6),(x0+w-4.4,y0+4.6),(x0+4.4,FY(x0+4.4)-7),(x0+w-4.4,FY(x0+w-4.4)-7)],r=1.4)
SY='gyb4'                                                                    # letters of hydraulic systems 1 to 4 in the property names
# ------------------------------------------------------------------------------------------------ left column
def left(p):
    X=lambda x: C1+x; c4=(26,71,117,162); p.mod(C1,3,W1,66); p.text(X(20),9,'IRS',2.2)
    for x,s,k in((34,'L','controls/ir-1'),(94,'C','controls/ir-3'),(154,'R','controls/ir-2')): p.sel(X(x),42,[(-90,'OFF',0),(-32,'ALIGN',.6),(32,'NAV',1),(90,'ATT',2)],k,'Irs_'+s,f'IRS mode selector {s}: OFF / ALIGN / NAV / ATT',d=18,ts=1.6,lr=13.4); p.text(X(x),17,s,2.3)
    p.ann(X(64),61,25,8.4,'ON BAT','AMBER',LT('irs-dc-1'),'IrsBat')
    p.mod(C1,71,W1,214,screws=4); p.text(X(94),76.5,'ELECTRICAL',2.2)
    p.sel(X(26),107,[(-55,'OFF',0),(0,'AUTO',1),(55,'BAT',-1)],'b/elec/stby-sel','StbyPower','STANDBY POWER: OFF / AUTO / BAT',d=16,ts=1.6,lr=12.); p.text(X(26),86.5,'STANDBY\nPOWER',1.6)
    for x,t,k,nm in((66,'L',O('galley-off'),'UtilL'),(90,'R',O('ifec-off'),'UtilR')): off(p,X(x),108,k,nm,t,f'UTILITY {t}: galley and cabin power of the {"left" if t=="L" else "right"} side',('OFF','AMBER',k),ls=1.9)
    p.text(X(78),88.5,'UTILITY',1.7); k=O('bat-1-off'); p.sq(X(122),108,k,'Battery','BATTERY','BATTERY switch',('ON','WHITE',k,-.5,.5),('OFF','AMBER',k),up=2.2,values=(0,1),labels=('ON','OFF'),lid='black',ls=1.8)
    a='controls/apu-master'; p.sel(X(162),110,[(-50,'OFF',0),(0,'ON',1),(50,'START',2)],a,'ApuSel','APU',d=18,ts=1.6,lr=13.); anims[-1].update(prop={'sum':[[a,1.],['controls/apu-start',.1],['controls/press/Knob_ApuSel',10.]]},table=[[0,-50.],[.1,-50.],[1,0.],[1.1,0.],[10,-50.],[10.1,-50.],[11,0.],[11.1,50.]]); controls[-1].update(action='toggle',tooltip='APU selector: left button = ON / OFF, right button = START',values=[0,1],labels=['OFF','ON'],alt='controls/apu-start'); p.text(X(162),88,'APU',1.9)
    [p.path((X(x),147),(X(x),246),w=.7) for x in c4]; p.path((X(c4[0]),169),(X(c4[3]),169),w=.9)                                                                  # synchronous bus over the four bus ties
    for i,(t,k,lp) in enumerate((('APU GEN 1',O('apu-gen-off'),'apu-gen-off'),('APU GEN 2','b/elec/apu-gen-2-off',None))): x=X(c4[0 if i==0 else 3]); p.sq(x,147,k,f'ApuGen{i+1}',t,f'{t}: generator of the APU',('AVAIL','GREEN',{'sum':[['sys/apu/running',1.],[k,1.]]},1.5,9),('ON','WHITE',{'sum':[['sys/apu/running',1.],[k,-1.]]},.5,9),values=(1,0),labels=('OFF','ON'),ls=1.6)
    for i,(k,t) in enumerate((('controls/ext-power','EXT PWR 1'),('b/x/ext-power-2','EXT PWR 2'))): p.sq(X(c4[1+i]),147,k,f'ExtPwr{i+1}',t,f'{t}: ground power on the buses',('AVAIL','GREEN',{'sum':[[LT('ground-power'),1.],[k,-1.]]}),('ON','WHITE',k,.5,2),labels=('OFF','ON'),ls=1.6)
    for i,x in enumerate(c4):
        n=i+1; k=f'b/elec/tie-{n}-off'; off(p,X(x),184,k,f'BusTie{n}',None,f'BUS TIE {n}: AUTO / ISLN (bus {n} separated from the synchronous bus)',('ISLN','AMBER',k,.5,2),'AUTO'); k=O(f'gen-{n}-off'); off(p,X(x),214,k,f'Gen{n}',None,f'GEN CONT {n}: engine generator',('OFF','AMBER',LT(f'gen-off-{n}'))); k=O(f'drive-{n}-disc'); p.sq(X(x),250,k,f'DriveDisc{n}',None,f'DRIVE DISC {n}: disconnects the generator drive (cannot be connected again in flight)',('DISC','WHITE',k,.5,2),('DRIVE','AMBER',LT(f'drive-{n}')),lid='clear',labels=('NORM','DISC')); p.text(X(x),272,str(n),2.6)
    for i in range(3):
        for y,t in((184,'BUS TIE'),(214,'GEN CONT'),(250,'DRIVE\nDISC')): p.text(X((c4[i]+c4[i+1])/2),y,t.replace(' ','\n'),1.45)
    # ---- hydraulics
    p.mod(C1,287,W1,122,screws=3); p.text(X(94),292.5,'HYDRAULIC',2.2)
    for i,x in enumerate(c4):
        n=i+1; s=SY[i]; p.ann(X(x),303,27,8.6,'SYS FAULT','AMBER',LT(f'hyd-low-{n}'),f'HydFault{n}'); demand(p,X(x),337,s,str(n),None,f'DEMAND PUMP {n} ({"air driven" if n in(1,4) else "electric"})')
        a_,b_=O(f'hyd-{s}-elec-off'),O(f'hyd-{s}-elec-on'); p.ann(X(x),356,22,8.4,'PRESS','AMBER',{'sum':[[LT(f'hyd-elec-{n}'),1.],[b_,1.],[a_,1.],['b/lights-test',2.]]},f'HydDemPress{n}',mn=1.5); k=O(f'hyd-{s}-eng{n}-off'); off(p,X(x),382,k,f'HydEng{n}',None,f'ENGINE PUMP {n}',('PRESS','AMBER',LT(f'eng-hyd-{n}'))); p.text(X(x),400,str(n),2.6)
    for i in range(3): m=X((c4[i]+c4[i+1])/2); p.text(m,337,'DEMAND\nPUMP',1.35); p.text(m,382,'ENGINE\nPUMP',1.35)
    # ---- lights
    front(p,C1,W1,411); D=dict(d=13,ls=1.5)
    for x,k,nm,t,tp in((24,'controls/light-ovhd','OvhdLight','OVHD / CB','OVHD/CB: lettering of the overhead panels'),(60,'controls/light-fcu','GsPanel','GLSHD\nPNL','GLARESHIELD PNL: windows of the mode control panel'),(96,'controls/light-console-l','GsFlood','GLSHD\nFLOOD','GLARESHIELD FLOOD: light on the mode control panel'),(132,'controls/light-dome','Dome','DOME','DOME light')): p.dim(X(x),439,k,nm,t,tip=tp,**D)
    k='b/lights-storm'; p.sq(X(166),439,k,'Storm','STORM','STORM: all flood lights at full brightness',('ON','WHITE',k,.5,2),None,labels=('OFF','ON'),ls=1.6,w=15,h=13)
    p.text(X(32),461.5,'OUTBD LANDING',1.4); p.text(X(84),461.5,'INBD LANDING',1.4); p.text(X(134),461.5,'RWY TURNOFF',1.4)
    for x,t,k,nm,tp in((20,'L','landing','LdgOutL','OUTBD LANDING light L (all landing lights together)'),(44,'R','landing','LdgOutR','OUTBD LANDING light R (all landing lights together)'),(72,'L','landing','LdgInL','INBD LANDING light L (all landing lights together)'),(96,'R','landing','LdgInR','INBD LANDING light R (all landing lights together)'),(123,'L','turnoff','TurnL','RUNWAY TURNOFF light L (both together)'),(145,'R','turnoff','TurnR','RUNWAY TURNOFF light R (both together)'),(170,'TAXI','taxi','Taxi','TAXI light')): p.tog(X(x),487,'controls/light-'+k,nm,t,('OFF','ON'),(0,1),tp,ts=1.5,ls=1.7,sz=.66)
# ------------------------------------------------------------------------------------------------ middle column
def handle(p,cx,cy,t,n,w=36.):
    """engine or APU fire handle: pull = fuel, air and hydraulics off, turn = extinguisher bottle"""
    apu=n is None; pr=O('fire-apu' if apu else f'fire-eng-{n}'); nd='FireHandle_'+('APU' if apu else str(n)); p.rect(cx-19.5,cy-17,39,34,0x101214,4); p.rect(cx-19.5,cy-17,39,34,LEG,4,.45,True); p.text(cx,cy-22.5,t,2.3)
    p.put(join([slab(9,9,-30,16,2,.5),turned([(0,0),(12,0),(12,2),(9,3),(0,3)],24)]),cx,cy,'metal_dark',nd); p.put(knob_loft(w,[(12,6,0,.86),(14,9,0,.98),(22,10.6,0,1.),(32,10,0,1.),(37,7,0,.93)]),cx,cy,'lever_black',nd); m=flat_rect(17,9,37.2); m.UV=LIT.cell(t,'FRED',17,9.); nl='Lit_'+nd; p.put(slab(18.6,11,36.6,37.1,2,.1),cx,cy,'handle_dark',nd); p.put(m,cx,cy,'legend_lit',nl,parent=nd); anim(nl,'visible',prop=LT('fire-apu' if apu else f'fire-eng-{n}'),min=.5,max=99)
    anim(nd,'translate',p.n,None,pr,factor=.026); who='APU' if apu else 'Engine '+t; ctl_=lambda nd_,pr_,tip,lb: ctl(nd_,pr_,'toggle',tip,labels=lb,values=[0,1])
    if apu: a=O('agent-apu-1'); anim(nd,'rotate',-p.n,p.P(cx,cy),a,table=[[0,0.],[1,40.]]); ctl_(nd,pr,'APU fire handle: pull / push back',['IN','PULLED']); S_=((1,a,''),)
    else: A,B=O(f'agent-eng-{n}-1'),O(f'agent-eng-{n}-2'); anim(nd,'rotate',-p.n,p.P(cx,cy),{'sum':[[A,-1.],[B,1.]]},table=[[-1,-40.],[0,0.],[1,40.]]); ctl_(nd,pr,f'{who} fire handle: pull / push back',['IN','PULLED']); S_=((-1,A,'A'),(1,B,'B')); p.text(cx-16,cy-13.4,'A',1.7); p.text(cx+16,cy-13.4,'B',1.7)
    for s,pr_,b in S_: e=f'{nd}_{b or 1}'; q=w*.42; p.put(slab(6,15,14,33.5,2.8,1.4,cx=s*q),cx,cy,'lever_black',e,parent=nd); p.put(slab(3,1.2,33.45,33.7,.4,0,cx=s*q),cx,cy,'white_paint',e); ctl_(e,pr_,f'{who} fire handle: turn'+('' if apu else ' to the '+('left' if s<0 else 'right'))+f' = extinguisher bottle {b} (after pulling)'.replace('  ',' '),['','DISCHARGED'])
def middle(p):
    X=lambda x: C2+x; p.mod(C2,3,W2,54); p.text(X(27),10,'EMER LIGHTS',1.6); p.tog(X(27),37,'b/emer-lights-off','EmerExit',None,('OFF','ARMED','ON'),(1,0,-1),'EMER LIGHTS: OFF / ARMED / ON',guard='black',closed=0,ts=1.4,sz=.66)
    p.sel(X(82),37,[(-55,'CAPT',0),(0,'NORM',1),(55,'F/O',2)],'b/x/obs-audio','ObsAudio','OBSERVER AUDIO: the observer uses the audio panel of the captain / his own / of the first officer',d=14,ts=1.5,lr=11.); p.text(X(82),13,'OBS AUDIO',1.6); k=O('svce-int'); p.sq(X(128),37,k,'ServInt','SERV\nINTPH','SERVICE INTERPHONE: jacks outside the aircraft',('ON','WHITE',k,.5,2),None,labels=('OFF','ON'),ls=1.6); k='b/fuel/xfr-1-4'; p.sq(X(164),37,k,'FuelXfr14','FUEL XFR\nMAIN 1 & 4','FUEL TRANSFER MAIN 1 & 4: lets fuel run from the outer into the inner main tanks',('ON','WHITE',k,.5,2),None,labels=('OFF','ON'),ls=1.6); p.tog(X(204),36,'controls/ann-light','IndLights','IND LTS',('TEST','BRT','DIM'),(2,0,1),'INDICATOR LIGHTS: TEST / BRT / DIM',ts=1.5,ls=1.6,sz=.66); p.push(X(238),36,15,12,None,'b/lights-test','LampTest','Lamp test: all lights while pressed',label='LAMP\nTEST',side='t',ls=1.5,face=0x1C1E21)
    p.mod(C2,59,W2,40); p.text(X(20),80,'ELEC\nENGINE\nCONTROL',1.4)
    for i in range(4): n=i+1; k=O(f'n1-mode-{n}'); p.sq(X(64+i*52),84,k,f'Eec{n}',str(n),f'ELECTRONIC ENGINE CONTROL {n}: NORM / ALTN',('NORM','WHITE',k,-.5,.5),('ALTN','AMBER',k,.5,9),lid='clear',labels=('NORM','ALTN'),ls=2.,w=16,h=13.)
    # ---- fire
    p.mod(C2,101,W2,108,screws=3); cy=139.; handle(p,X(26),cy,'APU',None)
    for i,x in enumerate((72,114,156,198)): handle(p,X(x),cy,str(i+1),i+1)
    p.text(X(135),107,'FIRE CONTROL',2.); p.ann(X(26),168,30,9.6,'BTL DISCH','AMBER',LT('bottle-apu'),'BottleApu')
    for j,x in enumerate((93,177)):
        a,b=(1,2) if j==0 else (3,4)
        for i,t in enumerate('AB'): p.ann(X(x),166+i*12.,34,9.6,f'BTL {t} DISCH','AMBER',{'sum':[[O(f'agent-eng-{a}-{i+1}'),1.],[O(f'agent-eng-{b}-{i+1}'),1.],['b/lights-test',1.]]},f'Bottle{t}{"LR"[j]}')
    p.push(X(135),180,16,12,None,'b/fire-test','FireTest','FIRE/OVHT TEST: fire warnings of engines, APU and cargo',act='momentary',label='FIRE/OVHT\nTEST',side='t',ls=1.4,face=0x1C1E21); p.ann(X(26),182,30,9.6,'SQUIB','AMBER',{'sum':[['b/x/squib-fail',1.],['b/lights-test',1.]]},'Squib'); p.ann(X(26),196,30,9.6,'DET FAIL','AMBER',{'sum':[[LT('cargo-det-fault'),1.],['b/lights-test',1.]]},'CargoDet'); p.ann(X(93),196,34,9.6,'ENG OVHT L','AMBER',{'sum':[[LT('eng-ovht-1'),1.],[LT('eng-ovht-2'),1.]]},'OvhtL'); p.ann(X(177),196,34,9.6,'ENG OVHT R','AMBER',{'sum':[[LT('eng-ovht-3'),1.],[LT('eng-ovht-4'),1.]]},'OvhtR')
    p.line([(X(219.5),104),(X(219.5),206)],LEG,.4); p.text(X(238),107,'CARGO',1.7)
    for y,s in((127,'fwd'),(157,'aft')): k=O('smoke-'+s); p.sq(X(238),y,k,'CargoArm_'+s,s.upper()+' ARM',f'CARGO FIRE ARM {s.upper()}: selects the hold and shuts its air; DISCH releases the extinguisher',(s.upper(),'RED',LT(f'cargo-fire-{s}')),('ARMED','WHITE',k,.5,2),labels=('NORM','ARMED'),ls=1.4,w=16,h=13.)
    nm=p.push(X(238),188,16,13,None,'b/x/cargo-disch','CargoDisch','CARGO FIRE DISCH: releases the extinguisher into the armed hold',face=OFFCAP,label='DISCH',side='t',ls=1.5); p.lamp(X(238),188,14.6,8,'DISCH','AMBER',LT('cargo-bottle'),.5,99,'CargoDisch',3.07,nm)
    # ---- engine start and ignition
    p.mod(C2,211,W2,56); p.text(X(74),217,'START',2.); p.text(X(196),217,'IGNITION',2.)
    for i in range(4):
        n=i+1; x=X(20+i*34); y=242.; nd=f'StartKnob{n}'; pr=f'b/start-{n}'; p.c.drawCircle(x,y,12.5,p.paint(0x1B1F23)); p.put(turned([(0,0),(5.,0),(5.,14.),(0,14.)],16),x,y,'metal_dark',nd); p.put(turned([(8.6,8.),(10.8,9.),(11.,11.),(11.,17.),(10.,18.4),(0,18.4),(0,8.)],30),x,y,'knob_grey',nd); m=flat_rect(13.6,7.4,18.5); u=LIT.cell('START','WHITE',13.6,7.4); m.UV=u; p.put(slab(15,8.6,18.3,18.44,1.5,0),x,y,'cap_dark',nd); p.put(m,x,y,'legend_lit','Lit_'+nd,parent=nd); anim('Lit_'+nd,'visible',prop=LT(f'start-valve-{n}'),min=.5,max=99); anim(nd,'translate',p.n,None,pr,table=[[0,.009],[1,0.]]); ctl(nd,pr,'toggle',f'START {n}: pull = starter (goes back by itself), push = stops the start',values=[0,1],labels=['PULLED','IN']); p.text(x,260,str(n),2.2)
    k='b/x/con-ign'; p.sq(X(156),243,k,'ConIgn','CON','CON IGNITION: continuous ignition',('ON','WHITE',k,.5,2),None,labels=('OFF','ON'),ls=1.6,w=15,h=13); k='b/x/autostart-off'; off(p,X(182),243,k,'Autostart','AUTOSTART','AUTOSTART: start sequence by the engine controller ON / OFF',('OFF','AMBER',k,.5,2),ls=1.25,w=15,h=13)
    p.sel(X(209),245,[(-55,'1',1),(0,'NORM',0),(55,'2',2)],'b/x/stby-ign','StbyIgn','STBY IGNITION: igniters from the standby bus 1 / NORM / 2',d=12,ts=1.5,lr=9.6,h=10.); p.text(X(209),226.5,'STBY',1.5); p.sel(X(241),245,[(-55,'1',-1),(0,'BOTH',0),(55,'2',1)],'b/x/ign','AutoIgn','AUTO IGNITION: igniter 1 / BOTH / 2',d=12,ts=1.5,lr=9.6,h=10.); p.text(X(241),226.5,'AUTO',1.5)
    # ---- jettison
    p.mod(C2,269,W2,46); p.text(X(129),274.5,'FUEL JETTISON',2.); a,v=O('jett-arm'),O('jett-active'); p.turn(X(44),296,'b/fuel/remain-kg','FuelRemain','FUEL TO REMAIN: fuel left after the jettison (kg)',1000,[10000,160000],d=15,h=13,fac=.012); p.text(X(44),282,'TO REMAIN',1.5); p.text(X(33),309,'DECR',1.35); p.text(X(56),309,'INCR',1.35)
    for x,s in((98,'L'),(130,'R')): p.sq(X(x),298,v,'JettNozzle'+s,None,f'FUEL JETTISON NOZZLE VALVE {s}: opens the valves (both together, with the selector on A or B)',('ON','WHITE',v,.5,2),('VALVE','AMBER',{'sum':[[v,1.],[a,-9.]]}),lid='black',labels=('OFF','ON'),w=15,h=12.); p.text(X(x+(-17 if s=='L' else 17)),298,s,2.)
    p.text(X(114),282.6,'NOZZLE VALVE',1.4); p.sel(X(204),299,[(-52,'A',1),(0,'OFF',0),(52,'B',2)],a,'JettSel','FUEL JETTISON selector: system A / OFF / system B',d=16,ts=1.8,lr=12.)
    # ---- fuel
    p.mod(C2,317,W2,102,screws=3); p.text(X(128),322.5,'FUEL',2.2); f=lambda k: (O(f'fuel-{k}-off'),LT(f'fuel-{k}')); y1,y2,y3=338.,368.,398.; p.path((X(22),y1),(X(234),y1),w=.8)
    for x,k,n in((22,'controls/fuel-xfeed',1),(76,O('xfeed-2'),2),(180,O('xfeed-3'),3),(234,O('xfeed-b'),4)): p.rect(X(x)-10,y1-9,20,18,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(X(x)-10,y1-9,20,18),p.paint(0)); p.sq(X(x),y1,k,f'Xfeed{n}',None,f'X FEED {n}: valve between engine {n} and the manifold',('ON','WHITE',k,.5,2),('VALVE','AMBER',f'b/x/xfeed-fault-{n}'),labels=('CLOSED','OPEN'),w=15.,h=12.4); p.text(X(x)+(12.6 if n<3 else -12.6),y1-4.,str(n),2.)
    p.rect(X(128)-14,y1-3,28,6,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(X(128)-14,y1-3,28,6),p.paint(0)); p.text(X(128),y1,'X FEED',1.8)
    for x,t,a,b in((16,'MAIN 1','m1-fwd','m1-aft'),(45,'MAIN 2','m2-fwd','m2-aft'),(74,'OVRD 2','ovrd-2f','ovrd-2a'),(182,'OVRD 3','ovrd-3f','ovrd-3a'),(211,'MAIN 3','m3-fwd','m3-aft'),(240,'MAIN 4','m4-fwd','m4-aft')):
        p.text(X(x),353.4,t,1.45)
        for y,q,w in((y2,a,'FWD'),(y3,b,'AFT')): pr,lp=f(q); off(p,X(x),y,pr,'Pump_'+q.replace('-','_'),None,f'{t.title()} pump {w}',('PRESS','AMBER',lp),w=15.,h=12.4)
    p.text(X(128),353.4,'CENTER',1.6); p.text(X(128),411.6,'STAB',1.6); [p.text(X(x),q,t,1.5) for x,q,t in((93.5,y2-9.5,'FWD'),(162.5,y2-9.5,'FWD'),(93.5,y3+9.5,'AFT'),(162.5,y3+9.5,'AFT'))]
    for x,s in((112,'l'),(144,'r')): pr,lp=f('ctr-'+s); off(p,X(x),y2,pr,'Pump_ctr_'+s,None,f'Center tank pump {s.upper()}',('PRESS','AMBER',lp),w=15.,h=12.4); k=f'b/fuel/stab-{s}-off'; off(p,X(x),y3,k,'Pump_stab_'+s,None,f'Stabiliser tank pump {s.upper()}',('PRESS','AMBER',{'sum':[[k,1.],['b/lights-test',1.]]}),w=15.,h=12.4)
    [p.text(X(128),y,'L     R',1.7) for y in(y2,y3)]
    # ---- ice, windows, wipers
    p.mod(C2,421,W2,52); p.text(X(80),426.5,'ANTI-ICE',2.); p.text(X(68),434.5,'NACELLE',1.5); p.text(X(216),426.5,'WINDOW HEAT',1.9)
    for i in range(4): n=i+1; k='controls/anti-ice-eng'+('' if n==1 else str(n)); p.sq(X(20+i*32),452,k,f'NacAi{n}',str(n),f'NACELLE ANTI-ICE {n}',('ON','WHITE',k,.5,2),('VALVE','AMBER',f'b/x/nac-valve-{n}'),labels=('OFF','ON'),ls=1.8)
    k='controls/anti-ice-wing'; p.sq(X(154),452,k,'WingAi','WING','WING ANTI-ICE',('ON','WHITE',k,.5,2),('VALVE','AMBER','b/x/wing-valve'),labels=('OFF','ON'),ls=1.7); p.line([(X(177),424),(X(177),470)],LEG,.4)
    for x,s in((200,'L'),(232,'R')): k='b/window-heat-off'; off(p,X(x),452,k,'WindowHeat'+s,s,f'WINDOW HEAT {s} (both sides together)',('INOP','AMBER',k,.5,2),ls=1.8)
    front(p,C2,W2,475)
    for x,s in((44,'l'),(214,'r')): p.sel(X(x),518,[(-80,'OFF',0),(-30,'INT',1),(30,'LOW',2),(80,'HIGH',3)],f'controls/wiper-{s}','Wiper_'+s,('Left' if s=='l' else 'Right')+' windshield wiper',d=20,ts=1.7,lr=14.); p.text(X(x),489.,f'{s.upper()} WIPER',2.); p.push(X(x+(56 if s=='l' else -56)),518,16,13,None,f'b/x/washer-{s}','Washer_'+s,('Left' if s=='l' else 'Right')+' windshield WASHER',label='WASHER',side='t',ls=1.6,face=0x1C1E21)
# ------------------------------------------------------------------------------------------------ right column
def right(p):
    X=lambda x: C3+x; p.mod(C3,3,W3,54); p.text(X(49),9,'YAW DAMPER',1.9)
    for x,t,k in((30,'UPPER','controls/yaw-damper-off'),(68,'LOWER','b/x/yaw-damper-lwr-off')): off(p,X(x),35,k,'YawDamper'+t,t,f'YAW DAMPER {t}',('INOP','AMBER',{'sum':[[k,1.],['b/lights-test',1.]]}),ls=1.7)
    k=O('mask-man-on'); p.sq(X(132),37,k,'PassOxy','PASS OXYGEN','PASSENGER OXYGEN: drops the passenger masks',('ON','AMBER',LT('pass-oxy')),None,lid='black',up=2.2,labels=('NORM','ON'),ls=1.7)
    # ---- cabin altitude
    h=(X(108),88,46,11.5); p.mod(C3,59,W3,126,screws=3,holes=[h]); p.text(X(94),64.5,'CABIN ALTITUDE CONTROL',2.); p.sel(X(30),98,[(-52,'A',1),(0,'NORM',0),(52,'B',2)],O('press-valve-sel'),'PressSel','AUTO SELECT: cabin pressure controller A / NORM / B',d=16,ts=1.7,lr=12.); p.text(X(30),76,'AUTO SELECT',1.6)
    p.win(*h,'OVH_PRESS',(512,128)); p.text(X(108),77,'LDG ALT',1.7); p.turn(X(158),92,'controls/ldg-elev-ft','LdgAlt','LANDING ALTITUDE: altitude of the landing airport',50,[-1000,14000],d=16,h=14,fac=2.4,push=O('ldg-elev-man')); p.text(X(146),105,'DECR',1.4); p.text(X(170),105,'INCR',1.4); k=O('ldg-elev-man'); p.sq(X(108),109,k,'LdgAltSw',None,'LDG ALT switch: AUTO from the flight plan / MAN with the knob',('AUTO','WHITE',k,-.5,.5),('MAN','WHITE',k,.5,2),labels=('AUTO','MAN'))
    m_,v=O('cab-vs-man'),O('cab-vs'); p.text(X(94),124,'OUTFLOW VALVES',1.8)
    for x,s in((28,'L'),(68,'R')): p.sq(X(x),151,m_,'Outflow'+s,s,f'OUTFLOW VALVE {s}: AUTO / MAN (both valves together)',('MAN','AMBER',m_,.5,2),None,labels=('AUTO','MAN'),ls=2.)
    p.tog(X(108),153,v,'OutflowMan','MANUAL',('OPEN','','CLOSE'),(1,0,-1),'OUTFLOW VALVES by hand (with MAN): left button CLOSE, right button OPEN',spring=True,**OF)
    gx,gy=X(158),150.; an=lambda q: -75+q*150; p.dial(gx,gy,20.,glass=False); p.ticks(gx,gy,16.,19.6,(0,.25,.5,.75,1),an,.6)
    p.needle(gx,gy,17.5,'Outflow','sys/press/outflow',[[0,an(0)],[1,an(1)]],1.5)
    p.text(gx-9.6,gy+5,'CL',1.5,WHT); p.text(gx+9.8,gy+5,'OP',1.5,WHT); p.text(gx,gy+12,'POSITION',1.2,WHT)
    # ---- air conditioning
    p.mod(C3,187,W3,102,screws=3); p.text(X(94),192.5,'AIR CONDITIONING',2.); p.sel(X(27),222,[(-55,'STBY',-1),(0,'NORM',0),(55,'OVRD',1)],'b/x/equip-cool-sel','EquipCool','EQUIPMENT COOLING: STBY / NORM / OVRD',d=14,ts=1.5,lr=11.); p.text(X(27),200.5,'EQUIP COOLING',1.35)
    k=O('air-flow'); p.sq(X(68),222,k,'HiFlow','HIGH FLOW','PACK HIGH FLOW: more air from the packs',('ON','WHITE',k,2.5,4),None,values=(1,3),labels=('OFF','ON'),ls=1.4)
    for x,t,k,nm,tp in((98,'GASPER','b/x/gasper-off','Gasper','GASPER: fan of the passenger air outlets'),(158,'TRIM AIR',O('hot-air-1-off'),'TrimAir','TRIM AIR: warm air for the zones')): off(p,X(x),222,k,nm,t,tp,('OFF','AMBER',k,.5,2) if nm=='TrimAir' else None,ls=1.4)
    k='b/x/humid'; p.sq(X(128),222,k,'Humid','HUMID','HUMIDIFIER of flight deck and upper deck',('ON','WHITE',k,.5,2),None,labels=('OFF','ON'),ls=1.4)
    p.dim(X(28),268,O('temp-ckpt'),'TempCkpt','FLT DECK\nTEMP',tip='FLT DECK TEMP',rng=(-1,1),lo='C',hi='W',d=15,ls=1.5); p.dim(X(76),268,O('temp-cabin'),'TempCabin','PASS\nTEMP',tip='PASS TEMP: master temperature selector of the cabin',rng=(-1,1),lo='C',hi='W',d=15,ls=1.5); k=O('cargo-aft-off'); off(p,X(120),268,k,'AftCargoHt','AFT CARGO\nHT','AFT CARGO HEAT',None,ls=1.4); p.push(X(158),268,16,12,None,'b/x/zone-reset','ZoneRst','ZONE RESET: resets the zone temperature controllers',label='ZONE RST',side='t',ls=1.5,face=0x1C1E21); p.ann(X(158),282,26,8.4,'SYS FAULT','AMBER',LT('duct-ovht-1'),'ZoneFault')
    # ---- packs
    p.mod(C3,291,W3,56); p.text(X(76),296.5,'PACKS',2.)
    for i,(x,k) in enumerate(((28,O('pack-1-off')),(76,'b/pack-mid-off'),(124,O('pack-2-off')))): n=i+1; p.sel(X(x),326,[(-78,'OFF',1),(-26,'NORM',0),(26,'A',.1),(78,'B',.2)],k,f'Pack{n}',f'PACK {n}: OFF / NORM / controller A / controller B',d=16,ts=1.55,lr=12.); p.text(X(x),341.6,str(n),2.2)
    p.push(X(163),314,16,12,None,'b/x/pack-reset','PackRst','PACK RESET: brings back an air conditioning pack that shut itself down, once it has cooled for 30 seconds',label='PACK RST',side='t',ls=1.5,face=0x1C1E21); p.ann(X(163),334,26,8.6,'SYS FAULT','AMBER',{'sum':[[LT('pack-1'),1.],[LT('pack-2'),1.],['sys/cond/pack-3-fault',1.]]},'PackFault')
    # ---- bleed air
    p.mod(C3,349,W3,122,screws=3); p.text(X(94),354.5,'BLEED AIR',2.1); c4=(26,71,117,162); y=378.; p.path((X(26),y),(X(162),y),w=.9); [p.path((X(x),y),(X(x),440),w=.8) for x in c4]; p.path((X(94),y),(X(94),408),w=.8); k=O('xbleed')
    for x,s in((48.5,'L'),(139.5,'R')): p.rect(X(x)-10,y-9,20,18,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(X(x)-10,y-9,20,18),p.paint(0)); p.sq(X(x),y,k,'Isln'+s,f'{s} ISLN',f'ISOLATION VALVE {s}: open / closed (both valves together)',('ON','WHITE',k,.5,3),('VALVE','AMBER',f'b/x/isln-valve-{s.lower()}'),labels=('CLOSED','OPEN'),w=15.6,h=13.,ls=1.5,side='t')
    k='controls/apu-bleed'; p.rect(X(94)-10,397,20,20,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(X(94)-10,397,20,20),p.paint(0)); p.sq(X(94),406,k,'BleedApu',None,'APU BLEED AIR valve',('ON','WHITE',k,.5,2),('VALVE','AMBER','b/x/apu-valve'),labels=('OFF','ON')); p.text(X(94),420,'APU',1.8)
    for i,x in enumerate(c4): n=i+1; k=O(f'bleed-{n}-off'); p.rect(X(x)-13.6,409.6,27.2,10,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(X(x)-13.6,409.6,27.2,10),p.paint(0)); p.ann(X(x),414.6,25,8.4,'SYS FAULT','AMBER',LT(f'bleed-trip-{n}'),f'BleedFault{n}'); off(p,X(x),440,k,f'Bleed{n}',None,f'ENGINE BLEED {n}',('OFF','AMBER',LT(f'bleed-off-{n}'))); p.text(X(x),459,str(n),2.6)
    p.text(X(94),440,'ENGINE\nBLEED',1.5)
    front(p,C3,W3,473)
    for x,k,t in((24,'beacon','BEACON'),(59,'nav','NAV'),(94,'strobe','STROBE'),(129,'wing','WING'),(164,'logo','LOGO')): p.tog(X(x),500,'controls/light-'+k,'Ext_'+t,t,('OFF','ON'),(0,1),t+' lights',ts=1.6,ls=1.7,sz=.68)
def forward():
    p=BP('overhead',OVH_O,(0,1,0),-OVH_V*-1.,OVH_W,OVH_H,6.8,ts=1.65); left(p); middle(p); right(p); xs=np.linspace(2,OVH_W-2,17); q=np.array([(2,1),(OVH_W-2,1)]+[(x,FY(x)-1) for x in xs[::-1]]); q=np.c_[q[:,0]-OVH_W/2,OVH_H/2-q[:,1]]; q=q if Polygon(q).exterior.is_ccw else q[::-1]; p.put(prism(q,-9.,-6.4),OVH_W/2,OVH_H/2,'black_plastic'); return p
# ------------------------------------------------------------------------------------------------ maintenance panel and circuit breakers
def aft():
    p=BP('ovhd_aft',AFT_O,(0,1,0),-AFT_V*-1.,AFT_W,AFT_H,5.,ts=1.6); r=np.random.default_rng(747)
    p.mod(2,3,330,100,screws=3); p.text(167,9,'FLT CONTROL HYD POWER',2.); p.text(86,18,'WING',1.8); p.text(248,18,'TAIL',1.8); p.line([(167,16),(167,98)],LEG,.4)
    for j,s in enumerate(('wing','tail')):
        for i in range(4): n=i+1; k=f'b/x/fc-valve-{s}-{n}-off'; x=28+j*162+i*38; p.tog(x,56,k,f'FcValve_{s}_{n}',str(n),('SHUTOFF','NORM'),(1,0),f'FLT CONTROL HYD POWER {s.upper()} {n}: NORM / SHUT OFF (on the ground)',guard='red',closed=0,ts=1.4,ls=1.8,sz=.7); p.ann(x,92,28,10,'VALVE\nCLOSED','AMBER',{'sum':[[k,1.]]},f'FcValve_{s}_{n}')
    p.mod(334,3,304,100,screws=3); p.text(418,9,'GEN FIELD MANUAL RESET',1.8)
    for i in range(4): n=i+1; x=358+i*40; p.push(x,31,15,12,None,f'b/x/gen-field-{n}',f'GenField{n}',f'GEN FIELD MANUAL RESET {n}',label=None,face=0x1C1E21); p.text(x-10.6,31,str(n),2.); p.ann(x,45,20,8.4,'OPEN','AMBER',{'sum':[[LT(f'gen-off-{n}'),1.],[O(f'gen-{n}-off'),-1.]]},f'GenField{n}')
    p.tog(536,40,'b/x/split-breaker','SplitBreaker','SPLIT SYSTEM\nBREAKER',('OPEN','CLOSE'),(1,0),'SPLIT SYSTEM BREAKER: separates the left and the right half of the synchronous bus',guard='black',closed=0,ts=1.4,ls=1.5,sz=.62); p.tog(600,40,'b/x/apu-start-src','ApuStartSrc','APU START\nSOURCE',('APU BAT','TR UNIT'),(0,1),'APU START SOURCE: APU battery / transformer of the ground power',ts=1.4,ls=1.5,sz=.66)
    p.tog(362,82,'b/x/scav-pump','ScavPump','CTR SCAV PUMP',('ON','OFF'),(1,0),'CENTER TANK SCAVENGE PUMP',ts=1.4,ls=1.4,sz=.62); p.tog(424,82,'b/fuel/xfr-res','ReserveXfr','RESERVE 2 & 3 XFR',('OPEN','CLOSE'),(1,0),'RESERVE 2 & 3 TRANSFER valves',ts=1.4,ls=1.4,sz=.62); p.tog(488,82,'b/x/gnd-tests','GndTests','GND TESTS',('ENABLE','NORM'),(1,0),'GROUND TESTS: ENABLE / NORM',guard='black',closed=0,ts=1.4,ls=1.4,sz=.6); p.tog(546,82,'b/x/access-lt','AccessLt','FLT DECK ACCESS LTS',('ON','OFF'),(1,0),'FLT DECK ACCESS LIGHTS',ts=1.4,ls=1.25,sz=.62); p.tog(606,82,'b/x/towing-power','TowPower','TOWING PWR',('BATT','OFF'),(1,0),'TOWING POWER: battery power for brakes and lights while the aircraft is towed',ts=1.4,ls=1.4,sz=.62)
    p.mod(2,105,330,80,screws=2); p.text(82,111,'EEC MAINT POWER',1.8)
    for i in range(4): n=i+1; x=24+i*38; p.tog(x,150,f'b/x/eec-maint-{n}',f'EecMaint{n}',str(n),('TEST','NORM'),(1,0),f'EEC MAINT POWER {n} (ground test)',guard='black',closed=0,ts=1.4,ls=1.8,sz=.64)
    p.text(226,111,'SQUIB TEST',1.8)
    for i,x in enumerate((198,254)): p.push(x,138,15,12,None,f'b/x/squib-test-{i+1}',f'SquibTest{i+1}',f'SQUIB TEST {i+1}: lamps of the extinguisher cartridges',label=str(i+1),side='t',ls=2.,face=0x1C1E21); [p.ann(x+(-1 if j%2==0 else 1)*12.2,154+(j//2)*11.5,22,9.2,t,'GREEN',{'sum':[[f'b/x/squib-test-{i+1}',1.],['b/lights-test',1.]]},f'Squib{i+1}_{j}') for j,t in enumerate(('ENG 1','ENG 2','ENG 3','ENG 4') if i==0 else ('APU','CGO A','CGO B','CGO C'))]
    k=O('elt'); p.tog(304,148,k,'Elt','ELT',('ON','ARM'),(1,0),'Emergency locator transmitter: ARM / ON',guard='red',closed=0,ts=1.5,ls=1.8,sz=.66)
    p.mod(334,105,304,80,screws=2); p.text(384,111,'VOICE RECORDER',1.8); p.push(364,136,16,12,None,O('cvr-test'),'CvrTest','VOICE RECORDER: test',label='TEST',side='t',ls=1.6,face=0x1C1E21); p.push(404,136,16,12,None,O('cvr-erase'),'CvrErase','VOICE RECORDER: erase (parked, brake set)',label='ERASE',side='t',ls=1.6,face=0x1C1E21); p.dial(384,166,8.,2.,glass=False); [p.line([(384+a*4.6,170),(384+a*3.,161)],WHT,.5) for a in(-1,0,1)]
    p.text(462,111,'STICK SHAKER',1.7); p.tog(462,146,'b/stall-warn-off','StallCb',None,('OFF','ON'),(1,0),'Stall warning (circuit breaker of the simulation: silences the stick shaker)',guard='red',closed=0,ts=1.5,sz=.66); p.push(520,146,17,13,None,'controls/to-config','ToConfig','Take-off configuration check: sounds the warning if something is not set',label='T/O CONFIG\nCHECK',side='t',ls=1.6,face=0x1C1E21); p.push(574,146,17,13,None,O('call-all'),'CabinCall','Chime at all cabin stations',label='ALL CALL',side='t',face=0x1C1E21)
    cap=turned([(0,.2),(4.6,.2),(4.6,2.2),(3.,2.6),(3.,6.8),(2.4,7.4),(0,7.4)],9); caps=[]; marks=[]; p.mod(2,187,636,190,screws=4)
    for i,(x0,t) in enumerate(((12,'ELECTRICAL  1  2'),(222,'STANDBY  APU  FUEL'),(432,'ENGINE  AIR  RADIO'))):
        p.text(x0+98,194,t,2.); p.box(x0,199,196,172,lw=.35)
        for a in range(8):
            for b in range(5):
                x,y=x0+16+a*23.4,219+b*33.
                if r.random()<.10: continue
                p.text(x,y-9.,WORDS[int(r.integers(len(WORDS)))].replace('PFC','FCC').replace('ELMS','ELCU').replace('AIMS','EIU'),1.15); q=cap.copy(); q.P=q.P+[x-320,282-y,0]; caps.append(q); m=flat_rect(2.2,1.6,7.45); m.P=m.P+[x-320,282-y,0]; marks.append(m)
    p.put(join(caps),320,282,'black_plastic'); p.put(join(marks),320,282,'white_paint'); p.put(slab(AFT_W,AFT_H,-9.,-6.4,1,0),AFT_W/2,AFT_H/2,'black_plastic'); return p
def build(): forward(); aft()
