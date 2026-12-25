"""Centre pedestal: two keyboard and cursor control units, quadrant with four thrust levers, radio panels, engine masters, ECAM control panel, speed brake, surveillance, flaps, brake, trims, printer."""
from kit import *
PW,PH=PED_W,PED_H; KW=173.; KH=246.; QX0,QX1=175.,361.; RY=253.; CX=PW/2
def label_quad(p,ax,ay,w,h):
    """rectangle that shows the panel art around (ax,ay) mm, to be moved anywhere"""
    m=flat_rect(w,h,0.); f=p.k/p.W; g=p.k/p.H; m.UV=np.array([((ax+x)*f,(ay-y)*g) for x,y,_ in m.P]); return m
def kccu(p,x0,side,s):
    """keyboard and cursor control unit; keys on the page row call the MFD pages of that side"""
    W,H=KW,KH; p.module(x0,4,W,H,False,z=0.); [p.screw(x0+a,4+b,r=1.9) for a in(4.4,W-4.4) for b in(4.4,H-4.4)]; mf=f'controls/mfd-{s}-page'
    def k(x,y,t='',w=11.6,h=9.6,th=2.4,pr=None,val=None,tip=None,face=KEY,act='set'):
        nm=(f'Kc_{s}_'+(tip or t).replace('\n','_').replace(' ','_').replace('/','sl')) if pr else None; p.key(x,y,w,h,2.8,face=face,well=.5,r=1.4,node=nm); L=t.split('\n')
        if t: p.text(x,y,t,min(th,(w-1.6)/max(len(q) for q in L)/.62)/p.ts,LEG)
        if pr: anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,pr,act,'KCCU '+(tip or t).replace('\n',' '),value=val)
    X=lambda i: x0+12.+i*14.9; r0,r1,r2,r3,r4=4+10.,4+22.,4+36.,4+48.5,4+61.
    k(X(0),r0,'ESC',pr=mf,val=0,tip='ESC'); mk,mc=f'controls/mfd-key-{s}',f'controls/mfd-click-{s}'; k(X(0),r1,'CLR\nINFO',pr=mk,val=4,tip='CLR INFO')
    ax,ay=X(2),(r0+r1)/2
    for dx,dy,t,v in((0,-7.4,'up',1),(-10.4,0,'left',None),(10.4,0,'right',None),(0,7.4,'down',2)):
        nm=f'Kc_{s}_{t}'; p.c.drawCircle(ax+dx,ay+dy,5.2,p.paint(0x101214)); p.put(turned([(0,-.5),(4.6,-.5),(4.6,2.2),(4.,2.7),(0,2.7)],22),ax+dx,ay+dy,'black_plastic',nm if v else None); q={'left':[(-2.2,0),(1.3,-2),(1.3,2)],'right':[(2.2,0),(-1.3,2),(-1.3,-2)],'up':[(0,-2.2),(2,1.3),(-2,1.3)],'down':[(0,2.2),(-2,-1.3),(2,-1.3)]}[t]; p.put(prism([(a,-b) for a,b in q][::-1] if t in('up','down') else [(a,-b) for a,b in q][::-1],2.7,2.76),ax+dx,ay+dy,'white_paint',nm if v else None)
        if v: anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,mk,'set','KCCU: '+t,value=v)
    for i,(t,v) in enumerate((('DIR',7),('PERF',2),('INIT',8),('NAV\nAID',5),('MAIL\nBOX',6))): k(X(4+i*1.25),r0,t,w=15.6,pr=mf,val=v)
    for i,(t,v) in enumerate((('F-PLN',1),('DEST',10),('SEC\nINDEX',9),('SURV',4),('ATC\nCOM',11))): k(X(4+i*1.25),r1,t,w=15.6,pr=mf,val=v)
    k(X(10)+3.2,r1,'ND',w=9.6)
    for i,ch in enumerate('QWERTYUIOP'): k(X(i),r2,ch,th=3.8)
    k(X(10),r2,'BKSP',th=2.)
    for i,ch in enumerate('ASDFGHJKL'): k(X(i)+5.,r3,ch,th=3.8)
    k(X(9)+8.,r3,'',w=17.)
    for i,ch in enumerate('/ZXCVBNM'): k(X(i),r4,ch,th=3.8)
    k(X(8),r4,'SP',th=2.6); k(X(9)+7.5,r4,'ENT',w=20.,face=0x2E3134,th=3.,pr=mk,val=3)
    # numeric keys on the inboard side, hand rest with trackball and wheel on the outboard side
    nx=x0+(W-46 if side<0 else 14.); 
    for r,row in enumerate(('123','456','789','.0±')):
        for i,ch in enumerate(row): xx,yy=nx+i*14.4,4+77.+r*13.; p.c.drawCircle(xx,yy,6.2,p.paint(0x101214)); p.c.drawCircle(xx,yy,5.6,p.paint(KEY)); p.put(turned([(0,-.5),(5.4,-.5),(5.4,2.3),(4.8,2.8),(0,2.8)],24),xx,yy); p.text(xx,yy,ch if ch!='±' else '+/-',3.8 if ch!='±' else 2.4)
    k(nx+3.,4+129.5,'',w=17.); k(nx+25.6,4+129.5,'',w=17.); fr=x0+(5 if side<0 else 60.); p.rect(fr,72,108,174,PAN_D,3.); p.rect(fr,72,108,174,LEG,3.,.4,True)
    k(x0+(12. if side<0 else W-12.),82.,'ESC',w=11.,h=8.); k(x0+(12. if side<0 else W-12.),93.,'KBD',w=11.,h=8.)
    for i,(l,nm) in enumerate((('KBD','Sw_Kbd_'+s),('CCD','Sw_Ccd_'+s))): tx=nx+2.+i*25.; p.toggle(tx,4+164.,f'controls/{l.lower()}-off-{s}',nm,None,('',''),(0,1),tip=f'{l} ON / OFF',sz=.6); p.text(tx,4+149.,l,2.); p.text(tx-7.5,4+158.,'ON',1.7,al='r'); p.text(tx-7.5,4+170.,'OFF',1.7,al='r')
    hx,hy=fr+54.,164.; g=np.linspace(0,1,37); a=np.linspace(-1,1,35); A,T_=np.meshgrid(a,g,indexing='ij'); hz=2+43*np.sin(np.clip(T_*1.25+.10,0,1)*np.pi/2)**1.3*np.sqrt(np.clip(1-.93*np.abs(A)**2.6,0,1))-30*np.clip((T_-.70)/.30,0,1)**2.2
    wd=45*(.84+.16*np.sin(np.clip(T_*1.1,0,1)*np.pi))*(1-.24*np.clip((T_-.8)/.2,0,1)**2); P=np.stack([A*wd,62-T_*128,np.maximum(hz,.4)],-1); m=grid(P); m=m if m.N[:,2].mean()>0 else m.flip(); parts=[m]
    for e in(P[0],P[-1],P[:,0],P[:,-1]): parts.append(grid(np.concatenate([e,e*[1,1,0]]).reshape(2,-1,3),out=np.array([0,0,0.])))
    p.put(join(parts),hx,hy,'hand_rest'); ty=hy-54.; p.put(ellipsoid((0,0,6.),(14.5,14.5,14.5),32,16),hx,ty,'trackball',f'Trackball_{s}'); ctl(f'Trackball_{s}',mc,'set','KCCU: select the marked item',value=1); p.put(turned([(14.8,6),(19,5),(19,10.),(17.4,11.6),(15.2,10.6),(14.8,6)],40),hx,ty,'black_plastic')
    p.put(turned([(0,-3.),(9,-3.),(9.6,-2.2),(9.6,2.2),(9,3.),(0,3.)],32).xf(rot((0,1,0),90),(0,0,6)),hx-side*34,ty+10,'rubber_black',f'KccuWheel_{s}'); anim(f'KccuWheel_{s}','rotate',-p.u,p.P(hx-side*34,ty+10)+p.n*.006,f'controls/mfd-wheel-{s}',factor=18.); ctl(f'KccuWheel_{s}',f'controls/mfd-wheel-{s}','drag','KCCU: wheel (scroll)',range=[-200,200],step=1); p.put(join([slab(12,18,2,11,3,1.2,cx=d*27,cy=2) for d in(-1,1)]),hx,ty,'black_plastic')
def quadrant(p):
    """thrust quadrant: curved housing with the detent scale and four levers, reverse levers on the inner engines, instinctive disconnect buttons outside"""
    y0=118.; pz=-52.; R=128.; tl=[(-1.,-27.),(0.,-9.),(.70,15.),(.85,21.),(1.,30.)]; hy=np.sqrt(R*R-pz*pz)-.6; p.rect(QX0,4,QX1-QX0,246,PAN,2.); p.module(QX0,4,QX1-QX0,246,False); [p.screw(a,b,r=2.) for a in(QX0+5,QX1-5) for b in(244,)]
    th=np.linspace(-np.arcsin(hy/R),np.arcsin(hy/R),56); yy=lambda a: -R*np.sin(a); xa,xb=CX-75.,CX+75.
    def cover(a,b,r,mat=None,side=True):
        P=np.array([[[x-CX,r*np.sin(t),pz+r*np.cos(t)] for t in th] for x in(a,(a+b)/2,b)]); m=grid(P); m=m if (m.P*m.N)[:,2].mean()>0 else m.flip(); p.put(m,CX,y0,mat)
        if side:
            for x,s in((a,-1),(b,1)): e=np.array([[[x-CX,r*np.sin(t),pz+r*np.cos(t)] for t in th],[[x-CX,r*np.sin(t),-3.] for t in th]]); q=grid(e); q=q if q.N[:,0].mean()*s>0 else q.flip(); p.put(q,CX,y0,'panel_plain')
    cover(QX0+3,xa,R); cover(xb,QX1-3,R); cover(xa-.5,xb+.5,R-5.,'black_plastic',False)
    for i in range(5): x=xa+4+i*(150-8)/4; e=np.array([[[x+d-CX,(R-1.)*np.sin(t),pz+(R-1.)*np.cos(t)] for t in th] for d in(-3.6,3.6)]); q=grid(e); p.put(q if (q.P*q.N)[:,2].mean()>0 else q.flip(),CX,y0,'metal_dark'); [p.put((lambda g: g if g.N[:,0].mean()*s>0 else g.flip())(grid(np.array([[[x+s*3.6-CX,r*np.sin(t),pz+r*np.cos(t)] for t in th] for r in(R-1.,R-6.)]))),CX,y0,'metal_dark') for s in(-1,1)]
    ypos=lambda t: y0-R*np.sin(np.radians(np.interp(t,*zip(*tl))))
    for s,ex in((-1,(QX0+3+xa)/2),(1,(QX1-3+xb)/2)):
        q=ex+s*3.; 
        for t,l,h in((1.,'TO\nGA',2.),(.85,'FLX\nMCT',1.8),(.70,'CL',2.3),(0.,'0',3.2)): y=ypos(t); p.line([(ex-s*5.6,y),(ex-s*1.4,y)],LEG,.7); p.text(q-s*0,y,l,h)
        p.line([(ex-s*5.6,ypos(1.)),(ex-s*5.6,ypos(0.))],LEG,.6); y=ypos(.35)
        for i,ch in enumerate('A/THR'): p.text(ex,y-10+i*4.6,ch,2.4)
        p.poly([(ex-s*5.6,ypos(-.10)),(ex-s*1.6,ypos(-1.)),(ex-s*5.6,ypos(-1.))]); p.text(ex+s*1.4,(ypos(-.3)+ypos(-1))/2,'REV',2.)
    piv=lambda x: p.P(x,y0,pz); LG=208.                                                                   # lever length to the grip axis
    for n in range(1,5):
        dx=(n-2.5)*36.; x=CX+dx; nd=f'ThrustLever{n}'; ax,ay=CX-54+(n-1)*36,30.; p.rect(ax-9,ay-9,18,18,0x17191B); p.text(ax,ay,str(n),7.6)       # number, hidden below the housing, shown on the arm
        put=lambda m,mat,node=nd,par=None: p.put(m,x,y0,mat,node,parent=par); put(slab(8,46,pz+30,pz+R+6,2,.6),'metal_dark')
        sec=[]
        for t in np.linspace(0,1,14): z=pz+R+3+t*(LG-R-9.); w=31.-3.*t; d=46-26*t; q=rr(w,d,2.4+2*t,n=5); sec.append(np.c_[q,np.full(len(q),z)])
        put(sweep(np.array(sec),None),'lever_satin'); f=label_quad(p,ax,ay,15,15); a0=np.degrees(np.arctan2(13.,LG-R-9.)); z1=pz+R+3+.42*(LG-R-9.); put(f.xf(rot((1,0,0),90-a0),(0,-(46-26*.42)/2-.35,z1)),p.mat)
        z=pz+LG; g=[(0,-17.2),(12.6,-17.2),(15.,-16.),(15.8,-13.8),(15.8,-11.8),(14.4,-10.8),(14.,0),(14.4,10.8),(15.8,11.8),(15.8,13.8),(15.,16.),(12.6,17.2),(0,17.2)]; put(turned(g,48).xf(rot((0,1,0),90),(0,0,z)),'lever_black'); put(slab(17,13,-2.,.9,5,.5).xf(rot((1,0,0),-14),(0,3.,z+14.)),'lever_black')
        if n in(1,4):
            s=-1 if n==1 else 1; put(turned([(0,0),(14.,0),(13.4,5),(10.6,11),(8.,16),(7.4,17.2),(0,17.2)],44).xf(rot((0,1,0),90*s),(s*16.6,0,z)),'lever_black'); b=f'Pb_AthrDisc{1 if n==1 else 2}'; put(turned([(0,0),(5.6,0),(5.6,2.6),(4.6,3.8),(0,4.)],26).xf(rot((0,1,0),90*s),(s*33.6,0,z)),'red_plastic',b,nd); ctl(b,'ap/cmd/athr-disconnect','set','A/THR instinctive disconnect',value=1); anim(b,'translate',-s*p.u,None,'controls/press/'+b,factor=.002)
        else:                                                                                             # reverse lever
            rv=f'ReverserLever{n}'; h=(0,10.,z-14.); arm=[slab(5.,46,-2.2,2.2,1.6,.6).xf(rot((1,0,0),58),(sx*9.,22.,z+4.)) for sx in(-1,1)]; bar=turned([(0,-15.6),(9.4,-15.6),(11.2,-13.6),(11.2,-10.4),(9.8,-9.4),(9.8,9.4),(11.2,10.4),(11.2,13.6),(9.4,15.6),(0,15.6)],36).xf(rot((0,1,0),90),(0,35.,z+24.)); put(join([*arm,bar]),'lever_black',rv,nd); anim(rv,'rotate',p.u,p.P(x,y0-h[1],h[2]),f'controls/tla-{n}',table=[[-1,42.],[-.05,42.],[0,0.]])
        anim(nd,'rotate',p.u,piv(x),f'controls/tla-{n}',table=[[a,-b] for a,b in tl]); ctl(nd,f'controls/tla-{n}','drag',f'Thrust lever {n}'+('' if n in(2,3) else ' (no reverser)'),range=[-1 if n in(2,3) else 0,1],detents=[0,.7,.85,1.])
def rmp(p,x0,y0,n,W=158.,H=194.,props=None,scale=1.):
    """radio management panel: LCD, page keys above it, line keys at both sides, round keypad, volume knobs"""
    p.module(x0,y0,W,H,True,holes=[(x0+W/2,y0+52,102,51)]); cx=x0+W/2; p.lcd(cx,y0+52,102,51,f'RMP_{n}',(768,384)); s=f'controls/rmp{props or n}-'; t0=f'RMP {n}'; T=lambda x,y,w,h,cap,pr,nm,tip,**k: p.btn(x0+x,y0+y,w,h,None,cap,pr,None,name=nm,tip=tip,**k)
    for x,t in((20,'VHF'),(41,'HF'),(62,'TEL'),(84,'SQWK'),(117,'MENU'),(138,'NAV')): T(x,17,18.5,9,t,s+t.lower(),f'Rmp{n}_{t}',f'{t0} {t}')
    for i in range(3):
        for a,b in((12.5,'L'),(W-12.5,'R')): y=36+i*16; T(a,y,11,9.4,None,s+f'lsk{i+1}',f'Rmp{n}_{b}{i+1}',f'{t0} line {i+1}'); p.line([(x0+a-2.6,y0+y),(x0+a+2.6,y0+y)],LEG,.7)
    T(12.5,84,11,9.4,'MSG\nCLR',s+'key',f'Rmp{n}_MsgClr',f'{t0} clear',act='set',val=12)
    for i,ch in enumerate('123456789.0C'):
        xx,yy=x0+92+(i%3)*14.6,y0+96+(i//3)*14.4; nm=f'Rmp{n}_K{i}'; p.c.drawCircle(xx,yy,6.6,p.paint(0x101214)); p.c.drawCircle(xx,yy,5.9,p.paint(KEY)); p.put(turned([(0,-.5),(5.8,-.5),(5.8,2.5),(5.2,3.),(0,3.)],24),xx,yy,None,nm); p.text(xx,yy,ch if ch!='C' else 'CLR',4. if ch!='C' else 2.); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,s+'key','set',f'{t0} key '+(ch if ch!='C' else 'CLR'),value=i+1)
    p.rotary(x0+W-18,y0+165,11,[(-50,'ON',0),(50,'OFF',1)],s+'off',f'Knob_Rmp{n}_Off',style='black',ts=1.7,lr=9.5,tip=f'{t0} ON / OFF',h=11.)
    for i,t in enumerate(('VHF1','HF1','VHF2','HF2','VHF3','INT','CAB','PA')):
        x=x0+(18+(i//2)*0+(i%2)*34 if i<6 else 18+(i-6)*34); y=y0+(101+(i//2)*22 if i<6 else 169); x+=0; k=t.lower(); nm=f'Rmp{n}_Vol_{t}'; p.text(x,y-8.6,t,1.7); p.knob(x,y+.6,8.6,'black',nm,h=11.); anim(nm,'rotate',-p.n,p.P(x,y+.6),s+'vol-'+k,table=[[0,-135.],[1,135.]]); anim(nm,'translate',-p.n,None,s+'rx-'+k,factor=.0016); ctl(nm,s+'vol-'+k,'drag',f'{t0} {t}: listen (push) and volume (scroll)',range=[0,1],step=.05,push=s+'rx-'+k)
        bx=x+13.5; p.key(bx,y,9.,9.,2.4,well=.5); p.lit(bx,y,8.,3.,'|','GREEN',s+'rx-'+k,.5,2,nm,2.46)
    p.text(x0+110,y0+165,'VOICE',1.7); p.key(x0+110,y0+172,15,8,2.6,well=.5); [(p.key(x0+88+i*0,y0+162+i*12,11,9,2.6,well=.5),p.text(x0+88,y0+162+i*12,('▲','▼')[i],3.)) for i in(0,1)]
def slot(p,x,y0,y1,w=14.):
    L=y1-y0; p.put(prism(rr(w+9,L+12,5),0,2.2,bev=.6,holes=[rr(w,L,4)]),x,(y0+y1)/2,'du_light'); p.put(slab(w,L,.1,.3,4,0),x,(y0+y1)/2,'brush_seal')
def masters(p,x0,y0,W=216.,H=82.):
    """engine master levers 1 to 4, each in its own bay between guard fins"""
    p.module(x0,y0,W,H,True); cx=x0+W/2; p.text(cx,y0+H-5.,'ENG MASTER',2.6)
    f=[(0,0),(56,0),(52,3),(6,31),(0,33)]; R=np.array([[0,0,1.],[-1.,0,0],[0,1.,0]])
    for x in(cx-103,cx-51.5,cx,cx+51.5,cx+103): p.put(prism(f,-1.6,1.6,bev=.5).xf(R),x,y0+5,'panel_plain')
    p.put(prism(rr(210,3.4,1.),0,33.,bev=.8),cx,y0+5.4,'panel_plain')
    for n in range(1,5):
        x=cx+(n-2.5)*51.5; y=y0+44.; slot(p,x,y-14,y+15,9.); p.text(x+15,y-13,'ON',2.2); p.text(x+15.5,y+14,'OFF',2.2); p.text(x-15,y+24,str(n),3.4); nd=f'EngMaster{n}'; ax,ay=x-14,y-14; art=(CX-54+(n-1)*36,62.); p.rect(art[0]-12,art[1]-12,24,24,0x121416); p.rect(art[0]-10.4,art[1]-10.4,20.8,20.8,LEG,1.2,.5,True); p.text(art[0],art[1]+6.4,str(n),4.)
        p.put(slab(6,8,-8,20,1.6,.6),x,y,'metal',nd); p.put(prism(rr(23,22,2.),19.,27.,bev=1.),x,y,'black_plastic',nd); p.put(label_quad(p,*art,21.6,20.6).xf(np.eye(3),(0,0,27.03)),x,y,p.mat,nd)
        for t,c,pr,dy in(('FIRE','RED',f'eng/{n}/fire',5.6),('FAULT','AMBER',f'eng/{n}/fault',.6)): u=LIT.cell(t,c,17.,4.6); m=flat_rect(17.,4.6,27.08); m.UV=u; q=f'Lit_{nd}_{t}'; p.put(m.xf(np.eye(3),(0,dy,0)),x,y,'legend_lit',q,parent=nd); anim(q,'visible',prop=pr,min=.5,max=2)
        anim(nd,'rotate',p.u,p.P(x,y,-25.),f'controls/engine-master-{n}',table=[[0,15.],[1,-15.]]); ctl(nd,f'controls/engine-master-{n}','toggle',f'ENG MASTER {n}')
def ecp(p,x0,y0,W=216.,H=110.):
    """ECAM control panel"""
    p.module(x0,y0,W,H,True); B=lambda x,y,t,pr=None,nm=None,w=16.,h=9.6,**k: p.btn(x0+x,y0+y,w,h,None,t,pr,None,name=nm,tip=k.pop('tip',(t or '').replace('\n',' ')),**k)
    B(35,11,'T.O\nCONFIG','controls/to-config','Pb_ToConfig',act='set',val=1); B(59,11,'C/L','ecam/cl-menu','Pb_ClMenu',act='set',val=1); B(87,11,None,'ecam/tick','Pb_EcTick',act='set',val=1,tip='Validate item'); B(111,11,None,'ecam/tick','Pb_EcTick2',act='set',val=1,tip='Validate item'); B(147,11,'ABN\nPROC','ecam/abn-proc','Pb_Ec_ABN_PROC',act='set',val=1); B(178,12,'EMER\nCANC','ecam/emer-canc','Pb_EmerCanc',w=17,h=13,act='set',val=1,face=0x8E1A16); p.guard(x0+178,y0+12,22,18,'black')
    for x in(87,111): p.line([(x0+x-2.6,y0+11),(x0+x-.6,y0+13.2),(x0+x+2.8,y0+8.6)],LEG,.8)
    pg=(('ENG',1,16,26),('BLEED',2,35,26),('PRESS',3,54,26),('EL/AC',4,73,26),('FUEL',7,125,26),('HYD',6,146,26),('C/B',15,196,31),('APU',12,16,38),('COND',8,35,38),('DOOR',9,54,38),('EL/DC',5,73,38),('WHEEL',10,125,38),('F/CTL',11,146,38),('ALL',99,196,44),('VIDEO',16,73,52),('STS',14,99,54))
    for x,y,w,h in((5.4,19.6,78,25.6),(113.4,19.6,44,25.6),(185,23.6,22,27)): p.rect(x0+x,y0+y,w,h,0x32373C,2.,.5)
    for t,v,x,y in pg: nm='Pb_Sd_'+t.replace('/','_'); B(x,y,t,'controls/sd-page',nm,act='set',val=v,tip='SD page '+t if t not in('ALL','STS') else t); p.lit(x0+x,y0+y-3.2,11,1.5,'|','GREEN','controls/sd-page',v-.5 if v<99 else 98,v+.5,nm,3.46,parent=nm)
    for yy,q,pr,nm,tp in((26,-1,'ecam/up','Pb_EcUp','Cursor up'),(39,1,'ecam/down','Pb_EcDown','Cursor down')): B(99,yy,None,pr,nm,w=13,act='set',val=1,tip=tp); p.poly([(x0+99-2.4,y0+yy-q*1.6),(x0+99+2.4,y0+yy-q*1.6),(x0+99,y0+yy+q*2.2)])
    for x,y,t,pr,v,nm in((16,54,'CLEAR','ecam/clr',1,'Pb_Clr'),(196,58,'CLEAR','ecam/clr',1,'Pb_Clr2'),(42,54,'RCL\nLAST','ecam/recall',1,'Pb_Ec_RCL_LAST'),(125,54,'MORE','ecam/more',1,'Pb_Ec_MORE'),(146,54,'RCL','ecam/recall',2,'Pb_Ec_RCL')): B(x,y,t,pr,nm,act='set',val=v)
    p.line([(x0+6,y0+66),(x0+W-6,y0+66)],LEG,.35); p.pot(x0+60,y0+89,14,'controls/video-brightness','Knob_Video','VIDEO',lo=None,hi=None,tip='VIDEO brightness'); p.pot(x0+125,y0+89,14,'controls/ewd-brightness','Knob_EwdBrt','EWD DU',lo='OFF',hi='BRT',tip='E/WD brightness'); p.pot(x0+180,y0+89,14,'controls/sd-brightness','Knob_SdBrt','SD DU',lo='OFF',hi='BRT',tip='SD brightness')
def levers(p,x0,x2,y0,W=140.,H=121.):
    """speed brake lever (left) and flap lever (right)"""
    ya,yb=y0+24,y0+104; ym=(ya+yb)/2; ang=lambda t: np.degrees(np.arctan2((yb-ya)*(t-.5),150.)); p.module(x0,y0,W,H,True); x=x0+88; p.text(x0+36,y0+58,'SPEED\nBRAKE',2.8); slot(p,x,ya-4,yb+6,11.)
    for t,l in((0.,'RET'),(.5,'1/2'),(1.,'FULL')):
        y=ya+(yb-ya)*t
        for s in(-1,1): p.line([(x+s*11,y),(x+s*17,y)],LEG,.7); p.text(x+s*19,y,l,2.6,al='l' if s>0 else 'r')
    for s in(-1,1): p.line([(x+s*14,ya),(x+s*14,yb)],LEG,.45)
    p.rect(x-23,y0+6,46,8,0x20252A,1.); p.rect(x-23,y0+6,46,8,LEG,1.,.35,True); p.text(x,y0+10,'GND SPLRS ARMED',2.1); p.lit(x-38,y0+10,22,6,'ARMED','GREEN','controls/spoilers-armed',.5,2,'SpeedbrakeLever',.4)
    piv=p.P(x,ym,-150.); nd='SpeedbrakeLever'; grip=[]
    for t in np.linspace(0,1,15): q=rr(18+16*np.sin(t*np.pi*.62),22+20*np.sin(t*np.pi*.7),8+4*t,n=7)*(1 if t<.82 else 1-.42*((t-.82)/.18)**2); grip.append(np.c_[q[:,0],q[:,1]+5*t,np.full(len(q),44+t*26)])
    p.put(slab(5.,13,-20,48,1.6,.8),x,ym,'metal',nd); p.put(sweep(np.array(grip),None),x,ym,'lever_black',nd); anim(nd,'rotate',p.u,piv,'controls/speedbrake',table=[[0,ang(0)],[1,ang(1)]]); anim(nd,'translate',p.n,None,'controls/spoilers-armed',factor=.010); ctl(nd,'controls/speedbrake','drag','Speed brake lever (pull up / right-click to arm the ground spoilers)',range=[0,1],detents=[0,.5,1.],alt='controls/spoilers-armed')
    x0=x2; p.module(x0,y0,W,H,True); x=x0+62; p.text(x0+114,y0+58,'FLAPS',2.8); slot(p,x,ya-4,yb+6,11.)
    for i,l in enumerate(('0','1','2','3','FULL')):
        y=ya+(yb-ya)*i/4
        for s in(-1,1): p.line([(x+s*11,y),(x+s*17,y)],LEG,.7); p.text(x+s*20,y,l,3.6 if i<4 else 2.6,al='l' if s>0 else 'r')
    nd='FlapLever'; g=[]
    for t in np.linspace(0,1,13): q=rr(26+10*np.sin(t*np.pi*.7),16+16*np.sin(t*np.pi*.66),7+3*t,n=7)*(1 if t<.8 else 1-.36*((t-.8)/.2)**2); g.append(np.c_[q[:,0],q[:,1]+3*t,np.full(len(q),46+t*22)])
    p.put(slab(5.,13,-20,50,1.6,.8),x,ym,'metal',nd); p.put(sweep(np.array(g),None),x,ym,'lever_black',nd); p.put(slab(18,1.6,68,68.5,.6,0,cy=3),x,ym,'white_paint',nd); anim(nd,'rotate',p.u,p.P(x,ym,-150.),'controls/flaps',table=[[i,ang(i/4)] for i in range(5)]); ctl(nd,'controls/flaps','drag','Flap lever',range=[0,4],step=1)
def surv(p,x0,y0,W=166.,H=121.):
    """weather radar, TAWS, transponder and TCAS"""
    p.module(x0,y0,W,H,True)
    for i,(xx,sd) in enumerate(((x0+22,'CAPT'),(x0+W-22,'F/O'))):
        p.text(xx,y0+7,'WXR',2.4); sfx='' if i==0 else 'R'
        for j,(l,pr,rg,tp) in enumerate((('ELEVN','controls/wxr-tilt',(-1,1),'WXR elevation / tilt'),('GAIN','controls/wxr-gain',(-1,1),'WXR gain'),('VD AZIM','controls/surv-vd-azim',(-60,60),'Vertical display: degrees left / right of the track'))): p.pot(xx,y0+26+j*33,12.5,pr,f'Knob_Wxr{l.replace(" ","")}{sfx}',l,lo=None,hi=None,tip=tp+' ('+sd+' side)',rng=rg); controls[-1]['step']=5. if j==2 else .05
    a=x0+44; p.line([(a,y0+6),(a,y0+H-6)],LEG,.35); p.line([(x0+W-44,y0+6),(x0+W-44,y0+H-6)],LEG,.35); cx=x0+W/2; K=lambda x,y,cap,pr,vals,lit,nm,tip,w=15.,h=10.: (p.btn(x,y,w,h,None,cap,pr,lit,name=nm,tip=tip),controls[-1].update(values=vals) if vals else None)
    p.text(cx,y0+7,'TCAS',2.4); K(cx-20,y0+18,'ABV','controls/tcas-range',[0,1],('controls/tcas-range',.5,1.5),'Pb_TcasAbv','TCAS: traffic above'); K(cx,y0+18,'BLW','controls/tcas-range',[0,2],('controls/tcas-range',1.5,2.5),'Pb_TcasBlw','TCAS: traffic below'); K(cx+20,y0+18,'TA','controls/tcas-mode',[3,2],('controls/tcas-mode',1.5,2.5),'Pb_TcasTa','TCAS: TA only')
    p.line([(a+3,y0+28),(x0+W-47,y0+28)],LEG,.35); p.text(cx,y0+34,'G/S MODE',2.1); K(cx,y0+44,'OFF','controls/surv-gs-off',None,('controls/surv-gs-off',.5,2),'Pb_Surv_Gs','TAWS glideslope mode off'); p.guard(cx,y0+44,20,15,'black'); K(cx-24,y0+44,'GPWS','controls/surv-gpws-off',None,('controls/surv-gpws-off',.5,2),'Pb_Surv_Gpws','TAWS: GPWS off'); K(cx+24,y0+44,'FLAP','controls/surv-flap-off',None,('controls/surv-flap-off',.5,2),'Pb_Surv_Flap','TAWS: flap mode off')
    p.line([(a+3,y0+55),(x0+W-47,y0+55)],LEG,.35); p.text(cx-20,y0+62,'WXR\nTAWS',2.); p.text(cx+20,y0+62,'XPDR\nTCAS',2.)
    K(cx-20,y0+76,'SYS1','controls/surv-wxr-off',None,('controls/surv-wxr-off',-1,.5),'Pb_Surv_WxrSys1','WXR/TAWS system 1: weather radar on / off'); K(cx-20,y0+89,'SYS2','controls/surv-terr-off',None,('controls/surv-terr-off',-1,.5),'Pb_Surv_WxrSys2','WXR/TAWS system 2: terrain function on / off'); K(cx+20,y0+76,'SYS1','controls/tcas-mode',[3,0],('controls/tcas-mode',.5,4),'Pb_Surv_XpdrSys1','XPDR/TCAS system 1: on / standby'); K(cx+20,y0+89,'SYS2','controls/tcas-mode',[3,1],('controls/tcas-mode',.5,1.5),'Pb_Surv_XpdrSys2','XPDR/TCAS system 2: transponder with altitude reporting only')
    K(cx-20,y0+108,'WXR\nAUTO','controls/surv-wxr-auto',None,('controls/surv-wxr-auto',.5,2),'Pb_Surv_WxrAuto','WXR automatic tilt'); K(cx+20,y0+108,'IDENT','controls/surv-ident',None,None,'Pb_Surv_Ident','XPDR IDENT')
def aft(p,x0,x1,x2,y0):
    """parking brake and lights, trims, recorders and door; printer, stowage, interphone"""
    H=112.; p.module(x0,y0,140,H,True); x,y=x0+40.,y0+46.; p.text(x,y0+8,'PARK BRK',2.7); p.c.drawCircle(x,y,27,p.paint(0x2E3338)); p.circ(x,y,27,LEG,.4)
    for a,t in((-90,'OFF'),(0,'ON')): q=np.radians(a); p.text(x+22.5*np.sin(q),y-22.5*np.cos(q),t,2.7)
    p.text(x,y+33,'PULL & TURN',2.); nd='ParkBrakeHandle'; b=turned([(0,.2),(16,.2),(16,3),(14.5,4.5),(9,6),(9,14),(0,14)],40); g=prism(rr(14,40,6,n=7),13.,27.,bev=2.6); p.put(join([b,g]),x,y,'lever_black',nd); p.put(slab(2,13,26.9,27.3,.6,0,cy=11),x,y,'white_paint',nd); anim(nd,'rotate',-p.n,p.P(x,y),'controls/parking-brake',table=[[0,-90.],[1,0.]]); anim(nd,'translate',p.n,None,'controls/press/ParkBrakeHandle',factor=.006); ctl(nd,'controls/parking-brake','toggle','Parking brake')
    p.line([(x0+76,y0+6),(x0+76,y0+H-6)],LEG,.35)
    for i,(xx,yy,l,pr,nm,tp) in enumerate(((94,26,'INTEG LT','light-panel','Knob_IntegLt','Integral panel lighting'),(122,26,'MAIN PNL\nFLOOD','light-flood','Knob_FloodMain','Main panel flood light'),(94,64,'PED\nFLOOD','light-flood-ped','Knob_FloodPed','Pedestal flood light'),(122,64,'AFS CP\nWINDOWS','light-fcu','Knob_FcuLt','Brightness of the AFS and EFIS control panel windows'))): p.pot(x0+xx,y0+yy,12,'controls/'+pr,nm,l,lo=None,hi='BRT',tip=tp)
    p.text(x0+108,y0+84,'ACCUS REINFLATE',1.9); p.btn(x0+108,y0+95,14,11,None,'',f'controls/accu-reinflate',name='Pb_AccuReinfl',tip='ACCUS REINFLATE',act='set',val=1)
    p.module(x1,y0,166,H,True,holes=[(x1+103.,y0+26,36,18)]); p.text(x1+38,y0+8,'PITCH TRIM',2.7); xx,yy=x1+38.,y0+56.; p.rect(xx-20,yy-27,40,54,0x1C2126,3.); 
    for i in(-1,1): nm='Sw_PitchTrim'+('' if i<0 else '2'); q=[(-20,2),(-17,8),(-6,5.4),(6,5.4),(17,8),(20,2),(18,-3),(-18,-3)]; m=prism([(a,b) for a,b in q][::-1],-8.2,8.2,bev=1.2).xf(np.array([[0,0,1.],[1,0,0],[0,1.,0]])); p.put(m,xx+i*9.2,yy,'black_plastic',nm); anim(nm,'rotate',p.u,p.P(xx,yy,-6.),'controls/pitch-trim',table=[[-1,-12.],[0,0.],[1,12.]]); ctl(nm,'controls/pitch-trim','momentary','Pitch trim switches (left click: nose up, right click: nose down, hold)',values=[1,-1])
    p.text(xx,yy-32,'NOSE DN',2.); p.text(xx,yy+32,'NOSE UP',2.); p.line([(x1+76,y0+6),(x1+76,y0+H-6)],LEG,.35); xx=x1+121.; p.text(xx,y0+8,'RUDDER TRIM',2.7); p.lcd(xx-18,y0+26,36,18,'RUDTRIM',(256,128))
    p.text(xx-25,y0+46,'NOSE\nL',2.1); p.text(xx+25,y0+46,'NOSE\nR',2.1); p.arc(xx,y0+66,19,-60,60,LEG,.6); p.knob(xx,y0+66,24,'cream','Knob_RudTrim',h=16); anim('Knob_RudTrim','rotate',-p.n,p.P(xx,y0+66),'controls/rudder-trim-deg',factor=6.); ctl('Knob_RudTrim','controls/rudder-trim-deg','drag','Rudder trim',range=[-20,20],step=.2); p.btn(xx+24,y0+94,15,10,'RESET',None,'controls/rudder-trim-deg',name='Pb_RudReset',tip='RUD TRIM RESET',act='set',val=0,side='l')
    p.module(x2,y0,140,H,True)
    for i,(l,k) in enumerate((('DFDR\nEVENT','dfdr'),('ACMS\nTRIGGER','acms'))): a=x2+30; b=y0+34+i*42; p.text(a,b-14,l,2.); p.c.drawCircle(a,b,8.6,p.paint(0x15181B)); p.put(turned([(7.,0),(9,0),(9,2.6),(8,3.2),(7.,2.4)],30),a,b,'metal_dark'); nm='Pb_'+k; p.put(turned([(0,0),(6.4,0),(6.4,2.6),(5.6,3.3),(0,3.3)],28),a,b,'black_plastic',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,O(k),'toggle',l.replace('\n',' '))
    p.line([(x2+58,y0+6),(x2+58,y0+H-6)],LEG,.35); p.text(x2+98,y0+8,'CKPT DOOR',2.4); p.toggle(x2+84,y0+52,'controls/cockpit-door','Sw_CkptDoor',None,('UNLOCK','NORM','LOCK'),(1,0,-1),tip='Cockpit door',ts=2.,sz=.85); p.korry(x2+98,y0+92,None,'OPEN','FAULT',w=17,h=14,lit=[('t','OPEN','GREEN','sys/doors/cockpit-open',.5,2),('b','FAULT','AMBER','sys/doors/cockpit-fault',.5,2)],name='Lt_CkptDoor')
    y1=y0+H+2.; H2=PH-y1-3.; p.module(x0,y1,226,H2,True); p.rect(x0+12,y1+10,202,H2-20,0x20262C,2.); p.text(x0+113,y1+18,'PRINTER',2.8); p.rect(x0+30,y1+34,166,5,0x050607,1.); p.put(prism(rr(172,9,2),0,2.4,bev=.6,holes=[rr(164,3.4,1.2)]),x0+113,y1+36.5,'du_light'); p.put(slab(150,24,2.4,2.7,.5,0),x0+113,y1+51,'paper')
    for i,t in enumerate(('SLEW','ALERT\nRESET','TEST','RESET')): p.btn(x0+53+i*40,y1+H2-19,22,9,None,t,None)
    xb=x0+228; p.module(xb,y1,PW-AFT_X-xb,H2,True); p.frame(xb+8,y1+9,PW-AFT_X-xb-16,H2-18,'INTERPHONE',th=2.4); cx=(xb+PW-AFT_X)/2; s=[]
    for t in np.linspace(0,1,31): e=np.abs(t-.5)*2; q=rr(24+16*np.clip((e-.62)/.3,0,1)**.8,13+7*np.clip((e-.6)/.3,0,1),5.,n=6)*(1-.35*np.clip((e-.93)/.07,0,1)**2); s.append(np.c_[np.full(len(q),(t-.5)*150),q[:,0],q[:,1]+13+6*np.sin(np.pi*t)])
    p.put(sweep(np.array(s),None),cx,y1+H2/2+2,'lever_black')
def build():
    p=Panel('pedestal',PED_O,(0,1.,0),PED_V,PW,PH,6.,rough=.52,ts=1.1,bg=0x32373C); xc=160.; ax=(AFT_X,AFT_X+143.,AFT_X+312.); p.rect(0,0,PW,PH,0x32373C)
    for a in((0,4,KW,KH),(PW-KW,4,KW,KH),(QX0,4,QX1-QX0,KH),(0,RY,158,194),(PW-158,RY,158,194),(xc,RY,216,82),(xc,RY+84,216,110),(ax[0],AFT_Y,140,121),(ax[1],AFT_Y,166,121),(ax[2],AFT_Y,140,121),(ax[0],AFT_Y+123,140,112),(ax[1],AFT_Y+123,166,112),(ax[2],AFT_Y+123,140,112),(ax[0],AFT_Y+237,226,PH-AFT_Y-240),(ax[0]+228,AFT_Y+237,PW-2*AFT_X-228,PH-AFT_Y-240)): p.rect(*a,PAN,2.)
    kccu(p,0.,-1,'l'); kccu(p,PW-KW,1,'r'); quadrant(p); rmp(p,0.,RY,1); rmp(p,PW-158.,RY,2); masters(p,xc,RY); ecp(p,xc,RY+84.,); levers(p,ax[0],ax[2],AFT_Y); surv(p,ax[1],AFT_Y); aft(p,*ax,AFT_Y+123.); return p
