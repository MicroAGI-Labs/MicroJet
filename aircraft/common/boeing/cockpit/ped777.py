"""777 control stand (thrust, reverse, speed brake, flap, alternate pitch trim levers, stabiliser cutout, fuel control), the shoulders beside it (cursor pads, parking brake, stabiliser indicators, alternate flaps) and the aft aisle stand."""
from lay777 import *
import ped737 as P7
from ped737 import knob_loft
SW=2000*STAND_HW; SH=212.; SX=SW/2; YC=106.; RQ=150.; DZ=RQ*C(43.)*-1+0.     # base plane, middle line, axis of the levers, radius of the curved deck
TLA=[(-1.,-27.),(0.,-27.),(1.,29.)]; SPB=[(0.,33.),(.08,26.),(1.,-33.)]; FLP=[33.,23.,12.,2.,-9.,-21.,-34.]
XT,XB,XF=24.,-82.,92.                                                       # thrust levers, speed brake, flaps
REAR_TILT=float(np.degrees(np.arctan2(PED_O[0]-STAND_X0-SH*.001,STAND_Z-SH*.001*C(88.)-PED_O[2])))  # plate between the curved deck and the aisle stand
REAR_L=float(np.hypot(PED_O[0]-STAND_X0-SH*.001,STAND_Z-SH*.001*C(88.)-PED_O[2])*1000)-1.
SHO_TILT=82.; SHO_W=113.; SHO_L=278.; SHO_O=(STAND_X0+.011,STAND_HW+.0015,.060)
def quadrant(p):
    hw=STAND_HW*1000-.6; th=np.radians(np.linspace(-42.,42.,37)); E=[-hw,-134.,-127.,-119.,-112.,XB-5,XB+5,-XT-4,-XT+4,XT-4,XT+4,XF-5,XF+5,hw]; p.rect(0,0,SW,SH,ck.PAN); prof=lambda r: (r*np.sin(th),r*np.cos(th)+DZ)
    sg=lambda a,b,r,mat: (lambda y,z: p.put(up(grid(np.array([[[x,q,w] for q,w in zip(y,z)] for x in np.linspace(a,b,2)]))),SX,YC,mat))(*prof(r)); yy,zz=prof(RQ)
    for a,b in zip(E[::2],E[1::2]):
        sg(a,b,RQ,None)
        for x,s in((a,-1),(b,1)): q=grid(np.array([[[x,y,z] for y,z in zip(yy,zz)],[[x,y,-8.] for y in yy]])); p.put(q if q.N[:,0].mean()*s>0 else q.flip(),SX,YC,'panel_plain' if abs(x)==hw else 'black_plastic')
    for a,b in zip(E[1::2],E[2::2]): sg(a,b,RQ-7.,'brush_seal')
    Y=lambda a: YC-RQ*S(a); tx=lambda x,a,t,h,al='c',**k: p.text(SX+x,Y(a),t,h,al=al,**k)
    tx(-123,31,'ALTN\nPITCH\nTRIM',1.5); tx(-123,-27,'NOSE\nUP',1.4); tx(-103,20,'NOSE\nDN',1.4)
    x=XB+9; p.line([(SX+x,Y(33)),(SX+x,Y(-33))],LEG,.5)
    for t,v in(('DOWN',0.),('ARMED',.08),('UP',1.)): a=np.interp(v,*zip(*SPB)); p.line([(SX+x-3,Y(a)),(SX+x+3,Y(a))],LEG,.7); tx(x+5,a,t,2.2,'l')
    tx(-57,-2,'SPEED\nBRAKE',2.4); x=XF-9
    for i,t in enumerate(('UP','1','5','15','20','25','30')): p.line([(SX+x-3.5,Y(FLP[i])),(SX+x+3,Y(FLP[i]))],LEG,.7); tx(x-7,FLP[i],t,2.7,'r')
    tx(62,-2,'F\nL\nA\nP',2.2); tx(0,-22,'IDLE',2.); [p.line([(SX+s*13,Y(-27)),(SX+s*18,Y(-27))],LEG,.7) for s in(-1,1)]
    a=np.linspace(-37,36,40); g=[]                                          # metal gate of the flap lever: a step at every notch
    for t in a: k=min(abs(t-f) for f in FLP); w=XF+5.5+(4.6 if k<1.9 else 2.0); r=RQ+.7; q=np.radians(t); g.append([[XF+16,r*np.sin(q),r*np.cos(q)+DZ],[w,r*np.sin(q),r*np.cos(q)+DZ]])
    p.put(up(grid(np.array(g))),SX,YC,'metal_dark')
def shoulders():
    for sd,sx in SDS:
        u=np.array([0,1.,0]); v=np.array([S(SHO_TILT),0,-C(SHO_TILT)]); o=np.array([SHO_O[0],SHO_O[1] if sd>0 else -SHO_O[1]-SHO_W/1000,SHO_O[2]]); p=BP('shoulder_'+sx,o,u,v,SHO_W,SHO_L,6.,ts=1.45); X=(lambda t:t) if sd>0 else (lambda t:SHO_W-t)
        p.poly_mod([(X(a),b) for a,b in((0,0),(113,0),(113,120),(82,277),(0,277))],[(X(a),b) for a,b in((5,108),(105,112),(5,271),(76,271))]); c=f'b/ccd/{sx}/'; cx=X(56.5)
        # palm rest with the touch pad of the cursor
        secs=[]
        for y,h in((49,2),(47,6),(40,10),(10,14),(-20,17),(-38,17),(-46,12),(-49,4)): w=52.-(3. if abs(y)>45 else 0); a=np.linspace(0,np.pi,15); secs.append(np.array([[w*np.sign(np.cos(t))*abs(np.cos(t))**.42,y,h*np.sin(t)**.42] for t in a]+[[-w,y,-3],[w,y,-3]]))
        p.put((lambda m:m if m.volume()>0 else m.flip())(sweep(np.array(secs),None,smooth=50.)),cx,52,'soft_black'); T=lambda y: float(np.interp(y,[-49,-46,-38,-20,10,40,47,49],[4,12,17,17,14,10,6,2]))
        def key(x,y,w,h,mat,nm,pr,act,tip,t=None,**k):
            z=T(y); sl=-(T(y+h/2)-T(y-h/2))/h; m=slab(w,h,-2.,2.2,1.6,.6).xf(rot((1,0,0),-np.degrees(np.arctan(sl))),(0,0,z)); p.put(m,cx+x,52-y,mat,nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.001); ctl(nm,pr,act,tip,**k)
            if t: q=flat_rect(w-1.4,h-1.4,2.28); q.UV=LIT.cell(t,'PRINTW',w-1.4,h-1.4); p.put(q.xf(rot((1,0,0),-np.degrees(np.arctan(sl))),(0,0,z)),cx+x,52-y,'legend_print',nm)
        key(0,-5,64,44,'du_frame','Ccd_'+sx,c+'move','drag','Cursor pad: scroll moves the frame on the checklist page, press = select',step=1,push=c+'sel')
        for s in(-1,1): key(s*42,-5,13,44,'knob_dark',f'Pb_CcdSel{"L" if s<0 else "R"}_{sx}',c+'sel','push','Cursor select: ticks or opens the marked line')
        for i,(t,k,tp) in enumerate((('L','l','left inboard'),('C','c','lower centre'),('R','r','right inboard'))): key(-24+i*24,28,20,9,'knob_dark',f'Pb_CcdLoc_{k}_{sx}',c+'loc-'+k,'push',f'Cursor to the {tp} display',t)
        x=X(20.); p.stabscale(x,196.,118.,'Stab_'+sx,(0,15),'surf/stab',(-4,11),(3,10),1.9); p.text(x,122.,'STAB\nNOSE DN',1.5); p.text(x,265.,'NOSE UP',1.5)
        if sd<0:
            nd='ParkBrakeLever'; x,y=X(66),196.; p.rect(x-6,y-34,12,68,0x0A0B0D,3); p.put(prism(rr(18,76,5),0,2.4,bev=.6,holes=[rr(9,64,3)]),x,y,'metal_dark'); p.put(slab(5.,9,-24,26,1.6,.5),x,y,'metal_dark',nd); p.put(knob_loft(27.,[(20,5,0,.75),(22,8,0,.96),(31,9,0,1.),(38,7.6,0,.96),(41,4.4,0,.85)]),x,y,'lever_ivory',nd); anim(nd,'rotate',p.u,p.P(x,y,-34.),'controls/parking-brake',table=[[0,-22.],[1,22.]]); ctl(nd,'controls/parking-brake','toggle','Parking brake lever: pull aft = SET',labels=['OFF','SET'],values=[0,1]); p.text(X(60),146,'PARKING BRAKE',1.7); p.text(X(58),246,'PULL',1.7); p.dial(X(42),232,3.6,1.8,1.8,glass=False); p.lamp(X(42),232,7,7,'o','RED','controls/parking-brake',.5,2,'ParkBrake',.5)
        else:
            k='controls/alt-flaps-arm'; p.text(X(68),128,'ALTN FLAPS',2.); p.sq(X(68),148,k,'AltnFlapsArm','','ALTN FLAPS ARM: the flaps then follow the selector below, driven electrically',('ALTN','WHITE',k,.5,2),low=False,w=17,h=12.6,labels=('OFF','ALTN')); p.text(X(47),148,'ARM',1.8,al='r'); p.sel(X(66),196,[(-52,'RET',-1),(0,'OFF',0),(52,'EXT',1)],'controls/alt-flaps','AltnFlaps','ALTN FLAPS selector: RET / OFF / EXT (with ARM)',d=21,ts=1.9,lr=15.)
def stand():
    p=deck('stand',(STAND_X0,0,STAND_Z),88.,SW,SH,6.5,ts=1.35); quadrant(p); piv=lambda x: p.P(SX+x,YC,DZ); arm=lambda h,w=5.,d=14.: slab(w,d,10,h,2.,.5); o=lambda m: m.xf(np.eye(3),(0,0,DZ)); r=RQ
    for n,x in((1,-XT),(2,XT)):
        s=-1 if n==1 else 1; nd=f'ThrustLever{n}'; A=lambda m,mat,node=nd,par=None: p.put(m,SX+x,YC,mat,node,parent=par)
        A(o(sweep(np.array([np.c_[rr(w,d,2.,n=4),np.full(len(rr(w,d,2.,n=4)),z)] for z,w,d in((10,5.,15),(r+8,5.,15),(r+20,9.,18),(r+46,11.,21))]),None)),'metal_dark'); A(o(knob_loft(38.,[(r+38,8,0,.72),(r+42,12,0,.92),(r+50,14.5,0,1.),(r+60,15.5,-1,1.),(r+68,13,-3,.98),(r+72,8,-4,.86)]).xf(np.eye(3),(s*3.,0,0))),'lever_ivory')
        tg=f'Pb_Toga{n}'; A(o(turned([(0,0),(4.6,0),(4.6,4.4),(3.8,5.4),(0,5.6)],20).xf(rot((1,0,0),-90),(s*3.,12.5,r+52))),'knob_dark',tg,nd); ctl(tg,'ap/cmd/b-toga','set','TO/GA switch',value=1); anim(tg,'translate',p.v,None,'controls/press/'+tg,factor=.002)
        at=f'Pb_AtDisc{n}'; A(o(turned([(0,0),(5.4,0),(5.4,3.),(4.6,4.),(0,4.2)],22).xf(rot((0,1,0),90*s),(s*21.6,-1,r+54))),'black_gloss',at,nd); ctl(at,'ap/cmd/b-at-disc','set','Autothrottle disconnect switch',value=1); anim(at,'translate',-s*p.u,None,'controls/press/'+at,factor=.0015)
        rv=f'ReverserLever{n}'; q=np.array([0,37.,12.]); B=[beam((k*17.,0,r+46),(k*17.,*(q[1:]+[0,r+46])),2.4,9.) for k in(-1,1)]; A(o(join(B)),'metal_dark',rv,nd); A(o(join([cyl((-18.4,*(q[1:]+[0,r+46])),(18.4,*(q[1:]+[0,r+46])),7.,n=18)])),'lever_ivory',rv,nd)
        anim(nd,'rotate',p.u,piv(x),f'controls/tla-{n}',table=[[a,-b] for a,b in TLA]); ctl(nd,f'controls/tla-{n}','drag',f'Thrust lever {"LR"[n-1]}',range=[0,1],detents=[0,1.]); anim(rv,'rotate',p.u,p.P(SX+x,YC,DZ+r+46),f'controls/tla-{n}',table=[[-1,112.],[-.06,48.],[0,0.]]); ctl(rv,f'controls/tla-{n}','drag',f'Reverse thrust lever {"LR"[n-1]}: pull up (only with the thrust lever at idle)',range=[-1,0],detents=[-1.,0])
    nd='SpeedbrakeLever'; p.put(o(arm(RQ+34)),SX+XB,YC,'metal_dark',nd); p.put(o(knob_loft(38.,[(RQ+30,5,0,.75),(RQ+33,8,0,.96),(RQ+42,9.5,0,1.),(RQ+52,8,0,.98),(RQ+56,5,0,.88)])),SX+XB,YC,'lever_ivory',nd); anim(nd,'rotate',p.u,piv(XB),'b/speedbrake-lever',table=[[v,-a] for v,a in SPB]); ctl(nd,'controls/speedbrake','drag','Speed brake lever: pull back to extend, right click = ARMED',range=[0,1],step=.1,detents=[0,1.],alt='controls/spoilers-armed')
    nd='FlapLever'; f=np.array([(-17,0),(-12,3.6),(-3,5.4),(8,5.),(15,2.6),(17,0),(15,-2.),(4,-3.),(-8,-2.4)]); p.put(o(arm(RQ+34)),SX+XF,YC,'metal_dark',nd); p.put(o(slab(10,18,RQ+18,RQ+30,3,1.)),SX+XF,YC,'metal',nd); p.put(prism(rounded_poly(f*[1,1.5],2.,n=3,ne=2),-18,18,bev=1.6,smooth=45).xf(np.array([[0,0,1.],[-1,0,0],[0,1.,0]]),(0,0,DZ+RQ+44)),SX+XF,YC,'lever_ivory',nd); anim(nd,'rotate',p.u,piv(XF),'controls/flaps',table=[[float(i),-a] for i,a in enumerate(FLP)]); ctl(nd,'controls/flaps','drag','Flap lever: UP 1 5 15 20 25 30',range=[0,6],step=1)
    for i,x in enumerate((-130.5,-115.5)):
        nd=f'AltnTrim{i+1}'; p.put(o(slab(3.6,9,20,RQ+16,1.4,.4)),SX+x,YC,'metal_dark',nd); p.put(o(knob_loft(10.,[(RQ+12,4,0,.8),(RQ+14,6.4,0,1.),(RQ+24,6.8,0,1.),(RQ+28,4.4,0,.86)])),SX+x,YC,'lever_ivory',nd); anim(nd,'rotate',p.u,piv(x),'controls/pitch-trim',table=[[-1,-9.],[0,0.],[1,9.]]); ctl(nd,'controls/pitch-trim','momentary','ALTN PITCH TRIM lever: left button = nose down (forward), right button = nose up (aft)',values=[-1,1])
def rear():
    """plate behind the levers: stabiliser cutout and fuel control"""
    p=deck('fuelctl',(STAND_X0+SH*.001+.0005,0,STAND_Z-SH*.001*C(88.)),REAR_TILT,SW,REAR_L,7.,ts=1.35); p.mod(0,0,SW,REAR_L,screws=2); p.text(SX-88,7,'STAB',2.1); p.line([(SX-38,5),(SX-38,REAR_L-5)],LEG,.4)
    for x,t,k,tp in((-112,'C','controls/stab-cutout','centre hydraulic trim module (in this simulator: stops the stabiliser)'),(-64,'R','b/x/stab-cutout-r','right hydraulic trim module')): p.tog(SX+x,46,k,'StabCut_'+t,None,('NORM','CUTOUT'),(0,1),f'STAB cutout {t}: {tp}',guard='red',closed=0,sz=.9,ts=1.7); p.text(SX+x+(-15 if x<-88 else 15),7,t,2.3)
    p.text(SX+52,7,'FUEL CONTROL',2.2); p.text(SX+52,30,'RUN',1.9); p.text(SX+52,68,'CUTOFF',1.8); y=48.
    for n,x in((1,14.),(2,90.)):
        nd=f'FuelControl{n}'; p.rect(SX+x-12,y-27,24,54,0x101214,5); p.put(prism(rr(28,58,6),0,3.,bev=.8,holes=[rr(13,44,5)]),SX+x,y,'metal_dark'); p.put(slab(5.,8.,-20,24,1.6,.5),SX+x,y,'metal',nd); p.put(knob_loft(23.,[(17,5.5,0,.72),(19,8.4,0,.95),(29,9.4,0,1.),(38,8.6,0,1.),(43,5.2,0,.9)]),SX+x,y,'lever_ivory',nd); p.put(slab(15,7.6,42.6,43.05,1.5,.1),SX+x,y,'black_plastic',nd); m=flat_rect(13.4,6,43.1); m.UV=LIT.cell('FUEL','FRED',13.4,6.); nl=f'Lit_FuelControl{n}'; p.put(m,SX+x,y,'legend_lit',nl,parent=nd); anim(nl,'visible',prop=LT(f'fuel-ctl-fire-{n}'),min=.5,max=99); anim(nd,'rotate',p.u,p.P(SX+x,y,-28.),f'controls/engine-master-{n}',table=[[0,19.],[1,-19.]]); ctl(nd,f'controls/engine-master-{n}','toggle',f'FUEL CONTROL {"LR"[n-1]}: RUN / CUTOFF',labels=['CUTOFF','RUN'],values=[0,1]); p.text(SX+x,82,'LR'[n-1],2.4)
# ------------------------------------------------------------------------------------------------ aft aisle stand
W3=148.
def fire(p,x0,y0,H=69.):
    X=lambda x: x0+x; p.mod(x0,y0,W3,H,screws=2); p.text(X(74),y0+6,'ENGINE FIRE',1.9); cy=y0+37
    for t,n,x in(('L',1,37.),('R',2,111.)):
        cx=X(x); pr=O(f'fire-eng-{n}'); ag=f'agent-eng-{n}-'; nd='FireHandle_'+t; p.rect(cx-26,cy-17,52,34,0x101214,4); p.rect(cx-26,cy-17,52,34,LEG,4,.45,True); p.text(cx-29,cy,'1',2.2,al='r') if n==1 else p.text(cx+29,cy,'2',2.2,al='l'); p.text(cx,cy+22,'1  DISCH  2',1.6)
        p.put(join([slab(9,9,-30,16,2,.5),turned([(0,0),(12,0),(12,2),(9,3),(0,3)],24)]),cx,cy,'metal_dark',nd); p.put(knob_loft(46.,[(12,6,0,.86),(14,9,0,.98),(22,10.6,0,1.),(32,10,0,1.),(37,7,0,.93)]),cx,cy,'lever_black',nd); m=flat_rect(22,9,37.2); m.UV=LIT.cell(t,'FRED',22,9.); nl='Lit_'+nd; p.put(slab(24,11,36.6,37.1,2,.1),cx,cy,'handle_dark',nd); p.put(m,cx,cy,'legend_lit',nl,parent=nd); anim(nl,'visible',prop=LT(f'fire-eng-{n}'),min=.5,max=99)
        anim(nd,'translate',p.n,None,pr,factor=.026); anim(nd,'rotate',-p.n,p.P(cx,cy),{'sum':[[O(ag+'1'),-1.],[O(ag+'2'),1.]]},table=[[-1,-40.],[0,0.],[1,40.]]); ctl(nd,pr,'toggle',f'Engine fire switch {t}: pull up / push back',labels=['IN','PULLED'],values=[0,1])
        for s,b in((-1,'1'),(1,'2')): e=f'{nd}_{b}'; p.put(slab(8,15,14,33.5,3.6,1.8,cx=s*20.5),cx,cy,'lever_black',e,parent=nd); p.put(slab(4,1.2,33.45,33.7,.4,0,cx=s*20.5),cx,cy,'white_paint',e); ctl(e,O(ag+b),'toggle',f'Engine fire switch {t}: turn to the {"left" if s<0 else "right"} = extinguisher bottle {b} (after pulling)',labels=['','DISCHARGED'],values=[0,1])
    for i,y in enumerate((25,37)): p.ann(X(74),y0+y,16,9.5,f'BTL {i+1}\nDISCH','AMBER',LT(f'bottle-{i+1}'),f'Bottle{i+1}')
    for s,t in((-1,'L'),(1,'R')): p.push(X(74+s*5),y0+53,6.4,6.4,None,f'b/x/fire-ovrd-{t.lower()}','FireOvrd'+t,f'Engine fire switch {t} lock override: frees the switch when there is no fire warning',face=0x3A3D40)
    p.text(X(74),y0+61,'OVRD',1.4)
def radio(p,x0,y0,n,H=92.):
    """radio tuning panel"""
    X=lambda x: x0+x; Y=lambda y: y0+y; b=f'b/com/{n}/'; nm_=('left','centre','right')[n-1]; hs=[(X(35),Y(17),50,20),(X(113),Y(17),50,20)]; p.mod(x0,y0,W3,H,holes=hs); [p.win(*h,f'RAD_{n}',(768,192),(i*.5,0,i*.5+.5,1)) for i,h in enumerate(hs)]; p.text(X(35),Y(31.5),'ACTIVE',1.6); p.text(X(113),Y(31.5),'STANDBY',1.6)
    p.push(X(74),Y(17),17,11,None,b+'xfr',f'RadXfr{n}',f'Radio tuning panel {nm_}: exchange active and standby frequency',act='push',face=0x1C1E21); [(p.line([(X(70),Y(17+k)),(X(78),Y(17+k))],WHT,.6),p.poly([(X(74+s*5.6),Y(17+k)),(X(74+s*2.6),Y(15.4+k)),(X(74+s*2.6),Y(18.6+k))])) for s,k in((1,-1.8),(-1,1.8))]
    for i,(t,k) in enumerate((('VHF L','vhf-l'),('VHF C','vhf-c'),('VHF R','vhf-r'),('HF L','hf-l'),('AM','am'),('HF R','hf-r'))): p.pk(X(14.+(i%3)*22),Y(47+(i//3)*17),20,12.5,t,b+k,f'Rad{n}_{k}',f'Radio tuning panel {nm_}: '+(f'tunes {t}' if k!='am' else 'AM on HF'),lit=('GREEN',b+'sel',{0:0,1:1,2:2,3:3,5:4}[i]-.5,{0:0,1:1,2:2,3:3,5:4}[i]+.5) if k!='am' else ('GREEN',b+'am-on',.5,2),ts=2.1)
    p.ann(X(27.5),Y(82),38,8,'OFFSIDE TUNING','WHITE',LT(f'com-offside-{n}'),f'Offside{n}'); p.pk(X(59),Y(81.5),18,10,'OFF',b+'off',f'Rad{n}_off',f'Radio tuning panel {nm_}: OFF',act='toggle',lit=('WHITE',b+'off',.5,2),ts=2.1)
    p.turn(X(120),Y(60),b+'mhz',f'RadMhz{n}',f'Radio tuning panel {nm_}: standby frequency, MHz (outer knob)',1,None,d=25,h=8,style='bring',fac=15.); p.turn(X(120),Y(60),b+'khz',f'RadKhz{n}',f'Radio tuning panel {nm_}: standby frequency, kHz (inner knob)',1,None,d=15,h=17,fac=15.); p.dim(X(86),Y(66),b+'sens',f'RadSens{n}','HF SENS',tip=f'Radio tuning panel {nm_}: HF sensitivity',d=10,lo=None,hi=None,ls=1.5)
def acp(p,x0,y0,n,live=True):
    """audio control panel: microphone keys over the listen knobs"""
    W,H=W3,86.; p.mod(x0,y0,W,H); q=f'controls/rmp{n}-' if live else 'b/x/obs-'; X=lambda x: x0+x; Y=lambda y: y0+y; who={1:'left',2:'right',3:'observer'}[n]
    A=(('L','lsk1','vhf1','VHF L'),('C','lsk2','vhf2','VHF C'),('R','lsk3','vhf3','VHF R'),('FLT','tx-int','int','FLT'),('CAB','tx-cab','cab','CAB'),('PA','tx-pa','pa','PA')); B=(('L','tx-hf1','hf1','HF L'),('R','tx-hf2','hf2','HF R'),('1','tx-sat1','sat1','SAT 1'),('2','tx-sat2','sat2','SAT 2'),('SPKR',None,'ils','SPKR'),('VOR ADF',None,'vor1','VOR ADF'))
    for r,row in enumerate((A,B)):
        for i,(t,k,vk,full) in enumerate(row):
            x,y=X(15.+i*19.7),Y(12.5+r*36.)
            if k:
                v=k[:3]=='lsk' and live; p.push(x,y,17,11,'MIC',q+k,f'Acp{n}_{k}',f'Audio panel ({who}): transmit on {full}',act='inc' if v else 'toggle',lit=('MIC','GREEN',f'com/rmp{n}/sel' if v else q+k,i-.5 if v else .5),ts=1.9,face=0x1C1E21)
                if v: anims[[j for j,a in enumerate(anims) if a['type']=='visible'][-1]]['max']=i+.5
            nm=f'Acp{n}_Vol_{vk}'; ky=y+16.; p.c.drawCircle(x,ky,6.4,p.paint(0x1B1F23)); p.knob(x,ky,10.,'bround',nm,h=9); p.text(x,y+7.8,full,1.4); anim(nm,'rotate',-p.n,p.P(x,ky),q+'vol-'+vk,table=[[0,-135.],[1,135.]]); anim(nm,'translate',p.n,None,q+'rx-'+vk,factor=.002); ctl(nm,q+'vol-'+vk,'drag',f'Audio panel ({who}) {full}: press = listen on / off, scroll = volume',range=[0,1],step=.05,push=q+'rx-'+vk); p.lamp(x+8.,ky,1.5,4.2,'|','GREEN',q+'rx-'+vk,.5,2,f'Rx{n}_{vk}',.3)
    p.sel(X(133),Y(28),[(-55,'V',1),(0,'B',0),(55,'R',2)],q+'voice',f'Acp{n}_Filter',f'Audio panel ({who}): filter V (voice) / B (both) / R (range)',d=9.5,ts=1.5,lr=7.8,h=9.); p.text(X(133),Y(38),'FILTER',1.3); p.sel(X(133),Y(60),[(-60,'L',0),(-20,'C',1),(20,'R',2),(60,'ADF',3)],q+'nav-sel',f'Acp{n}_NavSel',f'Audio panel ({who}): receiver heard on the VOR ADF knob',d=9.5,ts=1.4,lr=7.8,h=9.); p.tog(X(20),Y(78),q+'int-rad',f'Acp{n}_RtIc',None,('','',''),(1,0,-1),f'Audio panel ({who}): MIC - INT push to talk',sz=.40,spring=True,labels=['INT','MIC']); p.text(X(13.4),Y(78),'MIC',1.4,al='r'); p.text(X(28),Y(78),'INT',1.4,al='l')
def transponder(p,x0,y0,H=60.):
    X=lambda x: x0+x; Y=lambda y: y0+y; h=(X(74),Y(16),46,15); p.mod(x0,y0,W3,H,holes=[h]); p.win(*h,'XPDR',(384,128)); p.sel(X(20),Y(22),[(-42,'L',1),(42,'R',2)],'controls/xpdr-sys','XpdrSys','Transponder L / R',d=12,ts=1.9,lr=9.6); p.text(X(20),Y(6.5),'XPDR',1.6); p.sel(X(122),Y(27),[(-78,'STBY',0),(-27,'ALT\nOFF',1),(27,'TA',2),(78,'TA/RA',3)],'controls/tcas-mode','Tcas','Transponder / TCAS: STBY / ALT RPTG OFF / TA ONLY / TA/RA',d=13,ts=1.35,lr=9.8)
    for x,a,b in((47,1,2),(94,3,4)): p.turn(X(x),Y(44),f'b/xpdr/d{a}',f'XpdrD{a}',f'Transponder code, digit {a} (outer knob)',1,[0,7],d=18,h=7,style='bring',fac=45.); p.turn(X(x),Y(44),f'b/xpdr/d{b}',f'XpdrD{b}',f'Transponder code, digit {b} (inner knob)',1,[0,7],d=11,h=15,fac=45.)
    p.push(X(70.5),Y(44),14,10,'IDENT','controls/surv-ident','Ident','IDENT',act='toggle',ts=1.9,face=0x1C1E21); p.ann(X(20),Y(48),22,9,'XPDR FAIL','AMBER',LT('atc-fail'),'AtcFail')
def trims(p,x0,y0,H=130.):
    X=lambda x: x0+x; Y=lambda y: y0+y; p.mod(x0,y0,W3,H,screws=3); cx=X(74); y=Y(40); p.text(cx,Y(6),'RUDDER',2.); p.c.drawCircle(cx,y,19,p.paint(0x1B1F23)); p.knob(cx,y,31,'bround','Knob_RudTrim',h=17); anim('Knob_RudTrim','rotate',-p.n,p.P(cx,y),'controls/rudder-trim-deg',factor=18.); ctl('Knob_RudTrim','controls/rudder-trim-deg','drag','RUDDER trim: scroll up = nose right',range=[-17,17],step=.2); p.text(cx-34,y,'NOSE\nLEFT',1.8); p.text(cx+34,y,'NOSE\nRIGHT',1.8)
    y=Y(76); p.rect(cx-50,y-8,100,16,0x0B0C0E,2); [p.line([(cx+v*2.8,y-6),(cx+v*2.8,y-(1 if v%5==0 else 3))],WHT,.5) for v in range(-17,18)]; [p.text(cx+v*2.8,y+2.4,str(abs(v)),1.8,WHT) for v in range(-15,16,5)]; p.put(prism(rr(106,20,2.5),0,2.2,bev=.6,holes=[rr(100,14,1.)]),cx,y,'black_plastic'); p.put(prism([(-1.5,-5.6),(1.5,-5.6),(0,-.8)],.6,1.),cx,y,'needle_amber','Needle_RudTrim'); anim('Needle_RudTrim','translate',p.u,None,'controls/rudder-trim-deg',table=[[-17,-.0476],[17,.0476]])
    p.push(X(127),Y(20),15,11,None,'controls/rudder-trim-deg','TrimCancel','MANUAL TRIM CANCEL: rudder trim back to zero',act='set',val=0,label='MANUAL TRIM\nCANCEL',side='b',ls=1.4,face=0x1C1E21); y=Y(110); p.text(cx,Y(95),'AILERON',2.)
    for i in(-1,1): nd=f'Sw_AileronTrim{"A" if i<0 else "B"}'; p.rect(cx+i*12-7,y-7,14,14,0x101316,3); p.put(slab(5,12,-8,13,2,.5),cx+i*12,y,'metal_dark',nd); p.put(knob_loft(11.,[(9,5.4,0,.8),(11,7.4,0,1.),(17,7.4,0,1.),(20,5.,0,.85)]),cx+i*12,y,'switch_white',nd); anim(nd,'rotate',p.v,p.P(cx+i*12,y,-8.),'controls/aileron-trim',table=[[-1,-22.],[1,22.]]); ctl(nd,'controls/aileron-trim','drag','AILERON trim (both switches act together): scroll up = right wing down',range=[-1,1],step=.05)
    p.text(cx-38,y,'LEFT WING\nDOWN',1.7); p.text(cx+38,y,'RIGHT WING\nDOWN',1.7); [p.poly([(cx+k*21,y-3),(cx+k*21,y+3),(cx+k*24.5,y)]) for k in(-1,1)]
def aft():
    p=BP('pedestal',PED_O+np.array([0,-PED_W/2000,0]),(0,1,0),(S(PED_TILT),0,-C(PED_TILT)),PED_W,PED_H,6.); A,B,D=2.,152.,302.; import main737 as M7
    fire(p,B,3); M7.cdu(p,B+1,74,3); transponder(p,B,305); trims(p,B,367)
    radio(p,A,3,1); acp(p,A,97,1); radio(p,D,3,3); acp(p,D,97,2)
    X=lambda x: A+x; y=185.; p.mod(A,y,W3,70); p.text(X(74),y+6,'WEATHER RADAR',2.); p.sel(X(30),y+34,[(-60,'WX',0),(0,'WX+T',1),(60,'MAP',2)],'controls/wxr-mode','WxrMode','Weather radar mode: WX / WX and turbulence / MAP',d=14,ts=1.7,lr=11.); p.text(X(30),y+15,'MODE',1.7); p.dim(X(76),y+34,'controls/wxr-gain','WxrGain','GAIN',rng=(-1,1),lo='MIN',hi='MAX',tip='Weather radar gain (middle = automatic)',d=13); p.dim(X(119),y+34,'controls/wxr-tilt','WxrTilt','TILT',rng=(-1,1),lo='-15',hi='+15',tip='Weather radar antenna tilt',d=13); p.pk(X(53),y+59,20,11,'AUTO','controls/surv-wxr-auto','WxrAuto','Automatic tilt / manual tilt',act='toggle',lit=('GREEN','controls/surv-wxr-auto',-1,.5)); p.pk(X(97),y+59,20,11,'PWS','controls/wxr-pws-off','WxrPws','Predictive windshear warning ON / OFF',act='toggle',lit=('GREEN','controls/wxr-pws-off',-.5,.5))
    radio(p,A,257,2); acp(p,A,351,3,False); y=439.; p.mod(A,y,W3,58); p.text(X(74),y+6,'OBSERVER',1.8); p.dim(X(28),y+33,'controls/light-map-obs','ObsMap','MAP',tip='Map light of the observer',d=12)
    for i,t in enumerate(('HEADSET','BOOM MIC','HAND MIC')): x=X(66+i*30); p.put(turned([(3.2,0),(8.,0),(8.,2.4),(6.8,3.6),(3.2,3.6)],20),x,y+30,'metal_dark'); p.put(turned([(0,.2),(3.2,.2),(3.2,.4),(0,.4)],14),x,y+30,'black_gloss'); p.text(x,y+44,t,1.5)
    # ---- right column: evacuation, door, lights, printer
    X=lambda x: D+x; y=185.; p.mod(D,y,W3,70); p.text(X(40),y+6,'EVACUATION',2.); k=O('evac'); p.tog(X(22),y+42,k,'Evac','COMMAND',('ON','OFF'),(1,0),'EVACUATION COMMAND: ON / OFF',guard='red',closed=0,sz=.8,ts=1.6,ls=1.5); nm=p.push(X(58),y+28,18,14,'EVAC','b/x/evac-test','EvacTest','EVAC light: press to test',face=0x1C1E21); p.lamp(X(58),y+28,16,12,'EVAC','FRED',{'sum':[[k,1.],['b/x/evac-test',1.]]},.5,9,'Evac',3.07,nm); p.push(X(58),y+54,15,10,None,O('horn-off'),'EvacHorn','Evacuation HORN SHUTOFF',label='HORN SHUTOFF',side='t',ls=1.4,face=0x1C1E21); p.line([(X(78),y+4),(X(78),y+66)],LEG,.4)
    p.text(X(113),y+6,'FLT DK DOOR',2.); p.sel(X(113),y+35,[(-60,'UNLKD',1),(0,'AUTO',0),(60,'DENY',-1)],'controls/cockpit-door','FltDkDoor','FLT DK DOOR: UNLKD / AUTO / DENY',d=16,ts=1.7,lr=12.4); p.ann(X(95),y+60,29,9.4,'LOCK FAIL','AMBER',LT('door-lock-fail'),'LockFail'); p.ann(X(126.5),y+60,29,9.4,'AUTO UNLK','AMBER',LT('door-auto-unlk'),'AutoUnlk')
    y=257.; p.mod(D,y,W3,58); p.text(X(74),y+6,'AISLE STAND',1.8); p.dim(X(30),y+36,'controls/light-panel','AislePanel','PANEL',tip='AISLE STAND PANEL: lettering of main panel and aisle stand',d=14); p.dim(X(74),y+36,'controls/light-flood-ped','AisleFlood','FLOOD',tip='AISLE STAND FLOOD: light over the aisle stand',d=14); p.push(X(118),y+34,16,12,None,O('call-fwd'),'CabCall','Chime in the cabin',label='CABIN\nCALL',side='t',ls=1.6,face=0x1C1E21)
    p.mod(D,317,W3,180,screws=3); cx=D+74; p.text(cx,325,'PRINTER',1.9); p.put(prism(rr(130,132,4),0,5.,bev=1.4,holes=[rr(112,9,2,0,44)]),cx,400,'black_plastic'); p.put(slab(112,9,-6,-5,1,0),cx,356,'black_gloss'); p.put(slab(104,20,3.,3.4,1,0).xf(rot((1,0,0),-24),(0,30,2)),cx,386,'paper'); [p.push(cx-40+i*26.7,478,18,10,t,'b/x/printer-'+t.lower(),'Printer'+t,'Printer: '+tp,face=0x1C1E21) for i,(t,tp) in enumerate((('FEED','paper feed'),('RESET','reset'),('CUT','cut'),('TEST','test')))]
    return p
def build(): stand(); rear(); shoulders(); aft()
