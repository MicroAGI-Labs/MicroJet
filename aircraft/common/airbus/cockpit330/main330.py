"""Main instrument panel (six square display units, ISIS, clock, landing gear panel) and the glareshield (FCU, EFIS control panels, attention getters)."""
from lay330 import *
import lay330
DU=(1024,1024)
def du(p,x,y,screen,w=178.,h=177.,g=158.):
    """6.25 in square display unit: deep dark frame, bevelled inner edge, glass"""
    nd='DU_'+screen; p.put(flat_rect(g,g,.6),x,y,'display:'+screen,nd); p.rect(x-w/2-1,y-h/2-1,w+2,h+2,0x101214,4)
    p.put(prism(rr(w,h,6.,n=8),-6.,4.4,bev=1.4,holes=[rr(g+7,g+7,4.)]),x,y,'du_frame'); a,b=rr(g+7.2,g+7.2,4.,n=6),rr(g-.4,g-.4,1.5,n=6); G=np.stack([np.c_[a,np.full(len(a),3.6)],np.c_[b,np.full(len(b),.75)]],1); m=grid(G,cu=True); m=m if m.N[:,2].mean()>0 else m.flip(); p.put(m,x,y,'black_plastic')
    for k in(-1,1): p.put(turned([(0,4.4),(2.3,4.4),(2.3,4.75),(1.8,5.),(0,5.)],16),x+k*(w/2-5.2),y-h/2+5.2,'metal_dark'); p.put(turned([(0,4.4),(2.3,4.4),(2.3,4.75),(1.8,5.),(0,5.)],16),x+k*(w/2-5.2),y+h/2-5.2,'metal_dark')
    displays.append(dict(id=screen,size=list(DU)))
def gear_lever(p,x,y):
    """landing gear lever: slot, UP / DOWN arrows, wheel shaped knob; the red arrow lights when the gear is not down for landing"""
    p.rect(x-29,y-53,58,106,ck.PAN_D,2); p.rect(x-29,y-53,58,106,LEG,2,.4,True); p.text(x-17,y-43,'UP',3.4); p.text(x-16,y+44,'DOWN',3.2); p.poly([(x-17,y-37),(x-21.5,y-30),(x-12.5,y-30)]); p.line([(x-17,y-30),(x-17,y-20)],LEG,1.2)
    p.rect(x-26,y+13,18,25,0x15181B,1); p.poly([(x-17,y+36),(x-22,y+28),(x-12,y+28)],0x5A1A16,False); p.line([(x-17,y+15),(x-17,y+28)],0x5A1A16,2.4,False)
    p.rect(x-2,y-35,18,70,0x0B0C0D,3); xs=x+7; p.put(prism(rr(19,72,4),0,1.6,bev=.4,holes=[rr(10.5,64,3)]),xs,y,'metal_dark'); p.put(slab(10.5,64,.1,.25,3,0),xs,y,'black_plastic')
    arm=join([slab(6.4,11,-40,46,2,.8),turned([(0,42),(5.4,42),(5.4,49),(0,49)],24)]); T=[(8.6,-4.6),(9.6,-6.9),(12.6,-7.1),(14.4,-6.0),(15.4,-4.1),(15.6,-2.5),(14.7,-2.2),(14.7,-1.3),(15.7,-1.0),(15.7,1.0),(14.7,1.3),(14.7,2.2),(15.6,2.5),(15.4,4.1),(14.4,6.0),(12.6,7.1),(9.6,6.9),(8.6,4.6)]
    tyre=turned(T,64).xf(rot((0,1,0),90),(0,0,58)); hub=turned([(0,-6.6),(3.,-6.6),(3.6,-5.8),(4.,-4.4),(8.0,-4.0),(8.7,-4.6),(8.7,4.6),(8.0,4.0),(4.,4.4),(3.6,5.8),(3.,6.6),(0,6.6)],48).xf(rot((0,1,0),90),(0,0,58)); nd='GearLever'; sc.node(nd,'Cockpit')
    for m,mat in((arm,'metal'),(tyre,'lever_clear'),(hub,'white_paint')): p.put(m,xs,y,mat,nd)
    anim(nd,'rotate',p.u,p.P(xs,y,-60),'controls/gear',table=[[0,-14.],[1,14.]]); ctl(nd,'controls/gear','toggle','Landing gear lever',values=[0,1]); p.lit(x-17,y+25.5,16,23,'|','RED','warn/gear-not-down',.5,9,'GearLever',.6)
def lights(p,x,y,unlk,green,w=20.,h=17.,nm='x'):
    """landing gear indicator: UNLK (red) over a green triangle"""
    p.bezel(x,y,w+.4,h+.4,.9,1.); p.key(x,y,w,h,1.4,well=.4); p.text(x,y-h/4,'UNLK',2.6,0x3A2A2C,glow=False); p.line([(x-5,y+1.6),(x+5,y+1.6),(x,y+7),(x-5,y+1.6)],0x2A3A30,.6,False)
    p.lit(x,y-h/4,w-1.4,h/2-1.4,'UNLK','RED',unlk,.5,2,'Gear_'+nm,1.5); n=f'Lit_Gear_{nm}_dn'; p.put(prism([(-5,2.6),(0,-2.8),(5,2.6)],1.5,1.58),x,y+4.2,'led_green',n); anim(n,'visible',prop=green,min=.995,max=2)
def triple(p,gx,gy,R=26.):
    """ACCU PRESS and BRAKES triple pressure indicator"""
    k=R/23.5; p.rect(gx-R-3,gy-R-3,2*R+6,2*R+6,0x0A0B0D,5); W=0xF2F2EC; p.put(prism(rr(2*R+7,2*R+7,9,n=8),0,5,bev=1.2,holes=[[(R*np.cos(a),R*np.sin(a)) for a in np.linspace(0,2*np.pi,56,endpoint=False)]]),gx,gy,'black_plastic')
    p.arc(gx,gy,20*k,-20,60,GRN,1.6); p.text(gx,gy-7.6*k,'ACCU PRESS',2.1,W); p.text(gx,gy+5.5*k,'BRAKES\nPSI x1000',1.9,W)
    for a,t in((-60,'0'),(-10,''),(40,'4')):
        q=np.radians(a); p.text(gx+14.6*k*np.sin(q),gy-14.6*k*np.cos(q)-.4,t,2.2,W)
    for a in range(-60,61,25): q=np.radians(a); p.line([(gx+18*k*np.sin(q),gy-18*k*np.cos(q)),(gx+21*k*np.sin(q),gy-21*k*np.cos(q))],W,.5)
    for s in(-1,1):
        p.text(gx+s*17*k,gy+1.*k,'3',2.,W); p.text(gx+s*5*k,gy+17.6*k,'0' ,2.,W)
        for a in np.linspace(110,160,4): q=np.radians(a*s); p.line([(gx+18*k*np.sin(q),gy-18*k*np.cos(q)),(gx+21*k*np.sin(q),gy-21*k*np.cos(q))],W,.45)
    for nm,pr,t,r in(('GaugeAccu','sys/brakes/accu-psi',[[0,-60.],[4000,40.],[5000,65.]],17*k),('GaugeBrkL','controls/brake-left',[[0,-160.],[1,-112.]],16*k),('GaugeBrkR','controls/brake-right',[[0,160.],[1,112.]],16*k)): p.put(prism([(-.6,-3.4),(.6,-3.4),(.28,r),(-.28,r)],1.2,1.6),gx,gy,'needle_white',nm); anim(nm,'rotate',-p.n,p.P(gx,gy),pr,table=t)
    p.put(turned([(0,1),(2.6,1),(2.6,2.4),(0,2.4)],20),gx,gy,'black_plastic'); p.put(prism([(R*np.cos(a),R*np.sin(a)) for a in np.linspace(0,2*np.pi,44,endpoint=False)],3.6,3.9),gx,gy,'glass_instrument')
def build():
    U=np.array([0,1.,0]); V=np.array([S(TILT),0,-C(TILT)]); X0=644.; W=2*X0; H=408.; o=np.array([MP_TOP[0],-X0/1000,MP_TOP[1]]); p=P3('main',o,U,V,W,H,6.,rough=.5,ts=1.28); X=lambda x: x+X0
    p.c.clear(skia.Color(38,44,50))
    def mod(x0,x1,y0,y1,holes=(),screws=True): p.rect(X(x0),y0,x1-x0,y1-y0,ck.PAN,1.5); p.module(X(x0),y0,x1-x0,y1-y0,screws,z=0.,holes=[(X(q[0]),*q[1:]) for q in holes])
    # ---- 301VU / 303VU: PFD and ND of each pilot; lower row with the sliding table slot and three boxes
    for sd,sx in((-1,'L'),(1,'R')):
        a,b=sorted((sd*644,sd*269)); mod(a,b,0,226,[(sd*550,125,179,178),(sd*360,125,179,178)],False)
        for x in(sd*640,sd*455,sd*273):
            for y in(9,221): p.screw(X(x)-sd*0,y,2.0)
        du(p,X(sd*550),125,'PFD_'+sx); du(p,X(sd*360),125,'ND_'+sx)
        a,b=sorted((sd*644,sd*280)); p.rect(X(a),228,b-a,80,ck.PAN,1.5); p.module(X(a),228,b-a,80,False,holes=[(X(sd*532),246,180,15,2)])
        # sliding table: front edge with finger grip shows in its slot
        p.put(slab(178,13,-30,1.5,2,.8),X(sd*532),246,'table_top'); p.put(slab(60,5,1.2,5,2,.8),X(sd*532),246,'black_plastic')
        for x,w in((sd*598,72),(sd*462,190),(sd*318,66)): p.put(prism(rr(w,40,3),0,3.2,bev=.8,holes=[rr(w-7,33,2)]),X(x),284,'panel_plain'); p.put(slab(w-7.4,32.6,-9.,-8.,2,0),X(x),284,'black_plastic'); [p.screw(X(x)+k*(w/2+5.5),284,1.9) for k in(-1,1)]
    # ---- 301VU centre: E/WD over SD, registration plate
    mod(-94,94,0,408,[(0,115,179,178),(0,293,179,178)],False); du(p,X(0),115,'EWD'); du(p,X(0),293.5,'SD')
    p.rect(X(-46),392,92,11,0x15181B,1); p.text(X(0),397.5,'A330' if VARIANT=='a330' else 'A340',3.2,0xF0EEE4,glow=False); [p.screw(X(k*88),y,2.) for k in(-1,1) for y in(5,398)]
    left(p,X,mod); right(p,X,mod)
    # ---- 313VU / 314VU: outer panels, turned towards the pilots: GPWS - G/S light and loudspeaker
    for sd,sx in((-1,'l'),(1,'r')):
        a=22.; h=np.array([C(a),-sd*S(a),0]); u=np.array([sd*S(a),C(a),0]); v=h*S(TILT)+np.array([0,0,-C(TILT)]); w=138.; e=np.array([MP_TOP[0]+.014*S(TILT),sd*.6465,MP_TOP[1]-.014*C(TILT)]); q=P3('out_'+sx,e if sd>0 else e-u*w/1000,u,v,w,292.,5.,ts=1.28); q.c.clear(skia.Color(38,44,50)); Y=(lambda t:t) if sd>0 else (lambda t:w-t)
        q.rect(0,0,w,204,ck.PAN,1.5); q.module(0,0,w,204,True); q.rect(0,206,w,86,ck.PAN,1.5); q.module(0,206,w,86,True)
        q.korry(Y(82),40,'GPWS - G/S','PULL UP','GPWS',w=19,h=17,prop='controls/surv-gs-off',lit=[('t','PULL UP','RED',{'sum':[['warn/pull-up',1.],['warn/terrain',1.]]},.5,9),('b','OFF','WHITE','controls/surv-gs-off',.5,2)],name=f'Pb_Gpws_{sx}',tip='GPWS - G/S: glide slope warning off / on',ls=2.5); disc(q,Y(28),40,42,44,.6)
        q.rect(Y(66)-48,90,96,96,0x3A434B,3); q.put(prism(rr(96,96,5),0,3,bev=.8,holes=[[(42*np.cos(t),42*np.sin(t)) for t in np.linspace(0,2*np.pi,60,endpoint=False)]]),Y(66),138,'panel_plain'); q.put(boxuv(prism([(42*np.cos(t),42*np.sin(t)) for t in np.linspace(0,2*np.pi,60,endpoint=False)],.2,.6),.041),Y(66),138,'grille'); [q.screw(Y(66)+i*42,138+j*42,2.,3.) for i in(-1,1) for j in(-1,1)]
        q.put(slab(100,58,0,3,3,.8),Y(69),249,'panel_plain'); q.put(slab(40,9,2.8,5,2,.7),Y(69),268,'black_plastic')
    glareshield_cp()
def left(p,X,mod):
    """311VU: ISIS, clock, terrain on ND, ECAM switching, DCDU place"""
    mod(-267,-96,0,150,[(-151,76,101,101)]); mod(-267,-96,152,230); mod(-276,-96,232,322,[(-146,276,80,80,40)]); mod(-276,-96,324,408)
    # ISIS: 4 x 4 in case with its own keys and the baro knob
    nd='DU_ISIS'; x,y=X(-151),76.; p.put(flat_rect(79,79,3.),x-3.5,y-4,'display:ISIS',nd); p.put(prism(rr(100,100,4,n=8),-8,4.6,bev=1.1,holes=[rr(79.6,79.6,2,-3.5,4)]),x,y,'du_frame'); displays.append(dict(id='ISIS',size=[768,768]))
    for i,(l,pr) in enumerate((('BUGS',None),('LS','controls/isis-ls'),('+',None),('-',None),('RST','controls/isis-rst'))):
        q=(x+43.5,y-38+i*13.5); n='Pb_Isis_'+l if pr else None; p.put(slab(8.4,7.2,3.8,6.4,1.4,.5),*q,'knob_grey',n); 
        if pr: anim(n,'translate',-p.n,None,'controls/press/'+n,factor=.0012); ctl(n,pr,'toggle' if l=='LS' else 'momentary','ISIS '+l)
        g=join([slab(w,.5,6.38,6.46,.1,0,cx=a,cy=b) for w,a,b in(((3.,0,0),) if l=='-' else ((3.,0,0),))]+([slab(.5,3.,6.38,6.46,.1,0)] if l=='+' else [])) if l in'+-' else None
        if g: p.put(g,*q,'black_plastic')
    p.knob(x+43.2,y+41.5,10.5,'flute','Knob_IsisBaro',h=15); anim('Knob_IsisBaro','rotate',-p.n,p.P(x+43.2,y+41.5),'controls/baro-hpa',factor=15.,offset=-15*1013.25); ctl('Knob_IsisBaro','controls/baro-hpa','drag','Standby altimeter setting',step=1,range=[940,1060],push='controls/baro-std')
    disc(p,X(-234),52,56,92,.5); p.text(X(-234),110,'TERR ON ND',2.4); p.btn(X(-234),123,17,14,None,'ON','controls/efis-terr',('controls/efis-terr',.5,2),name='Pb_TerrNd_l',tip='TERR ON ND')
    disc(p,X(-146),191,88,70,.5); p.text(X(-233),165,'NORTH REF',2.3); p.btn(X(-233),180,17,14,None,'TRUE','controls/true-mag',('controls/true-mag',.5,2),name='Pb_NorthRef',tip='NORTH REF: TRUE / MAG')
    # ECAM switching
    p.frame(X(-273),238,82,80,'ECAM SWITCHING',th=2.3); p.text(X(-232),246,'DMC',2.4)
    p.rotary(X(-232),265,13.5,[(-75,'AUTO',0),(-25,'1',1),(25,'2',2),(75,'3',3)],'controls/dmc-ecam','Knob_DmcEcam',ts=2.,lr=12.4,tip='ECAM switching: display management computer',h=12); p.text(X(-232),285.5,'ECAM / ND',2.2)
    p.rotary(X(-232),303.5,13.5,[(-55,'CAPT',-1),(0,'NORM',0),(55,'F/O',1)],'controls/ecam-nd-xfr','Knob_EcamNd',ts=2.,lr=12.4,tip='ECAM / ND transfer',h=12)
    # clock
    x,y=X(-146),276.; p.put(flat_rect(69,69,-1.),x,y,'display:CLOCK','DU_CLOCK'); cl=lambda r,n=64: [(r*np.cos(t),r*np.sin(t)) for t in np.linspace(0,2*np.pi,n,endpoint=False)]; a,b=np.array(cl(39.)),np.array(cl(34.3)); m=grid(np.stack([np.c_[a,np.full(64,2.4)],np.c_[a*.96,np.full(64,3.6)],np.c_[b*1.02,np.full(64,2.8)],np.c_[b,np.full(64,-1.2)]],1),cu=True); m=m if m.N[:,2].mean()>0 else m.flip(); p.put(m,x,y,'du_frame'); p.rect(x-41,y-41,82,82,0x15181B,41); displays.append(dict(id='CLOCK',size=[512,512]))
    p.put(slab(66,66,-6,-1.4,1,0),x,y,'black_plastic')
    for i,(dx,dy,pr,ac,t) in enumerate(((-31,-31,'controls/chrono-l','inc','Clock: CHR start / stop / reset'),(31,-31,'controls/clock-et','inc','Clock: elapsed time run / stop / reset'),(31,31,'controls/clock-set','inc','Clock: time / date in the UTC window'))): n=f'Pb_Clock{i}'; p.put(turned([(0,1),(4.6,1),(4.6,6.2),(3.9,7),(0,7)],26),x+dx,y+dy,'knob_grey',n); anim(n,'translate',-p.n,None,'controls/press/'+n,factor=.0015); ctl(n,pr,ac,t)
    p.text(X(-107),245.5,'ET',2.); p.text(X(-187.4),245.5,'CHR',1.8); p.text(X(-105.5),306.5,'UTC',1.9)
    disc(p,X(-186),366,146,74,.5)
def right(p,X,mod):
    """312VU: limit speeds, landing gear indicator, auto brake, anti-skid, gear lever, triple indicator, gravity extension, DCDU place"""
    mod(96,267,0,54); mod(96,267,56,152); mod(96,276,154,262,()); mod(96,276,264,322); mod(96,276,324,408)
    p.rect(X(112),5,140,44,0x11161B,1.5); p.rect(X(112),5,140,44,LEG,1.5,.35); p.text(X(182),10.5,'LIMIT SPEEDS   IAS KT',2.2,glow=False); L=(('VMO / MMO','330/.86'),('VLE','250/.55'),('VLO','250/.55'),('CONF 1','240'),('1+F','215'),('2','196'),('3','186'),('FULL','180'))
    for i,(a,b) in enumerate(L): c,r=i//4,i%4; p.text(X(116+c*76),17.5+r*8.2,a,2.35,al='l',glow=False); p.text(X(176+c*70),17.5+r*8.2,b,2.35,al='r',glow=False)
    p.line([(X(185),14),(X(185),47)],LEG,.3,False)
    un=lambda *k: {'sum':[[f'gear/{q}/unlk',1.] for q in k]}
    # one light = red while the leg is neither up nor down, green triangle when it is locked down
    p.text(X(141),61,'LDG GEAR',2.6); G=(('nose',141,76),('left',118,98),('right',164,98)) if VARIANT=='a330' else (('nose',141,76),('left',118,98),('centre',141,98),('right',164,98))
    for g,x,y in G: lights(p,X(x),y,{'transit':1} and f'gear/{g}/pos',f'gear/{g}/pos',nm=g)
    for a in anims:                                                          # red: position between the locks
        if a['node'].startswith('Lit_Gear_') and a['node'].endswith('_UNLK'): a.update(min=.004,max=.9949)
    p.text(X(141),114.5,'AUTO / BRK',2.5)
    for i,l in enumerate(('LO','MED','MAX')): p.korry(X(118+i*23),133,l,'DECEL','ON',w=17,h=16,prop='controls/autobrake',vals=[i+1,0],lit=[('b','ON','BLUE','controls/autobrake',i+.5,i+1.5),('t','DECEL','GREEN',{'sum':[['controls/autobrake',1.],['gear/autobrake-active',10.]]},i+10.5,i+11.5)],name=f'Pb_AutoBrk{l}',tip=f'AUTO BRK {l}',ls=2.2,lab_dy=-11.)
    p.korry(X(207),78,'BRK FAN','HOT','ON',w=17,h=15,prop='controls/brake-fan',lit=[('t','HOT','AMBER',{'sum':[['gear/brake-temp-1',.25],['gear/brake-temp-4',.25],['gear/brake-temp-5',.25],['gear/brake-temp-8',.25]]},300,1e9),('b','ON','BLUE','controls/brake-fan',.5,2)],name='Pb_BrkFan',tip='BRK FAN',ls=2.3)
    p.toggle(X(228),128,'controls/anti-skid-off','Sw_AntiSkid','A/SKID &\nN/W STRG',('ON','OFF'),(0,1),tip='ANTI SKID and nose wheel steering',ls=2.2,ts=2.2,sz=.8)
    gear_lever(p,X(136),209); p.text(X(240),171,'TERR ON ND',2.3); p.btn(X(240),183,17,13,None,'ON','controls/efis-terr',('controls/efis-terr',.5,2),name='Pb_TerrNd_r',tip='TERR ON ND'); disc(p,X(192),177,44,38,.5); triple(p,X(222),229)
    # gravity extension: guarded RESET / OFF / DOWN
    p.text(X(150),271.5,'LDG GEAR GRVTY EXTN',2.5)
    for i in range(9): p.poly([(X(106)+i*9,276),(X(110.5)+i*9,276),(X(106)+i*9,280),(X(101.5)+i*9,280)],0xE2B01E,False)
    p.toggle(X(132),300,'controls/gear-gravity','Sw_GrvtyExtn',None,('RESET','OFF','DOWN'),(-1,0,1),tip='Landing gear gravity extension',ts=2.2,sz=.85); p.guard(X(132),300,26,36,'yellow'); disc(p,X(226),293,86,50,.5)
    disc(p,X(180),366,140,74,.5)
def efis_cp(p,x0,side,scr,sfx):
    """EFIS control panel 151 x 82 mm; mirrored on the first officer's side"""
    X=(lambda a: x0+a) if side<0 else (lambda a: x0+EFIS_W-a); s=sfx; c=f'controls/efis-{s}-'
    x=X(30); p.lcd(x,14.5,30,15,scr,(512,256)); p.knob(x,49,21,'ring',f'Knob_BaroRing_{s}',h=5.5); anim(f'Knob_BaroRing_{s}','rotate',-p.n,p.P(x,49),'controls/baro-inhg',table=[[0,35.],[1,-35.]]); ctl(f'Knob_BaroRing_{s}','controls/baro-inhg','toggle','Baro reference unit in Hg / hPa',values=[0,1],labels=['hPa','in Hg']); p.knob(x,49,14.5,'flute',f'Knob_Baro_{s}',h=14); anim(f'Knob_Baro_{s}','rotate',-p.n,p.P(x,49),'controls/baro-hpa',factor=15.,offset=-15*1013.25); ctl(f'Knob_Baro_{s}','controls/baro-hpa','drag','Baro reference: turn to set, push for QNH, pull for STD',step=1,range=[940,1060],push=f'{c}std',pull=f'{c}std')
    p.text(X(13),36,'in Hg',1.6); p.text(X(47),36,'hPa',1.6); p.text(X(30),64,'PULL STD',1.6); p.line([(X(55),6),(X(55),76)],LEG,.35)
    p.btn(X(21),72.5,14.5,9.5,None,'FD','ap/cmd/fd',(f'ap/fd{1 if side<0 else 2}',.5,2),name=f'Pb_FD_{s}',tip='Flight director'); p.btn(X(42),72.5,14.5,9.5,None,'LS',c+'ls',(c+'ls',.5,2),name=f'Pb_LS_{s}',tip='LS')
    for i,l in enumerate(('CSTR','WPT','VOR.D','NDB','ARPT')): xx=X(66+i*17.7) if side<0 else X(66+(4-i)*17.7); pr='controls/efis-cstr' if l=='CSTR' else c+l.lower().replace('.',''); p.btn(xx,12.5,14.2,10.5,None,l,pr,(pr,.5,2),name=f'Pb_Efis_{l.replace(".","")}_{s}',tip=l)
    p.rotary(X(82),42,13.5,[(-90,'LS',0),(-45,'VOR',1),(0,'NAV',2),(45,'ARC',3),(90,'PLAN',4)],c+'mode',f'Knob_NdMode_{s}',ts=1.8,lr=11.8,tip='ND mode',h=12.5); p.text(X(82)-15*(1 if side<0 else 1),30.5,'ROSE',1.6)
    p.rotary(X(127),42,13.5,[(-125,'10',10),(-75,'20',20),(-25,'40',40),(25,'80',80),(75,'160',160),(125,'320',320)],c+'range',f'Knob_NdRange_{s}',ts=1.8,lr=11.6,tip='ND range',h=12.5)
    for i,xx in enumerate((X(82),X(127))): k=(i+1) if side<0 else (i+1); p.text(xx,60.5,str(k),2.2); p.toggle(xx,71,c+f'brg{k}',f'Sw_Brg{k}_{s}',None,('','',''),(-1,0,1),tip=f'Bearing pointer {k}: ADF / OFF / VOR',sz=.62); p.text(xx-9.5,66.5,'ADF',1.8,al='r'); p.text(xx+8,66.5,'VOR',1.8,al='l'); p.text(xx+8,72.5,'OFF',1.7,al='l')
def glareshield_cp():
    U=np.array([0,1.,0]); V=np.array([S(FCU_TILT),0,-C(FCU_TILT)]); G=1.2; XF=EFIS_W+G; W=2*XF+FCU_W; H=FCU_H; p=P3('fcu',(FCU_TOP[0],-W/2000,FCU_TOP[1]),U,V,W,H,8.,ts=1.36); WY=15.3; WH=22.5; WW=72.; xa,xb=XF+56,XF+FCU_W-57
    p.module(0,0,EFIS_W,H,False,holes=[(30,14.5,30,15)]); p.module(XF+FCU_W+G,0,EFIS_W,H,False,holes=[(XF+FCU_W+G+EFIS_W-30,14.5,30,15)]); p.module(XF,0,FCU_W,H,False,holes=[(xa,WY,WW,WH),(xb,WY,WW,WH)])
    for x0,w in((0,EFIS_W),(XF,FCU_W),(XF+FCU_W+G,EFIS_W)):
        for a in((x0+3.6,3.6),(x0+w-3.6,3.6),(x0+3.6,H-3.6),(x0+w-3.6,H-3.6)): p.screw(*a,r=1.7)
    efis_cp(p,0,-1,'EFISCP_L','l'); efis_cp(p,XF+FCU_W+G,1,'EFISCP_R','r'); p.lcd(xa,WY,WW,WH,'FCU_SPDHDG',(1024,320)); p.lcd(xb,WY,WW,WH,'FCU_ALTVS',(1024,320)); X=lambda t: XF+t
    def sel(t,y,name,tip,tprop,push,pull,step,rng,fac,ring=None,d=17,h=16,style='flute',**k):
        nm='Knob_'+name; x=X(t); p.c.drawCircle(x,y,d/2+2.6,p.paint(0x23292F))
        if ring: p.knob(x,y,d+7,'ring',nm+'Ring',h=6.); anim(nm+'Ring','rotate',-p.n,p.P(x,y),ring,table=[[0,-22.],[1,22.]]); ctl(nm+'Ring',ring,'toggle','ALT increment 100 / 1000')
        p.knob(x,y,d,style,nm,h=h); anim(nm,'rotate',-p.n,p.P(x,y),tprop,factor=fac); anim(nm,'translate',p.n,None,'controls/press/'+nm,factor=.003); ctl(nm,tprop,'drag',tip+': scroll to set, push = managed, pull = selected',step=step,range=rng,push=push,pull=pull,**k)
    sel(37,46,'FcuSpd','SPD / MACH selector','ap/target-spd-kt','ap/cmd/spd-push','ap/cmd/spd-pull',1,[100,399],12.); sel(80,46,'FcuHdg','HDG / TRK selector','ap/target-hdg-deg','ap/cmd/hdg-push','ap/cmd/hdg-pull',1,[0,359],12.)
    sel(205,48,'FcuAlt','ALT selector','ap/target-alt-ft','ap/cmd/alt-push','ap/cmd/alt-pull',100,[100,49000],.12,ring='controls/alt-step-1000'); sel(262,48,'FcuVs','V/S / FPA selector','ap/target-vs-fpm','ap/cmd/vs-push','ap/cmd/vs-pull',100,[-6000,6000],-.12,alt=dict(when='ap/trk-fpa',prop='ap/target-fpa-deg',step=.1,range=[-9.9,9.9]))
    p.text(X(188),35.5,'100',1.7); p.text(X(223),35.5,'1000',1.7); p.text(X(279),40,'UP',1.9); p.text(X(279),57,'DN',1.9); p.poly([(X(279),43),(X(277.2),46.4),(X(280.8),46.4)]); p.poly([(X(279),54),(X(277.2),50.6),(X(280.8),50.6)]); p.arc(X(262),48,13.4,25,155,LEG,.4)
    B=lambda t,y,l,cap,prop,lit,nm,tip,**k: p.btn(X(t),y,k.pop('w',16),k.pop('h',11.5),l,cap,prop,lit,name=nm,tip=tip,ls=1.8,**k)
    B(13,24,'SPD\nMACH',None,'ap/cmd/spd-mach',None,'Pb_SpdMach','SPD / MACH changeover',w=10,h=10); B(80,71,None,'LOC','ap/cmd/loc',({'sum':[['ap/loc-armed',1.],['ap/loc-mode',1.]]},.5,3),'Pb_LOC','LOC')
    B(143,12,'HDG  TRK\nV/S  FPA',None,'ap/trk-fpa',None,'Pb_TrkFpa','HDG-V/S / TRK-FPA',w=10,h=9.5); B(130,42,None,'AP 1','ap/cmd/ap1',('ap/ap1',.5,2),'Pb_AP1','Autopilot 1',w=19,h=13.5); B(156,42,None,'AP 2','ap/cmd/ap2',('ap/ap2',.5,2),'Pb_AP2','Autopilot 2',w=19,h=13.5); B(143,65,None,'A/THR','ap/cmd/athr',('ap/athr',.5,2),'Pb_ATHR','Autothrust',w=21,h=13.5)
    B(205,72.5,None,'EXPED','ap/cmd/exped',('ap/exped',.5,2),'Pb_Exped','EXPED',h=10.5)
    B(234,48,None,'METRIC\nALT','controls/fcu-meter',('controls/fcu-meter',.5,2),'Pb_Meter','Metric altitude',w=13,h=11.5); B(262,71,None,'APPR','ap/cmd/appr',('ap/appr-armed',.5,2),'Pb_APPR','APPR')
    # ---- 411/412VU: attention getters, side stick priority, autoland, chrono; the upper edge falls towards the side window
    for sd,sx in((-1,'l'),(1,'r')):
        a=3.; u=np.array([sd*S(a),C(a),0]); h=np.array([C(a),-sd*S(a),0]); v=h*S(FCU_TILT)+np.array([0,0,-C(FCU_TILT)]); w=321.; e=np.array([FCU_TOP[0],sd*(W/2000+.0012),FCU_TOP[1]]); q=P3('gs_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,7.,ts=1.36); Y=(lambda t: t) if sd>0 else (lambda t: w-t); GSE[sx]=e+(u*w*.001 if sd>0 else -u*w*.001)
        q.c.clear(skia.Color(38,44,50)); q.rect(0,0,w,H,ck.PAN,1); ol=[(0,0),(60,0),(w,10),(w,H-3),(0,H)]; ol=[(Y(t)-w/2,H/2-y) for t,y in ol]; q.put(prism(ol,-6,0,bev=.7),w/2,H/2); [q.screw(Y(t),y,1.8) for t,y in((4.5,4.5),(4.5,H-5),(w-5,15),(w-5,H-8),(152,7.5),(152,H-5))]; q.line([(Y(152),12),(Y(152),H-10)],0x2E353C,.5,False)
        for i,(t,c,p1) in enumerate((('MASTER\nWARN','RED','warn/master-warn'),('MASTER\nCAUT','AMBER','warn/master-caut'))):
            y=26+i*31; nm=f'Pb_Master{"Warn" if i==0 else "Caut"}_{sx}'; q.bezel(Y(109),y,26,24,1.5,2.2); q.key(Y(109),y,26,24,3.4,node=nm,well=.6); q.text(Y(109),y,t,3.2,0x4A2A28 if i==0 else 0x4A3E22,glow=False); q.lit(Y(109),y,24,22,t,c,p1,.5,9,nm,3.5,parent=nm); anim(nm,'translate',-q.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,'warn/ack','set','MASTER '+('WARNING' if i==0 else 'CAUTION')+' - push to cancel',value=1)
        q.text(Y(32),15,'CHRONO',2.2); q.put(turned([(0,0),(9,0),(9,2.),(7.6,2.6),(7.6,1.4),(0,1.4)],36),Y(32),29,'metal_dark'); nm=f'Pb_Chrono_{sx}'; q.put(turned([(0,1.2),(7,1.2),(7,4.6),(6.2,5.4),(0,5.6)],36),Y(32),29,'knob_grey',nm); anim(nm,'translate',-q.n,None,'controls/press/'+nm,factor=.0018); ctl(nm,f'controls/chrono-{sx}','inc','CHRONO')
        q.text(Y(32),44.5,'SIDE STICK PRIORITY',1.7); q.bezel(Y(32),58,18.6,17.6,1.1,1.1); q.key(Y(32),58,18,17,1.8,well=.5); q.lit(Y(32),53.6,16.4,7.,'|','RED','fbw/dual-input',1.5,3,f'PrioA_{sx}',1.92); q.lit(Y(32),62.4,16.4,7.,'CAPT' if sd<0 else 'F/O','GREEN','fbw/dual-input',.5,2,f'Prio_{sx}',1.92)
        disc(q,Y(196),43,70,56,.5)
        q.text(Y(277),33,'AUTO LAND',2.2); q.bezel(Y(277),49,25.6,18.6,1.2,1.4); q.key(Y(277),49,25,18,2.2,well=.5); q.lit(Y(277),49,23,16,'AUTO\nLAND','RED','warn/autoland',.5,2,f'Autoland_{sx}',2.3)
        # 413/414VU: loudspeaker volume, ATC message
        a=32.; e=GSE[sx]+np.array([0,0,-.0105]); u=np.array([sd*S(a),C(a),0]); h=np.array([C(a),-sd*S(a),0]); v=h*S(14)+np.array([0,0,-C(14)]); w=100.; Hh=62.; q=P3('ls_'+sx,e if sd>0 else e-u*w/1000,u,v,w,Hh,7.,ts=1.32); q.module(0,0,w,Hh,True); Y=(lambda t: t) if sd>0 else (lambda t: w-t); GSE[sx+'2']=e+(u*w*.001 if sd>0 else -u*w*.001)
        q.pot(Y(30),32,14,f'controls/loudspeaker-{sx}',f'Knob_Spk_{sx}','LOUD\nSPEAKER',lo='OFF',hi='MAX',tip='Loudspeaker volume'); q.korry(Y(72),34,'ATC MSG','ATC','MSG',w=17,h=17,prop='atc/ack',lit=[('f','ATC\nMSG','BLUE','atc/msg-pending',.5,2)],name=f'Pb_AtcMsg_{sx}',tip='ATC MSG: message received, push to acknowledge',ls=2.1,act='set')
        # 417/418VU: EFIS switching, PFD / ND transfer and brightness
        a=62.; e=GSE[sx+'2']+np.array([0,0,-.004]); u=np.array([sd*S(a),C(a),0]); h=np.array([C(a),-sd*S(a),0]); v=h*S(20)+np.array([0,0,-C(20)]); w=164.; Hh=58.; q=P3('sw_'+sx,e if sd>0 else e-u*w/1000,u,v,w,Hh,7.,ts=1.32); q.module(0,0,w,Hh,True); Y=(lambda t: t) if sd>0 else (lambda t: w-t); GSE[sx+'3']=e+(u*w*.001 if sd>0 else -u*w*.001); GSE[sx+'v']=v
        q.text(Y(26),8,'EFIS DMC',2.2); q.rotary(Y(26),33,13.5,[(-50,'3',3),(0,'NORM',0),(50,'2' if sd<0 else '1',2 if sd<0 else 1)],f'controls/dmc-{sx}',f'Knob_DmcEfis_{sx}',ts=2.1,lr=12.4,tip='EFIS switching: display management computer',h=12)
        q.btn(Y(64),32,17,13,'PFD / ND',None,f'controls/pfd-nd-xfr-{sx}',None,name=f'Pb_PfdNd_{sx}',tip='PFD / ND transfer: exchanges the two displays',ls=2.1,side='t'); q.pot(Y(100),32,14,f'controls/pfd-brightness-{sx}',f'Knob_PfdBrt_{sx}','PFD',tip='PFD brightness'); q.pot(Y(138),32,14,f'controls/nd-brightness-{sx}',f'Knob_NdBrt_{sx}','ND',tip='ND brightness')
GSE={}
