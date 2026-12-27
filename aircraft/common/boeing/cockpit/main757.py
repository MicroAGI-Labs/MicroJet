"""757 / 767 main instrument panel (two picture tubes above each other for each pilot, round instruments beside them), forward aisle stand (CDUs, EICAS control panel, weather radar) and glareshield with the mode control panel.  Frame of lay757.py."""
from lay757 import *
import main777 as M,main737 as M7,gauges as G; use(M)
from main777 import GS
SHEET=G.sheet(300,300,8.)
VMO,MMO=(350,.86) if Z7 else (360,.86)
PX=474.; TU=dict(ADI=(156.,128.,135.,108.),HSI=(156.,154.,135.,135.),DU=(186.,143.,166.,124.5))     # middle of the pilots' instruments; frame and glass of the picture tubes
YA,YH=126.,271.
def keys(): M7.KEYS=[[('INIT\nREF','INITREF'),('RTE','RTE'),('CLB','CLB'),('CRZ','CRZ'),('DES','DES')],[('DIR\nINTC','DIRINTC'),('LEGS','LEGS'),('DEP\nARR','DEPARR'),('HOLD','HOLD'),('PROG','PROG')],[('MENU','MENU'),('FIX','FIX')],[('PREV\nPAGE','PREV'),('NEXT\nPAGE','NEXT')]]
def tube(p,x,y,screen,px,kind,z=4.2):
    """picture tube: frame with a sloping inner edge round a glass of g x k"""
    w,h,g,k=TU[kind]; p.put(flat_rect(g,k,.5),x,y,'screen_'+screen,'DU_'+screen); p.rect(x-w/2-1,y-h/2-1,w+2,h+2,0x0C0E10,4); p.put(prism(rr(w,h,5.,n=5),-5.,z,bev=1.2,holes=[rr(g+7,k+7,6.,n=5)]),x,y,'du_frame'); a,b=rr(g+7.2,k+7.2,6.,n=5),rr(g-.4,k-.4,4.,n=5); p.put(up(grid(np.stack([np.c_[a,np.full(len(a),z-.7)],np.c_[b,np.full(len(b),.65)]],1),cu=True)),x,y,'black_plastic')
    c=np.array(rr(g-.4,k-.4,4.,n=5)); q=np.array([(-g/2-.4,-k/2-.4),(g/2+.4,-k/2-.4),(g/2+.4,k/2+.4),(-g/2-.4,k/2+.4)])
    for i in range(4): e=c[(np.sign(c[:,0]-0)==np.sign(q[i][0]))&(np.sign(c[:,1])==np.sign(q[i][1]))]; e=e[np.argsort(np.arctan2(*(e-q[i]).T[::-1]))]; o=np.r_[[q[i]],e]; o=o if Polygon(o).exterior.is_ccw else o[::-1]; p.put(prism(o,.52,.62),x,y,'black_plastic')                                  # rounded corners of the glass
    for i in(-1,1):
        for j in(-1,1): p.put(turned([(0,z),(2.,z),(2.,z+.4),(1.5,z+.6),(0,z+.6)],12),x+i*(w/2-5.),y+j*(h/2-5.),'metal_dark')
    scr(screen,px)
def pilot(p,sd,sx,n):
    X=lambda x: x+MIP_W/2; xc=sd*PX; xl,xr=xc-126.,xc+126.; R=37.; who='captain' if sd<0 else 'first officer'; bz=lambda k,y: (X(xc),y,TU[k][0]+1,TU[k][1]+1); s_=sx.upper(); yd=299.; W_=(4.2,6.4)
    a=[(302,2),(452,2),(560,47),(652,91),(699,124),(699,383),(302,383)]; hs=[bz('ADI',YA),bz('HSI',YH)]+G.masiholes(X(xl),128.,R)+G.althole(X(xr),128.,R)+[G.chole(X(xl+k*21),yd,*W_,3) for k in(-1,1)]
    p.poly_mod([(X(sd*x),y) for x,y in a],[(X(sd*x),y) for x,y in((308,8),(308,376),(692,136),(692,376),(446,8),(556,54))],holes=hs); tube(p,X(xc),YA,'ADI_'+s_,(960,768),'ADI'); tube(p,X(xc),YH,'HSI_'+s_,(960,960),'HSI')
    G.masi(p,X(xl),128.,R,'Masi_'+sx,VMO,MMO,marks=('b/spd/v1','b/spd/vr','b/spd/vref','spd/man-0')); k=f'controls/efis-{sx}-std'
    G.altimeter(p,X(xr),128.,R,'Alt_'+sx,'pos/alt-ind-ft','controls/baro-hpa','controls/baro-hpa',f'Altimeter setting ({who}): scroll to set hPa, press = STD (1013)',push=k); nd='Flag_Std_'+sx; fx,fy=X(xr)+R*.02,128+R*.37; p.put(slab(16.4,5.9,1.02,1.3,.4,.1),fx,fy,'needle_amber',nd); m=flat_rect(13.6,5.,1.36); m.UV=LIT.cell('STD','PRINT',13.6,5.); p.put(m,fx,fy,'legend_print',nd); anim(nd,'visible',prop='controls/baro-std',min=.5,max=2)
    G.rmi(p,X(xl),250.,R,'Rmi_'+sx,sx); G.vsi(p,X(xr),250.,R,'Vsi_'+sx)
    # marker lamps, status of the automatic landing
    p.text(X(xl),174.5,'MARKER',1.5); [p.ann(X(xl-24+i*24),185,20,9.5,t,c,'nav/marker/'+q,f'Mkr{t[0]}_{sx}') for i,(t,c,q) in enumerate((('OUTER','BLUE','outer'),('MIDDLE','AMBER','middle'),('INNER','WHITE','inner')))]
    q=f'b/x/asa-{sx}'; T={'sum':[['ap/ann/land',1.],[q,5.],['b/lights-test',5.]]}
    for i,(rows) in enumerate(((('LAND 3','GREEN',2.5,20),('LAND 2','GREEN',1.5,2.5)),(('NO LAND 3','AMBER',1.5,2.5),('NO AUTOLND','AMBER',-1.5,-.5)))):
        x=X(xr-21+i*42); p.rect(x-19.7,175.6,39.4,19.,0x07080A,.8); p.rect(x-19,176.3,38,17.6,0x15171A,.6); p.put(slab(38,17.6,-1.,1.1,.6,.25),x,185.1)
        for j,(t,c,mn,mx) in enumerate(rows): p.text(x,180.7+j*8.8,t,2./p.ts,0x34393E,glow=False); p.lamp(x,180.7+j*8.8,36,8,t,c,T,mn,mx,f'Asa{i}{j}_{sx}',1.16)
    p.text(X(xr),200.5,'AUTOLAND STATUS',1.4); [p.push(X(xr+k*30),201,7,6,None,q,f'AsaTest{"12"[k>0]}_{sx}',f'AUTOLAND STATUS test {"12"[k>0]} ({who})',face=0x1C1E21) for k in(-1,1)]
    # distances and receivers of the radio magnetic indicator
    for k,r in((-1,'l'),(1,'r')): G.counter(p,X(xl+k*21),yd,*W_,f'Dme_{sx}{r}',f'b/cdi/{r}/dme-nm',(100,10,1),999.); G.rmiswitch(p,X(xl+k*21),325,1 if k<0 else 2,f'RmiSel{"12"[k>0]}_{sx}')
    p.text(X(xl),yd,'DME',1.7); p.text(X(xl),325,'RMI',1.7)
    k='controls/true-mag'; p.sq(X(xr-22),322,k,'HdgRef_'+sx,'HDG REF','HDG REF: magnetic north NORM / TRUE (both switches act together)',('NORM','WHITE',k,-.5,.5),('TRUE','GREEN',k,.5,2),labels=('NORM','TRUE'),ls=1.6)
    k='controls/surv-gs-off'; p.sq(X(xr+22),322,k,'BelowGs_'+sx,'BELOW G/S',f'BELOW G/S ({who}): lamp of the glide slope warning, press = INHIBIT',('BELOW\nG/S','AMBER',LT('below-gs')),('INHB','WHITE',k,.5,2),labels=('NORM','INHIBIT'),ls=1.6)
    for x,t,q,nm,tp in((xl,'FOOT AIR',f'controls/foot-warmer-{sx}','FootHt_','FOOT HEATER: air at the feet'),(xr,'WINDSHIELD AIR',f'b/x/windshield-air-{sx}','WsAir_','WINDSHIELD AIR: air along the windshield')): p.dim(X(x),362,q,nm+sx,None,tip=tp,d=12,hi='MAX'); p.text(X(x)-13,356.5,t.replace(' ','\n'),1.4,al='r')
def gear(p,x,y):
    """landing gear lever: wheel shaped knob; UP, OFF, DN"""
    p.rect(x-8,y-44,16,90,0x08090A,3); p.put(prism(rr(17,94,5),0,1.6,bev=.4,holes=[rr(8.6,84,3)]),x,y+1,'metal_dark'); p.text(x,y-51,'UP',2.6); p.text(x-13,y+1,'OFF',2.2,al='r'); p.text(x,y+53,'DN',2.6); Q=rot((0,1,0),90); nd='GearLever'
    p.put(join([slab(5.6,9,-50,46,1.6,.6),turned([(0,40),(4.6,40),(4.6,48),(0,48)],16)]),x,y+1,'metal',nd); p.put(turned([(5.2,-3.8),(7.8,-6.2),(11.8,-6.6),(14.2,-5.2),(15.,-2.6),(15.,2.6),(14.2,5.2),(11.8,6.6),(7.8,6.2),(5.2,3.8)],36).xf(Q,(0,0,54)),x,y+1,'knob_ivory',nd); p.put(turned([(0,-5.),(5.,-5.),(5.6,-3.8),(5.6,3.8),(5.,5.),(0,5.)],22).xf(Q,(0,0,54)),x,y+1,'lever_black',nd)
    anim(nd,'rotate',p.u,p.P(x,y+1,-52),{'sum':[['controls/gear',2.],['b/x/gear-off',1.]]},table=[[0,-20.],[1,0.],[2,20.],[3,20.]]); ctl(nd,'controls/gear','toggle','Landing gear lever: UP / DN, right button = OFF (hydraulic pressure off after the retraction)',values=[0,1],labels=['UP','DN'],alt='b/x/gear-off')
def centre(p):
    X=lambda x: x+MIP_W/2; hd=lambda x,y,t,h=1.8: p.text(X(x),y,t,h)
    # ---- warning lamps, standby engine indicator, automatic brakes
    xa=-250.; p.mod(X(-301),2,100,381,screws=3,holes=[(X(xa),212,71,102)]); W=(('FIRE','RED',LT('fire-warn')),('A/P DISC','RED',LT('ap-disc')),('CABIN ALT','RED',LT('cabin-alt')),('OVSPD','RED','warn/overspeed'),('PULL UP','RED',LT('pull-up')),('CONFIG','RED',{'sum':[[LT('to-config'),1.],['warn/gear-not-down',1.]]}),('WINDSHEAR','RED',LT('windshear')),('A/T DISC','AMBER',LT('at-disc')),('GND PROX','AMBER',{'sum':[[LT('below-gs'),1.],['warn/sink-rate',1.],['warn/terrain',1.]]}),('ALT ALERT','AMBER',LT('alt-alert')))
    for i,(t,c,q) in enumerate(W): p.ann(X(xa-21.5+(i%2)*43),98+(i//2)*12.6,39,10.4,t,c,{'sum':[[q,1.],['b/lights-test',1.]]} if isinstance(q,str) else {'sum':q['sum']+[['b/lights-test',1.]]},'Warn_'+t.replace(' ','').replace('/',''))
    p.put(flat_rect(62,93,-1.2),X(xa),212,'screen_SEI','DU_SEI'); scr('SEI',(256,384)); p.rect(X(xa)-37,160,74,104,0x0C0E10,2); p.put(prism(rr(75,106,3.),-6.,2.6,bev=.8,holes=[rr(63,94,1.5)]),X(xa),212,'black_plastic'); [p.screw(X(xa+i*34.6),212+j*50,1.4,2.6) for i in(-1,1) for j in(-1,1)]
    hd(xa-20,280.5,'STANDBY ENGINE\nINDICATOR',1.4); p.sel(X(xa+22),283,[(-40,'AUTO',0),(40,'ON',1)],'b/sei/on','SeiSel','STANDBY ENGINE INDICATOR: AUTO (shows only when the upper EICAS screen fails) / ON',d=11,ts=1.5,lr=11.2,h=10.); p.line([(X(-296),297),(X(-205),297)],LEG,.4)
    hd(xa,303.5,'AUTO BRAKES',2.); p.sel(X(xa),341,[(-132,'RTO',0),(-95,'OFF',1),(-58,'DISARM',2),(-20,'1',3),(16,'2',4),(52,'3',5),(90,'4',6),(130,'MAX\nAUTO',7)],'b/autobrake','AutoBrake','AUTO BRAKES selector',d=21,ts=1.75,lr=18.6); p.ann(X(xa),374,38,9.,'AUTO BRAKES','AMBER',LT('autobrake-disarm'),'AbDisarm')
    # ---- standby instruments, reserve brakes
    xb=-155.; ys=(131.,201.,264.); p.mod(X(-200),2,100,381,screws=3,holes=[G.hole(X(xb),ys[0],32.)]+G.althole(X(xb),ys[2],28.)); G.horizon(p,X(xb),ys[0],32.,'Stby','b/ins/stby/pitch','b/ins/stby/roll',ils='b/stby/ils'); G.airspeed(p,X(xb),ys[1],28.,'StbyIas'); G.altimeter(p,X(xb),ys[2],28.,'StbyAlt',SALT,BD,'b/stby/baro-d','Standby altimeter setting: scroll to change it against the setting of the captain (hPa)',rng=(-60,60))
    k='b/stby/ils'; p.sel(X(xb+41.5),ys[0]-26,[(-40,'OFF',0),(40,'ILS',2)],k,'StbyIls','Standby horizon: ILS deviation bars OFF / ILS',d=8.,ts=1.15,lr=8.6,h=8.); controls[-1].update(action='toggle',values=[0,2]); nm='Knob_StbyCage'; p.knob(X(xb+41.5),ys[0]+27,9.,'bround',nm,h=12); anim(nm,'translate',p.n,None,'controls/press/'+nm,factor=.004); ctl(nm,'b/x/stby-cage','momentary','Standby horizon: PULL TO CAGE'); p.text(X(xb+41.5),ys[0]+18,'CAGE',1.05)
    p.line([(X(-195),300),(X(-105),300)],LEG,.4); hd(xb-23,305.5,'RESERVE BRAKES',1.35); k='b/x/reserve-brakes'; p.sq(X(xb-23),324,k,'ReserveBrk',None,'RESERVE BRAKES AND STEERING: centre pump of the reserve reservoir ON / OFF',('ON','WHITE',k,.5,2),('LOW\nPRESS','AMBER',LT('brake-press')),labels=('OFF','ON')); p.ann(X(xb-23),343,34,9.,'BRAKE SOURCE','AMBER',LT('brake-press'),'BrakeSource'); p.ann(X(xb-23),355.4,34,9.,'ANTISKID','AMBER',LT('antiskid-inop'),'Antiskid'); k='controls/anti-skid-off'; p.sq(X(xb-23),371,k,'AntiskidSw',None,'ANTISKID ON / OFF',('ON','WHITE',k,-.5,.5),None,values=(0,1),labels=('ON','OFF'),w=17,h=9.6)
    G.smallgauge(p,X(xb+22),327,19.,'BrakePsi','sys/brakes/accu-psi',(0,1000,2000,3000,4000),(-130,-65,0,65,130),'BRAKE PRESS\nPSI X 1000',('0','1','2','3','4'),red=[(3500,4000)]); p.ann(X(xb+22),362,34,9.,'BRAKE TEMP','AMBER',LT('brake-temp'),'BrakeTemp')
    # ---- EICAS
    y1,y2=163.,308.5; p.mod(X(-99),2,198,381,screws=0,holes=[(X(0),y,TU['DU'][0]+1,TU['DU'][1]+1) for y in(y1,y2)]); tube(p,X(0),y1,'DU_UP',(1024,768),'DU'); tube(p,X(0),y2,'DU_LO',(1024,768),'DU')
    # ---- thrust mode select panel, flaps
    xc=150.; p.mod(X(100),2,100,381,screws=3); hd(xc,95,'THRUST MODE',1.8)
    for i,(t,k,tp) in enumerate((('TO/GA','toga','take-off or go-around thrust'),('CLB','clb','climb thrust'),('CON','con','maximum continuous thrust'),('CRZ','crz','cruise thrust'),('1','1','first reduced take-off or climb thrust'),('2','2','second reduced take-off or climb thrust'))): p.pk(X(xc-30+(i%3)*30),108+(i//3)*16,25,12.5,t,'b/tmsp/'+k,'Tmsp_'+k,f'THRUST MODE SELECT {t}: {tp}',ts=2.6)
    p.turn(X(xc+18),151,'b/tmsp/temp-c','TempSel','TEMP SEL: assumed temperature for a reduced take-off thrust (degrees C)',1,[-20,70],d=17,h=14,fac=12.); p.text(X(xc-16),151,'TEMP SEL\n(TO REDUCED)',1.5); p.line([(X(105),167),(X(195),167)],LEG,.4)
    G.flapgauge(p,X(xc),207,34.,'Flap',[(0,-120,'UP'),(1,-72,'1'),(5,-24,'5'),(15,24,'15'),(20,66,'20'),(25,108,'25'),(30,150,'30')])
    for i,(t,q) in enumerate((('LEADING EDGE',{'sum':[[LT('le-transit'),1.],['b/lights-test',1.]]}),('TRAILING EDGE',{'sum':[['b/x/te-disagree',1.],['b/lights-test',1.]]}))): p.ann(X(xc-23+i*46),255.5,42,10.,t,'AMBER',q,'FlapEdge'+'LT'[i])
    p.line([(X(105),266),(X(195),266)],LEG,.4); hd(xc,272,'ALTN FLAPS',1.9)
    for x,t,k,tp in((-26,'LE','b/x/altn-le','leading edge: electric drive of the slats'),(26,'TE','controls/alt-flaps-arm','trailing edge: the flaps then follow the selector below, driven electrically')): p.sq(X(xc+x),293,k,'AltnFlaps'+t,t,'ALTN FLAPS '+t+', '+tp,('ALTN','WHITE',k,.5,2),low=False,labels=('NORM','ALTN'),ls=1.9)
    p.sel(X(xc),335,[(-60,'UP',-1),(0,'OFF',0),(60,'DN',1)],'controls/alt-flaps','AltnFlaps','ALTN FLAPS selector: UP / OFF / DN (with TE)',d=22,ts=1.9,lr=16.); p.rect(X(108),361,84,18,0x2A2119,1); p.text(X(xc),370,('757-200' if Z7 else '767-300ER'),3.2,0xE6E4DA,glow=False)
    # ---- landing gear, ground proximity, limits
    xd=250.; p.mod(X(201),2,100,381,screws=3); gear(p,X(xd-24),154); [p.ann(X(xd+a),105+b,21,11,t,'GREEN',LT(q),'Gear'+t) for a,b,t,q in((20,0,'NOSE','gear-nose-green'),(8.5,14.,'LEFT','gear-left-green'),(32.,14.,'RIGHT','gear-right-green'))]
    p.ann(X(xd+20),135,44,9.6,'GEAR','AMBER',{'sum':[[LT('gear-nose-red'),1.],[LT('gear-left-red'),1.],[LT('gear-right-red'),1.]]},'GearDisagree'); p.ann(X(xd+20),146.6,44,9.6,'DOORS','AMBER',LT('gear-doors'),'GearDoors')
    if not Z7: p.ann(X(xd+20),158.2,44,9.6,'TAIL SKID','AMBER',{'sum':[['b/x/tail-skid',1.],['b/lights-test',1.]]},'TailSkid')
    k='controls/gear-gravity'; p.sq(X(xd+20),186,k,'AltnGear','ALTN GEAR\nEXTEND','ALTN GEAR EXTEND: OFF / DN (opens the locks, the gear falls by its own weight)',('DN','WHITE',k,.5,2),low=False,lid='black',up=1.6,ls=1.5,labels=('OFF','DN')); p.line([(X(206),217),(X(296),217)],LEG,.4)
    hd(xd,223,'GND PROX',1.9)
    for i,(t,k,nm,lo) in enumerate((('G/S\nINHIBIT','controls/surv-gs-off','GpwsGs','INHB'),('FLAP\nOVRD','controls/surv-flap-off','GpwsFlap','OVRD'),('CONFIG\nGEAR OVRD','b/gpws-gear-off','GpwsGear','OVRD'),('TERR\nOVRD','controls/surv-terr-off','GpwsTerr','OVRD'))): p.sq(X(xd-23+(i%2)*46),245+(i//2)*31,k,nm,t,'GND PROX '+t.replace('\n',' '),(lo,'WHITE',k,.5,2),None,ls=1.5,labels=('NORM',lo))
    p.rect(X(206),294,89,84,0x2A2119,1); p.text(X(xd),300.5,'LIMIT SPEEDS (IAS)',1.9,0xE6E4DA,glow=False)
    for i,(a,b) in enumerate((('GEAR OPERATING','270K .82M'),('GEAR EXTENDED','270K .82M'))): p.text(X(210),309+i*7,a,1.6,0xE6E4DA,'l',False); p.text(X(291),309+i*7,b,1.6,0xE6E4DA,'r',False)
    for i,(a,b) in enumerate(zip(('1','5','15','20','25','30'),(240,220,210,195,190,162) if Z7 else (250,230,210,210,180,170))): x=X(212+(i//3)*42); y=327+(i%3)*8.6; p.text(x,y,'FLAPS '+a,1.7,0xE6E4DA,'l',False); p.text(x+37,y,f'{b}K',1.7,0xE6E4DA,'r',False)
    p.text(X(xd),358,'MAX OPERATING ALTITUDE\n'+('42 000 FT' if Z7 else '43 100 FT'),1.6,0xE6E4DA,glow=False); p.text(X(xd),371,'ALTN FLAPS MAX ALTITUDE 20 000 FT',1.35,0xE6E4DA,glow=False)
BD={'sum':[['controls/baro-hpa',1.],['b/stby/baro-d',1.]]}; SALT={'sum':[['pos/alt-ind-ft',1.],['b/stby/baro-d',27.3]]}
def main_panel():
    p=deck('main',MIP_TOP,TILT,MIP_W,MIP_H,6.,ts=1.85)
    for sd,sx,n in SIDES: pilot(p,sd,sx,n)
    centre(p); return p
def side_clock(sd,sx,n):
    """outer panel turned towards the pilot: clock, instrument source selectors, lights and heaters"""
    a=44.; w,H=150.,257.; y0=126.; e=MIP_TOP+np.array([S(TILT)*y0*.001,sd*.7005,-C(TILT)*y0*.001]); u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(TILT)+np.array([0,0,-C(TILT)]); p=BP('clk_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,6.5); Y=(lambda t:t) if sd>0 else (lambda t:w-t); x,y=Y(48),52.
    p.mod(0,0,w,H,screws=3,holes=[(x,y,78,78,39)]); p.put(flat_rect(68,68,-1.),x,y,'screen_CLOCK_'+sx.upper(),'DU_CLOCK_'+sx.upper()); scr('CLOCK_'+sx.upper(),(256,256)); p.put(slab(76,76,-8,-1.6,1,0),x,y,'black_plastic')
    a_,b_=np.array(circle(39.5,48)),np.array(circle(33.6,48)); p.put(up(grid(np.stack([np.c_[a_,np.full(48,0.)],np.c_[a_,np.full(48,2.6)],np.c_[a_*.95,np.full(48,3.6)],np.c_[b_*1.02,np.full(48,2.6)],np.c_[b_,np.full(48,-1.2)]],1),cu=True)),x,y,'black_plastic'); k=f'b/clock/{sx}/'
    for i,(dx,dy,t,pr,ac,tp) in enumerate(((-36,-37,'CHR',f'controls/chrono-{sx}','inc','CHR: stop watch start / stop / zero'),(36,-37,'TIME/DATE',k+'time','inc','TIME/DATE: UTC time, UTC date, manual time, manual date'),(28,41,'-',k+'minus','inc','-: hour of the manual time back'),(40,41,'+',k+'plus','inc','+: hour of the manual time forward'))): nm=f'Pb_Clock{i}_{sx}'; p.put(turned([(0,1),(4.4,1),(4.4,5.6),(3.8,6.4),(0,6.4)],18),x+dx,y+dy,'knob_grey',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,pr,ac,'Clock '+tp); p.text(x+dx,y+dy+(-8. if dy<0 else 8.2),t,1.4)
    p.sel(x-35,y+40,[(-60,'RESET',-1),(0,'HLD',0),(60,'RUN',1)],k+'et','ClockEt_'+sx,'Clock ET: elapsed time RUN / HLD / RESET (springs back)',d=9.5,ts=1.3,lr=8.6,h=9.)
    X=Y(123); p.text(X,9,'INSTR SOURCE\nSELECT',1.5); own,oth=('L','R') if sd<0 else ('R','L')
    p.sel(X,36,[(-50,'L',0 if sd<0 else 2),(0,'C',1),(50,'R',2 if sd<0 else 0)],f'b/x/src-fd-{sx}','SrcFd_'+sx,'FLIGHT DIRECTOR source selector: flight control computer L / C / R',d=12,ts=1.6,lr=10.,h=10.); p.text(X-19,40,'F/D',1.7)
    g=f'b/sw/nav-{sx}'; p.sel(X,65,[(-50,'FMC\nL',0 if sd<0 else 1),(0,'FMC\nR',1 if sd<0 else 0),(50,'CDU',2)],g,'SrcNav_'+sx,'NAV source selector: FMC L / FMC R / CDU',d=12,ts=1.35,lr=10.,h=10.); p.text(X-19,69,'NAV',1.7)
    for i,(t,q,tp) in enumerate((('EFI',f'b/sw/dspl-{sx}','symbol generator NORM / ALTN'),('IRS',f'b/x/src-irs-{sx}','inertial reference unit NORM / ALTN'),('AIR DATA',f'b/sw/adata-{sx}','air data computer NORM / ALTN'))): p.sq(X,90+i*22.,q,f'Src{t.replace(" ","")}_{sx}',t,f'{t} source: {tp}',('ALTN','WHITE',q,.5,2),low=False,labels=('NORM','ALTN'),side='l',ls=1.5,w=17,h=12.)
    p.line([(8,150),(w-8,150)],LEG,.4)
    for i,(t,pr,nm,tp) in enumerate((('PANEL','controls/light-panel','PnlLt_','lettering of the main panel (both knobs act together)'),('FLOOD','controls/light-flood','FloodLt_','flood lights of the main panel (both knobs act together)'),('MAP',f'controls/light-map-{sx}','MapDim_','map light'),('SHOULDER\nHEATER',f'b/x/shoulder-heat-{sx}','ShoulderHt_','air at the shoulder'),('WXR / TERR',f'controls/wxr-bright-{sx}','WxBrt_','brightness of the weather and terrain picture'),('AUDIO\nSPEAKER',f'controls/loudspeaker-{sx}','Spkr_','loudspeaker'))): p.dim(Y(26+(i%3)*49),179+(i//3)*51,pr,nm+sx,t,tip=t.replace('\n',' ')+': '+tp,d=14,ls=1.6,hi='BRT' if i in(0,1,2,4) else 'HIGH')
    return p
def bay():
    keys(); p=deck('bay',BAY_TOP,BAY_TILT,BAY_W,BAY_H,6.5); M7.cdu(p,3.,1.5,1); M7.cdu(p,BAY_W-149.,1.5,2); x=BAY_W/2
    # ---- EICAS control panel
    p.mod(x-111,1.5,222,98,screws=2); X=lambda a: x-111+a; p.text(X(111),8,'EICAS',2.2); p.text(X(38),18,'DISPLAY',1.8)
    p.pk(X(24),31,24,15,'ENGINE','b/dsp/eng','Dsp_eng','ENGINE: secondary engine figures on the lower screen (press again = blank)',ts=2.5); p.pk(X(52),31,24,15,'STATUS','b/dsp/stat','Dsp_stat','STATUS: status page on the lower screen (press again = blank)',ts=2.5); p.pk(X(170),31,24,15,'CANCEL','b/dsp/canc','Dsp_canc','CANCEL: next page of the caution messages, then hides them',ts=2.5); p.pk(X(198),31,24,15,'RECALL','b/dsp/rcl','Dsp_rcl','RECALL: shows the hidden messages again',ts=2.5)
    p.pk(X(38),68,30,15,'EVENT\nRECORD','b/x/event-record','EventRec','EVENT RECORD: stores all engine figures of this moment (overhead: MAN EVENT shows them)',ts=2.2); p.sel(X(89),36,[(-50,'L',0),(0,'AUTO',1),(50,'R',2)],'b/x/eicas-comp','EicasComp','COMPUTER: EICAS computer L / AUTO / R',d=15,ts=1.8,lr=11.6); p.text(X(89),14.5,'COMPUTER',1.7)
    p.dim(X(136),36,'controls/ewd-brightness','DuUp','BRT UPPER',tip='BRT: brightness of the upper EICAS screen',d=14,ls=1.6); p.dim(X(136),75,'controls/sd-brightness','DuLo','BRT LOWER',tip='BRT: brightness of the lower EICAS screen',d=14,ls=1.6); p.sel(X(89),76,[(-50,'L',0),(0,'BOTH',1),(50,'R',2)],'b/x/thr-ref','ThrRef','THRUST REF SET: engine whose reference thrust is set by hand L / BOTH / R',d=15,ts=1.8,lr=11.6); p.text(X(89),54.5,'THRUST REF SET',1.6); p.pk(X(184),68,30,15,'MAX IND\nRESET','b/x/max-ind','MaxInd','MAX IND RESET: clears the highest values shown under N1 and EGT after a limit was passed',ts=2.2)
    # ---- weather radar
    y=101.; p.mod(x-111,y,222,62,screws=2); p.text(X(111),y+6,'WEATHER RADAR',2.); p.sel(X(30),y+34,[(-60,'WX',0),(0,'WX+T',1),(60,'MAP',2)],'controls/wxr-mode','WxrMode','Weather radar mode: WX / WX and turbulence / MAP',d=14,ts=1.7,lr=11.); p.text(X(30),y+15,'MODE',1.7); p.dim(X(76),y+34,'controls/wxr-gain','WxrGain','GAIN',rng=(-1,1),lo='MIN',hi='MAX',tip='Weather radar gain (middle = automatic)',d=13); p.dim(X(120),y+34,'controls/wxr-tilt','WxrTilt','TILT',rng=(-1,1),lo='-15',hi='+15',tip='Weather radar antenna tilt',d=13)
    p.pk(X(164),y+24,22,12,'AUTO','controls/surv-wxr-auto','WxrAuto','Automatic tilt / manual tilt',act='toggle',lit=('GREEN','controls/surv-wxr-auto',-1,.5)); p.pk(X(194),y+24,22,12,'PWS','controls/wxr-pws-off','WxrPws','Predictive windshear warning ON / OFF',act='toggle',lit=('GREEN','controls/wxr-pws-off',-.5,.5)); p.pk(X(179),y+44,30,12,'TEST','b/x/wxr-test','WxrTest','Weather radar test',act='momentary')
    # ---- selective calling
    y=164.5; p.mod(x-111,y,222,66,screws=2); p.text(X(111),y+6,'SELCAL',2.)
    for i,t in enumerate(('VHF L','VHF C','VHF R','HF L','HF R')): k='b/x/selcal-'+t.lower().replace(' ','-'); q=X(27+i*42); p.push(q,y+30,22,17,None,k,'Selcal_'+t.replace(' ',''),f'SELCAL {t}: call lamp, press = reset',face=0x15171A); p.lamp(q,y+30,20,14,'CALL','WHITE',{'sum':[[k,1.],['b/lights-test',1.]]},.5,9,'Selcal_'+t.replace(' ',''),3.07,'Pb_Selcal_'+t.replace(' ','')); p.text(q,y+46,t,1.9)
    p.text(X(111),y+57,'CALL LIGHT: PRESS TO RESET',1.4); return p
def mcp():
    W=ROW_W; H=MCP_H; p=deck('mcp',MCP_TOP,MCP_TILT,W,H,8.); X=lambda t: t; wy,wh=29.,15.; F=[(100,46,0),(214,46,1),(286,46,2),(358,46,3)]; p.mod(0,0,W,H,screws=2,holes=[(x,wy,w,wh) for x,w,k in F])
    for x,w,k in F: p.win(x,wy,w,wh,'MCP',(1536,128),(k/4,0,(k+1)/4,1),1.2)
    def B(x,y,t,k,tip,lamp=None,w=17.,h=15.):
        nm='Pb_Mcp_'+k; n=t.count('\n'); p.key(x,y,w,h,3.2,node=nm,face=0x1C1E21,well=.7); p.text(x,y+(1.2 if lamp else 0),t,min(2.9,(w-2.4)/CW(t),(h-4.)/(1+1.5*n))/p.ts,WHT)
        if lamp: p.rect(x-w*.32,y-h/2+1.3,w*.64,1.9,0x0A0F0B,.3); p.lamp(x,y-h/2+2.25,w*.6,1.7,'|','GREEN',f'ap/b/{lamp}',.5,99,'Mcp_'+k,3.27,nm)
        anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,'ap/cmd/b-'+k,'set',tip,value=1)
    for i,x in((1,15),(2,466)): p.tog(x,62,f'controls/fd-{i}',f'Fd{i}',None,('F/D ON','OFF'),(1,0),f'F/D: flight director {"left" if i==1 else "right"}',sz=.62,ts=1.7)
    p.tog(44,29,'controls/at-arm','AtArm',None,('A/T ARM','OFF'),(1,0),'A/T ARM: autothrottle',sz=.62,ts=1.7); q='EPR' if Z7 else 'N1'; B(44,61,q,'n1',q+': autothrottle holds the thrust limit','n1'); B(68,29,'SEL','co','SEL: speed window shows knots or Mach',w=13.,h=12.)
    p.text(100,9.,'IAS / MACH',2.); p.turn(100,57,'ap/target-spd-kt','McpSpd','Speed selector: scroll to set, press = speed intervention in VNAV',1,[100,360],d=19,h=16,push='ap/cmd/b-spdintv',alt=dict(when='ap/spd-is-mach',prop='ap/target-mach',step=.01,range=[.4,.86])); B(100,83.5,'SPD','speed','SPD: autothrottle holds the selected speed','speed',h=13.)
    for y,t,k,tp in((30,'LNAV','lnav','LNAV: lateral path of the FMC'),(54.5,'VNAV','vnav','VNAV: vertical path of the FMC'),(79,'FL CH','lvlchg','FL CH: flight level change')): B(150,y,t,k,tp,k)
    p.text(214,9.,'HDG',2.); p.sel(214,56,[(-90,'AUTO',0),(-58,'5',1),(-30,'10',2),(30,'15',3),(58,'20',4),(90,'25',5)],'controls/bank-limit','BankLimit','Bank angle limit (outer ring)',d=24,ts=1.5,lr=15.6,h=5.); p.turn(214,56,'ap/target-hdg-deg','McpHdg','Heading selector: scroll to set, press = SEL (turns to the selected heading)',1,[0,359],d=16.5,h=16,push='ap/cmd/b-hdgsel'); p.text(190,65,'BANK\nLIMIT',1.4); p.text(233,65,'SEL',1.6); B(214,83.5,'HOLD','hdghold','HOLD: holds the present heading','hdghold',h=13.)
    p.text(286,9.,'VERT SPD',2.); x,y=286,66.; p.rect(x-9.5,y-23,19,46,0x0A0B0D,3); p.put(prism(rr(20,48,3),0,2.,bev=.5,holes=[rr(12,40,2.)]),x,y,'metal_dark'); R=26.; a=np.linspace(0,2*np.pi,28*4,endpoint=False); q=R-1.*(.5-.5*np.cos(a*28)); p.put(prism(np.c_[q*np.sin(a),q*np.cos(a)],-5.2,5.2,bev=.8,smooth=50).xf(XR,(0,0,-14.)),x,y,'knob_ivory','Knob_McpVs'); anim('Knob_McpVs','rotate',p.u,p.P(x,y,-14.),'ap/target-vs-fpm',factor=-.10); ctl('Knob_McpVs','ap/target-vs-fpm','drag','Vertical speed wheel: scroll up = climb',step=100,range=[-8000,6000]); p.text(x-20,y-18,'DN',1.7); p.text(x-20,y+18,'UP',1.7); p.line([(x-20,y-13),(x-20,y+13)],LEG,.5); [p.poly([(x-20,y+k*15),(x-21.8,y+k*11.6),(x-18.2,y+k*11.6)]) for k in(-1,1)]; B(319,83.5,'V/S','vs','V/S: vertical speed mode','vs',h=13.)
    p.text(358,9.,'ALT',2.); p.turn(358,56,'ap/target-alt-ft','McpAlt','Altitude selector: scroll to set, press = altitude intervention in VNAV',100,[0,42000 if Z7 else 43000],d=19,h=16,fac=.12,push='ap/cmd/b-altintv'); B(358,83.5,'HOLD','althold','HOLD: holds the present altitude','althold',h=13.)
    p.text(424,8.,'A/P ENGAGE',2.)
    for i,(t,k) in enumerate((('L','cmd-a'),('C','cmd-b'),('R','cmd-c'))): B(402+i*22,25,'CMD',k,f'A/P ENGAGE {t} CMD: engages the autopilot',k,h=14.); p.text(402+i*22,36.5,t,2.)
    nd='ApDisengageBar'; x,y=424,50.; p.rect(x-23,y-7,46,20,0x0A0B0D,1.5); p.rect(x-21,y+4.5,42,8,0xE0A018,.5); p.put(join([slab(42,13,2.4,6.,2.,.9),slab(42,2.,.5,3.,.5,.2,cy=5.5)]),x,y,'knob_ivory',nd); m=flat_rect(38,7.,6.05); m.UV=LIT.cell('DISENGAGE','PRINT',38,7.); p.put(m,x,y,'legend_print',nd); anim(nd,'translate',p.v,None,'controls/ap-disengage-bar',factor=.0085); ctl(nd,'controls/ap-disengage-bar','toggle','A/P DISENGAGE bar: pull down = autopilots off and locked out',values=[0,1],labels=['UP','DOWN'])
    B(400,80,'LOC','vorloc','LOC: captures the localiser','vorloc'); B(424,80,'B/CRS','bcrs','B/CRS: back course of the localiser (no effect)'); B(448,80,'APP','app','APP: captures localiser and glide slope','app'); controls[[c['node'] for c in controls].index('Pb_Mcp_bcrs')].update(prop='b/x/back-course',action='toggle'); controls[[c['node'] for c in controls].index('Pb_Mcp_bcrs')].pop('value',None); return p
FACE_H=58.
def gs_side(sd,sx,n):
    """glareshield beside the mode control panel: straight padded face with the master warning cap, then the part that is turned towards the pilot with microphone, clock and map light"""
    t=MCP_TILT; v0=np.array([S(t),0,-C(t)]); w0=(GS_Y-ROW_W/2000)*1000-2.; o=MCP_TOP+np.array([0,sd*(ROW_W/2000+.0015),0]); q=BP('gf_'+sx,o if sd>0 else o-np.array([0,w0/1000,0]),(0,1.,0),v0,w0,FACE_H,7.); Y=(lambda a:a) if sd>0 else (lambda a:w0-a); q.poly_mod([(Y(a),b) for a,b in((0,0),(w0,0),(w0,FACE_H),(0,FACE_H))],[(Y(6),6),(Y(6),FACE_H-6),(Y(w0-6),6),(Y(w0-6),FACE_H-6)],col=WING,r=1.)
    x=Y(150); nm='Pb_Master_'+sx; q.rect(x-15,13,30,29,0x08090B,1.5); q.bezel(x,27.5,27,26,1.4,2.4); q.key(x,27.5,26.6,25.6,3.4,node=nm,well=.4,face=0x17191B)
    for dy,tx,c,k in((-6.4,'WARNING','FRED','master-warning'),(6.4,'CAUTION','FAMBER','master-caution')): q.text(x,27.5+dy,tx,2.5/q.ts,0x3C3B38,glow=False); q.lamp(x,27.5+dy,25.4,12.2,tx,c,LT(k),.5,99,f'{k}_{sx}',3.46,nm)
    anim(nm,'translate',-q.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,'warn/ack','set','WARNING / CAUTION: press to reset',value=1)
    a=25.; w,H=240.,FACE_H; u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(t)+np.array([0,0,-C(t)]); e=MCP_TOP+np.array([0,sd*GS_Y,0]); p=BP('gs_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,7.); Y=(lambda a:a) if sd>0 else (lambda a:w-a); GS[sx]=(e,e+sd*u*w*.001,f,v)
    p.poly_mod([(Y(a),b) for a,b in((0,0),(150,0),(150,H-4),(110,H),(0,H))],[(Y(5),5),(Y(5),H-5),(Y(144),6)],col=WING)
    p.mod(min(Y(154),Y(238)),2,84,52,screws=2); p.pk(Y(170),29,12,12,'MIC','com/ptt','Mic_'+sx,'MIC: push to talk',act='momentary',ts=2.); nm='Pb_GsClock_'+sx; x=Y(195); p.text(x,15,'CLOCK',1.7); p.put(turned([(0,0),(7.8,0),(7.8,2.),(6.6,2.6),(6.6,1.4),(0,1.4)],28),x,29,'metal_dark'); p.put(turned([(0,1.2),(6.,1.2),(6.,4.6),(5.2,5.4),(0,5.6)],24),x,29,'knob_ivory',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,f'controls/chrono-{sx}','inc','CLOCK: stop watch start / stop / zero'); p.dim(Y(221),30,f'controls/light-map-{sx}','MapLt_'+sx,'MAP',tip='Map light',d=11.5,ls=1.7); return p
WING=0x2B2622
def build():
    main_panel()
    for sd,sx,n in SIDES: side_clock(sd,sx,n); gs_side(sd,sx,n)
    bay(); mcp()
