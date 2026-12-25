"""Overhead panel of the A330 / A340.  Art 'up' is towards the tail, as read by a pilot looking up; x from the captain's side, y from the rear edge (mm)."""
from lay330 import *
from ck import _g
from ped330 import acp
W,H=OVH_W,OVH_H; S0=.349
A=lambda px,py: ((1877-px)*S0,(3530-py)*S0)                                  # position in the reference figure (pixels) -> panel mm
Xc=lambda px: (1877-px)*S0
Yc=lambda py: (3530-py)*S0
MODS=[]
def build():
    p=P3('overhead',OVH_O,(0,1,0),OVH_V,W,H,6.,rough=.52,ts=1.40); p.c.clear(skia.Color(34,40,46)); LX,LW=7.,149.; CX0,CW=159.,333.; RX,RW=495.,149.; mid=CX0+CW/2
    def mod(x,y,w,h,screws=True,holes=()): MODS.append((x,y,w,h,screws,holes)); p.rect(x,y,w,h,ck.PAN,2.)
    def K(px,py,l,top='',bot='',pr=None,lit=(),**k): x,y=A(px,py); return p.korry(x,y,l,top,bot,w=k.pop('w',15.5),h=k.pop('h',15.5),prop=pr,lit=lit,ls=k.pop('ls',2.1),**k)
    def fo(px,py,l,k,flt=None,**q): return K(px,py,l,'FAULT' if flt else '','OFF',O(k+'-off'),[OFF(O(k+'-off'))]+([FLT(flt)] if flt else []),name='Pb_'+k,**q)
    def on(px,py,l,pr,nm,col='BLUE',flt=None,txt='ON',**q): return K(px,py,l,'FAULT' if flt else '',txt,pr,[('b',txt,col,pr,.5,2)]+([FLT(flt)] if flt else []),name='Pb_'+nm,**q)
    def tog(px,py,pr,nm,label,pos,vals,tip,**k): x,y=A(px,py); p.toggle(x,y,pr,'Sw_'+nm,label,pos,vals,tip=tip,ls=k.pop('ls',2.2),ts=k.pop('ts',2.),sz=k.pop('sz',1.),**k)
    def temp(px,py,l,k,hot=True):
        x,y=A(px,py); p.arc(x,y,10.8,-60,60,LEG,.6); p.text(x-12.4,y+4,'COLD',1.8,al='r'); p.text(x+12.4,y+4,'HOT',1.8,al='l'); p.text(x,y-16.5,l,2.3); p.knob(x,y,14.5,'cream','Knob_'+k); anim('Knob_'+k,'rotate',-p.n,p.P(x,y),O(k),table=[[-1,-60.],[1,60.]]); ctl('Knob_'+k,O(k),'drag',l.replace('\n',' ')+' temperature',range=[-1,1],step=.05)
    gm=lambda *pts: p.line(pts,GRN,.7)
    # =================================================================== centre column
    mod(CX0,1116,CW,102)                                                    # exterior and interior lights, APU start, signs
    p.frame(168.,1121.,113,94,'EXT LT',th=2.6)
    for px,l,k,ps,vs in((1352,'STROBE','strobe',('ON','AUTO','OFF'),(1,.5,0)),(1270,'BEACON','beacon',('ON','OFF'),(1,0)),(1190,'WING','wing',('ON','OFF'),(1,0)),(1112,'NAV &\nLOGO','nav',('2','1','OFF'),(2,1,0))): tog(px,243,'controls/light-'+k,'Lt_'+k,l,ps,vs,l.replace('\n',' ')+' lights',sz=.95)
    for px,l,k,ps,vs in((1350,'RWY\nTURN OFF','turnoff',('ON','OFF'),(1,0)),(1240,'LAND','landing',('ON','OFF'),(1,0)),(1130,'NOSE','taxi',('T.O','TAXI','OFF'),(1,.5,0))): tog(px,101,'controls/light-'+k,'Lt_'+k,l,ps,vs,l.replace('\n',' ')+' lights',sz=.95)
    x,y=A(1010,322); p.frame(x-7,y,43,96,'APU',th=2.6); K(962,244,'MASTER SW','FAULT','ON/R','controls/apu-master',[('b','ON','BLUE','controls/apu-master',.5,2),FLT('sys/apu/fault')],name='Pb_ApuMaster',w=16.5,h=16.5); K(962,128,'START','AVAIL','ON/R','controls/apu-start',[('t','AVAIL','GREEN','sys/apu/running',.5,2),('b','ON','BLUE','controls/apu-start',.5,2)],name='Pb_ApuStart',w=16.5,h=16.5)
    x,y=A(868,322); p.frame(x-2,y,133,46,'INT LT',th=2.6); tog(820,246,'controls/light-stby-compass','StbyComp','STBY\nCOMPASS',('ON','OFF'),(1,0),'Standby compass light',ls=1.8,ts=1.9,sz=.75); tog(712,246,'controls/light-dome','Dome','DOME',('BRT','DIM','OFF'),(1,.4,0),'Dome light',ts=1.9,sz=.8); tog(590,246,'controls/ann-light','AnnLt','ANN LT',('TEST','BRT','DIM'),(2,0,1),'Annunciator lights: TEST / BRT / DIM',ts=1.9,sz=.8)
    x,y=A(868,184); p.frame(x-2,y,133,48,'SIGNS',th=2.6); tog(822,99,'controls/seat-belts','SeatBelts','SEAT BELTS',('ON','AUTO','OFF'),(1,.5,0),'SEAT BELTS signs',ls=1.8,ts=1.9,sz=.8); tog(724,99,'controls/no-mobile','NoSmoking','NO SMOKING',('ON','AUTO','OFF'),(1,.5,0),'NO SMOKING signs',ls=1.8,ts=1.9,sz=.8); tog(625,99,'controls/emer-exit-lt','EmerExit','EMER EXIT LT',('ON','ARM','OFF'),(1,0,-1),'Emergency exit lights',ls=1.8,ts=1.9,sz=.8); K(534,99,None,'','OFF',None,[('b','OFF','AMBER','controls/emer-exit-lt',-2,-.5)],name='Lt_EmerExit',w=13,h=12)
    # ---- anti ice / cabin pressure / air conditioning
    mod(CX0,1056,CW,57); a4=NE==4; p.text(CX0+22,1062,'ANTI ICE',2.7)
    on(1372,404,'WING','controls/anti-ice-wing','Ai_wing',flt='sys/ice/wing-fault'); E=[('controls/anti-ice-eng' if n==1 else f'controls/anti-ice-eng{n}') for n in range(1,NE+1)]
    for n,px in zip(range(1,NE+1),(1295,1240,1185,1130) if a4 else (1280,1205)): on(px,404,f'ENG {n}',E[n-1],f'Ai_eng{n}',flt=f'sys/ice/eng{n}-fault')
    on(1040,404,'PROBE/WINDOW\nHEAT',O('probe-heat'),'Ai_probe',flt='sys/ice/probe-fault',ls=1.8); p.line([(Xc(985),1060.),(Xc(985),1109.)],LEG,.35); p.text(Xc(735),1062,'CABIN PRESS',2.7)
    x,y=A(925,396); p.rotary(x,y,13,[(-50,'FWD',1),(0,'BOTH',0),(50,'AFT',-1)],O('press-valve-sel'),'Knob_ValveSel',ts=1.8,lr=11.4,title='VALVE SEL',titledy=17,tip='Outflow valve selector (manual mode)',h=11); tog(838,402,O('cab-vs'),'ManVs','MAN V/S CTL',('UP','','DN'),(1,0,-1),'Manual cabin V/S (left click: up, right click: down, hold)',ls=1.8,ts=1.9,sz=.72,spring=True)
    K(757,404,'MODE SEL','FAULT','MAN',O('cab-vs-man'),[('b','MAN','WHITE',O('cab-vs-man'),.5,2),FLT('sys/press/fault')],name='Pb_PressMode')
    x,y=A(645,396); p.arc(x,y,9.6,-110,130,LEG,.5); [p.text(x+12.4*np.sin(np.radians(a)),y-12.4*np.cos(np.radians(a)),t,1.7) for a,t in((-110,'-2'),(-76,'0'),(-42,'2'),(-8,'4'),(26,'6'),(60,'8'),(94,'10'),(130,'14'))]; p.text(x,y-18.6,'LDG ELEV',2.); p.knob(x,y,13,'cream','Knob_LdgElev',h=11); anim('Knob_LdgElev','rotate',-p.n,p.P(x,y),'controls/ldg-elev-ft',table=[[-2000,-110.],[10000,94.],[14000,130.]]); ctl('Knob_LdgElev','controls/ldg-elev-ft','drag','LDG ELEV: push = AUTO / manual, scroll = landing elevation (manual)',range=[-2000,14000],step=500,push=O('ldg-elev-man')); p.lit(x-15,y+12,9,4,'MAN','WHITE',O('ldg-elev-man'),.5,2,'Knob_LdgElev',.4)
    on(540,404,'DITCHING',O('ditching'),'Ditching',col='WHITE',guard='black')
    mod(CX0,950,CW,104); p.text(CX0+12,957,'AIR',2.7)
    bl=(('1',1372),('2',1262),('3',672),('4',560)) if a4 else (('1',1300),('2',620)); yb=567
    for n,px in bl: fo(px,yb,f'ENG {n} BLEED','bleed-'+n,f'eng/{n}/bleed-fault',ls=1.9); gm((Xc(px),1002),(Xc(px),1011.5))
    K(1150,yb,'APU BLEED','FAULT','ON','controls/apu-bleed',[('b','ON','BLUE','controls/apu-bleed',.5,2),FLT('sys/bleed/apu-fault')],name='Pb_ApuBleed',ls=1.9); x,y=A(966,yb-2); p.rotary(x,y,15,[(-50,'CLOSE',0),(0,'AUTO',1),(50,'OPEN',2)],O('xbleed'),'Knob_Xbleed',ts=2.,lr=13.,title='X BLEED',titledy=18.5,tip='X BLEED selector',h=12)
    on(845,yb,'RAM AIR',O('ram-air'),'RamAir',col='WHITE',guard='black'); gm((Xc(1372),1002),(Xc(560),1002)); [gm((Xc(q),985.),(Xc(q),1002)) for q in(1372,560)]
    fo(1372,736,'PACK 1','pack-1','sys/cond/pack-1-fault'); fo(560,736,'PACK 2','pack-2','sys/cond/pack-2-fault'); fo(1262,736,'HOT AIR 1','hot-air-1','sys/cond/hot-air-1-fault'); fo(672,736,'HOT AIR 2','hot-air-2','sys/cond/hot-air-2-fault'); x,y=A(1150,735); p.rotary(x,y,14.5,[(-50,'LO',1),(0,'NORM',2),(50,'HI',3)],O('air-flow'),'Knob_AirFlow',ts=1.9,lr=12.6,title='PACK FLOW',titledy=18,tip='PACK FLOW selector',h=12); temp(1000,735,'COCKPIT','temp-ckpt'); temp(822,735,'CABIN','temp-cabin')
    # ---- electrical
    y0=824.; mod(CX0,y0,CW,124); p.text(CX0+13,y0+7,'ELEC',2.7); gx=(1335,1185,745,595) if a4 else (1290,640); dx=0
    for n,px in enumerate(gx,1): s=1 if px>950 else -1; K(px,882,f'GEN {n}','FAULT','OFF/R',O(f'gen-{n}-off'),[OFF(O(f'gen-{n}-off')),('t','FAULT','AMBER',f'sys/elec/gen-{n}-lamp',.5,2)],name=f'Pb_Gen{n}'); K(px+s*66 if not a4 else px+(56 if s>0 else -56),882,f'IDG {n}','FAULT','DISC',O(f'drive-{n}-disc'),[('b','DISC','WHITE',O(f'drive-{n}-disc'),.5,2),('t','FAULT','AMBER',f'sys/elec/drive-{n}-fault',.5,2)],name=f'Pb_Idg{n}',guard='red'); gm((Xc(px),880.6),(Xc(px),905.5))
    K(1085,882,'APU GEN','FAULT','OFF/R',O('apu-gen-off'),[OFF(O('apu-gen-off')),FLT('sys/elec/apu-gen-fault')],name='Pb_ApuGen')
    for l,px in(('EXT B',985),('EXT A',850)): K(px,882,l,'AVAIL','AUTO','controls/ext-power',[('t','AVAIL','GREEN','sys/elec/ext-avail',.5,2),('b','AUTO','BLUE','sys/elec/ext',.5,2)],name='Pb_'+l.replace(' ',''),tip=l+' external power')
    [gm((Xc(px),893),(Xc(px),905.5)) for px in(1085,985,850)]; gm((Xc(gx[0]),893),(Xc(gx[-1]),893)); K(920,971,'BUS TIE','','OFF',O('bus-tie-off'),[OFF(O('bus-tie-off'))],name='Pb_BusTie',lab_dy=-10.4)
    for t,px in((('AC 1.1',1335),('AC 1.2',1185),('AC 2.3',745),('AC 2.4',595)) if a4 else (('AC BUS 1',1290),('AC BUS 2',640))): x,y=A(px,1016); p.rect(x-17,y-3.6,34,7.2,ck.PAN_D,1); p.rect(x-17,y-3.6,34,7.2,GRN,1,.6,True); p.text(x,y,t,2.5)
    K(835,1086,'AC ESS FEED','FAULT','ALTN',O('ac-ess-altn'),[('b','ALTN','WHITE',O('ac-ess-altn'),.5,2)],name='Pb_AcEss'); x,y=A(1345,1106)
    x,y=A(1282,1105); p.MOD_HOLE=None; p.lcd(x,y+4,72,18,'BATV',(512,128)); [p.text(x+k*24,y-8.6,t,2.) for k,t in((-1,'BAT 1'),(0,'BAT 2'),(1,'APU BAT'))]
    for px,l,k,f in((1120,'BAT 1','bat-1','bat-1'),(1045,'BAT 2','bat-2','bat-2'),(970,'APU BAT','bat-e1','bat-e1')): fo(px,1086,l,k,f'sys/elec/{f}-fault')
    fo(700,1086,'GALLEY','galley'); fo(610,1086,'COMMERCIAL','comm1')
    MODS[-1]=MODS[-1][:5]+(((x,y+4,72,18),),)
    # ---- fuel
    y0=720.; mod(CX0,y0,CW,102); p.text(CX0+13,y0+7,'FUEL',2.7)
    def pump(px,py,l,k,flt=None,**q): fo(px,py,l,'fuel-'+k,flt,**q)
    if not a4:
        for px,py,l,k,f in((1290,1223,'L STBY','l-stby',1),(615,1223,'R STBY','r-stby',1),(1345,1309,'L 1','l-main',1),(1235,1309,'L 2','l-main2',0),(670,1309,'R 2','r-main2',0),(560,1309,'R 1','r-main',1)): pump(px,py,l,k,f'sys/fuel/{k}-fault')
        gm((Xc(1345),757),(Xc(1345),743),(Xc(560),743),(Xc(560),757)); [gm((Xc(q),743),(Xc(q),757)) for q in(1235,670)]; K(952,1401,None,'OPEN','ON','controls/fuel-xfeed',[('b','ON','WHITE','controls/fuel-xfeed',.5,2),('t','OPEN','GREEN','sys/fuel/xfeed-a',.5,2)],name='Pb_Xfeed',tip='FUEL X FEED'); p.rect(Xc(952)-9,728.,18,4.4,ck.PAN,.5); p.text(Xc(952),729.6,'X FEED',2.2)
    else:
        for px,py,l,k,f in((1385,1309,'1','l-main',1),(1325,1223,'STBY 1','l-stby',1),(1262,1309,'2','l-main2',0),(1200,1223,'STBY 2','l-stby2',0),(705,1223,'STBY 3','r-stby2',0),(645,1309,'3','r-main2',0),(580,1223,'STBY 4','r-stby',1),(520,1309,'4','r-main',1)): pump(px,py,l,k,f'sys/fuel/{k}-fault')
        gm((Xc(1385),757),(Xc(1385),743),(Xc(520),743),(Xc(520),757)); [gm((Xc(q),743),(Xc(q),757)) for q in(1262,645)]
        for n,px,pr in((1,1325,'controls/fuel-xfeed'),(2,1140,O('xfeed-2')),(3,765,O('xfeed-3')),(4,582,O('xfeed-b'))): K(px,1401,f'X FEED {n}','OPEN','ON',pr,[('b','ON','WHITE',pr,.5,2),('t','OPEN','GREEN',pr,.5,2)],name=f'Pb_Xfeed{n}')
    p.frame(Xc(1075),753.5,86,32,'CTR TK',th=2.2)
    for px,l,k in((1027,'L','ctr-l'),(872,'R','ctr-r')): pump(px,1309,l,k,f'sys/fuel/{k}-fault')
    K(950,1309,'XFR','FAULT','MAN',O('fuel-ctr-feed-man'),[('b','MAN','WHITE',O('fuel-ctr-feed-man'),.5,2)],name='Pb_CtrXfr'); K(1018,1223,'T TANK\nMODE','FAULT','FWD',O('fuel-ttk-fwd'),[('b','FWD','WHITE',O('fuel-ttk-fwd'),.5,2),FLT('sys/fuel/trim-fault')],name='Pb_TtkMode',ls=1.8); x,y=A(920,1221); p.rotary(x,y,12.5,[(-50,'ISOL',-1),(0,'AUTO',0),(50,'OPEN',1)],O('fuel-ttk-feed'),'Knob_TtkFeed',ts=1.7,lr=10.8,title='T TANK FEED',titledy=15.4,tip='Trim tank feed: ISOL / AUTO / OPEN',h=11); on(822,1223,'OUTR TK\nXFR',O('fuel-outr-xfr'),'OutrXfr',col='WHITE',ls=1.8) if not a4 else on(822,1223,'OUTR TK\nXFR',O('fuel-outr-xfr'),'OutrXfr',col='WHITE',ls=1.8)
    # ---- hydraulics
    y0=650.; mod(CX0,y0,CW,68); p.text(CX0+12,y0+7,'HYD',2.7); ge,be,ye=((1,4),2,3) if a4 else ((1,2),1,2)
    def hp(px,l,c,k,f): K(px,1514,l,'FAULT','OFF',O(k+'-off'),[OFF(O(k+'-off')),FLT(f)],name='Pb_'+k,ls=1.9)
    hp(1262,f'ENG {ge[0]} PUMP','g',f'hyd-g-eng{ge[0]}',f'sys/hyd/g-eng{ge[0]}-fault'); hp(650,f'ENG {ge[1]} PUMP','g',f'hyd-g-eng{ge[1]}',f'sys/hyd/g-eng{ge[1]}-fault'); hp(1040,f'ENG {be} PUMP','b',f'hyd-b-eng{be}',f'sys/hyd/b-eng{be}-fault'); hp(812,f'ENG {ye} PUMP','y',f'hyd-y-eng{ye}',f'sys/hyd/y-eng{ye}-fault')
    for px,c,t in((1346,'g','GREEN'),(1122,'b','BLUE'),(895,'y','YELLOW')):
        K(px,1514,'ELEC ON','','ON',O(f'hyd-{c}-elec-on'),[('b','ON','BLUE',O(f'hyd-{c}-elec-on'),.5,2)],name=f'Pb_hyd-{c}-elec-on',ls=1.8,guard='black'); K(px,1596,'ELEC PUMP','FAULT','OFF',O(f'hyd-{c}-elec-off'),[OFF(O(f'hyd-{c}-elec-off')),FLT(f'sys/hyd/{c}-elec-fault')],name=f'Pb_hyd-{c}-elec',ls=1.8)
    for t,px in(('GREEN',1262),('BLUE',1040),('YELLOW',812),('GREEN',650)): x,y=A(px,1610); p.rect(x-13,y-3.4,26,6.8,ck.PAN_D,1); p.rect(x-13,y-3.4,26,6.8,GRN,1,.6,True); p.text(x,y,t,2.4); gm((x,y+3.4),(x,686.5))
    K(548,1540,'RAT\nMAN ON','','ON',O('rat-man-on'),[('b','ON','GREEN','sys/rat/on',.5,2)],name='Pb_RatMan',guard='red')
    # ---- engine fire
    y0=544.; mod(CX0,y0,CW,104); p.text(CX0+15,y0+8,'FIRE',3.)
    fp=[(1240,'1',(1380,1300),0),(650,'2',(590,510),0)] if not a4 else [(1330,'1',(1378,1290),0),(1130,'2',(1178,1090),0),(760,'3',(808,720),0),(560,'4',(608,520),0)]
    for px,n,(a1,a2),_ in fp: fire(p,*A(px,1855 if a4 else 1840),f'ENG {n}',f'eng-{n}',f'eng/{n}/fire',Xc(px) if not a4 else Xc(px),[A(px+55 if not a4 else px+44,1735),A(px-55 if not a4 else px-44,1735)],w=128 if not a4 else 68,y0=y0)
    K(945,1735,'TEST','','',O('fire-test'),name='Pb_FireTest',tip='ENG and APU fire test',act='momentary',ls=2.3)
    # ---- service panels at the rear
    y0=440.; mod(CX0,y0,CW,102); p.text(CX0+50,y0+8,'DATA LOADER',2.5); p.put(slab(76,64,0,2.2,3,.7),CX0+50,y0+54,'panel_plain'); p.put(slab(60,6,2.,3.2,1,.3),CX0+50,y0+48,'black_plastic'); x=mid; p.put(turned([(0,0),(17,0),(17,3),(14,6),(9,6.5),(8,3),(0,3)],40),x,y0+52,'black_plastic'); p.put(turned([(0,2),(6,2),(6.6,8),(4,10),(0,10)],26),x,y0+52,'metal_dark'); p.rect(x+48,y0+26,46,46,0x3A434B,3); p.put(prism(rr(46,46,4),.0,1.6,bev=.5),x+71,y0+49,'panel_plain'); [p.put(slab(30,1.6,1.5,1.9,.5,0),x+71,y0+37+i*4.8,'black_plastic') for i in range(6)]; p.text(x+71,y0+80,'BUZZER',2.); K(560,2135,'TOILET\nOCCPD','','',None,[],name='Lt_Toilet')
    y0=340.; mod(CX0,y0,CW,97.6); p.text(mid,y0+7,'GND CTL / MAINTENANCE',2.4)
    for n,px in zip(range(1,NE+1),(1370,1300,1230,1160) if a4 else (1350,1280)): on(px,2350,f'FADEC\nGND PWR {n}',O('fadec' if n==1 else f'fadec-{n}'),f'Fadec{n}',ls=1.6)
    for px,l,k in((1075,'APU AUTO\nEXTING RESET','apu-ext-reset'),(990,'CMC 1','cmc-1'),(905,'OVHT COND\nFANS RESET','cond-fans-reset'),(820,'TMR RESET','tmr-reset'),(735,'SVCE INT\nOVRD','svce-int'),(650,'REFUEL','refuel')): on(px,2350,l,O(k),'Mt_'+k,ls=1.6)
    for px,l,k in((1350,'G','leak-g'),(1280,'B','leak-b'),(1210,'Y','leak-y')): on(px,2480,l,O(k),'Mt_'+k,col='WHITE',txt='OFF',guard='black')
    p.text(Xc(1280),Yc(2527),'HYD LEAK MEASUREMENT VALVES',1.8); on(1075,2480,'GND HYD\nG ELEC',O('gnd-hyd-g0'),'GndHydG',ls=1.6); on(990,2480,'GND HYD\nY ELEC',O('gnd-hyd-y1'),'GndHydY',ls=1.6); on(905,2480,'LG DOOR',O('gnd-hyd-l2'),'GndHydL',ls=1.6)
    mod(CX0,175,CW,163); mod(CX0,8.5,CW,164.5)
    # =================================================================== captain's column
    mod(LX,1018,LW,114); x,y=A(1770,322); 
    x,y=A(1560,330); wiper(p,Xc(1690),Yc(335),'l'); K(1540,335,'RAIN\nRPLNT','','',O('rain-rplnt-l'),name='Pb_RainRplnt_l',act='momentary',tip="Captain's rain repellent"); x0,y0=LX,1018.; p.text(LX+LW/2,y0+7,'CALLS',2.6)
    cal=(('PURS','purs'),('FWD','fwd'),('MID','exit2'),('EXIT','exit2'),('AFT','aft'))
    for i,(l,k) in enumerate(cal): p.btn(LX+17+i*28.6,y0+24,15,12,l,None,O('call-'+k),name='Pb_Call_'+l.lower(),tip='CALL '+l,ls=2.,side='t',act='momentary')
    for i,(l,k) in enumerate((('MECH','mech'),('ALL','all'),('CAB REST' if a4 else 'REST','rest'),('EMER','emer'))):
        xx=LX+20+i*36.4
        if k!='emer': p.btn(xx,y0+52,15,12,l,None,O('call-'+k),name='Pb_Call_'+k,tip='CALL '+l,ls=2.,side='t',act='momentary')
        else: p.korry(xx,y0+52,l,'ON','CALL',w=15,h=14,prop=O('call-emer'),lit=[('t','ON','WHITE',O('call-emer'),.5,2)],name='Pb_Call_emer',tip='Emergency cabin call',ls=2.,guard='red')
    mod(LX,970,LW,46.5); p.text(LX+24,976,'RCDR',2.3); p.text(LX+96,976,'OXYGEN',2.3); on(1788,656,'GND CTL',O('rcdr'),'Rcdr',ls=1.9); K(1690,656,'MASK\nMAN ON','','',O('mask-man-on'),name='Pb_MaskMan',guard='red',ls=1.8,lab_dy=-13.6); K(1595,656,'PASSENGER','SYS','ON',None,[('f','SYS\nON','WHITE','sys/oxygen/pax-masks',.5,2)],name='Lt_PaxOxy',ls=1.8); K(1505,656,'CREW\nSUPPLY','','OFF',O('crew-oxy-off'),[OFF(O('crew-oxy-off'))],name='Pb_CrewOxy',ls=1.8)
    mod(LX,929.5,LW,39); p.text(LX+75,934.6,'GPWS',2.3)
    for px,l,pr,nm,f in((1788,'SYS','controls/surv-gpws-off','GpwsSys',None),(1694,'TERR',O('terr-off'),'GpwsTerr','sys/surv/terr-fault'),(1600,'G/S MODE','controls/surv-gs-off','GpwsGs',None),(1505,'FLAP MODE','controls/surv-flap-off','GpwsFlap',None)): K(px,788,l,'FAULT' if f or nm=='GpwsSys' else '','OFF',pr,[OFF(pr)]+([FLT(f)] if f else []),name='Pb_'+nm,ls=1.9)
    mod(LX,882,LW,46); p.text(LX+75,887.4,'EMER ELEC PWR',2.3); K(1788,910,'EMER GEN\nTEST','','',O('emer-gen-test'),name='Pb_EmerGenTest',ls=1.8,act='momentary',guard='black',lab_dy=-13.2); on(1690,910,'LAND\nRECOVERY',O('land-recovery'),'LandRec',col='WHITE',ls=1.8); K(1595,910,'EMER GEN','FAULT','',None,[FLT('sys/elec/emer-gen-fault')],name='Lt_EmerGen',ls=1.8); on(1505,910,'MAN ON',O('emer-gen-man-on'),'EmerGenMan',col='WHITE',ls=1.8,guard='red')
    mod(LX,833.5,LW,47); p.text(LX+75,838.8,'EVAC',2.3); K(1740,1043,'COMMAND','EVAC','ON',O('evac'),[('f','EVAC\nON','RED','cabin/evac-lamp',.5,2)],name='Pb_Evac',ls=2.,guard='red'); K(1640,1043,'HORN\nSHUT OFF','','',O('horn-off'),name='Pb_HornOff',ls=1.8,act='momentary'); tog(1535,1043,O('evac-capt-only'),'EvacCapt',None,('CAPT & PURS','CAPT'),(0,1),'EVAC command: from CAPT and PURS / CAPT only',ts=1.7,sz=.7)
    mod(LX,791.5,LW,40.5)
    for px,l,k in((1788,'INR TK\nSPLIT L','fuel-split-l'),(1690,'INR TK\nSPLIT R','fuel-split-r')): on(px,1180,l,O(k),k,col='WHITE',ls=1.7,guard='black')
    if a4: p.text(Xc(1550),796.5,'FUEL JETTISON',2.); on(1595,1180,'ARM',O('jett-arm'),'JettArm',col='WHITE',ls=1.8,guard='black'); K(1505,1180,'ACTIVE','OPEN','ON',O('jett-active'),[('b','ON','WHITE',O('jett-active'),.5,2),('t','OPEN','GREEN','sys/fuel/jett-kgps',.5,1e4)],name='Pb_JettActive',ls=1.8,guard='black')
    mod(LX,746.5,LW,43.5); p.text(LX+75,752,'F/CTL',2.3); fo(1788,1304,'TURB DAMP','turb-damp',ls=1.8); fo(1600,1304,'PRIM 1','prim-1','sys/fctl/prim1-fault'); fo(1505,1304,'SEC 1','sec-1','sys/fctl/sec1-fault')
    mod(LX,666,LW,79); p.text(LX+75,671.5,'APU FIRE',2.5); fire(p,*A(1650,1525),'APU','apu','sys/apu/fire',Xc(1650),[A(1505,1490)],w=0,y0=0); K(1795,1490,'TEST','','',O('fire-test'),name='Pb_ApuFireTest',tip='APU and ENG fire test',act='momentary',ls=2.1)
    mod(LX,529,LW,135); p.text(LX+75,535,'ADIRS',2.6)
    for l,px in(('1',1768),('3',1642),('2',1517)):
        K(px,1690,f'ADR {l}','FAULT','OFF',O(f'adr-{l}-off'),[OFF(O(f'adr-{l}-off')),('t','FAULT','AMBER',f'sys/adr-{l}-lamp',.5,2)],name=f'Pb_ADR{l}'); K(px,1888,f'IR {l}','FAULT','OFF',O(f'ir-{l}-off'),[OFF(O(f'ir-{l}-off'))],name=f'Pb_IrPb{l}',lab_dy=-10.2); x,y=A(px,1797); p.rotary(x,y,13.5,[(-52,'OFF',0),(0,'NAV',1),(52,'ATT',2)],f'controls/ir-{l}',f'Knob_IR{l}',ts=1.8,lr=11.8,tip=f'IR {l} mode selector',h=12)
    K(1642,1965,None,'','',None,[('f','ON BAT','AMBER','sys/adirs-on-bat',.5,2)],name='Lt_AdirsBat',w=18,h=9); fo(1517,1965,'GPS','gps',w=15,h=12,lab_dy=-8.6)
    mod(LX,488,LW,39.5); K(1768,2080,'ELT','','ON',O('elt'),[('b','ON','RED','sys/elt',.5,2)],name='Pb_Elt',guard='red'); p.text(LX+88,506,'EMERGENCY LOCATOR\nTRANSMITTER',2.)
    mod(LX,425,LW,61.5); spk(p,LX,296.,LW,'l',mod); reset(p,LX,157.,LW,1,mod); mod(LX,8.5,LW,147)
    # =================================================================== first officer's column
    mod(RX,1096,RW,36); wiper(p,Xc(355),1112.,'r'); p.btn(Xc(190),1114.,16,14,None,'RAIN\nRPLNT',O('rain-rplnt-r'),name='Pb_RainRplnt_r',act='momentary',tip="First officer's rain repellent")
    mod(RX,1050,RW,44.5); p.text(RX+(75 if a4 else 40),1055.6,'ENG MAN START',2.2)
    for n,px in zip(range(1,NE+1),(378,292,206,119) if a4 else (378,292)): on(px,435,str(n),O(f'man-start-{n}'),f'ManStart{n}',guard='black',ls=2.6,lab_dy=-11.6)
    if not a4:
        p.text(RX+110,1055.6,'ENG N1 MODE',2.2)
        for n,px in((1,206),(2,119)): on(px,435,str(n),O(f'n1-mode-{n}'),f'N1Mode{n}',col='WHITE',ls=2.6,lab_dy=-11.6)
    mod(RX,1004.5,RW,44); p.text(RX+75,1010,'VENTILATION',2.2); K(378,559,'AVNCS\nEXTRACT','FAULT','OVRD',O('vent-avnc'),[('b','OVRD','WHITE',O('vent-avnc'),.5,2),FLT('sys/vent/avnc-fault')],name='Pb_VentAvnc',ls=1.7); K(249,559,'GND COOL','FAULT','OFF',O('vent-cool'),[('b','OFF','WHITE',O('vent-cool'),.5,2),FLT('sys/vent/cool-fault')],name='Pb_VentCool',ls=1.8); K(119,559,'CAB FANS','FAULT','OFF',O('cab-fans-off'),[OFF(O('cab-fans-off')),FLT('sys/vent/fans-fault')],name='Pb_CabFans',ls=1.8)
    mod(RX,956,RW,47); p.text(RX+75,961.4,'CARGO SMOKE',2.2)
    for px,l,k in((378,'FWD AGENT','fwd'),(206,'AFT AGENT','aft')): K(px,716,l,'SMOKE','AGENT',O('smoke-'+k),[('t','SMOKE','RED','sys/smoke/'+k,.5,2)],name='Pb_Smk'+k,ls=1.7,guard='red',lab_dy=-13.)
    K(292,716,'DISCH','BTL 1','BTL 2',None,[('f','DISCH','AMBER','sys/smoke/bottle',-1,.5)],name='Lt_SmkDisch',ls=1.8,lab_dy=-13.); K(119,716,'TEST','','',O('smoke-test'),name='Pb_SmkTest',act='momentary',lab_dy=-13.)
    mod(RX,819.5,RW,135); p.text(RX+75,825.4,'CARGO AIR COND',2.4); temp(375,880,'FWD','temp-cargo-fwd'); temp(140,880,'BULK','temp-cargo'); x,y=A(378,990); p.rotary(x,y,13,[(-50,'OFF',0),(0,'NORM',1),(50,'MAX',2)],O('cargo-cooling'),'Knob_CargoCool',ts=1.7,lr=11.4,title='COOLING',titledy=16.4,tip='Forward cargo cooling',h=11); fo(119,990,'HOT AIR','cargo-hot-air',ls=1.9); fo(378,1106,'FWD ISOL VALVES','cargo-fwd','sys/cond/fwd-cargo-fault',ls=1.6); fo(249,1106,'AFT ISOL VALVES','cargo-aft',ls=1.6); fo(119,1106,'BULK ISOL VALVES','cargo-bulk','sys/cond/bulk-cargo-fault',ls=1.6)
    mod(RX,772,RW,46); p.text(RX+75,777.6,'F/CTL',2.3); fo(378,1248,'PRIM 2','prim-2','sys/fctl/prim2-fault'); fo(292,1248,'SEC 2','sec-2','sys/fctl/sec2-fault'); fo(119,1248,'PRIM 3','prim-3','sys/fctl/prim3-fault')
    mod(RX,687,RW,83.5); mod(RX,599,RW,86.5); rmp3(p,RX+1,687.); acp(p,RX+1,599.,3,live=False)
    mod(RX,539,RW,58.5); p.text(RX+34,545,'CVR',2.4); p.text(RX+108,545,'TCAS',2.4); K(378,1884,'TEST','','',O('cvr-test'),name='Pb_CvrTest',act='momentary',ls=1.9); K(292,1884,'ERASE','','',O('cvr-erase'),name='Pb_CvrErase',act='momentary',ls=1.9); p.put(boxuv(turned([(0,.2),(9,.2),(9,.8),(0,.8)],30),.041),RX+34,586,'grille'); fo(160,1884,'TCAS','tcas','sys/surv/tcas-fault',ls=1.9)
    mod(RX,491.5,RW,46); p.text(RX+75,497,'PAX SYS / HF',2.2)
    for px,l,k,f in((378,'PAX SYS','pax-sys',None),(292,'IFEC','ifec',None),(206,'CAB SMOKE',None,None),(119,'HF DATA\nLINK','hf-dl',None)):
        if k: fo(px,2060,l,k,ls=1.7)
        else: K(px,2060,l,'SMOKE','OFF',O('cab-smoke'),[OFF(O('cab-smoke')),('t','SMOKE','AMBER','sys/smoke/cabin',.5,2)],name='Pb_CabSmoke',ls=1.7)
    reset(p,RX,351.,RW,2,mod); mod(RX,280,RW,69.5); K(378,2660,'MLG BAY\nFIRE TEST','','',O('mlg-test'),name='Pb_MlgTest',ls=1.7,act='momentary'); K(249,2660,'NWS\nTOWING','FAULT','',None,[('t','FAULT','RED','sys/nws/tow-fault',.5,2)],name='Lt_NwsTow',ls=1.7); K(119,2660,'CKPT DOOR','OPEN','FAULT',None,[('t','OPEN','GREEN','sys/doors/cockpit-open',.5,2),('b','FAULT','AMBER','sys/doors/cockpit-fault',.5,2)],name='Lt_CkptDoor',ls=1.7)
    spk(p,RX,151.,RW,'r',mod); mod(RX,8.5,RW,141)
    p.pot(LX+116,454,14,'controls/light-ovhd','Knob_OvhdInteg','INTEG LT\nOVHD PNL',tip='Overhead panel integral lighting'); 
    # ---- plates with the front corners cut off
    from shapely.geometry import Polygon as PG
    cut=PG([(4,0),(W-4,0),(W-4,H-90.5),(491.5,H-2),(159.5,H-2),(4,H-90.5)]); CUT.append(np.array(cut.exterior.coords)[:-1])
    for x,y,w,h,scr,hol in MODS:
        q=PG([(x+.4,y+.4),(x+w-.4,y+.4),(x+w-.4,y+h-.4),(x+.4,y+h-.4)]).intersection(cut.buffer(-1.)); c=np.array(q.exterior.coords)[:-1]; full=q.area>w*h-2.2*(w+h)
        if full: p.module(x,y,w,h,scr,holes=hol)
        else:
            r=rounded_poly(c,1.5,n=5,ne=1) if len(c)<8 else c; p.put(prism(np.c_[r[:,0]-x-w/2,y+h/2-r[:,1]],-p.thick,0,bev=.7),x+w/2,y+h/2); 
            for a in((x+4.2,y+4.2),(x+w-4.2,y+4.2),(x+4.2,y+h-4.2),(x+w-4.2,y+h-4.2)):
                if q.buffer(-3.).contains(shapely.geometry.Point(a)): p.screw(*a)
    return p
CUT=[]
def fire(p,cx,cy,t,k,pr,ax,ag,w,y0):
    """guarded fire push-button with its squib buttons"""
    nm='Pb_Fire_'+t.replace(' ',''); p.bezel(cx,cy,27,21,2.,3.,mat='guard_red'); p.key(cx,cy,26,20,4.,node=nm,face=0x5A1512,well=.6); p.text(cx,cy-3.2,t,3.2,0xF0E4DC,glow=False); p.text(cx,cy+3.4,'PUSH',2.6,0xF0E4DC,glow=False); p.lit(cx,cy,24,18,f'{t}\nFIRE','RED',pr,.5,2,nm,4.1,parent=nm); anim(nm,'translate',-p.n,None,O('fire-'+k),factor=.004); ctl(nm,O('fire-'+k),'toggle',f'{t} FIRE push-button (guarded)'); p.guard(cx,cy,36,30,'red')
    for i,(x,y) in enumerate(ag,1): p.korry(x,y,f'AGENT {i}' if k!='apu' else 'AGENT','SQUIB','DISCH',w=15.5,h=15.5,prop=O(f'agent-{k}-{i}'),lit=[('t','SQUIB','WHITE',{'sum':[[O('fire-'+k),1.],['sys/fire/test',1.]]},.5,9),('b','DISCH','AMBER',{'sum':[[O(f'agent-{k}-{i}'),1.],['sys/fire/test',1.]]},.5,9)],name=f'Pb_Agent_{k}_{i}',tip=f'{t} fire extinguisher agent {i}',ls=2.)
def wiper(p,x,y,s):
    p.rotary(x,y,15,[(-75,'OFF',0),(-25,'INTMT',1),(25,'SLOW',2),(75,'FAST',3)],f'controls/wiper-{s}',f'Knob_Wiper_{s}',ts=1.9,lr=13.4,tip=("Captain's" if s=='l' else "First officer's")+' windshield wiper',h=13); p.text(x-19,y-9 if s=='l' else y-9,'WIPER',2.3,al='r') if s=='l' else p.text(x+19,y-9,'WIPER',2.3,al='l')
def spk(p,x0,y0,w,s,mod):
    """loudspeaker and reading light"""
    mod(x0,y0,w,127,False); x=x0+w/2+(-12 if s=='l' else 12); y=y0+62; p.rect(x-52,y-52,104,104,0x3A434B,4); c=[(44*np.cos(t),44*np.sin(t)) for t in np.linspace(0,2*np.pi,64,endpoint=False)]; p.put(prism(rr(104,104,5),0,3,bev=.8,holes=[c]),x,y,'panel_plain'); p.put(boxuv(prism(c,.2,.8),.041),x,y,'grille'); [p.screw(x+i*46,y+j*46,2.,3.) for i in(-1,1) for j in(-1,1)]
    x=x0+(w-19 if s=='l' else 19); p.pot(x,y0+100,12,f'controls/light-map-{s}',f'Knob_Map_{s}','READING\nLT',tip='Reading light'); p.put(turned([(0,0),(13,0),(13,3),(11,7),(9,7.6),(9,4),(0,4)],36),x,y0+48,'black_plastic'); p.put(turned([(0,4.2),(8.8,4.2),(7,6.4),(0,7.4)],30),x,y0+48,'lens_reading')
RST=(('PRIM','prim'),('SEC','sec'),('FCDC','fcdc'),('FMGEC','fms'),('FCU','afs'),('DMC','cds'),('FWC','fws'),('ADR','adr'),('IR','ir'),('EGPWS','aess'),('ATC','atc'),('RMP','rmp'),('LGCIU','lgers'),('BSCU','brk'),('SFCC','sfcc'),('CIDS','cids'),('BMC','bmc'))
def reset(p,x0,y0,w,n,mod):
    mod(x0,y0,w,138); p.text(x0+w/2,y0+7,'RESET',2.6)
    for i in range(30):
        c,r=i%6,i//6; bx,by=x0+15+c*23.8,y0+22+r*23.; live=i<17
        if live: t,k=RST[i]; rp=O(f'rst-{k}-{n}'); nm=f'Pb_Rst_{k}_{n}'
        else: t,nm=('SPARE',None) 
        p.put(turned([(0,0),(5.4,0),(5.4,1),(4.2,1.4),(0,1.4)],20),bx,by,'metal_dark'); p.put(turned([(0,.2),(2.5,.2),(2.5,2.4),(3.8,2.6),(3.8,6.6),(3.1,7.4),(0,7.4)],20),bx,by,'black_plastic' if live else 'metal_dark',nm)
        if live: p.put(turned([(0,.1),(2.6,.1),(2.6,2.1),(0,2.1)],14),bx,by,'white_paint',nm); anim(nm,'translate',p.n,None,rp,factor=.0045); ctl(nm,rp,'toggle',f'{t} {n} reset: pull = off, push = restart'); p.text(bx,by+10.4,f'{t} {n}',1.8)
def rmp3(p,x0,y0):
    """third radio management panel (no display in the contract: switched off)"""
    X=lambda x: x0+x; Y=lambda y: y0+y
    for x,t in((36,'ACTIVE'),(111,'STBY / CRS')): p.rect(X(x)-29.5,Y(7.5),59,25,0x0A0C0E,1); p.put(prism(rr(59.4,25.4,1.8),-1,1.7,bev=.4,holes=[rr(56,22,.8)]),X(x),Y(20),'black_gloss'); p.put(flat_rect(56,22,.4),X(x),Y(20),'black_gloss'); p.text(X(x),Y(4.6),t,2.)
    for i,t in enumerate(('VHF1','VHF2','VHF3')): p.btn(X(13+i*15),Y(41),13,9.5,None,t,None)
    for i,t in enumerate(('HF1','HF2','AM')): p.btn(X(13+i*15),Y(55),13,9.5,None,t,None)
    p.knob(X(110),Y(56),27,'ring',None,h=8.); p.knob(X(110),Y(56),17,'flute',None,h=17); p.toggle(X(138),Y(70),None,None,None,('ON','OFF'),(0,1),ts=1.9,sz=.6,side='l')
    for i,t in enumerate(('NAV','VOR','LS','MLS','ADF','BFO')): p.btn(X(12.5+i*12.6),Y(73),10.4,9,None,t,None)
def housing():
    """frame around the panel and the skirt up to the ceiling lining"""
    n=np.cross(OVH_V,[0,1.,0]); o=np.array(OVH_O); P=lambda x,y,z=0.: o+np.array([0,1.,0])*x*.001+OVH_V*y*.001+n*z*.001; c=CUT[0]; g=Polygon(c); f=lambda d,r: np.array(shapely.geometry.polygon.orient(g.buffer(d,join_style=1,quad_segs=5)).exterior.coords)[:-1]
    out,inn=f(15,0),f(1.5,0); R=np.stack([[0,1.,0],OVH_V,n],1)*.001
    k=lambda q: q if Polygon(q).exterior.is_ccw else q[::-1]
    fr=_g.prism(k(out),-9,5,bev=3.5,holes=[k(inn)[::-1]]).xf(R,o); tadd('trim_grey',fr,11.); add('black_plastic',_g.prism(k(f(8,0)),-10.,-7.).xf(R,o))
    for a in(1,-1): tri=[(W/2+a*t[0],t[1]) for t in((-W/2+7.,1137.5),(-W/2+155.5,1137.5),(-W/2+155.5,1217.))]; tadd('trim_grey',_g.prism(k(np.array(tri)),-6.,-.6,bev=.8).xf(R,o),11.)      # blank corners in front of the side columns
    q=dens3(k(out),40); ctr=np.array([W/2,H/2]); rings=[]
    from overhead import clampin
    import overhead as _ov
    for t in np.linspace(0,1,9): off=(q-ctr)/np.linalg.norm(q-ctr,axis=1,keepdims=True)*(24*np.sin(t*np.pi/2)**1.4); b=q+off; rings.append(np.array([clampin(P(x,y,-7.),P(x,y,-7.-(150+60*max(0.,1-y/500.))*t),.066) for x,y in b]))
    G=np.stack(rings,1); m=grid(G,cu=True); s=np.sign(((m.P-P(W/2,H/2,-60))*m.N).sum(1).mean()); m=m if s>0 else m.flip(); tadd('trim_grey',m,11.); return P
def dens3(p,step): p=np.asarray(p,float); o=[]; [o.extend((p[i]+(p[(i+1)%len(p)]-p[i])*t) for t in np.linspace(0,1,max(1,int(np.ceil(np.linalg.norm(p[(i+1)%len(p)]-p[i])/step))),endpoint=False)) for i in range(len(p))]; return np.array(o)
