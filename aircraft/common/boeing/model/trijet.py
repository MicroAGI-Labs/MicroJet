"""Tail of the 727: round intake with its duct on the body, nozzle of the middle engine at the end of the body with the doors of its reverser, bullet fairing between fin and tailplane, tail skid, outlet of the APU in the wing root.
Numbers: DUCT, BULLET, APU_TOP in the type file.  Aircraft frame; the middle engine is number 2."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from geom import *; import ty, fuselage as fus, wing as W, tail as T
from gearlib import beam,cyl
X,Y,Z=np.eye(3); K=getattr(ty,'DUCT',None)
_c=lambda t: PchipInterpolator(*np.array(t,float).T)
if K: XL,ZL,RO,RI=K['lip']; XJ=K['joint']; TOP,HALF=_c(K['top']),_c(K['half']); XE_=K['top'][-1][0]; ZE=.5*(ty.TAIL_LINES['crown'][-1][1]+ty.TAIL_LINES['keel'][-1][1])
def out(m,c):
    """faces away from the point or axis c(P)"""
    return m if ((m.P-c(m.P))*m.N).sum(1).mean()>0 else m.flip()
def ring_(P):
    """closed sections whose last point is the first one again"""
    n=grid_normals(P[:,:-1],False,True); return grid(P,np.concatenate([n,n[:,:1]],1))
def _body(x,y):
    """height of the crown of the body at x, y"""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); p=fus.phi_at_y(x,np.maximum(np.abs(y),1e-4),True); return fus.z_mid(x)+fus.radius(x,p)*np.cos(np.radians(p))
def _uv(P):
    """paint of the crown of the body, spread over the duct"""
    r=np.arctan2(P[:,1],np.maximum(P[:,2]-(TOP(np.clip(P[:,0],XJ,XE_))-1.6),.05)); return fus.fuse_uv_x(P[:,0],np.degrees(np.clip(r,-.36,.36)))
def _split(fn,xs,name,add,mat='paint_fuselage',c=None):
    """surface fn(x) -> section, in two pieces at the joint of the two texture strips"""
    k=fus.XS; parts=[xs] if not xs[0]<k<xs[-1] else [np.r_[xs[xs<k-.01],k],np.r_[k,xs[xs>k+.01]]]
    for x in parts:
        m=grid(np.array([fn(v) for v in x])); m=out(m,c); s=x[0]>=k-1e-6; m.UV=_uv(m.P); m.UV=np.c_[(m.P[:,0]-(fus.XS if s else 0.)+.1)/fus.SPAN,np.where(m.UV[:,1]>.5,m.UV[:,1]-.5,m.UV[:,1])+(.5 if s else 0.)]; add(name,mat,m)
def door_rect(sd,g=0.):
    a,b=K['doors']; w=K['door_w']; r=float(fus.half_b(.5*(a+b))); d=np.degrees(g/r); q=dens4([(fus.Ux(a-g),90-w-d),(fus.Ux(b+g),90-w-d),(fus.Ux(b+g),90+w+d),(fus.Ux(a-g),90+w+d)],12); return Polygon(np.asarray(q)*[1,sd]).buffer(0)
def dens4(p,n): p=np.asarray(p,float); q=np.roll(p,-1,0); return np.concatenate([p+(q-p)*t for t in np.linspace(0,1,n,endpoint=False)],1).reshape(-1,2)
def openings(): return [door_rect(sd,.006) for sd in (1,-1)]
def duct(add):
    rev_=lambda prof,n=120: revolve(np.array(prof,float),nq(n),(0,0,ZL),X,crease=25,ref=(0,0,1)); rh=RI+.46*(RO-RI); a=np.linspace(0,np.pi/2,nq(18)); lo=[(XL+(XJ-XL)*(1-np.cos(v)),rh+(RO-rh)*np.sin(v)) for v in a]; li=[(XL+.32*(1-np.cos(v)),rh-(rh-RI)*np.sin(v)) for v in a]
    add('Fuselage','metal_le',out(rev_(lo),lambda P: P*[1,0,0]+[0,0,ZL])); m=rev_(li); m=m if ((m.P-[0,0,ZL])*[0,1,1]*m.N).sum(1).mean()<0 else m.flip(); add('Fuselage','metal_le',m)
    # S-shaped duct behind the lip, dark at the depth where nobody can look any further
    cp=PchipInterpolator([XL+.32,31.4,32.2,33.0,33.6,34.1],[ZL,ZL-.005,ZL-.07,ZL-.25,ZL-.47,ZL-.68]); xs=np.linspace(XL+.32,34.1,nq(30)); th=np.linspace(0,2*np.pi,nq(96)+1); P=[]
    for x in xs: s=float(cp.derivative()(x)) if x>31.3 else 0.; n=unit(np.array([-s,0,1.])); r=RI+.03*(x-XL)/3.6; P.append(np.array([x,0,float(cp(x))])+r*(np.cos(th)[:,None]*n+np.sin(th)[:,None]*Y))
    P=np.array(P); g=ring_(P); c=lambda Q: np.c_[Q[:,0],0*Q[:,0],cp(np.clip(Q[:,0],xs[0],xs[-1]))]; g=out(g,c).flip(); add('Fuselage','fan_case',g); e=cap_loop(P[-1][:-1]); add('Fuselage','exhaust_dark',e if e.N[0][0]<0 else e.flip())
    # cowl: round behind the lip, further aft straight sides that come down onto the body
    xn,ln=K['neck']; xm=xn+ln; hc=lambda x: float(TOP(x)-HALF(x)); ax=lambda P: np.c_[P[:,0],0*P[:,0],[min(hc(min(max(v,XJ),XE_)),z) for v,z in zip(P[:,0],P[:,2])]]
    up=np.linspace(-np.pi/2,np.pi/2,nq(56)+1); arc=lambda x,t: np.c_[np.full(len(t),x),float(HALF(x))*np.sin(t),hc(x)+float(HALF(x))*np.cos(t)]
    _split(lambda x: arc(x,up),np.linspace(XJ,xm,nq(10)),'Fuselage',add,c=ax); lw=np.linspace(np.pi/2,1.5*np.pi,nq(40)+1); _split(lambda x: arc(x,lw),np.linspace(XJ,xm+.22,nq(12)),'Fuselage',add,c=ax)
    v=np.linspace(0,1,nq(14))[1:]; fr=.13
    def side(x,w,zu):
        """from zu down to the body, with a hollow rounding at the foot"""
        zb=float(_body(x,w+fr*.6)); z=zu+(zb-.04-zu)*(1-(1-v)**1.35); d=np.clip((z-zb+.04)/fr,0,1); y=w+fr*(1-np.sqrt(np.clip(1-(1-d)**2,0,1)))*min(1.,w/.15,max(zu-zb,0)/.2); return y,z
    def main(x): w=float(HALF(x)); y,z=side(x,w,hc(x)); return np.r_[np.c_[np.full(len(y),x),-y,z][::-1],arc(x,up),np.c_[np.full(len(y),x),y,z]]
    _split(main,np.unique(np.r_[np.linspace(xm,35.,nq(20)),np.linspace(35.,XE_,nq(60))]),'Fuselage',add,c=ax); rm=.5*(RI+RO)
    for sd in (1,-1):                                                         # neck under the lip
        def neck(a_): x=xn+ln*(1-np.cos(a_)); w=float(HALF(max(x,XJ)))*np.sin(a_); c0=hc(max(x,XJ)); zu=c0-np.sqrt(max(rm*rm-w*w,0)) if w<rm else c0; y,z=side(x,w,zu); return np.r_[[[x,sd*w,zu]],np.c_[np.full(len(y),x),sd*y,z]]
        m=grid(np.array([neck(a_) for a_ in np.linspace(0,np.pi/2,nq(22))])); m=m if (m.N[:,1]*sd).mean()>0 else m.flip(); m.UV=_uv(m.P); add('Fuselage','paint_fuselage',m)
    # small fairing at the foot of the fin under the rudder
    ft=np.array(K['foot']); fz=_c(ft); wf=lambda x: K['foot_w']*np.sqrt(np.clip((x-ft[0,0]+.05)/.9,0,1))*np.clip((ft[-1,0]+.02-x)/.9,.03,1)**.6; q=np.linspace(-np.pi/2,np.pi/2,nq(30)+1)
    def foot(x): w=float(wf(x)); zb=float(_body(x,w))-.03; t=max(float(fz(x)),zb+.004); return np.c_[np.full(len(q),x),w*np.sign(np.sin(q))*np.abs(np.sin(q))**.8,zb+(t-zb)*np.cos(q)**.9]
    _split(foot,np.linspace(ft[0,0],ft[-1,0],nq(34)),'Fuselage',add,c=lambda P: np.c_[P[:,0],0*P[:,0],0*P[:,0]-.3])
def nozzle(add,AN):
    """inner parts of the nozzle of the middle engine and the two doors of its reverser on the sides"""
    r=lambda p,n=72: revolve(np.array(p,float),nq(n),(0,0,ZE),X,crease=30,ref=(0,0,1)); xc,rc=K['core']; ot=lambda m: out(m,lambda P: P*[1,0,0]+[0,0,ZE])
    add('Fuselage','titanium_nozzle',ot(r([(xc-.42,rc+.035),(xc,rc)])),ot(r([(xc-.42,rc+.028),(xc,rc-.007)])).flip()); pl=np.array(K['plug']); pc=_c(pl); xs=np.linspace(pl[0,0],pl[-1,0],nq(20)); m=r(np.r_[np.c_[xs,pc(xs)],[(pl[-1,0]+.004,0)]]); add('Fuselage','titanium_plug',ot(m)); d=r([(xc-.42,.40),(xc-.42,0)]); add('Fuselage','exhaust_dark',d if d.N[:,0].mean()>0 else d.flip())
    us,vs=fus.skin_grid(); a,b=K['doors']
    for i,sd in ((1,1),(2,-1)):
        nd=f'TRDoor{i}_2'; p=door_rect(sd); bb=p.bounds; uu=np.linspace(bb[0],bb[2],nq(12)); vv=np.linspace(bb[1],bb[3],nq(26)); o,inn=fus.panel(fus.F,p,uu,vv,.030,lambda U,f: fus.fuse_uv_x(fus.xU(U),f)); add(nd,'titanium_nozzle',o,par='Fuselage'); add(nd,'exhaust_dark',inn)
        h=door_rect(sd,.006); fl=trim(fus.F,np.linspace(h.bounds[0],h.bounds[2],nq(12)),np.linspace(h.bounds[1],h.bounds[3],nq(26)),h); fl.P=fl.P-fl.N*.062; q=np.asarray(h.exterior.coords)[:-1]; add('Fuselage','exhaust_dark',fl,reveal(fus.F,q,.062)); P0=fus.Fx(np.array([b-.05*(b-a)]),np.array([sd*90.]))[0]-[0,sd*.03,0]
        AN.append(dict(node=nd,type='rotate',axis=[0,0,-float(sd)],pivot=[round(float(v_),4) for v_ in P0],prop='eng/2/rev-pos',factor=K['door_a']))
def bullet(sc):
    B=ty.BULLET; t,b,h=(_c(B[k]) for k in ('top','bot','half')); x0,x1=B['top'][0][0],B['top'][-1][0]; xs=np.unique(np.r_[x0+1.6*np.linspace(0,1,nq(26))**1.7,np.linspace(x0+1.6,x1-1.0,nq(26)),x1-np.linspace(0,1,nq(20))**1.7]); a=np.linspace(0,2*np.pi,nq(64)+1); e=2/2.15; f=lambda v: np.sign(v)*np.abs(v)**e
    P=np.array([np.c_[np.full(len(a),x),float(h(x))*f(np.sin(a)),.5*float(t(x)+b(x))+.5*float(t(x)-b(x))*f(np.cos(a))] for x in xs]); m=out(ring_(P),lambda Q: np.c_[Q[:,0],0*Q[:,0],.5*(t(np.clip(Q[:,0],x0,x1))+b(np.clip(Q[:,0],x0,x1)))]); ms=[m]
    for i,s in ((0,-1),(-1,1)): c=cap_loop(P[i][:-1]); ms.append(c if c.N[0][0]*s>0 else c.flip())
    m=join(ms); zf=2.45+(m.P[:,2]-5.87)*.32; xf=37.0+(m.P[:,0]-43.)*.30                       # painted like a part of the fin without lines or symbol that the duct hides
    L=T.FL; m.UV=L.uv(zf,np.sqrt(np.clip((xf-L.le(zf))/(L.te(zf)-L.le(zf)),0,1))); sc.add('Fin','paint_tail',m)
def hardware(sc,add):
    f0,sh,r0,w=(K['skid'][k] for k in range(4)); s=np.array([sh[0],0,sh[1]]); 
    add('Fuselage','gear_paint',*[beam(np.array([p[0],q*w,p[1]+.08]),s+[-.02*(p is f0),q*w*.75,.03],.035,.055,up=Y) for p in (f0,r0) for q in (1,-1)],beam(s+[-.10,-w*.9,.06],s+[-.10,w*.9,.06],.03,.03,up=X)); add('Fuselage','steel',bbox(s+[-.02,0,.01],(.20,w*2.1,.045),bev=.012),cyl(s+[-.02,-w*1.1,.05],s+[-.02,w*1.1,.05],.022,n=16))
    x,l_,d=K['mast']; u=np.linspace(0,1,nq(16)); S=[]
    for v in u: k=max(4*v*(1-v),1e-4)**.45; xx=x+l_*(v-.5); zb=float(fus.z_bot(xx))+.02; q=np.linspace(-np.pi/2,np.pi/2,13); S.append(np.c_[np.full(13,xx),.055*k*np.sin(q),zb-(d*k+.02)*np.cos(q)])
    m=grid(np.array(S)); add('Fuselage','paint_grey',m if m.N[:,2].mean()<0 else m.flip())
    x,y,l_,w=ty.APU_TOP; L=W.L; fx=lambda P: np.c_[np.zeros(len(P)),np.ones(len(P))]; pt=lambda a,b,h=0.: np.array([x+a,y+b,float(L.zq(y+b,x+a,1.))+h]); g=lambda a0,a1,b0,b1,h: (lambda m: m if m.N[:,2].mean()>0 else m.flip())(grid(np.array([[pt(a,b,h) for b in np.linspace(b0,b1,5)] for a in np.linspace(a0,a1,8)])))
    A,B_=l_/2,w/2; sc.add('WingR','titanium_nozzle',join([g(-A-.05,A+.09,-B_-.05,B_+.05,.003)]),fx); sc.add('WingR','exhaust_dark',g(-A,A,-B_,B_,.0055),fx); sc.add('WingR','titanium_nozzle',join([beam(pt(a,-B_,.012),pt(a+.02,B_,.012),.006,.030,up=unit(np.array([.8,0,1.]))) for a in np.linspace(-A+.03,A-.03,6)]),fx)
    P=pt(0,0,.02); fus.build.apu=(P,unit(np.array([.55,.12,1.])),.11)
def build(sc):
    AN=[]
    def add(n,mat,*ms,par=None): [sc.add(n,mat,m,parent=par) for m in ms]
    duct(add); nozzle(add,AN); bullet(sc); hardware(sc,add); return AN
