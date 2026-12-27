"""Fuselage of the Boeing types: double-lobe section and traced crown, keel and breadth lines of ../shape.py, flat flight-deck windows with the skin faceted round them, wing-to-body fairing blended into the same surface.
Method and helpers of the Airbus generator (../../airbus/model/fuselage.py).  Param space (U,phi): x=U^2/(U+1), phi = polar angle from the crown (deg, + right) about the widest place of the section."""
import numpy as np
from scipy.interpolate import BSpline, PchipInterpolator, RectBivariateSpline, RegularGridInterpolator
from geom import *
import ty
XE=ty.XE                                                                   # tail-cone end (APU exhaust plane)
def pspline(x,y,knots,lam,cons=(),w=None,k=5,m=3):
    """penalised B-spline LSQ with equality constraints [(x,deriv,value)]"""
    x=np.asarray(x,float); y=np.asarray(y,float); t=np.r_[[knots[0]]*k,knots,[knots[-1]]*k]; n=len(t)-k-1; w=np.ones(len(x)) if w is None else np.asarray(w,float)
    B=BSpline.design_matrix(np.clip(x,knots[0],knots[-1]-1e-9),t,k).toarray(); I=np.eye(n); g=np.linspace(knots[0],knots[-1]-1e-9,400)
    D=np.column_stack([BSpline(t,I[i],k).derivative(m)(g) for i in range(n)]); A=B.T@(w[:,None]*B)+lam*D.T@D/len(g); b=B.T@(w*y)
    C=np.array([[BSpline(t,I[i],k).derivative(d)(min(cx,knots[-1]-1e-9)) if d else BSpline(t,I[i],k)(min(cx,knots[-1]-1e-9)) for i in range(n)] for cx,d,_ in cons]).reshape(len(cons),n); d=np.array([c[2] for c in cons])
    K=np.block([[A,C.T],[C,np.zeros((len(cons),)*2)]]); s=np.linalg.lstsq(K,np.r_[b,d],rcond=None)[0][:n]; return BSpline(t,s,k)
def _nose(fn,v,lam,nt=ty.NT,skip=None):
    """nose line from the traced one: smooth in sqrt(x), level where the constant body starts (nt); skip: range without a trace (open doors)"""
    x=np.unique(np.r_[0,.004,.01,.02,.04,.07,.1,.15,np.arange(.2,2.6,.05),np.arange(2.6,nt-.2,.1),np.linspace(nt-.4,nt,5)]); kn=list(ty.NOSE_KNOTS); w=np.ones(len(x))
    if nt!=ty.NT: kn=[k for k in kn if k<ty.NT-1.]+list(np.linspace(ty.NT-.6,nt-.1,3))
    if skip: w[(x>skip[0])&(x<skip[1])]=1e-4; kn=[k for k in kn if not skip[0]<k<skip[1]]
    return pspline(np.sqrt(x),fn(x),np.sqrt(kn),lam,[(0,0,float(fn(0.)))]+[(np.sqrt(nt),i,v if i==0 else 0) for i in (0,1,2)],w=w)
_S=ty.S; _z0=.5*float(_S.crown(.004)+_S.keel(.004)); _fix=lambda f,v0: (lambda x: np.where(np.asarray(x)<.004,v0,f(np.maximum(x,.004))))
NTC=getattr(ty,'NT_CROWN',ty.NT); CROWN_N=getattr(ty,'CROWN_N',ty.CROWN); _NT=_nose(_fix(_S.crown,_z0),CROWN_N,1e-7,NTC); KEEL_F=getattr(ty,'KEEL_FWD',ty.KEEL); KEEL_L=getattr(ty,'KEEL_LINE',None); KEEL_A=KEEL_L[-1][1] if KEEL_L else ty.KEEL; _NB=_nose(_fix(_S.keel,_z0),KEEL_F,1e-7,skip=getattr(ty,'KEEL_SKIP',None)); _ht=getattr(ty,'HALF_TIP',None); _hf=(lambda x: np.where(np.asarray(x)<_ht[-1][0],np.interp(x,*np.array(_ht).T),_S.half(x))) if _ht else _S.half; _NH=_nose(_fix(_hf,0.),ty.HALF,1e-7)                     # HALF_TIP: rounder point of the nose than drawn
def _tail(fn,x0,c,n,own):
    """rear end: smooth curve through the traced points; own = points of the last part (ahead of the slanted exhaust)"""
    x=np.linspace(x0+.4,XE,90); o=np.array(own); p=np.where(x>o[0,0],np.interp(x,o[:,0],o[:,1]),fn(np.minimum(x,o[0,0]))); return pspline(np.r_[np.linspace(x0-1,x0,6),x],np.r_[np.full(6,c),p],np.r_[x0-1,np.linspace(x0,XE-1.2,n),XE-.6,XE+.01],2e-4,[(x0,0,c),(x0,1,0),(x0,2,0)])
_kn=getattr(ty,'TAIL_N',(8,9,9)); _TT=_tail(_S.crown,ty.XTT,ty.CROWN,_kn[0],ty.TAIL_LINES['crown']); _TB=_tail(_S.keel,ty.XTB,KEEL_A,_kn[1],ty.TAIL_LINES['keel']); _TH=_tail(_S.half,ty.XTH,ty.HALF,_kn[2],ty.TAIL_LINES['half'])
def line(n,t,x,n1,t0,c):
    x=np.asarray(x,float); s=np.sqrt(np.clip(x,0,None)); return np.where(x<n1,n(np.minimum(s,np.sqrt(n1)-1e-9)),np.where(x>t0,t(np.clip(x,t0,XE)),c))
HUMP=getattr(ty,'HUMP',None); DECK=getattr(ty,'DECK',None)                     # 747: upper deck.  HUMP: crown line from the end of the nose (height CROWN_N) down to the crown of the main body, points x, z;  DECK: radius of the upper circle over x
if HUMP:
    _hp=np.array(HUMP,float); _HU=pspline(*_hp.T,np.linspace(_hp[0,0],_hp[-1,0]+1e-6,9),2e-3,[(_hp[0,0],0,CROWN_N),(_hp[0,0],1,0),(_hp[0,0],2,0),(_hp[-1,0],0,ty.CROWN),(_hp[-1,0],1,0),(_hp[-1,0],2,0)])
def z_top(x):
    z=line(_NT,_TT,x,NTC,ty.XTT,ty.CROWN)
    if HUMP: x=np.asarray(x,float); z=np.where((x>=NTC)&(x<_hp[-1,0]),np.where(x<_hp[0,0],CROWN_N,_HU(np.clip(x,_hp[0,0],_hp[-1,0]))),z)
    return z
if KEEL_L:                                                                     # 727, 757: the lower lobe gets deeper along the body (points x, z between nose and tail); the upper lobe stays as it is
    _kl=np.array(KEEL_L,float); _KM=pspline(np.r_[_kl[0,0],np.linspace(_kl[0,0],_kl[-1,0],80)],np.r_[_kl[0,1],PchipInterpolator(*_kl.T)(np.linspace(_kl[0,0],_kl[-1,0],80))],np.linspace(_kl[0,0],_kl[-1,0]+1e-6,9),2e-3,[(_kl[0,0],0,KEEL_F),(_kl[0,0],1,0),(_kl[0,0],2,0),(_kl[-1,0],0,KEEL_A),(_kl[-1,0],1,0),(_kl[-1,0],2,0)])
def z_bot(x):
    z=line(_NB,_TB,x,ty.NT,ty.XTB,ty.KEEL)
    if KEEL_L: x=np.asarray(x,float); z=np.where((x>=ty.NT)&(x<=ty.XTB),_KM(np.clip(x,_kl[0,0],_kl[-1,0])),z)
    return z
def _deep(x,t,b):
    """how much deeper than the round section the lower lobe is (it fades out with the height of the tail)"""
    if not KEEL_L: return 0.
    x=np.asarray(x,float); return np.where(x<ty.NT,0.,np.where(x<=ty.XTB,KEEL_F-b,(KEEL_F-KEEL_A)*np.clip((t-b)/(ty.CROWN-KEEL_A),0,1)**2))
def half_b(x): return line(_NH,_TH,x,ty.NT,ty.XTH,ty.HALF)
_SEC=_S.sec
def softmax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b*(1-h)+a*h+k*h*(1-h)
def softmin(a,b,k): return -softmax(-a,-b,k)
_ra=PchipInterpolator(*np.array(DECK,float).T) if DECK else None; _kh=(_SEC['main']+3.494)/ty.HALF if DECK else 0.
_s5=lambda t: (lambda u: u*u*u*(u*(6*u-15)+10))(np.clip(t,0,1))
def z_main(x):
    """top of the main lobe: the crown, or the top of the lower circle below an upper deck (at the nose always a little below the crown, so that the upper circle does not begin all of a sudden)"""
    t=z_top(x)
    if not DECK: return t
    x=np.asarray(x,float); c=z_bot(x)+_kh*half_b(x); return np.where(x<ty.NT,softmin(t-.12*np.clip(x/.8,0,1),c,.20*np.clip(x/.8,1e-3,1)),np.where(x<_hp[-1,0],np.minimum(t,c),t))
_FZ=getattr(ty,'FZ_NOSE',None); _fzi=PchipInterpolator(*np.array(_FZ,float).T) if _FZ else None
def _fz(x): return _SEC['fz'] if not _FZ else _fzi(np.clip(x,_FZ[0][0],_FZ[-1][0]))                         # FZ_NOSE: height of the widest place over the length of the nose (share of the height)
def z_mid(x): b=z_bot(x); t=z_main(x); b=b+_deep(x,t,b); return b+_fz(x)*(t-b)
def xU(U): U=np.asarray(U,float); return U*U/(U+1.)
def Ux(x): x=np.asarray(x,float); return (x+np.sqrt(x*x+4*x))/2
def _ray(sn,cs,a,b,dz):
    A=(sn/a)**2+(cs/b)**2; B=-cs*dz/b**2; C=(dz/b)**2-1; D=B*B-A*C; return np.where(D>0,(-B+np.sqrt(np.maximum(D,0)))/A,0.)
def _deck(x,sn,cs,w,hu,c,r):
    """upper deck: circle of the radius DECK below the crown (height c above the widest place), joined to the main lobe r by the straight common tangent"""
    x,sn,cs,w,hu,c=np.broadcast_arrays(x,sn,cs,w,hu,c); a=np.minimum(_ra(np.clip(x,DECK[0][0],DECK[-1][0])),.92*w); a=np.minimum(a,.95*c); zc=c-a; lo=np.zeros(x.shape); hi=np.full(x.shape,np.pi/2); sup=lambda t: np.sqrt((w*np.sin(t))**2+(hu*np.cos(t))**2)
    for _ in range(40): m=(lo+hi)/2; g=sup(m)-zc*np.cos(m)-a>0; hi=np.where(g,m,hi); lo=np.where(g,lo,m)
    t=(lo+hi)/2; s,k,h=np.sin(t),np.cos(t),sup(t); pe=np.arctan2(w*w*s/h,hu*hu*k/h); pc=np.arctan2(a*s,zc+a*k); p=np.arctan2(sn,cs); A=zc*cs; rc=A+np.sqrt(np.maximum(A*A-zc*zc+a*a,0)); rl=h/np.maximum(np.cos(p-t),.05); return np.where(p<pc,rc,np.where(p<pe,rl,r))
def lobes(x,phi):
    """bare body: upper circle and lower circle that meet in a soft crease"""
    a=np.radians(phi); sn,cs=np.abs(np.sin(a)),np.cos(a); w=np.maximum(half_b(x),1e-9); t,b=z_main(x),z_bot(x); bu=b+_deep(x,t,b); H=np.maximum(t-bu,1e-9); zw=bu+_fz(x)*H; hu=np.maximum(t-zw,1e-9); r=_ray(sn,cs,w,hu if not _FZ else np.where(cs>=0,hu,np.minimum(hu,np.maximum(zw-b,1e-9))),0.)     # below the middle the upper oval never reaches further down than the lower one
    if DECK: c=np.maximum(z_top(x)-zw,1e-9); e=_s5((np.asarray(x,float)-1.2)/3.6); r=(1-e)*_ray(sn,cs,w,c,0.)+e*_deck(x,sn,cs,w,hu,c,r)                 # the first metres are one oval
    if not _SEC['dz']: hl=np.maximum(zw-b,1e-9); return np.where(cs>=0,r,_ray(sn,cs,w,hl,0.))
    g=_s5((np.asarray(x,float)-.3)/4.6) if _FZ else 1.; dz=_SEC['dz']*H*g                 # with FZ_NOSE the nose is one oval, the two lobes appear behind it
    r2=_ray(sn,cs,w*(1-(1-_SEC['kl'])*g),np.maximum(zw-dz-b,1e-9),-dz); return np.where(cs<.05,softmax(np.where(cs<-.45,0.,r),r2,.012*np.minimum(1,H/3)+1e-9),r)
# ---- flat flight-deck windows: each pane is a plane through its corners; close to the panes the skin follows the planes
class Pane:
    def __init__(s,C):
        C=np.array(C,float); s.C=C; s.o=C.mean(0); u,_,v=np.linalg.svd(C-s.o); s.n=v[2]*np.sign(v[2]@(s.o-np.array([4.,0,-.3]))); s.e1=unit(C[-1]-C[0]-((C[-1]-C[0])@s.n)*s.n); s.e2=np.cross(s.n,s.e1); s.q=np.c_[(C-s.o)@s.e1,(C-s.o)@s.e2]; s.flat=float(np.abs((C-s.o)@s.n).max())
    def hit(s,x,sn,cs,zm):
        """distance of the plane from the axis along the ray at station x, and how far the hit point lies outside the pane"""
        k=s.n[1]*sn+s.n[2]*cs; r=(s.n@s.o-s.n[0]*x-s.n[2]*zm)/np.where(k>.05,k,np.nan); P=np.stack([x,r*sn,zm+r*cs],-1)-s.o; a,b=P@s.e1,P@s.e2; d=np.full(x.shape,1e9); ins=np.zeros(x.shape,bool); q=s.q; p=np.roll(q,-1,0)
        for (x0,y0),(x1,y1) in zip(q,p):
            t=np.clip(((a-x0)*(x1-x0)+(b-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2),0,1); d=np.minimum(d,np.hypot(a-x0-t*(x1-x0),b-y0-t*(y1-y0))); c=(y0>b)!=(y1>b); ins^=c&(a<(x1-x0)*(b-y0)/np.where(np.abs(y1-y0)<1e-12,1e-12,y1-y0)+x0)
        return r,np.where(np.isfinite(r),np.where(ins,0.,d),9.)
CURVED=getattr(ty,'PANE_CURVES',None); PN=[Pane(c) for c in ty.PANES] if not CURVED else []; NP=len(CURVED or PN); _px=(min(p.C[:,0].min() for p in PN)-1.1,max(p.C[:,0].max() for p in PN)+1.1) if PN else (0,-1); SOFT,FACET=getattr(ty,'PANE_SOFT',(8e-3,.24))                 # CURVED: glass that follows the smooth skin, outlines ('side' or 'plan', points) of the drawing
def _rbf():
    """slow bulge that brings the bare body to the corners of the windows (they stand up to 5 cm proud of the traced outline lines)"""
    _len,_far=getattr(ty,'PANE_REACH',(.40,.52)); C=np.vstack([p.C if not getattr(ty,'PANE_EDGE',0) else np.vstack([p.C+(np.roll(p.C,-1,0)-p.C)*t for t in (0,.25,.5,.75)]) for p in PN]); zm=z_mid(C[:,0]);                 # PANE_EDGE: also to points between the corners (nose that is hollow ahead of the windows)
    a=np.arctan2(C[:,1],C[:,2]-zm); d=np.hypot(C[:,1],C[:,2]-zm)-lobes(C[:,0],np.degrees(a)); q=np.c_[C[:,0],a]; q=np.vstack([q,q*[1,-1]]); d=np.r_[d,d]; X,A=np.meshgrid(np.arange(_px[0]-.2,_px[1]+.3,.22),np.arange(-2.6,2.61,.22),indexing='ij'); g=np.c_[X.ravel(),A.ravel()]; far=np.min(np.linalg.norm((g[:,None]-q[None])*[1,1.05],axis=2),1)>_far; g=g[far]; P=np.vstack([q,g]); v=np.r_[d,np.zeros(len(g))]; k=lambda a_,b_: np.exp(-(((a_[:,None]-b_[None])*[1,1.05])**2).sum(2)/_len**2)
    w=np.linalg.solve(k(P,P)+np.diag(np.r_[np.full(len(d),2e-3),np.full(len(g),3e-2)]),v); return lambda x,a: k(np.c_[x,a],P)@w
_bulge=None
def facets(x,phi,r):
    global _bulge
    m=(x>_px[0])&(x<_px[1])&(np.abs(phi)<135)
    if not m.any(): return r
    if _bulge is None:
        f=_rbf(); gx,ga=np.linspace(*_px,90),np.linspace(0,2.4,90); X,A=np.meshgrid(gx,ga,indexing='ij'); V=f(X.ravel(),A.ravel()).reshape(90,90); e=np.minimum(np.clip((gx-_px[0])/.4,0,1),np.clip((_px[1]-gx)/.4,0,1)); e=(e*e*(3-2*e))[:,None]*np.clip((2.35-ga)/.3,0,1)[None]; _bulge=RectBivariateSpline(gx,ga,V*e)
    xm=x[m]; a=np.radians(np.abs(phi[m])); sn,cs=np.sin(a),np.cos(a); zm=z_mid(xm); r=r.copy(); r0=r[m]+_bulge(xm,a,grid=False); R,D=zip(*[p.hit(xm,sn,cs,zm) for p in PN]); R,D=np.nan_to_num(np.array(R)),np.array(D); w=1/(D+SOFT)**2*(D<8.9); f=(w*R).sum(0)/np.maximum(w.sum(0),1e-9); d=D.min(0); t=np.clip((d-.025)/FACET,0,1); t=1-t*t*t*(t*(6*t-15)+10); r[m]=r0+t*(np.where(d<8,f,r0)-r0); return r
# ---- wing-to-body fairing: half planes (flat bottom, sloped panels over the wheels, sides that lean in) with soft edges; it fades out along the edge drawn in the side view
FA=ty.FAIR; _ff,_fr=(PchipInterpolator(*np.array(FA[k]).T) for k in ('front','rear')); _SEC_=FA.get('kind')=='section'; _ftop=FA.get('top',-.22)
if _SEC_:                                                                 # measured cross-section: distance from the axis over the angle, soft corners
    from scipy.ndimage import gaussian_filter1d as _gf
    _q=np.array(FA['sec'],float); _zc=float(z_mid(.45*XE)); _q=np.vstack([np.linspace(a,b,40,endpoint=False) for a,b in zip(_q[:-1],_q[1:])]+[_q[-1:]]); _qa=np.degrees(np.arctan2(_q[:,0],_q[:,1]-_zc)); _qr=np.hypot(_q[:,0],_q[:,1]-_zc); _ag=np.linspace(60,180,1201); _sr=_gf(np.interp(_ag,_qa[::-1],_qr[::-1]),9,mode='nearest')
else: _fzb=PchipInterpolator(*np.array(FA['zb']).T); _sl=np.radians(FA['slope']); _ln=np.radians(FA['lean'][1])
def fairing(x,sn,cs,zm):
    if _SEC_: return np.interp(np.degrees(np.arctan2(sn,cs)),_ag,_sr)
    zb=_fzb(np.clip(x,FA['zb'][0][0],FA['zb'][-1][0])); inf=lambda d,k: np.where(k>.03,d/np.maximum(k,.03),40.)
    pl=[inf(zm-zb,-cs),inf(FA['flat']*np.sin(_sl)+(zm-zb)*np.cos(_sl),sn*np.sin(_sl)-cs*np.cos(_sl)),inf(FA['w']+0*x,sn),inf(FA['w']*np.cos(_ln)+(FA['lean'][0]-zm)*np.sin(_ln),sn*np.cos(_ln)+cs*np.sin(_ln))]
    r=softmin(pl[0],pl[1],.05); s=softmin(pl[2],pl[3],.03); return softmin(r,s,FA['round'])
def _fade(x,z):
    st=lambda t: (lambda u: u*u*u*(u*(6*u-15)+10))(np.clip(t,0,1)); zc=np.clip(z,FA['front'][0][0],FA['front'][-1][0]); return st((x-_ff(zc))/FA['run'][0])*st((_fr(np.clip(z,FA['rear'][0][0],FA['rear'][-1][0]))-x)/FA['run'][1])
def radius(x,phi,belly=True):
    x,phi=np.broadcast_arrays(np.asarray(x,float),np.asarray(phi,float))
    if x.ndim==0: return radius(x[None],phi[None],belly)[0]
    r=facets(x,phi,lobes(x,phi))
    if not belly: return r
    m=(x>FA['x0'])&(x<FA['x1'])&(np.abs(phi)>70)
    if m.any():
        a=np.radians(np.abs(phi[m])); sn,cs=np.sin(a),np.cos(a); xm=x[m]; zm=z_mid(xm); rb=r[m]; g=fairing(xm,sn,cs,zm); zz=zm+rb*cs; up=np.clip((_ftop-zz)/.14,0,1); r=r.copy(); r[m]=rb+(softmax(g,rb,.02)-rb)*_fade(xm,zz)*up
    return r
def F(U,phi):
    U,phi=np.broadcast_arrays(np.asarray(U,float),np.asarray(phi,float)); x=xU(U); r=radius(x,phi); a=np.radians(phi); return np.stack([x,r*np.sin(a),z_mid(x)+r*np.cos(a)],-1)
def Fx(x,phi): return F(Ux(x),phi)
def phi_at_z(x,z,side=1,belly=True):
    """polar angle on the side of the fuselage at height z"""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); a=np.zeros(x.shape); b=np.full(x.shape,180.); zm=z_mid(x)
    for _ in range(44): m=(a+b)/2; hi=zm+radius(x,m,belly)*np.cos(np.radians(m))>z; a=np.where(hi,m,a); b=np.where(hi,b,m)
    return side*(a+b)/2
def phi_at_y(x,y,top=True):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); s=np.where(y<0,-1,1); y=np.abs(y); a=np.zeros(x.shape) if top else np.full(x.shape,180.); b=np.full(x.shape,90.)
    for _ in range(44): m=(a+b)/2; lo=radius(x,m)*np.sin(np.radians(m))<y; a=np.where(lo,m,a); b=np.where(lo,b,m)
    return s*(a+b)/2
def y_side(x,z,belly=True): p=phi_at_z(x,z,1,belly); return radius(np.asarray(x,float),p,belly)*np.sin(np.radians(p))
# ---- girth chart -> UV.  strips: x 0..33 (v .0-.5) and 33..66 (v .5-1); g in [-1,1] = signed fraction of the half girth from the crown
XS=getattr(ty,'CHART_X',round(XE/2,1)); SPAN=XE-XS+.35; _gx=np.unique(np.r_[xU(np.linspace(0,8,260)),np.linspace(6,XE,520)]); _gp=np.linspace(0,180,361)
_X,_P=np.meshgrid(_gx,_gp,indexing='ij'); _pt=F(Ux(_X),_P); _G=np.concatenate([np.zeros((len(_gx),1)),np.cumsum(np.linalg.norm(np.diff(_pt,axis=1),axis=2),axis=1)],1); GIRTH=np.maximum(_G[:,-1],1e-6); _G=_G/GIRTH[:,None]; _G[0]=_G[1]
_gi=RegularGridInterpolator((_gx,_gp),_G,bounds_error=False,fill_value=None)
def gfrac(x,phi): return np.sign(phi)*_gi(np.stack([np.clip(x,0,XE),np.abs(phi)],-1))
def girth(x): return np.interp(x,_gx,GIRTH)
def phi_of_g(x,g):
    """inverse chart: x (n,), g (m,) -> phi (n,m)"""
    out=np.empty((len(x),len(g))); ag=np.abs(g)
    for i,xx in enumerate(x):
        k=np.clip(np.searchsorted(_gx,xx)-1,0,len(_gx)-2); t=(xx-_gx[k])/(_gx[k+1]-_gx[k]); out[i]=np.sign(g)*np.interp(ag,(1-t)*_G[k]+t*_G[k+1],_gp)
    return out
def fuse_uv(strip):
    def f(U,phi):
        x=xU(U); g=gfrac(x,phi); return np.stack([(x-(XS if strip else 0.)+.1)/SPAN,(.75 if strip else .25)+.246*g],-1)
    return f
def fuse_uv_x(x,phi): s=np.asarray(x)>XS; g=gfrac(x,phi); return np.stack([(x-np.where(s,XS,0.)+.1)/SPAN,np.where(s,.75,.25)+.246*g],-1)
# ---- outlines (x,z side view) -> (U,phi) polygons
def dens(p,n=4): p=np.asarray(p,float); q=np.roll(p,-1,0); return np.concatenate([p+(q-p)*t for t in np.linspace(0,1,n,endpoint=False)],1).reshape(-1,2)
def side_poly(xz,side=1): p=np.asarray(xz,float); ph=phi_at_z(p[:,0],p[:,1],side); return np.c_[Ux(p[:,0]),ph]
def plan_poly(xy,top=True): p=np.asarray(xy,float); return np.c_[Ux(p[:,0]),phi_at_y(p[:,0],p[:,1],top)]
WIN=ty.WIN; WIN_X=np.array([w[0] for w in WIN['L']]); WIN_W,WIN_H,WIN_R=ty.WIN_W,ty.WIN_H,ty.WIN_R; DOORS=ty.DOORS; CARGO=ty.CARGO
def window_side(w,grow=0.): return rrect(w[0],w[1],WIN_W+2*grow,WIN_H+2*grow,WIN_R+grow,n=6,ne=2)
def door_side(k,grow=0.):
    xc,w,z0,z1,kind=DOORS[k]; w=w/2+grow; return rounded_poly([(xc-w,z0-grow),(xc+w,z0-grow),(xc+w,z1+grow),(xc-w,z1+grow)],(.16 if kind=='A' else .13)+grow,n=8,ne=6)
def rect_side(xc,w,z0,z1,r=.12,grow=0.): return rounded_poly([(xc-w/2-grow,z0-grow),(xc+w/2+grow,z0-grow),(xc+w/2+grow,z1+grow),(xc-w/2-grow,z1+grow)],r+grow,n=8,ne=8)
def _uvp(P):
    """points on the skin -> (U,phi)"""
    x=P[:,0]; return np.c_[Ux(x),np.degrees(np.arctan2(P[:,1],P[:,2]-z_mid(x)))]
def pane(i,grow=0.):
    """(U,phi) outline of flight-deck window 1 (windshield) 2 3 (sides), right hand side; the outline is drawn in the plane of the glass"""
    if CURVED:
        k,q=CURVED[i-1]; q=dens(rounded_poly(q,ty.PANE_R[i-1],n=5,ne=9) if hasattr(ty,'PANE_R') else np.array(q,float),4 if not hasattr(ty,'PANE_R') else 1); from scipy.ndimage import gaussian_filter1d as gf; q=gf(q,1.6,axis=0,mode='wrap'); o=side_poly(q) if k=='side' else plan_poly(q); o=offset_uvphi(o,grow) if grow else o; return o if Polygon(o).exterior.is_ccw else o[::-1]
    p=PN[i-1]; q=rounded_poly(p.q,ty.PANE_R[i-1],n=7,ne=9); c=q.mean(0)
    if grow: g=Polygon(q).buffer(grow,quad_segs=5); q=np.asarray(g.exterior.coords)[:-1]
    P=p.o+np.outer(q[:,0],p.e1)+np.outer(q[:,1],p.e2); o=_uvp(P); return o if Polygon(o).exterior.is_ccw else o[::-1]
def offset_uvphi(q,d):
    """offset an outline by d metres measured on the surface"""
    c=q.mean(0); x=xU(c[0]); P0=Fx(x,c[1]); su=np.linalg.norm(F(c[0]+1e-3,c[1])-P0)/1e-3; sv=np.linalg.norm(F(c[0],c[1]+1e-2)-P0)/1e-2; g=Polygon(q*[su,sv]).buffer(d,quad_segs=6); return np.asarray(g.exterior.coords)[:-1]/[su,sv]

# ---------- mesh build ----------
PAIRS={'N':(*ty.NB,'NoseGearDoor')} if not hasattr(ty,'NB_F') else {'F':(*ty.NB_F,'NoseGearDoorFwd'),'A':(*ty.NB_A,'NoseGearDoorAft')}; BIG=hasattr(ty,'MB')                                              # doors that meet at the centre line: x0, x1, half width, node
def nose_door(which,side,grow=0.):
    x0,x1,w=PAIRS[which][:3]; q=dens([(x0-grow,-grow),(x1+grow,-grow),(x1+grow,w+grow),(x0-grow,w+grow)],10); p=plan_poly(np.c_[q[:,0],np.maximum(q[:,1],0)],top=False); p[:,1]=np.where(q[:,1]<=0,180.+0*q[:,1],p[:,1]); return p*[1,side]
def main_door(grow=0.):
    """belly door over the wheels of a bogie, right hand side (hinged at the keel beam)"""
    x0,x1,yi,yo=ty.MB; g=grow; q=rounded_poly([(x0-g,yi-g),(x1+g,yi-g),(x1+g,yo+g),(x0-g,yo+g)],[.03,.03,.10,.10],n=6,ne=16); return plan_poly(q,False)
def body_leaves():
    """doors of the body gear (747), right hand side: node, x0, x1, hinge side, free edge; BB: numbers of the type file"""
    B=ty.BB; return [(f'BodyGearDoor{n}{m}',a,b,h,B['ys']) for n,a,b in (('Fwd',B['x0'],B['xd']),('Aft',B['xd'],B['x1'])) for m,h in (('Inner',B['y0']),('Outer',B['y1']))]
def _rect_low(x0,x1,ya,yb,r=.03,g=0.): return plan_poly(rounded_poly([(x0-g,ya-g),(x1+g,ya-g),(x1+g,yb+g),(x0-g,yb+g)],[r]*4,n=4,ne=16),False)
def leg_slot(grow=0.):
    """opening of the leg in the side of the fairing, between the belly door and the lower skin of the wing; the part in the wing is cut by wing.py (corners: LEGDOOR of the type file, inner front, front at the root ... rear at the root, inner rear)"""
    a,b,c,d=(ty.LEGDOOR[k] for k in (0,1,-2,-1)); yl=ty.MB[3]+.008; xl,xh=np.linspace(a[0],d[0],14),np.linspace(b[0],c[0],14); lo=phi_at_y(xl,np.full(14,yl),False); hi=phi_at_z(xh,np.linspace(*getattr(ty,'SLOT_EDGE',(ty.SLOT_TOP,)*2),14)); f=np.linspace(0,1,12)[1:-1]
    P=np.vstack([np.c_[xl,lo],np.c_[xl[-1]+(xh[-1]-xl[-1])*f,lo[-1]+(hi[-1]-lo[-1])*f],np.c_[xh,hi][::-1],np.c_[xh[0]+(xl[0]-xh[0])*f,hi[0]+(lo[0]-hi[0])*f]]); p=Polygon(np.c_[Ux(P[:,0]),P[:,1]]).buffer(0); return _grow(p,grow) if grow else p
def root_opening():
    """side of the fairing inside the wing root, over leg and front brace: left out, one looks into the bay there while the doors in the wing are open"""
    import wing as W
    x=np.linspace(min(ty.STRUTDOOR[0][0],ty.LEGDOOR[1][0]),ty.LEGDOOR[-2][0],18); y=y_side(x,np.full(18,ty.SLOT_TOP))
    for _ in range(12): z0=W.L.zq(np.maximum(y,ty.ROOT+.02),x,0.); y=.5*y+.5*y_side(x,z0)
    z1=W.L.zq(np.maximum(y,ty.ROOT+.02),x,1.)-.014; z0=z0+.02; return Polygon(np.r_[np.c_[Ux(x),phi_at_z(x,z0)],np.c_[Ux(x),phi_at_z(x,z1)][::-1]]).buffer(0)
def _grow(p,g):
    b=p.bounds; x=float(xU((b[0]+b[2])/2)); u=float(Ux(x+.5)-Ux(x-.5)); r=float(radius(x,.5*(b[1]+b[3]))); v=np.degrees(1/r); return shapely.affinity.scale(shapely.affinity.scale(p,1/u,1/v,origin=(0,0)).buffer(g,join_style=2),u,v,origin=(0,0))
def well(grow=0.,part='all'):
    """opening of the wheel well in the fairing, right hand side: the wheel's circle and the slot for the leg up to the wing root (x,y seen from below; above y=1.7 the slot goes on up the side)"""
    w=ty.WELL; a=np.linspace(0,2*np.pi,73)[:-1]; c=np.c_[w['x']+(w['r']+grow)*np.cos(a),w['y']+(w['r']+grow)*np.sin(a)]; x0,x1=w['slot'][0]-grow,w['slot'][1]+grow; ph=lambda q: plan_poly(q,False)
    ci=Polygon(ph(c)).buffer(0); lo=ph(np.array([(x0,w['y']),(x1,w['y'])]))[:,1]; xs=np.linspace(x0,x1,12); top=phi_at_z(xs,np.full(12,ty.WELL.get('top',-.95))); sl=Polygon(np.vstack([[(Ux(x0),lo[0])],np.c_[Ux(xs),top],[(Ux(x1),lo[1])]])).buffer(0); return ci if part=='wheel' else sl.difference(ci) if part=='slot' else ci.union(sl)
def wheel_lip(door):
    """rubber lip round the wheel, right hand side, both faces: the ring without the piece across the leg's slot, or (door) that piece, which goes with the leg door"""
    w=ty.WELL; c=well(.004,'wheel'); x0,x1=w['slot']; g=.012 if door else .006; lo=float(plan_poly(np.array([(w['x'],w['y'])]),False)[0,1]); sec=Polygon([(Ux(x0+(g if door else -g)),lo),(Ux(x1-(g if door else -g)),lo),(Ux(x1-(g if door else -g)),lo-60),(Ux(x0+(g if door else -g)),lo-60)])
    e=c.difference(well(w['lip']-w['r']+(.030 if door else 0),'wheel')); e=e.intersection(sec) if door else e.difference(sec); b=e.bounds; m=trim(F,np.linspace(b[0],b[2],nq(40)),np.linspace(b[1],b[3],nq(40 if not door else 14)),e); m.P=m.P-m.N*.012; k=m.copy(); k.P=k.P-k.N*.004
    if door: return join([m,k.flip()])
    r=w['lip']; h=(x0-g-w['x'])/r; h1=(x1+g-w['x'])/r; a=np.linspace(np.arccos(h),np.arccos(h1)+2*np.pi,nq(90)); q=plan_poly(np.c_[w['x']+r*np.cos(a),w['y']+r*np.sin(a)],False); P=F(q[:,0],q[:,1])+[0,0,.013]; rim=grid(np.stack([P,P+np.c_[-.010*np.cos(a),-.010*np.sin(a),0*a+.12]],1)); c=P.mean(0); rim=rim if (((c-rim.P)*[1,1,0])*rim.N).sum(1).mean()>0 else rim.flip()
    return join([m,k.flip(),rim])                                           # rim: the lip bends inwards against the tyre
def _open_jamb(h,cut,d=.06):
    """edge of an opening, left out where the opening next to it begins (the leg swings through there)"""
    h=dens(np.asarray(h,float),6); m=reveal(F,h,d); i=shapely.contains_xy(cut.buffer(1e-3),h[:,0],h[:,1]); f=m.F[~i[m.F//2].all(1)]; u,v=np.unique(f,return_inverse=True); return Mesh(m.P[u],m.N[u],v.reshape(-1,3),m.UV[u])
def lip_frame(door):
    """metal strip with its screws that holds the rubber lip (thin ring along the edge of the opening)"""
    w=ty.WELL; e=well(-.004,'wheel').difference(well(-.026,'wheel')); x0,x1=w['slot']; g=.014 if door else -.008; lo=float(plan_poly(np.array([(w['x'],w['y'])]),False)[0,1]); sec=Polygon([(Ux(x0+g),lo),(Ux(x1-g),lo),(Ux(x1-g),lo-60),(Ux(x0+g),lo-60)]); e=e.intersection(sec) if door else e.difference(sec); b=e.bounds; m=trim(F,np.linspace(b[0],b[2],nq(40)),np.linspace(b[1],b[3],nq(40 if not door else 14)),e); m.P=m.P-m.N*.009; a=np.radians(np.arange(0,360,7.5)); c=np.c_[w['x']+(w['r']-.015)*np.cos(a),w['y']+(w['r']-.015)*np.sin(a)]; k=(c[:,0]>x0-.01)&(c[:,0]<x1+.01)&(c[:,1]>w['y']); c=c[k if door else ~k]; q=plan_poly(c,False); P=F(q[:,0],q[:,1]); N=fd_normal(F,q[:,0],q[:,1]); return m,join([cyl(p-n*.010,p-n*.0065,.0055,n=8) for p,n in zip(P,N)])
def skin_grid():
    BX0,BX1=FA['x0'],FA['x1']; P0,P1=getattr(ty,'PANE_X',(1.3,3.7)); x=np.unique(np.round(np.r_[xU(np.linspace(1e-3,Ux(1.3),nq(44))),np.linspace(1.3,P0,nq(20 if P0>1.4 else 2)),np.linspace(P0,P1,nq(96)),np.linspace(P1,ty.NT,nq(46)),np.linspace(ty.NT,BX0-.1,nq(12)),np.linspace(BX0-.1,BX0+3.2,nq(56)),np.linspace(BX0+3.2,BX1-2.8,nq(40)),np.linspace(BX1-2.8,BX1+.1,nq(44)),np.linspace(BX1+.1,XE,nq(72)),XS,(XE-np.array([1.6,1.4,1.2,1.,.85,.7,.6,.5,.4,.3,.2,.1,.05])) if getattr(ty,'TAIL_KIND','slant')=='blade' else [XS]],6))
    up=np.r_[np.linspace(0,26,nq(16)),np.linspace(26,92,nq(62))[1:]]; lo=np.linspace(92,180,nq(80)); ph=np.r_[up,lo[1:]]; return Ux(x),np.r_[-ph[::-1],ph[1:]]
def span_nodes(us,a,b):
    """grid nodes that enclose [a,b]"""
    i,j=np.searchsorted(us,[a,b]); return us[max(i-1,0):j+1]
def panel(fn,poly,us,vs,thick,uvfn,flip=False):
    """skin panel: outer surface + inner surface/edges (split at the texture strip seam)"""
    pg=Polygon(poly) if not isinstance(poly,Polygon) else poly; k=float(Ux(XS)); st=[(us[us<=k+1e-9],0),(us[us>=k-1e-9],1)] if us[0]<k-1e-6<us[-1] else [(us,None)]
    out=join([trim(fn,u,vs,pg.intersection(sbox(u[0],vs[0],u[-1],vs[-1])),uvfn=uvfn if i is None else fuse_uv(i),flip=flip) for u,i in st]); inn=out.copy(); inn.P=out.P-out.N*thick; inn=inn.flip()
    ed=join([reveal(fn,r,thick,inward=False,flip=flip) for r in ring_uv(pg.intersection(sbox(us[0],vs[0],us[-1],vs[-1])))]); return out,join([inn,ed])

# ---- end of the body: the exhaust of the APU cuts it off on a slant; a bare metal band runs round the opening (M: side view)
_END,_BAND=(np.array(getattr(ty,k,[(XE,-9.),(XE,9.)]),float) for k in ('TAIL_END','TAIL_BAND'))
def cut_line(which,ph):
    """x on the skin at the angles ph where the end (or the front edge of the metal band) is"""
    T_=_END if which=='end' else _BAND; cv=PchipInterpolator(T_[:,1],T_[:,0]); lo=np.full(np.shape(ph),XE-1.2 if not hasattr(ty,'DUCT') else XE-2.); hi=np.full(np.shape(ph),XE)
    for _ in range(44): m=(lo+hi)/2; z=z_mid(m)+radius(m,ph)*np.cos(np.radians(ph)); g=m<cv(np.clip(z,T_[0,1],T_[-1,1])); lo=np.where(g,m,lo); hi=np.where(g,hi,m)
    return (lo+hi)/2
def beyond(which,far=3.):
    ph=np.linspace(-180,180,361); u=Ux(cut_line(which,ph)); return Polygon(np.vstack([np.c_[u,ph],[(Ux(XE)+far,180),(Ux(XE)+far,-180)]])).buffer(0)
def blade_end(add):
    """777: the body ends in an upright blade with a small round edge; the APU blows out of an oval opening in its left side"""
    p=np.linspace(-180,180,nq(160)+1); E=Fx(np.full(len(p),XE),p); T_=np.gradient(E,axis=0); T_[0]=T_[-1]=E[1]-E[-2]; n=unit(np.c_[0*p,T_[:,2],-T_[:,1]]); c=E[:-1].mean(0); n=n*np.sign(((E-c)*n).sum(1))[:,None]; m=float(min(half_b(XE)*.9,.05)); a=np.linspace(0,np.pi/2,7); G=np.stack([E-n*m*(1-np.cos(v))+[m*np.sin(v),0,0] for v in a]); g=grid(G); g=g if (g.N[:,0]).mean()>0 else g.flip(); e=cap_loop(G[-1][:-1]); e=e if e.N[0][0]>0 else e.flip(); add('Fuselage','paint_grey',join([g,e]))
    x,z,a_,b_,s_=ty.APU_EX; sd=1 if s_=='R' else -1; t=np.linspace(0,2*np.pi,nq(56)+1)[:-1]; el=lambda k: side_poly(np.c_[x+(a_+k)*np.cos(t),z+(b_+k)*np.sin(t)],sd); q,o=el(0.),el(.045); us_=np.linspace(o[:,0].min()-1e-3,o[:,0].max()+1e-3,nq(14)); vs_=np.linspace(o[:,1].min()-.5,o[:,1].max()+.5,nq(14))
    add('Fuselage','titanium_nozzle',trim(F,us_,vs_,Polygon(o).buffer(0).difference(Polygon(q).buffer(0)))); P=F(q[:,0],q[:,1]); c=P.mean(0); ax=unit(np.array([.62,sd*.76,.12])); d=np.array([0.,.02,.05]); G=np.stack([c+(P-c)*(1-.06*k)-ax*k for k in d]+[c+(P-c)*.90-ax*.16]); G=np.concatenate([G,G[:,:1]],1); w=grid(G); w=w if ((c-ax*.05-w.P)*w.N).sum(1).mean()>0 else w.flip(); e=cap_loop(G[-1][:-1]); e=e if e.N[0]@ax>0 else e.flip(); add('Fuselage','exhaust_dark',join([w,e]))
    build.apu=(c,ax,.8*b_); return [Polygon(o).buffer(0)]
def build(sc):
    us,vs=skin_grid(); holes=[]; add=lambda n,m,me,par=None: sc.add(n,m,me,parent=par); split=np.searchsorted(us,Ux(XS)-1e-7)
    def tr(poly=None,hol=()):
        """trim over both texture strips"""
        out=[]
        for st,(a,b) in enumerate(((0,split),(split,len(us)-1))):
            u=us[a:b+1]; bx=sbox(u[0],vs[0],u[-1],vs[-1]); h=[g for g in hol if g.intersects(bx)]
            if poly is not None and not poly.intersects(bx): continue
            out.append(trim(F,u,vs,poly,h,uvfn=fuse_uv(st)))
        return join(out)
    def uvp(U,phi): return fuse_uv_x(xU(U),phi)
    # flight-deck windows: flat glass in a frame, retainer strip with screws, rubber seal on the glass
    fr=[]; gl=[]; rt=[]
    for sd in (1,-1):
        for i in range(1,NP+1):
            q=pane(i)*[1,sd]; holes.append(Polygon(q)); fr.append(reveal(F,q,.085,steps=2)); pg=Polygon(q); us_=np.linspace(q[:,0].min()-1e-3,q[:,0].max()+1e-3,nq(10)); vs_=np.linspace(q[:,1].min()-1e-2,q[:,1].max()+1e-2,nq(10)); m=trim(F,us_,vs_,pg)
            o=m.copy(); o.P=m.P-m.N*.005; inn=m.copy(); inn.P=m.P-m.N*.036; gl+=[o,inn.flip()]; ri=Polygon(q).difference(Polygon(pane(i,-.018)*[1,sd])); s2=trim(F,us_,vs_,ri); s2.P=s2.P-s2.N*.0035; fr.append(s2)
            ro=Polygon(pane(i,.034)*[1,sd]).difference(Polygon(pane(i,.0015)*[1,sd])); u2=np.linspace(us_[0]-.02,us_[-1]+.02,nq(12)); v2=np.linspace(vs_[0]-3.5,vs_[-1]+3.5,nq(14)); s3=trim(F,u2,v2,ro); s3.P=s3.P+s3.N*.0016; rt.append(s3)
    add('Fuselage','cockpit_frame',join(fr)); add('Fuselage','paint_grey',join(rt)); add('CockpitGlass','glass_cockpit',join(gl),'Fuselage')
    # dark lining behind the flight-deck openings (outside of any cockpit interior model, stops see-through)
    ph=[Polygon(pane(i)*[1,sd]) for sd in (1,-1) for i in range(1,NP+1)]; LX0,LX1,LZ=ty.LINING; ul=np.linspace(Ux(LX0),Ux(LX1),nq(40)); vl=np.linspace(-128,128,nq(70)); ln=trim(F,ul,vl,None,ph); ln.P=ln.P-ln.N*.055; ln=ln.flip()
    a=np.linspace(-180,180,49)[:-1]; bk=cap_loop(Fx(np.full(48,LX1),a)*[1,.97,.97]); bk=bk if bk.N[0][0]<0 else bk.flip(); xq=np.linspace(LX0+.2,LX1,14); fl=grid(np.array([[(x,s_*max(float(y_side(x,LZ))-.07,.05),LZ) for s_ in (-1,1)] for x in xq])); fl=fl if fl.N[0][2]>0 else fl.flip(); add('CockpitLining','cockpit_lining',join([ln,bk,fl]),'Fuselage')
    # cabin windows
    cg=[]; cr=[]; rng=np.random.default_rng(7)
    for sd,s_ in ((1,'R'),(-1,'L')):
        for x in WIN[s_]:
            q=side_poly(window_side(x),sd); holes.append(Polygon(q)); cr.append(reveal(F,q,.016)); m=trim(F,np.linspace(q[:,0].min(),q[:,0].max(),4),np.linspace(q[:,1].min(),q[:,1].max(),4),Polygon(q)); m.P=m.P-m.N*.013
            c=int(rng.choice(16,p=np.r_[np.full(12,.068),np.full(4,.046)])); lo,hi=q.min(0),q.max(0); t=(m.UV-lo)/(hi-lo); t[:,1]=np.where(sd>0,t[:,1],1-t[:,1]); m.UV=np.c_[(c%4+.03+.94*t[:,0])/4,(c//4+.03+.94*t[:,1])/4]; cg.append(m)
    add('Fuselage','window_seal',join(cr)); add('CabinWindows','glass_cabin',join(cg),'Fuselage')
    # doors (separate nodes; 6 mm gap all round, 90 mm deep jamb)
    def door(name,xz,sd,mat='paint_fuselage',thick=.05,gap=.006,win=None):
        q=side_poly(xz(0.),sd); h=side_poly(xz(gap),sd); holes.append(Polygon(h)); add('Fuselage','door_jamb',reveal(F,h,.09)); pg=Polygon(q); hl=[]
        if win is not None: w=side_poly(win,sd); hl=[Polygon(w)]; m=trim(F,np.linspace(w[:,0].min(),w[:,0].max(),4),np.linspace(w[:,1].min(),w[:,1].max(),4),Polygon(w)); m.P=m.P-m.N*.013; m.UV=m.UV*0+.12; add(name,'glass_cabin',m,'Fuselage'); add(name,'window_seal',reveal(F,w,.016),'Fuselage')
        uu=span_nodes(us,q[:,0].min(),q[:,0].max()); vv=vs[(vs>q[:,1].min()-4)&(vs<q[:,1].max()+4)]; pg2=pg.difference(hl[0]) if hl else pg
        o=trim(F,uu,vv,pg2,uvfn=uvp); add(name,mat,o,'Fuselage'); inn=trim(F,uu,vv,pg2); inn.P=inn.P-inn.N*thick; add(name,'door_inner',join([inn.flip(),reveal(F,q,thick,inward=False)]),'Fuselage'); return q
    for k,(xc,wd,z0,z1,kind) in DOORS.items(): door('DoorPax'+k,lambda g,k=k: door_side(k,g),1 if k[-1]=='R' else -1,win=rrect(xc,ty.DOOR_WIN[2],ty.DOOR_WIN[0],ty.DOOR_WIN[1],.07,n=6,ne=2) if kind=='A' else rrect(xc,WIN['L'][0][1],WIN_W,WIN_H,WIN_R,n=6,ne=2))
    for k,c in CARGO.items(): door('DoorCargo'+k,lambda g,c=c: rect_side(*c,.12,g),-1 if k in getattr(ty,'CARGO_L',()) else 1)
    if ty.APU_IN: xc,wd,z0,z1,s_=ty.APU_IN; door('APUInletDoor',lambda g: rect_side(xc,wd,z0,z1,.05,g),1 if s_=='R' else -1,thick=.02)
    # nose gear doors: openings in the skin; the panels are separate moving nodes
    jam=[]
    for sd,s_ in ((1,'R'),(-1,'L')):
        for w in PAIRS:
            nm=PAIRS[w][3]; q=nose_door(w,sd); q[:,1]=np.where(np.abs(q[:,1])>179.99,sd*180.,q[:,1]); h=nose_door(w,sd,.006); h[:,1]=np.clip(h[:,1],-180,180); holes.append(Polygon(h)); uu=span_nodes(us,q[:,0].min(),q[:,0].max()); vv=span_nodes(vs,q[:,1].min(),q[:,1].max())
            o,i=panel(F,Polygon(q).buffer(0),uu,np.unique(np.r_[vv,sd*180.]),.03,uvp); add(nm+s_,'paint_fuselage',o); add(nm+s_,'primer_bay',i)
        if BIG:
            nm='MainGearDoor'+s_; q=main_door()*[1,sd]; h=main_door(.008)*[1,sd]; holes.append(Polygon(h).buffer(0)); uu=span_nodes(us,q[:,0].min(),q[:,0].max()); vv=span_nodes(vs,q[:,1].min(),q[:,1].max()); o,i=panel(F,Polygon(q).buffer(0),uu,vv,.05,uvp); add(nm,'paint_fuselage',o); add(nm,'primer_bay',i); slot_=shapely.affinity.scale(leg_slot(),1,sd,origin=(0,0)); jam.append(_open_jamb(h,slot_)); holes.append(slot_.union(shapely.affinity.scale(root_opening(),1,sd,origin=(0,0))).buffer(0))
            if hasattr(ty,'BB'):
                B=ty.BB; h=_rect_low(B['x0'],B['x1'],B['y0'],B['y1'],.04,.006)*[1,sd]; holes.append(Polygon(h).buffer(0)); jam.append(reveal(F,h,.06))
                for nm,xa,xb,yh,yf in body_leaves(): q=_rect_low(xa+(.004 if xa>B['x0'] else 0),xb-(.004 if xb<B['x1'] else 0),min(yh,yf)+(.004 if yh>yf else 0),max(yh,yf)-(.004 if yh<yf else 0),.03)*[1,sd]; uu=span_nodes(us,q[:,0].min(),q[:,0].max()); vv=span_nodes(vs,q[:,1].min(),q[:,1].max()); o,i=panel(F,Polygon(q).buffer(0),uu,vv,.045,uvp); add(nm+s_,'paint_fuselage',o); add(nm+s_,'primer_bay',i)
            continue
        w=shapely.affinity.scale(well(.006),1,sd,origin=(0,0)); holes.append(w); r=np.asarray(w.exterior.coords)[:-1]; jam.append(reveal(F,r,.10))
        m=wheel_lip(False); add('Fuselage','rubber_seal',m if sd>0 else m.mirror()); [add('Fuselage',k,m if sd>0 else m.mirror()) for k,m in zip(('paint_wing2','steel'),lip_frame(False))]                       # rubber lip round the wheel; its piece across the slot sits on the leg door (gear.py)
    # openings of the ram-air inlets (duct: details.py) and wells of the retractable landing lights
    for sd in (1,-1):
        P_=ty.SPOTS.get('PACK')
        if P_: x0_,yc_,hw_,ln_,_=P_; f=np.linspace(0,1,30); w=hw_*(.34+.66*f**.8); q=np.vstack([np.c_[x0_+ln_*f,yc_+w],np.c_[x0_+ln_*f,yc_-w][::-1]]); holes.append(Polygon(plan_poly(dens(q,3),False)*[1,sd]).buffer(0))
        P_=ty.SPOTS.get('RETR')
        if P_:
            a=np.linspace(0,2*np.pi,nq(40)+1)[:-1]; q=plan_poly(np.c_[P_[0]+.104*np.cos(a),P_[1]+.104*np.sin(a)],False)*[1,sd]; holes.append(Polygon(q).buffer(0)); jam.append(reveal(F,q,.11)); m=trim(F,np.linspace(q[:,0].min(),q[:,0].max(),4),np.linspace(q[:,1].min(),q[:,1].max(),4),Polygon(q).buffer(0)); m.P=m.P-m.N*.11; add('Fuselage','bay_dark',m)
    if getattr(ty,'TAIL_KIND','slant')=='blade': h=blade_end(add); add('Fuselage','paint_fuselage',tr(None,holes+h)); add('Fuselage','rubber_seal',join(jam)); return holes
    end=beyond('end'); band=beyond('band'); holes_=holes+[band]; add('Fuselage','paint_fuselage',tr(None,holes_)); add('Fuselage','rubber_seal',join(jam))
    # APU exhaust: metal band, rolled edge, pipe
    b=band.difference(end)
    if hasattr(ty,'DUCT'):                                                    # 727: openings for the reverser doors of the middle engine
        import trijet
        for h in trijet.openings(): b=b.difference(h)
    q=np.asarray(max(b.geoms,key=lambda g:g.area).exterior.coords if b.geom_type=='MultiPolygon' else b.exterior.coords); uu=span_nodes(us,q[:,0].min(),Ux(XE)); add('Fuselage','titanium_nozzle',trim(F,uu,vs,b))
    p=np.linspace(-180,180,nq(128)+1); x=cut_line('end',p); E=Fx(x,p); c=E[:-1].mean(0); n=unit(np.linalg.svd(E-c)[2][2]); n=n*np.sign(n[0]); rg=[(1,0),(.985,.004),(.955,0.),(.93,-.03),(.90,-.35),(.55,-.60),(0,-.62)]; G=np.stack([c+(E-c)*k+n*dx for k,dx in rg]); g1=grid(G[:4]); g1=g1 if (g1.N@n).mean()>0 else g1.flip(); g2=grid(G[3:]); g2=g2 if ((g2.P-c)*g2.N)[:nq(128)].sum()<0 else g2.flip(); add('Fuselage','titanium_nozzle',g1); add('Fuselage','exhaust_dark',g2)
    build.apu=(c,n,.8*float(np.linalg.norm(E-c,axis=1).min())); return holes
def apu_door():
    """air inlet door of the APU: hinged at its rear edge, front edge swings into the body"""
    xc,wd,z0,z1,s_=ty.APU_IN; sd=1 if s_=='R' else -1; P=[Fx(xc+wd/2,float(phi_at_z(xc+wd/2,z,sd))) for z in (z0,z1)]; ax=unit(P[1]-P[0]); f=Fx(xc-wd/2,float(phi_at_z(xc-wd/2,.5*(z0+z1),sd)))-P[0]; inw=np.array([0,-sd,0.]); s=1. if np.cross(ax,f)@inw>0 else -1.
    return dict(node='APUInletDoor',type='rotate',axis=[round(float(v)*s,6) for v in ax],pivot=[round(float(v),4) for v in P[0]],prop='sys/apu/flap',table=[[0,0],[1,38]])
