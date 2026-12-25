"""Nacelles, fans, thrust reversers and pylons of the A330, A340 and A380 family (method of the A350 generator; outlines and printed sizes: nacelles.json, pylons: side views of the Airbus drawings).
Everything of one engine is built round the origin (x from the top of the lip, y, z from the engine axis) and placed at each engine."""
import json, os, numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from geom import *; import wing as W, ty
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'nacelles.json')))[ty.S.t['pod']]; ENG=ty.S.engines; NE=len(ENG); NB=D['nb']; RF=D['rf']; MIX=D['mixed']; ST=D['st']; XE=ST[3]; XFN=ST[2]                                        # XE: end of the outer cowl
CASC=D['rev']=='cascade'; REVS=[2,3] if ty.A380 else list(range(1,NE+1)); XS=(ST[1]+.06) if CASC else D['doors'][0]                                                                                     # XS: front edge of the sleeve or of the reverser doors
_s=lambda a:np.sqrt(np.asarray(a,float)); XB=D['xb']; XH={'t':0.,'s':XB/2,'b':XB}
def _k(T):
    """outer line: smooth curve in the square root of the length through the lip, the read points and the rear end"""
    x,r=np.array(T).T; q=np.sqrt(np.clip(x/x[-1],0,1)); k=np.r_[True,np.diff(q)>1e-4]; x,r,q=x[k],r[k],q[k]; from fuselage import pspline
    w=pspline(q,r,np.r_[0,.09,.18,.28,.40,.52,.64,.76,.88,1.001],2e-5,[(0,0,r[0])]); return w
_top=np.array(D['top']); _bot=np.array(D['bot']); _wr=PchipInterpolator(*np.array(D['W']).T); XTe={'t':float(_top[-1,0]),'s':float(_top[-1,0]),'b':float(_bot[-1,0])+XB}
_xs_=np.linspace(0,1,60)**2*(XE-.03); _rt=np.interp(_xs_,_top[:,0],_top[:,1]); _rb=np.interp(np.clip(_xs_-XB*(1-_xs_/XE),0,None),_bot[:,0],_bot[:,1]); _side=np.c_[_xs_,(_rt+_rb)/2*_wr(_xs_)]
_O={'t':_k(D['top']),'b':_k(D['bot']),'s':_k(_side)}; TH=D['throat']; LEN={'t':XE,'s':XE-XB/2,'b':XE-XB}
_hl={k:float(_O[k](0)) for k in 'tsb'}; XF=D['fan']-.33*RF/1.5                                                                                      # front of the fan case
def _inl(k):
    h=_hl[k]; t=TH*{'t':1.012,'s':1.,'b':.975}[k]; L=XF-XH[k]; x=np.array([0,.03,.12,.30,.60])*min(1.,L/1.7); return CubicSpline(_s(np.r_[x,.62*L,L]/L),np.r_[h,h-(h-t)*.42,h-(h-t)*.80,t+.012,t,t+.25*(RF-t),RF+.006])
_N={k:_inl(k) for k in 'tsb'}; PB=D['pb']
def _bl(d,q,th,pb=None):
    """top / side / bottom key radii -> radius at angle th (0 top, +90 = +Y); lower half: superellipse (flattened belly of the cowl)"""
    np.seterr(divide="ignore"); c,s=np.cos(th),np.sin(th); w=d["s"](q); u=1/np.sqrt((s/w)**2+(np.maximum(c,0)/d['t'](q))**2); p=2+((PB if pb is None else pb)-2)*np.clip((1-np.asarray(q,float)**2)/.35,0,1); l=1/((np.abs(s)/w)**p+(np.maximum(-c,0)/d['b'](q))**p)**(1/p); return np.where(c>=0,u,l)
def _xs(d,th): c=np.cos(th); return (d['t']+d['b'])/2+(d['t']-d['b'])/2*c
def pol(x,r,th): return np.stack(np.broadcast_arrays(x,r*np.sin(th),r*np.cos(th)),-1)
def _xo(q,th): a=_xs(XH,th); return a+q*q*(XE-a)
def outer(q,th): return pol(_xo(q,th),_bl(_O,q,th),th)                                                                                        # q = sqrt(fraction of the length)
def inlet(q,th): xi=q*q; a=_xs(XH,th); return pol(a+xi*(XF-a),_bl(_N,q,th,2.),th)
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
def duct(x,th): return np.minimum(DUCT(np.clip(x,_x0,XE)),rout(x,th)-.022-.075*np.clip((XE-x)/.6,0,1))
def fan_blade():
    """wide hollow blade (Trent) or narrow blade with a mid-span support (CFM56-5C)"""
    nar=NB>30; r=np.r_[.40,np.linspace(.47,1.45,nq(20)),1.485,1.497]; f=(r-.45)/1.05; I=lambda x,y: PchipInterpolator(x,y)(np.clip(f,0,1)); cs=(22/NB)*(1.13 if NB>21 else 1.)
    st=I([0,.2,.45,.7,1],[14,27,42,53,61.5]); ch=I([0,.3,.6,.85,1],[.44,.54,.625,.66,.60])*cs; cam=I([0,.3,.6,1],[.115,.085,.045,.012]); th=I([0,.3,.6,1],[.085,.055,.036,.022]); xm=I([0,.3,.6,.85,1],[24.20,24.175,24.165,24.215,24.285]) if NB<26 else np.full(len(r),24.2); sk=I([0,.3,.55,.8,1],[0,.012,.022,-.005,-.07])*(0 if nar else .5 if NB>25 else 1)
    n=nq(15); u=.5-.5*np.cos(np.linspace(0,np.pi,n)); S=[]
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
PYT={'trent700':[(1.30,1.50),(2.0,1.70),(2.9,1.89),(4.2,2.05),(4.85,2.11)],'cfm56':[(.83,1.13),(1.7,1.40),(2.8,1.62),(3.75,1.80),(4.05,1.89)],'trent500':[(1.60,1.44),(2.3,1.63),(3.2,1.86),(4.0,1.92),(4.5,2.02)],'trent7000':[(1.25,1.82),(1.9,2.12),(2.5,2.29),(3.1,2.33),(4.0,2.31),(5.4,2.24)],'trent900':[(2.7,1.92),(3.5,2.10),(4.3,2.22),(5.0,2.26),(5.9,2.40)]}[ty.S.t['pod']]
PYB={'trent700':[(7.05,.50),(7.55,.52),(8.05,.61),(8.33,.72),(8.85,1.08),(9.2,1.33)],'cfm56':[(5.40,.62),(5.75,.65),(6.2,.71),(6.7,.83),(7.3,1.12),(7.9,1.45)],'trent500':[(5.75,.66),(6.2,.55),(6.9,.52),(7.8,.60),(8.5,.95),(9.2,1.40)],'trent7000':[(5.85,.90),(6.3,.66),(7.0,.54),(7.7,.59),(8.8,.66),(9.2,.88),(10.2,1.68)],'trent900':[(6.4,.75),(7.2,.60),(8.3,.53),(10.1,.53),(11.1,1.10),(12.0,1.61)]}[ty.S.t['pod']]
def pylon(lx,ey,ez):
    """fairing: sections along x; lateral coordinate positive outboard; the top runs under or over the leading edge into the wing"""
    xl=float(W.le(ey))-lx; xt=float(W.te(ey))-lx; X0=PYT[0][0]; X2=xl+.62*(xt-xl); xe=XFN if not MIX else XE; hwm=D['pyl']; zl=float(W.L.zq(ey,lx+xl+.12,1.))-ez                                                                                                  # xl: leading edge, X2: rear end under the wing
    X=np.unique(np.r_[np.linspace(X0,X0+1.2,nq(16)),np.linspace(X0+1.2,xl,nq(20)),np.linspace(xl-.15,xl+.7,nq(16)),np.linspace(xe-.1,xe+.5,nq(12)),np.linspace(xl+.7,X2,nq(34))])
    pt=np.array([p for p in PYT if p[0]<xl-.25]+[(xl+.02,zl+.02)]); ztop=PchipInterpolator(*pt.T); hw=PchipInterpolator(np.r_[X0,X0+.2,X0+.6,X0+1.2,X0+2.2,xe,xe+.55*(X2-xe),xe+.8*(X2-xe),X2],np.array([.08,.34,.61,.83,1.,1.,.78,.42,.03])*hwm)
    pb=np.array(PYB); zb=PchipInterpolator(np.r_[pb[:,0],max(X2,pb[-1,0]+.8)],np.r_[pb[:,1],pb[-1,1]+.45]); n=nq(20); S=[]
    for x in X:
        h=float(hw(x)); cow=float(rout(min(x,XE),0.))-.16; f=np.clip((x-xe+.10)/.26,0,1); f=f*f*(3-2*f); b=cow+(float(zb(max(x,pb[0,0])))-cow)*f; zw=float(W.L.zq(ey,min(max(lx+x,lx+xl+.05),lx+xt-.5),0.))-ez; zu=float(W.L.zq(ey,min(max(lx+x,lx+xl+.05),lx+xt-.5),1.))-ez
        g=np.clip((x-xl)/.30,0,1); g=g*g*(3-2*g); t=float(ztop(min(x,xl+.02))); t=t+(min(max(zw+.08,b+.04),max(zu-.05,zw+.03))-t)*g; b=min(b,t-.02)
        rt=min(h*.95,(t-b)*.6)*(1-g)+.02*g; rb=min(.10,h*.6,(t-b)*.3); a=np.linspace(0,np.pi/2,n); flare=.08*g*np.clip((X2-.3-x)/2,0,1)*np.clip(h/.25,0,1)
        R=[(0,b)]+[(h-rb+rb*np.sin(p),b+rb-rb*np.cos(p)) for p in np.linspace(0,np.pi/2,6)]; z0=b+rb; z1=t-rt; ff=np.linspace(0,1,8)[1:-1]; R+=[(h+flare*max(0,(v-.55)/.45)**2,z0+(z1-z0)*v) for v in ff]; R+=[(h-rt+rt*np.cos(p)+flare,z1+rt*np.sin(p)) for p in a]; R+=[(0,t)]; R=np.array(R)
        L=np.vstack([R,(R*[-1,1])[::-1][1:-1]]); S.append(np.c_[np.full(len(L),x),L[:,0],L[:,1]])
    return sweep(np.array(S),None,smooth=40)
def build(sc):
    AN=[]; n=nq(144); base={}; rot_=[]
    def add(node,mat,m,par=None): base.setdefault((node,par),[]).append((mat,m))
    QL=qx(.056*6.02*(XE/6.1)**.5); QI=qx(ST[0]); QT=qx(XS); XT_=lambda th: _xo(QT,th)
    add('Nacelle','metal_le',ring(outer,np.linspace(0,QL,nq(12)),n)); li=np.sqrt(.40/1.83); add('Nacelle','metal_le',ring(inlet,np.linspace(0,li,nq(12)),n,-1)); add('Nacelle','acoustic_liner',ring(inlet,np.linspace(li,1,nq(12)),n,-1,uvfn=lambda P:nuv(P)*[16,1]*[1,64]))
    add('Nacelle','paint_nacelle',ring(outer,np.linspace(QL,QI,nq(12)),n)); add('Nacelle','paint_nacelle',ring(outer,np.linspace(QI,QT,nq(16)),n))
    # fan case, outlet guide vanes, frame
    add('Nacelle','fan_case',rev(([(XF,RF+.006)]+F([(24.05,1.506),(24.06,1.500),(24.50,1.500),(24.51,1.507),(25.05,1.52),(25.62,1.535)]))[::-1],n)); no=44 if NB<30 else 60; add('Nacelle','metal_dark',copies(vane(.86*KF,1.54*KF,XFAN+1.08*KF,.26*KF,.30*KF,16,8,.09,.05,lean=.10*KF),no))
    add('Nacelle','fan_case',rev(F([(24.52,.62),(24.62,.70),(24.95,.80),(25.35,.80)]),nq(72))); add('Nacelle','exhaust_dark',rev(F([(24.50,0),(24.50,.60),(24.52,.62)]),nq(48)).fix())
    # core cowl or, with a common nozzle, the core casing with the lobed mixer; plug
    xi=np.linspace(_c0,XC,nq(34)); th_=.009
    if not MIX:
        add('Nacelle','core_cowl',rev(np.c_[xi,IFS(xi)],nq(120))); add('Nacelle','titanium_nozzle',rev([(XC,RC),(XC+.002,RC-th_),(XC-.22,RC-.0),(XC-.62,RC+.025),(XC-.92,RC+.025)],nq(96),crease=40)); xb=XC-.92; ri=RC+.025
    else:
        add('Nacelle','core_cowl',rev(np.c_[xi,IFS(xi)],nq(96))); nl=18 if NB>30 else 20; xm=XC; Lm=.62*KF+.1; ri=RC-.03; xb=XC-.75
        def mix(q,th,o): a=np.clip(q,0,1)**1.4; return pol(xm-.02+Lm*q,RC-.02+(.16*KF*a)*np.cos(nl*th)-.05*KF*a+o,th)
        nn=nl*nq(12)
        for o,sg in ((.004,1),(-.004,-1)): add('Nacelle','titanium_nozzle',ring(lambda q,th,o=o: mix(q,th,o),np.linspace(0,1,nq(12)),nn,sg,uvfn=None))
        add('Nacelle','titanium_nozzle',rev([(XC,RC),(XC-.75,ri)],nq(72)).flip())
    p=PLUG if len(PLUG)>2 else np.array([PLUG[0]+[-.75,-.08*KF],PLUG[0]+[-.35,.015],PLUG[0],PLUG[0]*[1,1]+(PLUG[1]-PLUG[0])*[.22,.20],PLUG[0]+(PLUG[1]-PLUG[0])*.5,PLUG[0]+(PLUG[1]-PLUG[0])*.8,PLUG[1]]); add('Nacelle','titanium_plug',rev(np.vstack([spline2(p,nq(30)),[(p[-1,0]+.003,0)]]) if p[-1,1]>0 else spline2(p,nq(30)),nq(72)))
    add('Nacelle','exhaust_dark',rev([(xb,ri+.03),(xb,.0)],nq(48))); add('Nacelle','titanium_plug',copies(vane(float(p[0,1]),ri,xb+.22,.20*KF,.22*KF,10,10,.10,.04),14))
    def bif(z0,z1,w,x0,x1,nose):
        t=np.linspace(-np.pi/2,np.pi/2,10); o=[(x0+nose*(1-np.cos(a)),w*np.sin(a)) for a in t]+[(x1,w*.92),(x1+.03,0),(x1,-w*.92)]; return prism(o,z0,z1,o=(0,0,0),ex=(1,0,0),ey=(0,1,0),smooth=40)
    xf=XFN if CASC else CORE[-1,0]+.1; add('Nacelle','core_cowl',bif(.55*RC,1.54*KF-.02,D['pyl']*.82,_x0+.05,xf-.05,.45*KF)); add('Nacelle','core_cowl',bif(-1.50*KF,-.55*RC,.09,_x0+.05,xf-.35,.3*KF))
    def dend(th): return _xs(XTe,th)*0+XE
    if CASC:                                                                      # translating sleeve over cascades (A380: only the inner engines)
        L=XE-XS; ST_=.62*min(1.,L/2.37); xa=_x0+.10*KF; rc=1.605*KF
        def aft(q,th): r=_bl(_O,QT,th); return pol(XT_(th),r-.004+(1.56*KF-r)*q,th)
        tb=ring(aft,np.linspace(0,1,3),n,1,uvfn=None); tb=tb if tb.N[:,0].mean()>0 else tb.flip(); add('Nacelle','primer_bay',tb); cas=[]; nc=11; dx=ST_/ (nc+.4); x1=max(XS+.09,_x0+.06)
        for i in range(nc): x0=x1+dx*i; pr=[(x0,rc),(x0+.010,rc+.040),(x0+.040,rc+.063),(x0+.045,rc+.063),(x0+.016,rc+.036),(x0+.007,rc),(x0,rc)]; cas.append(rev(pr,nq(96),a0=14,a1=172)); cas.append(rev(pr,nq(96),a0=188,a1=346))
        bar=bbox((x1+ST_/2,0,rc+.033),(ST_+.03,.022,.066),bev=.003)
        for a in np.r_[np.linspace(14,172,12),np.linspace(188,346,12)]: cas.append(bar.xf(rot((1,0,0),-a)))
        add('Nacelle','cascade',join(cas)); xk=x1+ST_+.02; add('Nacelle','primer_bay',rev([(xk,rc-.005),(xk,rc+.063),(xk+.01,rc+.063),(xk+.01,rc-.005)],nq(96)))
        add('TRSleeve','paint_nacelle',ring(outer,np.linspace(QT+.0012,1,nq(26)),n),'Nacelle'); xk+=.012
        d=ring(lambda q,th: pol(xk+(XE-xk)*q,duct(xk+(XE-xk)*q,th),th),np.linspace(0,1,nq(20)),n,-1); add('TRSleeve','core_cowl',d,'Nacelle'); te=ring(lambda q,th: pol(XE+0*q,_bl(_O,1.,th)-.022*q,th),np.linspace(0,1,2),n,1); te=te if te.N[:,0].mean()>0 else te.flip(); add('TRSleeve','metal_bare',te,'Nacelle')
        rb=lambda th: np.minimum(rc+.195*KF,rout(xk,th)-.035)
        def fr(q,th): q0=QT+.0012; x=_xo(q0,th); r=_bl(_O,q0,th); k=np.clip(q*3,0,1); m_=np.clip(q*3-1,0,2)/2; return pol(x+.03*k+(xk-.01-x-.03)*m_,r-.05*k-(r-.05-rb(th))*m_,th)
        add('TRSleeve','primer_bay',ring(fr,np.linspace(0,1,10),n,-1,uvfn=None),'Nacelle'); fw=ring(lambda q,th: pol(xk+0*q,rb(th)+(duct(xk,th)-rb(th))*q,th),np.linspace(0,1,2),n,1,uvfn=None); fw=fw if fw.N[:,0].mean()<0 else fw.flip(); add('TRSleeve','primer_bay',fw,'Nacelle')
        dw=rev([(XFAN+1.42*KF,1.535*KF),(XFAN+1.62*KF,1.56*KF),(xk-.02,rc-.002)][::-1],n); add('TRBlockersStowed','core_cowl',dw,'Nacelle')
        xh=xk+.05; b_=join([rev([(xh,rc-.005),(xh-.42*KF,1.10*KF)],8,a0=a+1,a1=a+27) for a in np.arange(14,340,28.) if not 168<a+14<192]); add('TRBlockers','core_cowl',b_,'Nacelle'); add('TRBlockers','core_cowl',b_.flip(),'Nacelle')
    else:                                                                         # four pivoting doors in the reverser part, then the fixed common nozzle
        A,B=D['doors']; q0,q1=qx(A),qx(B); aw=np.radians(33); cen=[np.radians(c) for c in (47,133,227,313)]; g=.0045; e=[(cen[i]+aw,cen[(i+1)%4]-aw+(2*np.pi if i==3 else 0)) for i in range(4)]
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
            xp=A+.60*(B-A); rp=float(rout(xp,c))-.10; rot_.append((nd,np.array([xp,rp*np.sin(c),rp*np.cos(c)]),np.array([0,np.cos(c),-np.sin(c)])))
    def chine(sgn):
        th=np.radians(52)*sgn; x0=ST[0]*.75; x1=x0+1.25*KF; xs=np.linspace(x0,x1,14); h=np.interp(xs,[x0,x0+.55*(x1-x0),x1-.10,x1],[0,.27*KF,.34*KF,.20*KF]); w=.012; S=[]; e=np.array([0,np.sin(th),np.cos(th)]); t=np.array([0,np.cos(th),-np.sin(th)])
        for x,hh in zip(xs,h): r=float(rout(x,th))-.03; o=np.array([x,0,0]); S.append(np.array([o+e*r-t*(w+.012),o+e*(r+.05)-t*w,o+e*(r+.03+hh)-t*.003,o+e*(r+.03+hh)+t*.003,o+e*(r+.05)+t*w,o+e*r+t*(w+.012)]))
        return sweep(np.array(S),None,smooth=20)
    fan=copies(fan_blade(),NB); hub=rev(F([(24.02,.455),(24.45,.60),(24.49,.60)]),nq(72)); xh=XFAN-.18*KF; k=np.linspace(0,1,nq(26)); prf=np.c_[D['tip']+(xh-D['tip'])*k**(1.25 if NB<26 else 1.08),RHUB*k**(.80 if NB<26 else .93)]; spn=rev(prf,nq(72),crease=60)
    def suv(m,off): r=np.hypot(m.P[:,1],m.P[:,2])/(RHUB*1.01)*.48; a=np.arctan2(m.P[:,1],m.P[:,2]); m=m.copy(); m.UV=np.c_[(.5+r*np.sin(a))*.5+off,.5-r*np.cos(a)]; return m
    blur=[]
    for x0,x1 in ((-.18,-.07),(0.,.04)): c=rev([(XFAN+x0*KF,RHUB),(XFAN+x1*KF,RF-.005)],nq(96)); r=np.hypot(c.P[:,1],c.P[:,2])/RF*.49; a=np.arctan2(c.P[:,1],c.P[:,2]); c.UV=np.c_[.5+r*np.sin(a),.5-r*np.cos(a)]; blur.append(c if c.N[:,0].mean()<0 else c.flip())
    blur=join(blur); py={}
    for e,(lx,ey,ez) in enumerate(ENG,1):
        sd=1 if ey>0 else -1; l='R' if sd>0 else 'L'; W_='Wing'+l; T=(lx,ey,ez); w=float(W.flexw(np.array([abs(ey)]))[0]); fl=lambda P,sd=sd,w=w: np.c_[np.full(len(P),w),np.full(len(P),float(sd))]; tr=lambda m: m.xf(np.eye(3),T); on=e in REVS
        for (nd,par),ms in base.items():
            if nd=='TRBlockers' and not on: continue
            for mat,m in ms: sc.add(nd+str(e),mat,tr(m),fl,parent=(par+str(e)) if par else W_)
        for c in D['chine']: sc.add(f'Nacelle{e}','paint_grey',tr(chine(-sd*c)),fl)
        sc.add(f'Fan{e}','fan_blade',tr(fan),fl,parent=f'Nacelle{e}'); sc.add(f'Spinner{e}','metal_dark',tr(hub),fl,parent=f'Nacelle{e}'); sc.add(f'Spinner{e}','spinner',tr(suv(spn,0.)),fl); sc.add(f'SpinnerBlur{e}','metal_dark',tr(hub),fl,parent=f'Nacelle{e}'); sc.add(f'SpinnerBlur{e}','spinner',tr(suv(spn,.5)),fl); sc.add(f'FanBlur{e}','fan_blur',tr(blur),fl,parent=f'Nacelle{e}')
        ka=round(abs(ey),2); py[ka]=py[ka] if ka in py else pylon(lx,abs(ey),ez); q=py[ka]; q=q if sd>0 else q.mirror(); sc.add(f'Pylon{e}','paint_pylon',tr(q),fl,parent=W_); xd=XE+1.1 if not MIX else XE+.55; zd=float(np.interp(xd,*np.array(PYB).T)); sc.add(f'Pylon{e}','titanium_nozzle',tr(beam((xd,0,zd+.12),(xd+.10,0,zd-.22),.05,.16,up=(1,0,0),bev=.01)),fl)
        pv=[round(float(v),4) for v in (0.,ey,ez)]; P=f'eng/{e}/'
        for nd in ('Fan','Spinner','SpinnerBlur'): AN.append(dict(node=nd+str(e),type='spin',axis=[1,0,0],pivot=pv,prop=P+'fan-angle-deg',factor=1.))
        AN.append(dict(node=f'Fan{e}',type='visible',prop=P+'n1',min=-1,max=32)); AN.append(dict(node=f'Spinner{e}',type='visible',prop=P+'n1',min=-1,max=32)); AN.append(dict(node=f'FanBlur{e}',type='visible',prop=P+'n1',min=32,max=1e9)); AN.append(dict(node=f'SpinnerBlur{e}',type='visible',prop=P+'n1',min=32,max=1e9))
        if on and CASC: AN.append(dict(node=f'TRSleeve{e}',type='translate',axis=[1,0,0],prop=P+'rev-pos',factor=round(ST_,3))); AN.append(dict(node=f'TRBlockers{e}',type='visible',prop=P+'rev-pos',min=.4,max=2.)); AN.append(dict(node=f'TRBlockersStowed{e}',type='visible',prop=P+'rev-pos',min=-1.,max=.4))
        for nd,p0,ax in rot_: AN.append(dict(node=nd+str(e),type='rotate',axis=[round(float(v),6) for v in ax],pivot=[round(float(v),4) for v in p0+np.array(T)],prop=P+'rev-pos',factor=52.))
    return AN
