"""Parts of a landing gear: rig that collects the movements, links, stays, torsion links, wheels, brakes, doors that meet at the centre line.  Taken over from ../../airbus/model/gear.py (which is tied to the Airbus layout);
new: wheels and brakes of any size, hub caps, nose gear that is built at the size of the A350 and brought to its own size."""
import numpy as np
from geom import *; import fuselage as fus
g3=lambda v:[round(float(x),5) for x in v]
class Rig:
    """collects animation entries; right-hand geometry, mirrored for the left side"""
    def __init__(s,side): s.side=side; s.A=[]
    def ax(s,a): a=np.asarray(a,float); return a if s.side>0 else a*[-1,1,-1]
    def pv(s,p): return np.asarray(p,float)*[1,s.side,1]
    def rot(s,node,axis,piv,prop,**k): s.A.append(dict(node=node,type='rotate',axis=g3(s.ax(axis)),pivot=g3(s.pv(piv)),prop=prop,**k))
    def move(s,node,axis,prop,**k): s.A.append(dict(node=node,type='translate',axis=g3(np.asarray(axis,float)*[1,s.side,1]),prop=prop,**k))
    def pose(s,node,piv,ks,Rs,prop):
        """arbitrary rotation history about a pivot -> three table-driven rotations (X, then Y, then Z)"""
        a=np.arctan2(Rs[:,2,1],Rs[:,2,2]); b=-np.arcsin(np.clip(Rs[:,2,0],-1,1)); c=np.arctan2(Rs[:,1,0],Rs[:,0,0]); i0=int(np.argmin(np.abs(np.trace(Rs,axis1=1,axis2=2)-3)))
        E=[a.copy(),b.copy(),c.copy()]
        for i in list(range(i0+1,len(ks)))+list(range(i0-1,-1,-1)):                                   # choose the euler branch continuous with the rest pose
            j=i-1 if i>i0 else i+1; best=None
            for (x,y,z) in ((a[i],b[i],c[i]),(a[i]+np.pi,np.pi-b[i],c[i]+np.pi)):
                v=[e[j]+(q-e[j]+np.pi)%(2*np.pi)-np.pi for q,e in zip((x,y,z),E)]; d=sum(abs(q-e[j]) for q,e in zip(v,E)); best=(d,v) if best is None or d<best[0] else best
            for e,q in zip(E,best[1]): e[i]=q
        for e,axis in zip(E,np.eye(3)):
            t=np.degrees(e)
            if np.ptp(t)>.02 or abs(t).max()>.02: s.rot(node,axis,piv,prop,table=[[round(float(k),4),round(float(v),4)] for k,v in zip(ks,t)])
def fr(d,h): d=unit(d); h=unit(h-d*(h@d)); return np.stack([d,h,np.cross(d,h)],1)
def link2(U,L,l1,l2,bend):
    """knee of a two-bar linkage + common hinge axis"""
    d=L-U; D=np.linalg.norm(d); d=d/D; a=(l1*l1-l2*l2+D*D)/(2*D); h=np.sqrt(max(l1*l1-a*a,0)); b=unit(bend-(bend@d)*d); return U+d*a+b*h,np.cross(d,b)
def lg(P,axis,r,w): return lug(P,axis,r,w)
# ------------------------------------------------------------------ wheels
def wheel(kind):
    """unit wheel at the origin: axle along Y, outboard = +Y"""
    if kind=='M': R,hw,rb,seg=.70,.265,.300,nq(84); gro=[-.135,-.068,0,.068,.135]; gw,gd=.0065,.012; tw=.205
    else: R,hw,rb,seg=.525,.1975,.208,nq(72); gro=[-.088,-.030,.030,.088]; gw,gd=.0055,.010; tw=.150
    # tyre: crowned tread with circumferential grooves, shoulder, bulged side wall, bead
    y=[-tw]; 
    for g_ in gro: y+=[g_-gw,g_-gw*.75,g_+gw*.75,g_+gw]
    y+=[tw]; cr=lambda q: R-.016*(np.abs(q)/tw)**2.4; tread=[(-tw,cr(-tw))]
    for g_ in gro: a,b=g_-gw,g_+gw; tread+=[(a-.03 if a-.03>tread[-1][0]+.004 else (a+tread[-1][0])/2,0),(a,cr(a)),(a+.0015,R-gd),(b-.0015,R-gd),(b,cr(b))]
    tread=[(p,cr(p) if r==0 else r) for p,r in tread]+[(tw,cr(tw))]
    sh=lambda sg: [(sg*y_,r_) for y_,r_ in (lambda P: P)(spl2([(tw,cr(tw)),(tw+.030,R-.032),(hw-.010,R-.085),(hw,R-(R-rb)*.45),(hw-.006,R-(R-rb)*.66),(hw-.035,rb+.030),(hw-.065,rb+.004)],nq(15)))]
    prof=[*sh(-1)[::-1][:-1],*tread,*sh(1)[1:]]; T=revolve(np.array(prof),seg,(0,0,0),(0,1,0),crease=38,ref=(0,0,1)); L=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(prof),axis=0).T))]
    P=T.P; r=np.hypot(P[:,0],P[:,2]); th=np.arctan2(P[:,0],P[:,2])/(2*np.pi)%1.; v=np.where(P[:,1]>0,1,-1); side=np.clip((R-r)/(R-rb),0,1); T.UV=np.c_[th if False else T.UV[:,1],.5+v*(np.minimum(np.abs(P[:,1]),tw)/tw*.22+side*.27)]
    out=dict(rubber_tyre=[T]); add=lambda k,*m: out.setdefault(k,[]).extend(m); y1=hw-.065; n=nq(56)
    rv=lambda p,nn=n,**k: revolve(np.array(p,float),nn,(0,0,0),(0,1,0),ref=(0,0,1),**k)
    # rim: outboard flange + well (outboard side, seen from outside), inboard flange, barrel
    if kind=='M':
        add('rim_paint',rv([(y1-.012,rb-.004),(y1+.008,rb+.012),(y1+.016,rb+.012),(y1+.018,rb-.002),(y1+.006,rb-.022),(.095,rb-.034),(.052,rb-.052),(.040,.232)],crease=30))
        hol=[[(.206*np.cos(a)+.017*np.cos(q)*1.0,.206*np.sin(a)+.017*np.sin(q)) for q in np.linspace(0,2*np.pi,13)[:-1]] for a in np.arange(12)*np.pi/6]
        oc=lambda r_,k: [(r_*np.cos(a),r_*np.sin(a)) for a in np.linspace(0,2*np.pi,k+1)[:-1]]
        add('rim_paint',prism(oc(.236,nq(64)),.016,.044,ex=(0,0,1),ey=(1,0,0),ez=(0,1,0),holes=hol+[oc(.100,24)],bev=0)); add('rim_paint',rv([(.040,.130),(.058,.118),(.108,.098),(.128,.094),(.131,.088),(.131,.0)],nq(40),crease=25)); add('steel',rv([(.131,.062),(.150,.060),(.158,.050),(.160,0)],nq(32),crease=25))
        add('steel',*[bolt((.176*np.sin(a),.043,.176*np.cos(a)),(0,1,0),.0125,.018) for a in np.arange(18)*2*np.pi/18]); add('steel',*[bolt((.078*np.sin(a),.130,.078*np.cos(a)),(0,1,0),.007,.008) for a in np.arange(8)*2*np.pi/8]); add('brass',cyl((.264*np.sin(.3),.085,.264*np.cos(.3)),(.250*np.sin(.3),.135,.250*np.cos(.3)),.006,n=8))
        add('rim_paint',rv([(-.23,rb-.040),(-y1-.018,rb-.030),(-y1-.018,rb-.002),(-y1-.016,rb+.012),(-y1-.008,rb+.012),(-y1+.012,rb-.004)],crease=30))
        # inner barrel (open towards the brake)
        add('gear_dark',rv([(.030,rb-.045),(-.10,rb-.040),(-.232,rb-.040)],crease=30))
        # rotating drive keys
        add('steel',*[bbox(((rb-.052)*np.sin(a),-.12,(rb-.052)*np.cos(a)),(.03,.20,.016),rot((0,1,0),np.degrees(a)),bev=.002) for a in np.arange(9)*2*np.pi/9])
    else:
        add('rim_paint',rv([(y1-.012,rb-.004),(y1+.007,rb+.010),(y1+.014,rb+.010),(y1+.015,rb-.002),(y1+.004,rb-.018),(.060,rb-.026),(.030,rb-.040),(.018,.150),(.010,.120)],crease=30))
        oc=lambda r_,k: [(r_*np.cos(a),r_*np.sin(a)) for a in np.linspace(0,2*np.pi,k+1)[:-1]]
        hol=[[(.118*np.cos(a)+.0165*np.cos(q),.118*np.sin(a)+.0165*np.sin(q)) for q in np.linspace(0,2*np.pi,13)[:-1]] for a in np.arange(8)*np.pi/4]
        add('rim_paint',prism(oc(.150,nq(56)),-.004,.016,ex=(0,0,1),ey=(1,0,0),ez=(0,1,0),holes=hol+[oc(.070,20)],bev=0)); add('rim_paint',rv([(.014,.092),(.030,.082),(.072,.072),(.082,.066),(.086,.055),(.092,.0)],nq(32),crease=28)); add('steel',*[bolt((.143*np.sin(a),.015,.143*np.cos(a)),(0,1,0),.009,.012) for a in np.arange(12)*2*np.pi/12+.13]); add('steel',*[bolt((.060*np.sin(a),.084,.060*np.cos(a)),(0,1,0),.005,.007) for a in np.arange(6)*2*np.pi/6])
        add('rim_paint',rv([(-.010,.060),(-.012,.150),(-.060,rb-.026),(-y1-.004,rb-.018),(-y1-.015,rb-.002),(-y1-.014,rb+.010),(-y1-.007,rb+.010),(-y1+.012,rb-.004)],crease=30))
    return {k:join(v) for k,v in out.items()}
def spl2(p,n):
    from scipy.interpolate import CubicSpline
    p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; return CubicSpline(d,p)(np.linspace(0,d[-1],n))
def brake():
    """carbon brake pack at the origin (static, outboard = +Y): torque tube, piston housing with cylinders, hoses"""
    o={}; rv=lambda p,nn=nq(48),**k: revolve(np.array(p,float),nn,(0,0,0),(0,1,0),ref=(0,0,1),**k); o['brake_carbon']=[rv([(y,.12),(y,.243),(y+.020,.243),(y+.020,.12)],crease=20) for y in np.arange(-.20,-.02,.027)]
    o['gear_dark']=[rv([(-.262,.09),(-.262,.225),(-.232,.236),(-.212,.236),(-.206,.12)],crease=25)]; o['steel']=[]; 
    for a in np.arange(8)*2*np.pi/8+.2: c=np.array([.178*np.sin(a),-.262,.178*np.cos(a)]); o['steel'].append(cyl(c,c+[0,-.052,0],.030,.028,n=16)); o['steel'].append(bolt(c+[0,-.052,0],(0,-1,0),.012,.010))
    o['steel']+=[bolt((.218*np.sin(a),-.262,.218*np.cos(a)),(0,-1,0),.008,.012) for a in np.arange(12)*np.pi/6]; t=np.linspace(.2,2*np.pi*7/8+.2,40); o['hose_black']=[tube(np.c_[.178*np.sin(t),-.322+0*t,.178*np.cos(t)],.006,6)]
    return {k:join(v) for k,v in o.items()}
def helix(p0,p1,r,wire,turns,n=None,sides=6):
    p0,p1=np.asarray(p0,float),np.asarray(p1,float); d=unit(p1-p0); a,b=frame(d); n=n or nq(turns*12,40); t=np.linspace(0,1,n); return tube(p0+np.outer(t,p1-p0)+r*np.outer(np.cos(2*np.pi*turns*t),a)+r*np.outer(np.sin(2*np.pi*turns*t),b),wire,sides)
def stay(P0,P1,axis,w,h,rl,web=True):
    """forged link: I section between two pinned lugs"""
    d=unit(np.asarray(P1,float)-P0); ax=unit(axis-d*(axis@d)); a=P0+d*rl*.75; b=P1-d*rl*.75; m=ibeam(a,b,w,h,up=np.cross(ax,d)) if web else beam(a,b,w,h,up=np.cross(ax,d)); return [m,lug(P0,ax,rl,w*1.12),lug(P1,ax,rl,w*1.12)],[cyl(p-ax*w*.72,p+ax*w*.72,rl*.44,n=20) for p in (P0,P1)]+[cyl(p+ax*s*w*.60,p+ax*s*w*.76,rl*.62,n=20) for p in (P0,P1) for s in (1,-1)]
def tlink(P0,P1,y0,y1,w,th,flip=1):
    """torsion link: A-shaped plate from a wide clevis at P0 (half width y0) to the apex P1"""
    P0=np.asarray(P0,float); P1=np.asarray(P1,float); d=P1-P0; L=np.linalg.norm(d); d=d/L; ey=np.array([0,1.,0]); ez=np.cross(d,ey)
    o=[(-w*.9,-y0),(0,-y0-w*.0),(L*.35,-y0*.78),(L*.92,-y1),(L,-y1),(L,y1),(L*.92,y1),(L*.35,y0*.78),(0,y0),(-w*.9,y0),(-w*.9,y0-w*1.5),(L*.10,y0-w*1.6),(L*.17,y0*.45),(L*.17,-y0*.45),(L*.10,-y0+w*1.6),(-w*.9,-y0+w*1.5)]
    c=[(L*.40+r*np.cos(a),r*np.sin(a)) for r in (y0*.20,) for a in np.linspace(0,2*np.pi,17)[:-1]]
    m=[prism(o,-th/2,th/2,o=P0,ex=d,ey=ey,ez=ez,bev=th*.12,holes=[c]),cyl(P0-ey*(y0+.004),P0-ey*(y0-w*1.55),w*1.05,n=20),cyl(P0+ey*(y0-w*1.55),P0+ey*(y0+.004),w*1.05,n=20),cyl(P1-ey*(y1+.002),P1+ey*(y1+.002),w*.85,n=20)]
    m+=[beam(P0+ey*s*(y0-w*.5)+d*w,P0+d*L*.90+ey*s*(y1-w*.25),w*.55,th*1.7,up=ez) for s in (1,-1)]
    return m,[cyl(P0-ey*(y0+.022),P0+ey*(y0+.022),w*.55,n=18),cyl(P1-ey*(y1+.02),P1+ey*(y1+.02),w*.45,n=16)]
def torque(R,nu,nl,A0,B0,l,bend,prop,cmax,off=0.,short=None,dz=(0,0,1.)):
    """animate two torsion links: A on the cylinder, B on the piston (rising with compression)"""
    ks=np.linspace(min(0,off),cmax,17 if not short else 49); up=[];lo=[]; K0,h0=link2(A0,B0,l,l,bend)
    for c in ks: B=B0+np.array(dz)*c; K,h=link2(A0,B,l,l,bend); f=lambda P,Q,hh: fr(Q-P,hh); up.append(f(A0,K,h)@f(A0,K0,h0).T); lo.append(f(B,K,h)@f(B0,K0,h0).T)
    R.pose(nu,A0,ks-off,np.array(up),prop); R.pose(nl,B0,ks-off,np.array(lo),prop)
    if short: kp=np.linspace(0,.6,13); m=np.interp(short[0]*(1-kp/.6),ks,np.arange(len(ks))); m=np.round(m).astype(int); m[-1]=int(np.argmin(np.abs(ks))); R.pose(nu,A0,np.r_[kp,1.],np.array(up)[np.r_[m,m[-1]]],short[1]); R.pose(nl,B0,np.r_[kp,1.],np.array(lo)[np.r_[m,m[-1]]],short[1])
    return K0
def folding(R,nu,nl,U,L0,l1f,bend,legR,ks,prop,sag=.02,Rp=None):
    """two-bar folding stay between a fixed point U (or child of link Rp) and the leg point L0; returns knee + histories"""
    U=np.asarray(U,float); L0=np.asarray(L0,float); d=L0-U; b=unit(bend-(bend@unit(d))*unit(d)); K0=U+d*l1f+b*sag; l1=np.linalg.norm(K0-U); l2=np.linalg.norm(L0-K0); _,h0=link2(U,L0,l1,l2,bend); up=[];lo=[];Ks=[]
    for M,T in legR: L=T+M@(L0-T); K,h=link2(U,L,l1,l2,bend); Ru=fr(K-U,h)@fr(K0-U,h0).T; Rl=fr(L-K,h)@fr(L0-K0,h0).T; up.append(Ru); lo.append(M.T@Rl); Ks.append(K)
    R.pose(nu,U,ks,np.array(up),prop); R.pose(nl,L0,ks,np.array(lo),prop); return K0,h0,np.array(Ks),np.array(up)
def skin(x,y=0.,dz=0.):
    """height of the belly (with its fairing) at x, y"""
    p=float(fus.phi_at_y(x,max(abs(y),1e-4),False)); return float(fus.z_mid(x)+fus.radius(x,p)*np.cos(np.radians(p)))+dz
# ------------------------------------------------------------------ doors that meet at the centre line, centre gear, body gear
def pair_doors(sc,box,name,prop,table):
    """hinges and inner frames of a pair of belly doors; the panels themselves come from the fuselage"""
    out=[]; x0,x1,w=box; hh=lambda x,y,dz: (lambda p: np.array([x,y,float(fus.z_mid(x)+fus.radius(x,p)*np.cos(np.radians(p)))+dz]))(float(fus.phi_at_y(x,y,False)))
    for s,l in ((1,'R'),(-1,'L')):
        r=Rig(s); a,b=hh(x0+.12,w-.012,.035),hh(x1-.12,w-.012,.035); r.rot(name+l,unit(b-a),a,prop,table=table); fd=lambda x,y: hh(x,y,.055)
        m=join([tube(np.array([fd(x,y) for y in np.linspace(.06,w-.06,8)]),.021,8) for x in np.linspace(x0+.08,x1-.08,max(3,int((x1-x0)/.48)))]+[tube(np.array([fd(x,y) for x in np.linspace(x0+.05,x1-.05,10)]),.018,8) for y in (.10,w*.55)]); sc.add(name+l,'primer_bay',m if s>0 else m.mirror()); out+=r.A
    return out
def _map(m,fr_,ax,rb,sr):
    """radial stretch by a table and axial stretch of a part turned about Y"""
    r=np.hypot(m.P[:,0],m.P[:,2]); k=np.interp(r,*np.array(fr_).T)/np.maximum(r,1e-9); o=m.copy(); o.P=m.P*np.c_[k,np.full(len(k),ax),k]; o.N=unit(m.N/np.c_[np.full(len(k),sr),np.full(len(k),ax),np.full(len(k),sr)]); return o
def wheel_of(kind,R,w,rim,cap=False):
    """wheel of the A350 kit brought to tyre radius R, width w, rim radius (seat of the bead); cap: hub cap that closes the outer side"""
    R0,h0,r0=((.70,.265,.300) if kind=='M' else (.525,.1975,.208)); t=[(0,0),(r0,rim),(R0,R)]; out={k:_map(m,t,w/2/h0,r0,(R-rim)/(R0-r0) if k=='rubber_tyre' else rim/r0) for k,m in wheel(kind).items()}
    if cap:
        y=w/2-.030; p=np.array([(y-.03,rim+.001),(y+.004,rim-.004),(y+.022,rim*.90),(y+.034,rim*.62),(y+.039,rim*.30),(y+.040,0)]); c=revolve(p,nq(56),(0,0,0),(0,1,0),ref=(0,0,1),crease=30); out['rim_paint']=c if c.N[:,1].mean()>0 else c.flip(); out['steel']=join([bolt((rim*.92*np.sin(a),y+.018,rim*.92*np.cos(a)),(0,1,0),.006,.005) for a in np.arange(10)*np.pi/5]+[cyl((0,y+.036,0),(0,y+.045,0),.030,n=20)])
        keep=wheel(kind); inner=_map(keep['rim_paint'],t,w/2/h0,r0,rim/r0); inner.F=inner.F[(inner.P[inner.F][:,:,1].max(1)<y-.01)]; out['rim_paint']=join([out['rim_paint'],inner.fix()])
    return out
def brake_of(rim,w): return {k:_map(m,[(0,0),(.30,rim)],w/.53,.3,rim/.3) for k,m in brake().items()}
class Scaled:
    """scene that takes parts built at another size about the point T"""
    def __init__(s,sc,T,k): s.sc,s.T,s.k=sc,np.asarray(T,float),k
    def add(s,node,mat,m,*a,**kw): o=m.copy(); o.P=s.T+(m.P-s.T)*s.k; s.sc.add(node,mat,o,*a,**kw)
    def rig(s,A):
        o=[]
        for e in A:
            e=dict(e); comp=isinstance(e['prop'],str) and e['prop'].endswith('compression-m')
            if e.get('pivot') is not None: e['pivot']=g3(s.T+(np.array(e['pivot'])-s.T)*s.k)
            if comp and 'table' in e: e['table']=[[round(a*s.k,5),b] for a,b in e['table']]
            if e['type']=='translate' and not comp: e['table']=[[a,round(b*s.k,5)] for a,b in e['table']]
            o.append(e)
        return o
def nose_leg(sc,NLG,RAKE,NS,QN,wheels,Ub=(-1.70,0,.71),bay=None):
    R=Rig(1); zn=lambda z: NLG['axle'][2]+(np.asarray(z,float)+5.38)*NS; A=NLG['axle']; T=NLG['T']; X=np.array([1.,0,0]); Y=np.array([0,1.,0]); Z=np.array([0,0,1.]); n=nq(44); G='gear/nose/'
    def add(node,mat,*ms,parent=None): sc.add(node,mat,join(ms),parent=parent)
    leg,ste,pis='NoseGearLeg','NoseGearSteer','NoseGearPiston'; tilt=unit(np.array([A[0]-T[0],0,A[2]-T[2]]))
    ZL=unit([RAKE,0,1.]); c=lambda z,dx=0,dy=0: np.array([A[0]+dx*QN+RAKE*(float(zn(z))-A[2]),dy*QN,float(zn(z))]); L=lambda pr,nn=n: (lambda q: revolve(np.c_[(zn(q[:,0])-A[2])/ZL[2],q[:,1]*QN],nn,A,ZL,crease=28))(np.array(pr,float))
    R.rot(leg,Y,T,G+'pos',table=[[0,NLG['ang']],[1,0]]); R.rot(ste,-ZL,A,G+'steer-deg',factor=1.); R.move(pis,ZL,G+'compression-m',factor=1.,offset=0.)
    # main fitting with A-frame arms to the trunnions
    add(leg,'gear_paint',L([(-4.05,.110),(-4.05,.138),(-4.00,.142),(-3.55,.138),(-3.45,.150),(-3.38,.150),(-3.30,.138),(-2.62,.138),(-2.52,.120),(-2.48,.05),(-2.48,.0)]),*[L([(z-.018,.139),(z-.016,.147),(z+.016,.147),(z+.018,.139)]) for z in (-2.80,-3.12,-3.70)],parent='Fuselage')
    for s in (1,-1): tr=T+Y*s*.43; add(leg,'gear_paint',beam(c(-3.42,.02,s*.09),tr+[-.0,-s*.02,-.05],.075,.12,up=X,bev=.018),beam(c(-2.62,.02,s*.09),tr+[0,-s*.03,.0],.070,.10,up=X,bev=.018),lug(tr,Y,.085,.12)); add(leg,'steel',cyl(tr-Y*.09,tr+Y*.12,.042,n=24)); add('Fuselage','primer_bay',bbox(tr+[0,s*.15,.02],(.22,.05,.30)))
    LD=c(-3.42,-.22); add(leg,'gear_paint',*[prism([(-.05,-.09),(-.24,-.055),(-.275,0),(-.24,.055),(-.05,.09)],-.022,.022,o=c(-3.42,0,s*.075),ex=X,ey=Z,ez=Y,bev=.006) for s in (1,-1)])
    # drag stay: wide upper frame + single lower link, lock links, spring, retraction actuator
    ks=np.linspace(0,1,25); LR=[(rot(Y,NLG['ang']*(1-k)),T) for k in ks]; U=T+np.array(Ub)*NS; bend=np.array([.6,0,.8]); K,hx,Ks,Ru=folding(R,'NoseDragUpper','NoseDragLower',U,LD,.56,bend,LR,ks,G+'pos',sag=.03)
    d=unit(K-U); up_=np.cross(d,Y); fr_=[]
    for s in (1,-1): fr_+=[beam(U+Y*s*.36+d*.05,K+Y*s*.12-d*.04,.06,.12,up=up_,bev=.014),lug(U+Y*s*.36,Y,.075,.12),lug(K+Y*s*.115,Y,.07,.07)]
    add('NoseDragUpper','gear_paint',*fr_,cyl(U-Y*.34,U+Y*.34,.045,n=20),beam(U+d*.42+Y*.27,U+d*.42-Y*.27,.05,.08,up=up_),parent='Fuselage'); add('NoseDragUpper','steel',cyl(U-Y*.47,U+Y*.47,.036,n=20),cyl(K-Y*.17,K+Y*.17,.034,n=20)); a,b=stay(K,LD,Y,.090,.125,.070); add('NoseDragLower','gear_paint',*a,parent=leg); add('NoseDragLower','steel',*b)
    for s in (1,-1): add('Fuselage','primer_bay',bbox(U+[0,s*.52,0],(.20,.08,.24)))
    lk=c(-2.72,-.18); k0=K+np.array([.05,0,.09]); bd=np.array([.25,0,-1.]); dd=lk-k0; b_=unit(bd-(bd@unit(dd))*unit(dd)); m0=k0+dd*.5+b_*.012; l1=np.linalg.norm(m0-k0); l2=np.linalg.norm(lk-m0); _,h0=link2(k0,lk,l1,l2,bd); ua=[];ub=[]
    for (M,T_),Ru_ in zip(LR,Ru): p0=U+Ru_@(k0-U); q0=T_+M@(lk-T_); D=np.linalg.norm(q0-p0); kn,hh=link2(p0,q0,l1 if D<l1+l2 else D-l2+1e-4,l2,bd); ua.append(Ru_.T@fr(kn-p0,hh)@fr(m0-k0,h0).T); ub.append(M.T@fr(q0-kn,hh)@fr(lk-m0,h0).T)
    R.pose('NoseLockA',k0,ks,np.array(ua),G+'pos'); R.pose('NoseLockB',lk,ks,np.array(ub),G+'pos'); a,b=stay(k0,m0,Y,.06,.07,.042); add('NoseLockA','gear_dark',*a,parent='NoseDragUpper'); add('NoseLockA','steel',*b); a,b=stay(m0,lk,Y,.05,.065,.042); add('NoseLockB','gear_dark',*a,parent=leg); add('NoseLockB','steel',*b); add('NoseDragUpper','gear_paint',beam(K,k0,.05,.06,up=Y)); add(leg,'gear_paint',lug(lk+[.0,0,0],Y,.05,.09),bbox(lk+[.08,0,0],(.14,.07,.07)))
    q0=LD+[.0,.10,.10]; add('NoseDragLower','steel',helix(K+unit(LD-K)*.12+[0,.075,.02],LD-unit(LD-K)*.10+[0,.075,.02],.020,.005,18,nq(144),5))
    ab=T+np.array([-.42,.26,1.27*NS]); ab[2]=min(ab[2],NLG['roof']); pr=T+np.array([-.10,.26,-.42]); ra_=[]; add('Fuselage','primer_bay',bbox(ab+[0,0,.08],(.18,.14,.10)))
    for M,T_ in LR: p=T_+M@(pr-T_); ra_.append(fr(p-ab,Y)@fr(pr-ab,Y).T)
    R.pose('NoseRetractActuator',ab,ks,np.array(ra_),G+'pos'); d=unit(pr-ab); LL=np.linalg.norm(pr-ab); add('NoseRetractActuator','gear_paint',cyl(ab,ab+d*LL*.62,.052,n=24),lug(ab,Y,.06,.08),parent='Fuselage'); le=[[round(float(k),4),round(float(np.linalg.norm(T_+M@(pr-T_)-ab)-LL),4)] for k,(M,T_) in zip(ks,LR)]; R.move('NoseRetractRod',d,G+'pos',table=le); add('NoseRetractRod','chrome_oleo',cyl(ab+d*LL*.25,pr,.026,n=18),parent='NoseRetractActuator'); add('NoseRetractRod','steel',lug(pr,Y,.045,.06)); add(leg,'gear_paint',beam(c(-2.86,.0,.10),pr,.07,.09,up=X))
    # lights on the fixed fitting: one taxi light, or two and two for the runway exits (reflector, lens, housing)
    lamp=lambda p,dr,r: (revolve(np.array([(-.10,.0),(-.10,r*.5),(-.05,r*.95),(0,r*1.05),(.012,r*1.05),(.012,r*.93)]),nq(28),p,dr,crease=30),revolve(np.array([(.006,r*.93),(-.02,r*.85),(-.06,r*.45),(-.065,0)]),nq(28),p,dr,crease=60),revolve(np.array([(.008,r*.94),(.014,r*.6),(.016,0)]),nq(28),p,dr,crease=60))
    LT=[]
    import ty
    for s,ls in ([(1,((c(-3.72,-.26,0.),(-1,0.,-.07),.105),))] if ty.GEAR['nose'].get('lamps',1)==1 else [(s,((c(-3.72,-.24,s*.17),(-1,s*.05,-.07),.088),(c(-3.90,-.21,s*.30),(-1,s*.75,-.10),.070))) for s in (1,-1)]):
        for p,dr,r in ls:
            h,rf,le_=lamp(p,unit(dr),r); h=h.fix(); add(leg,'gear_dark',h,beam(p-unit(np.array(dr))*.06,p+[.17*QN,0,0],.04,.04)); rf=rf if (rf.N@unit(dr)).mean()>0 else rf.flip(); add(leg,'light_reflector',rf); le_=le_ if (le_.N@unit(dr)).mean()>0 else le_.flip(); add(leg,'light_taxi',le_); LT.append((p,unit(dr)))
    add(leg,'gear_dark',bbox(c(-3.62,-.17,0),(.10,.20,.16)),bbox(c(-3.05,.0,.17),(.16,.07,.22)),bbox(c(-3.05,.0,-.17),(.14,.06,.18)))
    add(leg,'steel',cyl(c(-2.95,.17,.09),c(-2.95,.23,.09),.045,n=20),cyl(c(-2.95,.17,-.05),c(-2.95,.23,-.05),.045,n=20),cyl(c(-3.08,.17,.02),c(-3.08,.23,.02),.045,n=20)); add(leg,'gear_paint',beam(c(-3.02,.10,.02),c(-3.02,.18,.02),.26,.24,up=Z))
    for i,dy in enumerate((.05,.08,-.05,-.085)): add(leg,'hose_black' if i%2 else 'steel',hose([c(-2.6,.10,dy*2.4),c(-2.9,.125,dy*1.4),c(-3.5,.135,dy*1.3),c(-3.98,.145,dy*1.3)],.008,nq(28)))
    # steering: rotating collar with two actuators on the fixed plates
    add(leg,'gear_paint',*[prism(rounded_poly([(-.30,-.27),(-.05,-.17),(.12,-.13),(.12,.13),(-.05,.17),(-.30,.27)],.04,n=3,ne=3),-.012,.012,o=c(z),ex=X,ey=Y,ez=Z,bev=.004) for z in (-4.075,-4.215)])
    for s in (1,-1): p=c(-4.145,-.24,s*.22); e=c(-4.145,-.60,s*.36); dv=unit(e-p); add(leg,'gear_paint',cyl(p,p+dv*.12,.058,n=24),cyl(p+dv*.10,e,.046,n=24)); add(leg,'steel',cyl(p-[0,0,.10],p+[0,0,.10],.026,n=16),cyl(p-dv*.17,p,.022,n=14),revolve(np.array([(0,.050),(.02,.050),(.022,.046)]),24,p+dv*.33,dv)); add(leg,'hose_black',hose([p+dv*.2+[0,0,.05],p+dv*.1+[.05,0,.12],c(-3.95,-.12,s*.13)],.007,16))
    add(ste,'gear_paint',L([(-4.30,.112),(-4.30,.150),(-4.27,.158),(-4.10,.158),(-4.06,.150),(-4.06,.112)]),*[prism([(.10,-.05),(.235,-.04),(.262,0),(.235,.04),(.10,.05)],-.020,.020,o=c(-4.22,0,s*.105),ex=X,ey=Z,ez=Y,bev=.005) for s in (1,-1)],*[prism(rounded_poly([(-.20,-.04),(-.08,-.10),(-.08,.10),(-.20,.04)],.02,n=2,ne=2),-.03,.03,o=c(-4.145,0,s*.10),ex=X,ey=Y*s,ez=Z*s,bev=.006) for s in (1,-1)],parent=leg)
    TA=c(-4.22,.225); TB=c(-5.03,.20); K=torque(R,'NoseTorqueUpper','NoseTorqueLower',TA,TB,.52*max(NS,.96),X,G+'compression-m',.60,0.,None,ZL); a,b=tlink(TA,K,.135,.055,.030,.034); add('NoseTorqueUpper','gear_paint',*a,parent=ste); add('NoseTorqueUpper','steel',*b); a,b=tlink(TB,K,.125,.050,.030,.034); add('NoseTorqueLower','gear_paint',*a,parent=pis); add('NoseTorqueLower','steel',*b)
    # piston, axle, tow fitting
    add(pis,'chrome_oleo',L([(-4.98,.092),(-3.6,.092)],nq(48)),parent=ste); add(pis,'rubber_seal',L([(-4.325,.093),(-4.322,.108),(-4.30,.108)],nq(36))); add(pis,'gear_paint',L([(-5.44,.0),(-5.44,.085),(-5.42,.100),(-5.28,.112),(-5.00,.112),(-4.96,.106),(-4.955,.092)]),*[prism([(.06,-.045),(.20,-.035),(.235,0),(.20,.035),(.06,.045)],-.018,.018,o=c(-5.03,0,s*.098),ex=X,ey=Z,ez=Y,bev=.005) for s in (1,-1)],revolve(np.array([(-.22,.062),(-.20,.085),(-.10,.105),(.10,.105),(.20,.085),(.22,.062)]),nq(32),A,Y,crease=30))
    add(pis,'steel',cyl(A-Y*.44,A+Y*.44,.048,n=28)); add(pis,'gear_paint',beam(c(-5.40,-.08,.055),c(-5.44,-.27,.085),.035,.06),beam(c(-5.40,-.08,-.055),c(-5.44,-.27,-.085),.035,.06)); add(pis,'steel',cyl(c(-5.44,-.27,-.12),c(-5.44,-.27,.12),.022,n=16),cyl(c(-5.44,-.16,-.08),c(-5.44,-.16,.08),.018,n=14)); add(pis,'cable',lug(c(-5.44,-.27,.125),Y,.028,.006),lug(c(-5.44,-.27,-.125),Y,.028,.006))
    add(pis,'hose_black',hose([c(-5.0,-.10,.05),c(-5.2,-.13,.07),c(-5.33,-.06,.15)],.007,16),hose([c(-5.0,-.10,-.05),c(-5.2,-.13,-.07),c(-5.33,-.06,-.15)],.007,16))
    wh=wheels
    for s,l in ((1,'R'),(-1,'L')): p=A+Y*s*NLG['tw']/2; [sc.add('NoseWheel'+l,k,m.xf(np.eye(3) if s>0 else rot(Z,180),p),parent=pis) for k,m in wh.items()]; R.A.append(dict(node='NoseWheel'+l,type='spin',axis=[0,-1,0],pivot=g3(p),prop=G+'wheel-angle-deg',factor=1.))
    return R.A,LT
