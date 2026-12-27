"""737NG control stand (thrust, reverse, speed brake, flap and start levers, trim wheels) and aft electronics panel (fire protection, radios, audio, transponder, trim)."""
from lay737 import *
SW,SH=STAND_W,(STAND_X1-STAND_X0)*1000.; SX=SW/2; YC=150.; RQ=150.; DZ=48.-RQ                       # stand: centre line, axis of the levers (y from the front edge, z), radius of the quadrant
TLA=[(-1.,-27.),(0.,-27.),(1.,29.)]                                          # thrust lever angle, + forward; reverse thrust moves only the small levers
SPB=[(0.,33.),(.08,27.),(.55,-4.),(1.,-33.)]                                 # speed brake lever: DOWN, ARMED, FLIGHT DETENT, UP
FLP=[33.,27.,21.,13.,3.,-7.,-17.,-25.,-34.]                                  # flap lever: angle of the nine notches
def quadrant(p):
    """curved deck of the control stand between the slots of the levers; its art lies in the panel picture (seen from above)"""
    hw=112.; half=float(np.degrees(np.arccos(-DZ/RQ)))-1.; th=np.radians(np.linspace(-half,half,37)); yy,zz=RQ*np.sin(th),RQ*np.cos(th)+DZ; E=[-hw,-90.,-80.,-25.,-17.,17.,25.,80.,90.,hw]; p.rect(SX-hw,YC-112,2*hw,224,ck.PAN)
    sg=lambda a,b,r,mat: (lambda y,z: p.put(up(grid(np.array([[[x,q,w] for q,w in zip(y,z)] for x in np.linspace(a,b,2)]))),SX,YC,mat))(r*np.sin(th),r*np.cos(th)+DZ)
    for a,b in zip(E[::2],E[1::2]):
        sg(a,b,RQ,None)
        for x,s in((a,-1),(b,1)): q=grid(np.array([[[x,y,z] for y,z in zip(yy,zz)],[[x,y,-8.] for y in yy]])); p.put(q if q.N[:,0].mean()*s>0 else q.flip(),SX,YC,'panel_plain' if abs(x)==hw else 'black_plastic')
    for a,b in zip(E[1::2],E[2::2]): sg(a,b,RQ-7.,'brush_seal')
    Y=lambda a: YC-RQ*S(a); tx=lambda x,a,t,h,al='c',**k: p.text(SX+x,Y(a),t,h,al=al,**k)
    # speed brake
    p.line([(SX-76,Y(33)),(SX-76,Y(-33))],LEG,.5)
    for t,v in(('DOWN',0.),('ARMED',.08),('FLIGHT\nDETENT',.55),('UP',1.)): a=np.interp(v,*zip(*SPB)); p.line([(SX-79,Y(a)),(SX-73,Y(a))],LEG,.7); tx(-71,a if v!=.08 else a-1.2,t,2.3,'l')
    tx(-53,14,'SPEED\nBRAKE',2.5)
    # flaps
    for i,t in enumerate(('UP','1','2','5','10','15','25','30','40')): p.line([(SX+72,Y(FLP[i])),(SX+79,Y(FLP[i]))],LEG,.7); tx(66,FLP[i],t,2.7 if i in(0,3,4,5,6,7,8) else 2.3)
    tx(41,0,'FLAP',2.6)
    for i in(1,5): p.poly([(SX+79,Y(FLP[i])-1.4),(SX+72,Y(FLP[i])-1.4),(SX+72,Y(FLP[i])+1.4),(SX+79,Y(FLP[i])+1.4)])
    tx(0,8,'T\nH\nR\nU\nS\nT',2.1); tx(0,-22,'IDLE',2.1); [p.line([(SX+s*12,Y(-27)),(SX+s*16,Y(-27))],LEG,.7) for s in(-1,1)]
    # stabiliser trim scales beside the wheels: units = degrees + 4, green take-off band
    U=lambda u: 32.-u*64./17.
    for s in(-1,1):
        for u in range(18): p.line([(SX+s*111,Y(U(u))),(SX+s*(105 if u%5==0 else 108),Y(U(u)))],LEG,.5)
        for u in(0,5,10,15): tx(s*101.5,U(u),str(u),2.)
        a,b=Y(U(2.4)),Y(U(6.2)); p.rect(SX+(s*111 if s<0 else s*111-2.2),a,2.2,b-a,0x2FA45A,.2,0,True); tx(s*101,38.,'APL\nNOSE\nDOWN',1.35); tx(s*101,-38.5,'APL\nNOSE\nUP',1.35)
        ix=f'TrimIndex_{"l" if s<0 else "r"}'; r=RQ+.4; p.put(up(Mesh([(s*110.8,-1.8,RQ+DZ+.9),(s*110.8,1.8,RQ+DZ+.9),(s*104.8,0,RQ+DZ+.9)],[(0,0,1)]*3,[(0,1,2) if s>0 else (0,2,1)],[(0,0)]*3)),SX,YC,'needle_white',ix); anim(ix,'rotate',p.u,p.P(SX,YC,DZ),'surf/stab',table=[[-4,-U(0)],[13,-U(17)]])
    return hw
def knob_loft(w,secs,n=6):
    """rounded lever knob: sections (z, half depth, y shift, width factor)"""
    q=[]
    for z,d,dy,k in secs: a=rr(w*k,2*d,min(d*.75,w*k*.45),n=n); q.append(np.c_[a[:,0],a[:,1]+dy,np.full(len(a),z)])
    m=sweep(np.array(q),None,smooth=40.); return m if m.volume()>0 else m.flip()
def stand():
    p=deck('stand',(STAND_X0,0,STAND_Z),88.,SW,SH,6.5,ts=1.35); hw=112.; p.mod(0,0,SW,SH,screws=0,holes=[(SX,YC,2*hw+2,221,2)]+[(SX+s*21,308,9,62,3) for s in(-1,1)]+[(SX-84,310,9,50,3)]); quadrant(p); [p.screw(SX+s*121,y,2.) for s in(-1,1) for y in(8,SH-7)]
    piv=lambda x: p.P(SX+x,YC,DZ); arm=lambda h,w=5.,d=14.: slab(w,d,10,h,2.,.5)
    # ---- thrust levers with reverse thrust levers, TO/GA and autothrottle buttons
    for n,x in((1,-21.),(2,21.)):
        s=-1 if n==1 else 1; nd=f'ThrustLever{n}'; A=lambda m,mat,node=nd,par=None: p.put(m,SX+x,YC,mat,node,parent=par); o=lambda m: m.xf(np.eye(3),(0,0,DZ)); r=RQ
        A(o(arm(r+40)),'metal_dark'); A(o(knob_loft(33.,[(r+30,7,0,.80),(r+33,11,0,.95),(r+40,14,0,1.),(r+52,16,-1,1.),(r+62,15,-3,1.),(r+68,12,-4,.97),(r+71,7,-5,.86)])),'lever_ivory')
        tg=f'Pb_Toga{n}'; A(o(turned([(0,0),(4.6,0),(4.6,4.4),(3.8,5.4),(0,5.6)],20).xf(rot((1,0,0),-90),(0,12.5,r+45))),'knob_dark',tg,nd); ctl(tg,'ap/cmd/b-toga','set','TO/GA button',value=1); anim(tg,'translate',p.v,None,'controls/press/'+tg,factor=.002)
        at=f'Pb_AtDisc{n}'; A(o(turned([(0,0),(5.2,0),(5.2,3.),(4.4,4.),(0,4.2)],22).xf(rot((0,1,0),90*s),(s*18.8,-2,r+46))),'red_plastic',at,nd); ctl(at,'ap/cmd/b-at-disc','set','Autothrottle disengage button',value=1); anim(at,'translate',-s*p.u,None,'controls/press/'+at,factor=.0015)
        rv=f'ReverserLever{n}'; q=np.array([0,36.,14.]); B=[beam((k*18.2,0,r+44),(k*18.2,*(q[1:]+[0,r+44])),2.2,9.) for k in(-1,1)]; A(o(join(B)),'metal_dark',rv,nd); A(o(join([cyl((-19.6,*(q[1:]+[0,r+44])),(19.6,*(q[1:]+[0,r+44])),6.6,n=18)])),'lever_ivory',rv,nd)
        anim(nd,'rotate',p.u,piv(x),f'controls/tla-{n}',table=[[a,-b] for a,b in TLA]); ctl(nd,f'controls/tla-{n}','drag',f'Thrust lever {n}',range=[0,1],detents=[0,1.]); anim(rv,'rotate',p.u,p.P(SX+x,YC,DZ+r+44),f'controls/tla-{n}',table=[[-1,112.],[-.06,48.],[0,0.]]); ctl(rv,f'controls/tla-{n}','drag',f'Reverse thrust lever {n}: pull up (only with the thrust lever at idle)',range=[-1,0],detents=[-1.,0])
        # start lever with the red fire light in its knob
        ns=f'StartLever{n}'; y=308.; p.put(slab(5.,8.,-30,22,1.6,.5),SX+x,y,'metal_dark',ns); p.put(knob_loft(26.,[(18,6,0,.7),(20,9,0,.95),(28,10,0,1.),(37,9,0,1.),(42,5.5,0,.9)]),SX+x,y,'lever_ivory',ns); L=LIT.cell('FUEL','FRED',15,6.); m=flat_rect(15,6,42.1); m.UV=L; nl=f'Lit_StartLever{n}'; p.put(slab(17,8,41.6,42.05,1.5,.1),SX+x,y,'black_plastic',ns); p.put(m,SX+x,y,'legend_lit',nl,parent=ns); anim(nl,'visible',prop=LT(f'fuel-ctl-fire-{n}'),min=.5,max=99); anim(ns,'rotate',p.u,p.P(SX+x,y,-34.),f'controls/engine-master-{n}',table=[[0,21.],[1,-21.]]); ctl(ns,f'controls/engine-master-{n}','toggle',f'Engine start lever {n}: IDLE / CUTOFF',labels=['CUTOFF','IDLE'],values=[0,1]); p.text(SX+s*21,346.,str(n),2.8)
    p.text(SX,283,'IDLE',2.2); p.text(SX,333,'CUTOFF',1.9)
    # ---- speed brake lever
    nd='SpeedbrakeLever'; x=-85.; o=lambda m: m.xf(np.eye(3),(0,0,DZ)); p.put(o(arm(RQ+34)),SX+x,YC,'metal_dark',nd); p.put(o(knob_loft(34.,[(RQ+30,5,0,.75),(RQ+33,8,0,.96),(RQ+42,9.5,0,1.),(RQ+52,8,0,.98),(RQ+56,5,0,.88)])),SX+x,YC,'lever_ivory',nd); anim(nd,'rotate',p.u,piv(x),'b/speedbrake-lever',table=[[v,-a] for v,a in SPB]); ctl(nd,'controls/speedbrake','drag','Speed brake lever: pull back to extend, right click = ARMED',range=[0,1],step=.1,detents=[0,.5,1.],alt='controls/spoilers-armed')
    # ---- flap lever: the knob has the shape of a wing section
    nd='FlapLever'; x=85.; f=np.array([(-17,0),(-12,3.6),(-3,5.4),(8,5.),(15,2.6),(17,0),(15,-2.),(4,-3.),(-8,-2.4)]); p.put(o(arm(RQ+34)),SX+x,YC,'metal_dark',nd); p.put(o(slab(10,18,RQ+18,RQ+30,3,1.)),SX+x,YC,'metal',nd); p.put(prism(rounded_poly(f*[1,1.5],2.,n=3,ne=2),-17,17,bev=1.6,smooth=45).xf(np.array([[0,0,1.],[-1,0,0],[0,1.,0]]),(0,0,DZ+RQ+44)),SX+x,YC,'lever_ivory',nd); anim(nd,'rotate',p.u,piv(x),'controls/flaps',table=[[float(i),-a] for i,a in enumerate(FLP)]); ctl(nd,'controls/flaps','drag','Flap lever: UP 1 2 5 10 15 25 30 40',range=[0,8],step=1)
    # ---- trim wheels
    Rw=136.; zw=40.-Rw
    for s,sx in((-1,'l'),(1,'r')):
        nd='TrimWheel_'+sx; x=SX+s*139.; w=turned([(Rw-20,-8.),(Rw-4,-12.),(Rw-1.,-10.4),(Rw,-7.),(Rw,7.),(Rw-1.,10.4),(Rw-4,12.),(Rw-20,8.),(Rw-20,-8.)],96).xf(XR,(0,0,zw)); p.put(w,x,YC,'soft_black',nd); p.put(turned([(0,-5),(22,-5),(26,-2.4),(Rw-18,-2.4),(Rw-18,2.4),(26,2.4),(22,5),(0,5)],48).xf(XR,(0,0,zw)),x,YC,'black_plastic',nd)
        for i in range(8):                                                   # white bars across the rim show the movement
            a=np.linspace(np.radians(45*i),np.radians(45*i+5.),4); prof=[(Rw-3.9,-12.15),(Rw-.8,-10.5),(Rw+.2,-7.),(Rw+.2,7.),(Rw-.8,10.5),(Rw-3.9,12.15)]; m=grid(np.array([[[z,r*np.sin(t),r*np.cos(t)+zw] for r,z in prof] for t in a])); c=np.array([0,0,zw]); d=((m.P-c)*[0,1,1]*m.N).sum(1).mean(); p.put(m if d>0 else m.flip(),x,YC,'white_paint',nd)
        c=np.array([s*12.,0,zw+Rw-34.]); p.put(join([cyl(c-[s*14.,0,0],c+[s*3.,0,0],5.,n=16),slab(9,54,-4,4,3.6,1.5).xf(rot((1,0,0),90),c+[s*4.5,0,-24.])]),x,YC,'knob_dark',nd)                 # folding handle
        anim(nd,'rotate',p.u,p.P(x,YC,zw),'b/trim-wheel',factor=250.); ctl(nd,'controls/pitch-trim','momentary','Stabiliser trim wheel: left button = nose up, right button = nose down',values=[1,-1])
    # ---- parking brake, horn cutout, stabiliser trim cutout
    nd='ParkBrakeLever'; x,y=SX-84.,310.; p.put(slab(4.6,8,-20,20,1.5,.5),x,y,'metal_dark',nd); p.put(knob_loft(24.,[(16,4,0,.75),(18,6.4,0,.96),(26,7.2,0,1.),(32,6,0,.96),(34,3.6,0,.85)]),x,y,'lever_ivory',nd); anim(nd,'rotate',p.u,p.P(x,y,-30.),'controls/parking-brake',table=[[0,-17.],[1,20.]]); ctl(nd,'controls/parking-brake','toggle','Parking brake lever',labels=['OFF','SET'],values=[0,1]); p.text(x,346,'PARKING BRAKE\nPULL',1.7); p.dial(SX-54,316,4.6,2.,1.8,glass=False); p.lamp(SX-54,316,9,9,'o','RED','controls/parking-brake',.5,2,'ParkBrake',.5)
    p.push(SX+58,278,13,10,None,'controls/horn-cutout','HornCutout','WARNING HORN CUTOUT: silences the gear warning horn',label='HORN\nCUTOUT',side='r',ls=1.7); p.text(SX+82,290.,'STAB TRIM',1.9)
    for x,t,pr,l in((66,'MAIN\nELECT','controls/stab-cutout','main electric trim'),(101,'AUTO\nPILOT','b/fc/stab-cut-ap','trim by the autopilot')): p.tog(SX+x,322,pr,'StabCut_'+t[:4],None,('NORMAL','CUTOUT'),(0,1),'STAB TRIM cutout: '+l,guard='black',closed=0,ts=1.55,sz=.74); p.text(SX+x,350.5,t,1.6)
    return p
# ------------------------------------------------------------------------------------------------ aft electronics panel
def fire(p,x0,y0,W=444.,H=108.):
    X=lambda x: x0+x; Y=lambda y: y0+y; p.mod(x0,y0,W,H,screws=3); q=[(-48,'A',-1),(0,'NORMAL',0),(48,'B',1)]
    for n,x in((1,28),(2,W-28)): p.sel(X(x),Y(40),q,f'b/x/ovht-det-{n}',f'OvhtDet{n}',f'OVHT DET {n}: loops A / both / B',d=14,ts=1.7,lr=10.6); p.text(X(x),Y(14),f'OVHT DET\n{n}',1.8)
    for x,y,t,c,k in((78,20,'WHEEL\nWELL','RED','wheel-well'),(78,34,'FAULT','AMBER','fire-fault'),(78,48,'APU DET\nINOP','AMBER','apu-det-inop'),(366,20,'APU BOTTLE\nDISCHARGE','AMBER','bottle-apu'),(366,34,'L BOTTLE\nDISCHARGE','AMBER','bottle-1'),(366,48,'R BOTTLE\nDISCHARGE','AMBER','bottle-2')): p.ann(X(x),Y(y),33,11,t,c,LT(k),'Fire_'+k)
    p.tog(X(52),Y(84),'b/fire-test','FireTest','TEST',('FAULT/\nINOP','','OVHT/\nFIRE'),(-1,0,1),'Fire test: left button = OVHT/FIRE, right button = FAULT/INOP',spring=True,ts=1.5,ls=1.8,sz=.66); p.push(X(98),Y(84),17,12,None,'b/bell-cutout','BellCutout','BELL CUTOUT: silences the fire bell',label='BELL CUTOUT',side='t'); p.tog(X(392),Y(84),'b/x/ext-test','ExtTest','EXT TEST',('1','','2'),(-1,0,1),'Extinguisher test 1 / 2: the three green lights show intact squibs',spring=True,ts=1.8,ls=1.8,sz=.66)
    for i,t in enumerate(('L','R','APU')): x=X(338+i*13.5); p.c.drawCircle(x,Y(84),4.4,p.paint(0x08090B)); p.lamp(x,Y(84),6,6,'o','GREEN','b/x/ext-test',.5,2,f'Squib_{t}',.5); p.lamp(x,Y(84),6,6,'o','GREEN','b/x/ext-test',-2,-.5,f'Squib_{t}n',.5); p.text(x,Y(92.5),t,1.7)
    for t,x,fp,ag,lp in(('1',148,'fire-eng-1','agent-eng-1-','fire-eng-1'),('APU',222,'fire-apu','agent-apu-','fire-apu'),('2',296,'fire-eng-2','agent-eng-2-','fire-eng-2')):
        cx,cy=X(x),Y(62); p.rect(cx-31,cy-22,62,44,0x14171A,4); p.rect(cx-31,cy-22,62,44,LEG,4,.5,True); p.text(cx,cy-29,t if t=='APU' else 'ENG '+t,2.6); p.text(cx-27,cy+28,'L' if t!='APU' else '',2.6); p.text(cx+27,cy+28,'R' if t!='APU' else '',2.6); p.text(cx,cy+28,'DISCH',1.9); nd='FireHandle_'+t; pr=O(fp)
        p.put(join([slab(9,9,-30,16,2,.5),turned([(0,0),(12,0),(12,2),(9,3),(0,3)],24)]),cx,cy,'metal_dark',nd); k=knob_loft(54.,[(12,6,0,.86),(14,9,0,.98),(22,10.6,0,1.),(32,10,0,1.),(37,7,0,.93)]); p.put(k,cx,cy,'handle_red',nd); m=flat_rect(26,9,37.2); m.UV=LIT.cell('FIRE' if t=='APU' else 'FIRE '+t,'FRED',26,9.); nl='Lit_'+nd; p.put(slab(28,11,36.6,37.1,2,.1),cx,cy,'handle_dark',nd); p.put(m,cx,cy,'legend_lit',nl,parent=nd); anim(nl,'visible',prop=LT(lp),min=.5,max=99)
        c=p.P(cx,cy); anim(nd,'translate',p.n,None,pr,factor=.026); anim(nd,'rotate',-p.n,c,{'sum':[[O(ag+'1'),-1.]]+([[O(ag+'2'),1.]] if t!='APU' else [])},table=[[-1,-40.],[0,0.],[1,40.]]); ctl(nd,pr,'toggle',f'Fire switch {t if t=="APU" else "engine "+t}: pull up / push back',labels=['IN','PULLED'],values=[0,1])
        for s,b in((-1,'1'),(1,'2')):                                       # the two ends of the handle turn it: bottle L or R
            if t=='APU' and s>0: continue
            e=f'{nd}_{"L" if s<0 else "R"}'; p.put(slab(9,15,14,33.5,4,2.,cx=s*24.5),cx,cy,'handle_red',e,parent=nd); p.put(slab(5,1.2,33.45,33.7,.4,0,cx=s*24.5),cx,cy,'white_paint',e); ctl(e,O(ag+b),'toggle',f'Fire switch {t}: turn to the {"left" if s<0 else "right"} = extinguisher bottle {b} (after pulling)',labels=['','DISCHARGED'],values=[0,1])
        if t!='APU': p.ann(cx,Y(15.5),36,10,f'ENG {t} OVERHEAT','AMBER',LT(f'eng-ovht-{t}'),f'EngOvht{t}')
def cargo(p,x0,y0,W=146.,H=82.):
    X=lambda x: x0+x; Y=lambda y: y0+y; p.mod(x0,y0,W,H); p.text(X(73),Y(6),'CARGO FIRE',2.2)
    for x,s in((24,'fwd'),(54,'aft')):
        p.sel(X(x),Y(29),[(-50,'A',-1),(0,'NORM',0),(50,'B',1)],f'b/x/cargo-det-{s}','CargoDet_'+s,f'CARGO FIRE detector select {s.upper()}',d=11,ts=1.5,lr=8.6); p.text(X(x),Y(41.5),s.upper(),1.8); nm=f'Pb_CargoArm_{s}'; k=O('smoke-'+s); cx,cy=X(x),Y(58); p.key(cx,cy,20,18,3.,node=nm,face=0x15171A,well=.8); p.lamp(cx,cy-4.4,18,7.6,s.upper(),'RED',LT(f'cargo-fire-{s}'),.5,99,f'CargoFire_{s}',3.06,nm); p.lamp(cx,cy+4.4,18,7.6,'ARMED','WHITE',k,.5,2,f'CargoArmed_{s}',3.06,nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,k,'toggle',f'CARGO FIRE ARM {s.upper()}: selects the hold and releases the extinguisher into it')
    p.text(X(39),Y(73),'ARM',1.8); p.text(X(39),Y(13.5),'DET SELECT',1.6); p.push(X(93),Y(58),18,16,'DISCH','b/x/cargo-disch','CargoDisch','CARGO FIRE DISCH (the bottle is released by the ARM button)',face=0x7E1A17); p.ann(X(124),Y(52),29,9.6,'DISCH','AMBER',LT('cargo-bottle')); p.ann(X(124),Y(64),29,9.6,'DETECTOR\nFAULT','AMBER',LT('cargo-det-fault')); p.push(X(108),Y(27),15,11,'TEST','b/test/cargo','CargoTest','CARGO FIRE TEST'); [p.lamp(X(125+i*9),Y(27),5,5,'o','GREEN','b/test/cargo',.5,2,f'CargoExt{i}',.4) or p.c.drawCircle(X(125+i*9),Y(27),3.6,p.paint(0x08090B)) for i in(0,1)]
def radio(p,x0,y0,scrn,title,base,test,inner,W=146.,H=66.):
    """VHF panel: active and standby window, transfer button, concentric tuning knobs"""
    X=lambda x: x0+x; Y=lambda y: y0+y; hs=[(X(34),Y(19),46,23),(X(112),Y(19),46,23)]; p.mod(x0,y0,W,H,holes=hs); [p.win(*h,scrn,(768,192),(i*.5,0,i*.5+.5,1)) for i,h in enumerate(hs)]; p.text(X(34),Y(36),'ACTIVE',1.8); p.text(X(112),Y(36),'STANDBY',1.8); com=base.startswith('b/com/'); tn='' if com else 'tune-'
    nm=p.push(X(73),Y(19),16,11,None,base+'xfr','Xfr_'+scrn,title+': exchange active and standby frequency',act='push' if com else 'inc'); p.text(X(73),Y(8),'TFR',1.9); [(p.line([(X(69),Y(19+k)),(X(77),Y(19+k))],WHT,.6),p.poly([(X(73+s*5.6),Y(19+k)),(X(73+s*2.6),Y(17.4+k)),(X(73+s*2.6),Y(20.6+k))])) for s,k in((1,-1.8),(-1,1.8))]
    p.turn(X(112),Y(51),base+tn+'mhz','Mhz_'+scrn,title+': standby frequency, MHz (outer knob)',1,None,d=21,h=7,style='bring',fac=15.); p.turn(X(112),Y(51),base+tn+'khz','Khz_'+scrn,title+f': standby frequency, {inner} (inner knob)',1,None,d=12.5,h=15,fac=15.); p.text(X(32),Y(49),title,2.2); p.push(X(73),Y(51),14,10,'TEST',test,'Test_'+scrn,title+' TEST',act='push' if test.startswith('b/nav') else 'momentary')
def acp(p,x0,y0,n,live=True):
    """audio selector panel: transmitter buttons over receiver knobs"""
    W,H=147.,86.; p.mod(x0,y0,W,H); q=f'controls/rmp{n}-' if live else 'b/x/obs-'; X=lambda x: x0+x; Y=lambda y: y0+y; p.text(X(73),Y(4.6),'MIC SELECTOR',1.7)
    for i,(t,k) in enumerate((('1\nVHF','lsk1'),('2\nVHF','lsk2'),('3\nVHF','lsk3'),('1\nHF','tx-hf1'),('2\nHF','tx-hf2'),('FLT','tx-int'),('SVC','tx-cab'),('PA','tx-pa'))):
        v=k[:3]=='lsk' and live; p.push(X(16+i*16.4),Y(15),14.4,12,t,q+k,f'Acp{n}_{k}',f'Audio panel {n}: transmit on {t.replace(chr(10)," ")}',act='inc' if v else 'toggle',lit=(t,'GREEN',f'com/rmp{n}/sel' if v else q+k,i-.5 if v else .5),ts=1.7)
        if v: anims[[j for j,a in enumerate(anims) if a['type']=='visible'][-1]]['max']=i+.5
    p.text(X(73),Y(26),'RECEIVER',1.7)
    for i,(t,k) in enumerate((('1-VHF-2','vhf1'),('VHF 2','vhf2'),('3-VHF','vhf3'),('HF 1','hf1'),('HF 2','hf2'),('FLT','int'),('SVC','cab'),('PA','pa'),('1-NAV','vor1'),('2-NAV','vor2'),('1-ADF','adf1'),('2-ADF','adf2'),('MKR','mkr'),('SPKR','ils'))):
        t={'1-VHF-2':'VHF 1','3-VHF':'VHF 3','1-NAV':'NAV 1','2-NAV':'NAV 2','1-ADF':'ADF 1','2-ADF':'ADF 2'}.get(t,t); x,y=X(16+(i%8)*16.4),Y(37.5 if i<8 else 57.); nm=f'Acp{n}_Vol_{k}'; p.c.drawCircle(x,y,6.3,p.paint(0x1B1F23)); p.knob(x,y,9.4,'bround',nm,h=9); p.text(x,y+8.6,t,1.35); anim(nm,'rotate',-p.n,p.P(x,y),q+'vol-'+k,table=[[0,-135.],[1,135.]]); anim(nm,'translate',p.n,None,q+'rx-'+k,factor=.002); ctl(nm,q+'vol-'+k,'drag',f'Audio panel {n} {t}: press = listen on / off, scroll = volume',range=[0,1],step=.05,push=q+'rx-'+k); p.lamp(x,y-7.,3.6,1.3,'|','GREEN',q+'rx-'+k,.5,2,f'Rx{n}_{k}',.3)
    p.tog(X(20),Y(76),q+'int-rad',f'Acp{n}_RtIc',None,('R/T','','I/C'),(1,0,-1),f'Audio panel {n}: R/T - I/C push to talk',sz=.42,ts=1.4,spring=True); p.tog(X(50),Y(76),f'b/x/acp-mask-{n}',f'Acp{n}_Mask',None,('MASK','BOOM'),(1,0),f'Audio panel {n}: microphone of the oxygen mask / boom',sz=.42,ts=1.4); p.sel(X(121),Y(56.5),[(-55,'V',1),(0,'B',0),(55,'R',2)],q+'voice',f'Acp{n}_Filter',f'Audio panel {n}: filter V (voice) / B (both) / R (range)',d=9,ts=1.5,lr=7.6,h=9.); p.tog(X(121),Y(76),f'b/x/acp-alt-{n}',f'Acp{n}_Alt',None,('ALT','NORM'),(1,0),f'Audio panel {n}: ALT / NORM',sz=.42,ts=1.4)
def transponder(p,x0,y0,W=146.,H=68.):
    X=lambda x: x0+x; Y=lambda y: y0+y; h=(X(73),Y(17),48,16); p.mod(x0,y0,W,H,holes=[h]); p.win(*h,'XPDR',(384,128)); p.sel(X(19),Y(24),[(-42,'1',1),(42,'2',2)],'controls/xpdr-sys','XpdrSys','Transponder 1 / 2',d=12,ts=1.9,lr=9.6); p.text(X(19),Y(8.5),'ATC',1.8)
    p.sel(X(122),Y(29),[(-75,'STBY',0),(-25,'ALT\nOFF',1),(25,'TA',2),(75,'TA/RA',3)],'controls/tcas-mode','Tcas','Transponder / TCAS: STBY / ALT RPTG OFF / TA ONLY / TA/RA',d=13,ts=1.35,lr=9.8)
    for x,a,b in((46,1,2),(92,3,4)): p.turn(X(x),Y(50),f'b/xpdr/d{a}',f'XpdrD{a}',f'Transponder code, digit {a} (outer knob)',1,[0,7],d=19,h=7,style='bring',fac=45.); p.turn(X(x),Y(50),f'b/xpdr/d{b}',f'XpdrD{b}',f'Transponder code, digit {b} (inner knob)',1,[0,7],d=11.5,h=15,fac=45.)
    p.push(X(69),Y(50),13,10,'IDENT','controls/surv-ident','Ident','IDENT',act='toggle',ts=1.9); p.ann(X(19),Y(52),22,9,'ATC FAIL','AMBER',LT('atc-fail'),'AtcFail')
def trims(p,x0,y0,W=146.,H=118.):
    X=lambda x: x0+x; Y=lambda y: y0+y; p.mod(x0,y0,W,H,screws=3); cx=X(73); p.text(cx,Y(8),'AILERON',2.2); y=Y(28); nd='Sw_AileronTrim'
    p.rect(cx-20,y-7,40,14,0x101316,3); p.put(join([slab(6,14,-8,13,2,.5,cx=k*8) for k in(-1,1)]),cx,y,'metal_dark',nd); p.put(join([knob_loft(12.,[(9,6,0,.8),(11,8,0,1.),(17,8,0,1.),(20,5.5,0,.85)]).xf(np.eye(3),(k*8,0,0)) for k in(-1,1)]),cx,y,'switch_white',nd); anim(nd,'rotate',p.v,p.P(cx,y,-8.),'controls/aileron-trim',table=[[-1,-24.],[1,24.]]); ctl(nd,'controls/aileron-trim','drag','AILERON trim: scroll up = right wing down',range=[-1,1],step=.05); p.text(cx-36,y,'LEFT WING\nDOWN',1.8); p.text(cx+36,y,'RIGHT WING\nDOWN',1.8); [p.poly([(cx+k*21,y-3),(cx+k*21,y+3),(cx+k*24.5,y)]) for k in(-1,1)]
    y=Y(88); p.text(cx,Y(110),'RUDDER',2.2); p.c.drawCircle(cx,y,19,p.paint(0x1B1F23)); p.knob(cx,y,31,'bround','Knob_RudTrim',h=17); anim('Knob_RudTrim','rotate',-p.n,p.P(cx,y),'controls/rudder-trim-deg',factor=18.); ctl('Knob_RudTrim','controls/rudder-trim-deg','drag','RUDDER trim: scroll up = nose right',range=[-16,16],step=.2,pull=None); p.text(cx-36,y,'NOSE\nLEFT',1.9); p.text(cx+36,y,'NOSE\nRIGHT',1.9)
    y=Y(53); p.rect(cx-50,y-8,100,16,0x0B0C0E,2); [p.line([(cx+v*2.8,y-6),(cx+v*2.8,y-(1 if v%5==0 else 3))],WHT,.5) for v in range(-15,16)]; [p.text(cx+v*2.8,y+2.4,str(abs(v)),1.8,WHT) for v in range(-15,16,5)]; p.put(prism(rr(104,20,2.5),0,2.2,bev=.6,holes=[rr(98,14,1.)]),cx,y,'black_plastic'); p.put(prism([(-1.5,-5.6),(1.5,-5.6),(0,-.8)],.6,1.),cx,y,'needle_amber','Needle_RudTrim'); anim('Needle_RudTrim','translate',p.u,None,'controls/rudder-trim-deg',table=[[-16,-.0448],[16,.0448]])
def aft():
    p=BP('pedestal',PED_O+np.array([0,-PED_W/2000,0]),(0,1,0),(S(PED_TILT),0,-C(PED_TILT)),PED_W,PED_H,6.); A,B,D=4.,153.,302.; fire(p,4,3)
    radio(p,A,113,'RAD_1','VHF COMM 1','b/com/1/','b/x/comm-test-1','kHz'); radio(p,D,113,'RAD_2','VHF COMM 2','b/com/2/','b/x/comm-test-2','kHz'); radio(p,A,181,'RAD_3','VHF NAV 1','b/nav/l/','b/nav/l/test','kHz'); radio(p,D,181,'RAD_4','VHF NAV 2','b/nav/r/','b/nav/r/test','kHz'); acp(p,A,249,1); acp(p,D-.5,249,2)
    cargo(p,B,113); transponder(p,B,197); y=267.; p.mod(B,y,146,38,screws=2); p.dim(B+38,y+21,'controls/light-flood-ped','PedFlood','FLOOD',tip='FLOOD: light over the pedestal',d=13); p.dim(B+108,y+21,'controls/light-panel','PedPanel','PANEL',tip='PANEL: lettering of main panel and pedestal',d=13); trims(p,B,307)
    # weather radar
    X=lambda x: A+x; y=337.; p.mod(A,y,146,70); p.text(X(73),y+6,'WEATHER RADAR',2.); p.sel(X(30),y+34,[(-60,'WX',0),(0,'WX+T',1),(60,'MAP',2)],'controls/wxr-mode','WxrMode','Weather radar mode: WX / WX and turbulence / MAP',d=14,ts=1.7,lr=11.); p.text(X(30),y+15,'MODE',1.7); p.dim(X(76),y+34,'controls/wxr-gain','WxrGain','GAIN',rng=(-1,1),lo='MIN',hi='MAX',tip='Weather radar gain (middle = automatic)',d=13); p.dim(X(119),y+34,'controls/wxr-tilt','WxrTilt','TILT',rng=(-1,1),lo='-15',hi='+15',tip='Weather radar antenna tilt',d=13); p.push(X(53),y+59,18,10,'AUTO','controls/surv-wxr-auto','WxrAuto','Automatic tilt / manual tilt',act='toggle'); p.push(X(97),y+59,18,10,'PWS','controls/wxr-pws-off','WxrPws','Predictive windshear warning ON / OFF',act='toggle')
    # SELCAL
    y=409.; p.mod(A,y,146,50); p.text(X(73),y+6,'SELCAL',2.); [p.push(X(17+i*28),y+29,20,15,t,f'b/x/selcal-{i+1}',f'Selcal{i+1}',f'SELCAL {t.replace(chr(10)," ")}: reset',lit=None,ts=2.) for i,t in enumerate(('VHF\n1','VHF\n2','VHF\n3','HF\n1','HF\n2'))]
    # flight deck door, stabiliser trim override
    X=lambda x: D+x; y=337.; p.mod(D,y,146,70); p.text(X(44),y+6,'FLT DK DOOR',2.); p.sel(X(44),y+38,[(-60,'UNLKD',1),(0,'AUTO',0),(60,'DENY',-1)],'controls/cockpit-door','FltDkDoor','FLT DK DOOR: UNLKD / AUTO / DENY',d=17,ts=1.8,lr=13.); p.ann(X(24),y+59,32,10,'LOCK FAIL','AMBER',LT('door-lock-fail'),'LockFail'); p.ann(X(62),y+59,32,10,'AUTO UNLK','AMBER',LT('door-auto-unlk'),'AutoUnlk'); p.line([(X(88),y+4),(X(88),y+66)],LEG,.4); p.text(X(116),y+6,'STAB TRIM',1.9); p.tog(X(116),y+38,'b/x/stab-trim-ovrd','StabOvrd',None,('OVERRIDE','NORMAL'),(1,0),'STAB TRIM: OVERRIDE / NORMAL',guard='red',closed=0,sz=.85,ts=1.7)
    y=409.; p.mod(D,y,146,50); p.text(X(73),y+6,'HF RADIO',2.) ; p.sel(X(28),y+30,[(-52,'OFF',0),(0,'USB',1),(52,'AM',2)],'b/x/hf-mode','HfMode','HF radio: OFF / USB / AM',d=13,ts=1.7,lr=10.4); p.dim(X(73),y+31,'b/x/hf-sens','HfSens',None,tip='HF radio sensitivity',lo='RF',hi='SENS',d=13); p.push(X(116),y+30,18,11,'TUNE','b/x/hf-tune','HfTune','HF radio TUNE')
    # rear end: printer in the middle, plain plates with cup holders at the sides
    y=461.; p.mod(A,y,146,96); p.mod(D,y,146,96); p.mod(B,427,146,130,screws=3); cx=B+73; p.put(prism(rr(126,104,4),0,5.,bev=1.4,holes=[rr(112,9,2,0,30)]),cx,496,'black_plastic'); p.put(slab(112,9,-6,-5,1,0),cx,466,'black_gloss'); p.put(slab(104,20,3.,3.4,1,0).xf(rot((1,0,0),-24),(0,30,2)),cx,466+30,'paper'); p.push(cx-34,535,15,9,'SLEW','b/x/printer-slew','PrinterSlew','Printer: paper feed',z=8.); p.push(cx-12,535,15,9,'CUT','b/x/printer-cut','PrinterCut','Printer: CUT',z=8.); p.push(cx+10,535,15,9,'TEST','b/x/printer-test','PrinterTest','Printer: TEST',z=8.)
    for x in(A+73,D+73): p.put(turned([(37,-6),(46,-6),(46,1.5),(44,3),(39,3),(37.5,1.5),(37,-6)],40),x,y+48,'black_plastic'); p.put(turned([(0,.2),(37,.2),(37,.4),(0,.4)],32),x,y+48,'black_plastic')
    return p
def build(): stand(); aft()
