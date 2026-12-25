"""Main instrument panel, centre-lower panel, glareshield control panels (FCU, EFIS CP, warning lights)."""
from ck import *
from layout import *
DUPX=(2048,1280)
def build():
    U=np.array([0,1.,0]); V=np.array([S(TILT),0,-C(TILT)])
    # ------------------------------------------------------------------ display row (three central DUs + two system strips)
    W,H=1264.,262.; o=np.array([ROW_X,0,ROW_Z])-V*H/2000-U*W/2000; p=Panel('main',o,U,V,W,H,6.,rough=.5,ts=1.18)
    for x,s in ((193.,'EFIS_L'),(632.,'ECAM'),(1071.,'EFIS_R')): p.du(x,128.,s,DUPX)
    p.module(0,0,W,H,False,z=-1.,holes=[(x,128,340,216) for x in(193.,632.,1071.)])
    for x0 in (369.5,808.5):
        p.rect(x0+1.5,3,84,256,PAN,2); p.rect(x0+1.5,3,84,256,0x343B42,2,.5)
        for a in((x0+6,8),(x0+81,8),(x0+6,254),(x0+81,254)): p.screw(*a,r=2.1,z=0)
    # left strip : speed limitation placard, AIR DATA and FMS source selectors
    x=369.5+43.5; p.rect(x-33,16,66,86,0x11161B,1.5); p.rect(x-33,16,66,86,LEG,1.5,.35); p.text(x,22,'LIMIT SPD (IAS KT)',2.3,glow=False); p.line([(x-31,26.5),(x+31,26.5)],LEG,.3,False)
    for i,(a,b) in enumerate((('VLO NORM','250/M.55'),('VLO GRVTY','220/M.48'),('VLE','250/M.55'),('VFE 1','255'),('VFE 1+F','220'),('VFE 2','212'),('VFE 3','195'),('VFE FULL','186'))): p.text(x-30,32.2+i*8.9,a,2.35,al='l',glow=False); p.text(x+30,32.2+i*8.9,b,2.35,al='r',glow=False)
    p.text(x,110,'AIR DATA',2.6); p.rotary(x,140,17,[(-52,'CAPT ON\nBKUP',0),(0,'AUTO',1),(52,'F/O ON\nBKUP',2)],'controls/air-data-sw','Knob_AirData',ts=2.,lr=17,tip='AIR DATA source selector')
    p.line([(x-34,172),(x+34,172)],LEG,.35); p.text(x,180,'FMS',2.6); p.rotary(x,212,17,[(-52,'BOTH\nON 1',0),(0,'NORM',1),(52,'BOTH\nON 2',2)],'controls/fms-sw','Knob_FmsSw',ts=2.,lr=17,tip='FMS source selector')
    # right strip : brake fan, anti-skid, autobrake, landing-gear lever
    x=808.5+43.5; p.korry(x-21,28,'BRK FAN','HOT','ON',w=17,h=15,prop='controls/brake-fan',lit=[('t','HOT','AMBER',{'sum':[['gear/brake-temp-1',.25],['gear/brake-temp-4',.25],['gear/brake-temp-5',.25],['gear/brake-temp-8',.25]]},300,1e9),('b','ON','BLUE','controls/brake-fan',.5,2)],name='Pb_BrkFan',tip='BRK FAN',ls=2.3)
    p.toggle(x+20,31,'controls/anti-skid-off','Sw_AntiSkid','ANTI SKID',('ON','OFF'),(0,1),tip='ANTI SKID switch',ls=2.1,ts=1.9,sz=.72,side='r')
    p.text(x,49.5,'AUTO BRK',2.4); p.rotary(x-14,71,15,[(-72,'DISARM',0),(-34,'BTV',1.25),(0,'LO',1),(34,'MED',2),(72,'RTO',3)],'controls/autobrake','Knob_Autobrake',ts=2.,lr=12.8,tip='AUTO BRAKE selector'); p.btn(x+27,72,15,12,'A/BRK','ARM','controls/autobrake-arm',('gear/autobrake-active',.5,9),name='Pb_ABrk',tip='A/BRK push-button',ls=2.,side='t')
    p.line([(x-38,90),(x+38,90)],LEG,.35); gear_lever(p,x,172)
    # ------------------------------------------------------------------ OIS displays (outboard, yawed towards the pilots)
    for sd,s in ((-1,'OIS_L'),(1,'OIS_R')):
        h=np.array([C(YAW),-sd*S(YAW),0]); u=np.array([sd*S(YAW),C(YAW),0]); v=h*S(TILT)+np.array([0,0,-C(TILT)]); w=384.; c=np.array([OIS_C[0],sd*OIS_C[1],OIS_C[2]]); q=Panel('ois_'+s[-1].lower(),c-u*w/2000-v*H/2000,u,v,w,H,4.)
        q.du(w/2,128,s,DUPX); q.module(0,0,w,H,False,z=-1.,holes=[(w/2,128,340,216)])
    # ------------------------------------------------------------------ centre-lower panel (MFD, ISIS, ISND)
    V2=np.array([S(LOW_TILT),0,-C(LOW_TILT)]); W,H=620.,250.; p=Panel('lower',LOW_O,U,V2,W,H,6.,ts=1.12)
    p.module(0,0,W,H,False,z=-1.,holes=[(310,121,340,216),(64,62,84,84),(556,62,84,84)]); p.du(310,121,'MFD',DUPX)
    for x0,sc_,l1,l2,k in ((64,'ISIS','DISPLAY\nCYCLE','CAPT OIS\nON CENTER',-1),(556,'ISND','DISPLAY\nCYCLE','F/O OIS\nON CENTER',1)):
        nd='DU_'+sc_; p.put(flat_rect(84,84,2.4),x0,62,'display:'+sc_,nd); p.put(prism(rr(104,106,4,n=8),-5,4,bev=1.,holes=[rr(84,84,1.5)]),x0,64,'du_frame'); displays.append(dict(id=sc_,size=[768,768]))
        for i,l in enumerate(('BARO','LS','-','+') if k<0 else ('RNG','MODE','-','+')): p.put(slab(15,5,3.5,5.2,1.2,.4),x0-33+i*22,111.4,'black_plastic')
        p.knob(x0+39,111.4,9,'ring',h=9)
        p.btn(x0-22,150,20,15,l1,None,f'controls/display-cycle-{"l" if k<0 else "r"}',name=f'Pb_DispCycle{"L" if k<0 else "R"}',tip='DISPLAY CYCLE',ls=2.2,side='b',act='inc'); p.btn(x0+22,150,20,15,l2,None,f'controls/ois-on-center-{"l" if k<0 else "r"}',(f'controls/ois-on-center-{"l" if k<0 else "r"}',.5,2),name=f'Pb_OisCtr{"L" if k<0 else "R"}',tip=l2.replace('\n',' '),ls=2.2)
        p.rotary(x0,212,16,[(-50,'NORM',0),(50,'REV',1)],None,style='cream',ts=2.1,lr=14,title='PFD/ND' if k<0 else 'ND/MFD',titledy=19)
    for a in((5,5),(615,5),(5,245),(615,245)): p.screw(*a,z=0)
    glareshield_cp()
def gear_lever(p,x,y):
    """landing gear lever: slot, UP/DOWN legends, clear wheel knob on a red-lit arm"""
    p.rect(x-34,y-74,68,150,PAN_D,2); p.rect(x-34,y-74,68,150,LEG,2,.4,True); p.text(x-20,y-67,'L/G',2.8); p.text(x+17,y-60,'UP',3.6); p.text(x+17,y+64,'DOWN',3.4); p.poly([(x+17,y-54),(x+12,y-46),(x+22,y-46)]); p.poly([(x+17,y+58),(x+12,y+50),(x+22,y+50)]); p.line([(x+17,y-46),(x+17,y-24)],LEG,1.1); p.line([(x+17,y+24),(x+17,y+50)],LEG,1.1)
    p.rect(x-9,y-44,18,92,0x0B0C0D,3); p.put(prism(rr(20,94,4),0,1.6,bev=.4,holes=[rr(11,85,3)]),x,y+2,'metal_dark'); p.put(slab(11,85,.1,.25,3,0),x,y+2,'black_plastic')
    # lever: arm along panel normal, wheel-shaped knob; travels about a pivot 60 mm behind the panel
    arm=join([slab(7,13,-40,52,2,.8),turned([(0,48),(6,48),(6,55),(0,55)],24)]); wh=np.array([[0,0,1],[0,1,0],[-1,0,0]],float)   # wheel axis along x
    tyre=turned([(9.6,-4.6),(10.4,-6.9),(13.4,-7.1),(15.4,-6.0),(16.4,-4.1),(16.6,-2.5),(15.7,-2.2),(15.7,-1.3),(16.7,-1.0),(16.7,1.0),(15.7,1.3),(15.7,2.2),(16.6,2.5),(16.4,4.1),(15.4,6.0),(13.4,7.1),(10.4,6.9),(9.6,4.6)],64).xf(rot((0,1,0),90),(0,0,64)); hub=turned([(0,-6.6),(3.2,-6.6),(3.8,-5.8),(4.2,-4.4),(9.0,-4.0),(9.7,-4.6),(9.7,4.6),(9.0,4.0),(4.2,4.4),(3.8,5.8),(3.2,6.6),(0,6.6)],48).xf(rot((0,1,0),90),(0,0,64))
    nd='GearLever'; sc.node(nd,'Cockpit'); base=y+2.
    for m,mat in ((arm,'metal'),(tyre,'lever_clear'),(hub,'white_paint')): p.put(m,x,base,mat,nd)
    piv=p.P(x,base,-60); anim(nd,'rotate',p.u,piv,'controls/gear',table=[[0,-17.],[1,17.]]); ctl(nd,'controls/gear','toggle','Landing gear lever',values=[0,1])
    p.lit(x-23,y+10,13,24,'|','RED',{'sum':[['warn/gear-not-down',1.]]},.5,9,'GearLever',.6)
    for i,(a,t) in enumerate(((-24,'left'),(-24,'nose'),(-24,'right'))): pass
def efis_cp(p,x0,side,scr,sfx):
    """EFIS control panel 240 x 76 mm; mirrored arrangement on the F/O side"""
    X=(lambda a: x0+a) if side<0 else (lambda a: x0+240-a); s=sfx; c=f'controls/efis-{s}-'
    x=X(25); p.lcd(x,15.5,30,15,scr,(512,256)); p.knob(x,51,25,'ring',f'Knob_BaroRing_{s}',h=6.); ctl(f'Knob_BaroRing_{s}','controls/baro-inhg','toggle','QNH unit hPa / inHg'); p.knob(x,51,17.5,'flute',f'Knob_Baro_{s}',h=15); anim(f'Knob_Baro_{s}','rotate',-p.n,p.P(x,51),'controls/baro-hpa',factor=15.,offset=-15*1013.25); ctl(f'Knob_Baro_{s}','controls/baro-hpa','drag','QNH: turn to set, push/pull for QNH / STD',step=1,range=[940,1060],push=f'{c}std')
    p.text(X(8),33.5,'inHg',1.7); p.text(X(42),33.5,'hPa',1.7); p.text(X(43),66,'PULL\nSTD',1.6)
    p.btn(X(56),16,13,10,'LS',None,c+'ls',(c+'ls',.5,2),name=f'Pb_LS_{s}',tip='LS'); p.btn(X(56),41,13,10,'VV',None,c+'vv',(c+'vv',.5,2),name=f'Pb_VV_{s}',tip='VV'); 
    for r,(row,y) in enumerate(((('CSTR','WPT','VORD','NDB','ARPT'),16),(('WX','TERR','TRAF','',''),41))):
        for i,l in enumerate(row):
            xx=X(75)+(i*15.4 if side<0 else -(4-i)*0-i*15.4); xx=min(X(75),X(75+61.6))+i*15.4; pr=dict(CSTR='controls/efis-cstr',TERR='controls/efis-terr').get(l,c+l.lower()) if l else None; p.btn(xx,y,12.4,10,l or None,None,pr,(pr,.5,2) if pr else None,name=f'Pb_Efis_{l or i}_{s}_{r}',tip=l); 
    p.btn(X(56),63,13,8,None,'TAXI',c+'taxi',None,name=f'Pb_Taxi_{s}',tip='TAXI camera')
    p.rotary(X(168),49,15.5,[(-90,'LS',0),(-45,'VOR',1),(0,'NAV',2),(45,'ARC',3),(90,'PLAN',4)],c+'mode',f'Knob_NdMode_{s}',ts=1.9,lr=13.2,tip='ND mode',h=13)
    p.rotary(X(214),49,15.5,[(-135,'ZOOM',5),(-90,'10',10),(-52,'20',20),(-17,'40',40),(17,'80',80),(52,'160',160),(90,'320',320),(135,'640',640)],c+'range',f'Knob_NdRange_{s}',ts=1.8,lr=12.6,tip='ND range',h=13)
def glareshield_cp():
    U=np.array([0,1.,0]); V=np.array([S(FCU_TILT),0,-C(FCU_TILT)]); W,H=940.,76.; p=Panel('fcu',(FCU_TOP[0],-W/2000,FCU_TOP[1]),U,V,W,H,8.,ts=1.3)
    p.module(0,0,240,H,False,holes=[(25,15.5,30,15)]); p.module(700,0,240,H,False,holes=[(915,15.5,30,15)]); p.module(241.5,0,457,H,False,holes=[(323,17,64,20),(617,17,64,20)])
    for x0 in(0,241.5,700): 
        w=457 if x0==241.5 else 240
        for a in((x0+4,4),(x0+w-4,4),(x0+4,H-4),(x0+w-4,H-4)): p.screw(*a,r=1.8)
    efis_cp(p,0,-1,'EFISCP_L','l'); efis_cp(p,700,1,'EFISCP_R','r')
    p.lcd(323,17,64,20,'FCU_SPDHDG',(1024,320)); p.lcd(617,17,64,20,'FCU_ALTVS',(1024,320))
    def sel(x,name,tip,tprop,push,pull,step,rng,fac,ring=None,d=20,h=17,ann=None,style='flute'):
        nm='Knob_'+name; p.c.drawCircle(x,52,d/2+3,p.paint(0x23292F))
        if ring: p.knob(x,52,d+7,'ring',nm+'Ring',h=6.); anim(nm+'Ring','rotate',-p.n,p.P(x,52),ring,table=[[0,-20.],[1,20.]]); ctl(nm+'Ring',ring,'toggle','ALT increment 100 / 1000')
        p.knob(x,52,d,style,nm,h=h); anim(nm,'rotate',-p.n,p.P(x,52),tprop,factor=fac); anim(nm,'translate',p.n,None,'controls/press/'+nm,factor=.003); ctl(nm,tprop,'drag',tip+': scroll to set, push = managed, pull = selected',step=step,range=rng,push=push,pull=pull)
    sel(301,'FcuSpd','SPD / MACH selector','ap/target-spd-kt','ap/cmd/spd-push','ap/cmd/spd-pull',1,[100,399],12.); sel(345,'FcuHdg','HDG / TRK selector','ap/target-hdg-deg','ap/cmd/hdg-push','ap/cmd/hdg-pull',1,[0,359],12.)
    sel(595,'FcuAlt','ALT selector','ap/target-alt-ft','ap/cmd/alt-push','ap/cmd/alt-pull',100,[100,49000],.12,ring='controls/alt-step-1000'); sel(640,'FcuVs','V/S / FPA selector','ap/target-vs-fpm','ap/cmd/vs-push','ap/cmd/vs-pull',100,[-6000,6000],-.12)
    p.text(301,68.5,'SPD',2.1); p.text(345,68.5,'HDG',2.1); p.text(595,71.5,'ALT',2.1); p.text(576,43,'100',1.8); p.text(615.5,43,'1000',1.8); p.text(657,41,'DN',2.); p.text(657,63,'UP',2.); p.poly([(657,44),(655,48),(659,48)][::-1]); p.poly([(657,60),(655,56),(659,56)][::-1])
    B=lambda x,y,l,cap,prop,lit,nm,tip,**k: p.btn(x,y,k.pop('w',15),k.pop('h',11),l,cap,prop,lit,name=nm,tip=tip,ls=2.,**k)
    B(262,17,'SPD\nMACH',None,'ap/cmd/spd-mach',None,'Pb_SpdMach','SPD / MACH changeover'); B(262,50,'TRUE\nMAG',None,'controls/true-mag',('controls/true-mag',.5,2),'Pb_TrueMag','TRUE / MAG')
    B(381,17,'HDG-V/S\nTRK-FPA',None,'ap/trk-fpa',None,'Pb_TrkFpa','HDG-V/S / TRK-FPA',w=18); B(381,52,'FD',None,'ap/cmd/fd',('ap/fd',.5,2),'Pb_FD','Flight director',w=18)
    B(420,15,'AP 1',None,'ap/cmd/ap1',('ap/ap1',.5,2),'Pb_AP1','Autopilot 1',w=19,h=13); B(456,15,'AP 2',None,'ap/cmd/ap2',('ap/ap2',.5,2),'Pb_AP2','Autopilot 2',w=19,h=13); B(420,47,'LOC',None,'ap/cmd/loc',({'sum':[['ap/loc-armed',1.],['ap/loc-mode',1.]]},.5,3),'Pb_LOC','LOC',w=19,h=13); B(456,47,'A/THR',None,'ap/cmd/athr',('ap/athr',.5,2),'Pb_ATHR','Autothrust',w=19,h=13)
    B(492,15,'METER',None,'controls/fcu-meter',('controls/fcu-meter',.5,2),'Pb_Meter','Metric altitude',w=18); B(528,15,'EXPED',None,'ap/cmd/exped',('ap/exped',.5,2),'Pb_Exped','EXPED',w=18); B(510,47,'ALT',None,'ap/cmd/alt-push',None,'Pb_AltHold','ALT',w=19,h=13); B(546,47,'APPR',None,'ap/cmd/appr',('ap/appr-armed',.5,2),'Pb_APPR','APPR',w=19,h=13)
    B(676,20,None,'LT\nTEST','controls/fcu-lt-test',None,'Pb_FcuTest','FCU display and light test',w=14,h=11,act='momentary'); p.pot(677,52,13,'controls/light-fcu','Knob_FcuBrt','FCU',lo='DIM',hi='BRT',tip='FCU display brightness',h=11)
    # ---- outboard glareshield panels
    for sd,sx in((-1,'l'),(1,'r')):
        a=6.5; u=np.array([sd*S(a),C(a),0]); h=np.array([C(a),-sd*S(a),0]); v=h*S(FCU_TILT)+np.array([0,0,-C(FCU_TILT)]); w=286.; e=np.array([FCU_TOP[0]+.002,sd*.4715,FCU_TOP[1]-.003]); q=Panel('gs_'+sx,e if sd>0 else e-u*w/1000,u,v,w,68.,8.,ts=1.25)
        q.module(0,0,w,68,True); X=(lambda t: t) if sd>0 else (lambda t: w-t)
        for i,(t,c,p1) in enumerate((('MASTER\nWARN','RED','warn/master-warn'),('MASTER\nCAUT','AMBER','warn/master-caut'))):
            y=18+i*31; nm=f'Pb_Master{"Warn" if i==0 else "Caut"}_{sx}'; q.bezel(X(26),y,25,23,1.6,2.2); q.key(X(26),y,25,23,3.4,node=nm,well=.6); q.text(X(26),y,t,3.2,0x4A2A28 if i==0 else 0x4A3E22,glow=False); q.lit(X(26),y,23,21,t,c,p1,.5,9,nm,3.5,parent=nm); anim(nm,'translate',-q.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,'warn/ack','set','MASTER '+('WARNING' if i==0 else 'CAUTION')+' - push to cancel',value=1)
        q.korry(X(62),25,'SIDE STICK\nPRIORITY','','',w=16,h=16,lit=[('f','CAPT' if sd<0 else 'F/O','GREEN','fbw/dual-input',.5,2)],name=f'Lt_Priority_{sx}',ls=1.9); q.korry(X(62),54,None,'AUTO','LAND',w=16,h=12,lit=[('f','AUTO\nLAND','RED','warn/autoland',.5,2)],name=f'Lt_Autoland_{sx}')
        q.korry(X(94),25,'ATC MSG','ATC','MSG',w=16,h=16,prop='atc/ack',lit=[('f','ATC\nMSG','BLUE','atc/msg-pending',.5,2)],name=f'Pb_AtcMsg_{sx}',tip='ATC MSG',ls=1.9,act='set'); q.btn(X(94),53,16,11,'CHRONO',None,f'controls/chrono-{sx}',name=f'Pb_Chrono_{sx}',tip='CHRONO',ls=1.9,act='inc')
        q.pot(X(127),33,14,f'controls/loudspeaker-{sx}',f'Knob_Spk_{sx}','LOUD\nSPEAKER',lo='OFF',hi='MAX',tip='Loudspeaker volume')
        q.frame(min(X(148),X(278)),10,130,52,'HUD',al='c'); q.pot(X(172),36,14,'controls/hud-brightness',f'Knob_Hud_{sx}',None,tip='HUD brightness'); q.btn(X(206),34,16,11,'DECLUTTER',None,'controls/hud-declutter',('controls/hud-declutter',.5,3),name=f'Pb_HudDecl_{sx}',tip='HUD declutter',ls=1.9); q.toggle(X(243),36,f'controls/hud-xwind-{sx}',f'Sw_HudXw_{sx}',None,('NORM','X WIND'),(0,1),tip='HUD NORM / X WIND',ts=1.9,sz=.72)
