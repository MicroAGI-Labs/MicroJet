"""Lifting-surface kernel: supercritical section family, spanwise lofted surface W(s,t) (t=+-sqrt(x/c), + upper), trimmed skins and
section-loop lofts for the movable surfaces."""
import numpy as np
from geom import *
# half thickness (max .5) and unit aft-loading camber of a supercritical section
_tx=np.array([0,.002,.005,.01,.02,.03,.05,.07,.10,.15,.2,.25,.3,.35,.4,.45,.5,.55,.6,.65,.7,.75,.8,.85,.9,.95,1.])
_ty=np.array([0,.0106,.0166,.0227,.0302,.0351,.0418,.0466,.0521,.0586,.0632,.0665,.0686,.0697,.0699,.0692,.0675,.0647,.0605,.0547,.0474,.0392,.0305,.0218,.0137,.0067,.0009])
def _cst(x,A):
    from math import comb
    n=len(A)-1; x=np.clip(x,0,1); return np.sqrt(x)*(1-x)*sum(a*comb(n,i)*x**i*(1-x)**(n-i) for i,a in enumerate(A))
_M=np.stack([_cst(_tx,np.eye(8)[i]) for i in range(8)],1); _A=np.linalg.lstsq(_M*np.where(_tx<.03,3,1)[:,None],(_ty-_tx*.0009)*np.where(_tx<.03,3,1),rcond=None)[0]
_mx=max(_cst(np.linspace(0,1,2001),_A)); 
def thick(x): return _cst(x,_A)/_mx*.5
def camber(x): x=np.clip(x,0,1); return x**3*(1-x)/.10547-.22*(x*(1-x)**3)/.10547
class Lift:
    """le,te,zle,zte,tc,cam: callables of the span station s; spine(s)->(y,z offset) optional winglet; te_t trailing-edge thickness [m]"""
    def __init__(s,le,te,zle,zte,tc,cam,S0,S1,yz=None,te_t=.007,sym=False,fillet=None,uv=(0,0,1,1)):
        s.le,s.te,s.zle,s.zte,s.tc,s.cam,s.S0,s.S1,s.yz,s.te_t,s.sym,s.fillet,s.uvr=le,te,zle,zte,tc,cam,S0,S1,yz,te_t,sym,fillet,uv
    def zq(s,y,x,q):
        """height at absolute x on station y; q=1 upper, 0 lower"""
        a=s.le(y); c=s.te(y)-a; xc=np.clip((x-a)/c,0,1); ch=s.zle(y)+(s.zte(y)-s.zle(y))*xc; T=thick(xc)*s.tc(y)*c+xc*s.te_t/2; C=0 if s.sym else camber(xc)*s.cam(y)*c
        zu=ch+C+T; zl=ch+C-T
        if s.fillet is not None: zu,zl=s.fillet(y,x,xc,zu,zl)
        return zl+(zu-zl)*q
    def pt(s,x,y,q,dz=0.):
        x,y,q,dz=np.broadcast_arrays(*(np.asarray(v,float) for v in (x,y,q,dz))); z=s.zq(y,x,q)-dz
        if s.yz is None: return np.stack([x,y,z],-1)
        yy,zz,ny,nz=s.yz(y); zc=s.zle(y)+(s.zte(y)-s.zle(y))*np.clip((x-s.le(y))/(s.te(y)-s.le(y)),0,1); h=z-zc; return np.stack([x,yy+ny*h,zz+(zc-s.zte(y))*nz+nz*h],-1)
    root=None                                                  # (s1, fn t->y at the body side): warps the chart so that s=S0 follows the wing/body intersection
    def yst(s,S,t):
        if s.root is None: return S
        s1,fn=s.root; f=np.clip((S-s.S0)/(s1-s.S0),0,1); y=fn(t); return np.where(S<s1,y+(s1-y)*f,S)
    def s_of(s,y,t):
        if s.root is None: return y
        s1,fn=s.root; y0=fn(t); return np.where(y<s1,s.S0+(y-y0)/(s1-y0)*(s1-s.S0),y)
    def W(s,S,t): S,t=np.broadcast_arrays(np.asarray(S,float),np.asarray(t,float)); S=s.yst(S,t); a=s.le(S); return s.pt(a+(s.te(S)-a)*t*t,S,(t>=0).astype(float))
    def uv(s,S,t):
        S,t=np.broadcast_arrays(np.asarray(S,float),np.asarray(t,float)); u0,v0,u1,v1=s.uvr; g=.9*t*t+.1*np.abs(t); return np.stack([u0+(u1-u0)*(S-s.S0)/(s.S1-s.S0),v0+(v1-v0)*(.5-.5*np.sign(t)*g*.985)],-1)
    def t_of(s,x,y,up): a=s.le(y); return np.sqrt(np.clip((x-a)/(s.te(y)-a),0,1.0))*(1 if up else -1)
    def skin(s,ss,ts,holes): return trim(s.W,ss,ts,None,holes,uvfn=lambda S,t: s.uv(s.yst(S,t),t),flip=True,eps=(1e-3,1e-4))
    # ---- lofts: runs = list of (fn(yref)->(x,q,dz) arrays , material, textured)
    def loft(s,runs,ys,skew=None,xref=None,caps=True,capmat=None,scale=None):
        """ys: reference stations; skew(f)->dy/dx slope of the cut line, measured from xref(y)"""
        out={}; ys=np.asarray(ys,float); f=(ys-ys[0])/(ys[-1]-ys[0]); G=[]
        for fn,mat,tex in runs:
            P=[];UV=[]
            for y0,ff in zip(ys,f):
                x,q,dz=(np.asarray(v,float) for v in np.broadcast_arrays(*fn(y0))); k=0. if skew is None else skew(ff); x,y=s.skewed(x,y0,k,xref,scale)
                P.append(s.pt(x,y,q,dz)); up=q>.5; UV.append(s.uv(y,np.where(up,1,-1)*np.sqrt(np.clip((x-s.le(y))/(s.te(y)-s.le(y)),0,1))))
            P=np.array(P); G.append((P,np.array(UV),mat,tex))
        loop=[np.concatenate([g[0][i][:-1] for g in G]) for i in (0,len(ys)//2,-1)]; L=loop[1]; c=L.mean(0); n=np.cross(L-c,np.roll(L,-1,0)-c).sum(0); ax=loop[2].mean(0)-loop[0].mean(0); sg=1 if n@ax>0 else -1
        for P,UV,mat,tex in G:
            m=grid(P,uv=UV); 
            # orientation: for a ccw loop (seen from +axis) outward = tangent x axis
            i=P.shape[0]//2; j=P.shape[1]//2; j=min(j,P.shape[1]-2); tn=P[i,j+1]-P[i,j]; w=np.cross(tn,ax)*sg; nn=grid_normals(P)[i,j]
            if nn@w<0: m=m.flip()
            out.setdefault(mat,[]).append(m)
        if caps:
            for l,sd in ((loop[0],-1),(loop[2],1)):
                m=cap_loop(l); m=m if (m.N[0]@ax)*sd>0 else m.flip(); out.setdefault(capmat or 'wing_cove',[]).append(m)
        return {k:join(v) for k,v in out.items()}
    @staticmethod
    def skewed(x,y0,k,xref,scale=None):
        """slide points along a cut: d = distance behind the reference line; k = dy/dd (lines parallel to the reference stay parallel)"""
        if not k: return x,y0+0*x
        d=x-xref(y0); y=y0+k*d; return xref(y)+d*(1 if scale is None else scale(y)/scale(y0)),y
    def rib(s,loop_fn,y0,k,xref,face,scale=None):
        """closed cap at a cut; loop_fn(y0)->(x,q,dz)"""
        x,q,dz=(np.asarray(v,float) for v in np.broadcast_arrays(*loop_fn(y0))); x,y=s.skewed(x,y0,k,xref,scale); m=cap_loop(s.pt(x,y,q,dz)); return m if (m.N[0]@np.array([0,1.,0]))*face>0 else m.flip()
def bez(p,n):
    p=np.asarray(p,float); t=np.linspace(0,1,n)[:,None]
    while True:
        if len(p)==4: return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
        if len(p)==3: return (1-t)**2*p[0]+2*(1-t)*t*p[1]+t*t*p[2]
        raise ValueError
def hinge_control(L,xh,ys,n_c=14,gap=.010,uvmat='paint_wing',inner='wing_cove',low=.0):
    """trailing-edge control with a round nose centred on its hinge.  xh(y): upper leading-edge line (skin cut).
    returns runs for the moving part, cove wall fn for the fixed part, hinge points"""
    def geo(y):
        x0=xh(y); T=L.zq(y,x0,1.)-L.zq(y,x0,0.); r=.5*T; return x0,T,r
    def upper(y): x0,T,r=geo(y); x=x0+(L.te(y)-x0)*np.linspace(0,1,n_c)**1.0; return x,1.,0.
    def te(y): return np.full(3,L.te(y)),np.array([1,.5,0]),0.
    def lower(y): x0,T,r=geo(y); return x0+(L.te(y)-x0)*np.linspace(1,0,n_c),0.,0.
    def nose(y): x0,T,r=geo(y); a=np.linspace(-np.pi/2,np.pi/2,11); return x0-r*.92*np.cos(a),.5+.5*np.sin(a),0.
    def cove(y): x0,T,r=geo(y); a=np.linspace(np.pi/2,-np.pi/2,11); return x0-gap-(r*.92+gap)*np.cos(a)+0*a,.5+.5*np.sin(a),0.
    runs=[(upper,uvmat,1),(te,uvmat,1),(lower,uvmat,1),(nose,inner,0)]; hinge=lambda y:(xh(y),.5)
    return runs,cove,hinge
def hinge_axis(L,xh,y0,y1,q=.5,dz=0.):
    a=L.pt(xh(y0),y0,q,dz); b=L.pt(xh(y1),y1,q,dz); return a,unit(b-a)
