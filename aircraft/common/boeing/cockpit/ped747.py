"""747-400 control stand (four thrust and reverse levers, speed brake, flaps, alternate stabiliser trim, fuel control 1 to 4), the plates beside it (stabiliser indicators, parking brake, stabiliser cutout) and the aft aisle stand.
Transponder, trims, radio and audio panels come from ped777.py."""
from lay747 import *
import ped777 as Q,main737 as M7; use(Q)
from ped777 import knob_loft,SW,SH,SX,YC,RQ,DZ,TLA,SPB,REAR_TILT,REAR_L,SHO_TILT,SHO_W,SHO_L,SHO_O,W3
XE4=(-49.5,-16.5,16.5,49.5); XB,XF=-92.,94.; FLP=[33.,22.,11.,0.,-11.,-22.,-34.]; FLN=('UP','1','5','10','20','25','30')
def quadrant(p):
    hw=STAND_HW*1000-.6; th=np.radians(np.linspace(-42.,42.,37)); E=[-hw,-134.,-127.,-119.,-112.,XB-5,XB+5]+[q for x in XE4 for q in(x-4,x+4)]+[XF-5,XF+5,hw]; p.rect(0,0,SW,SH,ck.PAN); prof=lambda r: (r*np.sin(th),r*np.cos(th)+DZ)
    sg=lambda a,b,r,mat: (lambda y,z: p.put(up(grid(np.array([[[x,q,w] for q,w in zip(y,z)] for x in np.linspace(a,b,2)]))),SX,YC,mat))(*prof(r)); yy,zz=prof(RQ)
    for a,b in zip(E[::2],E[1::2]):
        sg(a,b,RQ,None)
        for x,s in((a,-1),(b,1)): q=grid(np.array([[[x,y,z] for y,z in zip(yy,zz)],[[x,y,-8.] for y in yy]])); p.put(q if q.N[:,0].mean()*s>0 else q.flip(),SX,YC,'panel_plain' if abs(x)==hw else 'black_plastic')
    for a,b in zip(E[1::2],E[2::2]): sg(a,b,RQ-7.,'brush_seal')
    Y=lambda a: YC-RQ*S(a); tx=lambda x,a,t,h,al='c',**k: p.text(SX+x,Y(a),t,h,al=al,**k)
    tx(-123,31,'ALTN\nSTAB\nTRIM',1.5); tx(-123,-27,'NOSE\nUP',1.4); tx(-103,20,'NOSE\nDN',1.4); x=XB+8; p.line([(SX+x,Y(33)),(SX+x,Y(-33))],LEG,.5)
    for a,t in((33.,'DN'),(26.,'ARM'),(3.,'FLT\nDET'),(-33.,'UP')): p.line([(SX+x-3,Y(a)),(SX+x+3,Y(a))],LEG,.7); tx(x+4.4,a,t,1.8,'l')
    x=XF-9
    for i,t in enumerate(FLN): p.line([(SX+x-3.5,Y(FLP[i])),(SX+x+3,Y(FLP[i]))],LEG,.7); tx(x-6,FLP[i],t,2.5,'r')
    tx(0,-22,'IDLE',1.8); tx(33,-22,'IDLE',1.8); tx(-33,-22,'IDLE',1.8)
    a=np.linspace(-37,36,40); g=[]                                          # metal gate of the flap lever: a step at every notch
    for t in a: k=min(abs(t-f) for f in FLP); w=XF+5.5+(4.6 if k<1.9 else 2.0); r=RQ+.7; q=np.radians(t); g.append([[XF+16,r*np.sin(q),r*np.cos(q)+DZ],[w,r*np.sin(q),r*np.cos(q)+DZ]])
    p.put(up(grid(np.array(g))),SX,YC,'metal_dark')
def stand():
    p=deck('stand',(STAND_X0,0,STAND_Z),88.,SW,SH,6.5,ts=1.35); quadrant(p); piv=lambda x: p.P(SX+x,YC,DZ); arm=lambda h,w=5.,d=14.: slab(w,d,10,h,2.,.5); o=lambda m: m.xf(np.eye(3),(0,0,DZ)); r=RQ
    for n,x in enumerate(XE4,1):
        s=-1 if n<3 else 1; nd=f'ThrustLever{n}'; A=lambda m,mat,node=nd,par=None: p.put(m,SX+x,YC,mat,node,parent=par)
        A(o(sweep(np.array([np.c_[rr(w,d,2.,n=4),np.full(len(rr(w,d,2.,n=4)),z)] for z,w,d in((10,5.,15),(r+8,5.,15),(r+20,8.,18),(r+46,10.,21))]),None)),'metal_dark'); A(o(knob_loft(29.6,[(r+38,8,0,.74),(r+42,12,0,.93),(r+50,14.5,0,1.),(r+60,15.5,-1,1.),(r+68,13,-3,.98),(r+72,8,-4,.86)])),'lever_ivory')
        if n in(2,3): tg=f'Pb_Toga{n-1}'; A(o(turned([(0,0),(4.4,0),(4.4,4.4),(3.6,5.4),(0,5.6)],20).xf(rot((1,0,0),-90),(0,12.5,r+52))),'knob_dark',tg,nd); ctl(tg,'ap/cmd/b-toga','set','TO/GA switch',value=1); anim(tg,'translate',p.v,None,'controls/press/'+tg,factor=.002)
        if n in(1,4): at=f'Pb_AtDisc{1 if n==1 else 2}'; A(o(turned([(0,0),(5.2,0),(5.2,3.),(4.4,4.),(0,4.2)],22).xf(rot((0,1,0),90*s),(s*14.6,-1,r+54))),'black_gloss',at,nd); ctl(at,'ap/cmd/b-at-disc','set','Autothrottle disconnect switch',value=1); anim(at,'translate',-s*p.u,None,'controls/press/'+at,factor=.0015)
        p.text(SX+x,YC-RQ*S(-31),str(n),2.4); rv=f'ReverserLever{n}'; q=np.array([0,37.,12.]); B=[beam((k*13.4,0,r+46),(k*13.4,*(q[1:]+[0,r+46])),2.2,9.) for k in(-1,1)]; A(o(join(B)),'metal_dark',rv,nd); A(o(cyl((-14.6,*(q[1:]+[0,r+46])),(14.6,*(q[1:]+[0,r+46])),7.,n=18)),'lever_ivory',rv,nd)
        anim(nd,'rotate',p.u,piv(x),f'controls/tla-{n}',table=[[a,-b] for a,b in TLA]); ctl(nd,f'controls/tla-{n}','drag',f'Thrust lever {n}',range=[0,1],detents=[0,1.]); anim(rv,'rotate',p.u,p.P(SX+x,YC,DZ+r+46),f'controls/tla-{n}',table=[[-1,112.],[-.06,48.],[0,0.]]); ctl(rv,f'controls/tla-{n}','drag',f'Reverse thrust lever {n}: pull up (only with the thrust lever at idle)',range=[-1,0],detents=[-1.,0])
    nd='SpeedbrakeLever'; p.put(o(arm(RQ+34)),SX+XB,YC,'metal_dark',nd); p.put(o(knob_loft(34.,[(RQ+30,5,0,.75),(RQ+33,8,0,.96),(RQ+42,9.5,0,1.),(RQ+52,8,0,.98),(RQ+56,5,0,.88)])),SX+XB-3,YC,'lever_ivory',nd); anim(nd,'rotate',p.u,piv(XB),'b/speedbrake-lever',table=[[v,-a] for v,a in SPB]); ctl(nd,'controls/speedbrake','drag','Speed brake lever: pull back to extend, right click = ARMED',range=[0,1],step=.1,detents=[0,1.],alt='controls/spoilers-armed')
    nd='FlapLever'; f=np.array([(-17,0),(-12,3.6),(-3,5.4),(8,5.),(15,2.6),(17,0),(15,-2.),(4,-3.),(-8,-2.4)]); p.put(o(arm(RQ+34)),SX+XF,YC,'metal_dark',nd); p.put(o(slab(10,18,RQ+18,RQ+30,3,1.)),SX+XF,YC,'metal',nd); p.put(prism(rounded_poly(f*[1,1.5],2.,n=3,ne=2),-16,16,bev=1.6,smooth=45).xf(np.array([[0,0,1.],[-1,0,0],[0,1.,0]]),(2,0,DZ+RQ+44)),SX+XF,YC,'lever_ivory',nd); anim(nd,'rotate',p.u,piv(XF),'controls/flaps',table=[[float(i),-a] for i,a in enumerate(FLP)]); ctl(nd,'controls/flaps','drag','Flap lever: UP 1 5 10 20 25 30',range=[0,6],step=1)
    for i,x in enumerate((-130.5,-115.5)):
        nd=f'AltnTrim{i+1}'; p.put(o(slab(3.6,9,20,RQ+16,1.4,.4)),SX+x,YC,'metal_dark',nd); p.put(o(knob_loft(10.,[(RQ+12,4,0,.8),(RQ+14,6.4,0,1.),(RQ+24,6.8,0,1.),(RQ+28,4.4,0,.86)])),SX+x,YC,'lever_ivory',nd); anim(nd,'rotate',p.u,piv(x),'controls/pitch-trim',table=[[-1,-9.],[0,0.],[1,9.]]); ctl(nd,'controls/pitch-trim','momentary','ALTN STAB TRIM lever: left button = nose down (forward), right button = nose up (aft)',values=[-1,1])
def rear():
    """plate behind the levers: fuel control 1 to 4"""
    p=deck('fuelctl',(STAND_X0+SH*.001+.0005,0,STAND_Z-SH*.001*C(88.)),REAR_TILT,SW,REAR_L,7.,ts=1.35); p.mod(0,0,SW,REAR_L,screws=2); p.text(SX,7,'FUEL CONTROL',2.3); y=47.
    for e in(-1,1): p.text(SX+e*100,26,'RUN',2.); p.text(SX+e*100,68,'CUTOFF',1.9); [p.line([(SX+e*84,q),(SX+e*92,q)],LEG,.6) for q in(26,68)]
    for n,x in enumerate((-61.5,-20.5,20.5,61.5),1):
        nd=f'FuelControl{n}'; p.rect(SX+x-12,y-27,24,54,0x101214,5); p.put(prism(rr(28,58,6),0,3.,bev=.8,holes=[rr(13,44,5)]),SX+x,y,'metal_dark'); p.put(slab(5.,8.,-20,24,1.6,.5),SX+x,y,'metal',nd); p.put(knob_loft(23.,[(17,5.5,0,.72),(19,8.4,0,.95),(29,9.4,0,1.),(38,8.6,0,1.),(43,5.2,0,.9)]),SX+x,y,'lever_ivory',nd); p.put(slab(15,7.6,42.6,43.05,1.5,.1),SX+x,y,'black_plastic',nd); m=flat_rect(13.4,6,43.1); m.UV=LIT.cell('FUEL','FRED',13.4,6.); nl=f'Lit_FuelControl{n}'; p.put(m,SX+x,y,'legend_lit',nl,parent=nd); anim(nl,'visible',prop=LT(f'fuel-ctl-fire-{n}'),min=.5,max=99); anim(nd,'rotate',p.u,p.P(SX+x,y,-28.),f'controls/engine-master-{n}',table=[[0,19.],[1,-19.]]); ctl(nd,f'controls/engine-master-{n}','toggle',f'FUEL CONTROL {n}: RUN / CUTOFF',labels=['CUTOFF','RUN'],values=[0,1]); p.text(SX+x,82,str(n),2.6)
def shoulders():
    for sd,sx in SDS:
        u=np.array([0,1.,0]); v=np.array([S(SHO_TILT),0,-C(SHO_TILT)]); o=np.array([SHO_O[0],SHO_O[1] if sd>0 else -SHO_O[1]-SHO_W/1000,SHO_O[2]]); p=BP('shoulder_'+sx,o,u,v,SHO_W,SHO_L,6.,ts=1.45); X=(lambda t:t) if sd>0 else (lambda t:SHO_W-t)
        p.poly_mod([(X(a),b) for a,b in((0,0),(113,0),(113,120),(98,196),(0,196))],[(X(a),b) for a,b in((5,5),(108,5),(5,190),(93,190))]); p.poly_mod([(X(a),b) for a,b in((0,198),(97.5,198),(82,277),(0,277))],[(X(a),b) for a,b in((5,204),(90,204),(5,271),(76,271))]); x=X(30.); p.text(x,8,'STAB TRIM',1.9); p.stabscale(x,86.,122.,'Stab_'+sx,(0,15),'surf/stab',(-4,11),(3,10),1.9); p.text(x,16.5,'NOSE DN',1.5); p.text(x,155.,'NOSE UP',1.5)
        if sd<0:
            nd='ParkBrakeLever'; x,y=X(80),92.; p.rect(x-6,y-34,12,68,0x0A0B0D,3); p.put(prism(rr(18,76,5),0,2.4,bev=.6,holes=[rr(9,64,3)]),x,y,'metal_dark'); p.put(slab(5.,9,-24,26,1.6,.5),x,y,'metal_dark',nd); p.put(knob_loft(27.,[(20,5,0,.75),(22,8,0,.96),(31,9,0,1.),(38,7.6,0,.96),(41,4.4,0,.85)]),x,y,'lever_ivory',nd); anim(nd,'rotate',p.u,p.P(x,y,-34.),'controls/parking-brake',table=[[0,-22.],[1,22.]]); ctl(nd,'controls/parking-brake','toggle','Parking brake lever: pull aft = SET',labels=['OFF','SET'],values=[0,1]); p.text(x,43,'PARKING\nBRAKE',1.8); p.text(x,140,'PULL',1.8); p.dial(X(80),158,4.4,1.8,1.8,glass=False); p.lamp(X(80),158,8.6,8.6,'o','RED','controls/parking-brake',.5,2,'ParkBrake',.5)
            x=X(44); p.push(x-14,236,17,12,None,O('call-fwd'),'CabCall','Chime in the cabin',label='CABIN\nCALL',side='t',ls=1.5,face=0x1C1E21); p.push(x+20,236,17,12,None,O('call-mech'),'GndCall','Horn in the nose wheel well: calls the ground crew',label='GROUND\nCALL',side='t',ls=1.5,face=0x1C1E21)
        else:
            x=X(80); p.text(x,20,'STAB TRIM\nCUT OUT',1.8)
            for i,(t,k,tp) in enumerate((('2','controls/stab-cutout','trim module of hydraulic system 2 (in this simulator: stops the stabiliser)'),('3','b/x/stab-cutout-3','trim module of hydraulic system 3'))): y=62+i*76.; p.tog(x,y,k,'StabCut_'+t,None,('AUTO','CUT OUT'),(0,1),f'STAB TRIM CUT OUT {t}: {tp}',guard='red',closed=0,sz=.86,ts=1.6); p.text(x-15.5,y,t,2.6)
            x=X(44); p.text(x,212,'DATA LOADER',1.7); p.push(x-16,238,17,12,None,'b/x/data-load','DataLoad','DATA LOADER: starts reading (no effect)',label='LOAD',side='b',ls=1.5,face=0x1C1E21); p.ann(x+18,238,24,10,'DATA\nXFR','GREEN',{'sum':[['b/x/data-load',1.]]},'DataXfr')
def aft():
    p=BP('pedestal',PED_O+np.array([0,-PED_W/2000,0]),(0,1,0),(S(PED_TILT),0,-C(PED_TILT)),PED_W,PED_H,6.); A,B,D=2.,152.,302.
    M7.cdu(p,B+1,3,3); Q.transponder(p,B,236); Q.trims(p,B,298)
    def radio(x0,y0,n): c0=len(controls); Q.radio(p,x0,y0,n); [c.update(tooltip=c['tooltip'].replace('panel centre','panel right') if n==2 else c['tooltip'].replace('panel right','panel centre')) for c in controls[c0:]]
    radio(A,3,1); Q.acp(p,A,97,1); radio(D,3,2); Q.acp(p,D,97,2)
    X=lambda x: A+x; y=185.; p.mod(A,y,W3,70); p.text(X(74),y+6,'WEATHER RADAR',2.); p.sel(X(30),y+34,[(-60,'WX',0),(0,'WX+T',1),(60,'MAP',2)],'controls/wxr-mode','WxrMode','Weather radar mode: WX / WX and turbulence / MAP',d=14,ts=1.7,lr=11.); p.text(X(30),y+15,'MODE',1.7); p.dim(X(76),y+34,'controls/wxr-gain','WxrGain','GAIN',rng=(-1,1),lo='MIN',hi='MAX',tip='Weather radar gain (middle = automatic)',d=13); p.dim(X(119),y+34,'controls/wxr-tilt','WxrTilt','TILT',rng=(-1,1),lo='-15',hi='+15',tip='Weather radar antenna tilt',d=13); p.pk(X(53),y+59,20,11,'AUTO','controls/surv-wxr-auto','WxrAuto','Automatic tilt / manual tilt',act='toggle',lit=('GREEN','controls/surv-wxr-auto',-1,.5)); p.pk(X(97),y+59,20,11,'PWS','controls/wxr-pws-off','WxrPws','Predictive windshear warning ON / OFF',act='toggle',lit=('GREEN','controls/wxr-pws-off',-.5,.5))
    radio(A,257,3); Q.acp(p,A,351,3,False); y=439.; p.mod(A,y,W3,58); p.text(X(74),y+6,'OBSERVER',1.8); p.dim(X(28),y+33,'controls/light-map-obs','ObsMap','MAP',tip='Map light of the observer',d=12)
    for i,t in enumerate(('HEADSET','BOOM MIC','HAND MIC')): x=X(66+i*30); p.put(turned([(3.2,0),(8.,0),(8.,2.4),(6.8,3.6),(3.2,3.6)],20),x,y+30,'metal_dark'); p.put(turned([(0,.2),(3.2,.2),(3.2,.4),(0,.4)],14),x,y+30,'black_gloss'); p.text(x,y+44,t,1.5)
    # ---- middle column, rear end: lights of the aisle stand
    y=430.; p.mod(B,y,W3,67); X=lambda x: B+x; p.text(X(74),y+6,'AISLE STAND LIGHTS',1.8); p.dim(X(40),y+38,'controls/light-panel','AislePanel','PANEL',tip='AISLE STAND PANEL: lettering of main panel and aisle stand',d=15); p.dim(X(108),y+38,'controls/light-flood-ped','AisleFlood','FLOOD',tip='AISLE STAND FLOOD: light over the aisle stand',d=15)
    # ---- right column: evacuation, passenger signs, door, printer
    X=lambda x: D+x; y=185.; p.mod(D,y,W3,64); p.text(X(40),y+6,'EVACUATION',1.9); k=O('evac'); p.tog(X(22),y+40,k,'Evac','COMMAND',('ON','OFF'),(1,0),'EVACUATION COMMAND: ON / OFF',guard='red',closed=0,sz=.76,ts=1.5,ls=1.4); nm=p.push(X(58),y+25,18,12,'EVAC','b/x/evac-test','EvacTest','EVAC light: press to test',face=0x1C1E21); p.lamp(X(58),y+25,16,10,'EVAC','FRED',{'sum':[[k,1.],['b/x/evac-test',1.]]},.5,9,'Evac',3.07,nm); p.push(X(58),y+50,15,10,None,O('horn-off'),'EvacHorn','Evacuation HORN SHUTOFF',label='HORN SHUTOFF',side='t',ls=1.3,face=0x1C1E21); p.line([(X(78),y+4),(X(78),y+60)],LEG,.4)
    p.text(X(113),y+6,'FLT DK DOOR',1.9); p.sel(X(113),y+32,[(-60,'UNLKD',1),(0,'AUTO',0),(60,'DENY',-1)],'controls/cockpit-door','FltDkDoor','FLT DK DOOR: UNLKD / AUTO / DENY',d=15,ts=1.6,lr=11.6); p.ann(X(95),y+55,29,9.,'LOCK FAIL','AMBER',LT('door-lock-fail'),'LockFail'); p.ann(X(126.5),y+55,29,9.,'AUTO UNLK','AMBER',LT('door-auto-unlk'),'AutoUnlk')
    y=251.; p.mod(D,y,W3,50); p.text(X(74),y+6,'PASSENGER SIGNS',1.9)
    for x,k,n,t in((40,'controls/no-mobile','NoSmoking','NO SMOKING'),(108,'controls/seat-belts','Belts','SEAT BELTS')): p.sel(X(x),y+34,[(-50,'OFF',0),(0,'AUTO',1),(50,'ON',2)],k,n,t+' sign: OFF / AUTO / ON',d=15,ts=1.6,lr=11.4); p.text(X(x),y+14,t,1.6)
    p.mod(D,303,W3,194,screws=3); cx=D+74; p.text(cx,311,'PRINTER',1.9); p.put(prism(rr(130,140,4),0,5.,bev=1.4,holes=[rr(112,9,2,0,48)]),cx,392,'black_plastic'); p.put(slab(112,9,-6,-5,1,0),cx,344,'black_gloss'); p.put(slab(104,20,3.,3.4,1,0).xf(rot((1,0,0),-24),(0,34,2)),cx,374,'paper'); [p.push(cx-40+i*26.7,477,18,10,t,'b/x/printer-'+t.lower(),'Printer'+t,'Printer: '+tp,face=0x1C1E21) for i,(t,tp) in enumerate((('FEED','paper feed'),('RESET','reset'),('CUT','cut'),('TEST','test')))]
    return p
def build(): stand(); rear(); shoulders(); aft()
