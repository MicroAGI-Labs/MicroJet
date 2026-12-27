"""777 overhead panels: four columns, mostly square switches with lit legends.  Panel coordinates mm as read when looking up: x to the right, y = 0 at the rear edge, growing towards the windshield; the front edge is bowed (outer columns end further aft)."""
from lay777 import *
C1,C2,C3,C4=2.,151.,300.,449.; W=148.
FY=lambda x: float(np.interp(x,[0,OVH_W*.25,OVH_W*.5,OVH_W*.75,OVH_W],[OVH_H-OVH_CUT[0],OVH_H-OVH_CUT[1],OVH_H,OVH_H-OVH_CUT[1],OVH_H-OVH_CUT[0]]))   # front edge
OF=dict(ts=1.6,ls=1.75,sz=.74); BAR=0x2A241F
def head(p,x,y,t,h=2.1): p.text(x,y,t,h)
def frontmod(p,x0,y0):
    """last panel of a column: its lower edge follows the bow"""
    xs=np.linspace(x0,x0+W,5); p.poly_mod([(x0,y0),(x0+W,y0)]+[(x,FY(x)-2) for x in xs[::-1]],[(x0+4.4,y0+4.6),(x0+W-4.4,y0+4.6),(x0+4.4,FY(x0+4.4)-7),(x0+W-4.4,FY(x0+W-4.4)-7)],r=1.4)
on=lambda pr: ('ON','WHITE',pr,-.5,.5)                                       # legend of a switch whose property counts OFF = 1
def off(p,x,y,pr,name,label,tip,low,up_='ON',**k): p.sq(x,y,pr,name,label,tip,(up_,'WHITE',pr,-.5,.5),low,values=(1,0),labels=('OFF',up_),**k)
def demand(p,x,y,sysn,name,t,tip):
    """OFF / AUTO / ON selector of a demand pump: two properties"""
    a,b=O(f'hyd-{sysn}-elec-off'),O(f'hyd-{sysn}-elec-on'); p.sel(x,y,[(-50,'OFF',0),(0,'AUTO',1),(50,'ON',2)],a,'HydDem_'+name,tip,d=14,ts=1.5,lr=10.8); anims[-1].update(prop={'sum':[[b,1.],[a,-2.]]},table=[[-2,-50.],[-1,-50.],[0,0.],[1,50.]]); controls[-1].update(action='toggle',tooltip=tip+': left button = AUTO / OFF, right button = AUTO / ON',values=[0,1],labels=['AUTO','OFF'],alt=b)
# ------------------------------------------------------------------------------------------------ column 1
def left(p):
    X=lambda x: C1+x; p.mod(C1,3,W,66); k='controls/ir-1'; p.sq(X(40),41,k,'Adiru','ADIRU','ADIRU: inertial reference ON / OFF',('ON','WHITE',k,.5,3),('ON BAT','AMBER',LT('irs-dc-1')),labels=('OFF','ON')); k='b/x/tac-off'; off(p,X(108),41,k,'Tac','THRUST ASYM\nCOMP','THRUST ASYM COMP: rudder help after an engine failure AUTO / OFF',('OFF','AMBER',k,.5,2),'AUTO')
    p.mod(C1,71,W,58); head(p,X(74),76.5,'PRIMARY FLIGHT COMPUTERS',1.9); p.tog(X(52),106,'b/x/pfc-disc','Pfc',None,('DISC','AUTO'),(1,0),'PRIMARY FLIGHT COMPUTERS: AUTO / DISC (direct control)',guard='black',closed=0,**OF); p.ann(X(104),106,28,12,'DISC','AMBER',{'sum':[['b/x/pfc-disc',1.]]},'PfcDisc')
    p.mod(C1,131,W,270,screws=4); head(p,X(74),137,'ELECTRICAL',2.2); g=lambda n: O(f'gen-{n}-off')
    off(p,X(40),165,O('ifec-off'),'IfePass','IFE / PASS\nSEATS','IFE/PASS SEATS power',('OFF','AMBER',O('ifec-off'))); off(p,X(108),165,O('galley-off'),'CabUtil','CABIN /\nUTILITY','CABIN/UTILITY power',('OFF','AMBER',O('galley-off')))
    off(p,X(26),204,O('bat-1-off'),'Battery','BATTERY','BATTERY switch',('OFF','AMBER',O('bat-1-off'))); a='controls/apu-master'; p.sel(X(74),208,[(-50,'OFF',0),(0,'ON',1),(50,'START',2)],a,'ApuSel','APU',d=19,ts=1.7,lr=13.6); anims[-1].update(prop={'sum':[[a,1.],['controls/apu-start',.1],['controls/press/Knob_ApuSel',10.]]},table=[[0,-50.],[.1,-50.],[1,0.],[1.1,0.],[10,-50.],[10.1,-50.],[11,0.],[11.1,50.]]); controls[-1].update(action='toggle',tooltip='APU selector: left button = ON / OFF, right button = START',values=[0,1],labels=['OFF','ON'],alt='controls/apu-start'); p.text(X(74),188,'APU',1.9); p.ann(X(74),225.4,24,8.6,'FAULT','AMBER',LT('apu-fault'),'ApuFault'); off(p,X(122),204,O('apu-gen-off'),'ApuGen','APU GEN','APU generator',('OFF','AMBER',LT('apu-gen-off')))
    e='controls/ext-power'; p.sq(X(56),251,'b/x/ext-power-2','ExtPwrSec','SECONDARY','EXT PWR SECONDARY: second ground connection',('ON','WHITE','b/x/ext-power-2',.5,2),('AVAIL','GREEN',{'sum':[[LT('ground-power'),1.],['b/x/ext-power-2',-1.]]}),labels=('OFF','ON'),ls=1.6); p.sq(X(92),251,e,'ExtPwrPrim','PRIMARY','EXT PWR PRIMARY: ground power on the buses',('ON','WHITE',e,.5,2),('AVAIL','GREEN',{'sum':[[LT('ground-power'),1.],[e,-1.]]}),labels=('OFF','ON'),ls=1.6); p.text(X(74),233.6,'EXT PWR',1.7)
    b=O('bus-tie-off')
    for i,x in enumerate((26,122)): off(p,X(x),258,b,'BusTie'+'LR'[i],'BUS TIE\n'+'LR'[i],f'BUS TIE {"LR"[i]}: AUTO / ISLN (both ties act together)',('ISLN','AMBER',b,.5,2),'AUTO')
    y=296.; p.path((X(17),y),(X(35),y),w=.8); p.text(X(74),y-3.5,'GEN CTRL',1.8)
    for i,x in enumerate((26,122)):
        n=i+1; s='LR'[i]; off(p,X(x),y,g(n),'Gen'+s,s,f'GEN CTRL {s}: engine generator',('OFF','AMBER',LT(f'gen-off-{n}')),ls=2.2); p.path((X(x),y+10),(X(x),y+30),w=.7); k=O(f'drive-{n}-disc'); p.sq(X(x),y+44,k,'DriveDisc'+s,None,f'DRIVE DISC {s}: disconnects the generator drive (cannot be connected again in flight)',('DISC','WHITE',k,.5,2),('DRIVE','AMBER',LT(f'drive-{n}')),lid='clear',labels=('NORM','DISC')); p.text(X(x),y+59.5,'DRIVE DISC',1.6)
        k=f'b/x/backup-gen-{n}-off'; x2=(58,90)[i]; off(p,X(x2),y+24,k,'BackupGen'+s,s,f'BACKUP GEN {s}: second generator of the engine',('OFF','AMBER',k,.5,2),ls=2.)
    p.text(X(74),y+37,'BACKUP GEN',1.7)
    p.rect(X(16),370,116,22,BAR,1); p.text(X(74),381,'777-300ER\nMAX OPERATING ALTITUDE 43 100 FT',1.7,0xE6E4DA,glow=False)
    frontmod(p,C1,403); wiper(p,X(84),440,'l')
def wiper(p,x,y,s):
    p.sel(x,y+4,[(-80,'OFF',0),(-30,'INT',1),(30,'LOW',2),(80,'HIGH',3)],f'controls/wiper-{s}','Wiper_'+s,('Left' if s=='l' else 'Right')+' windshield wiper',d=20,ts=1.7,lr=14.); p.text(x,y-25.,f'{s.upper()} WIPER',2.); q=x+(-54 if s=='l' else 54); p.push(q,y+5,16,13,None,f'b/x/washer-{s}','Washer_'+s,('Left' if s=='l' else 'Right')+' windshield WASHER',label='WASHER',side='t',ls=1.6,face=0x1C1E21)
# ------------------------------------------------------------------------------------------------ column 2
def midleft(p):
    X=lambda x: C2+x; p.mod(C2,3,W,62); p.text(X(28),11,'EMER LIGHTS',1.7); p.tog(X(28),40,'b/emer-lights-off','EmerExit',None,('OFF','ARMED','ON'),(1,0,-1),'EMER LIGHTS: OFF / ARMED / ON',guard='black',closed=0,ts=1.5,sz=.7); k=O('svce-int'); p.sq(X(80),40,k,'ServInt','SERV\nINTPH','SERV INTPH: service interphone',('ON','WHITE',k,.5,2),None,labels=('OFF','ON')); k=O('mask-man-on'); p.sq(X(120),40,k,'PassOxy','PASS\nOXYGEN','PASS OXYGEN: drops the passenger masks',('ON','AMBER',LT('pass-oxy')),None,lid='black',labels=('NORM','ON'))
    p.mod(C2,67,W,46); head(p,X(74),72.5,'WINDOW HEAT',1.9)
    for i,(x,t,pr) in enumerate(((21,'L SIDE','b/x/window-heat-ls-off'),(56,'L FWD','b/window-heat-off'),(92,'R FWD','b/window-heat-off'),(127,'R SIDE','b/x/window-heat-rs-off'))): off(p,X(x),96,pr,f'WindowHeat{i+1}',t,f'WINDOW HEAT {t}'+(' (both forward windows together)' if 'FWD' in t else ''),('INOP','AMBER',{'sum':[[LT(f'window-ovht-{i+1}'),1.],[pr,1.]]}),ls=1.6)
    p.mod(C2,115,W,44); k=O('rat-man-on'); p.sq(X(60),141,k,'Rat','RAM AIR TURBINE','RAM AIR TURBINE: extends the turbine (stays out until landing)',('PRESS','GREEN',LT('rat-pressure')),('UNLKD','AMBER',LT('rat-unlocked')),lid='black',labels=('STOWED','OUT'))
    p.mod(C2,161,W,140,screws=3); head(p,X(74),167,'HYDRAULIC',2.2); p.text(X(74),176,'PRIMARY PUMPS',1.7)
    for i,(x,t,pr,lp,tp) in enumerate(((21,'L ENG',O('hyd-g-eng1-off'),LT('eng-hyd-1'),'L ENG: engine pump of the left system'),(56,'C1 ELEC',O('hyd-y-elec-off'),LT('hyd-elec-2'),'C1 ELEC: pump of the centre system'),(92,'C2 ELEC','b/hyd/c2-elec-off',{'sum':[['b/hyd/c2-elec-off',1.]]},'C2 ELEC: second electric pump of the centre system'),(127,'R ENG',O('hyd-b-eng2-off'),LT('eng-hyd-2'),'R ENG: engine pump of the right system'))): off(p,X(x),200,pr,f'HydPrim{i+1}',t,'PRIMARY hydraulic pump '+tp,('FAULT','AMBER',lp),ls=1.7)
    p.path((X(12),214),(X(136),214),w=.5); p.text(X(74),220.5,'DEMAND PUMPS',1.7)
    demand(p,X(21),252,'g','L','L ELEC','DEMAND hydraulic pump L ELEC'); demand(p,X(127),252,'b','R','R ELEC','DEMAND hydraulic pump R ELEC')
    for x,k,t in((56,'c1-air','C1 AIR'),(92,'c2-air','C2 AIR')): p.sel(X(x),252,[(-50,'OFF',0),(0,'AUTO',1),(50,'ON',2)],'b/hyd/'+k,'HydDem_'+k,f'DEMAND hydraulic pump {t}: OFF / AUTO / ON',d=14,ts=1.5,lr=10.8)
    for x,t,k,s_ in((21,'L ELEC','hyd-elec-1','g'),(56,'C1 AIR',None,''),(92,'C2 AIR',None,''),(127,'R ELEC','hyd-elec-3','b')): p.text(X(x),229.5,t,1.7); p.ann(X(x),272,22,9,'FAULT','AMBER',{'sum':[[LT(k),1.],[O(f'hyd-{s_}-elec-on'),1.],[O(f'hyd-{s_}-elec-off'),1.]]} if k else LT('hyd-low-2'),'DemFault_'+t.replace(' ','_'),mn=1.5 if k else .5)
    p.text(X(74),290,'L          C          R',2.)
    p.mod(C2,303,W,52); p.text(X(74),309,'PASS SIGNS',1.9)
    for x,k,n,t in((38,'controls/no-mobile','NoElec','NO ELECTRONICS'),(110,'controls/seat-belts','Belts','SEAT BELTS')): p.sel(X(x),338,[(-50,'OFF',0),(0,'AUTO',1),(50,'ON',2)],k,n,t+' sign: OFF / AUTO / ON',d=15,ts=1.6,lr=11.4); p.text(X(x),317.5,t,1.6)
    p.mod(C2,357,W,102,screws=3); D=dict(d=14,ls=1.6); p.dim(X(26),382,'controls/light-ovhd','OvhdLight','OVHD / CB',tip='OVHD/CB: lettering of the overhead panels',**D); p.dim(X(74),382,'controls/light-fcu','GsPanel','GLARESHIELD\nPNL',tip='GLARESHIELD PNL: windows of the mode control panel',**D); p.dim(X(122),382,'controls/light-console-l','GsFlood','GLARESHIELD\nFLOOD',tip='GLARESHIELD FLOOD: light on the mode control panel',**D); p.dim(X(26),430,'controls/light-dome','Dome','DOME',tip='DOME light',**D)
    k='b/lights-storm'; p.sq(X(60),431,k,'Storm','STORM','STORM: all flood lights at full brightness',('ON','WHITE',k,.5,2),None,labels=('OFF','ON'),ls=1.6,w=15,h=13); p.dim(X(94),430,'b/x/master-bright','MasterBright','MASTER\nBRIGHT',tip='MASTER BRIGHT: brightness of all panels together; press = on / off',**D); controls[-1]['push']='b/x/master-bright-on'; p.tog(X(130),429,'controls/ann-light','IndLights','IND LTS',('TEST','BRT','DIM'),(2,0,1),'INDICATOR LIGHTS: TEST / BRT / DIM',ts=1.5,ls=1.6,sz=.66)
    frontmod(p,C2,461); p.text(X(74),467,'LANDING',2.)
    for x,t in((30,'L'),(76,'NOSE'),(122,'R')): p.tog(X(x),496,'controls/light-landing','Landing'+t,t,('OFF','ON'),(0,1),f'LANDING light {t} (all landing lights together)',**OF)
# ------------------------------------------------------------------------------------------------ column 3
def midright(p):
    X=lambda x: C3+x; p.mod(C3,3,W,104,screws=3); p.text(X(44),9,'CARGO FIRE',1.9)
    for x,s in((25,'fwd'),(62,'aft')): k=O('smoke-'+s); p.sq(X(x),34,k,'CargoArm_'+s,s.upper()+' ARM',f'CARGO FIRE ARM {s.upper()}: selects the hold and shuts its air; DISCH releases the extinguisher',(s.upper(),'RED',LT(f'cargo-fire-{s}')),('ARMED','WHITE',k,.5,2),labels=('NORM','ARMED'),ls=1.6)
    nm=p.push(X(44),62,17,14.6,None,'b/x/cargo-disch','CargoDisch','CARGO FIRE DISCH: releases the extinguisher into the armed hold',face=OFFCAP,label='DISCH',side='l'); p.lamp(X(44),62,15.4,8,'DISCH','AMBER',LT('cargo-bottle'),.5,99,'CargoDisch',3.07,nm); p.push(X(28),88,16,11,None,'b/fire-test','FireTest','FIRE/OVHT TEST: fire warnings of engines, APU and cargo',act='momentary',label='FIRE/OVHT TEST',side='t',ls=1.6,face=0x1C1E21); [p.ann(X(68),84+i*9.8,24,8.6,t,'AMBER',k,n) for i,(t,k,n) in enumerate((('SQUIB','b/x/squib-fail','Squib'),('DET FAIL',LT('cargo-det-fault'),'CargoDet')))]
    from ped737 import knob_loft
    cx,cy=X(115),50.; pr=O('fire-apu'); nd='FireHandle_APU'; p.text(cx,9,'APU',2.1); p.rect(cx-26,cy-18,52,36,0x101214,4); p.rect(cx-26,cy-18,52,36,LEG,4,.45,True); p.put(join([slab(9,9,-20,16,2,.5),turned([(0,0),(12,0),(12,2),(9,3),(0,3)],24)]),cx,cy,'metal_dark',nd); p.put(knob_loft(46.,[(12,6,0,.86),(14,9,0,.98),(22,10.6,0,1.),(32,10,0,1.),(37,7,0,.93)]),cx,cy,'lever_black',nd); m=flat_rect(24,9,37.2); m.UV=LIT.cell('APU','FRED',24,9.); p.put(slab(26,11,36.6,37.1,2,.1),cx,cy,'handle_dark',nd); p.put(m,cx,cy,'legend_lit','Lit_'+nd,parent=nd); anim('Lit_'+nd,'visible',prop=LT('fire-apu'),min=.5,max=99); a=O('agent-apu-1')
    anim(nd,'translate',p.n,None,pr,factor=.024); anim(nd,'rotate',-p.n,p.P(cx,cy),a,table=[[0,0.],[1,40.]]); ctl(nd,pr,'toggle','APU fire switch: pull / push back',labels=['IN','PULLED'],values=[0,1]); e=nd+'_1'; p.put(slab(8,15,14,33.5,3.6,1.8,cx=20.5),cx,cy,'lever_black',e,parent=nd); p.put(slab(4,1.2,33.45,33.7,.4,0,cx=20.5),cx,cy,'white_paint',e); ctl(e,a,'toggle','APU fire switch: turn = extinguisher bottle (after pulling)',labels=['','DISCHARGED'],values=[0,1]); p.text(cx,24,'DISCH',1.6); p.ann(cx,84,28,10,'BTL DISCH','AMBER',LT('bottle-apu'),'BottleApu')
    p.mod(C3,109,W,88,screws=2); head(p,X(74),115,'ENGINE',2.2)
    for i,x in enumerate((26,122)):
        n=i+1; s='LR'[i]; k=O(f'n1-mode-{n}'); p.sq(X(x),143,k,'Eec'+s,'EEC MODE\n'+s,f'EEC MODE {s}: NORM / ALTN',('NORM','WHITE',k,-.5,.5),('ALTN','AMBER',k,.5,9),lid='clear',labels=('NORM','ALTN'),ls=1.6)
        p.sel(X((40,108)[i]),180,[(-52,'START',0),(0,'NORM',1),(52,'CONT',2)],f'b/start-{n}',f'Start{n}',f'START/IGNITION {s}: START (springs back) / NORM / CONT',d=17,ts=1.6,lr=12.4)
    p.text(X(74),163,'START / IGNITION',1.7); p.text(X(20),184,'L',2.3); p.text(X(128),184,'R',2.3); k='b/x/autostart-off'; off(p,X(74),143,k,'Autostart','AUTOSTART','AUTOSTART: start sequence by the engine controller ON / OFF',('OFF','AMBER',k,.5,2),ls=1.7)
    p.mod(C3,199,W,66,screws=2); head(p,X(74),204.5,'FUEL JETTISON',2.); a,v=O('jett-arm'),O('jett-active')
    for x,s in((22,'L'),(126,'R')): p.sq(X(x),237,v,'JettNozzle'+s,'NOZZLE\n'+s,f'FUEL JETTISON NOZZLE {s}: opens the valves (both nozzles together, with ARM)',('ON','WHITE',v,.5,2),('VALVE','AMBER',{'sum':[[v,1.],[a,-1.]]}),lid='black',labels=('OFF','ON'),ls=1.6)
    p.sq(X(57),237,a,'JettArm','ARM','FUEL JETTISON ARM',('ARMED','WHITE',a,.5,2),('FAULT','AMBER','b/x/jett-fault'),labels=('OFF','ARMED'),ls=1.7); p.turn(X(92),239,'b/fuel/remain-kg','FuelRemain','FUEL TO REMAIN: fuel left after the jettison (kg)',500,[8000,145000],d=15,h=13,fac=.012); p.text(X(92),222,'FUEL TO\nREMAIN',1.6); p.text(X(82),252,'DECR',1.4); p.text(X(103),252,'INCR',1.4)
    p.mod(C3,267,W,116,screws=3); head(p,X(74),272.5,'FUEL',2.2); f=lambda k: (O(f'fuel-{k}-off'),LT(f'fuel-{k}'))
    p.path((X(21),292),(X(127),292),w=.8); p.path((X(21),340),(X(127),340),w=.8); p.path((X(21),292),(X(21),366),w=.8); p.path((X(127),292),(X(127),366),w=.8); [p.path((X(x),318),(X(x),340),w=.8) for x in(56,92)]
    for y,k,t in((292,'controls/fuel-xfeed','FWD'),(340,O('xfeed-b'),'AFT')): p.rect(X(74)-15,y-12.6,30,25,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(X(74)-15,y-12.6,30,25),p.paint(0)); p.sq(X(74),y,k,'Crossfeed'+t,None,f'CROSSFEED {t}: valve between the left and the right manifold',('ON','WHITE',k,.5,2),('VALVE','AMBER','b/x/xfeed-fault-'+t.lower()),labels=('CLOSED','OPEN'),w=16,h=13.6); p.text(X(74),y-10.8,'CROSSFEED '+t,1.5)
    for x,k,n,t in((56,'ctr-l','CtrL','L'),(92,'ctr-r','CtrR','R')): pr,lp=f(k); off(p,X(x),316,pr,'Pump'+n,None,f'CENTER PUMP {t}',('PRESS','AMBER',lp),w=16,h=13.6); p.text(X(x+(-11 if t=='L' else 11)),316,t,2.,al='r' if t=='L' else 'l')
    p.text(X(74),316,'CTR\nPUMPS',1.5)
    for x,s in((21,'l'),(127,'r')):
        for y,q in((318,'fwd'),(362,'aft')): pr,lp=f(f'{s}-{q}'); off(p,X(x),y,pr,f'Pump{s.upper()}{q}',None,f'{"LEFT" if s=="l" else "RIGHT"} main tank pump {q.upper()}',('PRESS','AMBER',lp),w=16,h=13.6); p.text(X(x+(11.5 if s=='l' else -11.5)),y+(4 if q=='fwd' else 0),q.upper(),1.5,al='l' if s=='l' else 'r')
    p.text(X(74),364,'L MAIN          R MAIN',1.7)
    p.mod(C3,385,W,50); p.text(X(74),390,'ANTI-ICE',2.)
    for x,k,n,t in((26,'controls/anti-ice-wing','WingAi','WING'),(74,'controls/anti-ice-eng','EngAi1','L ENGINE'),(122,'controls/anti-ice-eng2','EngAi2','R ENGINE')): p.sel(X(x),420,[(-50,'OFF',0),(0,'AUTO',.25),(50,'ON',1)],k,n,f'ANTI-ICE {t}: OFF / AUTO / ON',d=15,ts=1.6,lr=11.4); p.text(X(x),399.5,t,1.7)
    p.mod(C3,437,W,34,screws=2)
    for x,k,n in((20,'beacon','BEACON'),(56,'nav','NAV'),(92,'logo','LOGO'),(128,'wing','WING')): k='controls/light-'+k; p.sq(X(x),458,k,'Lt'+n,n,f'{n} lights',('ON','WHITE',k,.5,2),None,labels=('OFF','ON'),w=16,h=12.6,ls=1.7)
    frontmod(p,C3,473); p.text(X(38),478,'RWY TURNOFF',1.6)
    for x,k,t,tp in((22,'turnoff','L','RUNWAY TURNOFF light L (both together)'),(54,'turnoff','R','RUNWAY TURNOFF light R (both together)'),(90,'taxi','TAXI','TAXI light'),(124,'strobe','STROBE','STROBE lights')): p.tog(X(x),505,'controls/light-'+k,'Ext_'+t,t,('OFF','ON'),(0,1),tp,ts=1.5,ls=1.6,sz=.66)
# ------------------------------------------------------------------------------------------------ column 4
def right(p):
    X=lambda x: C4+x; p.mod(C4,3,W,154,screws=3); head(p,X(74),9,'AIR CONDITIONING',2.1)
    k='b/x/equip-cool-ovrd'; p.sq(X(26),33,k,'EquipCool','EQUIP\nCOOLING','EQUIP COOLING: AUTO / OVRD',('AUTO','WHITE',k,-.5,.5),('OVRD','AMBER',{'sum':[[k,1.],[LT('equip-cooling'),1.]]}),labels=('AUTO','OVRD'),ls=1.6); k='b/x/gasper-off'; off(p,X(66),33,k,'Gasper','GASPER','GASPER: fan of the passenger air outlets',None,ls=1.6)
    p.text(X(113),18,'RECIRC FANS',1.6)
    for x,t,k in((99,'UPPER',O('cab-fans-off')),(127,'LOWER','b/x/recirc-lwr-off')): off(p,X(x),35,k,'Recirc'+t,t,f'RECIRC FANS {t}',None,ls=1.5)
    p.dim(X(26),76,O('temp-ckpt'),'TempCkpt','FLT DECK TEMP',tip='FLT DECK TEMP',rng=(-1,1),lo='C',hi='W',d=15,ls=1.6); p.dim(X(86),76,O('temp-cabin'),'TempCabin','CABIN TEMP',tip='CABIN TEMP: master temperature selector',rng=(-1,1),lo='C',hi='W',d=15,ls=1.6); p.push(X(127),75,15,12,None,'b/x/air-cond-reset','AirReset','AIR COND RESET: brings back an air conditioning pack that shut itself down, once it has cooled for 30 seconds',label='AIR COND\nRESET',side='t',ls=1.5,face=0x1C1E21)
    for i,x in enumerate((26,122)): n=i+1; k=O(f'pack-{n}-off'); off(p,X(x),114,k,'Pack'+'LR'[i],f'{"LR"[i]} PACK',f'{"LR"[i]} PACK: AUTO / OFF',('OFF','AMBER',LT(f'pack-off-{n}')),'AUTO',ls=1.8)
    p.text(X(74),101,'TRIM AIR',1.7)
    for i,x in enumerate((60,88)): k=O(f'hot-air-{i+1}-off'); off(p,X(x),117,k,'TrimAir'+'LR'[i],'LR'[i],f'TRIM AIR {"LR"[i]}',('FAULT','AMBER',LT('trim-air-off') if i==0 else {'sum':[[k,1.]]}),ls=1.8)
    p.path((X(26),126),(X(26),146),w=.8); p.path((X(122),126),(X(122),146),w=.8); p.text(X(74),146,'L                    R',2.)
    p.mod(C4,159,W,122,screws=3); head(p,X(74),165,'BLEED AIR',2.1); p.path((X(20),194),(X(128),194),w=.8); p.path((X(26),186),(X(26),252),w=.8); p.path((X(122),186),(X(122),252),w=.8); p.path((X(74),194),(X(74),242),w=.8)
    for x,t,k,vals,lp in((50,'L','b/x/isln-l',(0,1),None),(98,'R','b/x/isln-r',(0,1),None)): p.rect(X(x)-9.4,184,18.8,21,ck.PAN); p.sq(X(x),194,k,'Isln'+t,f'{t} ISLN',f'ISLN VALVE {t}: AUTO / CLOSED',('AUTO','WHITE',k,-.5,.5),('CLOSED','AMBER',k,.5,2),labels=('AUTO','CLOSED'),w=16,h=13.6,ls=1.6)
    k=O('xbleed'); p.sq(X(74),222,k,'IslnC','C ISLN','ISLN VALVE C: AUTO / OPEN / CLOSED',('AUTO','WHITE',k,.5,1.5),('CLOSED','AMBER',k,-.5,.5),act='set',values=(1,2,0),labels=('AUTO','OPEN','CLOSED'),side='l',w=16,h=13.6,ls=1.6); p.lamp(X(74),222-3.4,14.4,5.8,'OPEN','GREEN',k,1.5,3,'IslnC_open',2.28,'Pb_IslnC')
    for i,x in enumerate((26,122)): n=i+1; k=O(f'bleed-{n}-off'); off(p,X(x),254,k,'Bleed'+'LR'[i],None,f'ENGINE BLEED {"LR"[i]}',('OFF','AMBER',LT(f'bleed-off-{n}'))); p.text(X(x),268,f'{"LR"[i]} ENG',1.8)
    k='controls/apu-bleed'; p.sq(X(74),252,k,'BleedApu',None,'APU BLEED: AUTO / OFF',('AUTO','WHITE',k,.5,2),('OFF','AMBER',k,-.5,.5),labels=('OFF','AUTO')); p.text(X(74),266,'APU',1.8)
    p.mod(C4,283,W,118,screws=3); head(p,X(74),289,'PRESSURIZATION',2.1); m_,v=O('cab-vs-man'),O('cab-vs'); p.text(X(56),298,'OUTFLOW VALVE',1.7)
    for x,s in((28,'FWD'),(78,'AFT')): off(p,X(x),318,m_,'Outflow'+s,s,f'OUTFLOW VALVE {s}: AUTO / MAN (both valves together)',('MAN','AMBER',m_,.5,2),'AUTO',ls=1.7); p.tog(X(x),359,v,'OutflowMan'+s,'MANUAL',('OPEN','','CLOSE'),(1,0,-1),f'OUTFLOW VALVE {s} by hand (with MAN): left button CLOSE, right button OPEN',spring=True,**OF)
    p.turn(X(123),334,'controls/ldg-elev-ft','LdgAlt','LDG ALT: altitude of the landing airport; press = from the flight plan / by hand',50,[-1000,14000],d=17,h=14,fac=2.4,push=O('ldg-elev-man')); p.text(X(123),316,'LDG ALT',1.8); p.text(X(123),350,'PULL ON\nDECR   INCR',1.4)
    frontmod(p,C4,403); wiper(p,X(64),440,'r')
def forward():
    p=BP('overhead',OVH_O,(0,1,0),-OVH_V*-1.,OVH_W,OVH_H,7.,ts=1.65); left(p); midleft(p); midright(p); right(p); xs=np.linspace(2,OVH_W-2,17); q=np.array([(2,1),(OVH_W-2,1)]+[(x,FY(x)-1) for x in xs[::-1]]); q=np.c_[q[:,0]-OVH_W/2,OVH_H/2-q[:,1]]; q=q if Polygon(q).exterior.is_ccw else q[::-1]; p.put(prism(q,-9.,-6.4),OVH_W/2,OVH_H/2,'black_plastic'); return p
# ------------------------------------------------------------------------------------------------ aft: maintenance and circuit breaker panel
WORDS=('IGN L','VLV','CONT','IND','XMTR','PUMP','LTS','FAN','ADIRU','TCAS','XPDR','VHF C','NAV R','AIMS','CDU','ELMS','GPWS','DFDAC','HEAT','TEMP','OXY','PSEU','PFC','MCP','SATCOM','CVR','FIRE','DET','WARN')
def aft():
    p=BP('ovhd_aft',AFT_O,(0,1,0),-AFT_V*-1.,AFT_W,AFT_H,5.,ts=1.6); r=np.random.default_rng(777)
    p.mod(2,3,297,128,screws=3); p.text(150,9,'FLIGHT CONTROL HYDRAULIC VALVE POWER',2.); p.text(80,18,'WING',1.8); p.text(222,18,'TAIL',1.8)
    for j,s in enumerate(('wing','tail')):
        for i,t in enumerate('LCR'): k=f'b/x/fc-valve-{s}-{t.lower()}-off'; x=36+j*142+i*44; p.tog(x,60,k,f'FcValve_{s}_{t}',t,('SHUTOFF','NORM'),(1,0),f'FLIGHT CONTROL HYDRAULIC VALVE POWER {s.upper()} {t}: NORM / SHUT OFF (on the ground)',guard='red',closed=0,**OF); p.ann(x,102,28,10,'VALVE\nCLOSED','AMBER',{'sum':[[k,1.]]},f'FcValve_{s}_{t}')
    p.mod(301,3,297,62,screws=2); p.text(450,9,'CARGO TEMP SELECT',2.)
    for x,t,k in((345,'FWD',O('temp-cargo-fwd')),(420,'AFT',O('temp-cargo')),(495,'BULK','b/x/temp-bulk')): p.dim(x,42,k,'TempCargo'+t,t,tip=f'CARGO TEMP SELECT {t}',rng=(-1,1),lo='LOW',hi='HIGH',d=15,ls=1.8)
    p.tog(562,41,'b/x/towing-power','TowPower','TOWING PWR',('OFF','BATT'),(0,1),'TOWING POWER: battery power for the brakes while the aircraft is towed',**OF)
    p.mod(301,67,297,64,screws=2)
    for i,(x,t,k,tp) in enumerate(((330,'EEC MAINT L\nPOWER','b/x/eec-maint-1','EEC MAINT POWER left (ground test)'),(388,'EEC MAINT R\nPOWER','b/x/eec-maint-2','EEC MAINT POWER right (ground test)'),(446,'APU MAINT\nPOWER','b/x/apu-maint','APU MAINT POWER (ground test)'))): p.tog(x,106,k,f'Maint{i+1}',t,('NORM','TEST'),(0,1),tp,guard='black',closed=0,ts=1.5,ls=1.5,sz=.66)
    k=O('elt'); p.tog(504,106,k,'Elt','ELT',('ARM','ON'),(0,1),'Emergency locator transmitter: ARM / ON',guard='red',closed=0,ts=1.5,ls=1.8,sz=.66); p.ann(532,102,20,9,'ON','AMBER',{'sum':[[k,1.]]},'EltOn'); p.push(568,82,16,11,None,O('cvr-test'),'CvrTest','VOICE RECORDER: test',label=None,face=0x1C1E21); p.text(568,72.5,'CVR TEST',1.5); p.push(568,110,16,11,None,O('cvr-erase'),'CvrErase','VOICE RECORDER: erase (parked, brake set)',face=0x1C1E21); p.text(568,100,'CVR ERASE',1.5); p.text(568,120.5,'HOLD 2 SEC',1.2)
    # stall warning and lamp test of the simulator, then rows of circuit breakers
    p.mod(2,133,297,62,screws=2); p.text(50,139,'STICK SHAKER',1.7); p.tog(50,170,'b/stall-warn-off','StallCb',None,('OFF','ON'),(1,0),'Stall warning (circuit breaker of the simulation: silences the stick shaker)',guard='red',closed=0,ts=1.5,sz=.66); p.push(120,170,17,13,None,'b/lights-test','LampTest','Lamp test: all lights',label='LAMP TEST',side='t',face=0x1C1E21); p.push(185,170,17,13,None,'controls/to-config','ToConfig','Take-off configuration check: sounds the warning if something is not set',label='T/O CONFIG\nCHECK',side='t',ls=1.6,face=0x1C1E21); p.push(250,170,17,13,None,O('call-all'),'CabinCall','Chime at all cabin stations',label='ALL CALL',side='t',face=0x1C1E21)
    p.mod(301,133,297,62,screws=2); p.rect(320,142,259,44,BAR,1); p.text(449.5,164,'EMERGENCY ESCAPE ROPES UNDER THE COVERS\nBESIDE THE WINDOWS',2.,0xE6E4DA,glow=False)
    cap=turned([(0,.2),(4.6,.2),(4.6,2.2),(3.,2.6),(3.,6.8),(2.4,7.4),(0,7.4)],9); caps=[]; marks=[]; p.mod(2,197,596,200,screws=4)
    for i,(x0,t) in enumerate(((12,'ELECTRICAL'),(208,'LEFT  STANDBY  RIGHT'),(404,'ENGINE  FUEL  AIR'))):
        p.text(x0+94,204,t,2.); p.box(x0,209,186,182,lw=.35)
        for a in range(8):
            for b in range(5):
                x,y=x0+15+a*22.4,230+b*35.
                if r.random()<.10: continue
                p.text(x,y-9.,WORDS[int(r.integers(len(WORDS)))],1.15); q=cap.copy(); q.P=q.P+[x-300,297-y,0]; caps.append(q); m=flat_rect(2.2,1.6,7.45); m.P=m.P+[x-300,297-y,0]; marks.append(m)
    p.put(join(caps),300,297,'black_plastic'); p.put(join(marks),300,297,'white_paint'); p.put(slab(AFT_W,AFT_H,-9.,-6.4,1,0),AFT_W/2,AFT_H/2,'black_plastic'); return p
def build(): forward(); aft()
