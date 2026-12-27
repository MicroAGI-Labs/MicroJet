"""737NG main instrument panel, lower panels, forward electronics bay (CDUs) and glareshield."""
from lay737 import *
SIDES=((-1,'l',1),(1,'r',2)); GS={}                                          # GS: end points of the glareshield panels, used by the shell
def main_panel():
    p=deck('main',MIP_TOP,TILT,MIP_W,MIP_H,6.,ts=1.85); X=lambda x: x+MIP_W/2; YD=232.; hole=lambda x: (X(x),YD,204,204)
    for sd,sx,n in SIDES:                                                   # both pilots' panels: the outline follows the nose
        i0=217. if sd>0 else 219.; a=[(i0,2),(545,2),(640,92),(671,150),(671,343),(i0,343)]; p.poly_mod([(X(sd*x),y) for x,y in a],[(X(sd*x),y) for x,y in((i0+5,50),(i0+5,337),(661,162),(664,336),(436,338),(434,20),(538,12))],holes=[hole(sd*549),hole(sd*321)])
        p.square_du(X(sd*549),YD,'DU_OL' if sd<0 else 'DU_OR'); p.square_du(X(sd*321),YD,'DU_IL' if sd<0 else 'DU_IR')
        # which picture on which display unit
        p.box(X(sd*451)-76,49,152,75,lw=.4); a=[(-88,'OUTBD\nPFD',0),(-44,'NORM',1),(0,'INBD\nENG PRI',2),(44,'INBD\nPFD',3),(88,'INBD\nMFD',4)] if sd<0 else [(-88,'INBD\nMFD',0),(-44,'INBD\nPFD',1),(0,'INBD\nENG PRI',2),(44,'NORM',3),(88,'OUTBD\nPFD',4)]; p.sel(X(sd*487),101,a,f'b/du/main-{sx}','MainDu_'+sx,'MAIN PANEL DUs selector',d=20,ts=1.6,lr=15.5); p.text(X(sd*487),55,'MAIN PANEL DUs',2.1)
        p.sel(X(sd*411),101,[(-55,'ENG\nPRI',0),(0,'NORM',1),(55,'ND',2)],f'b/du/lower-{sx}','LowerDu_'+sx,'LOWER DU selector',d=20,ts=1.6,lr=15.5); p.text(X(sd*411),55,'LOWER DU',2.1)
        # warning lights of autopilot, autothrottle and flight management computer
        p.box(X(sd*318)-41,55,82,26,lw=.4)
        for i,(t,lamp,pr,ac,nm) in enumerate((('A/P\nP/RST',LT('ap-disc'),'ap/cmd/b-ap-disc','set','Autopilot'),('A/T\nP/RST',LT('at-disc'),'ap/cmd/b-at-disc','set','Autothrottle'),('FMC\nP/RST',LT('fmc-alert'),'b/fwd/fmc-reset','momentary','FMC'))):
            x=X(sd*318)+(i-1)*26; b=p.push(x,68,23,17,None,pr,f'Afds{i}_{sx}',nm+' warning light: press to reset',act=ac,val=1 if ac=='set' else None,face=0x15171A,z=2.2); p.text(x,68,t,1.9,0x3A3F44,glow=False); p.lamp(x,68,22,16,t,'FRED' if i<2 else 'FAMBER',lamp,.5,99,f'Afds{i}_{sx}',2.27,b)
        nm=f'Pb_BelowGs_{sx}'; x=X(sd*592); p.rect(x-15,107,30,14,0x07080A,.8); p.key(x,114,27,11,1.4,node=nm,face=0x15171A,well=.4); p.text(x,114,'BELOW G/S\nP-INHIBIT',1.8,0x3A3F44,glow=False); p.lamp(x,114,26,10,'BELOW G/S\nP-INHIBIT','AMBER',LT('below-gs'),.5,99,'BelowGs_'+sx,1.47,nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0012); ctl(nm,'controls/surv-gs-off','toggle','BELOW G/S light: press to inhibit the glide slope warning')
        p.ann(X(sd*340),100,38,11,'CABIN\nALTITUDE','RED',LT('cabin-alt'),'CabinAlt_'+sx); p.ann(X(sd*297),100,38,11,'TAKEOFF\nCONFIG','RED',LT('to-config'),'ToConfig_'+sx)
    p.ann(X(-340),113.5,38,11,'STAB OUT\nOF TRIM','AMBER',LT('stab-out-of-trim')); p.ann(X(-297),113.5,38,11,'SPEED BRAKE\nARMED','GREEN',LT('speedbrake-armed')); p.ann(X(-297),88.5,38,9,'SPEED BRAKE\nDO NOT ARM','AMBER',LT('speedbrake-dna')); p.ann(X(297),113.5,38,11,'SPEEDBRAKES\nEXTENDED','AMBER',LT('speedbrake-ext')); p.tog(X(-243),92,'controls/ann-light','Lights','LIGHTS',('TEST','BRT','DIM'),(2,0,1),'Master lights TEST / BRT / DIM',ts=1.7,ls=2.,sz=.9)
    # ---- strip with the yaw damper indicator, the standby instrument and the limit placard
    sx=-151.5; p.mod(X(-217.5),2,131.5,341,holes=[(X(sx),190,100,100)],screws=3); gx,gy=X(sx),92.; p.dial(gx,gy,18.); p.text(gx,64,'YAW DAMPER',1.9); [p.line([(gx+k*5.8,gy+3),(gx+k*5.8,gy+(9 if k%2==0 else 7))],WHT,.6) for k in range(-2,3)]
    for k in(-1,1): p.poly([(gx+k*13.4,gy-6),(gx+k*8.6,gy-8.4),(gx+k*8.6,gy-3.6)],WHT,False)
    p.put(prism([(-1.2,-1),(1.2,-1),(1.2,5.4),(0,9),(-1.2,5.4)],1.,1.4),gx,gy+7,'needle_white','Needle_YawDamper'); anim('Needle_YawDamper','translate',p.u,None,'surf/yaw-damper-deg',table=[[-4,-.0116],[4,.0116]])
    x,y=X(sx),190.; p.put(flat_rect(74,74,1.6),x-3,y-3,'screen_ISFD','DU_ISFD'); scr('ISFD',(512,512)); p.put(prism(rr(98,98,4,n=5),-8,4.2,bev=1.1,holes=[rr(74.6,74.6,2,-3,3)]),x,y,'du_frame')
    for i,(l,pr,ac,tp) in enumerate((('APP','b/isfd/app','inc','approach deviation OFF / ILS'),('HP/IN','b/isfd/hpin','inc','altimeter setting in hPa / inches'),('+','b/isfd/plus','inc','brighter'),('-','b/isfd/minus','inc','dimmer'),('RST','b/isfd/rst','push','attitude reset'))):
        q=(x+42,y-38+i*12.); n=f'Pb_Isfd{i}'; p.put(slab(9.6,7.6,3.6,6.2,1.2,.5),*q,'knob_grey',n); u=LIT.cell(l,'PRINT',8.6,5.2); m=flat_rect(8.6,5.2,6.26); m.UV=u; p.put(m,*q,'legend_print',n); anim(n,'translate',-p.n,None,'controls/press/'+n,factor=.0012); ctl(n,pr,ac,'Standby instrument '+l+': '+tp)
    p.turn(x+40,y+38,'b/isfd/baro','IsfdBaro','Standby altimeter setting: scroll to set, press = STD',1,[940,1060],d=11,h=15,fac=15.,push='b/isfd/std'); anims[-1]['offset']=-15*1013.25
    p.rect(X(sx)-46,248,92,20,0x14171A,1); p.text(X(sx),258,'STANDBY COMPASS\nCORRECTION CARD',1.8,0xD8D6CC,glow=False); p.rect(X(sx)-46,274,92,62,0x14171A,1)
    for i,(a,b) in enumerate((('FLAPS LIMIT (IAS)',''),('1 - 2 - 5','250K'),('10','210K'),('15 / 25','200K / 190K'),('30 / 40','175K / 162K'))): p.text(X(sx)-42,282+i*10.8,a,1.9,0xE6E4DA,'l',False); p.text(X(sx)+42,282+i*10.8,b,1.9,0xE6E4DA,'r',False)
    # ---- centre: engine settings, automatic brakes, flap gauge over the upper display unit
    p.mod(X(-85),2,204,341,holes=[hole(17)],screws=2); p.square_du(X(17),YD,'DU_UP')
    p.sel(X(-59),84,[(-66,'2',0),(-22,'1',1),(22,'AUTO',2),(66,'BOTH',3)],'b/eng/n1-set','N1Set','N1 SET: reference N1 from the FMC (AUTO) or set by hand for engine 1, 2 or both',d=15.5,ts=1.5,lr=11.4,h=5.); p.text(X(-59),62.5,'N1 SET',2.); p.turn(X(-59),84,'b/eng/n1-man','N1Man','N1 SET inner knob: reference N1 by hand',.5,[60,104],d=8.5,h=14,fac=20.)
    p.sel(X(-12),84,[(-100,'AUTO',0),(-66,'V1',1),(-33,'VR',2),(0,'WT',3),(33,'VREF',4),(66,'/',5),(100,'SET',6)],'b/eng/spd-ref','SpdRef','SPD REF: reference speeds from the FMC (AUTO) or set by hand',d=15.5,ts=1.35,lr=11.4,h=5.); p.text(X(-12),62.5,'SPD REF',2.); p.turn(X(-12),84,'b/eng/spd-ref-val','SpdRefVal','SPD REF inner knob: value of the selected reference',1,None,d=8.5,h=14,fac=12.)
    p.tog(X(-59),113,'b/eng/ff','FuelFlow',None,('','',''),(-1,0,1),'FUEL FLOW: left button USED, right button RESET, released RATE',spring=True,sz=.6); p.text(X(-67.5),113,'FUEL\nFLOW',1.6,al='r'); [p.text(X(-51.5),113+k*6.,t,1.5,al='l') for k,t in((-1,'RESET'),(0,'RATE'),(1,'USED'))]
    p.text(X(-12),104,'MFD',1.7); p.push(X(-21),113.5,14.5,10.5,'ENG','b/mfd/eng','MfdEng','MFD ENG: engine page on the lower display unit, second press = blank',act='push'); p.push(X(-3),113.5,14.5,10.5,'SYS','b/mfd/sys','MfdSys','MFD SYS: hydraulic and brake page on the lower display unit, second press = blank',act='push')
    p.ann(X(37),59,27,9.6,'AUTO BRAKE\nDISARM','AMBER',LT('autobrake-disarm')); p.ann(X(37),118,27,8.6,'ANTISKID\nINOP','AMBER',LT('antiskid-inop')); p.sel(X(37),94,[(-118,'RTO',0),(-72,'OFF',1),(-26,'1',2),(16,'2',3),(56,'3',4),(98,'MAX',5)],'b/autobrake','AutoBrake','AUTO BRAKE selector',d=15,ts=1.6,lr=12.); p.text(X(37),72,'AUTO BRAKE',1.6)
    gx,gy=X(91),82.; R=20.5; fl=[0,1,2,5,10,15,25,30,40]; fa=dict(zip(fl,(-90.,-62.,-34.,0.,34.,68.,104.,134.,165.))); ang=lambda v: fa[v]; tb=[[float(k),ang(k)] for k in fl]; p.dial(gx,gy,R,3.); p.ticks(gx,gy,R*.80,R*.97,fl,ang,.7); p.nums(gx,gy,R*.62,fl,ang,1.75,lambda v: 'UP' if v==0 else str(v)); p.text(gx-8.5,gy+8.5,'FLAPS',1.4,WHT); p.needle(gx,gy,R*.86,'FlapR','surf/flap-deg',tb,1.5,z=.8); p.needle(gx,gy,R*.90,'FlapL','surf/flap-deg',tb,1.3,z=1.5)
    p.ann(X(79),114,23,10,'LE FLAPS\nTRANSIT','AMBER',LT('le-transit')); p.ann(X(104),114,23,10,'LE FLAPS\nEXT','GREEN',LT('le-ext'))
    # ---- landing gear
    p.mod(X(119.5),2,97,341,screws=3); gx=X(168)
    for nm,t,dx,y in(('nose','NOSE\nGEAR',0,56),('left','LEFT\nGEAR',-21,81),('right','RIGHT\nGEAR',21,81)): p.ann(gx+dx,y,19,10.4,t,'RED',LT(f'gear-{nm}-red'),f'Gear_{nm}_red'); p.ann(gx+dx,y+11.8,19,10.4,t,'GREEN',LT(f'gear-{nm}-green'),f'Gear_{nm}_green')
    gear_lever(p,X(174),170); p.text(X(168),244,'LANDING GEAR',2.2); p.rect(X(123),254,90,82,0x14171A,1)
    for i,(a,b) in enumerate((('LANDING GEAR',''),('LIMIT (IAS)',''),('EXTEND','270K / .82M'),('RETRACT','235K'),('EXTENDED','320K / .82M'))): p.text(X(128),264+i*14.5,a,2.,0xE6E4DA,'l',False); p.text(X(208),264+i*14.5,b,2.,0xE6E4DA,'r',False)
    # ---- brake pressure
    gx,gy=X(245),91.; ang=lambda v: -130+v*65; p.dial(gx,gy,18.); p.arc(gx,gy,15.6,ang(0),ang(1),0xE02A1C,1.6,False); p.arc(gx,gy,15.6,ang(2.8),ang(3.5),GRN,1.6,False); p.ticks(gx,gy,13.6,17.4,range(5),ang,.7); p.nums(gx,gy,10.2,range(5),ang,2.); p.text(gx,gy+12.5,'PSI X 1000',1.05,WHT); p.text(gx,63,'BRAKE PRESS',1.9); p.needle(gx,gy,14.2,'BrakePress','sys/brakes/accu-psi',[[0,ang(0)],[4000,ang(4)]])
    return p
def gear_lever(p,x,y):
    """landing gear lever with its wheel shaped knob: UP, OFF, DN and the lock override trigger"""
    p.rect(x-8,y-54,16,112,0x08090A,3); p.put(prism(rr(17,114,5),0,1.6,bev=.4,holes=[rr(8.6,104,3)]),x,y+2,'metal_dark')
    for t,dy in(('UP',-46),('OFF',2),('DN',50)): p.text(x-28,y+dy,t,3.2); p.line([(x-17,y+dy),(x-11,y+dy)],LEG,.8)
    p.poly([(x-28,y-40),(x-32,y-33),(x-24,y-33)]); p.poly([(x-28,y+44),(x-32,y+37),(x-24,y+37)]); Q=rot((0,1,0),90); nd='GearLever'
    p.put(join([slab(5.6,9,-50,52,1.6,.6),turned([(0,46),(4.6,46),(4.6,54),(0,54)],16)]),x,y+2,'metal',nd); p.put(turned([(5.6,-4.),(8.4,-6.6),(12.6,-7.),(15.2,-5.4),(16.,-2.6),(16.,2.6),(15.2,5.4),(12.6,7.),(8.4,6.6),(5.6,4.)],40).xf(Q,(0,0,60)),x,y+2,'knob_ivory',nd); p.put(turned([(0,-5.4),(5.4,-5.4),(6.,-4.),(6.,4.),(5.4,5.4),(0,5.4)],24).xf(Q,(0,0,60)),x,y+2,'lever_black',nd); p.put(slab(9.,6.,48,51,1.5,.6,cy=-9.),x,y+2,'red_plastic',nd)
    anim(nd,'rotate',p.u,p.P(x,y+2,-52),{'sum':[['controls/gear',1.],['b/x/gear-off',.5]]},table=[[0,-22.],[.5,0.],[1,22.]]); ctl(nd,'controls/gear','toggle','Landing gear lever: click = UP / DN, right click = OFF (after retraction)',values=[0,1],labels=['UP','DN'],alt='b/x/gear-off')
def side_clock(sd,sx,n):
    """narrow outer panel turned towards the pilot: clock, nose wheel steering, static source, air knobs"""
    a=47.; w,H=112.,226.; e=MIP_TOP+np.array([S(TILT)*.118,sd*.6735,-.118*C(TILT)]); u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(TILT)+np.array([0,0,-C(TILT)]); p=BP('clk_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,6.); Y=(lambda t:t) if sd>0 else (lambda t:w-t); x,y=Y(56),70.
    p.mod(0,0,w,H,screws=3,holes=[(x,y,78,78,39)]); p.put(flat_rect(68,68,-1.),x,y,'screen_CLOCK_'+sx.upper(),'DU_CLOCK_'+sx.upper()); scr('CLOCK_'+sx.upper(),(256,256)); p.put(slab(76,76,-8,-1.6,1,0),x,y,'black_plastic')
    a_,b_=np.array(circle(39.5,48)),np.array(circle(33.6,48)); p.put(up(grid(np.stack([np.c_[a_,np.full(48,0.)],np.c_[a_,np.full(48,2.6)],np.c_[a_*.95,np.full(48,3.6)],np.c_[b_*1.02,np.full(48,2.6)],np.c_[b_,np.full(48,-1.2)]],1),cu=True)),x,y,'black_plastic'); k=f'b/clock/{sx}/'
    for i,(dx,dy,t,pr,ac,tp) in enumerate(((-37,-37,'CHR',f'controls/chrono-{sx}','inc','CHR: stop watch start / stop / zero'),(37,-37,'TIME/DATE',k+'time','inc','TIME/DATE: UTC time, UTC date, manual time, manual date'),(29,40,'-',k+'minus','inc','-: hour of the manual time back'),(42,40,'+',k+'plus','inc','+: hour of the manual time forward'))): nm=f'Pb_Clock{i}_{sx}'; p.put(turned([(0,1),(4.4,1),(4.4,5.6),(3.8,6.4),(0,6.4)],18),x+dx,y+dy,'knob_grey',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,pr,ac,'Clock '+tp); p.text(x+dx,y+dy+(-8.4 if dy<0 else 8.2),t,1.6)
    p.sel(x-37,y+38,[(-60,'RESET',-1),(0,'HLD',0),(60,'RUN',1)],k+'et','ClockEt_'+sx,'Clock ET: elapsed time RUN / HLD / RESET (springs back)',d=9.5,ts=1.3,lr=8.6,h=9.)
    if sd<0: p.tog(Y(34),156,'b/x/nws-alt','NwSteer','NOSE WHEEL\nSTEERING',('ALT','NORM'),(1,0),'NOSE WHEEL STEERING: ALT = hydraulic system B',guard='red',closed=0,sz=.75,ls=1.7,ts=1.6)
    else: p.dim(Y(34),156,f'controls/loudspeaker-{sx}','Speaker_'+sx,'SPEAKER',tip='Loudspeaker volume')
    p.sel(Y(80),156,[(-40,'NORM',0),(40,'ALT',1)],f'b/x/static-{sx}','Static_'+sx,'Static source',d=13,ts=1.6); p.text(Y(80),136,'STATIC SOURCE',1.7)
    for i,(t,pr,l) in enumerate((('FOOT AIR','b/x/foot-air-'+sx,'CLOSE'),('WINDSHIELD AIR','b/x/windshield-air-'+sx,'CLOSE'))): p.dim(Y(34+i*46),204,pr,('FootAir_','WsAir_')[i]+sx,t,lo=l,hi='OPEN',tip=t,d=12)
    return p
def kick(sd,sx,n):
    """narrow panel under the main panel, in the plane of the electronics bay"""
    w=406.; p=deck('kick_'+sx,BAY_TOP+np.array([0,sd*(BAY_W/2000+.0015+w/2000),0]),BAY_TILT,w,KICK_H,5.5); Y=(lambda t:t) if sd>0 else (lambda t:w-t); p.mod(min(Y(0),Y(254)),0,254,KICK_H,screws=2); p.poly_mod([(Y(a),b) for a,b in((255.5,0),(405,0),(405,62),(385,103.5),(255.5,103.5))],[(Y(262),5),(Y(262),98),(Y(398),6),(Y(380),97)])
    x=Y(334); p.put(turned([(0,-4),(34,-4),(34,0),(40,0),(40,3),(37,6.4),(31,6.4),(29,2),(0,2)],40),x,54,'black_plastic'); [p.put(slab(57*np.sqrt(1-t*t*.9),2.2,2.2,7.4,.8,.3,cy=t*28),x,54,'black_plastic',rot=18*sd) for t in(-.6,-.2,.2,.6)]; p.text(x,9.5,'AIR',1.8)
    if sd<0: K=((214,31,15,'MAIN PANEL','controls/light-panel','PanelLt_l','Lettering of the main panel and pedestal'),(214,80,13,'BACKGROUND','controls/light-flood','Background','BACKGROUND: light over the main panel'),(164,31,15,'OUTBD DU','controls/pfd-brightness-l','DuOut_l','OUTBD DU brightness (captain)'),(164,80,13,'AFDS FLOOD','controls/light-console-l','AfdsFlood','AFDS FLOOD: light on the mode control panel'),(114,31,15,'INBD DU','controls/nd-brightness-l','DuIn_l','INBD DU brightness (captain)'),(114,80,13,'WXR / TERR','controls/wxr-bright-l','WxBrt_l','Weather and terrain picture brightness (captain)'),(60,31,15,'UPPER DU','controls/ewd-brightness','DuUp','UPPER DU brightness'),(60,80,15,'LOWER DU','controls/sd-brightness','DuLo','LOWER DU brightness'))
    else:
        K=((226,31,15,'OUTBD DU','controls/pfd-brightness-r','DuOut_r','OUTBD DU brightness (first officer)'),(184,31,15,'INBD DU','controls/nd-brightness-r','DuIn_r','INBD DU brightness (first officer)'),(226,80,13,'MAIN PANEL','controls/light-panel','PanelLt_r','Lettering of the main panel and pedestal'),(184,80,13,'WXR / TERR','controls/wxr-bright-r','WxBrt_r','Weather and terrain picture brightness (first officer)')); p.box(8,8,152,89); p.rect(38,6.5,92,3.4,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(38,6.5,92,3.4),p.paint(0)); p.text(84,8.4,'GROUND PROXIMITY',2.2); p.ann(29,31,28,13,'INOP','AMBER',LT('gpws-inop')); p.push(29,64,15,11,None,'controls/surv-gpws-test','GpwsTest','GROUND PROXIMITY system test',label='SYS TEST',side='b')
        for i,(t,k) in enumerate((('FLAP','controls/surv-flap-off'),('GEAR','b/gpws-gear-off'),('TERR','controls/surv-terr-off'))): p.tog(66+i*35,58,k,'Gpws_'+t,t,('INHIBIT','NORM'),(1,0),f'GROUND PROXIMITY {t} INHIBIT',guard='red',closed=0,sz=.85,ts=1.7,ls=2.1)
    for x,y,d,t,pr,nm,tip in K: p.dim(Y(x) if sd<0 else x,y,pr,nm,t,tip=tip,d=d)
    return p
KEYS=[[('INIT\nREF','INITREF'),('RTE','RTE'),('CLB','CLB'),('CRZ','CRZ'),('DES','DES')],[('MENU','MENU'),('LEGS','LEGS'),('DEP\nARR','DEPARR'),('HOLD','HOLD'),('PROG','PROG')],[('N1\nLIMIT','N1LIMIT'),('FIX','FIX')],[('PREV\nPAGE','PREV'),('NEXT\nPAGE','NEXT')]]
def cdu(p,x0,y0,n):
    """control display unit 146 x 229 mm; keys count on mcdu/<n>/key/<KEY>"""
    W,H=146.,229.; X=lambda x: x0+x; Y=lambda y: y0+y; p.rect(x0,y0,W,H,ck.PAN,3); sw,sh=96.,76.8; p.put(prism(rr(W-.6,H-.6,3.,n=4),-6,2.6,bev=1.,holes=[rr(sw+1.4,sh+1.4,1.6,0,H/2-49)]),x0+W/2,y0+H/2); p.put(flat_rect(sw,sh,.6),X(73),Y(49),f'screen_CDU_{n}',f'DU_CDU_{n}'); scr(f'CDU_{n}',(960,768)); p.rect(X(73)-sw/2-3,Y(49)-sh/2-3,sw+6,sh+6,0x0E1012,2); a,b=rr(sw+1.6,sh+1.6,1.6),rr(sw-.6,sh-.6,.8); p.put(up(grid(np.stack([np.c_[a,np.full(len(a),2.7)],np.c_[b,np.full(len(b),.7)]],1),cu=True)),X(73),Y(49),'black_plastic')
    def k(x,y,w,h,t,key,face=0x2A2E33,th=2.6,tip=None):
        nm=f'Cdu{n}_{key}'; p.key(X(x),Y(y),w,h,5.,face=face,well=.5,r=1.,node=nm)
        if t: L=t.split('\n'); p.text(X(x),Y(y),t,min(th,(w-1.6)/max(len(q) for q in L)/.60)/p.ts,WHT)
        anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0012); ctl(nm,f'mcdu/{n}/key/{key}','push',tip or f'CDU {n}: '+(t or key).replace('\n',' '))
    for i in range(6):
        y=49-sh/2+sh*(2.5+2*i)/14
        for x,s in((13.2,'L'),(W-13.2,'R')): k(x,y,11.4,7.2,None,f'{s}{i+1}',tip=f'CDU {n}: line select key {i+1} '+('left' if s=='L' else 'right')); p.line([(X(x-2.8),Y(y)),(X(x+2.8),Y(y))],WHT,.8)
    KX=[19.+i*19.6 for i in range(5)]; KY=[97.8,109.,120.2,131.4]
    for r,row in enumerate(KEYS):
        for i,(t,q) in enumerate(row): k(KX[i],KY[r],17.4,9.4,t,q,th=2.5)
    k(120.5,109.,17.4,9.4,'EXEC','EXEC',th=2.7); p.rect(X(120.5)-7.6,Y(101)-2.,15.2,4.,0x08090A,.6); p.lamp(X(120.5),Y(101),14,3.,'|','WHITE',LT(f'cdu-exec-{n}'),.5,99,f'CduExec_{n}',2.7); p.dim(X(136.6),Y(103),f'mcdu/{n}/bright',f'CduBrt_{n}',None,tip=f'CDU {n} brightness',d=8.6,lo=None,hi=None,h=9); p.text(X(136.6),Y(94.6),'BRT',1.4)
    for i,(t,q) in enumerate([(c,c) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ']+[('SP','SP'),('DEL','DEL'),('/','SLASH'),('CLR','CLR')]): k(61.6+(i%5)*15.2,130.+(i//5)*15.6,12.8,12.6,t,q,face=0x343A40,th=4.4 if len(t)==1 else 2.7)
    for i,(t,q) in enumerate([(c,c) for c in '123456789']+[('.','DOT'),('0','0'),('+/-','PLUSMINUS')]):
        x,y=X(14.+(i%3)*14.6),Y(156.+(i//3)*15.6); nm=f'Cdu{n}_{q}'; p.c.drawCircle(x,y,7.1,p.paint(0x101214)); p.c.drawCircle(x,y,6.5,p.paint(0x343A40)); p.put(turned([(0,-1),(6.4,-1),(6.4,4.4),(5.8,5.),(0,5.)],22),x,y,None,nm); p.text(x,y,t,(4.4 if len(t)==1 else 2.6)/p.ts,WHT); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0012); ctl(nm,f'mcdu/{n}/key/{q}','push',f'CDU {n}: {t}')
    for t,x,y,k_,c in(('CALL',4.6,118,'cdu-call','WHITE'),('FAIL',4.6,139,'cdu-fail','AMBER'),('MSG',W-4.6,118,'cdu-msg','WHITE'),('OFST',W-4.6,139,'cdu-ofst','WHITE')):
        p.rect(X(x)-2.7,Y(y)-9,5.4,18,0x101214,.8); p.text(X(x),Y(y),t,1.8,0x3A3F44,glow=False,rot=-90 if x<50 else 90); u=LIT.cell(t,c,17.,4.8); m=flat_rect(4.8,17.,2.7); m.UV=u[[1,2,3,0]] if x>50 else u[[3,0,1,2]]; nd=f'Lit_Cdu{n}_{t}'; p.put(m,X(x),Y(y),'legend_lit',nd); anim(nd,'visible',prop=LT(f'{k_}-{n}'),min=.5,max=99)
    for a in((3.8,3.8),(W-3.8,3.8),(3.8,H-3.8),(W-3.8,H-3.8)): p.screw(X(a[0]),Y(a[1]),1.7,2.6)
def bay():
    p=deck('bay',BAY_TOP,BAY_TILT,BAY_W,BAY_H,6.5); cdu(p,3.,1.5,1); cdu(p,BAY_W-149.,1.5,2); x=BAY_W/2; p.mod(x-111,1.5,222,229,screws=0,holes=[(x,108,204,204)]); p.square_du(x,108,'DU_LO'); [p.screw(x+k*104,y,2.) for k in(-1,1) for y in(5,226)]; p.text(x,220.5,'737-800',2.4); return p
TAGS=[]
def mid(p,x,y,t,prop,name,tip):
    """button in the middle of a selector, with its word on the cap"""
    nm='Pb_'+name; p.put(turned([(0,9.),(5.2,9.),(5.2,13.),(4.6,13.6),(0,13.6)],20),x,y,'knob_dark',nm); m=flat_rect(8.4,3.6,13.66); m.UV=LIT.cell(t,'PRINTW',8.4,3.6); p.put(m,x,y,'legend_print',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,prop,'toggle',tip)
def efis(p,x0,s):
    """EFIS control panel"""
    W=EFIS_W; X=(lambda a: x0+a); c=f'controls/efis-{s}-'; b=f'b/efis/{s}/'
    p.sel(X(23),24,[(-36,'RADIO',0),(36,'BARO',1)],b+'mins-ref','MinsMode_'+s,'MINS reference: RADIO / BARO',d=20,ts=1.6,lr=14.,h=5.); p.text(X(23),5.6,'MINS',2.1); p.turn(X(23),24,b+'mins','Mins_'+s,'MINS: scroll to set the minimum, press = RST',10,[-10,15000],d=12.5,h=15,fac=1.2,push=b+'mins-rst'); p.text(X(23),39.,'RST',1.5)
    p.sel(X(W-23),24,[(-36,'IN',1),(36,'HPA',0)],'controls/baro-inhg','BaroUnit_'+s,'BARO unit: inches / hectopascal',d=20,ts=1.6,lr=14.,h=5.); p.text(X(W-23),5.6,'BARO',2.1); p.turn(X(W-23),24,'controls/baro-hpa','Baro_'+s,'BARO: scroll to set, press = STD',1,[940,1060],d=12.5,h=15,fac=15.,push=c+'std',pull=c+'std'); anims[-1]['offset']=-15*1013.25; p.text(X(W-23),39.,'STD',1.5)
    p.push(X(56),12.5,12.5,9.5,'FPV',b+'fpv','Fpv_'+s,'FPV: flight path vector',act='toggle'); p.push(X(82),12.5,12.5,9.5,'MTRS',b+'mtrs','Mtrs_'+s,'MTRS: metric altitude',act='toggle')
    for i,x in((1,13.),(2,W-13.)): p.tog(X(x),54,c+f'brg{i}',f'Vor{i}_{s}',None,(f'VOR {i}','',f'ADF {i}'),(1,0,-1),f'Bearing pointer {i}: VOR / OFF / ADF',sz=.6,ts=1.5); p.text(X(x+(6. if i==1 else -6.)),54,'OFF',1.4,al='l' if i==1 else 'r')
    p.sel(X(48.5),46,[(-66,'APP',0),(-24,'VOR',1),(24,'MAP',3),(66,'PLN',4)],c+'mode','NdMode_'+s,'Navigation display mode: APP / VOR / MAP / PLN',d=17,ts=1.6,lr=12.6,h=10.); mid(p,X(48.5),46,'CTR',b+'ctr','NdCtr_'+s,'CTR: centred picture'); p.sel(X(90),46,[(-112,'5',5),(-80,'10',10),(-48,'20',20),(-16,'40',40),(16,'80',80),(48,'160',160),(80,'320',320),(112,'640',640)],c+'range','NdRange_'+s,'Navigation display range (nautical miles)',d=17,ts=1.5,lr=12.,h=10.); mid(p,X(90),46,'TFC',c+'traf','NdTfc_'+s,'TFC: traffic')
    for i,(t,k,l) in enumerate((('WXR','wx','weather radar'),('STA','vord','radio stations'),('WPT','wpt','waypoints'),('ARPT','arpt','airports'),('DATA','data','altitude and time at the waypoints'),('POS','pos','positions of the inertial units and radio bearings'),('TERR','terr','terrain'))): p.push(X(15.6+i*17.8),73.4,14.6,9.,t,c+k,f'Efis_{t}_{s}',t+f': {l} on the navigation display',act='toggle',ts=2.)
def mcp():
    G=1.2; W=2*(EFIS_W+G)+MCP_W; H=MCP_H; p=deck('mcp',MCP_TOP,MCP_TILT,W,H,8.); XM=EFIS_W+G; X=lambda t: XM+t; wy,wh=14.5,14.; F=[(38,30,0,'COURSE'),(141,33,1,'IAS/MACH'),(219,30,2,'HEADING'),(311,36,3,'ALTITUDE'),(374,36,4,'VERT SPEED'),(502,30,5,'COURSE')]
    p.mod(0,0,EFIS_W,H,screws=2); p.mod(W-EFIS_W,0,EFIS_W,H,screws=2); p.mod(XM,0,MCP_W,H,screws=2,holes=[(X(x),wy,w,wh) for x,w,k,t in F]); efis(p,0,'l'); efis(p,W-EFIS_W,'r')
    for x,w,k,t in F: p.win(X(x),wy,w,wh,'MCP',(1536,128),((k+.5)/6-w/wh/12*.5*(1 if k<9 else 1),0,(k+.5)/6+w/wh/12*.5,1),1.1); p.text(X(x),3.6,t,1.7)
    def B(x,y,t,k,tip,w=17.,h=11.,lamp=True):
        n=t.count('\n'); nm=p.push(X(x),y,w,h,None,f'ap/cmd/b-{k}','Mcp_'+k,tip,act='set',val=1,z=3.4); p.text(X(x),y+(1.5 if lamp else 0),t,min(3.,(w-2.4)/CW(t),(h-1.)/(1+1.5*n))/p.ts,WHT)
        if lamp: p.rect(X(x)-w*.32,y-h/2+1.1,w*.64,1.7,0x0A0F0B,.3); p.lamp(X(x),y-h/2+1.95,w*.6,1.5,'|','GREEN',f'ap/b/{k}',.5,99,'Mcp_'+k,3.46,nm)
    for x,n in((38,1),(502,2)): p.turn(X(x),44,f'nav/crs-{n}',f'Course{n}',f'COURSE {n}: scroll to set',1,[0,359],d=16,h=14)
    p.tog(X(76),26,'controls/at-arm','AtArm',None,('A/T ARM','OFF'),(1,0),'Autothrottle ARM',sz=.6,ts=1.7); p.rect(X(89)-3,23,6,6,0x0B0C0E,3); p.lamp(X(89),26,5,5,'o','GREEN','ap/b/at-arm',.5,99,'AtArm',.4)
    for x,n in((70,1),(476,2)): p.tog(X(x),65,f'controls/fd-{n}',f'Fd{n}',None,('F/D ON','OFF'),(1,0),f'Flight director {n}',sz=.58,ts=1.6); p.rect(X(x)-4,46.4,8,4.4,0x0B0C0E,.6); p.lamp(X(x),48.6,7.4,4.,'MA','GREEN','ap/b/ma' if n==1 else 'ap/b/ma-2',.5,99,f'Ma{n}',.4)
    B(94,66,'N1','n1','N1: autothrottle holds the thrust limit'); B(113,66,'SPEED','speed','SPEED: autothrottle holds the speed'); B(116,36,'C/O','co','C/O: changes between IAS and Mach',w=8.5,h=7.4,lamp=False)
    p.turn(X(141),46,'ap/target-spd-kt','McpSpd','IAS/MACH selector: scroll to set',1,[100,340],d=17,h=15,alt=dict(when='ap/spd-is-mach',prop='ap/target-mach',step=.01,range=[.6,.82])); B(160,33,'SPD\nINTV','spdintv','SPD INTV: speed intervention in VNAV',w=10,h=9.4,lamp=False)
    B(178,48,'VNAV','vnav','VNAV: vertical path of the FMC'); B(178,66,'LVL CHG','lvlchg','LVL CHG: level change with idle or climb thrust')
    p.sel(X(219),44,[(-64,'10',1),(-32,'15',2),(0,'20',3),(32,'25',4),(64,'30',5)],'controls/bank-limit','BankLimit','Bank angle limit (outer ring)',d=24,ts=1.4,lr=15.6,h=5.); p.turn(X(219),44,'ap/target-hdg-deg','McpHdg','HEADING selector: scroll to set',1,[0,359],d=15.5,h=15); B(219,70,'HDG SEL','hdgsel','HDG SEL: turns to the selected heading')
    B(255,24,'LNAV','lnav','LNAV: lateral path of the FMC'); B(255,45,'VOR LOC','vorloc','VOR LOC: captures the VOR radial or localiser'); B(255,66,'APP','app','APP: captures localiser and glide slope')
    p.turn(X(307),45,'ap/target-alt-ft','McpAlt','ALTITUDE selector: scroll to set',100,[0,41000],d=17,h=15,fac=.12); B(307,68,'ALT HLD','althold','ALT HLD: holds the present altitude'); B(284,42,'ALT\nINTV','altintv','ALT INTV: altitude intervention in VNAV',w=10,h=9.4,lamp=False); B(340,68,'V/S','vs','V/S: vertical speed mode')
    # vertical speed thumb wheel
    x,y=X(374),52.; p.rect(x-10,y-23,20,46,0x0A0B0D,3); p.put(prism(rr(21,48,3),0,2.,bev=.5,holes=[rr(13,40,2.)]),x,y,'metal_dark'); R=26.; a=np.linspace(0,2*np.pi,28*4,endpoint=False); q=R-1.*(.5-.5*np.cos(a*28)); p.put(prism(np.c_[q*np.sin(a),q*np.cos(a)],-5.6,5.6,bev=.8,smooth=50).xf(XR,(0,0,-14.)),x,y,'knob_ivory','Knob_McpVs'); anim('Knob_McpVs','rotate',p.u,p.P(x,y,-14.),'ap/target-vs-fpm',factor=-.10); ctl('Knob_McpVs','ap/target-vs-fpm','drag','VERT SPEED wheel: scroll up = climb',step=100,range=[-7900,6000]); p.text(x+14,y-18,'DN',1.7,al='l'); p.text(x+14,y+18,'UP',1.7,al='l')
    p.text(X(439),5.2,'A/P ENGAGE',1.9); p.text(X(439),11.6,'CMD',1.6); p.text(X(439),31.6,'CWS',1.6)
    for x,k in((426,'a'),(452,'b')): B(x,20.5,k.upper(),f'cmd-{k}',f'CMD {k.upper()}: engages autopilot {k.upper()}',w=16,h=11.); B(x,40.5,k.upper(),f'cws-{k}',f'CWS {k.upper()}: control wheel steering with autopilot {k.upper()}',w=16,h=11.)
    nd='ApDisengageBar'; p.rect(X(439)-25,52,50,25,0x0A0B0D,1.5); p.rect(X(439)-23,53.5,46,10,0xE0A018,.5); p.text(X(439),58.5,'DISENGAGE',2.1,0x101010,glow=False); p.put(join([slab(46,13,2.4,6.,2.,.9),slab(46,2.,.5,3.,.5,.2,cy=5.5)]),X(439),58.,'knob_dark',nd); m=flat_rect(40,5.,6.05); m.UV=LIT.cell('DISENGAGE','PRINTW',40,5.); p.put(m,X(439),58.,'legend_print',nd); anim(nd,'translate',p.v,None,'controls/ap-disengage-bar',factor=.0125); ctl(nd,'controls/ap-disengage-bar','toggle','DISENGAGE bar: pull down = autopilots off and locked out',values=[0,1],labels=['UP','DOWN'])
    return p
def gs_side(sd,sx,n):
    """outer glareshield panels: system annunciator, master caution, fire warning, clock button, map light"""
    W0=2*(EFIS_W+1.2)+MCP_W; a=37.; w,H=262.,74.; u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(MCP_TILT)+np.array([0,0,-C(MCP_TILT)]); e=MCP_TOP+np.array([0,sd*(W0/2000+.002),0]); p=BP('gs_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,7.); Y=(lambda t:t) if sd>0 else (lambda t:w-t); GS[sx]=(e,e+sd*u*w*.001,f,v)
    p.poly_mod([(Y(q),y) for q,y in((0,0),(w-40,0),(w,14),(w,H-16),(w-24,H),(0,H))],[(Y(5),5),(Y(5),H-5),(Y(w-8),24),(Y(w-30),H-6)])
    sy=(('FLT CONT','sp-flt-cont'),('IRS','sp-irs'),('FUEL','sp-fuel'),('ELEC','sp-elec'),('APU','sp-apu'),('OVHT/DET','sp-ovht-det')) if sd<0 else (('ANTI-ICE','sp-anti-ice'),('HYD','sp-hyd'),('DOORS','sp-doors'),('ENG','sp-eng'),('OVERHEAD','sp-overhead'),('AIR COND','sp-air-cond')); x=Y(42); y=35.; nm='Pb_Recall_'+sx; p.rect(x-28,y-19.5,56,39,0x08090B,1.5); p.bezel(x,y,53,36,1.6,2.2); p.put(slab(52.4,35.4,-1.,2.,.8,.3),x,y,'black_plastic',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0012); ctl(nm,'b/recall','momentary','System annunciator: press to recall all faults')
    for i,(t,k) in enumerate(sy): cx,cy=x+(-13.2 if i//3==0 else 13.2),y-11.6+(i%3)*11.6; p.put(slab(25.4,10.8,2.,2.5,.5,.15),cx,cy,'cap_dark',nm); p.lamp(cx,cy,24.6,10.,t,'AMBER',LT(k),.5,99,'Sys_'+k,2.56,nm)
    for q,t,c,k,tp in((94,'MASTER\nCAUTION','FAMBER','master-caution','MASTER CAUTION: press to reset'),(126,'FIRE\nWARN','FRED','fire-warn','FIRE WARN: press to silence the bell')): nm=f'Pb_{k}_{sx}'; x=Y(q); p.rect(x-14.5,y-12,29,24,0x08090B,1.5); p.bezel(x,y,26,21,1.4,2.4); p.key(x,y,25.6,20.6,3.4,node=nm,well=.4,face=0x17191B); p.text(x,y,t,3.4/p.ts,0x3C3B38,glow=False); p.lamp(x,y,24.6,19.6,t,c,LT(k),.5,99,k+'_'+sx,3.46,nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,'warn/ack','set',tp,value=1)
    p.push(Y(160),y,14,11,'MIC','com/ptt','Mic_'+sx,'MIC: push to talk'); nm='Pb_GsClock_'+sx; x=Y(193); p.text(x,y-13,'CLOCK',2.); p.put(turned([(0,0),(8.4,0),(8.4,2.),(7.,2.6),(7.,1.4),(0,1.4)],28),x,y,'metal_dark'); p.put(turned([(0,1.2),(6.4,1.2),(6.4,4.6),(5.6,5.4),(0,5.6)],24),x,y,'knob_grey',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,f'controls/chrono-{sx}','inc','CLOCK: stop watch start / stop / zero'); p.dim(Y(228),38,f'controls/light-map-{sx}','MapLt_'+sx,'MAP',tip='Map light',d=11,hi='BRT',lo='OFF',ls=1.7); return p
def build():
    main_panel()
    for sd,sx,n in SIDES: side_clock(sd,sx,n); kick(sd,sx,n); gs_side(sd,sx,n)
    bay(); mcp()
