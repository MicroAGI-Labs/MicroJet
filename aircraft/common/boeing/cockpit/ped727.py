"""727-200 control stand (three thrust, reverse and start levers, speed brake, flap lever, trim wheels) and aft electronics panel (autopilot panel, radios, audio, transponder, trims)."""
from lay727 import *
import ped737 as P7; use(P7)
from gauges import chole,counter
from ped737 import knob_loft,radio,acp,transponder,trims
from main727 import modekeys,modebtn,wheel
SW,SH=STAND_W,(STAND_X1-STAND_X0)*1000.; SX=SW/2; YC=150.; RQ=150.; DZ=48.-RQ                       # stand: centre line, axis of the levers (y from the front edge, z), radius of the quadrant
TLA,SPB=P7.TLA,P7.SPB
FLN=('UP','2','5','15','20','25','30','40'); FLP=[33.,25.,16.,5.,-5.,-15.,-24.,-34.]             # flap lever: names and angles of the eight notches
XL=(-35.,0.,35.)                                                             # thrust and start levers
def quadrant(p):
    """curved deck between the slots of the levers; its art lies in the panel picture (seen from above)"""
    hw=112.; half=float(np.degrees(np.arccos(-DZ/RQ)))-1.; th=np.radians(np.linspace(-half,half,37)); yy,zz=RQ*np.sin(th),RQ*np.cos(th)+DZ; E=[-hw,-90.,-80.]+[x+k*4. for x in XL for k in(-1,1)]+[80.,90.,hw]; p.rect(SX-hw,YC-112,2*hw,224,ck.PAN)
    sg=lambda a,b,r,mat: (lambda y,z: p.put(up(grid(np.array([[[x,q,w] for q,w in zip(y,z)] for x in np.linspace(a,b,2)]))),SX,YC,mat))(r*np.sin(th),r*np.cos(th)+DZ)
    for a,b in zip(E[::2],E[1::2]):
        sg(a,b,RQ,None)
        for x,s in((a,-1),(b,1)): q=grid(np.array([[[x,y,z] for y,z in zip(yy,zz)],[[x,y,-8.] for y in yy]])); p.put(q if q.N[:,0].mean()*s>0 else q.flip(),SX,YC,'panel_plain' if abs(x)==hw else 'black_plastic')
    for a,b in zip(E[1::2],E[2::2]): sg(a,b,RQ-7.,'brush_seal')
    Y=lambda a: YC-RQ*S(a); tx=lambda x,a,t,h,al='c',**k: p.text(SX+x,Y(a),t,h,al=al,**k); p.line([(SX-76,Y(33)),(SX-76,Y(-33))],LEG,.5)
    for t,v in(('DOWN',0.),('ARMED',.08),('FLIGHT\nDETENT',.55),('UP',1.)): a=np.interp(v,*zip(*SPB)); p.line([(SX-79,Y(a)),(SX-73,Y(a))],LEG,.7); tx(-71,a if v!=.08 else a-1.2,t,2.,'l')
    tx(-57,14,'SPEED\nBRAKE',2.1); tx(57,14,'FLAP',2.4)
    for i,t in enumerate(FLN): p.line([(SX+72,Y(FLP[i])),(SX+79,Y(FLP[i]))],LEG,.7); tx(66,FLP[i],t,2.5)
    for x in(-17.5,17.5): tx(x,10,'T\nH\nR\nU\nS\nT',1.9); tx(x,-22,'IDLE',2.)
    U=lambda u: 32.-u*64./17.
    for s in(-1,1):                                                          # stabiliser trim scales: units = degrees + 4, green take-off band 2 to 8.5
        for u in range(18): p.line([(SX+s*111,Y(U(u))),(SX+s*(105 if u%5==0 else 108),Y(U(u)))],LEG,.5)
        for u in(0,5,10,15): tx(s*101.5,U(u),str(u),2.)
        a,b=Y(U(2.)),Y(U(8.5)); p.rect(SX+(s*111 if s<0 else s*111-2.2),a,2.2,b-a,0x2FA45A,.2,0,True); tx(s*101,38.,'APL\nNOSE\nDOWN',1.35); tx(s*101,-38.5,'APL\nNOSE\nUP',1.35)
        ix=f'TrimIndex_{"l" if s<0 else "r"}'; p.put(up(Mesh([(s*110.8,-1.8,RQ+DZ+.9),(s*110.8,1.8,RQ+DZ+.9),(s*104.8,0,RQ+DZ+.9)],[(0,0,1)]*3,[(0,1,2) if s>0 else (0,2,1)],[(0,0)]*3)),SX,YC,'needle_white',ix); anim(ix,'rotate',p.u,p.P(SX,YC,DZ),'surf/stab',table=[[-4,-U(0)],[13,-U(17)]])
    return hw
def tee(p,x,y,prop,node,t,tip,act='momentary',mat='lever_black',**k):
    """small T handle to pull (horn cutout, stabiliser brake release)"""
    p.put(turned([(3.,0),(8.,0),(8.,2.),(6.,3.),(3.,3.)],22),x,y,'metal_dark'); p.put(turned([(0,-12),(2.4,-12),(2.4,8),(0,8)],12),x,y,'metal',node); p.put(slab(22,9.,8,15,3.6,1.6),x,y,mat,node); anim(node,'translate',p.n,None,'controls/press/'+node if act=='momentary' else prop,factor=.010); ctl(node,prop,act,tip,**k); p.text(x,y-13.5,t,1.6)
def stand():
    p=deck('stand',(STAND_X0,0,STAND_Z),88.,SW,SH,6.5,ts=1.35); hw=112.; p.mod(0,0,SW,SH,screws=0,holes=[(SX,YC,2*hw+2,221,2)]+[(SX+x,308,9,62,3) for x in XL]+[(SX-84,310,9,50,3)]); quadrant(p); [p.screw(SX+s*121,y,2.) for s in(-1,1) for y in(8,SH-7)]
    piv=lambda x: p.P(SX+x,YC,DZ); arm=lambda h,w=5.,d=14.: slab(w,d,10,h,2.,.5); o=lambda m: m.xf(np.eye(3),(0,0,DZ)); r=RQ
    for n,x in enumerate(XL,1):
        nd=f'ThrustLever{n}'; A=lambda m,mat,node=nd,par=None: p.put(o(m),SX+x,YC,mat,node,parent=par); A(arm(r+40),'metal_dark'); A(knob_loft(28.4,[(r+30,7,0,.80),(r+33,11,0,.95),(r+40,14,0,1.),(r+52,16,-1,1.),(r+62,15,-3,1.),(r+68,12,-4,.97),(r+71,7,-5,.86)]),'lever_black'); A(slab(9,.9,r+70.,r+71.4,.3,0,cy=5),'white_paint'); m=flat_rect(9,9,r+71.3); m.P[:,1]-=5.; m.UV=LIT.cell(str(n),'PRINTW',9,9); A(m,'legend_print')
        if n!=2: tg=f'Pb_Toga{n}'; A(turned([(0,0),(4.4,0),(4.4,4.4),(3.6,5.4),(0,5.6)],20).xf(rot((1,0,0),-90),(0,12.5,r+45)),'red_plastic',tg,nd); ctl(tg,'ap/cmd/b-toga','set','GO AROUND button',value=1); anim(tg,'translate',p.v,None,'controls/press/'+tg,factor=.002)
        rv=f'ReverserLever{n}'; q=np.array([0,36.,14.]); A(join([beam((k*15.6,0,r+44),(k*15.6,*(q[1:]+[0,r+44])),2.,9.) for k in(-1,1)]),'metal_dark',rv,nd); A(cyl((-16.6,*(q[1:]+[0,r+44])),(16.6,*(q[1:]+[0,r+44])),6.4,n=18),'lever_black',rv,nd)
        anim(nd,'rotate',p.u,piv(x),f'controls/tla-{n}',table=[[a,-b] for a,b in TLA]); ctl(nd,f'controls/tla-{n}','drag',f'Thrust lever {n}',range=[0,1],detents=[0,1.]); anim(rv,'rotate',p.u,p.P(SX+x,YC,DZ+r+44),f'controls/tla-{n}',table=[[-1,112.],[-.06,48.],[0,0.]]); ctl(rv,f'controls/tla-{n}','drag',f'Reverse thrust lever {n}: pull up (only with the thrust lever at idle)',range=[-1,0],detents=[-1.,0])
        ns=f'StartLever{n}'; y=308.; p.put(slab(5.,8.,-30,22,1.6,.5),SX+x,y,'metal_dark',ns); p.put(knob_loft(24.,[(18,6,0,.7),(20,9,0,.95),(28,10,0,1.),(37,9,0,1.),(42,5.5,0,.9)]),SX+x,y,'lever_ivory',ns); m=flat_rect(8,7,42.1); m.UV=LIT.cell(str(n),'PRINTP',8,7); p.put(m,SX+x,y,'legend_print',ns); anim(ns,'rotate',p.u,p.P(SX+x,y,-34.),f'controls/engine-master-{n}',table=[[0,21.],[1,-21.]]); ctl(ns,f'controls/engine-master-{n}','toggle',f'Start lever engine {n}: IDLE / CUTOFF',labels=['CUTOFF','IDLE'],values=[0,1]); p.text(SX+x,346.,str(n),2.6)
    for x in(-17.5,17.5): p.text(SX+x,283,'IDLE',2.); p.text(SX+x,333,'CUTOFF',1.6)
    nd='SpeedbrakeLever'; x=-85.; p.put(o(arm(RQ+34)),SX+x,YC,'metal_dark',nd); p.put(o(knob_loft(34.,[(RQ+30,5,0,.75),(RQ+33,8,0,.96),(RQ+42,9.5,0,1.),(RQ+52,8,0,.98),(RQ+56,5,0,.88)])),SX+x,YC,'lever_ivory',nd); anim(nd,'rotate',p.u,piv(x),'b/speedbrake-lever',table=[[v,-a] for v,a in SPB]); ctl(nd,'controls/speedbrake','drag','Speed brake lever: pull back to extend, right click = ARMED',range=[0,1],step=.1,detents=[0,.5,1.],alt='controls/spoilers-armed')
    nd='FlapLever'; x=85.; f=np.array([(-17,0),(-12,3.6),(-3,5.4),(8,5.),(15,2.6),(17,0),(15,-2.),(4,-3.),(-8,-2.4)]); p.put(o(arm(RQ+34)),SX+x,YC,'metal_dark',nd); p.put(o(slab(10,18,RQ+18,RQ+30,3,1.)),SX+x,YC,'metal',nd); p.put(prism(rounded_poly(f*[1,1.5],2.,n=3,ne=2),-17,17,bev=1.6,smooth=45).xf(np.array([[0,0,1.],[-1,0,0],[0,1.,0]]),(0,0,DZ+RQ+44)),SX+x,YC,'lever_ivory',nd); anim(nd,'rotate',p.u,piv(x),'controls/flaps',table=[[float(i),-a] for i,a in enumerate(FLP)]); ctl(nd,'controls/flaps','drag','Flap lever: UP 2 5 15 20 25 30 40',range=[0,7],step=1)
    P7_wheels(p)
    nd='ParkBrakeLever'; x,y=SX-84.,310.; p.put(slab(4.6,8,-20,20,1.5,.5),x,y,'metal_dark',nd); p.put(knob_loft(24.,[(16,4,0,.75),(18,6.4,0,.96),(26,7.2,0,1.),(32,6,0,.96),(34,3.6,0,.85)]),x,y,'lever_ivory',nd); anim(nd,'rotate',p.u,p.P(x,y,-30.),'controls/parking-brake',table=[[0,-17.],[1,20.]]); ctl(nd,'controls/parking-brake','toggle','Parking brake lever',labels=['OFF','SET'],values=[0,1]); p.text(x,346,'PARKING BRAKE\nPULL',1.6); p.ann(SX-84,272,24,10,'PARK\nBRAKE','RED',lt('controls/parking-brake'),'ParkBrakeLt')
    p.text(SX+84,265.,'CRUISE TRIM',1.6); p.text(SX+84,298.,'STAB TRIM',1.7)
    for i,x in enumerate((72,96)): p.tog(SX+x,280,'controls/pitch-trim',f'CruiseTrim{i}',None,('DN','','UP') if i else ('','',''),(-1,0,1),'CRUISE TRIM switches: left button = nose up, right button = nose down',spring=True,sz=.42,ts=1.3,labels=['NOSE UP','NOSE DOWN'])
    p.ann(SX+53,268,16,9,'STAB\nTRIM','AMBER','fbw/trim-rate','StabTrimMove',mn=.02); anims[-1].update(max=99); p.lamp(SX+53,268,15.6,8.6,'STAB\nTRIM','AMBER','fbw/trim-rate',-99,-.02,'StabTrimMoveN',1.16)
    for x,t,pr,l in((69,'MAIN\nELEC','controls/stab-cutout','main electric trim'),(101,'A/P\nCRUISE','b/fc/stab-cut-ap','trim by the autopilot and cruise trim')): p.tog(SX+x,328,pr,'StabCut_'+t[:4].strip().replace('/',''),None,('NORMAL','CUTOUT'),(0,1),'STAB TRIM cutout: '+l,guard='black',closed=0,ts=1.4,sz=.66); p.text(SX+x,353.,t,1.4)
    return p
def P7_wheels(p):
    """stabiliser trim wheels at both sides, as on the 737"""
    Rw=136.; zw=40.-Rw
    for s,sx in((-1,'l'),(1,'r')):
        nd='TrimWheel_'+sx; x=SX+s*139.; w=turned([(Rw-20,-8.),(Rw-4,-12.),(Rw-1.,-10.4),(Rw,-7.),(Rw,7.),(Rw-1.,10.4),(Rw-4,12.),(Rw-20,8.),(Rw-20,-8.)],96).xf(XR,(0,0,zw)); p.put(w,x,YC,'soft_black',nd); p.put(turned([(0,-5),(22,-5),(26,-2.4),(Rw-18,-2.4),(Rw-18,2.4),(26,2.4),(22,5),(0,5)],48).xf(XR,(0,0,zw)),x,YC,'black_plastic',nd)
        for i in range(8):
            a=np.linspace(np.radians(45*i),np.radians(45*i+5.),4); prof=[(Rw-3.9,-12.15),(Rw-.8,-10.5),(Rw+.2,-7.),(Rw+.2,7.),(Rw-.8,10.5),(Rw-3.9,12.15)]; m=grid(np.array([[[z,r*np.sin(t),r*np.cos(t)+zw] for r,z in prof] for t in a])); c=np.array([0,0,zw]); d=((m.P-c)*[0,1,1]*m.N).sum(1).mean(); p.put(m if d>0 else m.flip(),x,YC,'white_paint',nd)
        c=np.array([s*12.,0,zw+Rw-34.]); p.put(join([cyl(c-[s*14.,0,0],c+[s*3.,0,0],5.,n=16),slab(9,54,-4,4,3.6,1.5).xf(rot((1,0,0),90),c+[s*4.5,0,-24.])]),x,YC,'knob_dark',nd)
        anim(nd,'rotate',p.u,p.P(x,YC,zw),'b/trim-wheel',factor=250.); ctl(nd,'controls/pitch-trim','momentary','Stabiliser trim wheel: left button = nose up, right button = nose down',values=[1,-1])
# ------------------------------------------------------------------------------------------------ aft electronics panel
def autopilot(p,x0,y0,W=444.,H=106.):
    """autopilot panel: engage levers, mode selector, turn knob, pitch wheel"""
    X=lambda x: x0+x; Y=lambda y: y0+y; p.mod(x0,y0,W,H,screws=3); p.text(X(W/2),Y(7),'AUTOPILOT',2.6)
    for i,(t,x) in enumerate((('AILERONS',36),('ELEVATORS',92))):
        nd='ApLever_'+t.lower(); p.rect(X(x)-6,Y(56)-20,12,40,0x0A0B0D,2.); p.put(prism(rr(15,46,3),0,1.6,bev=.5,holes=[rr(9,37,1.6)]),X(x),Y(56),'metal_dark'); p.put(slab(6.,6.,-20,16,2,.5),X(x),Y(56),'metal_dark',nd); p.put(knob_loft(24.,[(13,4,0,.8),(15,7,0,.97),(22,8.,0,1.),(28,7,0,.97),(31,4,0,.85)]),X(x),Y(56),'lever_ivory',nd); anim(nd,'rotate',p.u,p.P(X(x),Y(56),-24.),'ap/ap1',table=[[0,17.],[1,-17.]]); ctl(nd,'ap/cmd/b-cmd-a','set',f'Autopilot {t}: left button = ENGAGE, right button = disengage (both levers move together)',value=1,alt='ap/cmd/b-ap-disc'); p.text(X(x),Y(24),t+'\nENGAGE',1.9); p.text(X(x),Y(84),'OFF',1.9)
    p.ann(X(64),Y(96),34,10,'ENGAGED','GREEN',lt('ap/ap1'),'ApEngaged')
    Q=[(-108,'TURN KNOB','hdghold','holds the heading, the turn knob changes it'),(-60,'HDG SEL','hdgsel','turns to the heading bug'),(0,'AUX NAV','lnav','follows the route of the navigation computer'),(60,'VOR LOC','vorloc','captures the VOR radial or localiser'),(108,'AUTO G/S','app','captures localiser and glide slope')]
    modekeys(p,X(190),Y(58),'ApMode',Q,24.,27.,29.,'Autopilot mode selector',[[0,-140.],[1,-108.],[2,0.],[3,60.],[4,108.]]); anims[[i for i,a in enumerate(anims) if a['node']=='Knob_ApMode'][-1]].update(prop={'sum':[['ap/b/hdghold',1.],['ap/b/hdgsel',2.],['ap/b/lnav',3.],['ap/b/vorloc',4.],['ap/b/app',5.]]},table=[[0,-140.],[1,-108.],[2,-60.],[3,0.],[4,60.],[5,108.]])
    x,y=X(300),Y(58); p.c.drawCircle(x,y,21,p.paint(0x1B1F23)); nd='Knob_ApTurn'; p.put(join([turned([(0,.2),(17,.2),(17,3),(14,5),(0,5)],36),prism(rounded_poly([(-15,-4.6),(15,-4.6),(15,4.6),(4,6.6),(0,11),(-4,6.6),(-15,4.6)],[2.6,2.6,2.6,1,1.4,1,2.6],n=4,ne=1),5,17,bev=1.4)]),x,y,'knob_dark',nd); p.put(slab(1.,7.,16.98,17.05,.2,0,cy=6),x,y,'white_paint',nd); anim(nd,'rotate',-p.n,p.P(x,y),'att/roll-deg',table=[[-30,-45.],[30,45.]]); ctl(nd,'ap/target-hdg-deg','drag','TURN knob: scroll to turn left or right (moves the heading bug)',step=1,range=[0,359]); [p.poly([(x+k*24,y-14),(x+k*24,y-7),(x+k*28.5,y-10.5)]) for k in(-1,1)]; p.text(x-28,y+8,'L',2.6); p.text(x+28,y+8,'R',2.6); p.text(x,Y(24),'TURN',2.)
    modebtn(p,X(362),Y(34),30,14,'ALT\nHOLD','althold','ApAlt','ALT HOLD: holds the present altitude'); modebtn(p,X(362),Y(54),30,14,'VERT\nSPEED','vs','ApVs','VERT SPEED: holds the vertical speed of the pitch wheel'); modebtn(p,X(362),Y(74),30,14,'IAS\nHOLD','lvlchg','ApIas','IAS HOLD: climbs or descends to the selected altitude at the airspeed of the bug'); modebtn(p,X(362),Y(94),30,14,'HDG\nHOLD','hdghold','ApHdg','HDG HOLD: holds the present heading')
    wheel(p,X(410),Y(58),'ApPitch','PITCH wheel: vertical speed, scroll up = climb'); p.text(X(410),Y(30),'PITCH',2.); p.text(X(426),Y(47),'DN',1.8); p.text(X(426),Y(69),'UP',1.8); p.ann(X(410),Y(94),34,10,'DISENGAGED','RED',lt(LT('ap-disc')),'ApDiscPed')
def adf(p,x0,y0,W=146.,H=80.):
    X=lambda x: x0+x; Y=lambda y: y0+y; p.mod(x0,y0,W,H,holes=[chole(X(x),Y(30),5.6,9.,4) for x in(38,108)]); p.text(X(73),Y(7),'ADF  KHZ',2.2)
    for n,x in((1,38),(2,108)): counter(p,X(x),Y(30),5.6,9.,f'Adf{n}',f'nav/adf{n}/freq',(1000,100,10,1),1800.,cont=False); p.text(X(x),Y(18),str(n),2.2); p.turn(X(x),Y(57),f'b/x/adf{n}-khz',f'AdfTune{n}',f'ADF {n} tuning (the simulation tunes the nearest beacon by itself)',1,None,d=20,h=8,style='bring',fac=12.); p.turn(X(x),Y(57),f'b/x/adf{n}-gain',f'AdfGain{n}',f'ADF {n} gain',.05,[0,1],d=11.5,h=15,fac=270.)
def aft():
    p=BP('pedestal',PED_O+np.array([0,-PED_W/2000,0]),(0,1,0),(S(PED_TILT),0,-C(PED_TILT)),PED_W,PED_H,5.6); A,B,D=4.,153.,302.; autopilot(p,4,3)
    radio(p,A,111,'RAD_1','VHF COMM 1','b/com/1/','b/x/comm-test-1','kHz'); radio(p,D,111,'RAD_2','VHF COMM 2','b/com/2/','b/x/comm-test-2','kHz'); radio(p,A,179,'RAD_3','VHF NAV 1','b/nav/l/','b/nav/l/test','kHz'); radio(p,D,179,'RAD_4','VHF NAV 2','b/nav/r/','b/nav/r/test','kHz'); acp(p,A,247,1); acp(p,D-.5,247,2)
    adf(p,B,111); transponder(p,B,193); trims(p,B,263)
    X=lambda x: A+x; y=335.; p.mod(A,y,146,64); p.text(X(38),y+6,'WARNING HORN',1.7); tee(p,X(38),y+40,'controls/horn-cutout','HornCutout','HORN CUTOUT','HORN CUTOUT: pull to silence the gear warning horn',mat='red_plastic'); p.text(X(108),y+6,'STABILIZER',1.7); tee(p,X(108),y+40,'b/x/stab-brake-release','StabBrake','BRAKE RELEASE','STAB BRAKE RELEASE: pull when the stabiliser brake holds the trim wheels',mat='lever_ivory')
    y=401.; p.mod(A,y,146,50); p.text(X(73),y+6,'SELCAL',2.); [p.push(X(17+i*28),y+29,20,15,t,f'b/x/selcal-{i+1}',f'Selcal{i+1}',f'SELCAL {t.replace(chr(10)," ")}: reset',lit=None,ts=2.) for i,t in enumerate(('VHF\n1','VHF\n2','VHF\n3','HF\n1','HF\n2'))]
    X=lambda x: D+x; y=335.; p.mod(D,y,146,64); p.text(X(73),y+6,'HF RADIO',2.); p.sel(X(28),y+38,[(-52,'OFF',0),(0,'USB',1),(52,'AM',2)],'b/x/hf-mode','HfMode','HF radio: OFF / USB / AM',d=14,ts=1.7,lr=11.); p.dim(X(73),y+40,'b/x/hf-sens','HfSens',None,tip='HF radio sensitivity',lo='RF',hi='SENS',d=13); p.push(X(116),y+38,18,11,'TUNE','b/x/hf-tune','HfTune','HF radio TUNE')
    y=401.; p.mod(D,y,146,50); p.dim(X(38),y+30,'controls/light-flood-ped','PedFlood2','FLOOD',tip='Light over the pedestal',d=13); p.dim(X(108),y+30,'controls/light-panel','PedPanel','PANEL',tip='Lettering of main panel and pedestal',d=13)
    y=383.; p.mod(B,y,146,68); p.text(B+73,y+6,'FLIGHT DECK DOOR',1.8); p.sel(B+73,y+42,[(-60,'UNLOCK',1),(0,'AUTO',0),(60,'LOCK',-1)],'controls/cockpit-door','FltDkDoor','Flight deck door: UNLOCK / AUTO / LOCK',d=17,ts=1.8,lr=13.)
    # rear end: plain plates with ash tray lids and cup holders, book pocket in the middle
    y=453.; [p.mod(q,y,146,104,screws=3) for q in(A,B,D)]
    for x in(A+73,D+73): p.put(turned([(37,-6),(46,-6),(46,1.5),(44,3),(39,3),(37.5,1.5),(37,-6)],40),x,y+52,'black_plastic'); p.put(turned([(0,.2),(37,.2),(37,.4),(0,.4)],32),x,y+52,'black_plastic')
    x=B+73; p.put(prism(rr(128,86,5),0,4.5,bev=1.4,holes=[rr(114,72,3)]),x,y+52,'panel_plain'); p.put(slab(114,72,.1,.5,3,0),x,y+52,'black_plastic'); p.put(slab(100,58,.5,3.6,2,.4),x,y+52,'paper'); p.put(slab(103,61,3.6,4.6,2,.4),x,y+52,'lever_black'); return p
def build(): stand(); aft()
