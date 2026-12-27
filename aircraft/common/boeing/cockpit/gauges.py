"""Mechanical instruments of the older flight decks (747-400 standby instruments, 757, 767, 727): attitude ball, pointers, number drums, compass cards.
What turns is printed on one extra sheet (material panel_dials, lit with the lettering), so balls, drums and cards have sharp markings that glow at night.  Coordinates as in bkit.py: millimetres on the panel p, y down."""
from gkit import *
class Sheet:
    """sheet with the pictures of turning parts; cells are laid out in rows"""
    def __init__(s,w=300,h=300,ppmm=8.): s.p=BP('dials',(0,0,-50.),(0,1.,0),(1.,0,0),w,h,ppmm,ts=1.,bg=FACE); s.x=s.y=2.; s.row=0.
    def room(s,w,h):
        if s.x+w+2>s.p.w: s.x=2.; s.y+=s.row+2.; s.row=0.
        assert s.y+h<s.p.h,'sheet of the dials is full: %.0f'%(s.y+h); r=(s.x,s.y); s.x+=w+2.; s.row=max(s.row,h); return r
    def uv(s,x,y): return np.c_[np.asarray(x,float)*s.p.k/s.p.W,np.asarray(y,float)*s.p.k/s.p.H]
SHEET=None; STRIPS={}
def sheet(*a,**k):
    global SHEET
    if SHEET is None: SHEET=Sheet(*a,**k)
    return SHEET
def place(m,p,x,y,node=None,parent=None): return p.put(m,x,y,sheet().p.mat,node,parent=parent)
# ------------------------------------------------------------------------------------------------ parts
CN,CC=6,48                                                                  # fineness of the rings (fewer for the 727 with its 87 dials)
def case(p,x,y,R,bez=3.,z=2.8,square=False,cav=0.):
    """ring round an instrument; cav = depth of the black cup behind an opening of the panel"""
    o=rr(2*(R+bez),2*(R+bez),bez+2.5,n=CN) if square else circle(R+bez,CC); p.put(prism(o,0,z,bev=.8,holes=[circle(R,CC)]),x,y,'black_plastic')
    if square: [p.screw(x+i*(R+bez-3.),y+j*(R+bez-3.),1.6,z) for i in(-1,1) for j in(-1,1)]
    if cav: a=np.array(circle(R+.6,48)); p.put((lambda m:m if (m.N[:,:2]*m.P[:,:2]).sum()<0 else m.flip())(grid(np.stack([np.c_[a,np.full(48,.2)],np.c_[a,np.full(48,-cav)]],1),cu=True)),x,y,'black_plastic'); p.put(flat_rect(2*R+2,2*R+2,-cav),x,y,'black_plastic')
    p.put(prism(circle(R,40),z-.7,z-.5),x,y,'glass_instrument')
def disc(p,x,y,R,z,draw,node=None,parent=None,r0=0.,n=64,key=None):
    """flat printed disc (compass card, moving scale); draw(q,cx,cy) paints it on the sheet; discs with the same key share one picture"""
    s=sheet(); new=key is None or key not in STRIPS; X,Y=s.room(2*R,2*R) if new else STRIPS[key]; c=(X+R,Y+R); new and draw(s.p,*c)
    if key: STRIPS[key]=(X,Y)
    a=np.linspace(0,2*np.pi,n,endpoint=False); o=np.c_[R*np.cos(a),R*np.sin(a)]
    if r0: i=o*r0/R; P_=np.r_[np.c_[o,np.full(n,z)],np.c_[i,np.full(n,z)]]; F_=[t for k in range(n) for t in((k,(k+1)%n,n+k),((k+1)%n,n+(k+1)%n,n+k))]
    else: P_=np.r_[np.c_[o,np.full(n,z)],[[0,0,z]]]; F_=[(k,(k+1)%n,n) for k in range(n)]
    return place(Mesh(P_,np.tile([0,0,1.],(len(P_),1)),F_,s.uv(c[0]+P_[:,0],c[1]-P_[:,1])),p,x,y,node,parent)
def hand(p,x,y,r,name,prop,z=1.,w=1.6,tail=.22,mat='needle_white',hub=3.,hubmat='black_plastic',shape='needle',parent=None,**k):
    """pointer; shape needle | baton | double (hollow pointer of the second receiver) | bug (mark at the rim)"""
    nd='Needle_'+name
    if shape=='needle': m=prism([(-w/2,-r*tail),(w/2,-r*tail),(w/2,r*.70),(.12,r),(-.12,r),(-w/2,r*.70)],z,z+.35)
    elif shape=='baton': m=join([prism([(-w/2,r*.30),(w/2,r*.30),(w/2,r*.86),(.15,r),(-.15,r),(-w/2,r*.86)],z,z+.35),prism([(-w*.28,-r*tail),(w*.28,-r*tail),(w*.28,r*.32),(-w*.28,r*.32)],z,z+.3)])
    elif shape=='double': m=join([prism([(e*w*.9-w*.16,-r*.96),(e*w*.9+w*.16,-r*.96),(e*w*.9+w*.16,r*.80),(e*w*.9-w*.16,r*.80)],z,z+.3) for e in(-1,1)]+[prism([(-w*1.5,r*.78),(w*1.5,r*.78),(0,r)],z,z+.35)])
    else: m=prism([(-w,r),(w,r),(w,r*.93),(0,r*.86),(-w,r*.93)],z,z+.8)
    p.put(m,x,y,mat,nd,parent=parent)
    if hub: p.put(turned([(0,z),(hub,z),(hub,z+.9),(0,z+1.)],18),x,y,hubmat,nd)
    anim(nd,'rotate',-p.n,p.P(x,y),prop,**k); return nd
def drum(p,x,y,w,h,name,prop,step,digits='0123456789',top=1e5,carry=.1,cont=False,col=WHT,bg=0x0A0B0D,z=-1.,th=None,parent=None,offset=0.,low=0.):
    """number drum behind a window of h mm height: one place of a counter.  step = value of one digit; cont = turns evenly, otherwise it moves only during the last share 'carry' of the place below"""
    s=sheet(); n=len(digits); hc=h*1.02; th=th or min(h*.62,(w-1.)/CW('0')); key=(round(w,2),round(h,2),digits,col,bg,round(th,2))
    if key in STRIPS: X,Y=STRIPS[key]                                        # equal drums share one printed strip
    else:
        X,Y=STRIPS[key]=s.room(w,hc*n); s.p.rect(X,Y,w,hc*n,bg); s.p.e.drawRect(skia.Rect.MakeXYWH(X,Y,w,hc*n),s.p.paint(0))
        for i,d in enumerate(digits): s.p.text(X+w/2,Y+hc*(n-1-i+.5),d,th,col)
    r=hc*n/(2*np.pi); t=np.linspace(0,1,n*4+1); a=2*np.pi*(t-.5/n); g=grid(np.array([[[e*w/2,r*np.sin(b),r*np.cos(b)-r+z] for b in a] for e in(-1,1)])); g=g if (g.N*(g.P-[0,0,z-r])).sum()>0 else g.flip(); q=g.P; vv=np.r_[t,t]
    g.UV=s.uv(X+w/2+q[:,0],Y+hc*n*(1-vv)); nd='Drum_'+name; place(g,p,x,y,nd,parent)
    k=360./n
    if cont: anim(nd,'rotate',p.u,p.P(x,y,z-r),prop,factor=k/step,offset=offset*k/step)
    else:
        tb=[]; i=int(np.floor(low/step))
        while i*step<=top: tb+=[[i*step+(1-carry)*step-offset,i*k],[(i+1)*step-offset,(i+1)*k]]; i+=1
        anim(nd,'rotate',p.u,p.P(x,y,z-r),prop,table=tb)
    return nd
def slot(p,x,y,w,h,z=.3,t=1.1): p.put(prism(rr(w+2*t,h+2*t,.8),-1.6,z,bev=.25,holes=[rr(w,h,.3)]),x,y,'black_plastic')          # frame of a drum window
# ------------------------------------------------------------------------------------------------ whole instruments; their opening in the panel has to be left by the caller (hole(..))
def hole(x,y,R): return (x,y,2*R+.8,2*R+.8,R+.35)
def horizon(p,x,y,R,name,pitch='att/pitch-deg',roll='att/roll-deg',valid=None,ils=None,sky=0x4E88B4,ground=0x5A3A22,bez=3.,square=True,wings=True,Rb=None,key=None):
    """attitude indicator: ball that turns with the pitch inside a frame that turns with the bank"""
    s=sheet(); Rb=Rb or R*1.12; zc=-Rb+.2; bm=62.; k=np.radians(1)*Rb; W=2*bm*k; H=200.*k; new=key is None or key not in STRIPS; X,Y=s.room(W,H) if new else STRIPS[key]; cx,cy=X+W/2,Y+H/2; q=s.p
    if key: STRIPS[key]=(X,Y)
    if new: q.rect(X,Y,W,H/2,sky); q.rect(X,cy,W,H/2,ground); q.e.drawRect(skia.Rect.MakeXYWH(X,Y,W,H),q.paint(0)); q.rect(X,cy-.35,W,.7,WHT,0,0,True)
    for d in range(-90,91,5) if new else ():
        if d==0: continue
        y_=cy-d*k; L=(9.5 if d%10==0 else 5.)*R/31; q.line([(cx-L,y_),(cx+L,y_)],WHT,.42)
        if d%10==0 and abs(d)<=80: [q.text(cx+e*(L+3.4*R/31),y_,str(abs(d)),2.1*R/31,WHT) for e in(-1,1)]
    for b in range(-60,61,20) if new else (): q.line([(cx,cy),(cx+b*k*1.0,cy+58*k)],0x8A6A4C,.3)
    a=np.radians(np.linspace(-180,180,73)); bb=np.radians(np.linspace(-bm,bm,25)); g=grid(np.array([[[Rb*np.sin(b),Rb*np.cos(b)*np.sin(t),Rb*np.cos(b)*np.cos(t)+zc] for b in bb] for t in a])); g=g if (g.N*(g.P-[0,0,zc])).sum()>0 else g.flip(); A=np.degrees(np.repeat(a,len(bb))); B=np.degrees(np.tile(bb,len(a))); g.UV=s.uv(cx+B*k,cy-np.clip(A,-99,99)*k)
    rn='Horizon_'+name; bn='Ball_'+name; p.put(prism([(-1.9,R*.80),(1.9,R*.80),(0,R*.93)],.5,.9),x,y,'needle_white',rn); place(g,p,x,y,bn,rn); anim(rn,'rotate',p.n,p.P(x,y),roll,factor=1.); anim(bn,'rotate',p.u,p.P(x,y,zc),pitch,factor=1.)
    for d in(-60,-45,-30,-20,-10,0,10,20,30,45,60): e=np.radians(d); r1=R*(.86 if d%30==0 else .90); p.put(prism(rr(.9 if d%30 else 1.3,R*.985-r1,.1,0,(R*.985+r1)/2),1.,1.3).xf(rot((0,0,1),-d)),x,y,'needle_white')           # bank marks stand still in this type of instrument
    if wings: p.put(join([slab(R*.40,1.7,.9,1.5,.3,.15,cx=e*R*.50) for e in(-1,1)]+[slab(1.7,R*.13,.9,1.5,.3,.15,cx=e*R*.31,cy=-R*.05) for e in(-1,1)]+[slab(2.,2.,.9,1.5,.3,.15)]),x,y,'needle_amber')
    if ils:
        for t,pr,ax,sg in(('Loc','nav/ils/loc-dev',p.u,1.),('Gs','nav/ils/gs-dev',p.v,-1.)):
            nd=f'Bar{t}_{name}'; p.put(slab(*((1.1,R*1.1) if t=='Loc' else (R*1.1,1.1)),1.7,2.,.2,0),x,y,'needle_white',nd); anim(nd,'translate',ax,None,pr,table=[[-1.,-sg*R*.00042],[1.,sg*R*.00042]]); anim(nd,'visible',prop=ils,min=1.5,max=9)
    if valid: nd='Flag_'+name; p.put(slab(11,5.5,1.6,1.9,.5,0),x+R*.62,y+R*.60,'red_plastic',nd); anim(nd,'visible',prop=valid,min=-.5,max=.05)
    case(p,x,y,R,bez,square=square,cav=Rb*.55)
def airspeed(p,x,y,R,name,prop='vel/ias-kt',vals=(60,80,100,120,140,160,180,200,250,300,350,400),ang=None,bez=3.,square=True,title='KNOTS',bug=None,vmo=None,ts=2.6):
    """round airspeed indicator"""
    A=ang or dict(zip(vals,(18.,46.,76.,106.,134.,160.,184.,206.,250.,284.,314.,342.))); an=lambda v: float(np.interp(v,vals,[A[v_] for v_ in vals])); p.c.drawCircle(x,y,R+.5,p.paint(FACE)); p.e.drawCircle(x,y,R+.5,p.paint(0)); kt=p.ts; p.ticks(x,y,R*.84,R*.97,vals,an,.8); p.ticks(x,y,R*.90,R*.97,[v for v in range(int(vals[0]),int(vals[-1])+1,10) if v not in vals and v<=200 or v%50==0 or (v%10==0 and v>200)],an,.45); p.nums(x,y,R*.66,[v for v in vals if v<=200 and v%40==0 or v>200 or v in(60,100,140,180)],an,ts/kt); p.text(x,y-R*.30,title,1.9*R/33/kt,WHT)
    if vmo: hand(p,x,y,R*.90,name+'_Vmo',vmo,z=.6,w=2.,mat='red_plastic',hub=0,table=[[v,an(v)] for v in vals])
    hand(p,x,y,R*.90,name,prop,z=1.3,w=2.2,table=[[0,A[vals[0]]-14.]]+[[v,an(v)] for v in vals])
    if bug: hand(p,x,y,R*1.0,name+'_Bug',bug,z=1.9,w=2.2,mat='needle_amber',hub=0,shape='bug',table=[[v,an(v)] for v in vals])
    case(p,x,y,R,bez,square=square); return an
def altimeter(p,x,y,R,name,prop,baro,knob,tip,bez=3.,square=True,rng=(940,1060),push=None,bug=None):
    """one pointer (1000 ft per turn) and three number drums; baro = expression of the setting in hPa, shown in a second window.  Needs holes: althole(x,y,R)"""
    kt=p.ts; p.c.drawCircle(x,y,R+.5,p.paint(FACE)); p.e.drawCircle(x,y,R+.5,p.paint(0)); an=lambda v: v*36.; p.ticks(x,y,R*.82,R*.97,range(10),an,.9); p.ticks(x,y,R*.90,R*.97,[i/5 for i in range(50) if i%5],an,.45); p.nums(x,y,R*.68,range(10),an,3.1*R/33/kt); k=R/33.
    dx,dy=x-R*.03,y-R*.25; w,h=6.4*k,9.*k
    for i,(st,cont,q) in enumerate(((10000,False,'10k'),(1000,False,'1k'),(100,True,'100'))): drum(p,dx+(i-1)*w*1.04-w*.5,dy,w,h,f'{name}_{q}',prop,st,top=52000,cont=cont,low=-1000,carry=100./st)
    p.text(dx+w*1.55,dy,'00',4.6*k/kt,WHT,al='l'); slot(p,dx-w*.5,dy,w*3.2,h)
    bx,by=x+R*.02,y+R*.37; w,h=3.4*k,5.2*k; p.text(bx,by+h*.5+2.4*k,'HPA',1.6*k/kt,WHT)
    for i,(st,q) in enumerate(((1000,'m'),(100,'c'),(10,'x'),(1,'i'))): drum(p,bx+(i-1.5)*w*1.04,by,w,h,f'{name}_b{q}',baro,st,top=1100,cont=st==1,carry=1./st)
    slot(p,bx,by,w*4.25,h); hand(p,x,y,R*.90,name,prop,z=1.3,w=2.3,factor=.36)
    if bug: hand(p,x,y,R,name+'_Bug',bug,z=1.9,w=2.2,mat='needle_amber',hub=0,shape='bug',factor=.36)
    case(p,x,y,R,bez,square=square)
    if knob: p.turn(x-(R+bez-3.),y+(R+bez-3.),knob,name+'Baro',tip,1,[rng[0],rng[1]] if rng else None,d=9.5,h=13,fac=14.,push=push)
def althole(x,y,R):
    """openings of the two number windows of altimeter()"""
    k=R/33.; return [(x-R*.03-6.4*k*.5,y-R*.25,6.4*k*3.2+.4,9.*k+.4,.4),(x+R*.02,y+R*.37,3.4*k*4.25+.4,5.2*k+.4,.4)]
# ------------------------------------------------------------------------------------------------ pilots' instruments (757, 767, 727)
def cas(mach,ft):
    """calibrated airspeed (kt) of a Mach number at a pressure altitude, standard atmosphere"""
    h=ft*.3048; d=(1-2.25577e-5*h)**5.25588 if h<11000 else .22336*np.exp(-(h-11000)/6341.62); q=d*((1+.2*mach*mach)**3.5-1); return 661.4786*np.sqrt(5*((q+1)**(2/7)-1))
def counter(p,x,y,w,h,name,prop,places,top,cont=True,gap=1.04,col=WHT,low=0.,dot=None,factor=1.,**k):
    """row of number drums, highest place first; places = values of one digit; dot = index of the drum with a decimal point in front of it"""
    n=len(places)
    for i,st in enumerate(places): drum(p,x+(i-(n-1)/2)*w*gap,y,w,h,f'{name}_{i}',prop,st,top=top,cont=cont and i==n-1,low=low,carry=(places[-1]/st if i<n-1 else .1),col=col,**k)
    slot(p,x,y,w*gap*n+.2,h)
def chole(x,y,w,h,n,gap=1.04): return (x,y,w*gap*n+.6,h+.4,.4)
def masi(p,x,y,R,name,vmo,mmo,bug='ap/target-spd-kt',marks=(),bez=3.,square=True,src=('vel/ias-kt','vel/mach','pos/alt-press-ft'),modeb=None):
    """Mach / airspeed indicator: pointer, Mach window, airspeed window, limit pointer that follows Vmo and Mmo, command bug, white reference marks.  Holes: masiholes()"""
    vals=(60,80,100,120,140,160,180,200,250,300,350,400); A=dict(zip(vals,(24.,46.,72.,100.,126.,150.,172.,193.,238.,274.,305.,333.))); an=lambda v: float(np.interp(v,vals,[A[q] for q in vals])); tb=[[float(v),A[v]] for v in vals]; k=R/37.; kt=p.ts
    p.c.drawCircle(x,y,R+.5,p.paint(FACE)); p.e.drawCircle(x,y,R+.5,p.paint(0)); p.ticks(x,y,R*.85,R*.97,vals,an,.8); p.ticks(x,y,R*.91,R*.97,[v for v in range(60,401,10) if v not in vals and (v<=200 or v%10==0)],an,.42); p.nums(x,y,R*.70,(60,80,100,120,140,160,180,200,250,300,350,400),an,2.75*k/kt)
    p.text(x-R*.02,y-R*.43,'MACH',1.7*k/kt,WHT); w,h=5.*k,7.4*k; counter(p,x+2.6*k,y-R*.25,w,h,name+'_M',src[1],(.1,.01,.001),1.,cont=False); p.text(x+2.6*k-w*1.9,y-R*.25+1.6*k,'.',5.*k/kt,WHT); p.text(x,y+R*.50,'KNOTS',1.7*k/kt,WHT); counter(p,x,y+R*.32,w,h,name+'_V',src[0],(100,10,1),500.)
    lim=[[float(f),an(min(vmo,cas(mmo,f)))] for f in range(0,46001,2000)]; hand(p,x,y,R*.90,name+'_Vmo',src[2],z=.7,w=2.4,mat='needle_amber',hub=0,table=lim)
    if modeb: hand(p,x,y,R*.90,name+'_VmoB',src[2],z=.7,w=2.4,mat='needle_amber',hub=0,table=[[float(f),an(min(modeb[1],cas(mmo,f)))] for f in range(0,46001,2000)]); anim('Needle_'+name+'_Vmo','visible',prop=modeb[0],min=-1,max=.5); anim('Needle_'+name+'_VmoB','visible',prop=modeb[0],min=.5,max=2)      # second limit, chosen by a switch
    for i,q in enumerate(marks): hand(p,x,y,R,f'{name}_Ref{i}',q,z=.8,w=1.7,hub=0,shape='bug',table=[[0,8.],[59,8.]]+tb)
    hand(p,x,y,R*.90,name,src[0],z=1.3,w=2.2,table=[[0,10.]]+tb); hand(p,x,y,R,name+'_Bug',bug,z=1.9,w=2.5,mat='needle_amber',hub=0,shape='bug',table=tb); case(p,x,y,R,bez,square=square)
def masiholes(x,y,R): k=R/37.; w,h=5.*k,7.4*k; return [chole(x+2.6*k,y-R*.25,w,h,3),chole(x,y+R*.32,w,h,3)]
def rmi(p,x,y,R,name,sx,bez=3.,square=True,ils=False,hdg='att/hdg-mag-deg'):
    """radio magnetic indicator with distance windows: compass card, thin pointer (receiver 1), hollow pointer (receiver 2), two selectors VOR / ADF below.  Holes: rmiholes()"""
    kt=p.ts; k=R/37.; p.c.drawCircle(x,y,R+.5,p.paint(FACE)); p.e.drawCircle(x,y,R+.5,p.paint(0)); Rc=R*.90
    def draw(q,cx,cy):
        q.c.drawCircle(cx,cy,Rc,q.paint(FACE)); q.e.drawCircle(cx,cy,Rc,q.paint(0)); q.ticks(cx,cy,Rc*.86,Rc*.99,range(0,360,10),float,.6); q.ticks(cx,cy,Rc*.92,Rc*.99,range(5,360,10),float,.38)
        for v in range(0,360,30): a=np.radians(v); q.text(cx+Rc*.72*np.sin(a),cy-Rc*.72*np.cos(a),{0:'N',90:'E',180:'S',270:'W'}.get(v,str(v//10)),4.1*k,WHT,rot=v)
    nd='Card_'+name; disc(p,x,y,Rc,.35,draw,nd,key=('rmi',round(R,1))); anim(nd,'rotate',p.n,p.P(x,y),hdg,factor=1.)
    for i,sh in((2,'double'),(1,'baton')): hand(p,x,y,Rc*.86,f'{name}_{i}',f'b/rmi/n{i}-deg',z=.9+.5*(2-i),w=2.2 if i==1 else 2.5,tail=.86,hub=3.4 if i==1 else 0,shape=sh,factor=1.)
    p.put(prism([(-2.1*k,R*.985),(2.1*k,R*.985),(0,R*.88)],1.7,2.),x,y,'needle_amber')
    for i,sgn in((1,-1),(2,1)): f=f'Flag_{name}_{i}'; p.put(slab(6.6*k,3.2*k,2.05,2.25,.4,0),x+sgn*R*.40,y+R*.36,'red_plastic',f); anim(f,'visible',prop=f'b/rmi/n{i}-ok',min=-.5,max=.5)
    case(p,x,y,R,bez,square=square)
def rmiswitch(p,x,y,i,name,d=9.): p.sel(x,y,[(-42,'VOR',0),(42,'ADF',1)],f'b/rmi/n{i}-adf',name,f'Radio magnetic indicator: {"thin" if i==1 else "hollow"} pointer shows VOR {"LR"[i-1]} / ADF {"LR"[i-1]}',d=d,ts=1.3,lr=d/2+3.4,h=9.)
def vsi(p,x,y,R,name,prop='vel/vs-fpm',bez=3.,square=True):
    """vertical speed indicator, 0 at nine o'clock, +/-6000 ft/min, with the green and red arcs of the collision avoidance instrument left dark"""
    kt=p.ts; k=R/37.; vals=(0,500,1000,1500,2000,3000,4000,5000,6000); an_=lambda v: float(np.interp(v,vals,(0,34,62,84,102,126,144,158,170))); an=lambda v: -90+np.sign(v)*an_(abs(v)); p.c.drawCircle(x,y,R+.5,p.paint(FACE)); p.e.drawCircle(x,y,R+.5,p.paint(0))
    for s in(1,-1):
        p.ticks(x,y,R*.82,R*.97,[s*v for v in(1000,2000,4000,6000)],an,.8); p.ticks(x,y,R*.88,R*.97,[s*v for v in(500,1500,3000,5000)],an,.5); p.ticks(x,y,R*.92,R*.97,[s*v for v in(100,200,300,400,600,700,800,900)],an,.32)
        for v in(1,2,4,6): p.nums(x,y,R*.67,[s*v*1000],an,3.1*k/kt,fmt=lambda q: str(abs(q)//1000))
        p.nums(x,y,R*.70,[s*500],an,2.1*k/kt,fmt=lambda q: '.5')
    p.ticks(x,y,R*.78,R*.97,[0],an,.9); p.nums(x,y,R*.67,[0],an,3.1*k/kt); p.text(x-R*.30,y-R*.32,'UP',2.*k/kt,WHT); p.text(x-R*.30,y+R*.32,'DN',2.*k/kt,WHT); p.text(x+R*.42,y,'1000\nFPM',1.7*k/kt,WHT)
    hand(p,x,y,R*.90,name,prop,z=1.3,w=2.2,table=sorted([[float(s*v),float(an(s*v))] for v in vals for s in(1,-1) if v or s>0])); case(p,x,y,R,bez,square=square)
def flapgauge(p,x,y,R,name,marks,bez=3.,square=True,tail=(0,0)):
    """flap position indicator with two pointers; marks = [(degrees, angle on the dial, word)]"""
    kt=p.ts; k=R/32.; p.c.drawCircle(x,y,R+.5,p.paint(FACE)); p.e.drawCircle(x,y,R+.5,p.paint(0)); tb=[[float(d),float(a)] for d,a,_ in marks]
    for d,a,t in marks: q=np.radians(a); p.line([(x+R*.80*np.sin(q),y-R*.80*np.cos(q)),(x+R*.96*np.sin(q),y-R*.96*np.cos(q))],WHT,.9); p.text(x+R*.63*np.sin(q),y-R*.63*np.cos(q),t,3.2*k/kt,WHT)
    p.text(x-R*.52,y-R*.12,'FLAPS',2.2*k/kt,WHT)
    for s,q in(('R','needle_white'),('L','needle_white')): hand(p,x,y,R*(.88 if s=='L' else .80),name+s,'surf/flap-deg',z=1.4 if s=='L' else .9,w=2.6 if s=='L' else 3.4,mat=q,hub=3.6 if s=='L' else 0,table=tb)
    p.text(x+R*.02,y+R*.02,'L',1.6,0x101214,glow=False); case(p,x,y,R,bez,square=square)
def smallgauge(p,x,y,R,name,prop,vals,ang,text,labels=None,red=None,bez=2.6,table=None,w=1.7,th=2.6):
    """small round gauge: vals at angles ang (tables of equal length)"""
    kt=p.ts; an=lambda v: float(np.interp(v,vals,ang)); p.c.drawCircle(x,y,R+.5,p.paint(FACE)); p.e.drawCircle(x,y,R+.5,p.paint(0)); p.ticks(x,y,R*.80,R*.96,vals,an,.7)
    for v,t in zip(vals,labels or [str(v) for v in vals]):
        if t: p.nums(x,y,R*.60,[v],an,th/kt*R/20.,fmt=lambda q,t=t: t)
    if red: [p.arc(x,y,R*.90,an(a),an(b),0xD02818,1.5) for a,b in red]
    p.text(x,y+R*.50,text,1.5*R/20./kt,WHT); hand(p,x,y,R*.88,name,prop,z=1.,w=w,hub=2.4,table=table or [[float(v),float(a)] for v,a in zip(vals,ang)]); case(p,x,y,R,bez)
