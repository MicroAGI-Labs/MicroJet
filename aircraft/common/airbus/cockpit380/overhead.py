"""Overhead panel of the A380.  Art 'up' is towards the tail, as read by a pilot looking up: maintenance panel at the rear, exterior lights at the front."""
from kit import *
import pedestal
W,H=OVH_W,OVH_H; X0,CW=170.,520.
OFF=lambda pr: ('b','OFF','WHITE',pr,.5,2)
FLT=lambda pr: ('t','FAULT','AMBER',pr,.5,2)
ONB=lambda pr,c='BLUE': ('b','ON',c,pr,.5,2)
ENGX=(66.,176.,344.,454.)                                                                     # columns of the four engines, from the left edge of the middle block
def build():
    p=Panel('overhead',OVH_O,(0,1,0),OVH_V,W,H,5.6,rough=.52,ts=1.1,bg=0x20272E); cC=[(6,108),(118,66),(188,78),(270,58),(332,142),(478,126),(608,112),(724,96),(824,96)]; cL=[(6,150),(160,34),(198,176),(378,112),(494,108),(606,114),(724,196)]; cR=[(6,130),(140,96),(240,36),(280,194),(478,84),(566,64),(634,76),(714,86),(804,116)]
    M=[(X0,y,CW,h) for y,h in cC]+[(6.,y,160.,h) for y,h in cL]+[(694.,y,160.,h) for y,h in cR]; [p.rect(*q,PAN,2.) for q in M]
    def K(x,y,l,top='',bot='',pr=None,lit=(),**k): return p.korry(x,y,l,top,bot,w=k.pop('w',14),h=k.pop('h',14),prop=pr,lit=lit,**k)
    def side_title(x0,y,h,t,both=True):
        for x in((x0+7,x0+CW-7) if both else (x0+7,)): [p.text(x,y+h/2+(i-(len(t)-1)/2)*6.,ch,3.6) for i,ch in enumerate(t)]
    x0=X0
    # ------------------------------------------------------------------ maintenance panel
    y=6.; p.text(x0+40,y+8,'FUEL',2.6); K(x0+24,y+32,'REFUEL','','ON',O('refuel'),[ONB(O('refuel'))],name='Pb_Refuel',ls=1.8); K(x0+56,y+32,'AUTO\nGND XFR','','ON',O('auto-gnd-xfr'),[ONB(O('auto-gnd-xfr'))],name='Pb_AutoGndXfr',ls=1.7)
    K(x0+100,y+32,'GND HF\nDATALINK','','OVRD',O('gnd-hf'),[('b','OVRD','WHITE',O('gnd-hf'),.5,2)],name='Pb_GndHf',ls=1.7,guard='black'); K(x0+146,y+32,'CKPT DOOR\nLKG SYS','FAULT','OFF',O('door-lkg-off'),[OFF(O('door-lkg-off')),FLT('sys/doors/cockpit-fault')],name='Pb_DoorLkg',ls=1.7,guard='black')
    p.text(x0+232,y+8,'HYD ELEC PMP',2.4); 
    for i,(l,c) in enumerate((('GREEN','g'),('YELLOW','y'))): K(x0+210+i*42,y+32,l,'FAULT','ON',O(f'hyd-{c}-elec-on'),[ONB(O(f'hyd-{c}-elec-on')),FLT(f'sys/hyd/{c}-elec-fault')],name=f'Pb_Hyd_{c}_elec',tip=f'{l} electric pumps ON (ground service)',ls=1.9)
    p.text(x0+312,y+8,'GND HYD',2.4); 
    for i,(l,k) in enumerate((('G ELEC','g0'),('Y ELEC','y1'),('LG DOOR','l2'))): K(x0+290+i*24,y+32,l,'','ON',O('gnd-hyd-'+k),[ONB(O('gnd-hyd-'+k))],name='Pb_GndHyd_'+k,ls=1.5,tip='Ground hydraulics: '+l)
    p.text(x0+432,y+8,'BAT',2.6); p.rotary(x0+414,y+33,18,[(-90,'ESS',1),(-45,'APU',2),(0,'OFF',0),(45,'BAT 1',3),(90,'BAT 2',4)],'controls/bat-sel','Knob_BatSel',ts=1.8,lr=14.5,tip='Battery voltmeter selector'); p.lcd(x0+484,y+33,38,13,'BATV',(384,128))
    p.line([(x0+8,y+52),(x0+CW-8,y+52)],LEG,.35); p.text(x0+74,y+58,'ENG FADEC GND PWR',2.2)
    for n in range(4): K(x0+26+n*32,y+82,str(n+1),'','ON',O('fadec'),[ONB(O('fadec'))],name=f'Pb_Fadec{n+1}',ls=2.2,guard='black',tip='ENG FADEC GND PWR (one switch for all engines in the simulation)')
    K(x0+166,y+82,'MAINT GND\nCONNECTION','','ON',O('maint-gnd'),[ONB(O('maint-gnd'))],name='Pb_MaintGnd',ls=1.6,guard='black'); K(x0+206,y+82,'REMOTE\nC/B CTL','','ON',O('remote-cb'),[ONB(O('remote-cb'))],name='Pb_RemoteCb',ls=1.7)
    for i,(l,k) in enumerate((('GATELINK','gatelink'),('CAB DATA\nTO NSS','cab-nss'),('OVHD\nFANS RESET','ovhd-fans'))): K(x0+254+i*36,y+82,l,'','OFF',O(k),[OFF(O(k))],name='Pb_'+k,ls=1.6)
    p.text(x0+430,y+58,'ENG MAN START',2.2)
    for n in range(4): K(x0+382+n*32,y+82,str(n+1),'','ON',O(f'man-start-{n+1}'),[ONB(O(f'man-start-{n+1}'))],name=f'Pb_man-start-{n+1}',ls=2.2,guard='black',tip=f'ENG {n+1} MAN START')
    # loudspeaker and stowage opening
    y=118.; p.put(turned([(0,.4),(17,.4),(17,2.6),(20,2.6),(20,0)][::-1],44),x0+84,y+33,'white_paint'); p.put(join([turned([(0,.6),(.8,.6),(.8,.75),(0,.75)],8).xf(np.eye(3),(r*np.cos(a),r*np.sin(a),0)) for r,n in((0,1),(5,6),(10,12),(14.5,18)) for a in np.linspace(0,2*np.pi,n,endpoint=False)]),x0+84,y+33,'black_plastic'); K(x0+140,y+33,None,'','',name='Lt_Mic')
    a=np.linspace(0,np.pi,30); q=np.r_[np.c_[34*np.cos(a),30*np.sin(a)-14],[[-34,-16],[34,-16]]]; p.put(prism(q,-.2,.5,bev=0.),x0+250,y+36,'black_gloss'); p.text(x0+400,y+33,'CKPT\nLOUDSPEAKER',0.1) if False else None
    # ------------------------------------------------------------------ fire
    y=188.; side_title(x0,y,78,'FIRE')
    for n,ex in enumerate(ENGX,1):
        cx=x0+ex; nm=f'Pb_Fire_ENG{n}'; p.frame(cx-50,y+8,100,66,f'ENG {n}',th=3.); pr=f'eng-{n}'; p.bezel(cx,y+29,46,22,2.,3.,mat='guard_red'); p.key(cx,y+29,45,21,4.,node=nm,face=0x6A1512,well=.6); p.text(cx,y+26,'FIRE',3.6,0xF0E4DC,glow=False); p.text(cx,y+33,'PUSH',2.4,0xF0E4DC,glow=False); p.lit(cx,y+29,43,19,'FIRE\nPUSH','RED',f'eng/{n}/fire',.5,2,nm,4.1,parent=nm); anim(nm,'translate',-p.n,None,O('fire-'+pr),factor=.004); ctl(nm,O('fire-'+pr),'toggle',f'ENG {n} FIRE push-button (guarded)'); p.guard(cx,y+29,56,31,'red')
        for i,dx in enumerate((-22,22)): a=O(f'agent-{pr}-{i+1}'); K(cx+dx,y+62,None,'SQUIB','DISCH',a,[('t','SQUIB','WHITE',{'sum':[[O('fire-'+pr),1.],['sys/fire/test',1.]]},.5,9),('b','DISCH','AMBER',{'sum':[[a,1.],['sys/fire/test',1.]]},.5,9)],name=f'Pb_Agent_{pr}_{i+1}',tip=f'ENG {n} AGENT {i+1}'); p.text(cx+dx*1.0,y+51.4,f'AGENT {i+1}',1.8)
    p.text(x0+260,y+48,'TEST',2.2); p.c.drawCircle(x0+260,y+60,8,p.paint(0x15181B)); p.put(turned([(6.6,0),(8.6,0),(8.6,2.6),(7.6,3.2),(6.6,2.4)],30),x0+260,y+60,'metal'); p.put(turned([(0,0),(6.,0),(6.,2.8),(5.2,3.5),(0,3.5)],28),x0+260,y+60,'black_plastic','Pb_FireTest'); anim('Pb_FireTest','translate',-p.n,None,'controls/press/Pb_FireTest',factor=.0016); ctl('Pb_FireTest',O('fire-test'),'momentary','FIRE TEST (engines and APU)')
    # ------------------------------------------------------------------ hydraulics: two pumps per engine
    y=270.; side_title(x0,y,58,'HYD')
    for s,a,b,l,col,c in((-1,ENGX[0],ENGX[1],'GREEN',GRN,'g'),(1,ENGX[2],ENGX[3],'YELLOW',0xE8C040,'y')):
        m=x0+(a+b)/2; p.line([(x0+a,y+8),(x0+b,y+8)],col,.8); p.rect(m-19,y+4,38,8,PAN,1.); p.rect(m-19,y+4,38,8,col,1.,.6,True); p.text(m,y+8,l,2.8,col)
        for n,ex in((1 if s<0 else 3,a),(2 if s<0 else 4,b)):
            cx=x0+ex; pr=O(f'hyd-{c}-eng{n}-off'); p.poly([(cx,y+10),(cx-2.4,y+15),(cx+2.4,y+15)],col); p.line([(cx,y+15),(cx,y+20)],col,.8); p.text(cx,y+22.6,f'ENG {n}',2.); p.line([(cx-30,y+29),(cx+30,y+29)],LEG,.35)
            for t,dx in(('A',-34),('B',34)): p.text(cx+dx,y+29,t,2.4); K(cx+dx,y+42,None,'FAULT','OFF',pr,[OFF(pr),FLT(f'sys/hyd/{c}-eng{n}-fault')],name=f'Pb_Hyd_{c}_eng{n}{t}',tip=f'ENG {n} pumps A and B, {l} (the pair switches together)')
            p.text(cx,y+29,'A+B',2.); K(cx,y+42,None,'','DISC',pr,[('b','DISC','WHITE',pr,.5,2)],name=f'Pb_Hyd_{c}_disc{n}',act='set',guard='red',tip=f'ENG {n} pumps A+B disconnect'); controls[-1]['value']=1
    # ------------------------------------------------------------------ fuel
    y=332.; side_title(x0,y,142,'FUEL'); G=0x5FD08A
    for n,ex in enumerate(ENGX,1):
        cx=x0+ex; p.circ(cx,y+12,5.6,LEG,.6); p.text(cx,y+12,str(n),3.8); xp=cx+30*(1 if n<3 else -1); pr=('controls/fuel-xfeed',O('xfeed-2'),O('xfeed-3'),O('xfeed-b'))[n-1]; p.line([(cx,y+34),(cx,y+19)],G,.8); p.poly([(cx,y+18),(cx-2.2,y+22.4),(cx+2.2,y+22.4)],G); p.line([(cx,y+29),(xp,y+29)],G,.8); K(xp,y+22,None,'OPEN','ON',pr,[('b','ON','WHITE',pr,.5,2),('t','OPEN','GREEN',pr,.5,2)],name=f'Pb_Xfeed{n}',tip=f'CROSSFEED {n}: connects engine {n} to the crossfeed line'); p.text(xp,y+11,f'CROSSFEED {n}',1.8)
        sd=('l-{}','l-{}2','r-{}2','r-{}')[n-1]; p.frame(cx-26,y+38,52,30,f'FEED TK {n}',th=2.)
        for t,dx,k in(('MAIN',-12.5,'main'),('STBY',12.5,'stby')): q=O(f'fuel-{sd.format(k)}-off'); p.text(cx+dx,y+44.6,t,1.6); K(cx+dx,y+57,None,'FAULT','OFF',q,[OFF(q),FLT(f'sys/fuel/{sd.format(k)}-fault')],name=f'Pb_Fuel_feed{n}_{k}',tip=f'FEED TK {n} {t} pump')
    p.line([(x0+ENGX[0]+30,y+29),(x0+ENGX[3]-30,y+29)],G,.8)
    pk=(('L OUTR TK','lo',30,('PMP',)),('L MID TK','lm',86,('FWD','AFT')),('L INR TK','li',152,('FWD','AFT')),('R INR TK','ri',368,('FWD','AFT')),('R MID TK','rm',434,('FWD','AFT')),('R OUTR TK','ro',490,('PMP',)),('TRIM TK','tr',260,('L','R')))
    for l,k,ex,it in pk:
        p.frame(x0+ex-(13 if len(it)<2 else 25),y+74,26 if len(it)<2 else 50,30,l,th=1.8)
        for i,t in enumerate(it): xx=x0+ex+(i-(len(it)-1)/2)*24; q=O(f'fuel-{k}{i+1}-off'); p.text(xx,y+80.4,t,1.6); K(xx,y+92.6,None,'FAULT','OFF',q,[OFF(q),FLT(f'sys/fuel/{k}{i+1}-fault')],name=f'Pb_Fuel_{k}{i+1}',tip=f'{l} {t} pump')
    for l,k,ex,g in(('OUTR TK\nXFR','xo',40,'black'),('MID TK\nXFR','xm',92,'black'),('INR TK\nXFR','xi',144,'black'),('TRIM TK\nXFR','xt',206,None)): q=O(f'fuel-{k}-man'); K(x0+ex,y+128,l,'','MAN',q,[('b','MAN','WHITE',q,.5,2)],name=f'Pb_Fuel_{k}',ls=1.6,guard=g,tip=l.replace('\n',' ')+' manual')
    p.rotary(x0+270,y+126,13,[(-55,'ISOL',-1),(0,'AUTO',0),(55,'FWD',1)],O('trim-feed'),'Knob_TrimFeed',ts=1.7,lr=11.,tip='TRIM TK FEED'); p.text(x0+243,y+115,'TRIM TK FEED',1.6) if False else None
    p.frame(x0+318,y+109,96,30,'JETTISON',th=2.,col=LEG)
    for i,(t,b) in enumerate((('ARM','ON'),('ACTIVE','OPEN'))): q=O('jett-'+t.lower()); p.text(x0+334+i*46,y+116,t,1.7) if False else p.text(x0+326+i*46-(-2),y+126,t,1.6); K(x0+346+i*46,y+126,None,'',b,q,[('b',b,'WHITE' if i==0 else 'GREEN',q,.5,2)],name=f'Pb_Jett{t}',guard='red',tip='FUEL JETTISON '+t)
    # ------------------------------------------------------------------ electrics
    y=478.; side_title(x0,y,126,'ELEC')
    for i,(l,k) in enumerate((('BAT 1','bat-1'),('BAT 2','bat-2'),('BAT ESS','bat-e1'),('BAT APU','bat-e2'))): K(x0+34+i*27,y+22,l,'FAULT','OFF',O(k+'-off'),[OFF(O(k+'-off')),FLT(f'sys/elec/{k}-fault')],name='Pb_'+k,ls=1.7)
    for i,(l,k,b) in enumerate((('AC ESS\nFEED','ac-ess-feed','ALTN'),('PAX SYS','pax-sys-off','OFF'),('GALLEY','galley-off','OFF'),('COM-\nMERCIAL 1','comm1-off','OFF'),('COM-\nMERCIAL 2','comm2-off','OFF'),('ELMU','elmu-off','OFF'),('EMER\nCOOL','emer-cool','ON'))): nm='Pb_El_'+k; K(x0+304+i*29,y+23,l,'',b,O(k),[('b',b,'WHITE',O(k),.5,2)],name=nm,ls=1.5)
    K(x0+160,y+22,'SIDE 1&2\nISOL','','ISOL',O('side-isol'),[('b','ISOL','WHITE',O('side-isol'),.5,2)],name='Pb_El_side-isol',ls=1.5)
    yb=y+44.
    for n,ex in enumerate(ENGX,1):
        cx=x0+ex; p.rect(cx-17,yb-3.2,34,6.4,PAN_D,1.); p.rect(cx-17,yb-3.2,34,6.4,G,1.,.6,True); p.text(cx,yb,f'AC BUS {n}',2.2); p.line([(cx-17,yb+3.2),(cx-17,yb+62)],G,.7); e=x0+ex+17
        K(cx+20,yb+18,f'EXT {n}','AVAIL','AUTO','controls/ext-power',[('t','AVAIL','GREEN','sys/elec/ext-avail',.5,2),('b','ON','BLUE','sys/elec/ext',.5,2)],name=f'Pb_Ext{n}',ls=1.7,lab_dy=-9.6,tip=f'EXT {n} (the four ground sockets switch together)')
        K(cx-17,yb+36,f'GEN {n}','FAULT','OFF',O(f'gen-{n}-off'),[OFF(O(f'gen-{n}-off')),('t','FAULT','AMBER',f'sys/elec/gen-{n}-lamp',.5,2)],name=f'Pb_Gen{n}',ls=1.8,lab_dy=-9.8); p.poly([(cx-17,yb+4),(cx-19.2,yb+8.4),(cx-14.8,yb+8.4)],G)
        K(cx-17,yb+67,f'DRIVE {n}','FAULT','DISC',O(f'drive-{n}-disc'),[('b','DISC','WHITE',O(f'drive-{n}-disc'),.5,2),('t','FAULT','AMBER',f'sys/elec/drive-{n}-fault',.5,2)],name=f'Pb_Drive{n}',ls=1.8,guard='red',lab_dy=-13.4)
    p.line([(x0+ENGX[0]+17,yb),(x0+ENGX[1]-17,yb)],G,.7); p.line([(x0+ENGX[1]+17,yb),(x0+ENGX[2]-17,yb)],G,.7); p.line([(x0+ENGX[2]+17,yb),(x0+ENGX[3]-17,yb)],G,.7)
    K(x0+260,yb+18,'BUS TIE','','OFF',O('bus-tie-off'),[OFF(O('bus-tie-off'))],name='Pb_El_bus-tie',ls=1.9,lab_dy=-9.8); p.line([(x0+246,yb+60),(x0+246,yb+46),(x0+274,yb+46),(x0+274,yb+60)],G,.7); p.line([(x0+260,yb+46),(x0+260,yb+26)],G,.7)
    for i,t in enumerate('AB'): K(x0+246+i*28,yb+64,f'APU GEN {t}','FAULT','OFF',O('apu-gen-off'),[OFF(O('apu-gen-off')),FLT('sys/elec/apu-gen-fault')],name=f'Pb_ApuGen{t}',ls=1.6,lab_dy=-9.8,tip=f'APU GEN {t} (both generators switch together)')
    # ------------------------------------------------------------------ air
    y=608.; side_title(x0,y,112,'AIR'); p.line([(x0+40,y+38),(x0+480,y+38)],G,.7); p.line([(x0+34,y+86),(x0+486,y+86)],G,.7)
    for l,ex,k in(('PACK 1',40,'pack-1'),('PACK 2',480,'pack-2')): K(x0+ex,y+32,l,'FAULT','OFF',O(k+'-off'),[OFF(O(k+'-off')),FLT(f'sys/cond/{k}-fault')],name='Pb_'+k,ls=2.); p.line([(x0+ex,y+40),(x0+ex,y+86)],G,.7)
    for l,ex,k in(('HOT AIR 1',76,'hot-air-1'),('HOT AIR 2',444,'hot-air-2')): K(x0+ex,y+32,l,'FAULT','OFF',O(k+'-off'),[OFF(O(k+'-off')),FLT(f'sys/cond/{k}-fault')],name='Pb_'+k,ls=1.8)
    p.rotary(x0+260,y+32,15,[(-60,'MAN',0),(-20,'LO',1),(20,'NORM',2),(60,'HI',3)],O('air-flow'),'Knob_AirFlow',ts=1.8,lr=12.4,tip='AIR FLOW selector'); p.text(x0+260,y+9,'AIR FLOW',2.)
    for l,ex,k in(('COCKPIT',170,'temp-ckpt'),('CABIN',350,'temp-cabin')): cx=x0+ex; p.arc(cx,y+32,11.4,-60,60,LEG,.6); p.text(cx-13,y+37,'COLD',1.7,al='r'); p.text(cx+13,y+37,'HOT',1.7,al='l'); p.text(cx,y+14,l,2.1); p.knob(cx,y+32,15,'cream','Knob_'+k); anim('Knob_'+k,'rotate',-p.n,p.P(cx,y+32),O(k),table=[[-1,-60.],[1,60.]]); ctl('Knob_'+k,O(k),'drag',l+' temperature',range=[-1,1],step=.05)
    K(x0+116,y+32,'RAM AIR','','ON',O('ram-air'),[('b','ON','WHITE',O('ram-air'),.5,2)],name='Pb_RamAir',ls=1.8,guard='black'); K(x0+404,y+32,'CAB FANS','','OFF',O('cab-fans-off'),[OFF(O('cab-fans-off'))],name='Pb_CabFans',ls=1.7)
    for n,ex in enumerate((70.,150.,370.,450.),1): k=f'bleed-{n}'; K(x0+ex,y+86,f'ENG {n}\nBLEED','FAULT','OFF',O(k+'-off'),[OFF(O(k+'-off')),('t','FAULT','AMBER',f'eng/{n}/bleed-fault',.5,2)],name='Pb_'+k,ls=1.7)
    p.rotary(x0+260,y+84,16,[(-50,'CLOSE',0),(0,'AUTO',1),(50,'OPEN',2)],O('xbleed'),'Knob_Xbleed',ts=1.9,lr=13.,tip='X BLEED selector'); p.text(x0+260,y+61,'X BLEED',2.); K(x0+206,y+86,'APU\nBLEED','FAULT','ON','controls/apu-bleed',[ONB('controls/apu-bleed'),FLT('sys/bleed/apu-fault')],name='Pb_ApuBleed',ls=1.7); K(x0+314,y+86,'W/S\nDEFOG','','OFF',O('defog-off'),[OFF(O('defog-off'))],name='Pb_Defog',ls=1.7)
    # ------------------------------------------------------------------ anti ice, engine start, cabin pressure
    y=724.; p.text(x0+76,y+7,'ANTI ICE',2.6); [p.line([(x0+a,y+6),(x0+a,y+90)],LEG,.35) for a in(204,300)]
    for i,(l,k,pr) in enumerate((('WING','wing','controls/anti-ice-wing'),('ENG 1','eng1','controls/anti-ice-eng'),('ENG 2','eng2','controls/anti-ice-eng2'),('ENG 3','eng3','controls/anti-ice-eng3'),('ENG 4','eng4','controls/anti-ice-eng4'))): K(x0+(28 if i==0 else 44+i*29),y+34,l,'FAULT','ON',pr,[ONB(pr),FLT(f'sys/ice/{k}-fault')],name='Pb_Ai_'+k,ls=1.8)
    K(x0+60,y+74,'PROBE & WINDOW\nHEAT','FAULT','ON',O('probe-heat'),[ONB(O('probe-heat')),FLT('sys/ice/probe-fault')],name='Pb_Ai_probe',ls=1.7)
    p.text(x0+252,y+7,'ENG START',2.6); p.rotary(x0+252,y+46,21,[(-50,'CRANK',-1),(0,'NORM',0),(50,'IGN\nSTART',1)],'controls/engine-start','Knob_EngStart',ts=2.,lr=17.,tip='ENG START selector',h=15)
    p.text(x0+410,y+7,'CABIN PRESS',2.6)
    for i,(l,k) in enumerate((('CABIN ALT','cab-alt'),('CABIN V/S','cab-vs'))): cx=x0+328+i*72; p.knob(cx,y+56,15,'flute','Knob_'+k,h=12); p.arc(cx,y+56,12,-120,120,LEG,.5); p.text(cx,y+38,l+' TRGT',1.6); anim('Knob_'+k,'rotate',-p.n,p.P(cx,y+56),O(k),factor=120.); ctl('Knob_'+k,O(k),'drag',l+' target',range=[-1,1],step=.05); K(cx+30,y+56,'MODE','','MAN',O(k+'-man'),[('b','MAN','WHITE',O(k+'-man'),.5,2)],name='Pb_'+k+'_man',ls=1.7)
    K(x0+464,y+56,'LDG ELEVN','','MAN',O('ldg-elev-man'),[('b','MAN','WHITE',O('ldg-elev-man'),.5,2)],name='Pb_LdgElev',ls=1.6); K(x0+494,y+56,'DITCHING','','ON',O('ditching'),[('b','ON','WHITE',O('ditching'),.5,2)],name='Pb_Ditching',ls=1.6,guard='red')
    # ------------------------------------------------------------------ exterior lights, APU, signs
    y=824.; p.text(x0+148,y+7,'EXT LT',2.8); p.line([(x0+302,y+6),(x0+302,y+90)],LEG,.35); p.line([(x0+372,y+6),(x0+372,y+90)],LEG,.35)
    E=(('STROBE','strobe',('ON','AUTO','OFF'),(1,.5,0)),('BEACON','beacon',('ON','OFF'),(1,0)),('NAV','nav',('ON','OFF'),(1,0)),('LOGO','logo',('ON','OFF'),(1,0)),('WING','wing',('ON','OFF'),(1,0)),('RWY TURN\nOFF','turnoff',('ON','OFF'),(1,0)),('LAND','landing',('ON','OFF'),(1,0)),('NOSE','taxi',('T.O','TAXI','OFF'),(1,.5,0)))
    for i,(l,k,ps,vs) in enumerate(E): p.toggle(x0+20+i*36,y+54,'controls/light-'+k,'Sw_Lt_'+k,l,ps,vs,tip=l.replace('\n',' ')+' lights',ls=1.9,ts=1.7,sz=1.1)
    p.text(x0+337,y+7,'APU',2.8); K(x0+337,y+34,'MASTER SW','FAULT','ON','controls/apu-master',[ONB('controls/apu-master'),FLT('sys/apu/fault')],name='Pb_ApuMaster',ls=1.9,w=16,h=16); K(x0+337,y+74,'START','AVAIL','ON','controls/apu-start',[('t','AVAIL','GREEN','sys/apu/running',.5,2),ONB('controls/apu-start')],name='Pb_ApuStart',ls=1.9,w=16,h=16)
    p.text(x0+446,y+7,'SIGNS',2.8)
    for i,(l,k,nm,ps,vs,tp) in enumerate((('SEAT BELTS','seat-belts','Sw_SeatBelts',('ON','AUTO','OFF'),(1,.5,0),'SEAT BELTS sign'),('NO MOBILE','no-mobile','Sw_NoMobile',('ON','AUTO','OFF'),(1,.5,0),'NO MOBILE sign'),('EMER EXIT\nLT','emer-exit-lt','Sw_EmerExit',('ON','ARM','OFF'),(1,0,-1),'Emergency exit lights'))): p.toggle(x0+396+i*42,y+54,'controls/'+k,nm,l,ps,vs,tip=tp,ls=1.9,ts=1.7,sz=1.1)
    K(x0+505,y+84,None,'','OFF',None,[('b','OFF','WHITE','controls/emer-exit-lt',-2,-.5)],name='Lt_EmerExit',w=13,h=11)
    columns(p,K)
    for q in M:
        ho=[(X0+484,6+33.,38,13)] if q[0]==X0 and q[1]==6 else ()
        if not (q[0]==694. and q[1]==280): p.module(*q,True,holes=ho)
    p.put(slab(W+20,H+20,-9.,-7.,6.,0.),W/2,H/2,'black_plastic'); return p
RESET=((('PACK 1\nCTL','p1'),('CPCS 1','cpcs'),('AVS 1','avs'),('VCS 1','vcs'),('TCS 1','tcs'),('PRIM 1','*prim')),(('SCS 1','*sec'),('ATC 1','*atc'),('FMC-A','*fms'),('IRS 1','*ir'),('SLATS 1','slat'),('FLAPS 1','*sfcc')),(('RMP 1','*rmp'),('TR 1','*bmc'),('ESS TR','tre'),('AESU 1','*aess'),('FWS 1','*fws'),('ADR 1','*adr')),(('FQMS 1','fqms'),('LGCIS 1','*lgers'),('BSCS 1','*brk'),('CDS 1','*cds'),('SDF 1','*fcdc'),('AFS 1','*afs')),(('CIDS 1','*cids'),('NSS 1','*ois'),('ENG 1\nEIPM','eipa'),('ENG 2\nEIPM','eipb'),('AICU 1','aicu'),('DSMS','dsms')))
def columns(p,K):
    """left and right side of the overhead panel"""
    for sd,x0 in((-1,6.),(1,694.)):
        L=sd<0; s='l' if L else 'r'; k=1 if L else 2; y=6.; p.text(x0+80,y+7,'RESET',2.6)
        for r,row in enumerate(RESET if L else RESET[:4]+(RESET[4],)):
            yy=y+25+r*(27 if L else 23.6); p.rect(x0+10,yy-5.6,140,11.2,0x0E1114,5.6)
            for i,(l,n) in enumerate(row):
                xx=x0+18+i*24.8; rp=O(f'rst-{n.strip("*")}-{k}'); nm=f'Pb_Rst_{n.strip("*")}_{k}'; l=l.replace('1',str(k)) if not L else l; l=l.replace('ENG 2\n','ENG 4\n').replace('ENG 1\n','ENG 3\n') if not L and 'ENG' not in l else l; p.text(xx,yy-(8.8 if '\n' not in l else 9.8),l,1.35)
                p.put(turned([(0,.2),(2.6,.2),(2.6,2.2),(4.,2.4),(4.,7.),(3.4,7.8),(0,7.8)],20),xx,yy,'knob_dark',nm); anim(nm,'translate',p.n,None,rp,factor=.0045); ctl(nm,rp,'toggle',f'{l} reset: pull = off, push = restart'.replace('\n',' '))
        if L:
            y=160.; p.text(x0+96,y+7,'ELT',2.4); K(x0+136,y+18,None,'','ON',O('elt'),[('b','ON','RED','sys/elt',.5,2)],name='Pb_Elt',guard='black'); p.rotary(x0+26,y+20,13,[(-60,'ON',1),(0,'ARMED',0),(60,'RESET',2)],None,style='black',ts=1.6,lr=10.5,start=0.)
            y=198.; cx=x0+66; p.frame(x0+4,y+8,152,50,'APU',th=2.8); nm='Pb_Fire_APU'; p.bezel(cx,y+32,46,24,2.,3.,mat='guard_red'); p.key(cx,y+32,45,23,4.,node=nm,face=0x6A1512,well=.6); p.text(cx,y+29,'FIRE',3.6,0xF0E4DC,glow=False); p.text(cx,y+36,'PUSH',2.4,0xF0E4DC,glow=False); p.lit(cx,y+32,43,20,'FIRE\nPUSH','RED','sys/apu/fire',.5,2,nm,4.1,parent=nm); anim(nm,'translate',-p.n,None,O('fire-apu'),factor=.004); ctl(nm,O('fire-apu'),'toggle','APU FIRE push-button (guarded)'); p.guard(cx,y+32,56,34,'red')
            a=O('agent-apu-1'); K(x0+130,y+36,'AGENT','SQUIB','DISCH',a,[('t','SQUIB','WHITE',{'sum':[[O('fire-apu'),1.],['sys/fire/test',1.]]},.5,9),('b','DISCH','AMBER',{'sum':[[a,1.],['sys/fire/test',1.]]},.5,9)],name='Pb_Agent_apu_1',ls=2.,tip='APU AGENT')
            p.text(x0+80,y+64,'ADIRS',2.8)
            for i,l in enumerate(('1','3','2')):
                cx=x0+30+i*50; dy=8 if i==1 else 0; K(cx,y+86+dy,f'ADR {l}' if i!=1 else 'ADR 3','FAULT','OFF',O(f'adr-{l}-off'),[OFF(O(f'adr-{l}-off')),('t','FAULT','AMBER',f'sys/adr-{l}-lamp',.5,2)],name=f'Pb_ADR{l}',ls=1.7); p.rotary(cx,y+118+dy,15,[(-50,'OFF',0),(0,'NAV',1),(50,'ATT',2)],f'controls/ir-{l}',f'Knob_IR{l}',ts=1.7,lr=12,tip=f'IR {l} mode selector'); p.text(cx,y+138+dy,f'IR {l}',1.9)
            p.text(x0+30,y+160,'PROBE/WINDOW\nHEAT',1.6) if False else None
            y=378.; p.text(x0+80,y+7,'F/CTL',2.8)
            for r,row in enumerate((('PRIM 1','PRIM 2','PRIM 3'),('SEC 1','SEC 2','SEC 3'))):
                for i,l in enumerate(row): q=l.lower().replace(' ','-'); K(x0+32+i*48,y+34+r*44,l,'FAULT','OFF',O(q+'-off'),[OFF(O(q+'-off')),FLT('sys/fctl/'+q.replace('-','')+'-fault')],name='Pb_'+q,ls=2.,guard='black')
            y=494.; p.frame(x0+4,y+8,94,46,'EMER ELEC PWR',th=2.); K(x0+26,y+36,'EMER GEN','FAULT','',O('emer-gen-test'),[FLT('sys/elec/emer-gen-fault')],name='Pb_EmerGen',ls=1.7,act='momentary',tip='EMER GEN TEST'); K(x0+72,y+36,'RAT MAN ON','','ON',O('rat-man-on'),[('b','ON','GREEN','sys/rat/on',.5,2)],name='Pb_RatMan',ls=1.7,guard='red')
            p.text(x0+130,y+8,'RCDR',2.2); K(x0+130,y+36,'GND CTL','','ON',O('rcdr'),[ONB(O('rcdr'))],name='Pb_rcdr',ls=1.7); p.text(x0+80,y+61,'EVAC',2.4); K(x0+26,y+88,'COMMAND','EVAC','ON',O('evac'),[('f','EVAC\nON','RED','cabin/evac-lamp',.5,2)],name='Pb_Evac',ls=1.7,guard='red'); K(x0+72,y+88,'HORN\nSHUT OFF','','',O('horn-off'),name='Pb_HornOff',ls=1.6,act='momentary'); K(x0+116,y+88,'CAPT & PURS\nCAPT','','',O('evac-capt'),name='Pb_EvacCapt',ls=1.6)
            y=606.; p.text(x0+80,y+7,'OXYGEN',2.4); K(x0+30,y+34,'MASK\nMAN ON','','',O('mask-man-on'),name='Pb_MaskMan',ls=1.7,guard='red'); K(x0+80,y+34,'CREW\nSUPPLY','','OFF',O('crew-oxy-off'),[OFF(O('crew-oxy-off'))],name='Pb_CrewOxy',ls=1.7); K(x0+130,y+34,'PASSENGER','SYS','ON',None,[('f','SYS\nON','WHITE','sys/oxygen/pax-masks',.5,2)],name='Lt_PaxOxy',ls=1.6)
            p.line([(x0+6,y+48),(x0+154,y+48)],LEG,.35); p.text(x0+80,y+54,'CALLS',2.4)
            for i,l in enumerate(('MECH','ALL','PURS','FWD','EXIT 2','AFT','REST','EMER')): p.btn(x0+22+(i%4)*38,y+68+(i//4)*24,14,10,l,None,O('call-'+l.lower().replace(' ','')),name='Pb_Call'+l.replace(' ',''),tip='CALL '+l,ls=1.7,side='b',act='momentary')
        else:
            y=140.; p.text(x0+44,y+8,'NSS',2.4); p.text(x0+118,y+8,'CABIN',2.4)
            for i,(xx,yy,l,n,t,b,lit) in enumerate(((26,34,'NSS DATA\nTO AVNCS','nss-avncs','','ON',1),(62,34,'PASSENGER\nINFORMATION','pax-off','','OFF',2),(100,34,'PAX PERS\nELEC SPLY','ifec-off','','OFF',2),(136,34,'LANDSCAPE\nCAMERA','landscape-cam','','OFF',2),(26,74,'CAB SMOKE','cab-smoke','SMOKE','OFF',3),(62,74,'CABIN\nSATCOM','cab-satcom','','OFF',2),(100,74,'TERR SYS','terr-off','FAULT','OFF',4),(136,74,'TCAS','tcas-off','FAULT','OFF',5))):
                nm='Pb_Cs_'+n; K(x0+xx,y+yy,l,t,b,O(n),([('b','ON','BLUE',O(n),.5,2)] if lit==1 else [OFF(O(n))])+([('t','SMOKE','AMBER','sys/smoke/cabin',.5,2)] if lit==3 else [FLT('sys/surv/terr-fault')] if lit==4 else [FLT('sys/surv/tcas-fault')] if lit==5 else []),name=nm,ls=1.6)
            y=240.; p.text(x0+80,y+7,'CVR',2.4); K(x0+22,y+21,None,'TEST','',O('cvr-test'),name='Pb_CvrTest',act='momentary',tip='CVR TEST',w=13,h=12); K(x0+138,y+21,None,'ERASE','',O('cvr-erase'),name='Pb_CvrErase',act='momentary',tip='CVR ERASE',w=13,h=12); p.text(x0+38,y+21,'TEST',1.8); p.text(x0+121,y+21,'ERASE',1.8); p.rect(x0+58,y+12,44,20,0xD8D2BE,3.); p.circ(x0+80,y+22,7,0x23282D,1.6,False)
            pedestal.rmp(p,x0+1.,280.,3,props=1)
            y=478.; p.text(x0+80,y+7,'CARGO AIR COND',2.2); K(x0+30,y+36,'FWD ISOL','FAULT','OFF',O('cargo-fwd-off'),[OFF(O('cargo-fwd-off')),FLT('sys/cond/fwd-cargo-fault')],name='Pb_CargoFwd',ls=1.7); K(x0+130,y+36,'BULK ISOL','FAULT','OFF',O('cargo-bulk-off'),[OFF(O('cargo-bulk-off')),FLT('sys/cond/bulk-cargo-fault')],name='Pb_CargoBulk',ls=1.7); cx,cy=x0+80,y+56; p.arc(cx,cy,11,-60,60); p.text(cx-13,cy+4,'COLD',1.6,al='r'); p.text(cx+13,cy+4,'HOT',1.6,al='l'); p.knob(cx,cy,14,'cream','Knob_CargoTemp'); anim('Knob_CargoTemp','rotate',-p.n,p.P(cx,cy),O('temp-cargo'),table=[[-1,-60.],[1,60.]]); ctl('Knob_CargoTemp',O('temp-cargo'),'drag','Bulk cargo temperature',range=[-1,1],step=.05)
            y=566.; p.text(x0+80,y+7,'VENT',2.4)
            for i,(l,n) in enumerate((('AVNCS\nEXTRACT','avnc'),('COOLING','cool'),('CAB AIR\nEXTRACT','fans'))): K(x0+30+i*50,y+38,l,'FAULT','OFF',O(f'vent-{n}'),[('b','OFF','WHITE',O(f'vent-{n}'),.5,2),FLT(f'sys/vent/{n}-fault')],name='Pb_Vent_'+n,ls=1.7)
            y=634.; p.text(x0+80,y+7,'CARGO SMOKE',2.4)
            for i,(l,n) in enumerate((('FWD','fwd'),('TEST','test'),('AFT/BULK','aft'))): K(x0+30+i*50,y+42,l,'SMOKE' if i!=1 else '','DISCH' if i!=1 else '',O('smoke-'+n),[('t','SMOKE','RED','sys/smoke/'+n,.5,2),('b','DISCH','AMBER','sys/smoke/bottle',-1,.5)] if i!=1 else (),name='Pb_Smk'+n,ls=2.,guard='red' if i!=1 else None,act='toggle' if i!=1 else 'momentary',tip='CARGO SMOKE '+l)
            y=714.; p.text(x0+80,y+7,'MAINT',2.4); K(x0+30,y+40,'MLG BAY\nFIRE TEST','','',O('mlg-test'),name='Pb_MlgTest',ls=1.7,act='momentary'); K(x0+80,y+40,'GND SPLY\nCABIN LT','','ON','controls/light-cabin',[ONB('controls/light-cabin')],name='Pb_CabLt',ls=1.7,tip='Cabin lighting'); K(x0+130,y+40,'RMP 3\nSPARE','','',None,name='Lt_Spare3',ls=1.6)
        y=724. if L else 804.
        if L:
            p.text(x0+80,y+7,'INT LT',2.6)
            for i,(l,k_,nm,ps,vs,tp) in enumerate((('DOME','light-dome','Sw_Dome',('BRT','DIM','OFF'),(1,.4,0),'Dome light'),('STBY\nCOMPASS','light-stby-compass','Sw_StbyComp',('ON','OFF'),(1,0),'Standby compass light'),('ANN LT','ann-light','Sw_AnnLt',('TEST','BRT','DIM'),(2,0,1),'Annunciator lights'))): p.toggle(x0+30+i*48,y+48,'controls/'+k_,nm,l,ps,vs,tip=tp,ls=1.9,ts=1.7,sz=1.)
            y+=80.; p.line([(x0+6,y),(x0+154,y)],LEG,.35)
        yw=y+ (44. if L else 48.); p.rotary(x0+(40 if L else 120),yw+10,19,[(-70,'OFF',0),(-24,'INTMT',1),(24,'SLOW',2),(70,'FAST',3)],f'controls/wiper-{s}',f'Knob_Wiper_{s}',ts=1.9,lr=15.5,title='WIPER',titledy=24,tip='Windshield wiper',h=15); K(x0+(80),yw+14,'RAIN\nRPLNT','','',O(f'rain-rplnt-{s}'),name=f'Pb_RainRplnt_{s}',ls=1.8,act='momentary'); p.pot(x0+(124 if L else 36),yw-10,13,f'controls/light-map-{s}',f'Knob_Map_{s}','READING LT',tip='Reading light'); p.pot(x0+(124 if L else 36),yw+34,13,'controls/light-ovhd','Knob_OvhdInteg'+('' if L else 'R'),'OVHD INTEG LT',tip='Overhead integral lighting')
