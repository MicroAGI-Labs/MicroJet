"""Main instrument panel, pedestal front with the MFDs and SD, side panels with the OIT, glareshield (AFS control panel, EFIS control panels, warning panels)."""
from kit import *
DU=(1024,1366)
def unit380(p,x,y,screen,w=152.4,h=203.2,W=184.,H=238.,z=5.):
    """one of the eight identical 6 x 8 in display units: light frame held by quarter-turn screws, glass slightly recessed"""
    nd='DU_'+screen; p.put(flat_rect(w,h,z-2.2),x,y,'display:'+screen,nd); p.put(prism(rr(W,H,2.5,n=5),-7.,z,bev=.9,holes=[rr(w+7,h+7,2.)]),x,y,'du_light'); p.put(prism(rr(w+7.4,h+7.4,2.),z-3.2,z-.5,bev=.5,holes=[rr(w-.2,h-.2,1.)]),x,y,'black_gloss')
    s=turned([(0,z),(1.9,z),(1.9,z+.5),(1.5,z+.8),(0,z+.8)],14); k=slab(3.,.6,z+.75,z+.85,.1,0.); q=[]
    for a in(-1,1):
        for i in range(6): q.append((a*(W/2-5.6),-H/2+14+i*(H-28)/5))
        for i in(-1,1): q.append((i*W*.22,a*(H/2-5.6)))
    p.put(join([s.xf(np.eye(3),(a,b,0)) for a,b in q]),x,y,'metal'); p.put(join([k.xf(rot((0,0,1),(37*i)%180),(a,b,0)) for i,(a,b) in enumerate(q)]),x,y,'black_plastic')
    p.put(join([slab(15,6,z-.4,z+1.6,1.2,.5,cx=a*(W/2-13),cy=-H/2+6) for a in(-1,1)]),x,y,'du_light')                      # release latches
    if screen not in [d['id'] for d in displays]: displays.append(dict(id=screen,size=list(DU)))
def standby(p,x,y,screen,labels):
    """standby flight / navigation display: square screen, chamfered frame, four keys and a knob"""
    w,h=64.,64.; W,H=84.,90.; c=10.; o=np.array([(-W/2+c,-H/2),(W/2-c,-H/2),(W/2,-H/2+c),(W/2,H/2-c),(W/2-c,H/2),(-W/2+c,H/2),(-W/2,H/2-c),(-W/2,-H/2+c)]); p.put(prism(o,-6.,4.,bev=1.,holes=[rr(w+3,h+3,2.,0,4)]),x,y,'du_light'); p.put(prism(rr(w+3.4,h+3.4,2.,0,4),1.,3.4,bev=.4,holes=[rr(w-.2,h-.2,1.2,0,4)]),x,y,'black_gloss'); nd='DU_'+screen; p.put(flat_rect(w,h,1.6).xf(np.eye(3),(0,4,0)),x,y,'display:'+screen,nd)
    for i,l in enumerate(labels): a=x-26+i*17.4; p.put(slab(13,4.6,3.4,5.2,1.,.4),a,y+38.6,'black_plastic'); p.text(a,y+38.6,'',1.5)
    p.put(join([slab(4.6,12,3.4,5.2,1.,.4,cx=-W/2+4.2,cy=k*15+4) for k in(-1,1)]),x,y,'black_plastic'); p.knob(x+W/2-9,y+H/2-9,12.5,'flute',h=12.)
    for a,b in((-W/2+6,H/2-6),(W/2-6,H/2-6),(-W/2+6,-H/2+6)): p.put(turned([(0,4),(1.7,4),(1.7,4.6),(0,4.6)],12),x+a,y-b,'metal_dark')
    if screen not in [d['id'] for d in displays]: displays.append(dict(id=screen,size=[768,768]))
def tri(p,x,y,name,prop,label=None):
    """landing gear position light: green triangle locked down, red UNLK in transit"""
    nm='Lt_Gear_'+name; p.bezel(x,y,15.6,15.6,1.1,1.1); p.key(x,y,15,15,1.8,well=.5); p.line([(x-3.6,y-1.2),(x+3.6,y-1.2),(x,y+4.4),(x-3.6,y-1.2)],0x2E3133,.5,False); u=LIT.cell('|','GREEN',9.,6.)
    for i,(mat,t,mn,mx) in enumerate((('GREEN','v',.99,2),)):
        nd='Lit_'+nm; q=[(-4.6,1.8),(4.6,1.8),(0,-5.2)]; a=np.array([(u[0]+u[2])/2]*3); m=Mesh([(a_,b_,1.95) for a_,b_ in q][::-1],[(0,0,1)]*3,[(0,1,2)],a); p.put(m,x,y,'legend_lit',nd); anim(nd,'visible',prop=prop,min=mn,max=mx)
    p.lit(x,y-4.,13.,5.4,'UNLK','RED',prop,.01,.99,nm,1.93)
def arc_gauge(p,x,y):
    """triple indicator: accumulator pressure above, left and right brake pressure below"""
    p.rect(x-26,y-26,52,52,0x0A0B0D,26); k=[(23.5*np.cos(a),23.5*np.sin(a)) for a in np.linspace(0,2*np.pi,48,endpoint=False)]; o=[(27.5*np.cos(a),27.5*np.sin(a)) for a in np.linspace(0,2*np.pi,48,endpoint=False)]; p.put(prism(o,-3,5,bev=1.2,holes=[k]),x,y,'black_plastic'); W=0xF2F2EC
    p.arc(x,y,20,-60,60,GRN,1.4); p.text(x,y-12,'ACCU PRESS',1.7,W); p.text(x,y+6,'BRAKES\nPSI x1000',1.6,W)
    for a in range(-60,61,20): q=np.radians(a); p.line([(x+18*np.sin(q),y-18*np.cos(q)),(x+21*np.sin(q),y-21*np.cos(q))],W,.5)
    for s in(-1,1):
        for a in np.linspace(110,160,5): q=np.radians(a*s); p.line([(x+18*np.sin(q),y-18*np.cos(q)),(x+21*np.sin(q),y-21*np.cos(q))],W,.45)
    for nm,pr,t,r in(('GaugeAccu','sys/brakes/accu-psi',[[0,-60.],[3000,0.],[5000,50.]],16),('GaugeBrkL','controls/brake-left',[[0,-160.],[1,-112.]],15),('GaugeBrkR','controls/brake-right',[[0,160.],[1,112.]],15)): p.put(prism([(-.5,-3),(.5,-3),(.25,r),(-.25,r)],1.2,1.6),x,y,'needle_white',nm); anim(nm,'rotate',-p.n,p.P(x,y),pr,table=t)
    p.put(turned([(0,1),(2.4,1),(2.4,2.4),(0,2.4)],20),x,y,'black_plastic'); q=prism(k,3.6,3.9); p.put(Mesh(q.P,q.N,q.F),x,y,'glass_instrument')
def gear_lever(p,x,y,w=58.,h=122.):
    """gear lever in its recessed panel: short arm, black wheel, UP and DOWN arrows beside the slot"""
    c=10.; pts=[(x-w/2+c,y-h/2),(x+w/2-c,y-h/2),(x+w/2,y-h/2+c),(x+w/2,y+h/2-c),(x+w/2-c,y+h/2),(x-w/2+c,y+h/2),(x-w/2,y+h/2-c),(x-w/2,y-h/2+c)]; p.poly(pts,PAN_D,False); p.line(pts+pts[:1],0x32373C,.7,False); sx=x-13.; p.put(prism([(a-x,y-b) for a,b in pts][::-1],0,2.,bev=.6,holes=[[(a*.955,b*.977) for a,b in [(a-x,y-b) for a,b in pts][::-1]]]),x,y,'du_light')
    p.text(x+13,y-h/2+13,'UP',3.); p.text(x+12,y+h/2-9,'DOWN',2.8); p.line([(x+13,y-10),(x+13,y-38)],LEG,1.6); p.poly([(x+13,y-46),(x+8.5,y-36),(x+17.5,y-36)]); p.line([(x+13,y+8),(x+13,y+38)],LEG,1.6); p.poly([(x+13,y+46),(x+8.5,y+36),(x+17.5,y+36)])
    p.rect(sx-6,y-44,12,88,0x07080A,3); p.put(slab(12,88,.1,.25,3,0),sx,y,'black_plastic')
    arm=join([slab(7,12,-40,40,2,.8),turned([(0,38),(5.4,38),(5.4,44),(0,44)],24)]); R=rot((0,1,0),90); t=(0,0,52); wh=[turned([(0,-6.6),(3.2,-6.6),(4.2,-4.8),(9.4,-4.8),(10,-6.6),(12.6,-7.2),(14.4,-6.2),(15.2,-4.),(15.4,-2.4),(14.6,-2.1),(14.6,-1.2),(15.5,-.9),(15.5,.9),(14.6,1.2),(14.6,2.1),(15.4,2.4),(15.2,4.),(14.4,6.2),(12.6,7.2),(10,6.6),(9.4,4.8),(4.2,4.8),(3.2,6.6),(0,6.6)],56).xf(R,t)]
    nd='GearLever'; sc.node(nd,'Cockpit'); p.put(arm,sx,y,'metal_dark',nd); p.put(join(wh),sx,y,'lever_black',nd); piv=p.P(sx,y,-60); anim(nd,'rotate',p.u,piv,'controls/gear',table=[[0,-17.],[1,17.]]); ctl(nd,'controls/gear','toggle','Landing gear lever',values=[0,1])
    p.lit(sx,y+52,12,6,'|','RED',{'sum':[['warn/gear-not-down',1.]]},.5,9,nd,.6)
def clock(p,x,y,w=84.,h=112.):
    c=12.; o=np.array([(-w/2+c,-h/2),(w/2-c,-h/2),(w/2,-h/2+c),(w/2,h/2-c),(w/2-c,h/2),(-w/2+c,h/2),(-w/2,h/2-c),(-w/2,-h/2+c)]); p.put(prism(o,-6.,4.,bev=1.2,holes=[rr(47,91,2.)]),x,y,'du_light'); p.put(flat_rect(46,90,1.),x,y,'display:CLOCK','DU_CLOCK'); displays.append(dict(id='CLOCK',size=[384,752])); q=p.P
    for a,b,l,pr,nm in((-1,-31,'RST','controls/clock-rst','Pb_ClockRst'),(1,-31,'CHR','controls/clock-chr','Pb_ClockChr')): p.put(turned([(0,4),(4.3,4),(4.3,8),(3.7,8.8),(0,8.8)],24),x+a*32.5,y+b,'knob_grey',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,pr,'inc','Clock: '+l)
    p.put(turned([(0,4),(4.2,4),(4.2,11),(3.4,12),(0,12)],24),x-32.5,y+4,'knob_grey'); p.put(join([slab(4.4,13,6,14,1.6,.6),turned([(0,4),(5.4,4),(5.4,7),(0,7)],24)]),x+32.5,y+4,'knob_grey',rot=40); p.put(join([slab(4.4,13,6,14,1.6,.6),turned([(0,4),(5.4,4),(5.4,7),(0,7)],24)]),x+32.5,y+31,'knob_grey',rot=-40)
def main_panel():
    U=np.array([0,1.,0]); V=np.array([S(TILT),0,-C(TILT)]); W,H=ROW_W,ROW_H; o=np.array([ROW_X,0,ROW_Z])-V*H/2000-U*W/2000; p=Panel('main',o,U,V,W,H,5.5,rough=.5,ts=1.12,bg=PAN); cy=124.
    xs=dict(PFD_L=207.,ND_L=393.,EWD=745.,ND_R=1097.,PFD_R=1283.); hol=[(x,cy,162,212) for x in xs.values()]
    clk=(944.+16,176.); L0,R0=486.,838.; sf=(L0+119,54.); sn=(L0+119,152.)
    p.module(0,0,W,H,False,z=0.,holes=hol+[(sf[0],sf[1],68,72),(sn[0],sn[1],68,72),(R0+122,182.,50,94)])
    for k,x in xs.items(): unit380(p,x,cy,k)
    for x0,w in((0,114),(L0,166),(R0,166),(1376,114)): p.rect(x0+1,1.5,w-2,H-3,0x32373C,2,.5); [p.screw(x0+a,b,r=2.,z=0) for a in(6,w-6) for b in(7,H-7)]
    # ---- left strip: speed limits, standby displays, source switching, gravity extension
    x=L0+31.; v=json_fdm()['limits']['vfe_kt']; p.rect(x-25,12,50,62,PAN_D,1.); p.rect(x-25,12,50,62,LEG,1.,.35,True); p.text(x,17,'LIMIT SPD IAS KT',2.05); 
    for i,(a,b) in enumerate((('VLO/VLE','250/M.55'),('GRVTY EXT','220'),('FLAPS 1',v[1]),('1+F',v[2]),('2',v[3]),('3',v[4]),('FULL',v[5]))): p.text(x-23,24+i*7.6,a,1.9,al='l'); p.text(x+23,24+i*7.6,str(b),1.9,al='r')
    standby(p,*sf,'SFD',('BUGS','LS','-','+')); standby(p,*sn,'SND',('MODE','RNG','-','+'))
    p.rect(L0+4,79,54,163,PAN_D,2.); p.rect(L0+4,79,54,163,0x32373C,2.,.5); p.text(x,84,'SWITCHING',2.3)
    for y,l,ps,pr,nm,tp in((106,'ATT HDG',[(-52,'CAPT\nON 3',0),(0,'NORM',1),(52,'F/O\nON 3',2)],'controls/att-hdg-sw','Knob_AttHdg','ATT HDG source selector'),(160,'AIR DATA',[(-52,'CAPT\nON 3',0),(0,'NORM',1),(52,'F/O\nON 3',2)],'controls/air-data-sw','Knob_AirData','AIR DATA source selector'),(213,'FMS',[(-52,'BOTH\nON 1',0),(0,'NORM',1),(52,'BOTH\nON 2',2)],'controls/fms-sw','Knob_FmsSw','FMS source selector')): p.text(x,y-15.5,l,2.2); p.rotary(x,y+6,15,ps,pr,nm,ts=1.7,lr=14,tip=tp)
    for y in(136,190): p.line([(L0+7,y),(L0+55,y)],LEG,.35)
    x=L0+112.; p.rect(L0+62,203,100,40,PAN_D,2.); p.rect(L0+62,203,100,40,0x32373C,2.,.5); p.text(L0+77,210,'L/G GRVTY',2.)
    for i,l in enumerate(('RESET','OFF','DOWN')): p.text(L0+78,217.5+i*8.6,l,1.9)
    for i,a in enumerate((L0+106,L0+140)): nm='Sw_GrvtyExtn'+('' if i==0 else '2'); p.toggle(a,225,'controls/gear-gravity',nm,None,('','',''),(-1,0,1),tip='Landing gear gravity extension: OFF / DOWN (both switches move together)',sz=.75); p.guard(a,224,25,33,'black')
    # ---- right strip: gear lights, brake pressures, autobrake, fan, anti-skid, gear lever, clock
    x=R0; p.text(x+44,8,'L/G',2.6); tri(p,x+44,22,'Nose','gear/nose/pos'); [tri(p,x+17+i*18.2,44,n,f'gear/{q}/pos') for i,(n,q) in enumerate((('WingL','left'),('BodyL','body-left'),('BodyR','body-right'),('WingR','right')))]; arc_gauge(p,x+126,35)
    p.line([(x+6,58),(x+94,58)],LEG,.35); p.text(x+50,63,'AUTO BRK',2.4); p.line([(x+112,66),(x+112,112)],LEG,.35)
    p.korry(x+18,84,'RTO','','ARM',w=14,h=14,prop='controls/autobrake',act='set',lit=[('b','ARM','BLUE',{'sum':[['controls/autobrake',1.],['controls/autobrake-arm',1.]]},3.9,9)],name='Pb_RtoArm',tip='AUTO BRK RTO ARM',ls=2.,lab_dy=-10.8); controls[-1]['value']=3
    p.korry(x+44,84,'A/BRK','','ON',w=14,h=14,prop='controls/autobrake-arm',lit=[('b','ON','GREEN','gear/autobrake-active',.5,9),('t','ARM','BLUE','controls/autobrake-arm',.5,2)],name='Pb_ABrk',tip='A/BRK push-button',ls=2.,lab_dy=-10.8)
    p.poly([(x+27.6,84),(x+32.6,81.5),(x+32.6,86.5)]); p.poly([(x+56.4,84),(x+61.4,81.5),(x+61.4,86.5)][::-1])
    p.rotary(x+86,93,17,[(-140,'DISARM',0),(-88,'BTV',1.25),(-50,'LO',1),(-12,'2',2),(26,'3',2.25),(64,'HI',3)],'controls/autobrake','Knob_Autobrake',ts=2.,lr=13.,tip='AUTO BRK selector')
    ht={'sum':[[f'gear/brake-temp-{i}',.0625] for i in range(1,17)]}; p.korry(x+140,80,'BRK FAN','HOT','ON',w=15,h=14,prop='controls/brake-fan',lit=[('t','HOT','AMBER',ht,300,1e9),('b','ON','BLUE','controls/brake-fan',.5,2)],name='Pb_BrkFan',tip='BRK FAN',ls=2.,lab_dy=-10.8)
    p.toggle(x+136,107,'controls/anti-skid-off','Sw_AntiSkid',None,('ON','OFF'),(0,1),tip='A-SKID switch',ts=1.8,sz=.62); p.text(x+124,96,'A-SKID',1.9); p.line([(x+6,116),(x+160,116)],LEG,.35)
    gear_lever(p,x+36,181); clock(p,x+122,182)
    # ---- outboard panels: brightness of the units, PFD/ND, reconfiguration, air outlet, loudspeaker
    for sd,x0,s in((-1,0.,'l'),(1,1376.,'r')):
        X=(lambda a:x0+a) if sd<0 else (lambda a:x0+114-a); xi,xo=X(84),X(30)
        for a,y,l,q in((xo,32,'PFD','pfd'),(xi,32,'ND','nd'),(xo,78,'OIT','ois'),(xi,78,'MFD','mfd')): p.pot(a,y,15,f'controls/{q}-{s}-brightness',f'Knob_Brt_{q}_{s}',l,lo='OFF',hi='BRT',tip=f'{l} brightness',h=13)
        for y,l,pr,nm,tp in((26,'PFD/ND',f'controls/display-cycle-{s}',f'Pb_PfdNd_{s}','PFD/ND: swap the two screens'),(72,'RECONFIG',f'controls/reconfig-{s}',f'Pb_Reconfig_{s}','Display reconfiguration')): p.text(X(57),y-9.6,l,1.9); p.c.drawCircle(X(57),y,8.4,p.paint(0x15181B)); p.put(turned([(7.,0),(8.6,0),(8.6,2.6),(7.6,3.2),(7.,2.4)],30),X(57),y,'metal_dark'); p.put(turned([(0,0),(6.4,0),(6.4,2.6),(5.6,3.3),(0,3.3)],28),X(57),y,'black_plastic',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,pr,'inc',tp)
        p.line([(x0+6,101),(x0+108,101)],LEG,.35); cx=X(57)
        a=np.linspace(-np.pi,0,30); w=np.array([(30*np.cos(t),13*np.sin(t)) for t in a]+[(30,3),(-30,3)]); p.put(prism(w,.2,2.,bev=.5),cx,124,'black_plastic'); p.put(join([bbox((k*5.6,-3,3.2),(2.6,9,4.5),bev=.6) for k in range(-4,5)]),cx,124,'white_paint'); p.put(cyl((-27,-3,1.),(27,-3,1.),5.2),cx,124,'knob_grey')
        p.rect(cx-44,146,88,92,0x5F656B,4); g=[[(x_,y_) for x_ in np.arange(-37,38,5.6)] for y_ in np.arange(-38,39,5.6)]; q=[turned([(0,.02),(1.7,.02),(1.7,.04),(0,.04)],6).xf(np.eye(3),(a+(i%2)*2.8,b,0)) for i,r in enumerate(g) for a,b in r if abs(a)+.7*abs(b)<56]; p.put(join(q),cx,192,'black_plastic')
        for a in(-38,38):
            for b in(-40,40): p.screw(cx+a,192+b,r=2.2)
    return p
_fdm={}
def json_fdm():
    import json
    if not _fdm: _fdm.update(json.load(open(OUT+'/fdm/fdm.json')))
    return _fdm
def side_panels():
    """angled panels beside the main panel: onboard information terminal, console light and OIT side switches"""
    for sd,s in((-1,'l'),(1,'r')):
        h=np.array([C(YAW),-sd*S(YAW),0]); u=np.array([sd*S(YAW),C(YAW),0]); v=h*S(TILT)+np.array([0,0,-C(TILT)]); W,H=OIT_W,OIT_H; e=np.array([OIT_O[0],sd*OIT_O[1],OIT_O[2]]); o=e-v*H/2000-(u*W/1000 if sd<0 else 0); q=Panel('ois_'+s,o,u,v,W,H,4.5,bg=0x3E4349,ts=1.12)
        w,hh=308.,192.5; cx,cy=W/2,H-hh/2-15; q.rect(0,0,W,H,0x3E4349); q.module(0,0,W,H,True,z=0.,holes=[(cx,cy,w+2,hh+2)]); q.put(flat_rect(w,hh,-1.2),cx,cy,'display:OIS_'+s.upper(),'DU_OIS_'+s.upper()); q.put(prism(rr(w+15,hh+15,6,n=6),-4,3.2,bev=1.4,holes=[rr(w,hh,2)]),cx,cy,'black_plastic'); displays.append(dict(id='OIS_'+s.upper(),size=[2048,1280]))
        X=(lambda a:a) if sd>0 else (lambda a:W-a); xa,xb=sorted((X(26),X(186))); q.rect(xa,8,xb-xa,37,PAN,2.); q.module(xa,8,xb-xa,37,False,z=1.2); [q.screw(a,b,r=1.7,z=1.2) for a in(xa+5,xb-5) for b in(13,40)]
        q.toggle(X(62),29,f'controls/light-console-{s}',f'Sw_ConsLt_{s}',None,('BRT','DIM','OFF'),(1,.4,0),tip='CONSOLE & FLOOR LT',ts=1.8,sz=.62); q.text(X(62)-10.5,18,'CONSOLE\n& FLOOR LT',1.8,al='r'); q.toggle(X(134),29,f'controls/ois-ots-{s}',f'Sw_OisOts_{s}',None,('NSS AVNCS','FLT OPS'),(0,1),tip='OIT SIDE: NSS AVNCS / FLT OPS',ts=1.7,sz=.62); q.text(X(134)-9.5,29,'OIT\nSIDE',1.9,al='r')
        q.btn(X(222),27,18,12,'VIEW',None,f'controls/ois-view-{s}',name=f'Pb_OisView_{s}',tip='OIT view: next page (flight folder, airport chart, approach chart)',act='inc',ls=2.); q.btn(X(254),27,18,12,'LAPTOP',None,f'controls/ois-laptop-{s}',(f'controls/ois-laptop-{s}',.5,3),name=f'Pb_Laptop_{s}',tip='FLT OPS computer power',ls=2.)
        for i in range(3): q.put(turned([(0,0),(5.4,0),(5.4,2),(4.6,2.6),(0,2.6)],24),X(290+i*17),27,'black_plastic')
def lower_panel():
    """front of the pedestal: MFD, SD, MFD"""
    U=np.array([0,1.,0]); V=np.array([S(LOW_TILT),0,-C(LOW_TILT)]); W,H=LOW_W,LOW_H; p=Panel('lower',LOW_O,U,V,W,H,4.,bg=PAN); xs=(95.,283.,471.); p.rect(0,0,W,H,0x32373C); p.module(0,0,W,H,False,z=-3.,holes=[(x,124,162,212) for x in xs])
    for x,s in zip(xs,('MFD_L','SD','MFD_R')): unit380(p,x,124.,s,W=186.,H=242.)
    p.put(prism(rr(W+12,H+8,4.),-14.,-3.4,bev=1.5,holes=[rr(W-3,H-3,2.)]),W/2,H/2,'navy_plain'); [p.put(slab(26,8,-3.,2.,2,.8),x,-1.,'metal') for x in(95.,283.,471.)]
def efis_cp(p,x0,side,s):
    """EFIS control panel 194 x 88 mm; the QNH block is on the outer side"""
    W=194.; X=(lambda a: x0+a) if side<0 else (lambda a: x0+W-a); c=f'controls/efis-{s}-'; B=lambda x,y,cap,pr,nm,tip,w=12.,h=7.6,**k: p.btn(x,y,w,h,None,cap,pr,(pr,.5,2) if pr else None,name=nm,tip=tip,**k)
    x=X(26); p.lcd(x,26,34,17,'EFISCP_'+s.upper(),(512,256)); p.text(x,14.3,'QNH',1.7); B(X(17),7.,'TAXI',c+'taxi',f'Pb_Taxi_{s}','TAXI camera on the PFD',w=14); B(X(35),7.,'',None,None,'',w=12)
    p.knob(x,56,23,'ring',f'Knob_BaroRing_{s}',h=6.); ctl(f'Knob_BaroRing_{s}','controls/baro-inhg','toggle','QNH unit hPa / inHg'); p.knob(x,56,16.5,'flute',f'Knob_Baro_{s}',h=16); anim(f'Knob_Baro_{s}','rotate',-p.n,p.P(x,56),'controls/baro-hpa',factor=15.,offset=-15*1013.25); ctl(f'Knob_Baro_{s}','controls/baro-hpa','drag','QNH: turn to set, push/pull for QNH / STD',step=1,range=[940,1060],push=f'{c}std'); p.text(x-13,40.5,'in Hg',1.6); p.text(x+13,40.5,'hPa',1.6)
    B(X(17),80.,'LS',c+'ls',f'Pb_LS_{s}','LS'); B(X(35),80.,'VV',c+'vv',f'Pb_VV_{s}','VV (flight path vector)')
    a,b=sorted((X(60),X(186))); px=(b-a)/5; p.rect(a,16.5,b-a,24.,0x0B0D12,1.4); p.put(prism(rr(b-a+2.6,26.6,1.6),-.5,.8,bev=.3,holes=[rr(b-a,24.,1.)]),(a+b)/2,28.5,'black_gloss'); p.rect(a+1.5,18,b-a-3,9.6,0x1C1F4A,.6,glow=False); p.rect(a+1.5,29.4,b-a-3,9.6,0x1C1F4A,.6,glow=False)
    up=(('CSTR','controls/efis-cstr'),('WPT',c+'wpt'),('VORD',c+'vord'),('NDB',c+'ndb'),('ARPT',c+'arpt')); lo=(('ADF1',c+'brg1'),('WX',c+'wx'),('TERR','controls/efis-terr'),('TRAF',c+'traf'),('VOR2',c+'brg2'))
    for i in range(5):
        xx=a+px*(i+.5)
        for (l,pr),y,yb in((up[i],22.8,8.),(lo[i],34.2,48.6)):
            p.text(xx,y,l,2.7,0xE9EBFF); nm=f'Pb_Efis_{l}_{s}'; p.btn(xx,yb,12.4,8.4,None,None,pr,(pr,.5,2),name=nm,tip={'ADF1':'Bearing pointer 1: ADF 1','VOR2':'Bearing pointer 2: VOR 2'}.get(l,l)); q=1 if yb<20 else -1; p.line([(xx-2.4,yb+q*.2),(xx,yb+q*2.4),(xx+2.4,yb+q*.2)],LEG,.6)
    p.rotary(X(94),70,15,[(-90,'LS',0),(-45,'VOR',1),(0,'NAV',2),(45,'ARC',3),(90,'PLAN',4)],c+'mode',f'Knob_NdMode_{s}',ts=1.8,lr=12.4,tip='ND mode',h=14); p.rotary(X(154),70,15,[(-135,'ZOOM',5),(-90,'10',10),(-52,'20',20),(-17,'40',40),(17,'80',80),(52,'160',160),(90,'320',320),(135,'640',640)],c+'range',f'Knob_NdRange_{s}',ts=1.7,lr=12.4,tip='ND range',h=14)
def dome(p,x,y,label,prop,name,tip,ldy=-7.8,d=6.4,act='set',ls=1.7):
    """small round push-button in a metal collar"""
    p.c.drawCircle(x,y,d/2+2.4,p.paint(0x15181B)); p.put(turned([(d/2+.3,0),(d/2+2.2,0),(d/2+2.2,1.8),(d/2+1.4,2.4),(d/2+.3,1.8)],28),x,y,'metal'); p.put(turned([(0,0),(d/2,0),(d/2,2.2),(d/2-.6,2.8),(0,2.8)],24),x,y,'black_plastic',name); p.text(x,y+ldy,label,ls)
    if prop: anim(name,'translate',-p.n,None,'controls/press/'+name,factor=.0014); ctl(name,prop,act,tip,value=1 if act=='set' else None)
def glareshield():
    U=np.array([0,1.,0]); V=np.array([S(FCU_TILT),0,-C(FCU_TILT)]); W,H=FCU_W,FCU_H; p=Panel('fcu',(FCU_TOP[0],-W/2000,FCU_TOP[1]),U,V,W,H,8.,ts=1.15,bg=PAN); w1=194.; xa,xb=w1+1.,W-w1-1.; wm=xb-xa; cx=W/2
    wl,wr=(xa+48,27.),(xb-48,27.); hq=lambda x0,sd: [((x0+26) if sd<0 else (x0+w1-26),26,34,17)]
    p.module(0,0,w1,H,False,holes=hq(0,-1)); p.module(W-w1,0,w1,H,False,holes=hq(W-w1,1)); p.module(xa,0,wm,H,False,holes=[(*wl,84,26.25),(*wr,84,26.25)])
    for a,w in((0,w1),(xa,wm),(W-w1,w1)): [p.screw(a+q,b,r=1.7) for q in(3.6,w-3.6) for b in(H-3.6,)]
    efis_cp(p,0,-1,'l'); efis_cp(p,W-w1,1,'r'); p.lcd(*wl,84,26.25,'FCU_SPDHDG',(1024,320)); p.lcd(*wr,84,26.25,'FCU_ALTVS',(1024,320))
    y=62.
    def sel(x,name,tip,tprop,push,pull,step,rng,fac,ring=None,d=18,h=17,star=False):
        nm='Knob_'+name; p.c.drawCircle(x,y,d/2+2.4,p.paint(0x23292F))
        if star: a=np.linspace(0,2*np.pi,96,endpoint=False); r=d/2+5.2+2.*np.sign(np.sin(a*12))*np.abs(np.sin(a*12))**.7; p.put(prism(np.c_[r*np.cos(a),r*np.sin(a)],0,1.8,bev=.4,holes=[[((d/2+1.6)*np.cos(t),(d/2+1.6)*np.sin(t)) for t in np.linspace(0,2*np.pi,40,endpoint=False)]]),x,y,'du_light')
        if ring: p.knob(x,y,d+8,'ring',nm+'Ring',h=6.); anim(nm+'Ring','rotate',-p.n,p.P(x,y),ring,table=[[0,-20.],[1,20.]]); ctl(nm+'Ring',ring,'toggle','ALT increment 100 / 1000')
        p.knob(x,y,d,'flute',nm,h=h); anim(nm,'rotate',-p.n,p.P(x,y),tprop,factor=fac); anim(nm,'translate',p.n,None,'controls/press/'+nm,factor=.003); ctl(nm,tprop,'drag',tip+': scroll to set, push = managed, pull = selected',step=step,range=rng,push=push,pull=pull)
    x1,x2,x3,x4=xa+26,xa+82,xb-82,xb-26
    sel(x1,'FcuSpd','SPD / MACH selector','ap/target-spd-kt','ap/cmd/spd-push','ap/cmd/spd-pull',1,[100,399],12.); sel(x2,'FcuHdg','HDG / TRK selector','ap/target-hdg-deg','ap/cmd/hdg-push','ap/cmd/hdg-pull',1,[0,359],12.,star=True)
    sel(x3,'FcuAlt','ALT selector','ap/target-alt-ft','ap/cmd/alt-push','ap/cmd/alt-pull',100,[100,49000],.12,ring='controls/alt-step-1000'); sel(x4,'FcuVs','V/S / FPA selector','ap/target-vs-fpm','ap/cmd/vs-push','ap/cmd/vs-pull',100,[-6000,6000],-.12)
    p.text(x3-15,49,'100',1.7); p.text(x3+16,49,'1000',1.7); p.text(x4-13,52,'UP',1.8); p.text(x4-13,73,'DN',1.8); p.text(wl[0]-22,11,'SPD',1.6,glow=True) if False else None
    dome(p,xa+22,8.5,'',"ap/cmd/spd-mach",'Pb_SpdMach','SPD / MACH changeover'); p.text(xa+13,8.5,'MACH',1.7,al='r'); p.text(xa+31,8.5,'SPD',1.7,al='l'); dome(p,xa+74,8.5,'','controls/true-mag','Pb_TrueMag','TRUE / MAG north reference',act='toggle'); p.text(xa+65,8.5,'TRUE',1.7,al='r'); p.text(xa+83,8.5,'MAG',1.7,al='l')
    dome(p,cx,16,'HDG  V/S\nTRK  FPA','ap/trk-fpa','Pb_TrkFpa','HDG-V/S / TRK-FPA',act='toggle',ldy=-10.2); dome(p,xb-66,8.5,'','controls/fcu-meter','Pb_Meter','Altitude in metres',act='toggle'); p.text(xb-57,8.5,'METER',1.7,al='l')
    B=lambda x,y,cap,prop,lit,nm,tip,w=15.,h=11.: p.btn(x,y,w,h,None,cap,prop,lit,name=nm,tip=tip)
    B(cx,33.5,'FD','ap/cmd/fd',('ap/fd',.5,2),'Pb_FD','Flight director',w=13); B(cx-11,54,'AP1','ap/cmd/ap1',('ap/ap1',.5,2),'Pb_AP1','Autopilot 1'); B(cx+11,54,'AP2','ap/cmd/ap2',('ap/ap2',.5,2),'Pb_AP2','Autopilot 2'); B(cx,77,'A/THR','ap/cmd/athr',('ap/athr',.5,2),'Pb_ATHR','Autothrust',w=17)
    B(x2,80.5,'LOC','ap/cmd/loc',({'sum':[['ap/loc-armed',1.],['ap/loc-mode',1.]]},.5,3),'Pb_LOC','LOC',h=9.); B(x3,80.5,'ALT','ap/cmd/alt-push',None,'Pb_AltHold','ALT: level off',h=9.); B(x4,80.5,'APPR','ap/cmd/appr',('ap/appr-armed',.5,2),'Pb_APPR','APPR',h=9.)
    p.btn(x1,80.5,15,9.,None,'EXPED','ap/cmd/exped',('ap/exped',.5,2),name='Pb_Exped',tip='EXPED (the aircraft has no such key; kept for the autopilot function)') if False else None
    # ---- angled warning panels beside the centre, then the loudspeaker panels
    for sd,s in((-1,'l'),(1,'r')):
        for part,(a,w,hh,y0,x0_) in enumerate(((13.,300.,70.,FCU_W/2000+.002,FCU_TOP[0]+.001),(24.,150.,56.,None,None))):
            u=np.array([sd*S(a),C(a),0]); h=np.array([C(a),-sd*S(a),0]); v=h*S(FCU_TILT)+np.array([0,0,-C(FCU_TILT)])
            if part==0: e=np.array([x0_,sd*y0,FCU_TOP[1]-.006]); e1=e+u*sd*w/1000
            else: e=e1+np.array([.001,sd*.002,-.006])
            q=Panel(('gs_','gl_')[part]+s,e if sd>0 else e-u*w/1000,u,v,w,hh,8.,ts=1.15,bg=PAN); q.module(0,0,w,hh,True); X=(lambda t: t) if sd>0 else (lambda t: w-t)
            if part==0:
                q.dome=dome; dome(q,X(22),20,'CHRONO',f'controls/chrono-{s}',f'Pb_Chrono_{s}','CHRONO',act='inc',d=9.,ldy=-10.,ls=1.8)
                q.korry(X(22),50,'SIDESTICK\nPRIORITY','','',w=15,h=14,lit=[('f','CAPT' if sd<0 else 'F/O','GREEN','fbw/dual-input',.5,2)],name=f'Lt_Priority_{s}',ls=1.7); q.korry(X(48),20,None,'ATC','MSG',w=15,h=14,prop='atc/ack',lit=[('f','ATC\nMSG','BLUE','atc/msg-pending',.5,2)],name=f'Pb_AtcMsg_{s}',tip='ATC MSG',act='set')
                nm=f'Pb_Master_{s}'; q.bezel(X(48),50,18,17,1.5,2.2); q.key(X(48),50,18,17,3.2,node=nm,well=.6); q.text(X(48),45.8,'MASTER\nWARN',1.75,0x5A3432,glow=False); q.text(X(48),54.2,'MASTER\nCAUT',1.75,0x5A4E2C,glow=False); q.line([(X(48)-8,50),(X(48)+8,50)],0x060708,.4,False)
                for dy,t,c,pr in((-4.2,'MASTER\nWARN','RED','warn/master-warn'),(4.2,'MASTER\nCAUT','AMBER','warn/master-caut')): q.lit(X(48),50+dy,16.6,7.8,t,c,pr,.5,9,nm,3.3,parent=nm)
                anim(nm,'translate',-q.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,'warn/ack','set','MASTER WARN / MASTER CAUT - push to cancel',value=1)
                q.korry(X(272),30,None,'AUTO','LAND',w=16,h=15,lit=[('f','AUTO\nLAND','RED','warn/autoland',.5,2)],name=f'Lt_Autoland_{s}'); q.rect(min(X(92),X(222)),26,130,26,PAN_D,2.); q.put(slab(130,26,0,1.4,2.,.4),X(157),39,'du_light')
            else: q.text(X(50),8,'LOUDSPEAKER',2.2); q.knob(X(50),32,17,'flute',f'Knob_Spk_{s}',h=14); q.arc(X(50),32,13.5,-135,135,LEG,.5); q.text(X(50)-13,46,'OFF',1.8); q.text(X(50)+13,46,'MAX',1.8); anim(f'Knob_Spk_{s}','rotate',-q.n,q.P(X(50),32),f'controls/loudspeaker-{s}',table=[[0,-135.],[1,135.]]); ctl(f'Knob_Spk_{s}',f'controls/loudspeaker-{s}','drag','Loudspeaker volume',range=[0,1],step=.05); nm=f'Pb_FootWarm_{s}'; q.korry(X(88),32,None,'','ON',w=15,h=15,prop=f'controls/foot-warmer-{s}',lit=[('b','ON','BLUE',f'controls/foot-warmer-{s}',.5,2)],name=nm,tip='Foot warmer')
            GS.append((q,sd,part))
GS=[]
def build(): main_panel(); side_panels(); lower_panel(); glareshield()
