"""Centre pedestal: KCCUs, thrust levers, RMPs, engine masters, ECAM control panel, speedbrake / flap levers, trim, parking brake."""
from ck import *
from layout import *
PW,PH=520.,800.
def kccu(p,x0,side,sfx):
    """keyboard and cursor control unit 150 x 292 mm"""
    W=150.; p.module(x0,6,W,292,False,z=0.); y0=12.
    for a in((x0+5,11),(x0+W-5,11),(x0+5,292),(x0+W-5,292)): p.screw(*a,r=2.)
    p.rect(x0+8,y0,W-16,182,0x20252A,3); p.put(prism(rr(W-15,183,3.5),-.2,1.2,bev=.4,holes=[rr(W-18,180,2.5)]),x0+W/2,y0+91,'black_plastic'); cx=x0+W/2
    def k(x,y,w,h,t,face=0x3A4149,th=2.6,col=LEG,z=3.,nm=None): p.key(x,y,w,h,z,face=face,well=.45,r=1.); p.text(x,y,t,min(th,(w-1.4)/max(len(q) for q in t.split('\n'))/.60),col)
    # function rows
    xs=lambda n,w,g: [cx+(i-(n-1)/2)*(w+g) for i in range(n)]
    for x,t in zip(xs(5,23,2.4),('DIR','PERF','INIT','NAVAID','MSG')): k(x,y0+8,23,9.4,t)
    for x,t in zip(xs(5,23,2.4),('F-PLN','DEST','SEC\nINDEX','SURV','ATC\nCOM')): k(x,y0+19.6,23,9.4,t,th=2.2)
    for x,t in zip(xs(5,23,2.4),('ESC','CLR\nINFO','C/L\nMENU','MAIL\nBOX','ND')): k(x,y0+31.2,23,9.4,t,face=0x2C3238,th=2.2)
    for r,row in enumerate(('QWERTY','UIOPAS','DFGHJK','LZXCVB','NM')):          # letter block
        for i,ch in enumerate(row): k(x0+17+i*13.2,y0+46+r*13.2,11.6,11.4,ch,th=4.2)
    k(x0+17+2.5*13.2-6.6+6.6,y0+46+4*13.2,11.6,11.4,'/',th=4.); k(x0+17+3.5*13.2+6.6-6.6,y0+46+4*13.2,11.6,11.4,'SP',th=3.); k(x0+17+4.95*13.2,y0+46+4*13.2,16,11.4,'BKSP',th=2.6)
    for r,row in enumerate(('123','456','789','.0±')):                       # round numeric keys
        for i,ch in enumerate(row): xx,yy=x0+104.5+i*13.8,y0+48+r*13.4; p.c.drawCircle(xx,yy,6.6,p.paint(0x101214)); p.c.drawCircle(xx,yy,5.9,p.paint(0x3A4149)); p.put(turned([(0,-.5),(5.8,-.5),(5.8,2.5),(5.3,3.),(0,3.)],26),xx,yy); p.text(xx,yy,ch if ch!='±' else '+/-',4.2 if ch!='±' else 2.6)
    k(x0+118.3,y0+102,40,9.4,'CLR',face=0x2C3238)
    for x,t in ((x0+20,'<'),(x0+44,'>')): pass
    for x,t in zip((x0+20,x0+38,x0+56,x0+74),('left','right','up','down')):
        k(x,y0+122,15.6,10.5,' '); d={'left':[(-3,0),(2,-3),(2,3)],'right':[(3,0),(-2,3),(-2,-3)],'up':[(0,-3),(3,2),(-3,2)],'down':[(0,3),(-3,-2),(3,-2)]}[t]; p.poly([(x+a,y0+122+b) for a,b in d])
    k(x0+118,y0+121,40,14,'ENT',face=0x2C3238,th=3.6)
    # cursor control: sculpted hand-rest with trackball, scroll wheel and validation keys
    y=y0+158; g=np.linspace(0,1,31); a=np.linspace(-1,1,33); X,Yg=np.meshgrid(a,g,indexing='ij'); hz=lambda a,t: 3+15*np.sin(np.clip(t*1.15,0,1)*np.pi/2)**1.2*(1-.42*np.abs(a)**3.2)-9*np.clip((t-.84)/.16,0,1)**2
    P=np.stack([X*63*(1-.06*np.cos(np.pi*Yg)),58-Yg*106,hz(X,Yg)],-1); m=grid(P); m=m if m.N[:,2].mean()>0 else m.flip(); sk=[np.concatenate([e,e*[1,1,0]]).reshape(2,-1,3) for e in (P[0],P[-1],P[:,0],P[:,-1])]; parts=[m]
    c=P.reshape(-1,3).mean(0)*[1,1,0]
    for e in sk: parts.append(grid(e,out=c))
    ctr_y=y0+176+56
    q=join(parts); q=boxuv(q,.012); p.put(q,cx,ctr_y,'soft_black')
    ty=ctr_y-34; b=ellipsoid((0,0,3.),(15,15,15),36,18); p.put(b,cx,ty,'trackball',f'Trackball_{sfx}'); p.put(turned([(15.2,5),(18.5,5),(18.5,11.5),(17.,12.6),(15.4,11.5),(15.2,5)],44),cx,ty,'metal_dark'); piv=p.P(cx,ty,3)
    p.put(turned([(0,-3.2),(9,-3.2),(9.6,-2.4),(9.6,2.4),(9,3.2),(0,3.2)],36).xf(rot((0,1,0),90),(0,0,10)),cx+side*(-36),ty+4,'rubber_black',f'KccuWheel_{sfx}'); 
    for dx in(-27,27): p.put(slab(12,24,6,14.5,3,1.2),cx+dx if abs(dx)!=36 else cx,ty+3 if dx*side>0 else ty+3,'black_plastic') if dx*side>0 else None
def thrust(p):
    """thrust control assembly: quadrant, two levers with reverser levers and instinctive disconnect buttons"""
    x0,x1,y0,y1=166.,354.,6.,298.; p.rect(x0,y0,x1-x0,y1-y0,0x2A3036,3); p.plate(x0+.4,y0+.4,x1-x0-.8,y1-y0-.8,0.)
    cx=PW/2; Y0,Y1=26.,236.                                                       # slot extent; lever pivot is well below the panel, travel fore/aft along the arc
    R=330.; piv_y=150.; tl=[(-1.,-21.5),(0.,-9.),(.70,8.6),(.85,12.3),(1.,16.6)]   # lever angle (deg, + forward) versus TLA
    yy=np.linspace(12,290,40); lift=lambda y: 20*np.sin(np.clip((y-12)/278,0,1)*np.pi)**.55
    def cover(a,b,mat=None):
        xs=np.linspace(a,b,5); P=np.array([[[x-cx,-(y-piv_y),lift(y)] for y in yy] for x in xs]); m=grid(P); m=m if m.N[:,2].mean()>0 else m.flip(); p.put(m,cx,piv_y,mat)
        for x,s in((a,-1),(b,1)): e=np.array([[[x-cx,-(y-piv_y),z] for y in yy] for z in(-1.,0.)]); e[1,:,2]=lift(yy); q=grid(e,out=(-s*1e3,0,0) if False else None); q=q if (q.N[:,0].mean()*s>0) else q.flip(); p.put(q,cx,piv_y,'black_plastic')
    slots=[(-34,-16),(16,34)]; edges=[x0+2,cx-34,cx-16,cx+16,cx+34,x1-2]
    for i in(0,2,4): p.rect(edges[i],8,edges[i+1]-edges[i],288,0x22272C); cover(edges[i],edges[i+1])
    for i in(1,3): e=np.array([[[x-cx,-(y-piv_y),-14.] for y in yy] for x in(edges[i],edges[i+1])]); m=grid(e); p.put(m if m.N[:,2].mean()>0 else m.flip(),cx,piv_y,'black_plastic')
    # brush seals closing the slots
    for a,b in slots:
        m=(a+b)/2
        for s in(-1,1): xs=np.array([m+s*9,m+s*.6]); P=np.array([[[x,-(y-piv_y),lift(y)-1.5] for y in yy] for x in xs]); q=grid(P); p.put(q if q.N[:,2].mean()>0 else q.flip(),cx,piv_y,'brush_seal')
    def ypos(tla): a=np.radians(np.interp(tla,*zip(*tl))); return piv_y-np.sin(a)*(R-24.)
    for tla,t in((1.,'TO\nGA'),(.85,'FLX\nMCT'),(.70,'CL'),(0.,'0')):
        y=ypos(tla)
        for s in(-1,1): p.line([(cx+s*38,y),(cx+s*46,y)],LEG,.8); p.line([(cx+s*12,y),(cx+s*15.5,y)],LEG,.8)
        for s in(-1,1): p.text(cx+s*(58 if tla!=.70 else 56),y,t,3. if tla!=0. else 4.2)
    p.rect(cx+38.5,ypos(.70)-1,6,ypos(0)-ypos(.70)-6,0x22272C); 
    for s in(-1,1): 
        p.line([(cx+s*42,ypos(.66)),(cx+s*42,ypos(.05))],LEG,.6); p.text(cx+s*50,(ypos(.7)+ypos(0))/2,'A/THR',2.6,rot=-90); a,b=ypos(-.12),ypos(-1.)
        p.poly([(cx+s*39,a),(cx+s*45,a),(cx+s*45,b)]); p.text(cx+s*57,(a+b)/2-4,'REV',2.9); p.text(cx+s*58,b,'MAX',2.3); p.line([(cx+s*38,b),(cx+s*46,b)],LEG,.8)
    p.text(cx,ypos(1.)-9,'THRUST',2.6)
    piv=lambda k: p.P(cx+k*25,piv_y,-R+lift(piv_y)+24)
    for k,n in((-1,1),(1,2)):
        nd=f'ThrustLever{n}'; o=(0,0,0); put=lambda m,mat,node=nd,par=None: p.put(m,cx+k*25,piv_y,mat,node,parent=par)
        z0=lift(piv_y)
        blade=prism([(-6,-60),(6,-60),(5.4,z0+30),(-5.4,z0+30)],-4.,4.,bev=.8).xf(np.array([[0,0,1.],[1,0,0],[0,1.,0]]))      # thin arm in the slot (x = thickness)
        put(blade,'metal_dark')
        # sculpted grip: loft of rounded sections, broad flat head leaning aft
        sec=[]
        for t in np.linspace(0,1,15):
            w=30+3*np.sin(t*np.pi); dep=17+9*np.sin(np.clip(t*1.1,0,1)*np.pi*.62); r=min(w,dep)*.36; q=rr(w,dep,r,n=7); zc=z0+25+t*44; e=1. if t<.9 else 1-.22*((t-.9)/.1)**2; q=q*e; sec.append(np.c_[q[:,0],q[:,1]-4*np.sin(t*np.pi/2)+2,np.full(len(q),zc)])
        put(sweep(np.array(sec),None),'lever_black')
        top=z0+69; put(slab(24,15,top-1.5,top+.8,4,.7,cy=0),'soft_black')
        for d in(-5,0,5): put(slab(20,1.1,top+.7,top+1.3,.4,.2,cy=d),'soft_black')
        put(turned([(0,0),(5.4,0),(5.4,3.2),(4.4,4.2),(0,4.4)],26).xf(rot((0,1,0),90*k),(k*15.8,1,z0+52)),'red_plastic',f'Pb_AthrDisc{n}',nd); ctl(f'Pb_AthrDisc{n}','ap/cmd/athr-disconnect','set','A/THR instinctive disconnect',value=1); anim(f'Pb_AthrDisc{n}','translate',-k*p.u,None,f'controls/press/Pb_AthrDisc{n}',factor=.002)
        put(slab(9,6,0,1.2,1,.3).xf(rot((1,0,0),90),(0,-15.4,z0+45)),'soft_black'); put(turned([(0,0),(3.6,0),(3.6,2.),(3,2.6),(0,2.6)],22).xf(rot((1,0,0),90),(0,-14.6,z0+58)),'white_paint') if False else None
        # reverser lever: hinged paddle in front of the grip, lifted for reverse
        rv=f'ReverserLever{n}'; hinge=(0,8.,z0+24.); arm=[slab(5.,46,-1.8,1.8,1.6,.6).xf(rot((1,0,0),82),(sx*11.5,14.,z0+44)) for sx in(-1,1)]; bar=slab(31,13,-3.4,3.4,3,1.3).xf(rot((1,0,0),58),(0,19.,z0+67)); put(join([*arm,bar]),'lever_black',rv,nd)
        put(slab(20,1.,0,.5,.3,0).xf(rot((1,0,0),58),(0,17.4,z0+70.4)),'white_paint',rv)
        anim(nd,'rotate',p.u,piv(k),f'controls/tla-{n}',table=[[a,-b] for a,b in tl]); ctl(nd,f'controls/tla-{n}','drag',f'Thrust lever {n}',range=[-1,1],detents=[0,.7,.85,1.])
        anim(rv,'rotate',p.u,p.P(cx+k*25,piv_y-8.,z0+24),f'controls/tla-{n}',table=[[-1,38.],[-.05,38.],[0,0.]])
def rmp(p,x0,y0,n,W=160.,H=140.):
    """radio management panel with its display, keypad and volume knobs"""
    p.module(x0,y0,W,H,True,holes=[(x0+W/2-6,y0+31,96,48)]); cx=x0+W/2-6; p.lcd(cx,y0+31,96,48,f'RMP_{n}',(768,384)); s=f'controls/rmp{n}-'
    for i in range(3):
        y=y0+15+i*16; p.btn(x0+16,y,11,8.5,None,None,s+f'lsk{i+1}',name=f'Rmp{n}_L{i+1}',tip=f'RMP {n} line {i+1}'); p.line([(x0+13.5,y),(x0+18.5,y)],LEG,.7)
    for i,t in enumerate(('VHF','HF','TEL','SQWK','MENU','NAV')):
        p.btn(x0+W-16-0*(i%2),y0+11+i*8.6,16,7.,None,t,s+t.lower(),name=f'Rmp{n}_{t}',tip=f'RMP {n} {t}')
    for i,ch in enumerate('123456789.0C'): p.btn(x0+22+(i%3)*14.5,y0+74+(i//3)*13.6,12,11,None,ch if ch!='C' else 'CLR',s+'key',name=f'Rmp{n}_K{i}',tip=f'RMP {n} key {ch}',act='set',val=i+1,face=0x3A4149)
    for i,t in enumerate(('VHF1','VHF2','VHF3','HF1','HF2','INT','CAB','PA')):
        x=x0+78+(i%4)*21; y=y0+77+(i//4)*32; p.text(x,y-9,t,1.9); k=t.lower(); nm=f'Rmp{n}_Vol_{t}'; p.knob(x,y+1,10.5,'dim',nm,h=10); anim(nm,'rotate',-p.n,p.P(x,y+1),s+'vol-'+k,table=[[0,-135.],[1,135.]]); anim(nm,'translate',-p.n,None,s+'rx-'+k,factor=.0014); ctl(nm,s+'vol-'+k,'drag',f'RMP {n} {t}: listen (push) and volume (scroll)',range=[0,1],step=.05,push=s+'rx-'+k); p.put(slab(4.6,2.,.6,.9,.5,0),x,y+10,'black_gloss'); p.lit(x,y+10,4.4,1.8,'|','GREEN',s+'rx-'+k,.5,2,nm,.95)
def lever_slot(p,x,y0,y1,w=14.):
    L=y1-y0; p.put(prism(rr(w+9,L+12,5),0,2.2,bev=.6,holes=[rr(w,L,4)]),x,(y0+y1)/2,'metal_dark'); p.put(slab(w,L,.1,.3,4,0),x,(y0+y1)/2,'brush_seal')
def side_levers(p):
    # speed brake lever (left): pushed down & aft to extend, pulled up to arm the ground spoilers
    x0,y0,W,H=6.,452.,160.,150.; p.module(x0,y0,W,H,True); x=x0+66; ya,yb=y0+28,y0+128; p.text(x0+W/2+6,y0+8,'SPEED BRAKE',2.8); lever_slot(p,x,ya-4,yb+6)
    for t,l in((0.,'RET'),(.5,'1/2'),(1.,'FULL')): y=ya+(yb-ya)*t; p.line([(x+13,y),(x+22,y)],LEG,.8); p.text(x+25,y,l,3.2,al='l')
    p.line([(x+17,ya),(x+17,yb)],LEG,.5); p.rect(x0+7,ya-12,36,16,0x20252A,1.5); p.rect(x0+7,ya-12,36,16,LEG,1.5,.4,True); p.text(x0+25,ya-4,'GND SPLR\nARMED',2.2); p.lit(x0+25,ya+10,24,6,'ARMED','GREEN','controls/spoilers-armed',.5,2,'SpeedbrakeLever',.4)
    piv=p.P(x,(ya+yb)/2,-150.); ang=lambda t: np.degrees(np.arctan2((yb-ya)*(t-.5),165.)); nd='SpeedbrakeLever'; ym=(ya+yb)/2; shaft=slab(5.,14,-20,38,1.6,.8); 
    grip=[]; 
    for t in np.linspace(0,1,13): q=rr(20+9*np.sin(t*np.pi*.6),24+18*np.sin(t*np.pi*.7),8+3*t,n=7)*(1 if t<.85 else 1-.3*((t-.85)/.15)**2); grip.append(np.c_[q,np.full(len(q),34+t*22)])
    p.put(shaft,x,ym,'metal',nd); p.put(sweep(np.array(grip),None),x,ym,'lever_black',nd); p.put(slab(16,2.,56,56.6,.8,.2),x,ym,'white_paint',nd)
    anim(nd,'rotate',p.u,piv,'controls/speedbrake',table=[[0,ang(0)],[1,ang(1)]]); anim(nd,'translate',p.n,None,'controls/spoilers-armed',factor=.010); ctl(nd,'controls/speedbrake','drag','Speed brake lever (pull up / right-click to arm ground spoilers)',range=[0,1],detents=[0,.5,1.],alt='controls/spoilers-armed')
    # flap lever (right)
    x0=354.; p.module(x0,y0,W,H,True); x=x0+94; p.text(x0+W/2+6,y0+8,'FLAPS',2.8); lever_slot(p,x,ya-4,yb+6)
    for i,l in enumerate(('0','1','2','3','FULL')): y=ya+(yb-ya)*i/4; p.line([(x-13,y),(x-22,y)],LEG,.8); p.text(x-25,y,l,4. if i<4 else 3.2,al='r'); p.line([(x+13,y),(x+19,y)],LEG,.8); p.text(x+22,y,l,4. if i<4 else 3.2,al='l')
    nd='FlapLever'; p.put(slab(5.,14,-20,40,1.6,.8),x,ym,'metal',nd); k=turned([(0,-17),(6,-17),(8.5,-15),(8.5,15),(6,17),(0,17)],30).xf(rot((0,1,0),90),(0,0,46)); fl=slab(33,30,-3.2,3.2,9,1.6).xf(rot((1,0,0),62),(0,4,54)); p.put(join([k,fl]),x,ym,'lever_black',nd); p.put(slab(20,1.6,0,.5,.6,0).xf(rot((1,0,0),62),(0,.9,56.2)),x,ym,'white_paint',nd)
    anim(nd,'rotate',p.u,p.P(x,ym,-150.),'controls/flaps',table=[[i,ang(i/4)] for i in range(5)]); ctl(nd,'controls/flaps','drag','Flap lever',range=[0,4],step=1)
def centre(p):
    # engine masters and start selector
    x0,y0,W,H=172.,304.,176.,92.; p.module(x0,y0,W,H,True); p.text(x0+W/2,y0+8,'ENG',3.)
    for k,n in((-1,1),(1,2)):
        x=x0+W/2+k*62; y=y0+52; p.text(x,y0+14,f'MASTER {n}',2.5); p.rect(x-15,y-31,30,66,LEG,2.5,.5,True); p.text(x-k*0,y-27,'ON',2.6); p.text(x,y+31.5,'OFF',2.6); lever_slot(p,x,y-19,y+21,10.)
        nd=f'EngMaster{n}'; sh=slab(6,9,-8,17,1.6,.6); kn=[]; 
        for t in np.linspace(0,1,11): q=rr(15+5*np.sin(t*np.pi*.75),12+4*np.sin(t*np.pi*.7),4.5,n=6)*(1 if t<.8 else 1-.25*((t-.8)/.2)**2); kn.append(np.c_[q,np.full(len(q),15+t*19)])
        p.put(sh,x,y+1,'metal',nd); p.put(sweep(np.array(kn),None),x,y+1,'knob_grey',nd); p.put(slab(3,3.4,34,34.3,.4,0),x,y+1,'black_plastic',nd)
        anim(nd,'rotate',p.u,p.P(x,y+1,-25.),f'controls/engine-master-{n}',table=[[0,17.],[1,-17.]]); ctl(nd,f'controls/engine-master-{n}','toggle',f'ENG MASTER {n}')
        for j,(t,c,pr) in enumerate((('FIRE','RED',f'eng/{n}/fire'),('FAULT','AMBER',f'eng/{n}/fault'))): p.rect(x+k*(-26)-7,y-12+j*12,14,9,0x0D0F11,1); p.text(x+k*(-26),y-7.5+j*12,t,2.2,0x3A3E42,glow=False); p.lit(x+k*(-26),y-7.5+j*12,13,8,t,c,pr,.5,2,nd,.4)
    x=x0+W/2; p.rotary(x,y0+58,19,[(-50,'CRANK',-1),(0,'NORM',0),(50,'IGN\nSTART',1)],'controls/engine-start','Knob_EngStart',ts=2.3,lr=17.5,tip='ENG START selector',h=15); p.text(x,y0+27,'ENG START',2.3) if False else None
    # ECAM control panel
    y0=398.; H=88.; p.module(x0,y0,W,H,False); B=lambda x,y,t,pr=None,nm=None,w=15.5,h=9.,**k: p.btn(x0+x,y0+y,w,h,None,t,pr,None,name=nm,tip=t.replace('\n',' '),**k)
    B(18,10,'T.O\nCONFIG','controls/to-config','Pb_ToConfig',w=20,h=11,act='set',val=1); B(18,24,'C/L\nMENU','ecam/cl-menu','Pb_ClMenu',w=20,h=11,act='set',val=1); B(158,10,'EMER\nCANC','ecam/emer-canc','Pb_EmerCanc',w=20,h=11,act='set',val=1,face=0x7E1A17); B(158,24,'CLEAR','ecam/clr','Pb_Clr',w=20,h=11,act='set',val=1)
    p.pot(x0+44,y0+17,12.5,'controls/ewd-brightness','Knob_EwdBrt','EWD',lo=None,hi=None); p.pot(x0+132,y0+17,12.5,'controls/sd-brightness','Knob_SdBrt','SD',lo=None,hi=None)
    
    for yy,q,pr,nm,tp in((12,-1,'ecam/up','Pb_EcUp','Cursor up'),(24,1,'ecam/down','Pb_EcDown','Cursor down')): p.btn(x0+78,y0+yy,12,9,None,None,pr,None,name=nm,tip=tp,act='set',val=1); p.poly([(x0+78-2.3,y0+yy-q*1.6),(x0+78+2.3,y0+yy-q*1.6),(x0+78,y0+yy+q*2.)])
    B(98,18,'TICK','ecam/tick','Pb_EcTick',w=16,h=11,act='set',val=1)
    pg=(('ENG',1),('BLEED',2),('PRESS',3),('EL/AC',4),('EL/DC',5),('HYD',6),('C/B',15),('FUEL',7),('COND',8),('DOOR',9),('WHEEL',10),('F/CTL',11),('APU',12),('VIDEO',16))
    for i,(t,v) in enumerate(pg): nm='Pb_Sd_'+t.replace('/','_'); B(13+(i%7)*25,42+(i//7)*13,t,'controls/sd-page',nm,w=21,h=10.5,act='set',val=v); p.lit(x0+13+(i%7)*25,y0+42+(i//7)*13-3.4,14,1.7,'|','GREEN','controls/sd-page',v-.5 if v else 98,v+.5 if v else 99,nm,3.46,parent=nm)
    for i,(t,v,pr) in enumerate((('ALL',99,'controls/sd-page'),('MORE',1,'ecam/more'),('STS',14,'controls/sd-page'),('RCL\nLAST',1,'ecam/recall'),('RCL\nALL',2,'ecam/recall'),('ABN\nPROC',1,'ecam/abn-proc'))): B(17+i*28.4,75,t,pr,'Pb_Ec_'+t.replace('\n','_'),w=23,h=11.5,act='set',val=v)
    # surveillance panel (WXR / TAWS / TCAS)
    y0=488.; H=114.; p.module(x0,y0,W,H,True); p.text(x0+W/2,y0+6,'SURV',2.8); K=lambda x,y,l,pr,nm,cap=None,**k: p.btn(x0+x,y0+y,16,10,l,cap,'controls/surv-'+pr,('controls/surv-'+pr,.5,2),name='Pb_Surv_'+nm,tip=(cap or l).replace('\n',' '),ls=2.,**k)
    p.frame(x0+5,y0+13,80,48,'WXR'); p.pot(x0+22,y0+39,13,'controls/wxr-tilt','Knob_WxrTilt','ELEVN/TILT',lo=None,hi=None,rng=(-1,1)); p.pot(x0+44,y0+39,13,'controls/wxr-gain','Knob_WxrGain','GAIN',lo=None,hi=None); K(70,28,'AUTO','wxr-auto','WxrAuto'); K(70,46,'VD\nAZIM','vd-azim','VdAz')
    p.frame(x0+91,y0+13,80,48,'TAWS'); K(105,27,'TERR\nSYS','terr-off','Terr'); K(131,27,'GPWS','gpws-off','Gpws'); K(157,27,'G/S\nMODE','gs-off','Gs'); K(118,48,'FLAP\nMODE','flap-off','Flap'); K(145,48,'WXR\nOFF','wxr-off','WxrOff')
    p.frame(x0+5,y0+67,166,41,'TCAS / XPDR'); p.rotary(x0+36,y0+93,14,[(-75,'STBY',0),(-25,'ALT RPTG',1),(25,'TA',2),(75,'TA/RA',3)],'controls/tcas-mode','Knob_Tcas',ts=2.,lr=12.5,tip='TCAS / transponder mode'); p.rotary(x0+104,y0+93,14,[(-60,'NORM',0),(-18,'ABV',1),(22,'BLW',2),(62,'THRT',3)],'controls/tcas-range','Knob_TcasRange',ts=2.,lr=12.5,tip='TCAS display'); K(150,82,'IDENT','ident','Ident',side='b')
def aft(p):
    """rear part: parking brake, trims, pressure gauge, gravity extension, lights, door, RMP 3, printer"""
    y0=606.; p.module(6,y0,160,92,True); p.text(86,y0+7,'PARK BRK',3.); x,y=62.,y0+50.; p.c.drawCircle(x,y,30,p.paint(0x262C32)); p.circ(x,y,30,LEG,.4)
    for a,t in((-90,'OFF'),(0,'ON')): q=np.radians(a); p.text(x+24.5*np.sin(q),y-24.5*np.cos(q),t,3.)
    p.text(x,y+36.5,'PULL & TURN',2.2); nd='ParkBrakeHandle'; b=turned([(0,.2),(17,.2),(17,3),(15.5,4.5),(9,6),(9,14),(0,14)],40); g=prism(rr(15,40,6,n=7),13.,26.,bev=2.6); p.put(join([b,g]),x,y,'lever_black',nd); p.put(slab(2,13,25.9,26.3,.6,0,cy=11),x,y,'white_paint',nd); anim(nd,'rotate',-p.n,p.P(x,y),'controls/parking-brake',table=[[0,-90.],[1,0.]]); anim(nd,'translate',p.n,None,'controls/press/ParkBrakeHandle',factor=.006); ctl(nd,'controls/parking-brake','toggle','Parking brake')
    # triple pressure indicator
    gx,gy=128.,y0+40.; p.rect(gx-25,gy-25,50,50,0x0A0B0D,3); p.put(prism(rr(52,52,6,n=8),0,5,bev=1.2,holes=[[(23.5*np.cos(a),23.5*np.sin(a)) for a in np.linspace(0,2*np.pi,48,endpoint=False)]]),gx,gy,'black_plastic'); W=0xF2F2EC
    p.arc(gx,gy,20,-60,60,GRN,1.4); p.text(gx,gy-13,'ACCU PRESS',1.9,W); p.text(gx,gy+6,'BRAKES\nPSI x1000',1.7,W)
    for a in range(-60,61,20): q=np.radians(a); p.line([(gx+18*np.sin(q),gy-18*np.cos(q)),(gx+21*np.sin(q),gy-21*np.cos(q))],W,.5)
    for s in(-1,1):
        for a in np.linspace(110,160,5): q=np.radians(a*s); p.line([(gx+18*np.sin(q),gy-18*np.cos(q)),(gx+21*np.sin(q),gy-21*np.cos(q))],W,.45)
    for nm,pr,t,r in(('GaugeAccu','sys/brakes/accu-psi',[[0,-60.],[3000,0.],[5000,50.]],16),('GaugeBrkL','controls/brake-left',[[0,-160.],[1,-112.]],15),('GaugeBrkR','controls/brake-right',[[0,160.],[1,112.]],15)): p.put(prism([(-.5,-3),(.5,-3),(.25,r),(-.25,r)],1.2,1.6),gx,gy,'needle_white',nm); anim(nm,'rotate',-p.n,p.P(gx,gy),pr,table=t)
    p.put(turned([(0,1),(2.4,1),(2.4,2.4),(0,2.4)],20),gx,gy,'black_plastic'); p.put(Mesh(*(lambda q:(q.P,q.N,q.F))(prism([(23.6*np.cos(a),23.6*np.sin(a)) for a in np.linspace(0,2*np.pi,40,endpoint=False)],3.6,3.9))),gx,gy,'glass_instrument'); p.btn(128,y0+78,20,11,None,'ACCU\nREINFL','controls/accu-reinflate',name='Pb_AccuReinfl',tip='ACCU REINFLATE',act='set',val=1)
    # trims
    p.module(172,y0,176,92,True); p.frame(178,y0+8,62,78,'PITCH TRIM',th=2.4); p.toggle(200,y0+48,'controls/pitch-trim','Sw_PitchTrim',None,('NOSE\nDN','','NOSE\nUP'),(-1,0,1),tip='Pitch trim (left click: nose up, right click: nose down, hold)',ts=2.1,sz=.9,spring=True); 
    p.frame(246,y0+8,96,78,'RUD TRIM',th=2.4); p.text(262,y0+28,'NOSE\nL',2.2); p.text(312,y0+28,'NOSE\nR',2.2); p.arc(287,y0+50,19,-60,60,LEG,.6); p.knob(287,y0+50,26,'flute','Knob_RudTrim',h=15); anim('Knob_RudTrim','rotate',-p.n,p.P(287,y0+50),'controls/rudder-trim-deg',factor=6.); ctl('Knob_RudTrim','controls/rudder-trim-deg','drag','Rudder trim',range=[-20,20],step=.2); p.btn(327,y0+62,18,12,'RESET',None,'controls/rudder-trim-deg',name='Pb_RudReset',tip='RUD TRIM RESET',act='set',val=0,side='b')
    # right: gravity extension + cockpit lights
    p.module(354,y0,160,92,True); p.frame(360,y0+8,62,78,'L/G GRVTY',th=2.4)
    for i in range(7): p.poly([(364+i*8,y0+16),(368+i*8,y0+16),(364+i*8,y0+22),(360.+i*8,y0+22)],0xE2B01E,False)
    p.toggle(385,y0+52,'controls/gear-gravity','Sw_GrvtyExtn',None,('DOWN','OFF'),(1,0),tip='Landing gear gravity extension',ts=2.2); p.guard(385,y0+52,34,46,'yellow')
    p.frame(428,y0+8,80,78,'CKPT LT',th=2.4); p.pot(448,y0+36,13,'controls/light-panel','Knob_IntegLt','INTEG',lo=None,hi=None,tip='Integral panel lighting'); p.pot(486,y0+36,13,'controls/light-flood','Knob_FloodPed','FLOOD\nMAIN PNL',lo=None,hi=None,tip='Main panel flood light'); p.pot(448,y0+70,13,'controls/light-flood-ped','Knob_FloodMain','FLOOD PED',lo=None,hi=None,tip='Pedestal flood light'); p.toggle(484,y0+68,'controls/cockpit-door','Sw_CkptDoor','CKPT DOOR',('UNLOCK','NORM','LOCK'),(1,0,-1),tip='Cockpit door',ts=1.9,ls=1.9,sz=.62)
    y1=y0+96; p.module(6,y1,160,94,True); p.rect(14,y1+10,144,74,0x20252A,2); p.text(86,y1+18,'PRINTER',2.8); p.rect(30,y1+36,112,5,0x050607,1); p.put(prism(rr(116,9,2),0,2.4,bev=.6,holes=[rr(110,3.4,1.2)]),86,y1+38.5,'metal_dark'); p.put(slab(100,22,2.4,2.7,.5,0),86,y1+52,'paper'); 
    for i,t in enumerate(('SLEW','ALERT\nRESET','TEST')): p.btn(46+i*40,y1+75,22,10,None,t,None)
    p.module(172,y1,176,94,True); p.frame(178,y1+8,164,80,'STOWAGE',th=2.4); p.put(slab(150,58,0,3,5,1.),260,y1+50,'panel_plain'); p.put(slab(34,9,2.8,4.2,3,.6),260,y1+72,'black_plastic')
    p.module(354,y1,160,94,True); p.frame(360,y1+8,148,80,'INTERPHONE',th=2.4); handset(p,434,y1+50)
def handset(p,x,y):
    s=[]
    for t in np.linspace(0,1,31): e=np.abs(t-.5)*2; q=rr(22+16*np.clip((e-.62)/.3,0,1)**.8,13+7*np.clip((e-.6)/.3,0,1),5.,n=6)*(1-.35*np.clip((e-.93)/.07,0,1)**2); s.append(np.c_[np.full(len(q),(t-.5)*132),q[:,0],q[:,1]+13-6*np.sin(np.pi*t)*-1])
    p.put(sweep(np.array(s),None),x,y,'lever_black')
def build():
    U=np.array([0,1.,0]); p=Panel('pedestal',PED_O,U,PED_V,PW,PH,6.,rough=.52); p.c.clear(skia.Color(*rgb(0x2A3036)))
    p.rect(0,0,PW,PH,0x2A3036)
    for x0,s,f in((6.,-1,'L'),(364.,1,'R')): p.rect(x0,6,150,292,PAN,2); kccu(p,x0,s,f)
    for a in((6,452,160,150),(354,452,160,150),(172,304,176,92),(172,398,176,88),(172,488,176,114),(6,304,160,144),(354,304,160,144),(6,606,160,92),(172,606,176,92),(354,606,160,92),(6,702,160,94),(172,702,176,94),(354,702,160,94)): p.rect(*a,PAN,2)
    thrust(p); rmp(p,6.,304.,1,160,144); rmp(p,354.,304.,2,160,144); centre(p); side_levers(p); aft(p); return p
