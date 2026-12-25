"""Centre pedestal: three MCDUs, switching, ECAM control panel, thrust levers with trim wheels, radio and audio panels, engine masters,
speed brake / flap levers, parking brake, rudder trim, weather radar, transponder, printer.   Panel mm: x from the left edge, y from the front."""
from lay330 import *
from pedestal import lever_slot,handset
CX=PED_W/2; YN=547.                                                          # centre line, y where the pedestal gets narrower
def mcdu(p,x0,y0,n):
    """multipurpose control and display unit 146 x 227 mm"""
    W,H=146.,227.; p.rect(x0,y0,W,H,0x5F6E7B,3); p.put(prism(rr(W-.6,H-.6,4.,n=6),-6,3.2,bev=1.2,holes=[rr(105,84,1.2,0,H/2-53)]),x0+W/2,y0+H/2); X=lambda x: x0+x; Y=lambda y: y0+y; k0=f'mcdu/{n}/key/'
    p.put(flat_rect(105,84,.6),X(73),Y(53),'display:MCDU_%d'%n,'DU_MCDU_%d'%n); displays.append(dict(id='MCDU_%d'%n,size=[960,768])); a,b=rr(106,85,1.6),rr(104.4,83.4,.9); m=grid(np.stack([np.c_[a,np.full(len(a),3.3)],np.c_[b,np.full(len(b),.7)]],1),cu=True); p.put(m if m.N[:,2].mean()>0 else m.flip(),X(73),Y(53),'black_plastic'); p.rect(X(18.5),Y(9),109,88,0x101214,2)
    def k(x,y,w,h,t,key,face=0x2B3036,th=2.7,tip=None,lines=None):
        nm=f'Mcdu{n}_{key}'; p.key(X(x),Y(y),w,h,5.6,face=face,well=.4,r=1.1,node=nm); 
        if t: L=t.split('\n'); p.text(X(x),Y(y),t,min(th,(w-1.8)/max(len(q) for q in L)/.62)/p.ts,LEG)
        anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0012); ctl(nm,k0+key,'push',tip or f'MCDU {n}: '+(t or key).replace('\n',' '))
    for i in range(6):
        y=11+84*(2.5+2*i)/14
        for x,s in((9.2,'L'),(136.8,'R')): k(x,y,11,7.4,None,f'{s}{i+1}',tip=f'MCDU {n}: line select key {i+1} {"left" if s=="L" else "right"}'); p.line([(X(x-2.6),Y(y)),(X(x+2.6),Y(y))],LEG,.8); p.line([(X(9.2+7) if s=='L' else X(136.8-7),Y(y)),(X(18) if s=='L' else X(128),Y(y))],LEG,.5)
    xs=[15.5+i*20.4 for i in range(5)]
    for x,(t,q) in zip(xs,(('DIR','DIR'),('PROG','PROG'),('PERF','PERF'),('INIT','INIT'),('DATA','DATA'))): k(x,103.5,18.2,9.6,t,q)
    k(119.5,103.5,17,9.6,'BRT','BRT',tip=f'MCDU {n}: brighter'); k(119.5,115,17,9.6,'DIM','DIM',tip=f'MCDU {n}: dimmer')
    for x,(t,q) in zip(xs,(('F-PLN','FPLN'),('RAD\nNAV','RADNAV'),('FUEL\nPRED','FUEL'),('SEC\nF-PLN','SEC'),('ATC\nCOMM','ATC'))): k(x,115,18.2,9.6,t,q)
    k(xs[0],126.5,18.2,9.6,'AIR\nPORT','AIRPORT'); k(xs[1],126.5,18.2,9.6,'MCDU\nMENU','MENU')
    for (x,y),q in zip(((xs[0],138),(xs[1],138),(xs[0],149.5),(xs[1],149.5)),('LEFT','UP','RIGHT','DOWN')): k(x,y,18.2,9.6,None,q,tip=f'MCDU {n}: slew {q.lower()}'); d={'LEFT':[(-3.4,0),(2,-2.8),(2,2.8)],'RIGHT':[(3.4,0),(-2,2.8),(-2,-2.8)],'UP':[(0,-3),(3,2),(-3,2)],'DOWN':[(0,3),(-3,-2),(3,-2)]}[q]; p.poly([(X(x+a),Y(y+b)) for a,b in d])
    L='ABCDEFGHIJKLMNOPQRSTUVWXYZ'; cells=[(c,c) for c in L]+[('/','SLASH'),('SP','SP'),('OVFY','OVFY'),('CLR','CLR')]
    for i,(t,q) in enumerate(cells): k(59.+(i%5)*15.6,140.5+(i//5)*14.4,12.8,12.,t,q,face=0x3B434B if len(q)==1 or q in('SLASH','SP') else 0x2B3036,th=4.2 if len(t)==1 else 3.)
    for i,(t,q) in enumerate([(c,c) for c in '123456789']+[('.','DOT'),('0','0'),('+/-','PLUSMINUS')]):
        x,y=X(12.5+(i%3)*14.2),Y(164.5+(i//3)*14.); nm=f'Mcdu{n}_{q}'; p.c.drawCircle(x,y,6.9,p.paint(0x101214)); p.c.drawCircle(x,y,6.3,p.paint(0x3B434B)); p.put(turned([(0,-1),(6.2,-1),(6.2,5.),(5.6,5.6),(0,5.6)],30),x,y,None,nm); p.text(x,y,t,(4.2 if len(t)==1 else 2.6)); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0012); ctl(nm,k0+q,'push',f'MCDU {n}: {t}')
    for i,t in enumerate(('FAIL','FM','IND','RDY')): p.rect(X(134),Y(103+i*20),9.5,16,0x14171A,1); p.text(X(138.8),Y(111+i*20),t,1.9,0x3A3E42,glow=False,rot=-90)
    for a in((3.8,3.8),(W-3.8,3.8),(3.8,H-3.8),(W-3.8,H-3.8)): p.screw(X(a[0]),Y(a[1]),1.7,3.2)
def switching(p):
    x0,y0,W,H=162.,10.,219.,65.; p.module(x0,y0,W,H,False); p.text(CX,y0+6,'SWITCHING',2.6)
    for x,t,pr,nm,ps,tip in((190,'ATT HDG','controls/att-hdg-sw','AttHdg',(('CAPT\nON 3',0),('NORM',1),('F/O\nON 3',2)),'ATT HDG source'),(244,'AIR DATA','controls/air-data-sw','AirData',(('CAPT\nON 3',0),('NORM',1),('F/O\nON 3',2)),'AIR DATA source'),(299,'FM','controls/fms-sw','FmsSw',(('BOTH\nON 2',0),('NORM',1),('BOTH\nON 1',2)),'FM source'),(353,'AUDIO','controls/audio-sw','AudioSw',(('CAPT\nON 3',0),('NORM',1),('F/O\nON 3',2)),'Audio control panel source')): p.rotary(x,y0+44,15,[(a,l,v) for a,(l,v) in zip((-52,0,52),ps)],pr,'Knob_'+nm,ts=1.9,lr=13.6,tip=tip+' selector',h=12); p.text(x,y0+15,t,2.4)
    for a in((x0+4,y0+4),(x0+W-4,y0+4),(x0+4,y0+H-4),(x0+W-4,y0+H-4)): p.screw(*a,r=1.8)
def ecam(p):
    x0,y0,W,H=162.,77.,219.,80.; p.module(x0,y0,W,H,False); p.text(x0+29,y0+5,'UPPER DISPLAY',1.9); p.pot(x0+29,y0+21,13,'controls/ewd-brightness','Knob_EwdBrt',None,tip='Upper ECAM display (E/WD) brightness'); p.text(x0+29,y0+42,'LOWER DISPLAY',1.9); p.pot(x0+29,y0+58,13,'controls/sd-brightness','Knob_SdBrt',None,tip='Lower ECAM display (SD) brightness')
    B=lambda x,y,t,pr,nm,v,w=16.,h=11.,**k: p.btn(x0+x,y0+y,w,h,None,t,pr,None,name=nm,tip='ECAM '+t.replace('\n',' '),act='set',val=v,**k)
    B(88,10.5,'T.O\nCONFIG','controls/to-config','Pb_ToConfig',1,w=20,h=12); B(146,10.5,'EMER\nCANC','ecam/emer-canc','Pb_EmerCanc',1,w=20,h=12,face=0x7E1A17)
    R=((('ENG',1),('BLEED',2),('PRESS',3),('EL/AC',4),('EL/DC',5),('HYD',6),('C/B',15)),(('APU',12),('COND',8),('DOOR',9),('WHEEL',10),('F/CTL',11),('FUEL',7),('ALL',99)))
    for r,row in enumerate(R):
        for i,(t,v) in enumerate(row):
            nm='Pb_Sd_'+t.replace('/','_'); x=69+i*19+(6 if i==6 else 0); B(x,30+r*16.5,t,'controls/sd-page',nm,v)
            if v!=99: p.lit(x0+x,y0+30+r*16.5-3.7,10.5,1.6,'|','GREEN','controls/sd-page',v-.5,v+.5,nm,3.46,parent=nm)
    for x,t,pr,nm,v in((69,'CLR','ecam/clr','Pb_Clr_l',1),(107,'STS','controls/sd-page','Pb_Sts',14),(126,'RCL','ecam/recall','Pb_Rcl',1),(164,'CLR','ecam/clr','Pb_Clr_r',1)): B(x,66,t,pr,nm,v,face=0x2C3E4C if t=='CLR' else KEY)
    p.lit(x0+107,y0+66-3.7,10.5,1.6,'|','GREEN','controls/sd-page',13.5,14.5,'Pb_Sts',3.46,parent='Pb_Sts')
    for a in((x0+4,y0+4),(x0+W-4,y0+4),(x0+4,y0+H-4),(x0+W-4,y0+H-4)): p.screw(*a,r=1.8)
TLA=[(-1.,-32.5),(0.,-12.5),(.70,12.5),(.85,22.5),(1.,32.5)]                  # lever angle (deg, + forward) for the lever position; 20 deg reverse, 25 CL, 35 FLX/MCT, 45 TOGA
def thrust(p):
    """thrust control: curved quadrant, two or four levers with reverser levers and disconnect buttons, trim wheels with index"""
    x0,x1,y0,y1=162.,381.,159.,426.; p.rect(x0,y0,x1-x0,y1-y0,ck.PAN,2); R=150.; dz=-R+36.; yc=314.; half=np.radians(41.5); qa,qb=CX-52.5,CX+52.5
    # deck plate with openings for the quadrant and the trim wheels
    p.module(x0,y0,x1-x0,y1-y0,False,holes=[(CX,yc,106,202,3)]+[(CX+s*83,yc,23,216,3) for s in(-1,1)]); [p.screw(x,y,2.) for x in(x0+5,x1-5) for y in(y0+5,)]; [p.screw(CX+s*66,y,1.8) for s in(-1,1) for y in(yc-106,yc+106)]
    th=np.linspace(-half,half,45); arc=lambda r: (r*np.sin(th),r*np.cos(th)+dz)                             # + th = forward (up in the local frame)
    lv=[-23,23] if NE==2 else [-39,-13,13,39]; sw=8. if NE==2 else 5.; e=[qa-CX]+[v for l in lv for v in(l-sw,l+sw)]+[qb-CX]; p.rect(qa,yc-101,105,202,0x22272C)
    def strip(a,b,r,mat):
        yy,zz=arc(r); P=np.array([[[x,y,z] for y,z in zip(yy,zz)] for x in np.linspace(a,b,3)]); m=grid(P); p.put(m if m.N[:,2].mean()>0 else m.flip(),CX,yc,mat)
    for i in range(0,len(e),2):
        a,b=e[i],e[i+1]; strip(a,b,R,None); yy,zz=arc(R)
        for x,s in((a,-1),(b,1)): P=np.array([[[x,y,z] for y,z in zip(yy,zz)],[[x,y,-14.] for y in yy]]); q=grid(P); p.put(q if q.N[:,0].mean()*s>0 else q.flip(),CX,yc,'black_plastic')
    for l in lv:
        strip(l-sw,l+sw,R-9.,'black_plastic')
        for s in(-1,1): strip(*sorted((l+s*sw,l+s*.5)),R-1.4,'brush_seal')
    Y=lambda t: yc-R*np.sin(np.radians(np.interp(t,*zip(*TLA)))); gaps=[(e[i]+e[i+1])/2 for i in range(0,len(e),2)]
    if NE==2:
        for s in(-1,1):
            x=CX+s*44.5
            for t,l,h in((1.,'TO\nGA',2.7),(.85,'FLX\nMCT',2.5),(.70,'CL',3.4),(0.,'0',3.8)): p.text(x,Y(t),l,h); p.line([(CX+s*32,Y(t)),(CX+s*36,Y(t))],LEG,.8); p.line([(CX+s*9,Y(t)),(CX+s*14.5,Y(t))],LEG,.8)
            p.line([(CX+s*34,Y(.66)),(CX+s*34,Y(.04))],LEG,.6); p.text(x,(Y(.7)+Y(0))/2,'A/THR',2.5,rot=-90); a,b=Y(-.12),Y(-1.); p.poly([(CX+s*32.5,a),(CX+s*36.5,a),(CX+s*36.5,b)]); p.text(x,(a+b)/2,'R\nE\nV',2.7); p.text(x,b+2,'MAX',2.2); p.line([(CX+s*32,b),(CX+s*36,b)],LEG,.8)
        for t,l in((1.,'TO GA'),(.85,'FLX MCT'),(.70,'CL'),(0.,'IDLE'),(-1.,'MAX REV')): p.text(CX,Y(t)-4.6 if t<1 else Y(t)-4.,l,1.9)
    else:
        for x in(CX-26,CX,CX+26):
            for t,l,h in((1.,'TO\nGA',2.5),(.85,'FLX\nMCT',2.1),(.70,'CL',3.),(0.,'0',3.4)): p.text(x,Y(t),l,h); p.line([(x-7.6,Y(t)),(x-5.4,Y(t))],LEG,.7); p.line([(x+5.4,Y(t)),(x+7.6,Y(t))],LEG,.7)
            p.text(x,(Y(.7)+Y(0))/2,'A/THR',2.3,rot=-90); a,b=Y(-.12),Y(-1.); p.text(x,(a+b)/2,'R\nE\nV',2.4); p.text(x,b+1.,'MAX',2.)
    piv=lambda l: p.P(CX+l,yc,dz); gw=30. if NE==2 else 22.5; s_=gw/30.
    for n,l in enumerate(lv,1):
        nd=f'ThrustLever{n}'; put=lambda m,mat,node=nd,par=None: p.put(m,CX+l,yc,mat,node,parent=par); z0=36.; k=(-1 if l<0 else 1)
        put(prism([(-6,-70),(6,-70),(5.2,z0+30),(-5.2,z0+30)],-3.2,3.2,bev=.7).xf(np.array([[0,0,1.],[1,0,0],[0,1.,0]])),'metal_dark')
        sec=[]
        for t in np.linspace(0,1,15): w=gw+3*s_*np.sin(t*np.pi); dep=17+9*np.sin(np.clip(t*1.1,0,1)*np.pi*.62); r=min(w,dep)*.36; q=rr(w,dep,r,n=7); zc=z0+24+t*42; f=1. if t<.9 else 1-.22*((t-.9)/.1)**2; q=q*f; sec.append(np.c_[q[:,0],q[:,1]-4*np.sin(t*np.pi/2)+2,np.full(len(q),zc)])
        put(sweep(np.array(sec),None),'lever_black'); top=z0+66; put(slab(24*s_,15,top-1.5,top+.8,4,.7),'soft_black')
        for d in(-5,0,5): put(slab(19*s_,1.1,top+.7,top+1.3,.4,.2,cy=d),'soft_black')
        if NE==2 or n in(1,4): db=f'Pb_AthrDisc{n}'; put(turned([(0,0),(5.4,0),(5.4,3.2),(4.4,4.2),(0,4.4)],26).xf(rot((0,1,0),90*k),(k*(gw/2+.8),1,z0+50)),'red_plastic',db,nd); ctl(db,'ap/cmd/athr-disconnect','set','A/THR instinctive disconnect',value=1); anim(db,'translate',-k*p.u,None,f'controls/press/{db}',factor=.002)
        rv=f'ReverserLever{n}'; arm=[slab(4.6,46,-1.8,1.8,1.6,.6).xf(rot((1,0,0),82),(sx*(gw/2-3.6),14.,z0+42)) for sx in(-1,1)]; bar=slab(gw,13,-3.4,3.4,3,1.3).xf(rot((1,0,0),58),(0,19.,z0+65)); put(join([*arm,bar]),'lever_black',rv,nd); put(slab(gw*.62,1.,0,.5,.3,0).xf(rot((1,0,0),58),(0,17.4,z0+68.4)),'white_paint',rv)
        anim(nd,'rotate',p.u,piv(l),f'controls/tla-{n}',table=[[a,-b] for a,b in TLA]); ctl(nd,f'controls/tla-{n}','drag',f'Thrust lever {n}',range=[-1,1],detents=[0,.7,.85,1.]); anim(rv,'rotate',p.u,p.P(CX+l,yc-8.,z0+22),f'controls/tla-{n}',table=[[-1,38.],[-.05,38.],[0,0.]])
    # trim wheels: black rims with white sectors, index and scale between wheel and quadrant
    Rw=150.; zw=44.-Rw
    for s,sx in((-1,'l'),(1,'r')):
        nd='TrimWheel_'+sx; x=CX+s*83; Rm=np.array([[0,0,1.],[1,0,0],[0,1.,0]]); w=turned([(Rw-17,-8.6),(Rw-3,-8.6),(Rw-.8,-7.4),(Rw,-5.4),(Rw,5.4),(Rw-.8,7.4),(Rw-3,8.6),(Rw-17,8.6),(Rw-17,-8.6)],150).xf(Rm,(0,0,zw)); p.put(w,x,yc,'soft_black',nd); p.put(turned([(0,-2),(Rw-15,-2),(Rw-15,2),(0,2)],60).xf(Rm,(0,0,zw)),x,yc,'black_plastic',nd)
        for i in range(24):
            a0,a1=np.radians(15*i),np.radians(15*i+4.5); a=np.linspace(a0,a1,6); prof=[(Rw-3.4,-8.75),(Rw-.65,-7.45),(Rw+.2,-5.4),(Rw+.2,5.4),(Rw-.65,7.45),(Rw-3.4,8.75)]; G=np.array([[[z,r*np.sin(t),r*np.cos(t)+zw] for r,z in prof] for t in a]); m=grid(G); c=np.array([0,0,zw]); d=((m.P-c)*[0,1,1]*m.N).sum(1).mean(); p.put(m if d>0 else m.flip(),x,yc,'white_paint',nd)
        anim(nd,'rotate',p.u,p.P(x,yc,zw),'surf/stab',factor=26.); ctl(nd,'controls/pitch-trim','momentary','Pitch trim wheel: hold left button = nose up, right button = nose down',values=[1,-1])
        xs=CX+s*66.; ys=lambda v: yc-60+(v+2)*7.6
        for v in range(-2,15): p.line([(xs+s*3.6,ys(v)),(xs+s*(.2 if v%2==0 else 1.8),ys(v))],LEG,.4)
        for v in range(-2,15,4): p.text(xs-s*2.4,ys(v),str(abs(v)),2.1)
        p.text(xs,ys(-2)-9,'DN',2.2); p.text(xs,ys(14)+6,'UP',2.2); p.rect(min(xs+s*4.,xs+s*5.4),ys(1),1.4,ys(8)-ys(1),0x2FA45A,.2,0,True)
        ix='TrimIndex_'+sx; p.put(prism([(s*5.6,-1.8),(s*5.6,1.8),(s*2.6,0)],.3,1.3),xs,ys(0),'white_paint',ix); anim(ix,'translate',p.v,None,'surf/stab',table=[[-2,-.0152],[14,.1064]])
    p.text(CX-83,y0+20,'PITCH TRIM',2.2); p.text(CX+83,y0+20,'PITCH TRIM',2.2)
    p.put(slab(98,34,0,2.2,4,.8),CX,y0+25,'panel_plain')
def rmp(p,x0,y0,n):
    """radio management panel: ACTIVE and STBY/CRS windows, transfer key, radio selection keys, tuning knob, guarded NAV back-up keys"""
    W,H=147.,84.; p.module(x0,y0,W,H,False); q=f'controls/rmp{n}-'; X=lambda x: x0+x; Y=lambda y: y0+y; nd=f'DU_RMP_{n}'; displays.append(dict(id=f'RMP_{n}',size=[768,192]))
    for i,(x,t) in enumerate(((36,'ACTIVE'),(111,'STBY / CRS'))):
        w,h=56.,22.4; g=flat_rect(w,h,.5); g.UV=np.array([(i*.5,1),(i*.5+.5,1),(i*.5+.5,0),(i*.5,0)],float); p.put(g,X(x),Y(20.),f'display:RMP_{n}',nd); p.rect(X(x)-w/2-1.5,Y(20.)-h/2-1.5,w+3,h+3,0x08090A,1); p.put(prism(rr(w+3.4,h+3.4,1.8),-1,1.7,bev=.4,holes=[rr(w,h,.8)]),X(x),Y(20.),'black_gloss'); p.text(X(x),Y(3.4),t,2.1)
    K=lambda x,y,t,pr,nm,tip,ac='toggle',lit=None,w=11.5,h=9.5,val=None: p.btn(X(x),Y(y),w,h,None,t,pr,lit,name=f'Rmp{n}_{nm}',tip=f'RMP {n}: '+tip,act=ac,val=val,z=3.2)
    K(73.5,20.,None,q+'xfr','Xfr','exchange active and standby frequency','inc',w=10,h=10); p.line([(X(70.6),Y(18.5)),(X(76.4),Y(18.5))],LEG,.6); p.poly([(X(77.6),Y(18.5)),(X(75),Y(17.1)),(X(75),Y(19.9))]); p.line([(X(70.6),Y(21.9)),(X(76.4),Y(21.9))],LEG,.6); p.poly([(X(69.4),Y(21.9)),(X(72),Y(20.5)),(X(72),Y(23.3))])
    for i in range(3): K(13+i*15,40,f'VHF{i+1}',q+f'lsk{i+1}',f'V{i+1}',f'VHF {i+1}: first press selects it, second press exchanges active and standby','inc',(f'com/rmp{n}/sel',i-.5,i+.5),w=13)
    K(13,55,'HF1',q+'hf1','HF1','HF 1','inc',(f'com/rmp{n}/sel',2.5,3.5),w=13); K(28,55,'HF2',q+'hf2','HF2','HF 2','inc',(f'com/rmp{n}/sel',3.5,4.5),w=13); K(43,55,'AM',q+'am','AM','AM mode','toggle',(q+'am',.5,2),w=13); p.rect(X(54),Y(47),7,5,0x14171A,.8); p.text(X(57.5),Y(55),'SEL',1.8)
    # tuning: large outer ring (MHz), small inner knob (kHz)
    p.c.drawCircle(X(110),Y(56),18,p.paint(0x23292F)); p.knob(X(110),Y(56),27,'ring',f'Knob_Rmp{n}Mhz',h=8.); anim(f'Knob_Rmp{n}Mhz','rotate',-p.n,p.P(X(110),Y(56)),q+'tune-mhz',factor=15.); ctl(f'Knob_Rmp{n}Mhz',q+'tune-mhz','drag',f'RMP {n}: standby frequency, MHz',step=1); p.knob(X(110),Y(56),17,'flute',f'Knob_Rmp{n}Khz',h=17); anim(f'Knob_Rmp{n}Khz','rotate',-p.n,p.P(X(110),Y(56)),q+'tune-khz',factor=15.); ctl(f'Knob_Rmp{n}Khz',q+'tune-khz','drag',f'RMP {n}: standby frequency, kHz',step=1)
    p.frame(X(5),Y(64),76,17,None); K(12.5,73,'NAV',q+'nav-key','Nav','radio navigation back-up tuning ON / OFF','inc',(f'com/rmp{n}/sel',9.5,20),w=11,h=9)
    for i,t in enumerate(('VOR','LS','MLS','ADF','BFO')): k={'VOR':0,'LS':1,'ADF':2}.get(t); K(27+i*12,73,t,None if k is None else q+'nav-'+t.lower(),t,f'{t}: standby window and knob','inc',None if k is None else (f'com/rmp{n}/sel',9.5+k,10.5+k),w=10,h=9)
    p.toggle(X(138),Y(70),q+'off',f'Sw_Rmp{n}',None,('ON','OFF'),(0,1),tip=f'RMP {n} ON / OFF',ts=1.9,sz=.6,side='l')
    for a in((3.6,3.6),(W-3.6,3.6),(3.6,H-3.6),(W-3.6,H-3.6)): p.screw(X(a[0]),Y(a[1]),1.6)
def acp(p,x0,y0,n,live=True):
    """audio control panel: transmission keys over reception knobs"""
    W,H=147.,86.; p.module(x0,y0,W,H,False); q=f'controls/rmp{n}-'; X=lambda x: x0+x; Y=lambda y: y0+y; T=('VHF1','VHF2','VHF3','HF1','HF2','INT','CAB')
    for i,t in enumerate(T):
        x=X(14+i*17.6); k=t.lower(); p.text(x,Y(3.7),t,2.1); nm=f'Acp{n}_Tx_{t}'; pr=q+(f'lsk{i+1}' if i<3 else 'tx-'+k); p.btn(x,Y(13.6),13.6,10.6,None,'CALL' if i<5 else 'MECH' if t=='INT' else 'ATT',pr if live else None,(f'com/rmp{n}/sel' if i<3 else q+'tx-'+k,i-.5 if i<3 else .5,i+.5 if i<3 else 2) if live else None,name=nm,tip=f'ACP {n}: transmit on {t}',act='inc' if i<3 else 'toggle')
        pot(p,x,Y(31),n,t,q,live)
    for i,(t,k) in enumerate((('VOR1','vor1'),('VOR2','vor2'),('ADF1','adf1'),('ADF2','adf2'),('ILS','ils'),('MKR','mkr'),('PA','pa'))): pot(p,X(14+i*17.6),Y(55),n,t,q,live)
    B=lambda x,t,pr,nm,tip,lit=True,ac='toggle': p.btn(X(x),Y(76),14,9.5,None,t,pr if live else None,(pr,.5,2) if lit and live else None,name=f'Acp{n}_{nm}',tip=f'ACP {n}: {tip}',act=ac)
    B(14,'VOICE',q+'voice','Voice','VOICE filter (removes the station identification)'); p.toggle(X(40),Y(74),q+'int-rad' if live else None,f'Sw_IntRad{n}',None,('INT','','RAD'),(1,0,-1),tip=f'ACP {n}: INT / RAD',ts=1.9,sz=.52); B(70,'PA',q+'tx-pa','TxPa','passenger address'); B(100,'RESET',q+'reset','Reset','RESET (extinguishes all lights)',False,'momentary')
    for a in((3.4,3.4),(W-3.4,3.4),(3.4,H-3.4),(W-3.4,H-3.4)): p.screw(X(a[0]),Y(a[1]),1.6)
def pot(p,x,y,n,t,q,live):
    k=t.lower(); nm=f'Acp{n}_Vol_{t}' if live else None; p.c.drawCircle(x,y,7.,p.paint(0x23292F)); p.knob(x,y,10.,'dim',nm,h=10); p.text(x,y+9.4,t,1.8)
    if live: anim(nm,'rotate',-p.n,p.P(x,y),q+'vol-'+k,table=[[0,-135.],[1,135.]]); anim(nm,'translate',p.n,None,q+'rx-'+k,factor=.0016); ctl(nm,q+'vol-'+k,'drag',f'ACP {n} {t}: push = listen on / off, scroll = volume',range=[0,1],step=.05,push=q+'rx-'+k); p.put(slab(4.2,1.8,.4,.7,.5,0),x,y-8.4,'black_gloss'); p.lit(x,y-8.4,4.,1.6,'|','GREEN',q+'rx-'+k,.5,2,nm,.75)
def side_panels(p):
    # lights / door (left), flood / printer / event (right)
    for x0 in(12.,384.): p.module(x0,416.,147,48,True)
    p.pot(43,442,14,'controls/light-flood','Knob_FloodMain','FLOOD LT\nMAIN PNL',tip='Main panel flood light'); p.pot(84,442,14,'controls/light-panel','Knob_IntegLt','INTEG LT\nMAIN PNL & PED',tip='Integral lighting of main panel and pedestal'); p.toggle(130,443,'controls/cockpit-door','Sw_CkptDoor','CKPT DOOR',('UNLOCK','NORM','LOCK'),(1,0,-1),tip='Cockpit door',ts=1.8,ls=2.,sz=.62,side='l')
    p.pot(415,442,14,'controls/light-flood-ped','Knob_FloodPed','FLOOD LT\nPED',tip='Pedestal flood light'); p.btn(458,443,17,13,'AIDS\nPRINT',None,O('acms'),name='Pb_AidsPrint',tip='AIDS PRINT',side='t',act='momentary'); p.btn(501,443,17,13,'DFDR\nEVENT',None,O('dfdr'),name='Pb_DfdrEvent',tip='DFDR EVENT',side='t',act='momentary')
    # weather radar
    x0,y0=12.,467.; p.module(x0,y0,147,68,True); p.text(x0+73,y0+6,'WX RADAR',2.4); p.toggle(x0+20,y0+30,'controls/surv-wxr-off','Sw_WxrSys','SYS',('1','OFF','2'),(0,1,-1),tip='Weather radar system 1 / OFF / 2',ts=2.1,ls=2.,sz=.7); p.rotary(x0+56,y0+31,13.5,[(-50,'WX',0),(0,'WX/TURB',1),(50,'MAP',2)],'controls/wxr-mode','Knob_WxrMode',ts=1.9,lr=11.6,tip='Weather radar mode',h=12); p.pot(x0+93,y0+31,13.5,'controls/wxr-gain','Knob_WxrGain','GAIN',lo='MIN',hi='MAX',tip='Weather radar gain (centre = AUTO)',rng=(-1,1)); tilt(p,x0+124,y0+31)
    p.text(x0+20,y0+52,'PWS',2.); p.toggle(x0+44,y0+56,'controls/wxr-pws-off','Sw_Pws',None,('AUTO','OFF'),(0,1),tip='Predictive windshear AUTO / OFF',ts=1.9,sz=.55); p.btn(x0+93,y0+56,16,10,None,'AUTO\nTILT','controls/surv-wxr-auto',('controls/surv-wxr-auto',-.5,.5),name='Pb_WxrAuto',tip='Automatic tilt (lit) / manual tilt')
    # transponder / TCAS
    x0=384.; p.module(x0,y0,147,68,True,holes=[(x0+101,y0+13.5,27,9)]); p.rotary(x0+20,y0+23,12,[(-60,'STBY',0),(-20,'ALT OFF',1),(22,'TA',2),(62,'TA/RA',3)],'controls/tcas-mode','Knob_Tcas',ts=1.6,lr=11.2,tip='Transponder / TCAS mode',h=11); p.rotary(x0+62,y0+23,11,[(-60,'NORM',0),(-20,'ABV',1),(22,'BLW',2),(62,'THRT',3)],'controls/tcas-range','Knob_TcasRange',ts=1.6,lr=10.4,tip='TCAS display range',h=11); p.rotary(x0+21,y0+54,12,[(-45,'1',1),(45,'2',2)],'controls/xpdr-sys','Knob_XpdrSys',ts=1.9,lr=10.6,tip='Transponder system 1 / 2',h=11); p.text(x0+36,y0+61,'XPDR',2.)
    p.lcd(x0+101,y0+13.5,27,9,'XPDR',(384,128)); p.btn(x0+129,y0+13.5,13,9.5,None,'IDENT','controls/surv-ident',('controls/surv-ident',.5,2),name='Pb_Ident',tip='IDENT'); p.rect(x0+53,y0+45,13,6.5,0x14171A,1); p.text(x0+59.5,y0+48.2,'FAIL',1.9,0x5A4A30,glow=False)
    for i,ch in enumerate('12345670C'): nm=f'Xpdr_{ch if ch!="C" else "CLR"}'; p.btn(x0+80+(i%5)*13.6,y0+35+(i//5)*14.5,11.4,11.4,None,ch if ch!='C' else 'CLR','controls/xpdr-key',name=nm,tip='Transponder code: '+(ch if ch!='C' else 'CLR'),act='set',val=(int(ch) if ch!='C' else 10),face=0x3B434B)
def tilt(p,x,y):
    p.arc(x,y,9.8,-70,70,LEG,.5); [p.text(x+12.2*np.sin(np.radians(a)),y-12.2*np.cos(np.radians(a)),t,1.8) for a,t in((-70,'-15'),(0,'0'),(70,'+15'))]; p.text(x,y-17.5,'TILT',2.3); p.knob(x,y,13.5,'cream','Knob_WxrTilt',h=12); anim('Knob_WxrTilt','rotate',-p.n,p.P(x,y),'controls/wxr-tilt',table=[[-1,-70.],[1,70.]]); ctl('Knob_WxrTilt','controls/wxr-tilt','drag','Weather radar antenna tilt (manual)',range=[-1,1],step=.05)
def engines(p):
    """ENG MASTER levers with FIRE / FAULT lights and the start selector"""
    x0,y0,W,H=162.,428.,219.,110.; p.module(x0,y0,W,H,True); p.text(CX,y0+7,'ENG MASTER',2.8); xs=[CX-26,CX+26] if NE==2 else [CX-78,CX-26,CX+26,CX+78]
    for n,x in enumerate(xs,1):
        y=y0+52; p.text(x,y0+15.5,str(n),3.8); p.rect(x-13.5,y-31,27,63,LEG,2.5,.5,True); p.text(x,y-27.4,'ON',2.5); p.text(x,y+28.6,'OFF',2.5); lever_slot(p,x,y-19,y+20,9.); nd=f'EngMaster{n}'; sh=slab(5.6,9,-8,17,1.6,.6); kn=[]
        for t in np.linspace(0,1,11): q=rr(14+5*np.sin(t*np.pi*.75),12+4*np.sin(t*np.pi*.7),4.5,n=6)*(1 if t<.8 else 1-.25*((t-.8)/.2)**2); kn.append(np.c_[q,np.full(len(q),15+t*19)])
        p.put(sh,x,y,'metal',nd); p.put(sweep(np.array(kn),None),x,y,'knob_grey',nd); p.put(slab(3,3.4,34,34.3,.4,0),x,y,'black_plastic',nd); anim(nd,'rotate',p.u,p.P(x,y,-25.),f'controls/engine-master-{n}',table=[[0,17.],[1,-17.]]); ctl(nd,f'controls/engine-master-{n}','toggle',f'ENG MASTER {n}')
        for j,(t,c,pr) in enumerate((('FIRE','RED',f'eng/{n}/fire'),('FAULT','AMBER',f'eng/{n}/fault'))): p.rect(x-11,y0+86+j*9,22,8.4,0x0D0F11,1); p.text(x,y0+90.2+j*9,t,2.5,0x3A3E42,glow=False); p.lit(x,y0+90.2+j*9,21,7.6,t,c,pr,.5,2,nd,.4)
    fx=[CX] if NE==2 else [CX-52,CX,CX+52]                                    # fins between the levers
    if NE==2: fx=[CX-52,CX,CX+52]
    for x in fx: p.put(prism(rounded_poly([(-27,0),(27,0),(20,17),(-20,17)],[.5,.5,4,4],n=5),-1.3,1.3,bev=.5).xf(np.array([[0,0,1.],[1,0,0],[0,1.,0]])),x,y0+50,'panel_plain')
    x0,y0,W,H=197.,549.,149.,56.; p.module(x0,y0,W,H,True); p.text(CX,y0+6,'ENG START',2.6); p.rotary(CX,y0+36,19,[(-55,'CRANK',-1),(0,'NORM',0),(55,'IGN\nSTART',1)],'controls/engine-start','Knob_EngStart',ts=2.3,lr=16.6,tip='ENG START selector',h=15)
def levers(p):
    """speed brake lever (left) and flap lever (right)"""
    x0,y0,W,H=46.,549.,149.,103.; p.module(x0,y0,W,H,True); x=161.; ya,yb=y0+28,y0+88; p.text(x0+W/2,y0+7,'SPEED BRAKE',2.7); lever_slot(p,x,ya-5,yb+6,12.)
    for t,l in((0.,'RET'),(.5,'1/2'),(1.,'FULL')): y=ya+(yb-ya)*t; p.line([(x-12,y),(x-20,y)],LEG,.8); p.text(x-23,y,l,3.1,al='r')
    p.line([(x-16,ya),(x-16,yb)],LEG,.5); p.rect(x0+8,ya-7,38,15,0x20252A,1.5); p.rect(x0+8,ya-7,38,15,LEG,1.5,.4,True); p.text(x0+27,ya+.5,'GND SPLRS\nARMED',2.2); p.lit(x0+27,ya+14,24,6,'ARMED','GREEN','controls/spoilers-armed',.5,2,'SpeedbrakeLever',.4)
    ym=(ya+yb)/2; piv=p.P(x,ym,-95.); ang=lambda t: np.degrees(np.arctan2((yb-ya)*(t-.5),95.)); nd='SpeedbrakeLever'; grip=[]
    for t in np.linspace(0,1,13): q=rr(20+9*np.sin(t*np.pi*.6),24+14*np.sin(t*np.pi*.7),8+3*t,n=7)*(1 if t<.85 else 1-.3*((t-.85)/.15)**2); grip.append(np.c_[q,np.full(len(q),30+t*20)])
    p.put(slab(5.,13,-20,34,1.6,.8),x,ym,'metal',nd); p.put(sweep(np.array(grip),None),x,ym,'lever_black',nd); p.put(slab(16,2.,50,50.6,.8,.2),x,ym,'white_paint',nd); anim(nd,'rotate',p.u,piv,'controls/speedbrake',table=[[0,ang(0)],[1,ang(1)]]); anim(nd,'translate',p.n,None,'controls/spoilers-armed',factor=.010); ctl(nd,'controls/speedbrake','drag','Speed brake lever (pull up / right-click to arm ground spoilers)',range=[0,1],detents=[0,.5,1.],alt='controls/spoilers-armed')
    x0=348.; p.module(x0,y0,W,H,True); x=382.; p.text(x0+W/2,y0+7,'FLAPS',2.7); ya,yb=y0+20,y0+90; ym=(ya+yb)/2; lever_slot(p,x,ya-5,yb+6,12.)
    for i,l in enumerate(('0','1','2','3','FULL')): y=ya+(yb-ya)*i/4; p.line([(x+12,y),(x+20,y)],LEG,.8); p.text(x+23,y,l,3.8 if i<4 else 3.1,al='l'); p.line([(x-12,y),(x-17,y)],LEG,.8); p.text(x-19,y,l if i<4 else 'F',3. ,al='r')
    piv=p.P(x,ym,-95.); nd='FlapLever'; p.put(slab(5.,13,-20,36,1.6,.8),x,ym,'metal',nd); k=turned([(0,-16),(6,-16),(8,-14),(8,14),(6,16),(0,16)],30).xf(rot((0,1,0),90),(0,0,41)); fl=slab(31,28,-3.2,3.2,9,1.6).xf(rot((1,0,0),62),(0,4,49)); p.put(join([k,fl]),x,ym,'lever_black',nd); p.put(slab(19,1.6,0,.5,.6,0).xf(rot((1,0,0),62),(0,.9,51.2)),x,ym,'white_paint',nd); anim(nd,'rotate',p.u,piv,'controls/flaps',table=[[i,ang(i/4)*(yb-ya)/60.] for i in range(5)]); ctl(nd,'controls/flaps','drag','Flap lever',range=[0,4],step=1)
def aft(p):
    # parking brake
    p.module(46.,655.,149,68,True); x,y=132.,692.; p.text(82,664,'PARK BRK',2.8); p.c.drawCircle(x,y,27,p.paint(0x262C32)); p.circ(x,y,27,LEG,.4); p.text(x-21.5,y,'OFF',2.7); p.text(x,y-22.6,'ON',2.7); p.text(80,694,'PULL\nAND TURN',2.3); nd='ParkBrakeHandle'
    b=turned([(0,.2),(16,.2),(16,3),(14.5,4.5),(9,6),(9,14),(0,14)],40); g=prism(rr(14,37,6,n=7),13.,25.,bev=2.6); p.put(join([b,g]),x,y,'lever_black',nd); p.put(slab(2,12,24.9,25.3,.6,0,cy=10),x,y,'white_paint',nd); anim(nd,'rotate',-p.n,p.P(x,y),'controls/parking-brake',table=[[0,-90.],[1,0.]]); anim(nd,'translate',p.n,None,'controls/press/ParkBrakeHandle',factor=.006); ctl(nd,'controls/parking-brake','toggle','Parking brake')
    p.module(46.,726.,149,178,True); p.put(slab(120,110,0,2.4,4,.8),120.5,812,'panel_plain'); p.put(slab(34,9,2.2,4.4,3,.7),120.5,856,'black_plastic')
    # printer
    p.module(348.,655.,149,249,True); p.rect(356,672,133,150,0x20252A,3); p.put(prism(rr(134,151,4),0,5,bev=1.4,holes=[rr(118,8,2,0,38)]),422.5,747,'panel_plain'); p.put(slab(118,8,-6,-5,1,0),422.5,709,'black_plastic'); p.put(slab(104,26,5.1,5.5,.5,0),422.5,692,'paper'); p.text(422.5,664,'PRINTER',2.6)
    for i,(t,pr) in enumerate((('SLEW',None),('ALERT\nRESET',None),('TEST',None))): p.btn(384+i*38.5,842,24,12,None,t,pr)
    p.put(slab(120,34,0,1.6,3,.6),422.5,878,'panel_plain')
    # rudder trim
    p.module(197.,836.,149,68,True,holes=[(231,884,25,12.5)]); p.text(CX,842.5,'RUD TRIM',2.7); p.lcd(231,884,25,12.5,'RUDTRIM',(256,128)); p.btn(320,884,17,12,'RESET',None,'controls/rudder-trim-deg',name='Pb_RudReset',tip='Rudder trim reset',act='set',val=0,side='t'); p.text(249,858,'NOSE L',2.3); p.text(305,858,'NOSE R',2.3); p.arc(276,875,18.6,-60,60,LEG,.6); p.knob(276,875,24,'flute','Knob_RudTrim',h=16); anim('Knob_RudTrim','rotate',-p.n,p.P(276,875),'controls/rudder-trim-deg',factor=6.); ctl('Knob_RudTrim','controls/rudder-trim-deg','drag','Rudder trim: scroll up = nose right',range=[-20,20],step=.2)
def build():
    p=P3('pedestal',PED_O,np.array([0,1.,0]),PED_V,PED_W,PED_H,6.,rough=.52,ts=1.34); p.c.clear(skia.Color(38,44,50))
    for q in((162,10,219,65),(162,77,219,80),(162,159,219,267),(12,240,147,84),(384,240,147,84),(12,327,147,86),(384,327,147,86),(12,416,147,48),(384,416,147,48),(12,467,147,68),(384,467,147,68),(162,428,219,110),(197,549,149,56),(46,549,149,103),(348,549,149,103),(46,655,149,68),(46,726,149,178),(348,655,149,249),(197,836,149,68)): p.rect(*q,ck.PAN,2)
    mcdu(p,12.5,10.,1); mcdu(p,384.5,10.,2); mcdu(p,198.5,607.,3); switching(p); ecam(p); thrust(p); rmp(p,12.,240.,1); rmp(p,384.,240.,2); acp(p,12.,327.,1); acp(p,384.,327.,2); side_panels(p); engines(p); levers(p); aft(p); return p
