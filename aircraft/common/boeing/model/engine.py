"""Nacelles, fans, thrust reversers and pylons of the Boeing types.  Method of ../../airbus/model/engine.py; new: outer lines for the top, bottom, inner and outer side with the true outline of the largest section
(flattened cowl of the 737), engine axis with its pitch, fairings of the reverser rails.  Numbers: NAC in the type file (measured on Boeing's drawing).
Everything of one engine is built for the right-hand side round the origin (x from the top of the lip along the engine axis) and placed at each engine; cowls of the left side are mirrored, fans are not."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from geom import *; import wing as W, ty
from fuselage import pspline
D=ty.NAC; ENG=[(x,y+D.get('dy',0.)*np.sign(y),z+D.get('dz',0.)) for x,y,z in ty.S.engines]; NE=len(ENG); NB=D['nb']; RF=D['rf']; MIX=D['mixed']; ST=D['st']; XE=ST[3]; XFN=ST[2]                                        # XE: end of the outer cowl
CASC=D['rev']=='cascade'; REVS=list(range(1,NE+1)); XS=(ST[1]+.06) if CASC else D['doors'][0]                                                                                     # XS: front edge of the sleeve or of the reverser doors
_s=lambda a:np.sqrt(np.asarray(a,float)); XB=D['xb']; XH={'t':0.,'s':XB/2,'b':XB}; PIT,TOE=D.get('pitch',0.),D.get('toe',0.); TILT={s:rot((0,0,1),s*TOE)@rot((0,1,0),PIT) for s in (1,-1)}                         # the axis falls by PIT (deg) and runs outboard by TOE towards the rear
def _k(T):
    """outer line: smooth curve in the square root of the length through the lip, the read points and the rear end"""
    x,r=np.array(T).T; q=np.sqrt(np.clip(x/x[-1],0,1)); k=np.r_[True,np.diff(q)>1e-4]; x,r,q=x[k],r[k],q[k]; return pspline(q,r,np.r_[0,.07,.14,.22,.32,.42,.52,.62,.72,.80,.88,1.001],1e-5,[(0,0,r[0])])
KEY=('top','bot','out','in'); _O={k:_k(D[k]) for k in KEY}; TH=D['throat']; XTe={'t':XE,'s':XE,'b':XE}; _side=np.c_[np.linspace(0,1,60)**2*XE,_O['out'](np.linspace(0,1,60))]; XF=D['fan']-.33*RF/1.5                                                                                      # front of the fan case
_hl={k:float(_O[k](0)) for k in KEY}
def _inl(k):
    h=_hl[k]; t=TH[k]; L=XF-XH[dict(top='t',bot='b').get(k,'s')]
    if 'lipl' in D: a=D['lipl']; f=np.array([0,.012,.05,.12,.25,.45,.70,1.]); return CubicSpline(_s(np.r_[f*a,a+.45*(L-a),L]/L),np.r_[h-(h-t)*np.sqrt(1-(1-f)**2),t+.30*(RF-t),RF+.006])                      # inner side of the lip as a quarter ellipse of the length lipl
    x=np.array([0,.03,.12,.30,.60])*min(1.,L/1.7); return CubicSpline(_s(np.r_[x,.62*L,L]/L),np.r_[h,h-(h-t)*.42,h-(h-t)*.80,t+.012,t,t+.25*(RF-t),RF+.006])
_N={k:_inl(k) for k in KEY}
def _ell(d,q,th):
    """four key radii -> radius at angle th (0 top, +90 = outboard): quarter ellipses"""
    c,s=np.cos(th),np.sin(th); w=np.where(s>=0,d['out'](q),d['in'](q)); h=np.where(c>=0,d['top'](q),d['bot'](q)); return 1/np.sqrt((s/w)**2+(c/h)**2)
def _full(P,keys):
    """measured outline (y,z from the axis) -> how much fuller than the quarter ellipses it is, over the angle"""
    P=np.array(P,float); a=np.arctan2(P[:,0],P[:,1])%(2*np.pi); o=np.argsort(a); a,r=a[o],np.hypot(*P[o].T); g=np.linspace(0,2*np.pi,181)[:-1]; R=PchipInterpolator(np.r_[a[-3:]-2*np.pi,a,a[:3]+2*np.pi],np.r_[r[-3:],r,r[:3]])(g); k=[float(np.interp(v,np.r_[g,2*np.pi],np.r_[R,R[0]])) for v in (0,np.pi,np.pi/2,1.5*np.pi)]
    e=_ell({n:(lambda q,v=v:v) for n,v in zip(KEY,k)},0.,g); f=R/e; f=np.convolve(np.r_[f[-6:],f,f[:6]],np.hanning(9)[1:-1]/np.hanning(9)[1:-1].sum(),'same')[6:-6]; return CubicSpline(np.r_[g,2*np.pi],np.r_[f,f[0]],bc_type='periodic')
_FM=_full(D['sec'],None) if D.get('sec') else None; _FL=_full(D['ring'],None) if D.get('ring') else None; XM=D.get('secx',(.9,2.2))                   # XM: range over which the largest outline holds
_sm=lambda t: (lambda u: u*u*(3-2*u))(np.clip(t,0,1))
def _bl(d,q,th,inner=False):
    q=np.asarray(q,float); th=np.asarray(th,float); r=_ell(d,q,th)
    if _FM is None: return r
    if inner: return r*(1+(_FL(th%(2*np.pi))-1)*(1-_sm(q*1.05)) if _FL is not None else 1)
    x=q*q*XE; a=_sm(x/XM[0]); b=_sm((x-XM[1])/(XE-.35-XM[1])); f=(_FL(th%(2*np.pi)) if _FL is not None else 1.)*(1-a)+_FM(th%(2*np.pi))*a; return r*(f*(1-b)+b)
def _xs(d,th): c=np.cos(th); return (d['t']+d['b'])/2+(d['t']-d['b'])/2*c
def pol(x,r,th): return np.stack(np.broadcast_arrays(x,r*np.sin(th),r*np.cos(th)),-1)
def _xo(q,th): a=_xs(XH,th); return a+q*q*(XE-a)
def outer(q,th): return pol(_xo(q,th),_bl(_O,q,th),th)                                                                                        # q = sqrt(fraction of the length)
def inlet(q,th): xi=q*q; a=_xs(XH,th); return pol(a+xi*(XF-a),_bl(_N,q,th,True),th)
def nuv(P): th=np.arctan2(P[...,1],P[...,2]); return np.stack([(P[...,0]+.1)/(XE+.25),(th/(2*np.pi))%1.],-1)
def ring(fn,qs,n,out=1,a0=0.,a1=2*np.pi,uvfn=nuv):
    """surface of revolution-like patch fn(q,th); out=+1 faces away from the axis"""
    th=np.linspace(a0,a1,n+1); Q_,T=np.meshgrid(qs,th,indexing='ij'); P=fn(Q_,T); N=fd_normal(fn,Q_,T,1e-4,(min(qs)+0*1e-9,max(qs)),None); d=(N[...,1]*np.sin(T)+N[...,2]*np.cos(T)).mean()
    if d*out<0: N=-N
    uv=None
    if uvfn is not None: uv=uvfn(P); uv[...,1]=np.broadcast_to(th/(2*np.pi),uv.shape[:2])
    return Mesh(P,N,grid_faces(len(qs),n+1),uv if uv is not None else np.stack([Q_,T/(2*np.pi)],-1)).fix()
def rev(prof,n=96,crease=25,a0=0,a1=360): return revolve(prof,n,(0,0,0),(1,0,0),crease=crease,a0=a0,a1=a1,ref=(0,0,1))      # right of travel = outward for increasing x
def qx(x,th=np.pi/2): a=_xs(XH,th); return np.sqrt(np.clip((x-a)/(XE-a),0,1))
def rout(x,th): return _bl(_O,qx(x,th),th)
KF=RF/1.5; XFAN=D['fan']; F=lambda L: [(XFAN+(x-24.2)*KF,r*KF) for x,r in L]                                            # parts round the fan: those of the A350 scaled with the fan radius
CORE=np.array(D['core'],float); PLUG=np.array(D['plug'],float); XC,RC=CORE[-1]; RHUB=.455*KF
_c0=XFAN+1.15*KF; IFS=PchipInterpolator(np.r_[_c0,_c0+.35*(CORE[0,0]-_c0),_c0+.68*(CORE[0,0]-_c0),CORE[:,0]],np.r_[.80*KF,max(CORE[0,1]*1.08,.86*KF) if not MIX else .60*KF,CORE[0,1]*(1.14 if not MIX else .97),CORE[:,1]])                                                   # core cowl
_re=float(_side[-1,1]); _x0=XFAN+1.42*KF; DUCT=PchipInterpolator([_x0,_x0+.25*(XE-_x0),_x0+.55*(XE-_x0),XE],[1.535*KF,min(1.60*KF,1.535*KF+.05),(1.535*KF+_re)/2+.02,_re-.022])                                      # outer wall of the fan duct
def duct(x,th):
    if not CHV: return np.minimum(DUCT(np.clip(x,_x0,XE)),rout(x,th)-.022-.075*np.clip((XE-x)/.6,0,1))
    d=xend(th)-x; w=np.clip(d/1.1,0,1); w=w*w*(3-2*w); o=rout(x,th); return (1-w)*(o-.013-.055*np.clip(d/.7,0,1))+w*np.minimum(DUCT(np.clip(x,_x0,XE)),o-.10)                                     # thin edge that follows the outer skin
CHV=D.get('chev')                                                                                                                    # serrated rear edge of the fan nozzle: number of teeth, depth
def xend(th):
    """rear edge of the fan nozzle over the angle"""
    if not CHV: return XE+0*np.asarray(th,float)
    u=np.abs(2*((np.asarray(th,float)*CHV[0]/(2*np.pi))%1)-1); return XE-CHV[1]*(.35*u+.65*(.5-.5*np.cos(np.pi*u)))
def teeth(add,n0):
    """last piece of the sleeve with its teeth: outer skin, duct wall, edge"""
    n=CHV[0]*max(8,2*int(n0/CHV[0]/2),2*int(.5*nq(14))); xr=XE-CHV[1]-.10; X_=lambda q,th: xr+(xend(th)-xr)*q; Q_=np.linspace(0,1,nq(14)); add('TRSleeve','paint_nacelle',ring(lambda q,th: pol(X_(q,th),rout(X_(q,th),th),th),Q_,n),'Nacelle'); add('TRSleeve','core_cowl',ring(lambda q,th: pol(X_(q,th),duct(X_(q,th),th),th),Q_,n,-1),'Nacelle')
    te=ring(lambda q,th: pol(X_(1.,th)+0*q,rout(xend(th),th)+(duct(xend(th),th)-rout(xend(th),th))*q,th),np.linspace(0,1,2),n,1); te=te if te.N[:,0].mean()>0 else te.flip(); add('TRSleeve','metal_bare',te,'Nacelle'); return xr
def fan_blade():
    """wide hollow blade (Trent) or narrow blade with a mid-span support (CFM56-5C)"""
    nar=D.get('span',False); r=np.r_[.40,np.linspace(.47,1.45,nq(20 if NB<26 else 14)),1.485,1.497]; f=(r-.45)/1.05; I=lambda x,y: PchipInterpolator(x,y)(np.clip(f,0,1)); cs=(22/NB)*(1.13 if NB>21 else 1.)
    st=I([0,.2,.45,.7,1],[14,27,42,53,61.5]); ch=I([0,.3,.6,.85,1],[.44,.54,.625,.66,.60])*cs; cam=I([0,.3,.6,1],[.115,.085,.045,.012]); th=I([0,.3,.6,1],[.085,.055,.036,.022]); xm=I([0,.3,.6,.85,1],[24.20,24.175,24.165,24.215,24.285]) if NB<26 else np.full(len(r),24.2); sk=I([0,.3,.55,.8,1],[0,.012,.022,-.005,-.07])*D.get('sweep',1.)
    n=nq(15 if NB<26 else 11); u=.5-.5*np.cos(np.linspace(0,np.pi,n)); S=[]
    for R,s,c,cm,t_,x0,k in zip(r,np.radians(st),ch,cam,th,xm,sk):
        yt=t_*c*.5*(np.sqrt(np.clip(4*u*(1-u),0,1))**.9)*(1.05-.25*u); yc=cm*c*4*u*(1-u); up=np.c_[(u-.5)*c,yc+yt]; lo=np.c_[(u-.5)*c,yc-yt][::-1][1:-1]; L=np.vstack([up,lo]); a=x0+L[:,0]*np.cos(s)+L[:,1]*np.sin(s)*1.; tg=-(L[:,0]*np.sin(s))+L[:,1]*np.cos(s)+k
        ph=-tg/R; S.append(np.c_[XFAN+(a-24.2)*KF,KF*R*np.sin(ph),KF*R*np.cos(ph)])
    m=sweep(np.array(S),None,smooth=50)
    if nar: m=join([m,bbox((XFAN+.0,0,1.02*KF),(.085,2*np.pi*1.02*KF/NB*1.01,.013),bev=.003)])
    return m
def vane(r0,r1,xc,ch0,ch1,ang0,ang1,tk,cm,lean=0.,n=6,m=8):
    S=[]; u=.5-.5*np.cos(np.linspace(0,np.pi,m))
    for f in np.linspace(0,1,n):
        R=r0+(r1-r0)*f; c=ch0+(ch1-ch0)*f; s=np.radians(ang0+(ang1-ang0)*f); yt=tk*c*.5*np.sqrt(np.clip(4*u*(1-u),0,1)); yc=cm*c*4*u*(1-u); L=np.vstack([np.c_[(u-.5)*c,yc+yt],np.c_[(u-.5)*c,yc-yt][::-1][1:-1]]); a=xc+lean*f+L[:,0]*np.cos(s)-L[:,1]*np.sin(s); tg=L[:,0]*np.sin(s)+L[:,1]*np.cos(s); ph=tg/R; S.append(np.c_[a,R*np.sin(ph),R*np.cos(ph)])
    return sweep(np.array(S),None,smooth=50,caps=False)
def copies(m,n,off=0.): return join([m.xf(rot((1,0,0),off+360*i/n)) for i in range(n)])
def spline2(p,n): d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; return np.c_[CubicSpline(d,p[:,0])(np.linspace(0,d[-1],n)),PchipInterpolator(d,p[:,1])(np.linspace(0,d[-1],n))]
# ---------------- pylons: upper edge and lower edge behind the nozzle, x from the lip, z from the engine axis (D: side views)
PYT,PYB=D['pyt'],D['pyb']
def pylon(lx,ey,ez):
    """fairing: sections along x; lateral coordinate positive outboard; the top runs under or over the leading edge into the wing"""
    xl=float(W.le(ey))-lx; xt=float(W.te(ey))-lx; X0=PYT[0][0]; X2=xl+.62*(xt-xl); xe=XFN if not MIX else XE; hwm=D['pyl']; zl=float(W.L.zq(ey,lx+xl+.12,1.))-ez if 'pyn' not in D else float(np.ravel(W.L.pt(W.le(ey),ey,.5))[2])-ez+D['pyn']-.02                                                                                                  # xl: leading edge, X2: rear end under the wing
    X=np.unique(np.r_[np.linspace(X0,X0+1.2,nq(16)),np.linspace(X0+1.2,xl,nq(20)),np.linspace(xl-.15,xl+.7,nq(16)),np.linspace(xe-.1,xe+.5,nq(12)),np.linspace(xl+.7,X2,nq(34)),[p[0] for p in PYB if X0<p[0]<X2]])
    pt=np.array([p for p in PYT if p[0]<xl-.25]+[(xl+.02,zl+.02)]); ztop=PchipInterpolator(*pt.T); hwt=np.array([q for q in D['hw'] if q[0]<X2-.2]+[(X2,.02)]); hw=PchipInterpolator(*hwt.T)
    pb=np.array(PYB); zb=PchipInterpolator(np.r_[pb[:,0],max(X2,pb[-1,0]+.8)],np.r_[pb[:,1],pb[-1,1]+.45]); n=nq(20); S=[]
    for x in X:
        h=float(hw(x)); cow=float(rout(min(x,XE),0.))-.16; f=np.clip((x-xe+.10)/.26,0,1); f=f*f*(3-2*f); b=cow+(float(zb(max(x,pb[0,0])))-cow)*f; zw=float(W.L.zq(ey,min(max(lx+x,lx+xl+.05),lx+xt-.5),0.))-ez; zu=float(W.L.zq(ey,min(max(lx+x,lx+xl+.05),lx+xt-.5),1.))-ez
        g=np.clip((x-xl)/.30,0,1); g=g*g*(3-2*g); t=float(ztop(min(x,xl+.02))); t=t+(min(max(zw+.08,b+.04),max(zu-.05,zw+.03))-t)*g; b=min(b,t-.02)
        rt=min(h*D.get('pyr',.95),(t-b)*.6)*(1-g)+.02*g; rb=min(.10,h*.6,(t-b)*.3); a=np.linspace(0,np.pi/2,n); flare=.08*g*np.clip((X2-.3-x)/2,0,1)*np.clip(h/.25,0,1)
        R=[(0,b)]+[(h-rb+rb*np.sin(p),b+rb-rb*np.cos(p)) for p in np.linspace(0,np.pi/2,6)]; z0=b+rb; z1=t-rt; ff=np.linspace(0,1,8)[1:-1]; R+=[(h+flare*max(0,(v-.55)/.45)**2,z0+(z1-z0)*v) for v in ff]; R+=[(h-rt+rt*np.cos(p)+flare,z1+rt*np.sin(p)) for p in a]; R+=[(0,t)]; R=np.array(R)
        L=np.vstack([R,(R*[-1,1])[::-1][1:-1]]); S.append(np.c_[np.full(len(L),x),L[:,0],L[:,1]])
    return sweep(np.array(S),None,smooth=40)
def stub(lx,ey,ez):
    """short pylon between the side of the body and an engine at the rear (right-hand side, aircraft frame): round front edge, thin rear edge, a little thicker towards the body"""
    import fuselage as fus
    B=D['stub']; z0,z1=B['z']; zc,H=(z0+z1)/2,(z1-z0)/2; R=TILT[1]; m=nq(26); c=np.r_[B['nose']/4.4*(1-np.cos(np.linspace(0,np.pi/2,m//2))),np.linspace(B['nose']/4.4,1,m)[1:]]; v=np.unique(np.r_[np.linspace(0,.30,nq(9)),np.linspace(.30,1,nq(8))]); yb=PchipInterpolator(xg:=np.linspace(B['xb'][0]-.1,B['xb'][1]+.1,24),fus.y_side(xg,np.full(24,zc)))
    yn=lambda x: ey+(R@np.array([x-lx,-float(rout(np.clip(x-lx,.05,XE),1.5*np.pi)),0]))[1]; h=lambda q: H*np.sqrt(np.clip(1-(1-np.clip(q*4.4/B['nose'],0,1))**2,0,1))*(1-.94*_sm((q-1+B['tail'])/B['tail'])**1.0*np.clip((q-1+B['tail'])/B['tail'],0,1)**.35); S=[]
    for w in v:
        a,b=(B['xb'][k]+(B['xn'][k]-B['xb'][k])*w for k in (0,1)); x=a+(b-a)*c; yi=yb(x)-.14; yo=np.array([yn(k) for k in x])+np.interp(c,[0,.7,1],[.06,.05,.012]); y=yi+(yo-yi)*w; t=np.array([h(q) for q in c])*(1+.22*(1-w)**4); L=np.r_[np.c_[x,y,zc+t],np.c_[x,y,zc-t][::-1][:-1]]; S.append(L)
    m_=sweep(np.array(S),None,smooth=40,caps=False); return m_ if ((m_.P-[0,0,zc])*m_.N)[:,2].mean()>0 else m_.flip()
def flipy(m):
    """mirror image with the pictures the right way round: the angle in the texture is the true one again"""
    o=m.mirror(); o.UV=np.c_[m.UV[:,0],1-m.UV[:,1]]; return o
def pylon_parts(lx,ey,ez):
    """drain mast and heat shield under the pylon behind the core nozzle"""
    x0=XC+.02; x1=PYB[-2][0]; X=np.linspace(x0,x1,nq(40)); xl=float(W.le(ey))-lx; X2=xl+.62*(float(W.te(ey))-lx-xl); pb=np.array(PYB); z=PchipInterpolator(np.r_[pb[:,0],max(X2,pb[-1,0]+.8)],np.r_[pb[:,1],pb[-1,1]+.45])(X); w=D['pyl']*np.interp(X,[x0,x1],[.62,.30]); P=np.array([[(x,-b,v+.004),(x,-b,v-.010),(x,-b*.5,v-.013),(x,b*.5,v-.013),(x,b,v-.010),(x,b,v+.004)] for x,b,v in zip(X,w,z)]); g=grid(P); g=g if g.N[:,2].mean()<0 else g.flip(); return [(g,'titanium_nozzle')]
FIX=bool(D.get('fix')); XSE=ST[2] if FIX else XE                                                   # FIX: the sleeve ends at ST[2] and runs back over the common nozzle, which does not move
SIDEM=ty.S.pod.get('mount')=='side'                                                                   # engines on the sides of the rear body
def guide():
    """JT8D: fixed inlet guide vanes with the round fairing in their middle, ahead of the first fan stage"""
    x0,r=D['bullet']; x1=XFAN-.135; a=np.linspace(0,np.pi/2,nq(16)); g=vane(r-.012,RF-.004,XFAN-.195,.085,.115,4,-10,.10,.06); return [('metal_bare',rev(np.r_[np.c_[x0+(x1-.10-x0)*(1-np.cos(a)),r*np.sin(a)],[(x1,r)]],nq(48))),('titanium_plug',copies(g,19)),('metal_dark',rev([(x1,r),(x1,0.)],nq(48)))]
def rails():
    """fairings over the slide rails of the reverser: beside the pylon and at the bottom"""
    o=[]
    for a,x0,x1,h,w in D.get('rails',[]):
        th=np.radians(a); e=np.array([0,np.sin(th),np.cos(th)]); t=np.array([0,np.cos(th),-np.sin(th)]); S=[]; f=np.linspace(0,1,nq(22)); u=np.linspace(-1,1,nq(11))
        for v in f:
            x=x0+(x1-x0)*v; k=min(1,v/.35); hh=h*(1-(1-k)**2)*(1-.25*max(0,(v-.7)/.3)); ww=w*(1-.55*(1-k)**2)*(1-.25*max(0,(v-.6)/.4)); r0=float(rout(min(x,XE),th)); S.append([np.array([x,0,0])+e*(r0-.03+(hh+.03)*(1-abs(c)**3))+t*ww*c for c in u])
        m=sweep(np.array(S),None,smooth=50); m=m if m.volume()>0 else m.flip(); o.append(m)
    return o
def build(sc):
    AN=[]; n=nq(144); base={}; rot_=[]
    def add(node,mat,m,par=None): base.setdefault((node,par),[]).append((mat,m))
    QL=qx(.056*6.02*(XE/6.1)**.5); QI=qx(ST[0]); QT=qx(XS); XT_=lambda th: _xo(QT,th)
    add('Nacelle','metal_le',ring(outer,np.linspace(0,QL,nq(12)),n)); li=np.sqrt(.40/1.83 if 'lipl' not in D else .85*D['lipl']/XF); add('Nacelle','metal_le',ring(inlet,np.linspace(0,li,nq(12)),n,-1)); add('Nacelle','acoustic_liner',ring(inlet,np.linspace(li,1,nq(12)),n,-1,uvfn=lambda P:nuv(P)*[16,1]*[1,64]))
    add('Nacelle','paint_nacelle',ring(outer,np.linspace(QL,QI,nq(12)),n)); add('Nacelle','paint_nacelle',ring(outer,np.linspace(QI,QT,nq(16)),n))
    # fan case, outlet guide vanes, frame
    add('Nacelle','fan_case',rev(([(XF,RF+.006)]+F([(24.05,1.506),(24.06,1.500),(24.50,1.500),(24.51,1.507),(25.05,1.52),(25.62,1.535)]))[::-1],n)); no=44 if NB<30 else 60; add('Nacelle','metal_dark',copies(vane(.86*KF,1.54*KF,XFAN+1.08*KF,.26*KF,.30*KF,16,8,.09,.05,lean=.10*KF),no))
    add('Nacelle','fan_case',rev(F([(24.52,.62),(24.62,.70),(24.95,.80),(25.35,.80)]),nq(72))); add('Nacelle','exhaust_dark',rev(F([(24.50,0),(24.50,.60),(24.52,.62)]),nq(48)).fix())
    # core cowl or, with a common nozzle, the core casing with the lobed mixer; plug
    xi=np.linspace(_c0,XC,nq(34)); th_=.009
    if not MIX:
        add('Nacelle','core_cowl',rev(np.c_[xi,IFS(xi)],nq(120))); add('Nacelle','titanium_nozzle',rev([(XC,RC),(XC+.002,RC-th_),(XC-.22,RC-.0),(XC-.62,RC+.025),(XC-.92,RC+.025)],nq(96),crease=40)); xb=XC-.92; ri=RC+.025
    else:
        add('Nacelle','core_cowl',rev(np.c_[xi,IFS(xi)],nq(96))); nl=18 if NB>30 else 20; xm=XC; pl=0. if D.get('plain') else 1.; Lm=.62*KF+.1 if pl else .10;                          # plain: a round splitter between core and duct, no lobes
        ri=RC-.03; xb=XC-.75
        def mix(q,th,o): a=np.clip(q,0,1)**1.4; return pol(xm-.02+Lm*q,RC-.02*pl+pl*((.16*KF*a)*np.cos(nl*th)-.05*KF*a)+o,th)
        nn=nl*nq(12) if pl else nq(84)
        for o,sg in ((.004,1),(-.004,-1)): add('Nacelle','titanium_nozzle',ring(lambda q,th,o=o: mix(q,th,o),np.linspace(0,1,nq(12)),nn,sg,uvfn=None))
        add('Nacelle','titanium_nozzle',rev([(XC,RC),(XC-.75,ri)],nq(72)).flip())
    p=PLUG if len(PLUG)>2 else np.array([PLUG[0]+[-.75,-.08*KF],PLUG[0]+[-.35,.015],PLUG[0],PLUG[0]*[1,1]+(PLUG[1]-PLUG[0])*[.22,.20],PLUG[0]+(PLUG[1]-PLUG[0])*.5,PLUG[0]+(PLUG[1]-PLUG[0])*.8,PLUG[1]]); add('Nacelle','titanium_plug',rev(np.vstack([spline2(p,nq(30)),[(p[-1,0]+.003,0)]]) if p[-1,1]>0 else spline2(p,nq(30)),nq(72)))
    add('Nacelle','exhaust_dark',rev([(xb,ri+.03),(xb,.0)],nq(48))); add('Nacelle','titanium_plug',copies(vane(float(p[0,1]),ri,xb+.22,.20*KF,.22*KF,10,10,.10,.04),14))
    def bif(z0,z1,w,x0,x1,nose):
        t=np.linspace(-np.pi/2,np.pi/2,10); o=[(x0+nose*(1-np.cos(a)),w*np.sin(a)) for a in t]+[(x1,w*.92),(x1+.03,0),(x1,-w*.92)]; return prism(o,z0,z1,o=(0,0,0),ex=(1,0,0),ey=(0,1,0),smooth=40)
    xf=XFN if CASC else CORE[-1,0]+.1 if not SIDEM else CORE[-1,0]-1.4; add('Nacelle','core_cowl',bif(.55*RC,1.54*KF-.02,D['pyl']*.82,_x0+.05,xf-.05,.45*KF)); add('Nacelle','core_cowl',bif(-1.50*KF,-.55*RC,.09,_x0+.05,xf-.35,.3*KF))
    def dend(th): return _xs(XTe,th)*0+XE
    def edge(x,node,par=None): te=ring(lambda q,th: pol(x+0*q,rout(x,th)-.022*q,th),np.linspace(0,1,2),n,1); te=te if te.N[:,0].mean()>0 else te.flip(); add(node,'metal_bare',te,par)
    if CASC:                                                                      # translating sleeve over cascades (A380: only the inner engines)
        L=XSE-XS; ST_=.62*min(1.,L/2.37); xa=_x0+.10*KF; rc=1.605*KF; _th=np.linspace(0,2*np.pi,37); rc=min(rc,float(rout(max(XS+.09,_x0+.06)+ST_+.03,_th).min())-.063-.022)                 # the cascades stay inside a slim cowl
        def aft(q,th): r=_bl(_O,QT,th); return pol(XT_(th),r-.004+(1.56*KF-r)*q,th)
        tb=ring(aft,np.linspace(0,1,3),n,1,uvfn=None); tb=tb if tb.N[:,0].mean()>0 else tb.flip(); add('Nacelle','primer_bay',tb); cas=[]; nc=11; dx=ST_/ (nc+.4); x1=max(XS+.09,_x0+.06)
        for i in range(nc): x0=x1+dx*i; pr=[(x0,rc),(x0+.010,rc+.040),(x0+.040,rc+.063),(x0+.045,rc+.063),(x0+.016,rc+.036),(x0+.007,rc),(x0,rc)]; cas.append(rev(pr,nq(96 if NE<3 else 64),a0=14,a1=172)); cas.append(rev(pr,nq(96 if NE<3 else 64),a0=188,a1=346))
        bar=bbox((x1+ST_/2,0,rc+.033),(ST_+.03,.022,.066),bev=.003)
        for a in np.r_[np.linspace(14,172,12),np.linspace(188,346,12)]: cas.append(bar.xf(rot((1,0,0),-a)))
        add('Nacelle','cascade',join(cas)); xk=x1+ST_+.02; add('Nacelle','primer_bay',rev([(xk,rc-.005),(xk,rc+.063),(xk+.01,rc+.063),(xk+.01,rc-.005)],nq(96)))
        xt_=teeth(add,n) if CHV else XSE; add('TRSleeve','paint_nacelle',ring(outer,np.linspace(QT+.0012,qx(XSE) if FIX else 1,nq(26)),n) if not CHV else ring(lambda q,th: (lambda x: pol(x,rout(x,th),th))(_xo(QT+.0012,th)*(1-q)+xt_*q),np.linspace(0,1,nq(22)),n),'Nacelle'); xk+=.012
        d=ring(lambda q,th: pol(xk+(xt_-xk)*q,duct(xk+(xt_-xk)*q,th),th),np.linspace(0,1,nq(20)),n,-1); add('TRSleeve','core_cowl',d,'Nacelle')
        if FIX:
            edge(XSE,'TRSleeve','Nacelle'); edge(XE,'Nacelle'); xf0=XSE-.16; un=lambda x,th: rout(x,th)-.034*(1-_sm((x-XSE)/.55)); add('Nacelle','paint_nacelle',ring(lambda q,th: pol(xf0+(XE-xf0)*q,un(xf0+(XE-xf0)*q,th),th),np.linspace(0,1,nq(26)),n))
            add('Nacelle','core_cowl',ring(lambda q,th: pol(xf0+(XE-xf0)*q,np.minimum(duct(xf0+(XE-xf0)*q,th),un(xf0+(XE-xf0)*q,th)-.022),th),np.linspace(0,1,nq(22)),n,-1)); fe=ring(lambda q,th: pol(xf0+0*q,un(xf0,th)+(np.minimum(duct(xf0,th),un(xf0,th)-.022)-un(xf0,th))*q,th),np.linspace(0,1,2),n,1,uvfn=None); add('Nacelle','primer_bay',fe if fe.N[:,0].mean()<0 else fe.flip())
        elif not CHV: te=ring(lambda q,th: pol(XE+0*q,_bl(_O,1.,th)-.022*q,th),np.linspace(0,1,2),n,1); te=te if te.N[:,0].mean()>0 else te.flip(); add('TRSleeve','metal_bare',te,'Nacelle')
        rb=lambda th: np.minimum(rc+.195*KF,rout(xk,th)-.035)
        def fr(q,th): q0=QT+.0012; x=_xo(q0,th); r=_bl(_O,q0,th); k=np.clip(q*3,0,1); m_=np.clip(q*3-1,0,2)/2; return pol(x+.03*k+(xk-.01-x-.03)*m_,r-.05*k-(r-.05-rb(th))*m_,th)
        add('TRSleeve','primer_bay',ring(fr,np.linspace(0,1,10),n,-1,uvfn=None),'Nacelle'); fw=ring(lambda q,th: pol(xk+0*q,rb(th)+(duct(xk,th)-rb(th))*q,th),np.linspace(0,1,2),n,1,uvfn=None); fw=fw if fw.N[:,0].mean()<0 else fw.flip(); add('TRSleeve','primer_bay',fw,'Nacelle')
        for m_ in rails(): add('TRSleeve','paint_nacelle',m_.uv(lambda q: nuv(q)),'Nacelle')
        dw=rev([(XFAN+1.42*KF,1.535*KF),(XFAN+1.62*KF,1.56*KF),(xk-.02,rc-.002)][::-1],n); add('TRBlockersStowed','core_cowl',dw,'Nacelle')
        xh=xk+.05; b_=join([rev([(xh,rc-.005),(xh-.42*KF,1.10*KF)],8,a0=a+1,a1=a+27) for a in np.arange(14,340,28.) if not 168<a+14<192]); add('TRBlockers','core_cowl',b_,'Nacelle'); add('TRBlockers','core_cowl',b_.flip(),'Nacelle')
    else:                                                                         # four pivoting doors in the reverser part, then the fixed common nozzle
        A,B=D['doors']; q0,q1=qx(A),qx(B); aw=np.radians(D.get('door_w',33)); cen=[np.radians(c) for c in D.get('door_c',(47,133,227,313))]; nd_=len(cen); g=.0045; e=[(cen[i]+aw,cen[(i+1)%nd_]-aw+(2*np.pi if i==nd_-1 else 0)) for i in range(nd_)]
        add('Nacelle','paint_nacelle',ring(outer,np.linspace(q1,1,nq(22)),n)); [add('Nacelle','paint_nacelle',ring(outer,np.linspace(q0,q1,nq(12)),nq(10),a0=a,a1=b)) for a,b in e]
        din=lambda q,th: pol(q,duct(q,th),th)
        add('Nacelle','core_cowl',ring(din,np.linspace(B-.10,XE,nq(26)),n,-1)); [add('Nacelle','core_cowl',ring(din,np.linspace(_x0,B-.10,nq(12)),nq(10),-1,a0=a-.01,a1=b+.01)) for a,b in e]; add('Nacelle','core_cowl',ring(din,np.linspace(_x0,A+.06,nq(6)),n,-1))
        te=ring(lambda q,th: pol(XE+0*q,_bl(_O,1.,th)-.022*q,th),np.linspace(0,1,2),n,1); te=te if te.N[:,0].mean()>0 else te.flip(); add('Nacelle','metal_bare',te)
        # walls of the openings: front, rear and along the edges
        for a,b in [(c-aw,c+aw) for c in cen]:
            for x,s_ in ((A,1),(B,-1)): w=ring(lambda q,th: pol(x+0*q+(.06 if s_>0 else -.10)*q,rout(x,th)+(duct(x,th)-rout(x,th))*q,th),np.linspace(0,1,3),nq(16),1,a0=a,a1=b,uvfn=None); w=w if w.N[:,0].mean()*s_>0 else w.flip(); add('Nacelle','primer_bay',w)
            for t,s_ in ((a,1),(b,-1)):
                xs=np.linspace(A,B,nq(12)); P=np.array([[pol(x,rout(x,t),t),pol(x,duct(x,t),t)] for x in xs]); w=grid(P); k=np.array([0,np.cos(t),-np.sin(t)])*s_; w=w if (w.N@k).mean()>0 else w.flip(); add('Nacelle','primer_bay',w)
        for i,c in enumerate(cen,1):
            nd=f'TRDoor{i}_'; a,b=c-aw+g/1.4,c+aw-g/1.4; qa,qb=qx(A+g),qx(B-g); add(nd,'paint_nacelle',ring(outer,np.linspace(qa,qb,nq(12)),nq(20),a0=a,a1=b),'Nacelle'); inn=lambda q,th: pol(q,duct(q,th)+.004,th); add(nd,'core_cowl',ring(inn,np.linspace(A+.07,B-.11,nq(10)),nq(18),-1,a0=a,a1=b),'Nacelle')
            for t,s_ in ((a,-1),(b,1)):
                xs=np.linspace(A+g,B-g,nq(12)); xi_=np.linspace(A+.07,B-.11,nq(12)); P=np.array([[pol(x,rout(x,t),t),pol(y,duct(y,t)+.004,t)] for x,y in zip(xs,xi_)]); w=grid(P); k=np.array([0,np.cos(t),-np.sin(t)])*s_; w=w if (w.N@k).mean()>0 else w.flip(); add(nd,'primer_bay',w,'Nacelle')
            for x,y,s_ in ((A+g,A+.07,-1),(B-g,B-.11,1)): w=ring(lambda q,th: pol(x+(y-x)*q,rout(x,th)+(duct(y,th)+.004-rout(x,th))*q,th),np.linspace(0,1,3),nq(16),1,a0=a,a1=b,uvfn=None); w=w if w.N[:,0].mean()*s_>0 else w.flip(); add(nd,'primer_bay',w,'Nacelle')
            xp=A+D.get('door_p',.60)*(B-A); rp=float(rout(xp,c))-.10; rot_.append((nd,np.array([xp,rp*np.sin(c),rp*np.cos(c)]),np.array([0,np.cos(c),-np.sin(c)])))
    def chine(sgn):
        th=np.radians(D.get('chine_a',52))*sgn; x0=ST[0]*D.get('chine_x',.75); x1=x0+1.25*KF*D.get('chine_l',1.); xs=np.linspace(x0,x1,14); h=np.interp(xs,[x0,x0+.55*(x1-x0),x1-.10,x1],[0,.27*KF,.34*KF,.20*KF])*D.get('chine_h',1.); w=.012; S=[]; e=np.array([0,np.sin(th),np.cos(th)]); t=np.array([0,np.cos(th),-np.sin(th)])
        for x,hh in zip(xs,h): r=float(rout(x,th))-.03; o=np.array([x,0,0]); S.append(np.array([o+e*r-t*(w+.012),o+e*(r+.05)-t*w,o+e*(r+.03+hh)-t*.003,o+e*(r+.03+hh)+t*.003,o+e*(r+.05)+t*w,o+e*r+t*(w+.012)]))
        return sweep(np.array(S),None,smooth=20)
    fan=copies(fan_blade(),NB); hub=rev(F([(24.02,.455),(24.45,.60),(24.49,.60)]),nq(72)); xh=XFAN-.18*KF; k=np.linspace(0,1,nq(26)); prf=np.c_[D['tip']+(xh-D['tip'])*k**(1.25 if NB<26 else 1.08),RHUB*k**(.80 if NB<26 else .93)]; spn=rev(prf,nq(72),crease=60)
    def suv(m,off): r=np.hypot(m.P[:,1],m.P[:,2])/(RHUB*1.01)*.48; a=np.arctan2(m.P[:,1],m.P[:,2]); m=m.copy(); m.UV=np.c_[(.5+r*np.sin(a))*.5+off,.5-r*np.cos(a)]; return m
    blur=[]
    for x0,x1 in ((-.18,-.07),(0.,.04)): c=rev([(XFAN+x0*KF,RHUB),(XFAN+x1*KF,RF-.005)],nq(96)); r=np.hypot(c.P[:,1],c.P[:,2])/RF*.49; a=np.arctan2(c.P[:,1],c.P[:,2]); c.UV=np.c_[.5+r*np.sin(a),.5-r*np.cos(a)]; blur.append(c if c.N[:,0].mean()<0 else c.flip())
    blur=join(blur); py={}
    for e,(lx,ey,ez) in enumerate(ENG,1):
        if ey==0: continue                                                    # middle engine of the 727: trijet.py
        sd=1 if ey>0 else -1; l='R' if sd>0 else 'L'; W_='Wing'+l if not SIDEM else 'Fuselage'; T=(lx,ey,ez); w=float(W.flexw(np.array([abs(ey)]))[0]) if not SIDEM else 0.; fl=lambda P,sd=sd,w=w: np.c_[np.full(len(P),w),np.full(len(P),float(sd))]; AX=[round(float(v),6) for v in TILT[sd]@np.array([1.,0,0])]; tr=lambda m,R=TILT[sd]: m.xf(R,T); tl=(lambda m: m.xf(np.eye(3),T)); on=e in REVS
        for (nd,par),ms in base.items():
            if nd=='TRBlockers' and not on: continue
            for mat,m in ms: sc.add(nd+str(e),mat,tr(m if sd>0 else flipy(m)),fl,parent=(par+str(e)) if par else W_)
        for c in D['chine']: h=chine(-c); sc.add(f'Nacelle{e}','paint_grey',tr(h if sd>0 else flipy(h)),fl)
        sc.add(f'Fan{e}','fan_blade',tr(fan),fl,parent=f'Nacelle{e}'); sc.add(f'Spinner{e}','metal_dark',tr(hub),fl,parent=f'Nacelle{e}'); sc.add(f'Spinner{e}','spinner',tr(suv(spn,0.)),fl); sc.add(f'SpinnerBlur{e}','metal_dark',tr(hub),fl,parent=f'Nacelle{e}'); sc.add(f'SpinnerBlur{e}','spinner',tr(suv(spn,.5)),fl); sc.add(f'FanBlur{e}','fan_blur',tr(blur),fl,parent=f'Nacelle{e}')
        if SIDEM:
            if ey<0: py[0]=stub(lx,-ey,ez)
            q=py[0]; sc.add(f'Pylon{e}','paint_pylon',q if sd>0 else q.mirror(),fl,parent=W_); [sc.add(f'Nacelle{e}',k_,tr(m_ if sd>0 else flipy(m_)),fl) for k_,m_ in guide()]
        ka=round(abs(ey),2); py[ka]=py[ka] if ka in py else pylon(lx,abs(ey),ez) if not SIDEM else None; q=None if SIDEM else py[ka].xf(np.eye(3),(0,D.get('pyl_y',0.),0)); q=q if sd>0 or SIDEM else q.mirror(); SIDEM or sc.add(f'Pylon{e}','paint_pylon',tl(q),fl,parent=W_);
        for m_,k_ in (pylon_parts(lx,abs(ey),ez) if not SIDEM else ()): sc.add(f'Pylon{e}',k_,tl(m_ if sd>0 else m_.mirror()),fl)
        pv=[round(float(v),4) for v in T]; P=f'eng/{e}/'
        for nd in ('Fan','Spinner','SpinnerBlur'): AN.append(dict(node=nd+str(e),type='spin',axis=AX,pivot=pv,prop=P+'fan-angle-deg',factor=1.))
        AN.append(dict(node=f'Fan{e}',type='visible',prop=P+'n1',min=-1,max=32)); AN.append(dict(node=f'Spinner{e}',type='visible',prop=P+'n1',min=-1,max=32)); AN.append(dict(node=f'FanBlur{e}',type='visible',prop=P+'n1',min=32,max=1e9)); AN.append(dict(node=f'SpinnerBlur{e}',type='visible',prop=P+'n1',min=32,max=1e9))
        if on and CASC: AN.append(dict(node=f'TRSleeve{e}',type='translate',axis=AX,prop=P+'rev-pos',factor=round(ST_,3))); AN.append(dict(node=f'TRBlockers{e}',type='visible',prop=P+'rev-pos',min=.4,max=2.)); AN.append(dict(node=f'TRBlockersStowed{e}',type='visible',prop=P+'rev-pos',min=-1.,max=.4))
        for nd,p0,ax in rot_: AN.append(dict(node=nd+str(e),type='rotate',axis=[round(float(v),6) for v in ax],pivot=[round(float(v),4) for v in p0+np.array(T)],prop=P+'rev-pos',factor=D.get('door_a',52.)))
    return AN
