"""737NG overhead panels.  Panel coordinates mm as read when looking up: x to the right, y = 0 at the rear edge, growing towards the windshield; a switch that points to the windshield (down in this picture) is ON."""
from lay737 import *
from ped737 import acp
C1,C2,C3,C4,C5=3.,152.,301.,392.,541.; W1,W3=146.,88.                           # the five columns and their widths
OF=dict(ts=1.6,ls=1.75,sz=.74)
def forward():
    p=BP('overhead',OVH_O,(0,1,0),-OVH_V*-1.,OVH_W,OVH_H,7.,ts=1.7); fctl(p); instr(p); fuel(p); meters(p); drives(p); buses(p); apu(p); centre(p); heat(p); hydraulics(p); recorder(p); temperature(p); bleed(p); pressure(p); strip(p); p.put(slab(OVH_W,OVH_H,-9.,-6.4,1,0),OVH_W/2,OVH_H/2,'black_plastic'); return p
def head(p,x,y,t,h=2.1): p.text(x,y,t,h)
def valve(p,x,y,t,prop,name,w=30.,h=10.): p.ann(x,y,w,h,t,'BLUE',prop,name,dim=True)
def low(p,x,y,prop,name,t='LOW\nPRESSURE',w=25.,h=10.): p.ann(x,y,w,h,t,'AMBER',prop,name)
# ------------------------------------------------------------------------------------------------ column 1
def fctl(p):
    X=lambda x: C1+x; p.mod(C1,3,W1,165,screws=3); head(p,X(40),9,'FLT CONTROL'); hs='controls/ovhd/hyd-b-elec-on'
    for i,a in enumerate('ab'):
        x=X(23+i*36); k=f'b/fc/{a}-off'; p.tog(x,43,k,f'FltCtl_{a}',a.upper(),('STBY RUD','OFF','ON'),(1,0),f'FLT CONTROL {a.upper()}: left button = ON / OFF, right button = STBY RUD (standby hydraulic pump)',guard='red',closed=0,labels=['ON','OFF'],drv=({'sum':[[hs,2.],[k,1.]]},[(0,2),(1,1),(2,0)]),alt=hs,**OF); low(p,x,69,LT(f'fc-low-{i+1}'),f'FcLow{i+1}')
        p.tog(x,106,f'b/fc/spl-{a}-off',f'Spoiler_{a}',a.upper(),('','ON'),(1,0),f'SPOILER {a.upper()} shutoff valve',guard='red',closed=0,**OF)
    head(p,X(41),80,'SPOILER',1.9); p.tog(X(23),151,'controls/yaw-damper-off','YawDamper','YAW DAMPER',('OFF','ON'),(1,0),'YAW DAMPER',**OF); p.ann(X(59),151,27,10,'YAW\nDAMPER','AMBER',LT('yaw-damper'))
    for i,(t,k) in enumerate((('LOW\nQUANTITY','hyd-qty-3'),('LOW\nPRESSURE','hyd-low-3'),('STBY\nRUD ON','stby-rud'),('FEEL DIFF\nPRESS','feel-diff'),('SPEED TRIM\nFAIL','speed-trim-fail'),('MACH TRIM\nFAIL','mach-trim-fail'),('AUTO SLAT\nFAIL','autoslat-fail'))): p.ann(X(120),17+i*11.9,33,10,t,'AMBER',LT(k))
    p.text(X(98),23,'STANDBY\nHYD',1.6,al='r'); p.line([(X(100),14),(X(100),32)],LEG,.4)
    head(p,X(108),103,'ALTERNATE FLAPS'); p.tog(X(94),138,'controls/alt-flaps-arm','AltFlapsArm','',('OFF','ARM'),(0,1),'ALTERNATE FLAPS master: ARM (also starts the standby hydraulic pump)',guard='red',closed=0,**OF); p.tog(X(127),138,'controls/alt-flaps','AltFlaps','',('UP','OFF','DOWN'),(-1,0,1),'ALTERNATE FLAPS position: UP / OFF / DOWN',**OF)
def instr(p):
    X=lambda x: C1+x; p.mod(C1,170,W1,62); head(p,X(73),175,'INSTRUMENT SWITCHING')
    for x,t,k,ps,tp in((25,'VHF NAV','vhf-nav',('BOTH\nON 1','NORMAL','BOTH\nON 2'),'VHF NAV source'),(73,'IRS','irs',('BOTH\nON L','NORMAL','BOTH\nON R'),'IRS source'),(121,'FMC','fmc',('BOTH\nON L','NORMAL','BOTH\nON R'),'FMC source')): p.sel(X(x),211,[(a,q,v) for v,(a,q) in enumerate(zip((-60,0,60),ps))],'b/sw/'+k,'Sw_'+k,tp+' selector',d=14,ts=1.5,lr=11.); p.text(X(x),184,t,1.9)
    p.mod(C1,234,W1,42); head(p,X(73),239,'DISPLAYS')
    for x,t,k,ps,tp in((36,'SOURCE','dspl-source',('ALL\nON 1','AUTO','ALL\nON 2'),'Displays source'),(110,'CONTROL PANEL','dspl-ctl',('BOTH\nON 1','NORMAL','BOTH\nON 2'),'Displays control panel')): p.sel(X(x),262,[(a,q,v) for v,(a,q) in enumerate(zip((-60,0,60),ps))],'b/sw/'+k,'Sw_'+k,tp+' selector',d=13,ts=1.5,lr=10.2); p.text(X(x)-(24 if x<73 else 0),262 if x<73 else 245.5,t,1.6)
def fuel(p):
    X=lambda x: C1+x; p.mod(C1,278,W1,225,PLATE,screws=4); gx,gy=X(25),304.; ang=lambda v: v*2.2; p.dial(gx,gy,14.,glass=False); p.ticks(gx,gy,11,13.6,range(-50,51,10),ang,.5); p.nums(gx,gy,8.2,(-40,0,40),ang,1.7); p.text(gx,gy+9.,'°C',1.5,WHT); p.text(gx,284,'FUEL TEMP',1.8); p.needle(gx,gy,12.,'FuelTemp','fuel/temp-l',[[-50,-110.],[50,110.]],1.1)
    for i,x in enumerate((64,124)): valve(p,X(x),290,'ENG VALVE\nCLOSED',LT(f'eng-valve-{i+1}'),f'EngValve{i+1}'); valve(p,X(x),302,'SPAR VALVE\nCLOSED',LT(f'spar-valve-{i+1}'),f'SparValve{i+1}'); p.ann(X(x),321,30,10,'FILTER\nBYPASS','AMBER',LT(f'fuel-filter-{i+1}'),f'FuelFilter{i+1}'); p.text(X(x),281.6,str(i+1),1.7)
    cx,cy=X(94),349.; valve(p,cx,331,'VALVE\nOPEN',LT('xfeed-valve'),'XfeedValve',24.); p.path((X(44),349),(X(144),349),w=1.); p.c.drawCircle(cx,cy,10.5,p.paint(PLATE)); p.e.drawCircle(cx,cy,10.5,p.paint(0)); p.sel(cx,cy,[(0,'',1),(90,'',0)],'controls/fuel-xfeed','Crossfeed','CROSSFEED valve: along the line = open',d=15,h=12.); p.text(X(56),343.,'CROSSFEED',1.7)
    head(p,X(73),366,'CTR',2.); p.path((X(73),370),(X(73),378),w=.8)
    for x,k in((44,'l'),(102,'r')): low(p,X(x),376,LT(f'fuel-ctr-{k}'),'FuelCtr_'+k); p.tog(X(x),402,O(f'fuel-ctr-{k}-off'),'FuelCtr_'+k,None,('OFF','ON'),(1,0),f'Centre tank fuel pump {k.upper()}',**OF); p.text(X(x+(-13 if k=='l' else 13)),402,k.upper(),2.2)
    head(p,X(73),425,'FUEL PUMPS'); p.path((X(12),425),(X(52),425),w=.6); p.path((X(94),425),(X(134),425),w=.6)
    for x,t,k,lp in((20,'AFT','l-main','fuel-l-aft'),(55,'FWD','l-main2','fuel-l-fwd'),(91,'FWD','r-main','fuel-r-fwd'),(126,'AFT','r-main2','fuel-r-aft')): low(p,X(x),437,LT(lp),'Pump_'+k); p.tog(X(x),466,O(f'fuel-{k}-off'),'Pump_'+k,t,('OFF','ON'),(1,0),f'Fuel pump tank {1 if x<73 else 2} {t}',**OF)
    p.text(X(37),492,'1',3.6); p.text(X(109),492,'2',3.6); p.path((X(12),487),(X(63),487),w=.6); p.path((X(83),487),(X(134),487),w=.6)
# ------------------------------------------------------------------------------------------------ column 2
def meters(p):
    X=lambda x: C2+x; wx,wy,w,h=X(73),25.,76.,38.; p.mod(C2,3,W1,165,PLATE,screws=3,holes=[(wx,wy,w,h)]); p.win(wx,wy,w,h,'OVH_ELEC',(512,256))
    for x,t,k in((27,'BAT\nDISCHARGE','bat-discharge'),(73,'TR\nUNIT','tr-unit'),(119,'ELEC','elec')): p.ann(X(x),53,36,10,t,'AMBER',LT(k))
    p.sel(X(34),85,[(-120,'STBY PWR',0),(-78,'BAT\nBUS',1),(-32,'BAT',2),(12,'TR1',3),(50,'TR2',4),(88,'TR3',5),(128,'TEST',6)],'b/elec/dc','DcMeter','DC meter selector',d=16,ts=1.5,lr=11.6); p.text(X(34),66.5,'DC',2.2); p.sel(X(112),85,[(-120,'STBY\nPWR',0),(-78,'GRD\nPWR',1),(-32,'GEN1',2),(12,'APU',3),(46,'GEN2',4),(84,'INV',5),(126,'TEST',6)],'b/elec/ac','AcMeter','AC meter selector',d=16,ts=1.5,lr=11.6); p.text(X(112),66.5,'AC',2.2); p.push(X(73),88,14,9.5,'MAINT','b/elec/maint','ElecMaint','Electrical meter panel MAINT',act='push')
    p.tog(X(73),138,O('bat-1-off'),'Battery','BAT',('OFF','ON'),(1,0),'Battery switch',guard='black',closed=0,ts=1.7,ls=2.2,sz=.8); p.tog(X(22),138,O('galley-off'),'CabUtil','CAB/UTIL',('OFF','ON'),(1,0),'CAB/UTIL power',**OF); p.tog(X(122),138,O('ifec-off'),'IfeSeat','IFE/PASS\nSEAT',('OFF','ON'),(1,0),'IFE/PASS SEAT power',**OF)
def drives(p):
    X=lambda x: C2+x; p.mod(C2,170,W1,76,PLATE)
    for i,x in enumerate((24,122)): p.ann(X(x),181,28,10,'DRIVE','AMBER',LT(f'drive-{i+1}'),f'Drive{i+1}'); p.tog(X(x),218,O(f'drive-{i+1}-disc'),f'DriveDisc{i+1}',f'DISCONNECT {i+1}',('',''),(0,1),f'Generator drive {i+1} DISCONNECT (cannot be connected again in flight)',guard='red',closed=0,**OF)
    p.text(X(73),190.5,'STANDBY POWER',1.75); p.ann(X(73),181,30,10,'STANDBY\nPWR OFF','AMBER',LT('standby-pwr-off')); p.tog(X(73),218,'b/elec/stby-sel','StbyPower',None,('BAT','OFF','AUTO'),(-1,0,1),'STANDBY POWER: BAT / OFF / AUTO',guard='black',closed=1,**OF)
def buses(p):
    X=lambda x: C2+x; p.mod(C2,248,W1,166,PLATE,screws=3); valve(p,X(73),256,'GRD POWER\nAVAILABLE',LT('ground-power'),'GroundPower',34.); p.tog(X(73),284,'controls/ext-power','GrdPwr','GRD PWR',('OFF','ON'),(0,1),'GRD PWR: ground power on the buses (springs back to the middle)',rest=True,**OF)
    p.tog(X(73),331,O('bus-tie-off'),'BusTrans','BUS TRANS',('','AUTO'),(1,0),'BUS TRANSFER: AUTO / OFF',guard='black',closed=0,**OF)
    for i,x in enumerate((22,124)):
        k=i+1; p.ann(X(x),303,30,10,'TRANSFER\nBUS OFF','AMBER',LT(f'xfr-bus-off-{k}'),f'XfrBus{k}'); p.ann(X(x),315,30,10,'SOURCE\nOFF','AMBER',LT(f'source-off-{k}'),f'Source{k}'); valve(p,X(x),351,'GEN OFF\nBUS',LT(f'gen-off-{k}'),f'GenOff{k}'); q=[(X(x),320.5),(X(x),345.5)]; p.path(*q,w=.7); s=1 if i==0 else -1; p.path((X(x)+s*15.4,309),(X(73)-s*12,309),w=.7)
        p.tog(X(18 if i==0 else 128),388,O(f'gen-{k}-off'),f'Gen{k}',f'GEN {k}',('OFF','ON'),(1,0),f'Engine generator {k}: ON / OFF (springs back to the middle)',rest=True,**OF); p.tog(X(55 if i==0 else 91),388,O('apu-gen-off'),f'ApuGen{k}','',('OFF','ON'),(1,0),f'APU generator, bus {k}: ON / OFF (springs back to the middle)',rest=True,**OF)
    valve(p,X(73),358,'APU GEN\nOFF BUS',LT('apu-gen-off'),'ApuGenOff'); p.text(X(73),370.5,'APU GEN',1.9)
def apu(p):
    X=lambda x: C2+x; p.mod(C2,416,W1,87); gx,gy=X(35),463.; ang=lambda v: -140+v*28; p.dial(gx,gy,21.,glass=False); p.ticks(gx,gy,17,20.6,range(11),ang,.6); p.nums(gx,gy,13.2,range(0,11,2),ang,2.); p.text(gx,gy+7.5,'EGT\n°C X 100',1.1,WHT); p.arc(gx,gy,18.9,ang(7.25),ang(10),0xE02A1C,1.4,False); p.needle(gx,gy,18.,'ApuEgt','sys/apu/egt',[[0,ang(0)],[1000,ang(10)]],1.4); p.text(gx,433,'APU EGT',2.)
    for i,(t,c,k) in enumerate((('MAINT','BLUE','apu-maint'),('LOW OIL\nPRESSURE','AMBER','apu-oil'),('FAULT','AMBER','apu-fault'),('OVER\nSPEED','AMBER','apu-overspeed'))): p.ann(X(88+(i%2)*35),426+(i//2)*12,32,10,t,c,LT(k))
    wiper(p,X(106),476,'l')
def wiper(p,x,y,s): p.sel(x,y,[(-75,'PARK',0),(-28,'INT',1),(28,'LOW',2),(75,'HIGH',3)],f'controls/wiper-{s}','Wiper_'+s,('Left' if s=='l' else 'Right')+' windshield wiper',d=17,ts=1.6,lr=12.4); p.text(x,y-19.,f'{s.upper()} WIPER',1.9)
# ------------------------------------------------------------------------------------------------ column 3
def centre(p):
    X=lambda x: C3+x; p.mod(C3,3,W3,56); p.dim(X(23),34,'controls/light-floor-l','CbLight','CIRCUIT\nBREAKER',tip='CIRCUIT BREAKER panel light',d=14); p.dim(X(65),34,'controls/light-ovhd','OvhdLight','PANEL',tip='Overhead panel lettering brightness',d=14)
    p.mod(C3,61,W3,76); head(p,X(44),66,'EQUIP COOLING')
    for x,t,k in((23,'SUPPLY','supply'),(65,'EXHAUST','exhaust')): p.tog(X(x),95,f'b/x/equip-{k}',f'Equip_{k}',t,('NORM','ALTN'),(0,1),f'EQUIP COOLING {t}: NORMAL / ALTERNATE fan',**OF); p.ann(X(x),124,24,10,'OFF','AMBER',LT(f'equip-{k}'),f'Equip_{k}')
    p.mod(C3,139,W3,76); p.text(X(44),146,'EMER EXIT\nLIGHTS',1.8); p.tog(X(27),182,'b/emer-lights-off','EmerExit',None,('OFF','ARMED','ON'),(1,0,-1),'EMER EXIT LIGHTS: OFF / ARMED / ON',guard='black',closed=0,**OF); p.ann(X(66),182,28,11,'NOT\nARMED','AMBER',LT('emer-exit'))
    p.mod(C3,217,W3,84); p.text(X(23),226,'NO\nSMOKING',1.8); p.text(X(65),226,'FASTEN\nBELTS',1.8)
    for x,k,n,t in((23,'controls/no-mobile','NoSmoking','NO SMOKING'),(65,'controls/seat-belts','Belts','FASTEN BELTS')): p.tog(X(x),258,k,n,None,('OFF','AUTO','ON'),(0,1,2),t+' sign: OFF / AUTO / ON',ts=1.6,sz=.8)
    p.mod(C3,303,W3,72); p.push(X(24),324,16,12,None,O('call-fwd'),'Attend','ATTEND: chime in the cabin',label='ATTEND',side='t'); p.push(X(64),324,16,12,None,O('call-mech'),'GrdCall','GRD CALL: horn in the nose wheel well',label='GRD CALL',side='t'); valve(p,X(44),349,'CALL',LT('ground-call'),'GroundCall',22.)
    p.mod(C3,377,W3,62); p.text(X(44),385,'STANDBY\nCOMPASS LIGHT',1.6); p.tog(X(44),412,'controls/light-stby-compass','CompassLt',None,('OFF','ON'),(0,1),'Standby compass light',ts=1.6,sz=.8)
    p.mod(C3,441,W3,62); wiper(p,X(44),476,'r')
# ------------------------------------------------------------------------------------------------ column 4
def heat(p):
    X=lambda x: C4+x; p.mod(C4,3,W1,89); head(p,X(73),7.5,'WINDOW HEAT',1.9)
    for i,(x,t,k,pr) in enumerate(((18,'L SIDE',1,'b/x/window-heat-ls-off'),(49,'L FWD',1,'b/window-heat-off'),(97,'R FWD',2,'b/window-heat-off'),(128,'R SIDE',2,'b/x/window-heat-rs-off'))):
        p.ann(X(x),17,27,9.4,'OVERHEAT','AMBER',LT(f'window-ovht-{i+1}'),f'WindowOvht{i+1}'); lp=LT(f'window-heat-{k}'); p.ann(X(x),28,27,9.4,'ON','GREEN',lp if 'x' not in pr else {'sum':[[lp,1.],[pr,-1.]]},f'WindowHeat{i+1}'); p.tog(X(x),62,pr,f'WindowHeat{i+1}',t,('OFF','ON'),(1,0),f'WINDOW HEAT {t}'+(' (both forward windows together)' if 'FWD' in t else ''),**OF)
    p.tog(X(73),62,'b/x/window-heat-test','WindowTest','TEST',('OVHT','','PWR\nTEST'),(1,0,-1),'WINDOW HEAT test: OVHT / PWR TEST',spring=True,**OF)
    p.mod(C4,94,W1,82); head(p,X(73),98.5,'PROBE HEAT',1.9)
    for i,(x,L) in enumerate(((36,('CAPT PITOT','L ELEV PITOT','L ALPHA VANE','TEMP PROBE')),(110,('F/O PITOT','R ELEV PITOT','R ALPHA VANE','AUX PITOT')))):
        for r,t in enumerate(L): p.ann(X(x),107+r*9.2,42,7.6,t,'AMBER',LT(f'probe-{i+1}'),f'Probe{i+1}{r}')
        p.tog(X(x),159,'b/probe-heat-off' if i==0 else 'controls/ovhd/probe-heat-off','ProbeHeat_'+'ab'[i],'AB'[i],('OFF','ON'),(1,0),'PROBE HEAT '+'AB'[i],**OF)
    p.push(X(73),159,15,10,'TAT\nTEST','b/x/tat-test','TatTest','TAT TEST')
    p.mod(C4,178,W1,74); p.text(X(35),183,'WING ANTI-ICE',1.8); p.text(X(108),183,'ENG ANTI-ICE',1.8); p.line([(X(72),181),(X(72),249)],LEG,.4)
    for i,x in enumerate((19,52)): valve(p,X(x),193,f'{"LR"[i]} VALVE\nOPEN',LT(f'wing-valve-{i+1}'),f'WingValve{i+1}')
    p.tog(X(35),225,'controls/anti-ice-wing','WingAi',None,('OFF','ON'),(0,1),'WING ANTI-ICE',**OF)
    for i,x in enumerate((92,125)): k=i+1; p.ann(X(x),193,30,9.4,'COWL\nANTI-ICE','AMBER',LT(f'cowl-ai-{k}'),f'CowlAi{k}'); valve(p,X(x),204,'COWL VALVE\nOPEN',LT(f'cowl-valve-{k}'),f'CowlValve{k}',30.,9.4); p.tog(X(x),231,'controls/anti-ice-eng'+('2' if i else ''),f'EngAi{k}',None,('OFF','ON'),(0,1),f'ENG ANTI-ICE {k}',**OF); p.text(X(x+11),231,str(k),2.)
def hydraulics(p):
    X=lambda x: C4+x; p.mod(C4,254,W1,72,PLATE); head(p,X(73),258.5,'HYD PUMPS',1.9)
    for x,t,k,lp,ov in((19,'ENG 1','hyd-g-eng1-off','eng-hyd-1',None),(55,'ELEC 2','hyd-g-elec-off','hyd-elec-1','hyd-ovht-1'),(91,'ELEC 1','hyd-y-elec-off','hyd-elec-2','hyd-ovht-2'),(127,'ENG 2','hyd-y-eng2-off','eng-hyd-2',None)):
        low(p,X(x),268,LT(lp),'HydLow_'+t.replace(' ','')); p.tog(X(x),302,O(k),'Hyd_'+t.replace(' ',''),t,('OFF','ON'),(1,0),f'Hydraulic pump {t} (system {"A" if x<73 else "B"})',**OF)
        if ov: p.ann(X(x),279.5,25,9.4,'OVERHEAT','AMBER',LT(ov),'HydOvht_'+t.replace(' ',''))
    p.text(X(37),322,'A',2.4); p.text(X(109),322,'B',2.4)
    p.mod(C4,328,W1,58)
    for i,(t,k) in enumerate((('FWD ENTRY','door-entry'),('LEFT FWD\nOVERWING','door-owl-fwd'),('RIGHT FWD\nOVERWING','door-owr-fwd'),('FWD SERVICE','door-service-fwd'),('FWD CARGO','door-cargo'),('LEFT AFT\nOVERWING','door-owl-aft'),('RIGHT AFT\nOVERWING','door-owr-aft'),('EQUIP','door-equip'),('AFT ENTRY','door-entry-aft'),('','') ,('AFT CARGO','door-cargo-aft'),('AFT SERVICE','door-service-aft'))):
        if t: p.ann(X(19+(i%4)*36),336.5+(i//4)*13.4,33,11,t,'AMBER',LT(k))
    p.text(X(55),363.5,'DOORS',2.)
def recorder(p):
    X=lambda x: C4+x; p.mod(C4,388,W1,38); p.text(X(24),393,'VOICE RECORDER',1.6); p.tog(X(22),411,O('rcdr'),'CvrMode',None,('AUTO','ON'),(0,1),'VOICE RECORDER: AUTO / ON',ts=1.5,sz=.62); p.push(X(60),410,13,9.5,'TEST',O('cvr-test'),'CvrTest','VOICE RECORDER TEST'); p.push(X(84),410,13,9.5,'ERASE',O('cvr-erase'),'CvrErase','VOICE RECORDER ERASE (on the ground, parking brake set)'); p.put(turned([(0,.2),(9,.2),(9,1.6),(0,2.)],24),X(120),408,'grille'); p.text(X(120),420.5,'MICROPHONE',1.3)
    p.mod(C4,428,W1,75,screws=3); gx,gy=X(41),466.; ang=lambda v: -150+v*6.; p.dial(gx,gy,26.,glass=False); p.ticks(gx,gy,21.4,25.6,range(0,51,5),ang,.6); p.nums(gx,gy,18.2,range(0,51,10),ang,2.1); a2=lambda v: -150+v*30.; p.ticks(gx,gy,10.6,13.4,range(0,11),a2,.45); p.nums(gx,gy,8.4,(0,2,4,6,8,10),a2,1.35); p.arc(gx,gy,13.6,a2(8.65),a2(10),0xE02A1C,1.,False); p.text(gx,gy+4.6,'CABIN ALT',.62,WHT); p.text(gx,gy-4.4,'DIFF',.62,WHT); p.needle(gx,gy,22.,'CabinAlt','sys/press/cabin-alt-ft',[[0,ang(0)],[50000,ang(50)]],1.5,z=1.5); p.needle(gx,gy,12.,'DiffPress','sys/press/diff-psi',[[0,a2(0)],[10,a2(10)]],1.2,mat='needle_amber',z=.7)
    gx,gy=X(107),456.; sg=lambda v: np.sign(v)*(abs(v)**.62)*62-90; p.dial(gx,gy,20.,glass=False); p.ticks(gx,gy,16.2,19.6,(-4,-3,-2,-1,-.5,0,.5,1,2,3,4),lambda v: sg(v),.6); p.nums(gx,gy,12.6,(-4,-2,-1,0,1,2,4),sg,1.9,lambda v: str(abs(v))); p.text(gx+10.5,gy,'CABIN\nCLIMB',1.0,WHT); p.needle(gx,gy,17.,'CabinClimb','sys/press/cabin-vs-fpm',[[v*1000,float(sg(v))] for v in(-4,-3,-2,-1,-.5,-.2,0,.2,.5,1,2,3,4)],1.4)
    p.push(X(107),492,14,9.5,None,'b/alt-horn-cutout','AltHorn','ALT HORN CUTOUT: silences the cabin altitude horn',label='ALT HORN\nCUTOUT',side='r',ls=1.5)
# ------------------------------------------------------------------------------------------------ column 5
def temperature(p):
    X=lambda x: C5+x; p.mod(C5,3,W1,139,screws=3); gx,gy=X(31),35.; ang=lambda v: -130+(v+0)*2.6; p.dial(gx,gy,19.,glass=False); p.ticks(gx,gy,15.4,18.6,range(0,101,10),ang,.6); p.nums(gx,gy,11.6,range(0,101,20),ang,1.9); p.text(gx,gy+8.5,'TEMP °C',1.2,WHT); p.text(gx,9.,'AIR TEMP',2.)
    src=['sys/cond/duct-ckpt-c','sys/cond/duct-cabin-c','sys/cond/duct-cabin-c','sys/cond/cabin-c','sys/cond/cabin-c','sys/cond/duct-cabin-c','sys/cond/duct-ckpt-c']
    for i,q in enumerate(src): p.needle(gx,gy,16.,f'AirTemp{i}',q,[[0,ang(0)],[100,ang(100)]],1.4); anim(f'Needle_AirTemp{i}','visible',prop='b/x/air-temp-sel',min=i-.5,max=i+.5)
    p.sel(X(106),40,[(-108,'CONT CAB',0),(-66,'FWD',1),(-30,'AFT',2),(6,'FWD',3),(40,'AFT',4),(76,'R PACK',5),(112,'L PACK',6)],'b/x/air-temp-sel','AirTemp','AIR TEMP selector: supply ducts, passenger cabin, packs',d=16,ts=1.45,lr=11.8); p.text(X(80),21,'SUPPLY\nDUCT',1.5); p.text(X(131),21,'PASS\nCAB',1.5); p.path((X(90),21),(X(96),21),w=.4)
    p.tog(X(121),76,O('hot-air-1-off'),'TrimAir','TRIM AIR',('OFF','ON'),(1,0),'TRIM AIR',ts=1.5,ls=1.75,sz=.62)
    for i,(x,t,k) in enumerate(((24,'CONT CAB',O('temp-ckpt')),(73,'FWD CAB',O('temp-cabin')),(122,'AFT CAB',O('temp-cabin')))): p.ann(X(x),94 if i<2 else 94,28,9.4,'ZONE\nTEMP','AMBER',LT(f'zone-temp-{i+1}'),f'ZoneTemp{i+1}'); p.text(X(x),103.5,t,1.8); p.dim(X(x),121,k,f'Temp{i}',None,tip=t+' temperature: C - AUTO - W'+('' if i==0 else ' (the cabin is one zone in the simulation: both knobs together)'),rng=(-1,1),lo='C',hi='W',d=14); p.text(X(x),109.5,'AUTO',1.3)
def bleed(p):
    X=lambda x: C5+x; p.mod(C5,144,W1,202,PLATE,screws=4); gx,gy=X(73),170.; ang=lambda v: -135+v*3.375; p.dial(gx,gy,19.,glass=False); p.ticks(gx,gy,15.4,18.6,range(0,81,10),ang,.6); p.nums(gx,gy,11.6,range(0,81,20),ang,2.); p.text(gx,gy+8.5,'PSI',1.4,WHT); p.text(gx,195.,'DUCT PRESSURE',1.7)
    for k,w,z in(('r',1.5,.7),('l',1.3,1.5)): p.needle(gx,gy,17.,'Duct_'+k,f'sys/bleed/duct-{k}-psi',[[0,ang(0)],[80,ang(80)]],w,mat='needle_white' if k=='l' else 'needle_amber',z=z)
    for x,s,n in((21,'L',1),(125,'R',2)):
        valve(p,X(x),151,'RAM DOOR\nFULL OPEN',LT(f'ram-door-{n}'),f'RamDoor{n}',32.); p.tog(X(x),182,O('cab-fans-off') if n==1 else 'b/x/recirc-r-off',f'Recirc_{s}',f'{s} RECIRC FAN',('OFF','AUTO'),(1,0),f'{s} RECIRC FAN',ts=1.6,ls=1.6,sz=.7)
        p.ann(X(x),254,32,10,'PACK','AMBER',LT(f'pack-{n}'),f'Pack{n}'); p.ann(X(x),265.6,32,10,'WING-BODY\nOVERHEAT','AMBER',LT(f'wing-body-ovht-{n}'),f'WingBodyOvht{n}'); p.ann(X(x),277.2,32,10,'BLEED\nTRIP OFF','AMBER',LT(f'bleed-trip-{n}'),f'BleedTrip{n}')
    fl='controls/ovhd/air-flow'
    for x,s,n in((21,'L',1),(125,'R',2)): k=O(f'pack-{n}-off'); p.tog(X(x),226,k,f'Pack{n}',f'{s} PACK',('OFF','AUTO','HIGH'),(1,0),f'{s} PACK: AUTO / OFF (HIGH: click the word below the switch)',labels=['AUTO','OFF'],drv=({'sum':[[k,-10.],[fl,1.]]},[(-7,0),(1,1),(2,1),(3,2)]),ts=1.6,ls=1.9,sz=.74); h=f'Pb_PackHigh{n}'; p.put(slab(15,5.4,-.5,.8,1.,.3),X(x),234.9,None,h); ctl(h,fl,'toggle','PACK switches to HIGH / back to AUTO (one air flow for both packs)',values=[1,3],labels=['AUTO','HIGH'])      # a third position needs a property of its own: the printed word is the key
    p.sel(X(73),224,[(-62,'CLOSE',0),(0,'AUTO',1),(62,'OPEN',2)],O('xbleed'),'Isolation','ISOLATION VALVE: CLOSE / AUTO / OPEN',d=15,ts=1.6,lr=11.4); p.text(X(73),203.,'ISOLATION VALVE',1.7); p.push(X(73),252,15,10,'OVHT\nTEST','b/x/ovht-test','OvhtTest','OVHT TEST: wing-body overheat circuits'); p.push(X(73),268,15,10,'TRIP\nRESET','b/x/trip-reset','TripReset','TRIP RESET: brings back an air conditioning pack that shut itself down, once it has cooled for 30 seconds'); p.ann(X(73),285,30,10,'DUAL\nBLEED','AMBER',LT('dual-bleed'))
    p.path((X(21),295),(X(125),295),w=.8); [p.path((X(x),291 if x==73 else 283),(X(x),301),w=.8) for x in(21,73,125)]; p.tog(X(21),320,O('bleed-1-off'),'Bleed1','1',('OFF','ON'),(1,0),'Engine 1 BLEED air',**OF); p.tog(X(125),320,O('bleed-2-off'),'Bleed2','2',('OFF','ON'),(1,0),'Engine 2 BLEED air',**OF); p.tog(X(73),320,'controls/apu-bleed','BleedApu','APU',('OFF','ON'),(0,1),'APU BLEED air',**OF); p.text(X(47),320,'BLEED',1.7); p.text(X(99),320,'BLEED',1.7)
def pressure(p):
    X=lambda x: C5+x; hs=[(X(37),377,56,14),(X(37),425,56,14)]; p.mod(C5,348,W1,155,screws=3,holes=hs)
    for i,(t,c,k) in enumerate((('AUTO\nFAIL','AMBER','press-auto-fail'),('OFF SCHED\nDESCENT','AMBER','press-offsched'),('ALTN','GREEN','press-altn'),('MANUAL','GREEN','press-manual'))): p.ann(X(20+i*35.4),356,33,10.4,t,c,LT(k))
    for i,(h,t,pr,st,rg,tp) in enumerate(((hs[0],'FLT ALT','b/press/flt-alt-ft',500,[-1000,42000],'FLT ALT: cruise altitude for the cabin pressure controller'),(hs[1],'LAND ALT','controls/ldg-elev-ft',50,[-1000,14000],'LAND ALT: altitude of the landing airport; press = from the flight plan / by hand'))): p.win(h[0],h[1],h[2],h[3],'OVH_PRESS',(512,256),(0,i*.5,1,i*.5+.5)); p.text(h[0]-27,h[1]-10.6,t,1.8,al='l'); p.turn(X(37),h[1]+20.5,pr,('FltAlt','LandAlt')[i],tp,st,rg,d=13,h=12,fac=.24 if i==0 else 2.4,push=None if i==0 else O('ldg-elev-man'))
    gx,gy=X(109),386.; ang=lambda v: -75+v*150; p.dial(gx,gy,18.,glass=False); p.ticks(gx,gy,14.4,17.6,(0,.25,.5,.75,1),ang,.6); p.text(gx-8.6,gy+4.4,'CLOSE',1.05,WHT); p.text(gx+9.2,gy+4.4,'OPEN',1.05,WHT); p.text(gx,gy+11.,'VALVE',1.4,WHT); p.needle(gx,gy,16.,'Outflow','sys/press/outflow',[[0,ang(0)],[1,ang(1)]],1.4)
    p.tog(X(109),427,O('cab-vs'),'OutflowSw','OUTFLOW VALVE',('CLOSE','','OPEN'),(-1,0,1),'Outflow valve by hand (mode MAN): left button OPEN, right button CLOSE',spring=True,**OF)
    k,a=O('cab-vs-man'),O('press-valve-sel'); x,y=X(109),475.; q=[(-55,'AUTO'),(0,'ALTN'),(55,'MAN')]; p.sel(x,y,[(-55,'AUTO',0),(0,'ALTN',1),(55,'MAN',2)],k,'PressMode','x',d=16,ts=1.8,lr=12.); anims[-1].update(prop={'sum':[[k,2.],[a,1.]]}); controls[-1].update(action='toggle',tooltip='Pressurisation mode: left button = AUTO / MAN, right button = ALTN',values=[0,1],labels=['AUTO','MAN'],alt=a)
    p.rect(X(7),459,64,38,0x14171A,1); [p.text(X(11),465+i*6.6,l,1.5,0xE6E4DA,'l',False) or p.text(X(67),465+i*6.6,r,1.5,0xE6E4DA,'r',False) for i,(l,r) in enumerate((('FLT ALT','CAB ALT'),('22 000','SEA LEVEL'),('28 000','2 000'),('35 000','5 500'),('41 000','8 000')))]
# ------------------------------------------------------------------------------------------------ lower edge
def strip(p):
    y=539.; T=dict(ts=1.55,ls=1.7,sz=.72); p.mod(3,505,229,64,PLATE); p.text(30,510,'RETRACTABLE',1.6); p.text(91,510,'FIXED',1.6); p.text(153,510,'RUNWAY TURNOFF',1.6); p.text(62,565,'LANDING LIGHTS',1.8)
    for x,s in((16,'l'),(45,'r')):
        e=f'b/x/landing-light-extend-{s}'; ll='controls/light-landing'; p.tog(x,y,ll,'LandRetr_'+s,s.upper(),('RETRACT','EXTEND','ON'),(0,1),f'Retractable landing light {s.upper()}: left button = RETRACT / ON (all landing lights together), right button = EXTEND without light',labels=['RETRACT','ON'],drv=({'sum':[[ll,2.],[e,1.]]},[(0,0),(1,1),(2,2),(3,2)]),alt=e,**T)
    for x,s in((78,'l'),(105,'r')): p.tog(x,y,'controls/light-landing','LandFixed_'+s,s.upper(),('OFF','ON'),(0,1),f'Fixed landing light {s.upper()} (all landing lights together)',**T)
    for x,s in((139,'l'),(166,'r')): p.tog(x,y,'controls/light-turnoff','Turnoff_'+s,s.upper(),('OFF','ON'),(0,1),f'RUNWAY TURNOFF light {s.upper()} (both together)',**T)
    p.tog(206,y,'controls/light-taxi','Taxi','TAXI',('OFF','ON'),(0,1),'TAXI light',**T)
    p.mod(234,505,48,64); p.tog(258,y,'controls/apu-master','Apu','APU',('OFF','ON','START'),(0,1),'APU: left button = ON / OFF, right button = START',labels=['OFF','ON'],drv=({'sum':[['controls/apu-master',1.],['controls/apu-start',.1],['controls/press/Sw_Apu',10.]]},[(0,0),(.1,0),(1,1),(1.1,1),(10,0),(10.1,0),(11,1),(11.1,2)]),alt='controls/apu-start',ts=1.7,ls=2.1,sz=.8)
    p.mod(284,505,122,64); p.text(345,510,'ENGINE START',1.8)
    for n,x in((1,306),(2,384)): p.sel(x,y+4,[(-88,'GRD',0),(-34,'OFF',1),(34,'CONT',2),(88,'FLT',3)],f'b/start-{n}',f'Start{n}',f'ENGINE START {n}: GRD (springs back) / OFF / CONT / FLT',d=17,ts=1.55,lr=11.6); p.text(x,562,str(n),2.4)
    p.tog(345,y+2,'b/x/ign','Ignition','',('IGN L','BOTH','IGN R'),(-1,0,1),'Ignition select: IGN L / BOTH / IGN R',**T)
    p.mod(408,505,279,64,PLATE); p.text(547,565,'EXTERIOR LIGHTS',1.8); n_,s_='controls/light-nav','controls/light-strobe'; p.tog(430,y,'controls/light-logo','Logo','LOGO',('OFF','ON'),(0,1),'LOGO lights',**T); p.tog(480,y,n_,'Position','POSITION',('STROBE &\nSTEADY','OFF','STEADY'),(0,1),'POSITION: left button = STEADY / OFF, right button = strobes',labels=['OFF','STEADY'],drv=({'sum':[[n_,-1.],[s_,3.]]},[(-1,2),(0,1),(.5,0)]),alt=s_,**T); p.tog(546,y,'controls/light-beacon','AntiColl','ANTI COLLISION',('OFF','ON'),(0,1),'ANTI COLLISION light',**T); p.tog(605,y,'controls/light-wing','WingLt','WING',('OFF','ON'),(0,1),'WING ice inspection lights',**T); p.tog(655,y,'b/x/light-wheel-well','WheelWell','WHEEL WELL',('OFF','ON'),(0,1),'WHEEL WELL lights',**T)
# ------------------------------------------------------------------------------------------------ aft overhead panel
def aft():
    p=BP('ovhd_aft',AFT_O,(0,1,0),-AFT_V*-1.,AFT_W,AFT_H,6.,ts=1.6); wx,wy=60.,24.
    p.mod(3,3,225,124,screws=3,holes=[(wx+4,wy,96,24)]); p.win(wx+4,wy,96,24,'IRS',(768,192)); p.sel(38,86,[(-70,'TEST',0),(-35,'TK/GS',1),(0,'PPOS',2),(35,'WIND',3),(70,'HDG/STS',4)],'b/irs/dspl','IrsDspl','IRS display selector DSPL SEL',d=20,ts=1.5,lr=15.,h=6.); p.turn(38,86,'b/irs/bright','IrsBright','IRS display brightness',.05,[0,1],d=11,h=14,fac=270.); p.text(38,62,'DSPL SEL',1.9); p.sel(96,92,[(-40,'L',0),(40,'R',1)],'b/irs/sys','IrsSys','IRS SYS DSPL: left / right',d=14,ts=1.9,lr=11.); p.text(96,75,'SYS DSPL',1.9)
    for i,(t,v) in enumerate((('1',1),('N\n2',2),('3',3),('W\n4',4),('H\n5',5),('E\n6',6),('7',7),('S\n8',8),('9',9),('ENT',10),('0',0),('CLR',11))): p.push(149+(i%3)*24,28+(i//3)*24.5,16,14.5,t,'b/irs/key',f'IrsKey{v}',f'IRS keyboard: {t.replace(chr(10)," ")}',act='set',val=v,ts=2.6 if '\n' in t else 3.2,face=0x343A40)
    # leading edge devices
    p.mod(3,129,225,88,screws=2); p.text(115,134.5,'LE DEVICES',2.); p.poly([(98,212),(108,146),(122,146),(132,212)],0x4A525A,False)
    for s in(-1,1):
        for i in range(4): x,y=115+s*(34+i*22),150+i*9.; n=(4-i) if s<0 else 5+i; [p.lamp(x,y+j*4.6,17,3.8,t,c,LT(k),.5,99,f'Slat{n}_{j}',.3) for j,(t,c,k) in enumerate((('TRANSIT','AMBER','le-transit'),('EXT','GREEN','le-ext'),('FULL EXT','GREEN','le-full')))]; p.box(x-9.4,y-3.2,18.8,15.6,lw=.35); p.text(x,y-6.,str(n),1.6)
        for i in range(2): x,y=115+s*(27+i*20),190+i*5.; n=(2-i) if s<0 else 3+i; [p.lamp(x,y+j*4.6,16,3.8,t,c,LT(k),.5,99,f'Krueger{n}_{j}',.3) for j,(t,c,k) in enumerate((('TRANSIT','AMBER','le-transit'),('EXT','GREEN','le-ext')))]; p.box(x-8.8,y-3.2,17.6,11.,lw=.35); p.text(x,y+11.,str(n),1.6)
    p.text(24,205,'SLATS 1 - 8\nFLAPS 1 - 4',1.5); p.push(208,206,14,9.5,'TEST','b/lights-test','LeTest','LE DEVICES TEST: lights all lamps')
    # inertial reference mode selectors
    p.mod(3,219,225,150,screws=3); p.text(115,226,'IRS',2.6)
    for i,(x,s) in enumerate(((58,'L'),(172,'R'))):
        for j,(t,c,k) in enumerate((('ALIGN','WHITE','irs-align'),('ON DC','AMBER','irs-dc'),('FAULT','AMBER','irs-fault'),('DC FAIL','AMBER','irs-dcfail'))): p.ann(X_(x,j%2),240+(j//2)*12.4,28,10.4,t,c,LT(f'{k}-{i+1}'),f'Irs{s}_{j}')
        p.sel(x,304,[(-90,'OFF',0),(-32,'ALIGN',.6),(32,'NAV',1),(90,'ATT',2)],f'controls/ir-{i+1}',f'Irs_{s}',f'IRS mode selector {s}: OFF / ALIGN / NAV / ATT',d=22,ts=2.,lr=17.,h=15.); p.text(x,268,s,2.8)
    p.ann(115,244,20,10.4,'GPS','AMBER',LT('gps'),'Gps'); p.ann(115,348,30,11,'PSEU','AMBER',LT('pseu'),'Pseu')
    # middle: observer's audio panel, interphone, dome, engine control
    acp(p,271.5,3.,3,False); p.mod(230,3,40,86,None,screws=2); p.mod(420,3,40,86,None,screws=2); p.push(250,46,15,11,None,'b/x/observer-mask','ObsMask','Observer microphone: MASK / BOOM',act='toggle',label='MASK\nBOOM',side='t'); p.push(440,46,15,11,None,'b/x/observer-ptt','ObsPtt','Observer push to talk',label='PTT',side='t')
    p.mod(230,91,114,66); p.text(287,97,'SERVICE INTERPHONE',1.9); p.tog(287,128,O('svce-int'),'ServInt',None,('OFF','ON'),(0,1),'SERVICE INTERPHONE',sz=.85); p.mod(346,91,114,66); p.text(403,97,'DOME WHITE',1.9); p.tog(403,128,'controls/light-dome','Dome',None,('DIM','OFF','BRIGHT'),(.4,0,1),'DOME WHITE light: DIM / OFF / BRIGHT',sz=.85)
    p.mod(230,159,230,122,screws=3); p.text(345,165,'ENGINE',2.1)
    for i,x in enumerate((280,410)):
        k=i+1; p.ann(x,178,38,11,'REVERSER','AMBER',LT(f'reverser-{k}'),f'Reverser{k}'); p.ann(x,192,38,11,'ENGINE\nCONTROL','AMBER',LT(f'eng-control-{k}'),f'EngControl{k}'); p.text(x,205,f'EEC {k}',1.9); y=227.; nm=f'Pb_Eec{k}'; pr=O('n1-mode-'+str(k)); p.bezel(x,y,26,24,1.4,2.2); p.key(x,y,25.6,23.6,3.,node=nm,well=.4,face=0x15171A); p.lamp(x,y-5.6,23,9.6,'ON','WHITE',pr,-.5,.5,f'EecOn{k}',3.06,nm); p.lamp(x,y+5.6,23,9.6,'ALTN','AMBER',pr,.5,9,f'EecAltn{k}',3.06,nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,pr,'toggle',f'EEC {k}: ON / ALTN (N1 by lever position)',labels=['ON','ALTN'],values=[0,1]); gd=f'Gd_Eec{k}'; sx=prism(rr(34,32,2.),9.,10.,bev=.3,holes=[rr(28,26,1.5)]); p.put(join([sx,slab(1.2,32,1,9.2,.3,.2,cx=-16.4),slab(1.2,32,1,9.2,.3,.2,cx=16.4)]),x,y,'guard_black',gd); p.put(slab(28.4,26.4,9.3,9.8,1.,0.),x,y,'guard_clear',gd); p.put(cyl((-18,0,2.8),(18,0,2.8),1.4,n=10),x,y-17.6,'metal'); anim(gd,'rotate',p.u,p.P(x,y-17.6,2.8),pr,table=[[0,0.],[1,-98.]]); ctl(gd,pr,'toggle',f'EEC {k} (guard)',labels=['ON','ALTN'],values=[0,1])
    p.mod(230,283,230,86,screws=2); p.text(345,290,'LANDING GEAR',2.)
    for t,x,y,k in(('NOSE\nGEAR',345,312,'gear-nose-green'),('LEFT\nGEAR',302,338,'gear-left-green'),('RIGHT\nGEAR',388,338,'gear-right-green')): p.ann(x,y,30,13,t,'GREEN',LT(k),'Aft_'+k)
    # right: oxygen, recorder, warning tests, emergency locator
    p.mod(462,3,225,86,screws=2); gx,gy=505.,44.; ang=lambda v: -135+v*13.5; p.dial(gx,gy,24.,glass=False); p.ticks(gx,gy,19.6,23.6,range(0,21,2),ang,.6); p.nums(gx,gy,15.4,(0,5,10,15,20),ang,2.); p.text(gx,gy+11,'PSI X 100',1.2,WHT); p.text(gx,12,'CREW OXYGEN',1.9); p.needle(gx,gy,20.,'CrewOxy','sys/oxygen/crew-psi',[[0,ang(0)],[2000,ang(20)]],1.6); p.tog(590,48,O('mask-man-on'),'PassOxy','PASS\nOXYGEN',('NORMAL','ON'),(0,1),'PASS OXYGEN: ON drops the passenger masks',guard='red',closed=0,sz=.95); p.ann(650,48,34,13,'PASS OXY\nON','AMBER',LT('pass-oxy'))
    p.mod(462,91,225,66,screws=2); p.text(520,97,'FLIGHT RECORDER',1.9); p.tog(500,128,'b/x/fdr-test','FdrTest',None,('TEST','NORMAL'),(1,0),'FLIGHT RECORDER: TEST / NORMAL',guard='red',closed=0,sz=.85); p.ann(548,128,28,12,'OFF','AMBER',LT('fdr-off'),'FdrOff'); p.text(640,97,'MACH AIRSPEED\nWARNING TEST',1.7)
    for i,x in enumerate((618,662)): p.push(x,128,17,13,None,'b/test/mach-'+str(i+1),f'MachTest{i+1}',f'MACH AIRSPEED WARNING TEST NO. {i+1}',label=f'NO. {i+1}',side='b')
    p.mod(462,159,225,66,screws=2); p.text(520,165,'STALL WARNING TEST',1.9)
    for i,x in enumerate((498,542)): p.push(x,194,17,13,None,'b/test/stall-'+str(i+1),f'StallTest{i+1}',f'STALL WARNING TEST NO. {i+1}',label=f'NO. {i+1}',side='b')
    p.text(640,165,'STALL WARNING',1.7); p.tog(640,196,'b/stall-warn-off','StallCb',None,('OFF','ON'),(1,0),'Stall warning computers (circuit breaker of the simulation: silences the stick shaker)',guard='red',closed=0,sz=.85)
    p.mod(462,227,225,66,screws=2); p.text(520,233,'ELT',2.1); p.tog(500,264,O('elt'),'Elt',None,('ARM','ON'),(0,1),'Emergency locator transmitter: ARM / ON',guard='red',closed=0,sz=.85); p.ann(548,264,28,12,'ELT','AMBER',O('elt'),'EltOn'); p.text(640,233,'EMERGENCY CABIN CALL',1.6); p.push(640,264,18,13,None,O('call-all'),'CabinCall','Chime at all cabin stations',label='ALL STATIONS',side='b')
    p.mod(462,295,225,74,screws=2); p.rect(474,304,201,56,0x14171A,1); p.text(574.5,332,'737-800\nMAX OPERATING ALTITUDE 41 000 FT\nMAX TAKEOFF AND LANDING 8 400 FT\nMAX FLAP EXTENSION 20 000 FT',2.1,0xE6E4DA,glow=False); p.put(slab(AFT_W,AFT_H,-9.,-6.4,1,0),AFT_W/2,AFT_H/2,'black_plastic'); return p
def X_(x,j): return x+(-16 if j==0 else 16)
def build(): forward(); aft()
