"""757 / 767 overhead panels: four columns (inertial units and hydraulics; electrics and lights; engines and fuel; air), behind them the maintenance panel and the circuit breakers.
Panel coordinates mm as read when looking up: x to the right, y = 0 at the rear edge, growing towards the windshield."""
from lay757 import *
import ovh777 as Q,gauges as G; use(Q)
from ovh777 import FY,on,off,demand,OF,BAR,WORDS
W=157.2; C1,C2,C3,C4=2.,161.,320.,479.
def front(p,x0,w,y0):
    xs=np.linspace(x0,x0+w,7); p.poly_mod([(x0,y0),(x0+w,y0)]+[(x,FY(x)-2) for x in xs[::-1]],[(x0+4.4,y0+4.6),(x0+w-4.4,y0+4.6),(x0+4.4,FY(x0+4.4)-7),(x0+w-4.4,FY(x0+w-4.4)-7)],r=1.4)
RUN=lambda q: {'sum':[['sys/elec/dc',1.],[q,-1.]]}                              # lamp of a pump that does not run
lt=lambda q: {'sum':(q['sum'] if isinstance(q,dict) else [[q,1.]])+[['b/lights-test',1.]]}     # also lit by the lamp test
# ------------------------------------------------------------------------------------------------ column 1
def col1(p):
    X=lambda x: C1+x; w_,h_=6.2,9.; hs=[G.chole(X(32),19,w_,h_,3),G.chole(X(82),19,w_,h_,3)]; p.mod(C1,3,W,84,screws=2,holes=hs); p.rect(X(7),10,100,18,0x0A0B0D,1.5); p.text(X(57),7.,'INERTIAL REFERENCE SYSTEM DISPLAY',1.25)
    for x,nm,q,t in((32,'IrsTk','att/track-true-deg','TK'),(82,'IrsGs','vel/gs-kt','GS')): G.counter(p,X(x),19,w_,h_,nm,q,(100,10,1),999.,cont=False,col=0xFFB040); p.text(X(x-16),19,t,1.7,WHT)
    p.sel(X(24),58,[(-75,'TK/GS',0),(-25,'PPOS',1),(25,'WIND',2),(75,'HDG',3)],'b/x/irs-dspl','IrsDspl','DSPL SEL of the inertial display (this simulator shows track and ground speed in every position)',d=13,ts=1.35,lr=10.6); p.text(X(24),74,'DSPL SEL',1.5); p.sel(X(74),58,[(-45,'L',0),(0,'C',1),(45,'R',2)],'b/x/irs-sys','IrsSys','SYS DSPL: inertial unit whose figures are shown L / C / R',d=13,ts=1.6,lr=10.6); p.text(X(74),74,'SYS DSPL',1.5)
    for i,t in enumerate(('1','N\n2','3','W\n4','H\n5','E\n6','7','S\n8','9','ENT','0','CLR')): p.pk(X(117+(i%3)*14.4),17.5+(i//3)*17.,12.4,13.4,t,'b/x/isdu-'+t.split('\n')[-1].lower(),'Isdu_'+t.split('\n')[-1],'Key '+t.replace('\n',' / ')+' of the inertial display (position entry goes through the control display units)',ts=2.4)
    p.mod(C1,89,W,58); p.text(X(78),94.5,'IRS MODE SELECTORS',1.7)
    for x,s,k in((28,'L','controls/ir-1'),(78.5,'C','controls/ir-3'),(129,'R','controls/ir-2')): p.sel(X(x),121,[(-80,'OFF',0),(-28,'ALIGN',.6),(28,'NAV',1),(80,'ATT',2)],k,'Irs_'+s,f'IRS mode selector {s}: OFF / ALIGN / NAV / ATT',d=16,ts=1.45,lr=12.); p.text(X(x),136,s,2.2)
    p.ann(X(53.5),139,26,8.,'ON BAT','AMBER',lt(LT('irs-dc-1')),'IrsBat'); p.ann(X(104),139,26,8.,'ALIGN','WHITE',{'sum':[[LT('irs-align-1'),1.],[LT('irs-align-2'),1.]]},'IrsAlign')
    p.mod(C1,149,W,42); p.text(X(78),154.5,'YAW DAMPER',1.9)
    for x,t,k in((40,'L','controls/yaw-damper-off'),(116,'R','b/x/yaw-damper-r-off')): off(p,X(x),172,k,'YawDamper'+t,t,f'YAW DAMPER {t}',('INOP','AMBER',lt(k)),ls=2.,side='l')
    # ---- hydraulics
    p.mod(C1,193,W,174,screws=3); p.text(X(78),198.5,'HYDRAULIC',2.2); p.text(X(78),206.5,'L                         C                         R',2.2)
    for i,x in enumerate((21,78.5,136)): n=i+1; p.ann(X(x),215,32,8.6,'SYS PRESS','AMBER',lt(LT(f'hyd-low-{n}')),f'HydPress{n}'); p.ann(X(x),225.4,32,8.6,'QTY','AMBER',lt(LT(f'hyd-qty-{n}')),f'HydQty{n}'); p.ann(X(x),235.8,32,8.6,'RSVR OVHT','AMBER',lt(LT(f'hyd-ovht-{n}')),f'HydOvht{n}')
    p.text(X(78),246,'PRIMARY PUMPS',1.6)
    for i,(x,t,pr,lp,tp) in enumerate(((19,'L ENG',O('hyd-g-eng1-off'),LT('eng-hyd-1'),'L ENG: engine pump of the left system'),(59,'C 1 ELEC',O('hyd-y-elec-off'),RUN('sys/hyd/c1-run'),'C 1 ELEC: pump of the centre system'),(98,'C 2 ELEC','b/hyd/c2-elec-off',RUN('sys/hyd/c2-run'),'C 2 ELEC: second electric pump of the centre system'),(138,'R ENG',O('hyd-b-eng2-off'),LT('eng-hyd-2'),'R ENG: engine pump of the right system'))): off(p,X(x),267,pr,f'HydPrim{i+1}',t,'PRIMARY hydraulic pump '+tp,('PRESS','AMBER',lt(lp),.5,9),ls=1.6)
    p.path((X(10),281),(X(147),281),w=.5); p.text(X(78),287,'DEMAND PUMPS' if not Z7 else 'ELECTRIC PUMPS',1.6)
    for x,s,t,n in((21,'g','L ELEC',1),(136,'b','R ELEC',3)): demand(p,X(x),320,s,'LR'[n==3],None,f'{"DEMAND" if not Z7 else "ELECTRIC"} hydraulic pump {t}'); p.text(X(x),297.5,t,1.6); a_,b_=O(f'hyd-{s}-elec-off'),O(f'hyd-{s}-elec-on'); p.ann(X(x),340,24,8.6,'PRESS','AMBER',{'sum':[[LT(f'hyd-elec-{n}'),1.],[b_,1.],[a_,1.],['b/lights-test',2.]]},f'DemPress{n}',mn=1.5)
    if Z7: k='b/hyd/ptu'; p.sq(X(78.5),320,k,'Ptu','PTU','PTU: power transfer unit, left system driven by the right one',('ON','WHITE',k,.5,2),('PRESS','AMBER',lt('b/lt/hyd-ptu')),labels=('OFF','ON'))
    else: p.sel(X(78.5),320,[(-50,'OFF',0),(0,'AUTO',1),(50,'ON',2)],'b/hyd/c1-air','HydDem_c1-air','DEMAND hydraulic pump C AIR: OFF / AUTO / ON',d=14,ts=1.5,lr=10.8); p.text(X(78.5),297.5,'C AIR',1.6); p.ann(X(78.5),340,24,8.6,'PRESS','AMBER',lt(LT('hyd-c1-air')),'DemPress2')
    p.text(X(78),357,'SYSTEM PRESSURES: STATUS PAGE',1.25)
    p.mod(C1,369,W,46); p.text(X(78),374.5,'ELEC ENG CONT',1.8)
    for i,x in enumerate((40,116)): n=i+1; k=O(f'n1-mode-{n}'); p.sq(X(x),397,k,f'Eec{n}','LR'[i],f'ELECTRONIC ENGINE CONTROL {"LR"[i]}: ON / OFF',('ON','WHITE',k,-.5,.5),('INOP','AMBER',lt(k)),lid='clear',labels=('ON','OFF'),side='l',ls=2.)
    front(p,C1,W,417); p.sel(X(100),468,[(-80,'OFF',0),(-30,'INT',1),(30,'LOW',2),(80,'HIGH',3)],'controls/wiper-l','Wiper_l','Left windshield wiper',d=20,ts=1.7,lr=14.); p.text(X(100),440,'L WIPER',2.); p.push(X(40),468,16,13,None,'b/x/washer-l','Washer_l','Left windshield WASHER',label='L WASHER',side='t',ls=1.6,face=0x1C1E21)
# ------------------------------------------------------------------------------------------------ column 2
def col2(p):
    X=lambda x: C2+x; p.mod(C2,3,W,62); k=O('bat-1-off'); p.sq(X(32),39,k,'Battery','BATTERY','BATTERY switch',('ON','WHITE',k,-.5,.5),('OFF','AMBER',k),up=1.6,values=(0,1),labels=('ON','OFF'),lid='black',ls=1.8); p.ann(X(76),30,26,9.,'DISCH','AMBER',lt(LT('bat-discharge')),'BatDisch'); p.ann(X(76),44,26,9.,'STBY OFF','AMBER',lt(LT('standby-pwr-off')),'StbyOff')
    p.sel(X(122),43,[(-55,'OFF',0),(0,'AUTO',1),(55,'BAT',-1)],'b/elec/stby-sel','StbyPower','STANDBY POWER: OFF / AUTO / BAT',d=17,ts=1.7,lr=12.6); p.text(X(122),13,'STANDBY POWER',1.7)
    # ---- electrics
    p.mod(C2,67,W,224,screws=4); p.text(X(78),72.5,'ELECTRICAL',2.2); xl,xr=30.,127.; k='controls/ext-power'; a=O('apu-gen-off')
    p.path((X(xl),104),(X(xl),262),w=.8); p.path((X(xr),104),(X(xr),262),w=.8); p.path((X(xl),119),(X(xr),119),w=.8); p.path((X(56),100),(X(56),119),w=.8); p.path((X(101),100),(X(101),119),w=.8)
    p.sq(X(56),96,a,'ApuGen','APU GEN','APU generator',('ON','WHITE',a,-.5,.5),('OFF','AMBER',lt(LT('apu-gen-off'))),values=(1,0),labels=('OFF','ON'),ls=1.6); p.sq(X(101),96,k,'ExtPwr','EXT PWR','EXT PWR: ground power on the buses',('AVAIL','WHITE',{'sum':[[LT('ground-power'),1.],[k,-1.]]}),('ON','WHITE',k,.5,2),labels=('OFF','ON'),ls=1.6); b=O('bus-tie-off')
    for i,(x,s) in enumerate(((xl,'L'),(xr,'R'))):
        n=i+1; sg=1 if i==0 else -1; al='l' if i==0 else 'r'; bx=lambda y,h: (p.rect(X(x)-11,y-h/2,22,h,ck.PAN),p.e.drawRect(skia.Rect.MakeXYWH(X(x)-11,y-h/2,22,h),p.paint(0))); bx(141,20); off(p,X(x),141,b,'BusTie'+s,None,f'BUS TIE {s}: AUTO / ISLN (both ties act together)',('ISLN','AMBER',b,.5,2),'AUTO'); p.text(X(x+sg*13),141,'BUS TIE',1.6,al=al)
        bx(162,13); p.ann(X(x),162,28,9.,'BUS OFF','AMBER',lt(LT(f'bus-off-{n}')),'BusOff'+s); p.text(X(x+sg*17),162,f'{s} MAIN\nBUS',1.5,al=al); k=(O('galley-off'),O('ifec-off'))[i]; bx(184,20); off(p,X(x),184,k,'Utility'+s,None,f'UTILITY BUS {s}: galley and cabin power of the {"left" if i==0 else "right"} side',('OFF','AMBER',k)); p.text(X(x+sg*13),184,'UTILITY\nBUS',1.5,al=al)
        k=O(f'gen-{n}-off'); bx(213,20); off(p,X(x),213,k,'Gen'+s,None,f'GEN CONT {s}: engine generator',('OFF','AMBER',lt(LT(f'gen-off-{n}')))); p.text(X(x+sg*13),213,'GEN\nCONT',1.6,al=al); k=O(f'drive-{n}-disc'); bx(250,22); p.sq(X(x),250,k,'DriveDisc'+s,None,f'GEN DRIVE DISC {s}: disconnects the generator drive (cannot be connected again in flight)',('DISC','WHITE',k,.5,2),('DRIVE','AMBER',lt(LT(f'drive-{n}'))),lid='clear',labels=('NORM','DISC')); p.text(X(x+sg*15),250,'DRIVE\nDISC',1.6,al=al); p.text(X(x),272,s,2.8); p.text(X(x),281,'GEN DRIVE',1.4)
    p.text(X(78),226,'HYD GEN',1.5); p.ann(X(78),237,24,9.,'VAL','AMBER',lt('b/x/hyd-gen-val'),'HydGen')
    # ---- APU
    p.mod(C2,293,W,54); a='controls/apu-master'; p.sel(X(50),324,[(-50,'OFF',0),(0,'ON',1),(50,'START',2)],a,'ApuSel','APU',d=19,ts=1.7,lr=13.6); anims[-1].update(prop={'sum':[[a,1.],['controls/apu-start',.1],['controls/press/Knob_ApuSel',10.]]},table=[[0,-50.],[.1,-50.],[1,0.],[1.1,0.],[10,-50.],[10.1,-50.],[11,0.],[11.1,50.]]); controls[-1].update(action='toggle',tooltip='APU selector: left button = ON / OFF, right button = START',values=[0,1],labels=['OFF','ON'],alt='controls/apu-start')
    p.text(X(50),300.5,'APU',2.1); p.ann(X(116),312,30,10.,'RUN','WHITE','sys/apu/running','ApuRun'); p.ann(X(116),328,30,10.,'FAULT','AMBER',lt(LT('apu-fault')),'ApuFault')
    # ---- lights of the flight deck
    p.mod(C2,349,W,62); D=dict(d=13.5,ls=1.5)
    for x,k,nm,t,tp in((22,'controls/light-ovhd','OvhdLight','OVERHEAD\nPANEL','OVERHEAD PANEL: lettering of the overhead panels'),(60,'controls/light-fcu','GsPanel','GLARESHIELD\nPANEL','GLARESHIELD PANEL: windows of the mode control panel'),(98,'controls/light-console-l','GsFlood','GLARESHIELD\nFLOOD','GLARESHIELD FLOOD: light on the mode control panel'),(136,'controls/light-dome','Dome','DOME','DOME light')): p.dim(X(x),384,k,nm,t,tip=tp,**D)
    k='b/lights-storm'; p.sq(X(79),402,k,'Storm',None,'STORM: all flood lights at full brightness',('STORM','WHITE',k,.5,2),low=False,labels=('OFF','ON'),w=19,h=9.)
    # ---- outside lights in front
    front(p,C2,W,413)
    for x,t,k,nm,tp in((20,'L','landing','LdgL','LANDING light L (all landing lights together)'),(45,'NOSE','landing','LdgNose','LANDING lights NOSE (all landing lights together)'),(70,'R','landing','LdgR','LANDING light R (all landing lights together)'),(98,'L','turnoff','TurnL','RUNWAY TURNOFF light L (both together)'),(120,'R','turnoff','TurnR','RUNWAY TURNOFF light R (both together)'),(142,'TAXI','taxi','Taxi','TAXI light')): p.tog(X(x),462,'controls/light-'+k,nm,t,('OFF','ON'),(0,1),tp,**OF)
    p.text(X(45),424,'LANDING',2.); p.text(X(109),424,'RWY TURNOFF',1.7); p.text(X(78),500,'LIGHTS',1.8)
# ------------------------------------------------------------------------------------------------ column 3
def col3(p):
    X=lambda x: C3+x; p.mod(C3,3,W,58); p.text(X(27),10,'EMER LIGHTS',1.6); p.tog(X(27),37,'b/emer-lights-off','EmerExit',None,('OFF','ARMED','ON'),(1,0,-1),'EMER LIGHTS: OFF / ARMED / ON',guard='black',closed=0,ts=1.4,sz=.66); k=O('mask-man-on'); p.sq(X(80),40,k,'PassOxy','PASS OXY','PASS OXY: drops the passenger masks',('ON','AMBER',LT('pass-oxy')),None,lid='black',up=1.6,labels=('NORM','ON')); k=O('svce-int'); p.sq(X(128),40,k,'ServInt','SERV INTPH','SERVICE INTERPHONE: jacks outside the aircraft',('ON','WHITE',k,.5,2),None,labels=('OFF','ON'))
    p.mod(C3,63,W,76,screws=2); k=O('rat-man-on'); p.sq(X(28),98,k,'Rat','RAM AIR\nTURBINE','RAM AIR TURBINE: extends the turbine (stays out until landing)',('PRESS','GREEN',LT('rat-pressure')),('UNLKD','AMBER',lt(LT('rat-unlocked'))),lid='black',up=1.6,labels=('STOWED','OUT')); p.text(X(103),68.5,'DOORS, FLIGHT CONTROLS, PROBES',1.35)
    for i,(t,q) in enumerate((('ENTRY DOORS',LT('door-entry')),('CARGO DOORS',LT('door-cargo')),('EMER DOORS','b/x/door-emer'),('ACCESS DOORS','b/x/door-access'),('SPOILERS',LT('fc-low-1')),('RUDDER RATIO',LT('fc-low-2')),('SPEED BRAKES',LT('speedbrake-ext')),('AUTO SPDBRK',LT('speedbrake-dna')),('MACH TRIM' if Z7 else 'AIL LOCKOUT',LT('mach-trim-fail')),('PROBE HEAT','b/probe-heat-off'))): p.ann(X(79+(i%2)*47),78.5+(i//2)*12.2,44,10.,t,'AMBER',lt(q),'Ann_'+t.replace(' ',''))
    # ---- engine start
    p.mod(C3,141,W,66); p.text(X(78),146.5,'ENG START',2.)
    for i,x in enumerate((32,125)): n=i+1; pr=f'b/start-{n}'; p.sel(X(x),181,[(-84,'GND',0),(-42,'AUTO',1),(0,'OFF',1.2),(42,'CONT',2),(84,'FLT',3)],pr,f'Start{n}',f'ENG START {"LR"[i]}: GND (springs back) / AUTO / OFF / CONT / FLT',d=17,ts=1.5,lr=12.6); p.text(X(x),194.5,'LR'[i],2.4); p.ann(X(x),202,26,7.6,'VALVE','AMBER',lt(LT(f'start-valve-{n}')),f'StartValve{n}')
    p.sel(X(78.5),181,[(-50,'1',-1),(0,'BOTH',0),(50,'2',1)],'b/x/ign','Ign','IGNITION: igniter 1 / BOTH / 2',d=13,ts=1.6,lr=10.4); p.text(X(78.5),160,'IGNITION',1.5)
    # ---- jettison (767) or voice recorder (757)
    p.mod(C3,209,W,50)
    if Z7:
        p.text(X(78),214.5,'VOICE RECORDER',1.9); p.push(X(28),238,16,12,None,O('cvr-test'),'CvrTest','VOICE RECORDER: test',label='TEST',side='t',ls=1.6,face=0x1C1E21); p.push(X(68),238,16,12,None,O('cvr-erase'),'CvrErase','VOICE RECORDER: erase (parked, brake set)',label='ERASE',side='t',ls=1.6,face=0x1C1E21); p.dial(X(104),238,8.,2.,glass=False); [p.line([(X(104)+a*4.6,242),(X(104)+a*3.,233)],WHT,.5) for a in(-1,0,1)]; p.put(turned([(3.2,0),(7.,0),(7.,2.2),(6.,3.2),(3.2,3.2)],20),X(134),238,'metal_dark'); p.put(turned([(0,.2),(3.2,.2),(3.2,.4),(0,.4)],14),X(134),238,'black_gloss'); p.text(X(134),249,'HEADSET',1.4)
    else:
        a,v=O('jett-arm'),O('jett-active'); p.text(X(78),214.5,'FUEL JETTISON',1.9); p.turn(X(30),238,'b/fuel/remain-kg','FuelRemain','FUEL TO REMAIN: fuel left after the jettison (kg)',1000,[4000,70000],d=14,h=13,fac=.02); p.text(X(30),224.,'TO REMAIN',1.4)
        for x,s in((66,'L'),(94,'R')): p.sq(X(x),240,v,'JettNozzle'+s,None,f'NOZZLE {s}: opens the jettison valves (both together, with the selector ON)',('ON','WHITE',v,.5,2),('VALVE','AMBER',{'sum':[[v,1.],[a,-9.]]}),lid='black',labels=('OFF','ON'),w=15,h=12.); p.text(X(x+(-11.5 if s=='L' else 11.5)),240,s,1.9)
        p.text(X(80),224.,'NOZZLE',1.4); p.sel(X(130),240,[(-35,'OFF',0),(35,'ON',1)],a,'JettSel','FUEL JETTISON selector: OFF / ON',d=14,ts=1.7,lr=11.)
    # ---- fuel
    p.mod(C3,261,W,152,screws=3,holes=[(X(78.5),281,62,24)]); p.text(X(78),265.5,'FUEL',2.1); p.win(X(78.5),281,62,24,'OVH_FUEL',(512,256),(0,.1,1,.9)); f=lambda k: (O(f'fuel-{k}-off'),LT(f'fuel-{k}')); k='controls/fuel-xfeed'; y1,y2,y3=316.,347.,391.
    p.path((X(26),y1),(X(131),y1),w=.9); [p.path((X(x),y1),(X(x),y2),w=.9) for x in(26,131)]; p.rect(X(78.5)-11,y1-10,22,20,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(X(78.5)-11,y1-10,22,20),p.paint(0)); p.sq(X(78.5),y1,k,'Xfeed',None,'CROSSFEED valve: connects the left and the right fuel manifold',('OPEN','WHITE',k,.5,2),('VALVE','AMBER',lt('b/x/xfeed-fault')),labels=('CLOSED','OPEN')); p.text(X(78.5),y1+14,'CROSSFEED',1.7)
    for x,s in((26,'l'),(131,'r')):
        for y,q in((y1,'aft'),(y2,'fwd')): pr,lp=f(f'{s}-{q}'); p.rect(X(x)-11,y-10,22,20,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(X(x)-11,y-10,22,20),p.paint(0)); off(p,X(x),y,pr,f'Pump_{s}_{q}',None,f'{"Left" if s=="l" else "Right"} main tank pump {q.upper()}',('PRESS','AMBER',lt(lp))); p.text(X(x+(13 if s=='l' else -13)),y+(9. if q=='aft' else 0),q.upper(),1.7,al='l' if s=='l' else 'r')
        p.text(X(x),y2+15,('L' if s=='l' else 'R')+' MAIN',1.8)
    p.ann(X(78.5),344,40,9.6,'FUEL CONFIG','AMBER',{'sum':[[LT('fuel-low'),1.],[LT('fuel-imbal'),1.],['b/lights-test',1.]]},'FuelConfig'); p.line([(X(6),370),(X(151),370)],LEG,.35); p.text(X(78.5),376,'CTR PUMPS',1.7)
    for x,s in((52,'l'),(105,'r')): pr,lp=f('ctr-'+s); off(p,X(x),y3,pr,'Pump_ctr_'+s,s.upper(),f'Centre tank pump {s.upper()}',('PRESS','AMBER',lt(lp)),side='l' if s=='l' else 'r',ls=2.)
    p.text(X(78.5),406,'QUANTITIES X 1000 KG',1.3)
    # ---- anti-ice, signs
    p.mod(C3,415,W,48); p.text(X(78),420.5,'ANTI-ICE',1.9)
    for x,t,k,nm,vl in((26,'WING','controls/anti-ice-wing','WingAi','b/x/wing-valve'),(82,'L ENG','controls/anti-ice-eng','EngAi1','b/x/eng-ai-valve-1'),(126,'R ENG','controls/anti-ice-eng2','EngAi2','b/x/eng-ai-valve-2')): p.sq(X(x),446,k,nm,t,t+' ANTI-ICE',('ON','WHITE',k,.5,2),('VALVE','AMBER',lt(vl)),labels=('OFF','ON'),ls=1.7)
    front(p,C3,W,465); p.text(X(56),471,'PASS SIGNS',1.8)
    for x,k,n,t in((32,'controls/no-mobile','NoSmoke','NO SMOKING'),(82,'controls/seat-belts','Belts','SEAT BELTS')): p.sel(X(x),508,[(-50,'OFF',0),(0,'AUTO',1),(50,'ON',2)],k,n,t+' sign: OFF / AUTO / ON',d=16,ts=1.6,lr=12.); p.text(X(x),484,t,1.6)
    p.line([(X(108),468),(X(108),548)],LEG,.35); p.tog(X(133),502,'controls/ann-light','IndLights','IND LTS',('TEST','BRT','DIM'),(2,0,1),'INDICATOR LIGHTS: TEST / BRT / DIM',ts=1.5,ls=1.6,sz=.66); p.push(X(133),538,15,11,None,'b/lights-test','LampTest','Lamp test: all lights while pressed',label='LAMP TEST',side='t',ls=1.4,face=0x1C1E21)
# ------------------------------------------------------------------------------------------------ column 4
def col4(p):
    X=lambda x: C4+x; p.mod(C4,3,W,46); p.text(X(78),8.5,'WINDOW HEAT',1.9)
    for i,(x,t,pr) in enumerate(((21,'L SIDE','b/x/window-heat-ls-off'),(59,'L FWD','b/window-heat-off'),(97,'R FWD','b/window-heat-off'),(135,'R SIDE','b/x/window-heat-rs-off'))): off(p,X(x),32,pr,f'WindowHeat{i+1}',t,f'WINDOW HEAT {t}'+(' (both forward windows together)' if 'FWD' in t else ''),('INOP','AMBER',lt(pr)),ls=1.6)
    # ---- cabin altitude
    h=(X(56),117,38,9.5); p.mod(C4,51,W,150,screws=3,holes=[h]); p.text(X(78),56.5,'CABIN ALTITUDE CONTROL',2.)
    G.smallgauge(p,X(29),80,17.5,'CabAlt','sys/press/cabin-alt-ft',(0,5000,10000,15000),(-130,-43,43,130),'CAB ALT\nFT X 1000',('0','5','10','15'),red=[(10000,15000)]); G.smallgauge(p,X(78.5),80,17.5,'CabDiff','sys/press/diff-psi',(0,2,4,6,8,10),(-130,-78,-26,26,78,130),'DIFF PRESS\nPSI',('0','2','4','6','8','10'),red=[(8.8,10)]); G.smallgauge(p,X(128),80,17.5,'CabRate','sys/press/cabin-vs-fpm',(-2000,-1000,0,1000,2000),(-190,-140,-90,-40,10),'RATE\nFPM X 1000',('2','1','0','1','2'))
    m_,v,s_=O('cab-vs-man'),O('cab-vs'),O('press-valve-sel'); p.win(*h,'OVH_PRESS',(512,128)); p.text(X(56),108.4,'LDG ALT',1.6); p.turn(X(22),120,'controls/ldg-elev-ft','LdgAlt','LDG ALT: altitude of the landing airport',50,[-1000,14000],d=15,h=14,fac=2.4,push=O('ldg-elev-man')); p.text(X(22),108.,'LDG ALT',1.4); k=O('ldg-elev-man'); p.sq(X(56),132,k,'LdgAltSw',None,'LDG ALT source: from the flight plan (AUTO) or by hand with the knob (MAN)',('AUTO','WHITE',k,-.5,.5),('MAN','WHITE',k,.5,2),labels=('AUTO','MAN'),w=17,h=12.)
    p.dim(X(22),146,'b/x/cab-rate','CabRateLim',None,tip='AUTO RATE: limit of the cabin rate of climb (mark = 500 ft/min)',d=13,lo='MIN',hi='MAX'); p.text(X(22),134.6,'AUTO RATE',1.35)
    p.sel(X(112),131,[(-45,'AUTO 1',0),(0,'AUTO 2',1),(45,'MAN',2)],s_,'PressSel','MODE SELECT: left button = AUTO 1 / AUTO 2, right button = MAN (valve by hand)',d=17,ts=1.6,lr=12.8); anims[-1].update(prop={'sum':[[s_,1.],[m_,3.]]},table=[[0,-45.],[1,0.],[3,45.],[4,45.]]); controls[-1].update(action='toggle',values=[0,1],labels=['AUTO 1','AUTO 2'],alt=m_); p.ann(X(112),150,30,8.4,'AUTO INOP','AMBER',lt(LT('press-manual')),'AutoInop')
    p.tog(X(62),176,v,'OutflowMan','MANUAL',('DESCEND','','CLIMB'),(-1,0,1),'MANUAL: moves the outflow valve (with MODE SELECT on MAN): CLIMB opens, DESCEND closes',spring=True,ts=1.4,ls=1.6,sz=.66); G.smallgauge(p,X(116),178,15.,'Outflow','sys/press/outflow',(0,.5,1),(-90,0,90),'VALVE',('CLOSE','','OPEN'),th=1.6); p.ann(X(26),166,34,8.6,'CABIN ALT','AMBER',lt(LT('cabin-alt')),'CabAltLamp'); p.ann(X(26),178,34,8.6,'OFF SCHED','AMBER',lt(LT('press-offsched')),'OffSched')
    # ---- cooling and temperatures
    p.mod(C4,203,W,48); p.text(X(28),208.5,'EQUIP COOLING',1.5); p.sel(X(28),232,[(-50,'AUTO',0),(0,'STBY',-1),(50,'OVRD',1)],'b/x/equip-cool-sel','EquipCool','EQUIPMENT COOLING: AUTO / STBY / OVRD',d=14,ts=1.5,lr=10.8); anims[-1]['table']=[[-1.,0.],[0.,-50.],[1.,50.]]; p.ann(X(28),246.4,30,7.2,'OVHT','AMBER',lt(LT('equip-cooling')),'EquipOvht'); p.line([(X(56),206),(X(56),248)],LEG,.35); p.text(X(106),208.5,'CARGO HEAT',1.6)
    for x,t,k in((74,'FWD',O('cargo-fwd-off')),(106,'AFT',O('cargo-aft-off')),(138,'BULK',O('cargo-bulk-off'))): off(p,X(x),233,k,'CargoHt'+t,t,f'CARGO HEAT {t}',('OVHT','AMBER',lt('b/x/cargo-ovht-'+t.lower())),ls=1.6)
    p.mod(C4,253,W,54); k=O('hot-air-1-off'); off(p,X(18),284,k,'TrimAir','TRIM AIR','TRIM AIR: warm air for the zones',('OFF','AMBER',lt(k)),ls=1.4)
    for x,t,pr,nm in((50,'FLT DK',O('temp-ckpt'),'TempCkpt'),(80,'FWD CAB',O('temp-cabin'),'TempFwd'),(110,'MID CAB','b/x/temp-mid','TempMid'),(140,'AFT CAB','b/x/temp-aft','TempAft')): p.dim(X(x),280,pr,nm,t,tip=f'{t}: temperature selector',rng=(-1,1),lo='C',hi='W',d=13,ls=1.45); p.ann(X(x),299.6,20,7.,'INOP','AMBER',lt(LT('duct-ovht-1') if nm=='TempCkpt' else LT('duct-ovht-2')),nm+'Inop')
    # ---- packs and recirculation
    p.mod(C4,309,W,50); p.text(X(78),314.5,'PACK CONTROL',1.8)
    for i,x in enumerate((30,127)): n=i+1; k=O(f'pack-{n}-off'); p.sel(X(x),338,[(-90,'OFF',1),(-45,'AUTO',0),(0,'N',.1),(45,'C',.2),(90,'W',.3)],k,f'Pack{n}',f'PACK {"LR"[i]}: OFF / AUTO / standby controller N (normal), C (cool), W (warm)',d=15,ts=1.5,lr=11.4); p.ann(X(x),353.4,24,7.4,'INOP','AMBER',lt(LT(f'pack-{n}')),f'PackInop{n}')
    for x,s in((66,'l'),(91,'r')): k='b/x/recirc-'+s+'-off'; off(p,X(x),339,k,'Recirc'+s.upper(),s.upper(),f'RECIRC FAN {s.upper()}',('INOP','AMBER',lt(k)),ls=1.6)
    p.text(X(78.5),354,'RECIRC FANS',1.4)
    # ---- bleed air
    p.mod(C4,361,W,102,screws=3); p.text(X(78),366.5,'BLEED AIR',2.); y=386.; p.path((X(26),y),(X(131),y),w=.9); [p.path((X(x),y),(X(x),430),w=.8) for x in(26,131)]; p.path((X(78.5),y),(X(78.5),412),w=.8); k=O('xbleed'); p.rect(X(78.5)-11,y-9,22,18,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(X(78.5)-11,y-9,22,18),p.paint(0)); p.sq(X(78.5),y,k,'Isln',None,'ISOLATION VALVE: open / closed',('ON','WHITE',k,1.5,3),('VALVE','AMBER',lt('b/x/isln-valve')),values=(0,2),labels=('CLOSED','OPEN'),h=13.); p.text(X(78.5)+13,y-5,'ISLN',1.6,al='l')
    k='controls/apu-bleed'; p.rect(X(78.5)-11,408,22,20,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(X(78.5)-11,408,22,20),p.paint(0)); p.sq(X(78.5),418,k,'BleedApu',None,'APU BLEED AIR valve',('ON','WHITE',k,.5,2),('VALVE','AMBER',lt('b/x/apu-valve')),labels=('OFF','ON')); p.text(X(78.5),430.6,'APU',1.8)
    for i,x in enumerate((26,131)):
        n=i+1; k=O(f'bleed-{n}-off'); p.ann(X(x),y+1,28,8.4,'DUCT LEAK','AMBER',lt(f'b/x/duct-leak-{n}'),f'DuctLeak{n}'); p.ann(X(x),401,28,8.4,'HI STAGE','AMBER',lt(f'b/x/hi-stage-{n}'),f'HiStage{n}'); p.ann(X(x),411.4,28,8.4,'BLD OVHT','AMBER',lt(LT(f'bleed-trip-{n}')),f'BleedOvht{n}'); p.rect(X(x)-11,424,22,20,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(X(x)-11,424,22,20),p.paint(0)); off(p,X(x),434,k,f'Bleed{n}',None,f'ENGINE BLEED {"LR"[i]}',('OFF','AMBER',lt(LT(f'bleed-off-{n}')))); p.text(X(x),448,'L ENG' if i==0 else 'R ENG',1.8)
    G.smallgauge(p,X(78.5),447.5,12.,'DuctL','sys/bleed/duct-l-psi',(0,20,40,60,80),(-120,-60,0,60,120),'PSI',('0','','40','','80'),bez=1.8,th=3.); G.hand(p,X(78.5),447.5,9.4,'DuctR','sys/bleed/duct-r-psi',z=.7,w=1.2,hub=0,mat='needle_amber',table=[[0,-120.],[80,120.]])
    # ---- outside lights
    front(p,C4,W,465)
    for x,k,t in((22,'nav','POSITION'),(50,'beacon','RED ANTI-\nCOLLISION'),(80,'strobe','WHITE ANTI-\nCOLLISION'),(110,'wing','WING'),(137,'logo','LOGO')): p.tog(X(x),500,'controls/light-'+k,'Ext_'+k,t,('OFF','ON'),(0,1),t.replace('-\n','-').replace('\n',' ')+' lights',ts=1.5,ls=1.35,sz=.66)
def forward():
    p=BP('overhead',OVH_O,(0,1,0),-OVH_V*-1.,OVH_W,OVH_H,6.8,ts=1.65); [f(p) for f in(col1,col2,col3,col4)]; xs=np.linspace(2,OVH_W-2,17); q=np.array([(2,1),(OVH_W-2,1)]+[(x,FY(x)-1) for x in xs[::-1]]); q=np.c_[q[:,0]-OVH_W/2,OVH_H/2-q[:,1]]; q=q if Polygon(q).exterior.is_ccw else q[::-1]; p.put(prism(q,-11.,-8.6),OVH_W/2,OVH_H/2,'black_plastic'); return p
# ------------------------------------------------------------------------------------------------ maintenance panel and circuit breakers
def aft():
    p=BP('ovhd_aft',AFT_O,(0,1,0),-AFT_V*-1.,AFT_W,AFT_H,5.,ts=1.6); r=np.random.default_rng(757 if Z7 else 767)
    p.mod(2,3,210,86,screws=2); p.text(107,9,'EICAS MAINTENANCE',2.); p.text(107,17,'DISPLAY SELECT',1.6)
    for i,(t,k,tp) in enumerate((('ELEC/\nHYD','b/dsp/elec','electrical and hydraulic figures'),('ECS/\nMSG','b/dsp/air','air conditioning figures and stored messages'),('PERF/\nAPU','b/dsp/perf','performance and APU figures'),('CONF/\nMCDP','b/x/eicas-conf','configuration of the computers'),('ENG\nEXCD','b/x/eicas-excd','exceeded engine limits'))): p.pk(27+i*40,34,26,17,t,k,'Maint'+str(i),f'EICAS MAINT {t.replace(chr(10),"")}: {tp} on the lower screen',ts=2.4)
    for x,t,k in((47,'AUTO\nEVENT','b/x/event-auto'),(87,'MAN\nEVENT','b/x/event-man'),(127,'REC','b/x/eicas-rec'),(167,'ERASE','b/x/eicas-erase')): p.pk(x,66,26,15,t,k,'Maint'+t.split('\n')[0],'EICAS MAINT '+t.replace('\n',' ')+': stored figures (no effect)',ts=2.3)
    p.mod(214,3,212,86,screws=2); p.text(320,9,'FLT CONTROL SHUTOFF',2.); p.text(270,17,'WING',1.6); p.text(374,17,'TAIL',1.6); p.line([(322,15),(322,86)],LEG,.4)
    for j,s in enumerate(('wing','tail')):
        for i,t in enumerate('LCR'): k=f'b/x/fc-valve-{s}-{t.lower()}-off'; x=238+j*104+i*32; p.tog(x,52,k,f'FcValve_{s}_{t}',t,('OFF','NORM'),(1,0),f'FLT CONTROL SHUTOFF {s.upper()} {t}: NORM / OFF (on the ground)',guard='red',closed=0,ts=1.4,ls=1.7,sz=.64); p.ann(x,82,22,8.4,'OFF','AMBER',{'sum':[[k,1.],['b/lights-test',1.]]},f'FcValve_{s}_{t}')
    p.mod(428,3,210,86,screws=2); p.text(480,9,'EVACUATION',2.); k=O('evac'); p.tog(452,50,k,'Evac','COMMAND',('ON','OFF'),(1,0),'EVACUATION COMMAND: ON / OFF',guard='red',closed=0,sz=.72,ts=1.5,ls=1.5); nm=p.push(488,34,18,14,'EVAC','b/x/evac-test','EvacTest','EVAC light: press to test',face=0x1C1E21); p.lamp(488,34,16,12,'EVAC','FRED',{'sum':[[k,1.],['b/x/evac-test',1.]]},.5,9,'Evac',3.07,nm); p.push(488,66,15,11,None,O('horn-off'),'EvacHorn','Evacuation HORN SHUTOFF',label='HORN SHUTOFF',side='t',ls=1.4,face=0x1C1E21)
    p.line([(512,8),(512,86)],LEG,.4); k=O('elt'); p.tog(536,50,k,'Elt','ELT',('ON','ARM'),(1,0),'Emergency locator transmitter: ARM / ON',guard='red',closed=0,ts=1.5,ls=1.8,sz=.66); p.push(578,34,17,13,None,'controls/to-config','ToConfig','Take-off configuration check: sounds the warning if something is not set',label='T/O CONFIG',side='t',ls=1.5,face=0x1C1E21); p.push(618,34,17,13,None,O('call-all'),'CabinCall','Chime at all cabin stations',label='ALL CALL',side='t',ls=1.5,face=0x1C1E21); p.push(578,68,17,13,None,'b/test/stall-1','StallTest1','STALL WARNING TEST L: shakes the control column',label='STALL TEST L',side='t',ls=1.4,face=0x1C1E21); p.push(618,68,17,13,None,'b/test/stall-2','StallTest2','STALL WARNING TEST R: shakes the control column',label='STALL TEST R',side='t',ls=1.4,face=0x1C1E21)
    p.mod(2,91,210,74,screws=2); p.text(66,97,'GEN FIELD MAN RESET',1.7)
    for i,t in enumerate(('L','APU','R')): x=28+i*38; p.push(x,120,15,12,None,f'b/x/gen-field-{t.lower()}',f'GenField{t}',f'GEN FIELD MANUAL RESET {t}',label=t,side='t',ls=1.7,face=0x1C1E21); p.ann(x,136,22,8.4,'FIELD OFF','AMBER',lt(LT(f'gen-off-{1 if i==0 else 2}')) if i!=1 else lt('b/x/apu-field'),f'GenField{t}')
    p.text(168,97,'SQUIB TEST',1.7)
    for i,x in enumerate((150,186)): p.push(x,120,15,12,None,f'b/x/squib-test-{i+1}',f'SquibTest{i+1}',f'SQUIB TEST {i+1}: lamps of the extinguisher cartridges',label=str(i+1),side='t',ls=1.8,face=0x1C1E21); [p.ann(x,133+j*9.8,26,8.4,t,'GREEN',{'sum':[[f'b/x/squib-test-{i+1}',1.],['b/lights-test',1.]]},f'Squib{i+1}_{j}') for j,t in enumerate(('L ENG','R ENG','APU') if i==0 else ('L ENG','R ENG','CARGO'))]
    p.mod(214,91,212,74,screws=2); p.text(270,97,'HF COMM',1.8)
    for i,s in enumerate('LR'): x=242+i*52; p.sel(x,130,[(-55,'OFF',0),(0,'USB',1),(55,'AM',2)],f'b/x/hf-{s.lower()}',f'Hf{s}',f'HF radio {s}: OFF / USB / AM',d=14,ts=1.5,lr=11.); p.text(x,150,s,2.)
    if Z7: k='b/x/sat-off'; off(p,380,128,k,'SatCom','SATCOM','Satellite telephone ON / OFF',('OFF','AMBER',lt(k)))
    else: p.text(376,97,'VOICE RECORDER',1.6); p.push(350,124,16,12,None,O('cvr-test'),'CvrTest','VOICE RECORDER: test',label='TEST',side='t',ls=1.5,face=0x1C1E21); p.push(386,124,16,12,None,O('cvr-erase'),'CvrErase','VOICE RECORDER: erase (parked, brake set)',label='ERASE',side='t',ls=1.5,face=0x1C1E21); p.dial(368,150,7.,2.,glass=False); [p.line([(368+a*4.,153.5),(368+a*2.6,146)],WHT,.5) for a in(-1,0,1)]
    p.mod(428,91,210,74,screws=2); p.text(462,97,'STICK SHAKER',1.6); p.tog(462,134,'b/stall-warn-off','StallCb',None,('OFF','ON'),(1,0),'Stall warning (circuit breaker of the simulation: silences the stick shaker)',guard='red',closed=0,ts=1.5,sz=.66); p.tog(512,128,'b/x/eec-maint-l','EecMaintL','EEC MAINT L',('TEST','NORM'),(1,0),'ENGINE CONTROL MAINTENANCE POWER L (ground test)',ts=1.4,ls=1.4,sz=.64); p.tog(554,128,'b/x/eec-maint-r','EecMaintR','EEC MAINT R',('TEST','NORM'),(1,0),'ENGINE CONTROL MAINTENANCE POWER R (ground test)',ts=1.4,ls=1.4,sz=.64); p.tog(604,128,'b/x/flt-rec','FltRec','FLT RECORDER',('ON','NORM'),(1,0),'FLIGHT RECORDER: ON / NORM (runs by itself with an engine)',ts=1.4,ls=1.4,sz=.64)
    cap=turned([(0,.2),(4.6,.2),(4.6,2.2),(3.,2.6),(3.,6.8),(2.4,7.4),(0,7.4)],9); caps=[]; marks=[]; H_=AFT_H; p.mod(2,167,636,190,screws=4)
    for i,(x0,t) in enumerate(((12,'ELECTRICAL  HYDRAULIC'),(222,'STANDBY  APU  FUEL'),(432,'ENGINE  AIR  RADIO'))):
        p.text(x0+98,174,t,2.); p.box(x0,179,196,172,lw=.35)
        for a in range(8):
            for b in range(5):
                x,y=x0+16+a*23.4,199+b*33.
                if r.random()<.10: continue
                p.text(x,y-9.,WORDS[int(r.integers(len(WORDS)))].replace('PFC','FCC').replace('ELMS','GCU').replace('AIMS','EICAS'),1.15); q=cap.copy(); q.P=q.P+[x-320,H_/2+92-y,0]; caps.append(q); m=flat_rect(2.2,1.6,7.45); m.P=m.P+[x-320,H_/2+92-y,0]; marks.append(m)
    p.put(join(caps),320,H_/2+92,'black_plastic'); p.put(join(marks),320,H_/2+92,'white_paint'); p.put(slab(AFT_W,AFT_H,-9.,-6.4,1,0),AFT_W/2,AFT_H/2,'black_plastic'); return p
def build(): forward(); aft()
