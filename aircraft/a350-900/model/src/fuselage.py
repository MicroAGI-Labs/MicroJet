"""A350-900 fuselage surface: crown/keel/half-breadth lines measured on the Airbus AC drawings (sheets 2-2-0, 2-7-0) and fitted with
constrained smoothing splines; belly fairing blended into the same surface.  Param space (U,phi): x=U^2/(U+1), phi = polar angle from the
crown (deg, + right) around the waterline centre."""
import numpy as np
from scipy.interpolate import BSpline, PchipInterpolator, RegularGridInterpolator
from geom import *
import variant as V; from variant import un,out,R
XE=65.26                                                                   # tail-cone end (APU exhaust plane)
def pspline(x,y,knots,lam,cons=(),w=None,k=5,m=3):
    """penalised B-spline LSQ with equality constraints [(x,deriv,value)]"""
    x=np.asarray(x,float); y=np.asarray(y,float); t=np.r_[[knots[0]]*k,knots,[knots[-1]]*k]; n=len(t)-k-1; w=np.ones(len(x)) if w is None else np.asarray(w,float)
    B=BSpline.design_matrix(np.clip(x,knots[0],knots[-1]-1e-9),t,k).toarray(); I=np.eye(n); g=np.linspace(knots[0],knots[-1]-1e-9,400)
    D=np.column_stack([BSpline(t,I[i],k).derivative(m)(g) for i in range(n)]); A=B.T@(w[:,None]*B)+lam*D.T@D/len(g); b=B.T@(w*y)
    C=np.array([[BSpline(t,I[i],k).derivative(d)(min(cx,knots[-1]-1e-9)) if d else BSpline(t,I[i],k)(min(cx,knots[-1]-1e-9)) for i in range(n)] for cx,d,_ in cons]).reshape(len(cons),n); d=np.array([c[2] for c in cons])
    K=np.block([[A,C.T],[C,np.zeros((len(cons),)*2)]]); s=np.linalg.lstsq(K,np.r_[b,d],rcond=None)[0][:n]; return BSpline(t,s,k)
_x=np.array([.02,.05,.1,.15,.2,.3,.4,.5,.6,.8,1,1.2,1.4,1.6,1.8,2,2.1,2.2,2.3,2.4,2.5,2.6,2.7,2.8,2.9,3,3.2,3.4,3.6,3.8,4,4.5,5,5.5,6,6.5,7,7.5,8,8.5,9,9.5])
_x=_x/1.018                                                               # sheet 2-7-0 section A-A is stretched 1.8 % in x
_zt=np.array([-1.321,-1.238,-1.148,-1.074,-1.008,-.885,-.769,-.671,-.58,-.399,-.226,-.07,.087,.243,.41,.605,.704,.803,.91,1.017,1.124,1.231,1.321,1.408,1.486,1.56,1.692,1.807,1.914,2.013,2.095,2.284,2.441,2.572,2.688,2.778,2.852,2.91,2.959,3.0,3.025,3.037])
_zb=np.array([-1.592,-1.666,-1.749,-1.815,-1.864,-1.946,-2.029,-2.086,-2.144,-2.243,-2.325,-2.399,-2.465,-2.522,-2.572,-2.621,-2.646,-2.671,-2.687,-2.712,-2.728,-2.745,-2.761,-2.778,-2.794,-2.81,-2.843,-2.868,-2.893,-2.917,-2.942,-2.983,-3.016,-3.033,-3.041,-3.043,-3.045,-3.045,-3.045,-3.045,-3.045,-3.045])
_hx=np.array([.05,.08,.112,.143,.174,.205,.236,.39,.554,.719,.883,1.047,1.211,1.376,1.54,1.704,1.869,2.033,2.197,2.361,2.526,2.69,2.854,3.018,3.183,3.347,3.511,3.676,3.84,4.004,4.168,4.333,4.497,4.661,6.304,6.468,6.632,6.797,6.961,7.125,7.29,7.454,7.618,7.782,7.947,8.111,8.275,8.439,8.604,8.768,8.932,9.5,10,10.5])
_hb=np.array([.165,.215,.262,.3,.335,.367,.4,.544,.657,.765,.857,.945,1.027,1.104,1.176,1.242,1.304,1.366,1.427,1.478,1.54,1.591,1.643,1.694,1.745,1.797,1.848,1.889,1.94,1.982,2.023,2.069,2.11,2.151,2.498,2.526,2.556,2.582,2.609,2.633,2.659,2.683,2.705,2.726,2.746,2.767,2.787,2.803,2.823,2.839,2.854,2.907,2.94,2.962])
ZT0=-1.452
_tk=np.sqrt(np.r_[0,.06,.3,.8,1.4,2.0,2.5,3.0,3.8,5,6.5,8.2,10.4]); _k2=np.sqrt(np.r_[0,.1,.5,1.3,2.6,4.2,6.2]); _k3=np.sqrt(np.r_[0,.1,.5,1.4,2.8,4.6,6.8,9,11.6])
_NT=pspline(np.sqrt(_x),_zt,_tk,3e-6,[(0,0,ZT0),(np.sqrt(10.4),0,3.045),(np.sqrt(10.4),1,0),(np.sqrt(10.4),2,0)])
_NB=pspline(np.sqrt(_x[:36]),_zb[:36],_k2,1e-5,[(0,0,ZT0),(np.sqrt(6.2),0,-3.045),(np.sqrt(6.2),1,0),(np.sqrt(6.2),2,0)])
_NH=pspline(np.sqrt(_hx),_hb,_k3,1e-5,[(0,0,0),(np.sqrt(11.6),0,2.98),(np.sqrt(11.6),1,0),(np.sqrt(11.6),2,0)])
_tx=np.arange(48,66.); 
_TT=pspline(np.r_[49,50,51,52,53,54,56,58,60,62,64,65.2],np.r_[3.02,2.995,2.955,2.90,2.84,2.765,2.60,2.43,2.255,2.07,1.87,1.725],np.r_[46.5,50,54,59,XE+.01],2e-2,[(46.5,0,3.045),(46.5,1,0),(46.5,2,0)])
_TB=pspline(np.arange(45.,66),np.r_[-3.012,-2.95,-2.878,-2.785,-2.665,-2.52,-2.345,-2.15,-1.94,-1.71,-1.475,-1.235,-1.0,-.755,-.51,-.265,-.02,.225,.47,.715,.93],np.r_[43.3,46,49,52.5,57,61,XE+.01],2e-2,[(43.3,0,-3.045),(43.3,1,0),(43.3,2,0)])
_TH=pspline(np.r_[47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,65.26],np.r_[2.972,2.96,2.94,2.90,2.83,2.725,2.595,2.43,2.225,2.005,1.765,1.54,1.33,1.16,1.02,.90,.77,.60,.37,.30],np.r_[44.5,48,51,54,57,60,63,XE+.01],1e-2,[(44.5,0,2.98),(44.5,1,0),(44.5,2,0),(XE,0,.30)])
def line(n,t,x,n1,t0,c):
    x=np.asarray(un(x),float); s=np.sqrt(np.clip(x,0,None)); return np.where(x<n1,n(np.minimum(s,np.sqrt(n1)-1e-9)),np.where(x>t0,t(np.clip(x,t0,XE)),c))
def z_top(x): return line(_NT,_TT,x,10.4,46.5,3.045)
def z_bot(x): return line(_NB,_TB,x,6.2,43.3,-3.045)
def half_b(x): return line(_NH,_TH,x,11.6,44.5,2.98)
_zm=PchipInterpolator([0,.35,1,2,3,4,5.5,7.5,10,13,42,47,52,57,61,65.3],[ZT0,-1.37,-1.17,-.90,-.73,-.58,-.36,-.10,.07,.1,.1,.16,.42,.86,1.13,1.32])
def z_mid(x): return _zm(np.clip(un(x),0,65.3))
# ---- belly fairing: half width, bottom and shape exponents along x
_bw=PchipInterpolator([19.0,19.6,20.4,21.4,22.6,24,28,37,39,41,42.4,43.6],[2.02,2.33,2.60,2.80,2.95,3.03,3.05,3.05,3.02,2.88,2.62,2.2])
_bz=PchipInterpolator([19.0,19.6,20.6,22,24,27,31,34,36,38,40,42,43.6],[-2.62,-2.83,-3.045,-3.20,-3.40,-3.535,-3.575,-3.555,-3.49,-3.36,-3.20,-3.03,-2.85])
_bn=PchipInterpolator([19,21,24,28,36,39,41,43.6],[2.5,2.9,4.3,6.4,6.2,4.6,3.5,2.5])
def softmax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b*(1-h)+a*h+k*h*(1-h)
def xU(U): U=np.asarray(U,float); return U*U/(U+1.)
def Ux(x): x=np.asarray(x,float); return (x+np.sqrt(x*x+4*x))/2
def radius(x,phi,belly=True):
    x,phi=np.broadcast_arrays(np.asarray(x,float),np.asarray(phi,float))
    if x.ndim==0: return radius(x[None],phi[None],belly)[0]
    p=np.abs(phi); s,c=np.abs(np.sin(np.radians(phi))),np.cos(np.radians(phi)); w=np.maximum(half_b(x),1e-9); zm=z_mid(x); hu=np.maximum(z_top(x)-zm,1e-9); hl=np.maximum(zm-z_bot(x),1e-9)
    q=np.clip((p-62)/56,0,1); h=hu+(hl-hu)*q*q*q*(q*(6*q-15)+10); r=1/np.sqrt((s/w)**2+(c/h)**2)
    if not belly: return r
    xd=un(x); m=(xd>18.6)&(xd<43.6)&(p>60)
    if np.any(m):
        xm=xd[m]; sm,cm,rm=s[m],-c[m],r[m]; zmm=zm[m]; n=_bn(xm); wb=_bw(xm); hb=zmm-_bz(xm)
        rb=1/((sm/wb)**n+(np.maximum(cm,0)/hb)**n)**(1/n); on=np.clip((p[m]-95)/17,0,1); on=on*on*(3-2*on); rb=rm-.4+on*(rb-rm+.4)
        r=r.copy(); r[m]=softmax(rb,rm,.06)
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
XS,SPAN=(36.5,36.8) if V.LONG else (33.0,33.3); _gx=np.unique(np.r_[xU(np.linspace(0,8,260)),np.linspace(6,XE,520)]); _gp=np.linspace(0,180,361)
_X,_P=np.meshgrid(_gx,_gp,indexing='ij'); _pt=F(Ux(_X),_P); _G=np.concatenate([np.zeros((len(_gx),1)),np.cumsum(np.linalg.norm(np.diff(_pt,axis=1),axis=2),axis=1)],1); GIRTH=np.maximum(_G[:,-1],1e-6); _G=_G/GIRTH[:,None]; _G[0]=_G[1]
_gi=RegularGridInterpolator((_gx,_gp),_G,bounds_error=False,fill_value=None)
def gfrac(x,phi): return np.sign(phi)*_gi(np.stack([np.clip(un(x),0,XE),np.abs(phi)],-1))
def girth(x): return np.interp(un(x),_gx,GIRTH)
def phi_of_g(x,g):
    """inverse chart: x (n,), g (m,) -> phi (n,m)"""
    x=un(x); out=np.empty((len(x),len(g))); ag=np.abs(g)
    for i,xx in enumerate(x):
        k=np.clip(np.searchsorted(_gx,xx)-1,0,len(_gx)-2); t=(xx-_gx[k])/(_gx[k+1]-_gx[k]); out[i]=np.sign(g)*np.interp(ag,(1-t)*_G[k]+t*_G[k+1],_gp)
    return out
def fuse_uv(strip):
    def f(U,phi):
        x=xU(U); g=gfrac(x,phi); x=out(x); return np.stack([(x-(XS if strip else 0.)+.1)/SPAN,(.75 if strip else .25)+.246*g],-1)
    return f
def fuse_uv_x(x,phi): g=gfrac(x,phi); x=out(x); s=np.asarray(x)>XS; return np.stack([(x-np.where(s,XS,0.)+.1)/SPAN,np.where(s,.75,.25)+.246*g],-1)
# ---- outlines (x,z side view) -> (U,phi) polygons
def dens(p,n=4): p=np.asarray(p,float); q=np.roll(p,-1,0); return np.concatenate([p+(q-p)*t for t in np.linspace(0,1,n,endpoint=False)],1).reshape(-1,2)
def side_poly(xz,side=1): p=np.asarray(xz,float); ph=phi_at_z(p[:,0],p[:,1],side); return np.c_[Ux(p[:,0]),ph]
def plan_poly(xy,top=True): p=np.asarray(xy,float); return np.c_[Ux(p[:,0]),phi_at_y(p[:,0],p[:,1],top)]
WIN_X=np.r_[8.39+.634*np.arange(22),24.84+.6665*np.arange(24),44.02+.6295*np.arange(23)] if V.LONG else np.r_[8.39+.634*np.arange(15),20.40+.6665*np.arange(24),39.57+.6295*np.arange(19)]   # real stations
WIN_Z=.69; WIN_W,WIN_H,WIN_R=.285,.435,.138
DOORS={'1':(6.82,1.25,-.40,1.76),'2':(18.86,1.25,-.40,1.76),'3':(37.93,1.25,-.40,1.71),'4':(52.55,1.25,-.40,1.76)}
def window_side(x,grow=0.): return rrect(x,WIN_Z,WIN_W+2*grow,WIN_H+2*grow,WIN_R+grow,n=6,ne=2)
def door_side(k,grow=0.):
    xc,w,z0,z1=DOORS[k]; w=w/2+grow; z=np.array([z0-grow,z1+grow]); sl={'1':.035,'4':-.02}.get(k,0.)                    # door 1 follows the tapered nose frames
    f=lambda x,zz: x+sl*(zz-.2)**2*np.sign(zz-.2) if k=='1' else x+sl*(zz-.6)
    p=rounded_poly([(xc-w,z[0]),(xc+w,z[0]),(xc+w,z[1]),(xc-w,z[1])],.16+grow,n=8,ne=6); p[:,0]=f(p[:,0],p[:,1]); return p
def rect_side(xc,w,z0,z1,r=.12,grow=0.): return rounded_poly([(xc-w/2-grow,z0-grow),(xc+w/2+grow,z0-grow),(xc+w/2+grow,z1+grow),(xc-w/2-grow,z1+grow)],r+grow,n=8,ne=8)
if V.LONG: DOORS['2']=(23.30-V.WING,1.25,-.40,1.76); DOORS['3']=(42.38-V.WING,1.25,-.40,1.71); DOORS['4']=(59.53-V.TAIL,1.25,-.40,1.76)   # design stations; both middle doors one frame further from the nose than the wing
CARGO_F=(11.68,2.91,-2.50,-.47); CARGO_A=(47.30,2.85,-2.42,-.47); BULK=(56.89-V.TAIL if V.LONG else 49.99,.95,-2.05,-1.30)
# cockpit panes: windshield from the plan view (x,y), side panes from the side view (x,z)
def pane(i,grow=0.):
    """(U,phi) outline of cockpit pane 1 (windshield) 2 (lateral) 3 (aft), right hand side"""
    if i==1: q=plan_poly(rounded_poly([(1.852,.072),(2.375,.072),(2.735,.705),(2.425,1.02)],[.07,.085,.075,.085],bulge=[0,.004,.004,.085],n=9,ne=9))
    elif i==2: q=side_poly(rounded_poly([(2.465,.55),(3.12,.335),(3.12,1.145),(2.80,1.145)],[.10,.075,.07,.11],bulge=[.018,0,.006,-.006],n=9,ne=9))
    else: q=side_poly(rounded_poly([(3.215,.358),(3.53,.40),(3.725,.64),(3.55,1.02),(3.36,1.135),(3.215,1.135)],[.075,.20,.24,.20,.10,.06],bulge=[.012,.01,.012,.01,0,0],n=9,ne=5))
    return q if grow==0 else offset_uvphi(q,grow)
def offset_uvphi(q,d):
    """offset an outline by d metres measured on the surface"""
    c=q.mean(0); x=xU(c[0]); P0=Fx(x,c[1]); su=np.linalg.norm(F(c[0]+1e-3,c[1])-P0)/1e-3; sv=np.linalg.norm(F(c[0],c[1]+1e-2)-P0)/1e-2; g=Polygon(q*[su,sv]).buffer(d,quad_segs=6); return np.asarray(g.exterior.coords)[:-1]/[su,sv]

# ---------- mesh build ----------
NB_F=(1.345,3.53,.74); NB_A=(3.53,4.86,.60); MB=(30.87+V.WING,34.89+V.WING+V.BAY,.40,-3.03)      # nose-gear fwd/aft doors (x0,x1,|y|), main door (x0,x1,y hinge,z outer edge)
def nose_door(which,side,grow=0.):
    x0,x1,w=NB_F if which=='F' else NB_A; q=dens([(x0-grow,-grow),(x1+grow,-grow),(x1+grow,w+grow),(x0-grow,w+grow)],10); p=plan_poly(np.c_[q[:,0],np.maximum(q[:,1],0)],top=False); p[:,1]=np.where(q[:,1]<=0,180.+0*q[:,1],p[:,1]); return p*[1,side]
def main_door(side,grow=0.):
    """belly door incl. the narrower extension that closes the side of the leg slot up to the wing root"""
    x0,x1,yi,zo=MB; g=grow; pi=phi_at_y(np.array([x0,x1]),yi-g,False); po=phi_at_z(np.array([x0+.35,x1-.45]),zo+g); q=rounded_poly([(Ux(x0-g),pi[0]),(Ux(x1+g),pi[1]),(Ux(x1+g-.05),po[1]),(Ux(x0-g+.05),po[0])],[.05,.05,.35,.35],n=8,ne=14)
    e=side_poly(np.vstack([np.linspace(a,b,14)[:-1] for a,b in (((32.15-g,-3.2),(34.12+g,-3.2)),((34.12+g,-3.2),(34.12+g,-1.95)),((34.12+g,-1.95),(32.15-g,-1.95)),((32.15-g,-1.95),(32.15-g,-3.2)))])+[V.WING,0]); m=Polygon(q).union(Polygon(e))
    if g<=0: w=side_poly(np.vstack([np.c_[np.linspace(32.0,34.3,20),np.interp(np.linspace(32.0,34.3,20),[32.15,34.12],[MB_TOP[0],MB_TOP[1]])],[(34.3,-1.8),(32.0,-1.8)]])+[V.WING,0]); m=m.difference(Polygon(w))
    return np.asarray(m.exterior.coords)[:-1]*[1,side]
MB_TOP=(-2.492,-2.032)                                                             # top edge of the door extension (just under the wing root), set by the wing junction
LEGSLOT=(32.15,34.12,-3.015,-1.95)                                         # opening between belly door and wing root for the main-gear leg
def leg_slot(side):
    x0,x1,z0,z1=LEGSLOT; q=side_poly(np.vstack([np.linspace(a,b,12)[:-1] for a,b in (((x0,z0),(x1,z0)),((x1,z0),(x1,z1)),((x1,z1),(x0,z1)),((x0,z1),(x0,z0)))]),side); return q
def skin_grid():
    x=np.unique(np.round(np.r_[xU(np.linspace(1e-3,Ux(4.2),nq(74))),np.linspace(4.2,11,nq(48)),np.linspace(11,19,nq(18)),np.linspace(19,24,nq(26)),np.linspace(24,34,nq(24)),np.linspace(34,43.6,nq(48)),np.linspace(43.6,XE,nq(60))],6)); x=np.unique(np.round(np.r_[R(x),XS,*[np.linspace(a,b,7) for a,b in zip(V._kr[1:-1:2],V._kr[2:-1:2])]],6))
    k=nq(56); up=np.linspace(0,84,k//2); lo=np.linspace(84,180,nq(50)); ph=np.r_[up,lo[1:]]; return Ux(x),np.r_[-ph[::-1],ph[1:]]
def wpoly(p): return Polygon(p)
def span_nodes(us,a,b):
    """grid nodes that enclose [a,b]"""
    i,j=np.searchsorted(us,[a,b]); return us[max(i-1,0):j+1]
def panel(fn,poly,us,vs,thick,uvfn,flip=False):
    """skin panel: outer surface + inner surface/edges (split at the texture strip seam)"""
    pg=Polygon(poly) if not isinstance(poly,Polygon) else poly; k=float(Ux(XS)); st=[(us[us<=k+1e-9],0),(us[us>=k-1e-9],1)] if us[0]<k-1e-6<us[-1] else [(us,None)]
    out=join([trim(fn,u,vs,pg.intersection(sbox(u[0],vs[0],u[-1],vs[-1])),uvfn=uvfn if i is None else fuse_uv(i),flip=flip) for u,i in st]); inn=out.copy(); inn.P=out.P-out.N*thick; inn=inn.flip()
    ed=join([reveal(fn,r,thick,inward=False,flip=flip) for r in ring_uv(pg.intersection(sbox(us[0],vs[0],us[-1],vs[-1])))]); return out,join([inn,ed])

def build(sc):
    side_poly=lambda xz,sd=1,f=globals()['side_poly']: f(np.c_[R(np.asarray(xz)[:,0]),np.asarray(xz)[:,1]],sd); side_real=globals()['side_poly']   # doors are listed with design stations
    us,vs=skin_grid(); xs=xU(us); holes=[]; dt=[]; add=lambda n,m,me,par=None: sc.add(n,m,me,parent=par)
    split=np.searchsorted(us,Ux(XS)-1e-7)
    def tr(poly=None,hol=()):
        """trim over both texture strips"""
        out=[]
        for st,(a,b) in enumerate(((0,split),(split,len(us)-1))):
            u=us[a:b+1]; bx=sbox(u[0],vs[0],u[-1],vs[-1]); h=[g for g in hol if g.intersects(bx)]
            if poly is not None and not poly.intersects(bx): continue
            out.append(trim(F,u,vs,poly,h,uvfn=fuse_uv(st)))
        return join(out)
    def uvp(U,phi): return fuse_uv_x(xU(U),phi)
    # cockpit panes: openings with frame thickness, glass as separate mesh
    fr=[]; gl=[]
    for sd in (1,-1):
        for i in (1,2,3):
            q=pane(i)*[1,sd]; holes.append(Polygon(q)); fr.append(reveal(F,q,.085,steps=2)); pg=Polygon(q); m=trim(F,np.linspace(q[:,0].min()-1e-3,q[:,0].max()+1e-3,nq(14)),np.linspace(q[:,1].min()-1e-2,q[:,1].max()+1e-2,nq(14)),pg)
            o=m.copy(); o.P=m.P-m.N*.006; inn=m.copy(); inn.P=m.P-m.N*.034; gl+=[o,inn.flip()]
            ri=Polygon(q).difference(Polygon(offset_uvphi(q,-.022))); s2=trim(F,np.linspace(q[:,0].min()-1e-3,q[:,0].max()+1e-3,8),np.linspace(q[:,1].min()-1e-2,q[:,1].max()+1e-2,8),ri); s2.P=s2.P-s2.N*.0045; fr.append(s2)   # gasket ring over the glass edge
    add('Fuselage','cockpit_frame',join(fr)); add('CockpitGlass','glass_cockpit',join(gl),'Fuselage')
    # dark lining behind the flight-deck openings (outside of any cockpit interior model, stops see-through)
    ph=[Polygon(pane(i)*[1,sd]) for sd in (1,-1) for i in (1,2,3)]; ul=np.linspace(Ux(1.25),Ux(4.9),nq(40)); vl=np.linspace(-128,128,nq(70)); ln=trim(F,ul,vl,None,ph); ln.P=ln.P-ln.N*.088; ln=ln.flip()
    a=np.linspace(-180,180,49)[:-1]; bk=cap_loop(Fx(np.full(48,4.9),a)*[1,.97,.97]); bk=bk if bk.N[0][0]<0 else bk.flip(); xq=np.linspace(1.25,4.9,14); fl=grid(np.array([[(x,s_*max(float(y_side(x,-1.30))-.07,.05),-1.30) for s_ in (-1,1)] for x in xq])); fl=fl if fl.N[0][2]>0 else fl.flip(); add('CockpitLining','cockpit_lining',join([ln,bk,fl]),'Fuselage')
    # cabin windows
    cg=[]; cr=[]; rng=np.random.default_rng(7); 
    for sd in (1,-1):
        for x in WIN_X:
            q=side_real(window_side(x),sd); holes.append(Polygon(q)); cr.append(reveal(F,q,.016)); m=trim(F,np.linspace(q[:,0].min(),q[:,0].max(),4),np.linspace(q[:,1].min(),q[:,1].max(),4),Polygon(q)); m.P=m.P-m.N*.013
            c=int(rng.choice(16,p=np.r_[np.full(12,.068),np.full(4,.046)])); lo,hi=q.min(0),q.max(0); t=(m.UV-lo)/(hi-lo); t[:,1]=np.where(sd>0,t[:,1],1-t[:,1]); m.UV=np.c_[(c%4+.03+.94*t[:,0])/4,(c//4+.03+.94*t[:,1])/4]; cg.append(m)
    add('Fuselage','window_seal',join(cr)); add('CabinWindows','glass_cabin',join(cg),'Fuselage')
    # doors (separate nodes; 7 mm perimeter gap, 45 mm deep jamb)
    def door(name,xz,sd,mat='paint_fuselage',thick=.05,gap=.007,win=None):
        q=side_poly(xz(0.),sd); h=side_poly(xz(gap),sd); holes.append(Polygon(h)); rv=reveal(F,h,.09); add('Fuselage','door_jamb',rv); pg=Polygon(q); hl=[]
        if win is not None: w=side_poly(win,sd); hl=[Polygon(w)]; m=trim(F,np.linspace(w[:,0].min(),w[:,0].max(),4),np.linspace(w[:,1].min(),w[:,1].max(),4),Polygon(w)); m.P=m.P-m.N*.013; m.UV=m.UV*0+.12; add(name,'glass_cabin',m,'Fuselage'); add(name,'window_seal',reveal(F,w,.016),'Fuselage')
        a,b=np.searchsorted(us,[q[:,0].min(),q[:,0].max()]); uu=us[max(a-1,0):b+1]; vv=vs[(vs>q[:,1].min()-4)&(vs<q[:,1].max()+4)]; pg2=pg.difference(hl[0]) if hl else pg
        o=trim(F,uu,vv,pg2,uvfn=uvp); add(name,mat,o,'Fuselage'); inn=trim(F,uu,vv,pg2); inn.P=inn.P-inn.N*thick; ed=[reveal(F,q,thick,inward=False)]; add(name,'door_inner',join([inn.flip(),*ed]),'Fuselage'); return q
    for k in '1234':
        for sd,s_ in ((1,'R'),(-1,'L')):
            xc=DOORS[k][0]; door('DoorPax'+k+s_,lambda g,k=k: door_side(k,g),sd,win=rrect(xc+(.012 if k=='1' else 0.),.86,.17,.27,.08,n=6,ne=2))
    door('DoorCargoFwd',lambda g: rect_side(*CARGO_F,.12,g),1); door('DoorCargoAft',lambda g: rect_side(*CARGO_A,.12,g),1); door('DoorCargoBulk',lambda g: rect_side(*BULK,.10,g),-1)
    # gear doors: openings in the skin; the panels are separate animated nodes
    jam=[]
    for sd,s_ in ((1,'R'),(-1,'L')):
        for w,nm in (('F','NoseGearDoorFwd'),('A','NoseGearDoorAft')):
            q=nose_door(w,sd); q[:,1]=np.where(np.abs(q[:,1])>179.99,sd*180.,q[:,1]); h=nose_door(w,sd,.006); h[:,1]=np.clip(h[:,1],-180,180); holes.append(Polygon(h)); uu=span_nodes(us,q[:,0].min(),q[:,0].max()); vv=span_nodes(vs,q[:,1].min(),q[:,1].max())
            q2=shapely.affinity.scale(Polygon(q),1,1) ; o,i=panel(F,Polygon(q).buffer(0),uu,np.unique(np.r_[vv,sd*180.]),.035,uvp); add(nm+s_,'paint_fuselage',o); add(nm+s_,'primer_bay',i)
        q=main_door(sd); h=main_door(sd,.008); holes.append(Polygon(h)); uu=span_nodes(us,q[:,0].min(),q[:,0].max()); vv=span_nodes(vs,q[:,1].min(),q[:,1].max()); o,i=panel(F,Polygon(q),uu,vv,.05,uvp); add('MainGearDoor'+s_,'paint_fuselage',o); add('MainGearDoor'+s_,'primer_bay',i)
        jam.append(reveal(F,h,.12))
    # wing/gear-leg slot in the belly side is hidden by the leg door; skin itself:
    sk=tr(None,holes); add('Fuselage','paint_fuselage',sk); add('Fuselage','primer_bay',join(jam))
    # aft wing-root fairing (wedge behind the flap root, rear view of sheet 2-3-0)
    # it narrows over its last five metres and runs out flush with the skin
    XF=43.3; n=nq(76); X=np.linspace(33.2,XF,n); k=18; wy=PchipInterpolator([33.2,34.6,35.8,36.8,38.4,39.4,40.4,41.4,XF],[2.9,3.24,3.41,3.41,3.27,3.13,2.98,2.84,2.62]); za=PchipInterpolator([33.2,35,36.5,37.8,39.5,41.1,42.4,XF],[-.95,-.52,-.44,-.55,-.92,-1.34,-1.72,-1.98]); zb=PchipInterpolator([33.2,36,39,41.4,XF],[-2.06,-2.02,-2.04,-2.06,-2.08])
    sec=[]
    for x in X:
        y0=lambda z: y_side(x+V.WING,z,False)-.015
        e=np.clip((x-38.2)/(XF-.15-38.2),0,1); e=e*e*(3-2*e); ys=float(y_side(x+V.WING,zb(x)))-.012
        A=np.array([y0(za(x)),za(x)]); B=np.array([wy(x)*(1-e)+ys*e,zb(x)]); T=np.array([y0(za(x)-.05)-A[0],-.05]); T/=np.hypot(*T); L=np.hypot(*(B-A)); t=np.linspace(0,1,k)[:,None]; c1=A+T*.36*L; c2=B-(B-A)*.38
        up=(1-t)**3*A+3*(1-t)**2*t*c1+3*(1-t)*t*t*c2+t**3*B; C=np.array([min(2.55,float(y_side(x+V.WING,zb(x)-.36))-.03),zb(x)-.36]); lo=B+(C-B)*np.linspace(0,1,7)[:,None]; lo[:,1]-=.05*(1-e)*np.sin(np.pi*np.linspace(0,1,7)); sec.append((up,lo))
    for sd in (1,-1):
        for q in (0,1):
            P=np.array([np.c_[np.full(len(s_[q]),x+V.WING),s_[q]] for x,s_ in zip(X,sec)]); P[...,1]*=sd; m=grid(P,out=(37.+V.WING,0,-1.6)); m.uv(lambda p: fuse_uv_x(p[:,0],np.degrees(np.arctan2(p[:,1],p[:,2]-z_mid(p[:,0]))))); add('Fuselage','paint_fuselage',m)
    # APU exhaust: end ring, inner pipe
    p=np.radians(np.linspace(0,360,nq(72)+1)); XR=float(R(XE)); E=F(np.full(p.shape,Ux(XR)),np.degrees(p)-180); c=np.array([XR,0,z_mid(XR)+.0]); c[2]=E[:,2].mean()
    rg=[(1,0),(.93,0.),(.90,-.02),(.88,-.6),(.60,-.9),(0,-.9)]; G=np.stack([c+(E-c)*[1,k,k]+[dx,0,0] for k,dx in rg]); g1=grid(G[:3],out=None); g1=g1 if g1.N[:,0].mean()>0 else g1.flip(); add('Fuselage','titanium_nozzle',g1); g2=grid(G[2:]); d=((g2.P-c)*g2.N)[:,1:].sum(); g2=g2.flip() if d>0 else g2; add('Fuselage','exhaust_dark',g2)
    return holes
