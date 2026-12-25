"""Landing gear (layout from AC sheets 2-9-0 / 5-4: nose gear with drag stay + steering, 4-wheel main bogies with twin side stays).
Rest pose = gear down, struts fully extended, bogies level."""
import numpy as np
from geom import *; import fuselage as fus, wing as W, variant as VA
from fuselage import F,Ux,side_poly,fuse_uv_x,xU
# ------------------------------------------------------------------ hard points (m)
NLG=dict(axle=np.array([4.63,0,-5.38]),R=.525,tw=.748,T=np.array([4.72,0,-2.45]),ang=102.6)
MLG=dict(axle=np.array([33.29,5.30,-5.61]),R=.70,tw=1.735,wb=2.04,T=np.array([33.29,5.30,-1.28]),ang=-84.)
if VA.LONG: MLG.update(axle=np.array([33.304,5.367,-5.61]),R=.635,tw=1.400,wb=2.871,T=np.array([33.304,5.367,-1.28]))   # six-wheel bogie, tyres 50x20.0R22 (AC 2-9-0); wb = first to last axle
SLOT=(32.15,34.12,5.95,5.16)                                                     # wing/belly leg slot: x0,x1,outboard y, split between leg door and hinged door
def _fdm():
    """travel offsets that line the drawn struts up with the flight model (its strut length may differ from the drawings)"""
    import json,os
    try: j=json.load(open(VA.ROOT+'/fdm/fdm.json'))['gear']; return float(j['nose']['axle_extended'][2]-NLG['axle'][2]),float(j['main']['axle_extended'][2]-MLG['axle'][2])
    except Exception as e: print('fdm.json gear not read:',e); return 0.,0.
OFF_N,OFF_M=_fdm()                                                               # strut travel = compression-m + OFF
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
    if kind=='M': R,hw,rb,seg=.70,.265,.300,nq(84); gro=[-.135,-.068,0,.068,.135]; gw,gd=.0065,.012; tw=.205; R,hw,rb,tw=(.635,.254,.286,.196) if VA.LONG else (R,hw,rb,tw)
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
def torque(R,nu,nl,A0,B0,l,bend,prop,cmax,off=0.):
    """animate two torsion links: A on the cylinder, B on the piston (rising with compression)"""
    ks=np.linspace(min(0,off),cmax,17); up=[];lo=[]; K0,h0=link2(A0,B0,l,l,bend)
    for c in ks: B=B0+[0,0,c]; K,h=link2(A0,B,l,l,bend); f=lambda P,Q,hh: fr(Q-P,hh); up.append(f(A0,K,h)@f(A0,K0,h0).T); lo.append(f(B,K,h)@f(B0,K0,h0).T)
    R.pose(nu,A0,ks-off,np.array(up),prop); R.pose(nl,B0,ks-off,np.array(lo),prop); return K0
def folding(R,nu,nl,U,L0,l1f,bend,legR,ks,prop,sag=.02,Rp=None):
    """two-bar folding stay between a fixed point U (or child of link Rp) and the leg point L0; returns knee + histories"""
    U=np.asarray(U,float); L0=np.asarray(L0,float); d=L0-U; b=unit(bend-(bend@unit(d))*unit(d)); K0=U+d*l1f+b*sag; l1=np.linalg.norm(K0-U); l2=np.linalg.norm(L0-K0); _,h0=link2(U,L0,l1,l2,bend); up=[];lo=[];Ks=[]
    for M,T in legR: L=T+M@(L0-T); K,h=link2(U,L,l1,l2,bend); Ru=fr(K-U,h)@fr(K0-U,h0).T; Rl=fr(L-K,h)@fr(L0-K0,h0).T; up.append(Ru); lo.append(M.T@Rl); Ks.append(K)
    R.pose(nu,U,ks,np.array(up),prop); R.pose(nl,L0,ks,np.array(lo),prop); return K0,h0,np.array(Ks),np.array(up)
# ------------------------------------------------------------------ main gear
def build_main(sc,sd):
    S='R' if sd>0 else 'L'; R=Rig(sd); par={}
    def add(node,mat,*ms,parent=None):
        m=join(ms); sc.add(node,mat,m if sd>0 else m.mirror(),parent=parent)
    leg,pis,bog='MainGearLeg'+S,'MainGearPiston'+S,'MainGearBogie'+S; G='gear/'+('right' if sd>0 else 'left')+'/'; T=MLG['T']; A=MLG['axle']; x0,y0=A[0],A[1]; c=lambda z,dx=0,dy=0: np.array([x0+dx,y0+dy,z])
    X=np.array([1.,0,0]); Y=np.array([0,1.,0]); Z=np.array([0,0,1.]); n=nq(48)
    R.rot(leg,X,T,G+'pos',table=[[0,MLG['ang']],[1,0]]); R.move(pis,Z,G+'compression-m',factor=1.,offset=round(OFF_M,4)); R.rot(bog,Y,A,G+'bogie-pitch-deg',factor=1.)
    # --- main fitting: lathe-turned cylinder with bulge, clamps and trunnion cross tube
    L=lambda pr,nn=n: revolve(np.array(pr,float),nn,(x0,y0,0),Z,crease=28)
    add(leg,'gear_paint',L([(-4.66,.185),(-4.66,.226),(-4.63,.236),(-4.50,.236),(-4.46,.222),(-4.30,.214),(-3.15,.212),(-3.00,.205),(-2.88,.170),(-2.80,.160),(-1.60,.158),(-1.46,.150),(-1.28,.120),(-1.18,.02)]),*[L([(z-.022,.213),(z-.020,.223),(z+.020,.223),(z+.022,.213)]) for z in (-3.35,-3.72,-4.22)],*[L([(z-.015,.160),(z-.013,.170),(z+.013,.170),(z+.015,.160)]) for z in (-1.75,-2.20,-2.60)],parent='Wing'+S)
    ct=[(-.80,.0),(-.80,.082),(-.70,.086),(-.69,.112),(-.52,.118),(-.40,.135),(-.12,.165),(.12,.165),(.40,.135),(.52,.118),(.67,.112),(.68,.086),(.78,.082),(.78,0)]; add(leg,'gear_paint',revolve(np.array(ct)[1:-1],nq(40),T,X,crease=28)); add(leg,'steel',cyl(T-X*.86,T-X*.68,.070,n=28),cyl(T+X*.66,T+X*.84,.070,n=28),cyl(T-X*.875,T-X*.855,.045,n=20))
    add(leg,'gear_paint',*[beam(c(-2.0,.10*s),T+[.42*s,0,-.02],.07,.14,up=Y,bev=.02) for s in (1,-1)])                                     # gussets to the cross tube
    # retraction arm + actuator
    ra=T+np.array([.30,.02,.20]); add(leg,'gear_paint',beam(T+[.30,.02,.05],ra,.09,.13,up=X,bev=.02),lug(ra,X,.075,.10)); aw=np.array([33.60,6.95,-.92]); d=unit(aw-ra); LL=np.linalg.norm(aw-ra); ks=np.linspace(0,1,21); LR=[(rot(X,MLG['ang']*(1-k)),T) for k in ks]
    na,nr='MainRetractActuator'+S,'MainRetractRod'+S; pp=[T_+M@(ra-T_) for M,T_ in LR]; R.pose(na,aw,ks,np.array([fr(q-aw,X)@fr(ra-aw,X).T for q in pp]),G+'pos'); R.move(nr,-d,G+'pos',table=[[round(float(k),4),round(float(np.linalg.norm(q-aw)-LL),4)] for k,q in zip(ks,pp)])
    add(na,'gear_paint',cyl(aw,aw-d*LL*.60,.072,n=24),lug(aw,X,.08,.10),parent='Wing'+S); add(nr,'chrome_oleo',cyl(aw-d*LL*.3,ra,.036,n=20),parent=na); add(nr,'steel',lug(ra,X,.055,.07))
    # side-stay lugs (inboard) and torque-link collar (aft)
    LF,LA=c(-4.02,-.27,-.33),c(-4.02,.27,-.33); add(leg,'gear_paint',*[prism([(-.10,.05),(.10,.05),(.075,-.33),(.0,-.40),(-.075,-.33)],-.045,.045,o=c(-4.02+dz,s*.13,0)+[s*.05,-.0,0],ex=unit([1,-.0,0]),ey=unit([-s*.42,1,0]),ez=Z,bev=.012) for s in (1,-1) for dz in (.085,-.085)]); add(leg,'steel',*[cyl(p-[0,0,.14],p+[0,0,.14],.042,n=20) for p in (LF,LA)])
    TA=c(-4.56,.36); add(leg,'gear_paint',*[prism([(.10,-.07),(.40,-.055),(.43,0),(.40,.055),(.10,.07)],-.035,.035,o=c(-4.56,0,s*.165),ex=X,ey=Z,ez=Y,bev=.01) for s in (1,-1)]); LK0=[c(-2.60,-.12,-.22),c(-2.60,.12,-.22)]; add(leg,'gear_paint',bbox(c(-2.60,0,-.165),(.34,.10,.12),bev=.02))
    # harnesses, hoses, boxes, sensors
    for i,(dx,dy) in enumerate(((.10,.205),(.14,.18),(-.10,.205),(-.15,.17))): add(leg,'hose_black' if i%2 else 'steel',hose([c(-1.45,dx,dy*.75),c(-2.2,dx,dy*.83),c(-2.85,dx,dy*.95),c(-3.1,dx,dy+.03),c(-4.35,dx*.9,dy+.045),c(-4.62,dx*.8,dy+.07)],.0085 if i%2 else .006,nq(40)))
    add(leg,'gear_dark',bbox(c(-3.52,.05,.245),(.17,.07,.24)),bbox(c(-2.45,-.02,.20),(.12,.07,.18))); add(leg,'steel',*[cyl(c(z,.19*s,.10),c(z-.06,.19*s,.10),.014,n=10) for z in (-4.25,-3.95) for s in (1,-1)])
    # --- piston + bogie fork
    TB=c(-5.36,.30); add(pis,'chrome_oleo',L([(-5.36,.146),(-4.0,.146)],nq(56)),parent=leg); add(pis,'gear_paint',L([(-5.42,.150),(-5.36,.178),(-5.27,.176),(-5.22,.152)])); add(pis,'rubber_seal',L([(-4.690,.147),(-4.688,.160),(-4.66,.160)],nq(40)))
    yoke=[(-.21,-.05),(-.17,-.17),(0,-.215),(.17,-.17),(.21,-.05),(.175,.20),(.13,.30),(-.13,.30),(-.175,.20)]
    add(pis,'gear_paint',*[prism(yoke,-.045,.045,o=A+[0,s*.205,0],ex=X,ey=Z,ez=Y,bev=.014) for s in (1,-1)],bbox(A+[0,0,.262],(.34,.46,.10),bev=.03)); add(pis,'steel',cyl(A-Y*.275,A+Y*.275,.095,n=32),*[cyl(A+Y*s*.262,A+Y*s*.292,.070,n=24) for s in (1,-1)],*[bolt(A+[.072*np.cos(a),s*.275,.072*np.sin(a)],Y*s,.009,.01) for s in (1,-1) for a in np.arange(6)*np.pi/3])
    add(pis,'gear_paint',*[prism([(.08,-.065),(.32,-.05),(.355,0),(.32,.05),(.08,.065)],-.03,.03,o=c(TB[2],0,s*.135),ex=X,ey=Z,ez=Y,bev=.01) for s in (1,-1)])
    # torque links
    tu,tl='MainTorqueUpper'+S,'MainTorqueLower'+S; K=torque(R,tu,tl,TA,TB,.555,X,G+'compression-m',.75,OFF_M); a,b=tlink(TA,K,.225,.075,.045,.05); add(tu,'gear_paint',*a,parent=leg); add(tu,'steel',*b); a,b=tlink(TB,K,.190,.070,.042,.05); add(tl,'gear_paint',*a,parent=pis); add(tl,'steel',*b)
    # --- bogie beam, axles, brakes, brake rods
    h=MLG['wb']/2; bp=[(-h-.13,.05),(-h-.12,.125),(-h+.13,.128),(-h+.25,.112),(-.32,.122),(-.16,.140),(.16,.140),(.32,.122),(h-.25,.112),(h-.13,.128),(h+.12,.125),(h+.13,.05)]
    add(bog,'gear_paint',revolve(np.array(bp),nq(40),A,X,crease=30),parent=pis); wy=MLG['tw']/2; bk=brake()
    ry=.325 if VA.LONG else .36; rp=wy-(.375 if VA.LONG else .335)                     # brake rods: past the middle wheels' brakes
    if VA.LONG: bk={k:m.xf(np.diag([.93,1,.93]),np.zeros(3)) for k,m in bk.items()}
    for s in (-1,0,1) if VA.LONG else (-1,1):
        ax=A+[s*h,0,0]; add(bog,'steel',cyl(ax-Y*(wy+.12),ax+Y*(wy+.12),.058,n=28)); add(bog,'gear_paint',*[revolve(np.array([(.10,.115),(.20,.105),(.34,.082),(.56,.078),(.58,.095),(.60,.095)]),nq(32),ax,Y*q,crease=25) for q in (1,-1)])
        for q in (1,-1):
            M=np.eye(3) if q>0 else rot(Z,180); [add(bog,k,m.xf(M,ax+Y*q*wy)) for k,m in bk.items()]
            # brake torque rod to the bogie pivot, hydraulic hoses
            p=ax+[0,q*rp,-.20]; add(bog,'gear_paint',*stay(p,A+[s*.10 if s else .46,q*ry,-.235],Y,.035,.075,.042)[0]); add(bog,'steel',cyl(p-Y*.06,p+Y*.06,.02,n=14)); add(bog,'gear_dark',bbox(ax+[-s*.02,q*(wy-.31),-.12],(.06,.05,.16)))
            add(bog,'hose_black',hose([ax+[-s*.05,q*(wy-.32),.17],ax+[-s*.18,q*.40,.21],ax+[-s*.42,q*.16,.17],A+[s*.22,q*.10,.19]],.010,nq(24)),hose([ax+[-s*.09,q*(wy-.32),.15],ax+[-s*.22,q*.38,.17],ax+[-s*.46,q*.14,.15],A+[s*.24,q*.12,.17]],.008,nq(24)))
        add(bog,'gear_paint',lug(ax+[s*.17,0,-.02],Y,.05,.05)); add(bog,'steel',*[revolve(np.array([(-.012,.118),(-.010,.134),(.010,.134),(.012,.118)]),nq(32),A+[s*v,0,0],X,crease=30) for v in (.42,.62)])
    add(bog,'gear_paint',cyl(A+[0,-ry-.01,-.235],A+[0,ry+.01,-.235],.035,n=20),beam(A+[0,0,-.10],A+[0,0,-.26],.10,.10,up=X)); add(bog,'gear_dark',bbox(A+[-.55,0,.135],(.26,.12,.05)),bbox(A+[.52,0,.135],(.22,.10,.05)))
    # pitch trimmer (fork -> forward beam)
    pt0,pt1=A+[-.17,0,.30],A+[-.74,0,.165]; ks=np.linspace(-20,20,17); ra_=[];rb_=[]
    for k in ks: Rb=rot(Y,k); q=A+Rb@(pt1-A); f=lambda v: fr(v,Y); ra_.append(f(q-pt0)@f(pt1-pt0).T); rb_.append(Rb.T@ra_[-1])
    d=unit(pt1-pt0); na,nb='MainPitchTrimA'+S,'MainPitchTrimB'+S; R.pose(na,pt0,ks,np.array(ra_),G+'bogie-pitch-deg'); R.pose(nb,pt1,ks,np.array(rb_),G+'bogie-pitch-deg'); add(na,'gear_dark',cyl(pt0,pt0+d*.34,.036,n=20),lug(pt0,Y,.042,.06),parent=pis); add(nb,'chrome_oleo',cyl(pt1,pt1-d*.36,.020,n=16),parent=bog); add(nb,'steel',lug(pt1,Y,.036,.05)); add(bog,'gear_paint',beam(pt1-[0,0,.07],pt1+[0,0,-.0],.05,.08,up=X)); add(pis,'gear_paint',beam(pt0+[.08,0,0],pt0,.07,.06))
    # wheels (never mirrored so side-wall lettering stays readable)
    wh=wheel('M'); 
    for i,(dx,q) in enumerate([(d,q) for d in ((-h,0.,h) if VA.LONG else (-h,h)) for q in (1,-1)],1):   # 1 fwd outboard, 2 fwd inboard, 3 .. the next axle
        p=(A+[dx,q*wy,0])*[1,sd,1]; o=q*sd; nd=f'MainWheel{S}{i}'; [sc.add(nd,k,m.xf(np.eye(3) if o>0 else rot(Z,180),p),parent=bog) for k,m in wh.items()]; R.A.append(dict(node=nd,type='spin',axis=[0,-1,0],pivot=g3(p),prop=G+'wheel-angle-deg',factor=1.))
    # --- folding side stays + lock links
    ks=np.linspace(0,1,25); LR=[(rot(X,MLG['ang']*(1-k)),T) for k in ks]
    for nm,Lp,U,lk,s in (('Fwd',LF,np.array([32.11,3.0,-2.02]),LK0[0],(.40,-90)),('Aft',LA,np.array([33.942,3.06,-1.905]),LK0[1],(.404,-81.3))):
        nu,nl=f'MainStay{nm}Upper{S}',f'MainStay{nm}Lower{S}'; bend=np.array([0,-np.sin(np.radians(s[1])),np.cos(np.radians(s[1]))]); K,hx,Ks,Ru=folding(R,nu,nl,U,Lp,s[0],bend,LR,ks,G+'pos',sag=.03); hs,rs=(.150,.085) if nm=='Fwd' else (.118,.064); a,b=stay(U,K,hx,.105,hs,rs); add(nu,'gear_paint',*a,parent='Wing'+S); add(nu,'steel',*b); a,b=stay(K,Lp,hx,.080,hs,rs); add(nl,'gear_paint',*a,parent=leg); add(nl,'steel',*b)
        dv=unit(Lp-K); sg=unit(np.cross(hx,dv)); sg=sg if sg[2]>0 else -sg; add(nl,'steel',*([helix(K+dv*.22+hx*q*.028+sg*.105,K+dv*.98+hx*q*.028+sg*.105,.022,.0055,20) for q in (1,-1)]+[beam(K+dv*v,K+dv*v+sg*.125,.09,.03,up=dv) for v in (.21,.99)] if nm=='Fwd' else [helix(K+dv*.22+hx*q*.056-sg*.01,K+dv*.80+hx*q*.056-sg*.01,.015,.005,20) for q in (1,-1)]+[beam(K+dv*v-hx*.075-sg*.01,K+dv*v+hx*.075-sg*.01,.03,.03,up=dv) for v in (.21,.81)]))
        # lock link: knee (on the upper stay) -> leg
        nA,nB=f'MainLock{nm}A{S}',f'MainLock{nm}B{S}'; k0=K+np.array([0,0,.10] if nm=='Fwd' else [0,-.06,.08]); bd=np.array([0,.77,.64]); d=lk-k0; b_=unit(bd-(bd@unit(d))*unit(d)); m0=k0+d*.36+b_*.012; l1=np.linalg.norm(m0-k0); l2=np.linalg.norm(lk-m0); _,h0=link2(k0,lk,l1,l2,bd); ua=[];ub=[]
        for (M,T_),Kk,Ru_ in zip(LR,Ks,Ru):
            p0=U+Ru_@(k0-U); q0=T_+M@(lk-T_); D=np.linalg.norm(q0-p0); kn,hh=link2(p0,q0,max(l1,D-l2+1e-4) if D>l1+l2 else l1,l2,bd); ua.append(Ru_.T@fr(kn-p0,hh)@fr(m0-k0,h0).T); ub.append(M.T@fr(q0-kn,hh)@fr(lk-m0,h0).T)
        R.pose(nA,k0,ks,np.array(ua),G+'pos'); R.pose(nB,lk,ks,np.array(ub),G+'pos'); a,b=stay(k0,m0,h0,.055,.075,.045); add(nA,'gear_dark',*a,parent=nu); add(nA,'steel',*b); a,b=stay(m0,lk,h0,.050,.070,.045); add(nB,'gear_dark',*a,parent=leg); add(nB,'steel',*b); add(nu,'gear_paint',beam(K,k0,.05,.07,up=hx))
        add('Wing'+S,'gear_paint',cyl(U-X*.17,U+X*.17,.06,n=24),bbox(U+[0,-.02,.10],(.30,.14,.12)))
    # --- doors carried by the leg (built flush with wing + belly, then swung to the down position)
    D=rot(X,-MLG['ang']); down=lambda m: m.xf(D,T-D@T); Lw=W.L; x0_,x1_,yo,ys=SLOT; g=.007
    def patch(ya,yb,inb):
        y=np.linspace(yb,ya,nq(18)); t=lambda x,yy: Lw.t_of(x,yy,False); e=lambda f,xx: np.r_[xx]; r=[(x0_+g,q) for q in y]+[(q,ya) for q in np.linspace(x0_+g,x1_-g,nq(14))[1:-1]]+[(x1_-g-max(0,(q-5.05))*.24,q) for q in y[::-1]]+[(q,yb) for q in np.linspace(x1_-g-max(0,yb-5.05)*.24,x0_+g+(max(0,yb-5.05))*.66,nq(14))[1:-1]]; r=np.array(r,float); r[:,0]=np.where(r[:,0]<33,np.maximum(r[:,0],x0_+g+np.maximum(0,r[:,1]-5.05)*.66),r[:,0])
        tt=t(r[:,0],r[:,1]); s_=Lw.s_of(r[:,1],tt); return Polygon(np.c_[s_,tt]).buffer(0).intersection(sbox(W.Y0+1e-5,-1,12,1))
    uvw=lambda S_,t: Lw.uv(Lw.yst(S_,t),t); sg=np.linspace(W.Y0,6.1,nq(40)); tg=np.linspace(-.985,-.62,nq(34))
    def pan(pg,th=.035): o=trim(Lw.W,sg,tg,pg,uvfn=uvw); o=o if o.N[:,2].mean()<0 else o.flip(); i=o.copy(); i.P=o.P-o.N*th; r=ring_uv(pg)[0]; P=Lw.W(r[:,0],r[:,1]); N=fd_normal(Lw.W,r[:,0],r[:,1]); N=N if N[:,2].mean()<0 else -N; G_=np.stack([P,P-N*th],1); e=grid(G_,cu=True); c_=G_.mean((0,1)); e=e if ((e.P-c_)*e.N).sum(1).mean()>0 else e.flip(); return o,join([i.flip(),e])
    p1=patch(2.2,ys-.004,True); o,i=pan(p1); add(leg,'paint_wing',down(o)); add(leg,'primer_bay',down(i))
    dl=lambda p: D@(np.asarray(p,float)-T)+T
    for (x,y,z,lz) in ((32.75,4.55,-1.80,-2.0),(33.75,4.55,-1.62,-2.0),(32.75,3.55,-2.05,-3.0),(33.75,3.55,-1.86,-3.0)): P=dl((x,y,float(Lw.zq(y,x,0.))+.088)); add(leg,'gear_paint',cyl(P,c(lz,(x-33.29)*.25,.12),.017,n=12),bbox(P,(.12,.03,.10),bev=.006))
    ho='MainGearHingedDoor'+S; p2=patch(ys+.004,yo-g,False); o,i=pan(p2); add(ho,'paint_wing',o,parent='Wing'+S); add(ho,'primer_bay',i); hA=Lw.pt(np.array([32.75,33.9]),np.array([yo-.02,yo-.02]),0.)+[0,0,.03]; R.rot(ho,unit(hA[1]-hA[0]),hA[0],G+'pos',table=[[0,0],[.15,22],[.5,62],[1,84]])
    R.rot('MainGearDoor'+S,X,[32.9,.47,-3.40],G+'door',table=[[0,0],[1,-81.3]])
    def H(x,y,dz): p=float(fus.phi_at_y(x,y,False)); return np.array([x,y,float(fus.z_mid(x)+fus.radius(x,p)*np.cos(np.radians(p)))+dz])
    strip=lambda pts,w,h: sweep(np.array([[p+[-w/2,0,0],p+[w/2,0,0],p+[w/2,0,h],p+[-w/2,0,h]] for p in pts]),None,smooth=20)
    strx=lambda pts,w,h: sweep(np.array([[p+[0,-w/2,0],p+[0,w/2,0],p+[0,w/2,h],p+[0,-w/2,h]] for p in pts]),None,smooth=20)
    add('MainGearDoor'+S,'primer_bay',*[strip([H(x,y,.045) for y in np.linspace(.50,2.62,14)],.035,.075) for x in (31.0,31.75,32.25,33.35,34.05,34.72,*((35.36,) if VA.LONG else ()))],strip([H(32.8,y,.045) for y in np.linspace(.50,2.66,14)],.09,.17),*[strx([H(x,y,.045) for x in np.linspace(31.0,34.7+VA.BAY,8)],.035,.05) for y in (.62,1.0,1.4,1.8,2.2,2.55)])
    db=np.array([32.8,.62,-1.30]); de=H(32.8,1.55,.24); add('MainGearDoor'+S,'gear_paint',lug(de,X,.06,.10))
    # --- bay liner
    zr=-.43; bay=[]; xa,xb=30.72,35.12+VA.BAY; dk='primer_bay'
    yb=float(fus.y_side(33.,-3.03))-.03; yt=max(2.80,yb)
    def wall(P,nu=2,nv=2,out=None): P=np.asarray(P,float); u=np.linspace(0,1,nu)[:,None,None]; v=np.linspace(0,1,nv)[None,:,None]; Gd=(1-u)*(1-v)*P[0]+u*(1-v)*P[1]+u*v*P[2]+(1-u)*v*P[3]; m=grid(Gd); return m if (m.N.mean(0)@np.asarray(out,float))>0 else m.flip()
    zk=-3.50; bay+=[wall([(xa,.16,zr),(xb,.16,zr),(xb,yt,zr),(xa,yt,zr)],out=(0,0,-1)),wall([(xa,.16,zk),(xb,.16,zk),(xb,.16,zr),(xa,.16,zr)],out=(0,1,0)),wall([(xa,.16,zk),(xa,yb-.05,zk+.35),(xa,yt,zr),(xa,.16,zr)],out=(1,0,0)),wall([(xb,.16,zk),(xb,yb-.05,zk+.35),(xb,yt,zr),(xb,.16,zr)],out=(-1,0,0))]
    for (a,b) in ((xa,x0_),(x1_,xb)): bay.append(wall([(a,yb,-3.05),(b,yb,-3.05),(b,yt,zr),(a,yt,zr)],out=(0,-1,0)))
    bay.append(wall([(x0_,2.80,-1.18),(x1_,2.80,-1.18),(x1_,2.80,zr),(x0_,2.80,zr)],out=(0,-1,0)))
    ztp=lambda x,y: min(-1.10+(y-2.8)*.145,float(Lw.zq(max(y,3.0),x,1.))-.060); xs_=np.linspace(x0_,x1_,9); f0=lambda x,y: float(Lw.zq(y,x,0.)); ys_=np.linspace(2.80,yo+.02,9)
    top=np.array([[(x,y,ztp(x,y)) for y in ys_] for x in xs_]); m=grid(top); bay.append(m if m.N[:,2].mean()<0 else m.flip())
    for x,o in ((x0_,1),(x1_,-1)): m=grid(np.array([[(x,y,max(f0(x,y)+.004,-3.0) if y>2.95 else -3.0),(x,y,ztp(x,y))] for y in np.r_[2.45,2.8,ys_[1:]]])); bay.append(m if m.N[:,0].mean()*o>0 else m.flip())
    m=grid(np.array([[(x,yo+.012,f0(x,yo)+.004),(x,yo+.012,ztp(x,yo))] for x in np.linspace(x0_,x1_,6)])); bay.append(m if m.N[:,1].mean()<0 else m.flip())
    bay+=[bbox((x,1.55,zr-.045),(.035,2.4,.09)) for x in np.linspace(xa+.2,xb-.2,11)]+[bbox(((xa+xb)/2,y,zr-.03),(4.2,.03,.06)) for y in (.8,1.3,1.8,2.3)]+[bbox((x,.185,-1.95),(.04,.05,2.9)) for x in np.linspace(xa+.25,xb-.25,9)]+[beam((x,a,ztp(x,a)-.03),(x,b,ztp(x,b)-.03),.03,.06) for x in (32.6,33.1,33.6) for a,b in zip(np.linspace(3.6,5.86,6)[:-1],np.linspace(3.6,5.86,6)[1:])]
    add('Fuselage' ,dk,*bay); pp=[]
    for i,(y,r) in enumerate(((.30,.016),(.36,.012),(.42,.020),(2.45,.014),(2.52,.018))): pp.append(tube(np.array([(xa+.02,y,zr-.11-.01*i),(xb-.02,y,zr-.11-.01*i)]),r,8))
    add('Fuselage','steel',*pp); add('Fuselage','cable',tube(np.array([(xa+.02,.22,-1.2),(32.5,.22,-1.25),(xb-.02,.22,-1.2)]),.022,8)); add('Fuselage','gear_dark',bbox((31.0,1.2,-1.4),(.45,.55,.5)),cyl((34.92+VA.BAY,1.0,-1.0),(34.92+VA.BAY,1.9,-1.0),.14,n=24),cyl((31.05,1.75,-.9),(31.05,2.3,-.9),.11,n=20))
    return R.A
# ------------------------------------------------------------------ nose gear
def build_nose(sc):
    R=Rig(1); A=NLG['axle']; T=NLG['T']; X=np.array([1.,0,0]); Y=np.array([0,1.,0]); Z=np.array([0,0,1.]); n=nq(44); G='gear/nose/'
    def add(node,mat,*ms,parent=None): sc.add(node,mat,join(ms),parent=parent)
    leg,ste,pis='NoseGearLeg','NoseGearSteer','NoseGearPiston'; tilt=unit(np.array([A[0]-T[0],0,A[2]-T[2]]))
    c=lambda z,dx=0,dy=0: np.array([A[0]+dx,dy,z]); L=lambda pr,nn=n: revolve(np.array(pr,float),nn,(A[0],0,0),Z,crease=28)
    R.rot(leg,Y,T,G+'pos',table=[[0,NLG['ang']],[1,0]]); R.rot(ste,-Z,A,G+'steer-deg',factor=1.); R.move(pis,Z,G+'compression-m',factor=1.,offset=round(OFF_N,4)); R.move(pis,Z,G+'pos',table=[[0,round(max(0,-OFF_N),4)],[.35,0]])
    # main fitting with A-frame arms to the trunnions
    add(leg,'gear_paint',L([(-4.05,.110),(-4.05,.138),(-4.00,.142),(-3.55,.138),(-3.45,.150),(-3.38,.150),(-3.30,.138),(-2.62,.138),(-2.52,.120),(-2.48,.05),(-2.48,.0)]),*[L([(z-.018,.139),(z-.016,.147),(z+.016,.147),(z+.018,.139)]) for z in (-2.80,-3.12,-3.70)],parent='Fuselage')
    for s in (1,-1): tr=T+Y*s*.43; add(leg,'gear_paint',beam(c(-3.42,.02,s*.09),tr+[-.0,-s*.02,-.05],.075,.12,up=X,bev=.018),beam(c(-2.62,.02,s*.09),tr+[0,-s*.03,.0],.070,.10,up=X,bev=.018),lug(tr,Y,.085,.12)); add(leg,'steel',cyl(tr-Y*.09,tr+Y*.12,.042,n=24)); add('Fuselage','primer_bay',bbox(tr+[0,s*.15,.02],(.22,.05,.30)))
    LD=c(-3.42,-.22); add(leg,'gear_paint',*[prism([(-.05,-.09),(-.24,-.055),(-.275,0),(-.24,.055),(-.05,.09)],-.022,.022,o=c(-3.42,0,s*.075),ex=X,ey=Z,ez=Y,bev=.006) for s in (1,-1)])
    # drag stay: wide upper frame + single lower link, lock links, spring, retraction actuator
    ks=np.linspace(0,1,25); LR=[(rot(Y,NLG['ang']*(1-k)),T) for k in ks]; U=np.array([3.02,0,-1.74]); bend=np.array([.6,0,.8]); K,hx,Ks,Ru=folding(R,'NoseDragUpper','NoseDragLower',U,LD,.56,bend,LR,ks,G+'pos',sag=.03)
    d=unit(K-U); up_=np.cross(d,Y); fr_=[]
    for s in (1,-1): fr_+=[beam(U+Y*s*.36+d*.05,K+Y*s*.12-d*.04,.06,.12,up=up_,bev=.014),lug(U+Y*s*.36,Y,.075,.12),lug(K+Y*s*.115,Y,.07,.07)]
    add('NoseDragUpper','gear_paint',*fr_,cyl(U-Y*.34,U+Y*.34,.045,n=20),beam(U+d*.42+Y*.27,U+d*.42-Y*.27,.05,.08,up=up_),parent='Fuselage'); add('NoseDragUpper','steel',cyl(U-Y*.47,U+Y*.47,.036,n=20),cyl(K-Y*.17,K+Y*.17,.034,n=20)); a,b=stay(K,LD,Y,.090,.125,.070); add('NoseDragLower','gear_paint',*a,parent=leg); add('NoseDragLower','steel',*b)
    for s in (1,-1): add('Fuselage','primer_bay',bbox(U+[0,s*.52,0],(.20,.08,.24)))
    lk=c(-2.72,-.18); k0=K+np.array([.05,0,.09]); bd=np.array([.25,0,-1.]); dd=lk-k0; b_=unit(bd-(bd@unit(dd))*unit(dd)); m0=k0+dd*.5+b_*.012; l1=np.linalg.norm(m0-k0); l2=np.linalg.norm(lk-m0); _,h0=link2(k0,lk,l1,l2,bd); ua=[];ub=[]
    for (M,T_),Ru_ in zip(LR,Ru): p0=U+Ru_@(k0-U); q0=T_+M@(lk-T_); D=np.linalg.norm(q0-p0); kn,hh=link2(p0,q0,l1 if D<l1+l2 else D-l2+1e-4,l2,bd); ua.append(Ru_.T@fr(kn-p0,hh)@fr(m0-k0,h0).T); ub.append(M.T@fr(q0-kn,hh)@fr(lk-m0,h0).T)
    R.pose('NoseLockA',k0,ks,np.array(ua),G+'pos'); R.pose('NoseLockB',lk,ks,np.array(ub),G+'pos'); a,b=stay(k0,m0,Y,.06,.07,.042); add('NoseLockA','gear_dark',*a,parent='NoseDragUpper'); add('NoseLockA','steel',*b); a,b=stay(m0,lk,Y,.05,.065,.042); add('NoseLockB','gear_dark',*a,parent=leg); add('NoseLockB','steel',*b); add('NoseDragUpper','gear_paint',beam(K,k0,.05,.06,up=Y)); add(leg,'gear_paint',lug(lk+[.0,0,0],Y,.05,.09),bbox(lk+[.08,0,0],(.14,.07,.07)))
    q0=LD+[.0,.10,.10]; add('NoseDragLower','steel',helix(K+unit(LD-K)*.12+[0,.075,.02],LD-unit(LD-K)*.10+[0,.075,.02],.020,.005,18))
    ab=np.array([4.30,.26,-1.18]); pr=T+np.array([-.10,.26,-.42]); ra_=[]; add('Fuselage','primer_bay',bbox(ab+[0,0,.08],(.18,.14,.10)))
    for M,T_ in LR: p=T_+M@(pr-T_); ra_.append(fr(p-ab,Y)@fr(pr-ab,Y).T)
    R.pose('NoseRetractActuator',ab,ks,np.array(ra_),G+'pos'); d=unit(pr-ab); LL=np.linalg.norm(pr-ab); add('NoseRetractActuator','gear_paint',cyl(ab,ab+d*LL*.62,.052,n=24),lug(ab,Y,.06,.08),parent='Fuselage'); le=[[round(float(k),4),round(float(np.linalg.norm(T_+M@(pr-T_)-ab)-LL),4)] for k,(M,T_) in zip(ks,LR)]; R.move('NoseRetractRod',d,G+'pos',table=le); add('NoseRetractRod','chrome_oleo',cyl(ab+d*LL*.25,pr,.026,n=18),parent='NoseRetractActuator'); add('NoseRetractRod','steel',lug(pr,Y,.045,.06)); add(leg,'gear_paint',beam(c(-2.86,.0,.10),pr,.07,.09,up=X))
    # lights on the fixed fitting: 2 taxi, 2 runway turn-off (reflector, lens, housing)
    lamp=lambda p,dr,r: (revolve(np.array([(-.10,.0),(-.10,r*.5),(-.05,r*.95),(0,r*1.05),(.012,r*1.05),(.012,r*.93)]),nq(28),p,dr,crease=30),revolve(np.array([(.006,r*.93),(-.02,r*.85),(-.06,r*.45),(-.065,0)]),nq(28),p,dr,crease=60),revolve(np.array([(.008,r*.94),(.014,r*.6),(.016,0)]),nq(28),p,dr,crease=60))
    LT=[]
    for s in (1,-1):
        for p,dr,r in ((c(-3.72,-.24,s*.17),(-1,s*.05,-.07),.088),(c(-3.90,-.21,s*.30),(-1,s*.75,-.10),.070)):
            h,rf,le_=lamp(p,unit(dr),r); h=h.fix(); add(leg,'gear_dark',h,beam(p-unit(np.array(dr))*.06,c(p[2],-.08,s*.08),.04,.04)); rf=rf if (rf.N@unit(dr)).mean()>0 else rf.flip(); add(leg,'light_reflector',rf); le_=le_ if (le_.N@unit(dr)).mean()>0 else le_.flip(); add(leg,'light_taxi',le_); LT.append((p,unit(dr)))
    add(leg,'gear_dark',bbox(c(-3.62,-.17,0),(.10,.20,.16)),bbox(c(-3.05,.0,.17),(.16,.07,.22)),bbox(c(-3.05,.0,-.17),(.14,.06,.18)))
    add(leg,'steel',cyl(c(-2.95,.17,.09),c(-2.95,.23,.09),.045,n=20),cyl(c(-2.95,.17,-.05),c(-2.95,.23,-.05),.045,n=20),cyl(c(-3.08,.17,.02),c(-3.08,.23,.02),.045,n=20)); add(leg,'gear_paint',beam(c(-3.02,.10,.02),c(-3.02,.18,.02),.26,.24,up=Z))
    for i,dy in enumerate((.05,.08,-.05,-.085)): add(leg,'hose_black' if i%2 else 'steel',hose([c(-2.6,.10,dy*2.4),c(-2.9,.125,dy*1.4),c(-3.5,.135,dy*1.3),c(-3.98,.145,dy*1.3)],.008,nq(28)))
    # steering: rotating collar with two actuators on the fixed plates
    add(leg,'gear_paint',*[prism(rounded_poly([(-.30,-.27),(-.05,-.17),(.12,-.13),(.12,.13),(-.05,.17),(-.30,.27)],.04,n=3,ne=3),z-.012,z+.012,o=c(0),ex=X,ey=Y,ez=Z,bev=.004) for z in (-4.075,-4.215)])
    for s in (1,-1): p=c(-4.145,-.24,s*.22); e=c(-4.145,-.60,s*.36); dv=unit(e-p); add(leg,'gear_paint',cyl(p,p+dv*.12,.058,n=24),cyl(p+dv*.10,e,.046,n=24)); add(leg,'steel',cyl(p-[0,0,.10],p+[0,0,.10],.026,n=16),cyl(p-dv*.17,p,.022,n=14),revolve(np.array([(0,.050),(.02,.050),(.022,.046)]),24,p+dv*.33,dv)); add(leg,'hose_black',hose([p+dv*.2+[0,0,.05],p+dv*.1+[.05,0,.12],c(-3.95,-.12,s*.13)],.007,16))
    add(ste,'gear_paint',L([(-4.30,.112),(-4.30,.150),(-4.27,.158),(-4.10,.158),(-4.06,.150),(-4.06,.112)]),*[prism([(.10,-.05),(.235,-.04),(.262,0),(.235,.04),(.10,.05)],-.020,.020,o=c(-4.22,0,s*.105),ex=X,ey=Z,ez=Y,bev=.005) for s in (1,-1)],*[prism(rounded_poly([(-.20,-.04),(-.08,-.10),(-.08,.10),(-.20,.04)],.02,n=2,ne=2),-.03,.03,o=c(-4.145,0,s*.10),ex=X,ey=Y*s,ez=Z*s,bev=.006) for s in (1,-1)],parent=leg)
    TA=c(-4.22,.225); TB=c(-5.03,.20); K=torque(R,'NoseTorqueUpper','NoseTorqueLower',TA,TB,.52,X,G+'compression-m',.60,OFF_N); a,b=tlink(TA,K,.135,.055,.030,.034); add('NoseTorqueUpper','gear_paint',*a,parent=ste); add('NoseTorqueUpper','steel',*b); a,b=tlink(TB,K,.125,.050,.030,.034); add('NoseTorqueLower','gear_paint',*a,parent=pis); add('NoseTorqueLower','steel',*b)
    # piston, axle, tow fitting
    add(pis,'chrome_oleo',L([(-4.98,.092),(-3.6,.092)],nq(48)),parent=ste); add(pis,'rubber_seal',L([(-4.325,.093),(-4.322,.108),(-4.30,.108)],nq(36))); add(pis,'gear_paint',L([(-5.44,.0),(-5.44,.085),(-5.42,.100),(-5.28,.112),(-5.00,.112),(-4.96,.106),(-4.955,.092)]),*[prism([(.06,-.045),(.20,-.035),(.235,0),(.20,.035),(.06,.045)],-.018,.018,o=c(-5.03,0,s*.098),ex=X,ey=Z,ez=Y,bev=.005) for s in (1,-1)],revolve(np.array([(-.22,.062),(-.20,.085),(-.10,.105),(.10,.105),(.20,.085),(.22,.062)]),nq(32),A,Y,crease=30))
    add(pis,'steel',cyl(A-Y*.44,A+Y*.44,.048,n=28)); add(pis,'gear_paint',beam(c(-5.40,-.08,.055),c(-5.44,-.27,.085),.035,.06),beam(c(-5.40,-.08,-.055),c(-5.44,-.27,-.085),.035,.06)); add(pis,'steel',cyl(c(-5.44,-.27,-.12),c(-5.44,-.27,.12),.022,n=16),cyl(c(-5.44,-.16,-.08),c(-5.44,-.16,.08),.018,n=14)); add(pis,'cable',lug(c(-5.44,-.27,.125),Y,.028,.006),lug(c(-5.44,-.27,-.125),Y,.028,.006))
    add(pis,'hose_black',hose([c(-5.0,-.10,.05),c(-5.2,-.13,.07),c(-5.33,-.06,.15)],.007,16),hose([c(-5.0,-.10,-.05),c(-5.2,-.13,-.07),c(-5.33,-.06,-.15)],.007,16))
    wh=wheel('N')
    for s,l in ((1,'R'),(-1,'L')): p=A+Y*s*NLG['tw']/2; [sc.add('NoseWheel'+l,k,m.xf(np.eye(3) if s>0 else rot(Z,180),p),parent=pis) for k,m in wh.items()]; R.A.append(dict(node='NoseWheel'+l,type='spin',axis=[0,-1,0],pivot=g3(p),prop=G+'wheel-angle-deg',factor=1.))
    # doors
    for s,l in ((1,'R'),(-1,'L')):
        r=Rig(s); H=lambda x,y,dz: np.array([x,y,float(fus.z_mid(x)+fus.radius(x,fus.phi_at_y(x,y,False))*np.cos(np.radians(fus.phi_at_y(x,y,False))))+dz])
        a,b=H(1.6,.735,.035),H(3.4,.735,.035); r.rot('NoseGearDoorFwd'+l,unit(b-a),a,G+'door',table=[[0,0],[1,64.]]); add_=lambda nd,k,*ms: sc.add(nd,k,join(ms) if s>0 else join(ms).mirror())
        fd=lambda x,y: H(x,y,.055); add_('NoseGearDoorFwd'+l,'primer_bay',*[tube(np.array([fd(x,y) for y in np.linspace(.06,.68,8)]),.022,8) for x in (1.55,2.05,2.55,3.05,3.42)],*[tube(np.array([fd(x,y) for x in np.linspace(1.45,3.45,10)]),.018,8) for y in (.10,.40)])
        a,b=H(3.62,.585,.03),H(4.78,.585,.03); r.rot('NoseGearDoorAft'+l,unit(b-a),a,G+'pos',table=[[0,0],[.12,30.],[.3,69.8],[1,69.8]]); add_('NoseGearDoorAft'+l,'primer_bay',*[tube(np.array([fd(x,y) for y in np.linspace(.06,.54,7)]),.020,8) for x in (3.65,4.2,4.72)],tube(np.array([fd(x,.30) for x in np.linspace(3.6,4.78,6)]),.018,8)); R.A+=r.A
    # bay liner
    xs=np.r_[np.linspace(1.16,3.53,nq(16)),3.54,np.linspace(3.60,4.99,nq(9))]; sec=[]
    for x in xs:
        w=.760 if x<3.535 else .622; zr=np.interp(x,[1.16,1.9,2.5,2.9,5],[-1.12,-1.10,-.92,-.70,-.70]); p=float(fus.phi_at_y(x,w,False)); z0=float(fus.z_mid(x)+fus.radius(x,p)*np.cos(np.radians(p)))+.006 if x>1.34 else -2.0; z=np.linspace(z0,zr,9); y=np.minimum(w,fus.y_side(np.full(9,x),z)-.03); q=np.linspace(1,-1,9)[1:-1]*w; sec.append(np.r_[np.c_[np.full(9,x),y,z],np.c_[np.full(7,x),q,np.full(7,zr)],np.c_[np.full(9,x),-y,z][::-1]])
    sec=np.array(sec); m=sweep(sec,None,smooth=30,caps=False,closed=False); mid=np.array([3.0,0,-1.8]); m=m if ((m.P-mid)*m.N).sum(1).mean()<0 else m.flip(); add('Fuselage','primer_bay',m)
    for e,o in ((0,1),(-1,-1)): cp=cap_loop(sec[e]); add('Fuselage','primer_bay',cp if cp.N[0][0]*o>0 else cp.flip())
    fl=np.array([[(x,s*.95,-1.95),(x,s*.0,-1.95)] for x in ()for s in (1,)]); add('Fuselage','primer_bay',*[bbox((x,0,np.interp(x,[1.16,1.9,2.5,2.9,5],[-1.12,-1.10,-.92,-.70,-.70])-.03),(.035,1.1,.07)) for x in np.linspace(1.5,4.8,12)]); add('Fuselage','steel',*[tube(np.array([(1.3,y,-1.18),(1.9,y,-1.16),(2.5,y,-1.00),(2.9,y,-.78),(4.95,y,-.78)]),.012,8) for y in (-.5,-.45,.42,.5)]); add('Fuselage','gear_dark',bbox((3.4,.50,-1.4),(.5,.14,.35)),bbox((3.9,-.52,-1.3),(.4,.12,.4)))
    return R.A,LT
