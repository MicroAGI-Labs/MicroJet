"""Rolls-Royce Trent XWB-84 nacelle, fan, reverser, core and pylon (profiles from AC sheet 5 engine views)."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from geom import *; import wing as W
EY,EZ=10.50,-2.80; NB=22; SPAN_W=float(W.flexw(np.array([EY]))[0])
_s=lambda a:np.sqrt(np.asarray(a,float))
XH={'t':21.91,'s':22.02,'b':22.13}; XT={'t':28.10,'s':28.04,'b':27.98}
_D={'t':([0,.03,.12,.34,.83,1.48,2.4,3.5,4.35,5.23,6.19],[1.650,1.738,1.832,1.927,2.018,2.068,2.068,1.995,1.900,1.745,1.497]),
    's':([0,.03,.12,.30,.70,1.30,2.0,2.9,3.6,4.5,5.2,6.02],[1.585,1.660,1.740,1.812,1.890,1.948,1.970,1.945,1.888,1.780,1.655,1.462]),
    'b':([0,.03,.12,.30,.61,1.18,1.93,2.81,3.44,4.30,5.05,5.85],[1.500,1.562,1.632,1.696,1.757,1.832,1.877,1.862,1.812,1.700,1.575,1.408])}
_O={k:CubicSpline(_s(np.array(x)/x[-1]),r) for k,(x,r) in _D.items()}
_I={'t':([0,.03,.12,.30,.60,1.1,1.94],[1.650,1.585,1.530,1.498,1.485,1.492,1.505]),'s':([0,.03,.12,.30,.60,1.1,1.83],[1.585,1.530,1.482,1.457,1.450,1.470,1.505]),'b':([0,.03,.12,.30,.60,1.1,1.72],[1.500,1.455,1.418,1.405,1.415,1.450,1.505])}
_N={k:CubicSpline(_s(np.array(x)/x[-1]),r) for k,(x,r) in _I.items()}; XF=23.85                                            # front of the fan case
def _bl(d,q,th):
    """top / side / bottom key radii -> radius at angle th (0 top, +90 = +Y)"""
    c,s=np.cos(th),np.sin(th); h=np.where(c>=0,d['t'](q),d['b'](q)); w=d['s'](q); return 1/np.sqrt((s/w)**2+(c/h)**2)
def _xs(d,th): c=np.cos(th); return (d['t']+d['b'])/2+(d['t']-d['b'])/2*c
def pol(x,r,th): return np.stack(np.broadcast_arrays(x,r*np.sin(th),EZ+r*np.cos(th)),-1)
def outer(q,th): xi=q*q; return pol(_xs(XH,th)+xi*(_xs(XT,th)-_xs(XH,th)),_bl(_O,q,th),th)                                  # q = sqrt(fraction of length)
def inlet(q,th): xi=q*q; a=_xs(XH,th); return pol(a+xi*(XF-a),_bl(_N,q,th),th)
def nuv(P): th=np.arctan2(P[...,1],P[...,2]-EZ); return np.stack([(P[...,0]-21.8)/6.4,(th/(2*np.pi))%1.],-1)
def ring(fn,qs,n,out=1,a0=0.,a1=2*np.pi,uvfn=nuv):
    """surface of revolution-like patch fn(q,th); out=+1 faces away from the axis"""
    th=np.linspace(a0,a1,n+1); Q_,T=np.meshgrid(qs,th,indexing='ij'); P=fn(Q_,T); N=fd_normal(fn,Q_,T,1e-4,(min(qs)+0*1e-9,max(qs)),None); d=(N[...,1]*np.sin(T)+N[...,2]*np.cos(T)).mean()
    if d*out<0: N=-N
    uv=None
    if uvfn is not None: uv=uvfn(P); uv[...,1]=np.broadcast_to(th/(2*np.pi),uv.shape[:2])
    return Mesh(P,N,grid_faces(len(qs),n+1),uv if uv is not None else np.stack([Q_,T/(2*np.pi)],-1)).fix()
def rev(prof,n=96,crease=25,a0=0,a1=360): return revolve(prof,n,(0,0,EZ),(1,0,0),crease=crease,a0=a0,a1=a1,ref=(0,0,1))      # right of travel = outward for increasing x
def q_at(x,th=np.pi/2): return np.sqrt((x-_xs(XH,th))/(_xs(XT,th)-_xs(XH,th)))
QL,QI,QT=np.sqrt(.056),np.sqrt(.239),np.sqrt(.606)
DUCT=PchipInterpolator([25.60,25.9,26.4,27.0,27.6,28.10],[1.535,1.575,1.605,1.585,1.525,1.440])                              # outer wall of the bypass duct
IFS=PchipInterpolator([25.35,25.7,26.2,26.8,27.4,28.0,28.35,28.62],[.80,.93,1.06,1.08,1.02,.925,.868,.835])                 # core cowl
def fan_blade():
    r=np.r_[.40,np.linspace(.47,1.45,nq(20)),1.485,1.497]; f=(r-.45)/1.05
    st=PchipInterpolator([0,.2,.45,.7,1],[14,27,42,53,61.5])(np.clip(f,0,1)); ch=PchipInterpolator([0,.3,.6,.85,1],[.44,.54,.625,.66,.60])(np.clip(f,0,1)); cam=PchipInterpolator([0,.3,.6,1],[.115,.085,.045,.012])(np.clip(f,0,1)); th=PchipInterpolator([0,.3,.6,1],[.085,.055,.036,.022])(np.clip(f,0,1)); xm=PchipInterpolator([0,.3,.6,.85,1],[24.20,24.175,24.165,24.215,24.285])(np.clip(f,0,1)); sk=PchipInterpolator([0,.3,.55,.8,1],[0,.012,.022,-.005,-.07])(np.clip(f,0,1))
    n=nq(15); u=.5-.5*np.cos(np.linspace(0,np.pi,n)); S=[]
    for R,s,c,cm,t_,x0,k in zip(r,np.radians(st),ch,cam,th,xm,sk):
        yt=t_*c*.5*(np.sqrt(np.clip(4*u*(1-u),0,1))**.9)*(1.05-.25*u); yc=cm*c*4*u*(1-u); up=np.c_[(u-.5)*c,yc+yt]; lo=np.c_[(u-.5)*c,yc-yt][::-1][1:-1]; L=np.vstack([up,lo]); a=x0+L[:,0]*np.cos(s)+L[:,1]*np.sin(s)*1.; tg=-(L[:,0]*np.sin(s))+L[:,1]*np.cos(s)+k      # tg: along rotation (+X axis: top moves to -Y)
        ph=-tg/R; S.append(np.c_[a,R*np.sin(ph),R*np.cos(ph)])
    return sweep(np.array(S),None,smooth=50)
def vane(r0,r1,xc,ch0,ch1,ang0,ang1,tk,cm,lean=0.,n=6,m=8):
    S=[]; u=.5-.5*np.cos(np.linspace(0,np.pi,m))
    for f in np.linspace(0,1,n):
        R=r0+(r1-r0)*f; c=ch0+(ch1-ch0)*f; s=np.radians(ang0+(ang1-ang0)*f); yt=tk*c*.5*np.sqrt(np.clip(4*u*(1-u),0,1)); yc=cm*c*4*u*(1-u); L=np.vstack([np.c_[(u-.5)*c,yc+yt],np.c_[(u-.5)*c,yc-yt][::-1][1:-1]]); a=xc+lean*f+L[:,0]*np.cos(s)-L[:,1]*np.sin(s); tg=L[:,0]*np.sin(s)+L[:,1]*np.cos(s); ph=tg/R; S.append(np.c_[a,R*np.sin(ph),R*np.cos(ph)])
    return sweep(np.array(S),None,smooth=50,caps=False)
def copies(m,n,off=0.): return join([m.xf(rot((1,0,0),off+360*i/n)) for i in range(n)])
def up(m): return m.xf(np.eye(3),(0,0,EZ))
def pylon(side):
    """fairing: sections along x; lateral coordinate positive outboard"""
    X=np.r_[np.linspace(23.40,24.6,nq(16)),np.linspace(24.6,27.95,nq(20))[1:],np.linspace(27.95,28.32,nq(10))[1:],np.linspace(28.32,30.7,nq(18))[1:],np.linspace(30.7,34.35,nq(26))[1:]]
    ztop=PchipInterpolator([23.40,23.8,24.25,24.97,26.3,27.67,28.2],[-.745,-.62,-.515,-.415,-.375,-.350,-.322]); hw=PchipInterpolator([23.40,23.6,24.0,24.6,25.5,27.0,28.3,30.0,31.0,32.0,33.0,34.0,34.35],[.03,.13,.235,.32,.372,.385,.375,.345,.31,.245,.15,.045,.012])
    zb=PchipInterpolator([28.18,28.6,29.12,29.7,30.56,31.4,32.3,33.0,33.7,34.35],[-1.93,-2.09,-2.20,-2.15,-2.02,-1.53,-1.02,-.86,-.72,-.55]); n=nq(20); S=[]
    for x in X:
        h=float(hw(x)); q=np.sqrt(np.clip((x-21.91)/6.19,0,1)); cow=EZ+float(_bl(_O,q,0.))-.16 if x<28.05 else -1.36
        f=np.clip((x-27.97)/.26,0,1); f=f*f*(3-2*f); b=cow+(float(zb(max(x,28.18)))-cow)*f; g=np.clip((x-28.02)/.35,0,1); zw=float(W.L.zq(EY,min(max(x,28.25),35.),0.)); t=float(ztop(min(x,28.2)))
        if x>28.02: t=t+(max(zw+.09,b+.04)-t)*g
        rt=min(h*.95,(t-b)*.6)*(1-g)+.02*g; rb=min(.10,h*.6,(t-b)*.3); a=np.linspace(0,np.pi/2,n)
        flare=.10*g*np.clip((34.0-x)/2,0,1)*np.clip(h/.3,0,1)
        R=[(0,b)]+[(h-rb+rb*np.sin(p),b+rb-rb*np.cos(p)) for p in np.linspace(0,np.pi/2,6)]; z0=b+rb; z1=t-rt; ff=np.linspace(0,1,8)[1:-1]; R+=[(h+flare*max(0,(v-.55)/.45)**2,z0+(z1-z0)*v) for v in ff]; R+=[(h-rt+rt*np.cos(p)+flare,z1+rt*np.sin(p)) for p in a]; R+=[(0,t)]; R=np.array(R)
        L=np.vstack([R,(R*[-1,1])[::-1][1:-1]]); S.append(np.c_[np.full(len(L),x),EY+L[:,0],L[:,1]])
    m=sweep(np.array(S),None,smooth=40); c=m.P
    # split materials: heat-shield underside in titanium
    return m
def build(sc):
    AN=[]; n=nq(144); base={}
    def add(node,mat,m,par=None): base.setdefault((node,par),[]).append((mat,m))
    lq=np.sqrt(np.linspace(0,.056,nq(13))**1.); lq=np.linspace(0,QL,nq(12)); add('Nacelle','metal_le',ring(outer,lq,n)); li=np.sqrt(.40/1.83); add('Nacelle','metal_le',ring(inlet,np.linspace(0,li,nq(12)),n,-1)); add('Nacelle','acoustic_liner',ring(inlet,np.linspace(li,1,nq(12)),n,-1,uvfn=lambda P:nuv(P)*[16,1]*[1,64]))
    add('Nacelle','paint_nacelle',ring(outer,np.linspace(QL,QI,nq(12)),n)); add('Nacelle','paint_nacelle',ring(outer,np.linspace(QI,QT,nq(16)),n))
    # fan case, abradable, OGVs, frame
    add('Nacelle','fan_case',rev([(XF,1.505),(24.05,1.506),(24.06,1.500),(24.50,1.500),(24.51,1.507),(25.05,1.52),(25.62,1.535)][::-1],n)); add('Nacelle','metal_dark',copies(up_none(vane(.86,1.54,25.28,.26,.30,16,8,.09,.05,lean=.10)),44).xf(np.eye(3),(0,0,EZ)))
    add('Nacelle','fan_case',rev([(24.52,.62),(24.62,.70),(24.95,.80),(25.35,.80)],nq(72))); add('Nacelle','exhaust_dark',rev([(24.50,0),(24.50,.60),(24.52,.62)],nq(48)).fix())
    # thrust-reverser fixed structure: torque box ring, cascades, duct inner wall
    ro=float(_O['s'](QT)); xa=float(_xs(XH,np.pi/2)+QT**2*(_xs(XT,np.pi/2)-_xs(XH,np.pi/2)))
    def aft(q,th): r=_bl(_O,QT,th); x=_xs(XH,th)+QT**2*(_xs(XT,th)-_xs(XH,th)); return pol(x,r-.004+(1.56-r)*q,th)
    tb=ring(aft,np.linspace(0,1,3),n,1,uvfn=None); tb=tb if tb.N[:,0].mean()>0 else tb.flip(); add('Nacelle','primer_bay',tb)
    cas=[]
    for i in range(11): x0=25.76+.058*i; cas.append(rev([(x0,1.605),(x0+.010,1.645),(x0+.040,1.668),(x0+.045,1.668),(x0+.016,1.641),(x0+.007,1.605),(x0,1.605)],nq(96),a0=14,a1=172)); cas.append(rev([(x0,1.605),(x0+.010,1.645),(x0+.040,1.668),(x0+.045,1.668),(x0+.016,1.641),(x0+.007,1.605),(x0,1.605)],nq(96),a0=188,a1=346))
    bar=bbox((26.08,0,1.638),(.68,.022,.066),bev=.003)
    for a in np.r_[np.linspace(14,172,12),np.linspace(188,346,12)]: cas.append(bar.xf(rot((1,0,0),-a)).xf(np.eye(3),(0,0,EZ)))
    add('Nacelle','cascade',join(cas)); add('Nacelle','primer_bay',rev([(26.395,1.60),(26.395,1.668),(26.405,1.668),(26.405,1.60)],nq(96)))
    # core cowl, bifurcations, core nozzle, plug
    xi=np.linspace(25.35,28.62,nq(34)); add('Nacelle','core_cowl',rev(np.c_[xi,IFS(xi)],nq(120))); add('Nacelle','titanium_nozzle',rev([(28.62,.835),(28.622,.826),(28.40,.835),(28.0,.86),(27.7,.86)],nq(96),crease=40)); pl=np.array([(27.7,.50),(28.1,.565),(28.4,.575),(28.62,.555),(28.9,.475),(29.3,.335),(29.7,.195),(30.0,.090),(30.06,.055),(30.065,0)]); add('Nacelle','titanium_plug',rev(np.vstack([spline2(pl[:8],nq(30)),pl[8:]]),nq(72)))
    add('Nacelle','exhaust_dark',rev([(27.70,.88),(27.70,.0)],nq(48))); add('Nacelle','titanium_plug',copies(vane(.52,.86,27.95,.22,.24,10,10,.10,.04),14).xf(np.eye(3),(0,0,EZ)))
    def bif(z0,z1,w,x0,x1,nose): 
        o=[]; t=np.linspace(-np.pi/2,np.pi/2,10); o=[(x0+nose*(1-np.cos(a)),w*np.sin(a)) for a in t]+[(x1,w*.92),(x1+.03,0),(x1,-w*.92)]; return prism(o,z0,z1,o=(0,0,0),ex=(1,0,0),ey=(0,1,0),smooth=40)
    add('Nacelle','core_cowl',bif(-2.0,-1.05,.31,25.75,28.12,.5)); add('Nacelle','core_cowl',bif(-4.165,-3.6,.10,25.75,27.70,.3))
    # translating sleeve
    add('TRSleeve','paint_nacelle',ring(outer,np.linspace(QT+.0012,1,nq(26)),n),'Nacelle')
    def rout(x,th): return _bl(_O,np.sqrt(np.clip((x-_xs(XH,th))/(_xs(XT,th)-_xs(XH,th)),0,1)),th)
    def dct(q,th):
        xt=_xs(XT,th); x=26.42+(xt-26.42)*q; f=(x-26.42)/(xt-26.42); lim=rout(x,th)-(.085*(1-f)**.8+.010); r=DUCT(np.clip(x,25.6,28.1)); h=np.clip(.5+.5*(r-lim)/.05,0,1); return pol(x,r*(1-h)+lim*h-.05*h*(1-h)*(1-f),th)
    d=ring(dct,np.linspace(0,1,nq(20)),n,-1); add('TRSleeve','core_cowl',d,'Nacelle'); te=ring(lambda q,th: pol(_xs(XT,th),_bl(_O,1.,th)-.010*q,th),np.linspace(0,1,2),n,1); te=te if te.N[:,0].mean()>0 else te.flip(); add('TRSleeve','metal_bare',te,'Nacelle')
    rb=lambda th: np.minimum(1.80,rout(26.41,th)-.035)
    def fr(q,th): q0=QT+.0012; x=_xs(XH,th)+q0**2*(_xs(XT,th)-_xs(XH,th)); r=_bl(_O,q0,th); k=np.clip(q*3,0,1); m_=np.clip(q*3-1,0,2)/2; xx=x+.03*k+(26.40-x-.03)*m_; return pol(xx,r-.05*k-(r-.05-rb(th))*m_,th)
    f_=ring(fr,np.linspace(0,1,10),n,-1,uvfn=None); add('TRSleeve','primer_bay',f_,'Nacelle')
    fw=ring(lambda q,th: pol(26.41+0*q,rb(th)+(np.minimum(DUCT(26.42),rout(26.42,th)-.095)-rb(th))*q,th),np.linspace(0,1,2),n,1,uvfn=None); fw=fw if fw.N[:,0].mean()<0 else fw.flip(); add('TRSleeve','primer_bay',fw,'Nacelle')
    dw=rev([(25.62,1.535),(25.9,1.575),(26.4,1.603)][::-1],n); add('TRBlockersStowed','core_cowl',dw,'Nacelle'); add('TRBlockers','core_cowl',join([rev([(26.45,1.60),(26.05,1.10)],8,a0=a+1,a1=a+27) for a in np.arange(14,340,28.) if not 168<a+14<192]),'Nacelle'); bk=base[('TRBlockers','Nacelle')][0][1]; add('TRBlockers','core_cowl',bk.flip(),'Nacelle')
    # chine, latches, drain mast, vents
    def chine(sgn):
        th=np.radians(52)*sgn; x0,x1=23.0,24.30; r0=lambda x: float(_bl(_O,np.sqrt((x-_xs(XH,th))/(_xs(XT,th)-_xs(XH,th))),th)); xs=np.linspace(x0,x1,14); h=np.interp(xs,[x0,x0+.75,x1-.10,x1],[0,.27,.34,.20]); w=.012; S=[]
        e=np.array([0,np.sin(th),np.cos(th)]); t=np.array([0,np.cos(th),-np.sin(th)]); o=np.array([0,0,EZ])
        for x,hh in zip(xs,h): r=r0(x)-.03; S.append(np.array([o+[x,0,0]+e*(r)-t*(w+.012),o+[x,0,0]+e*(r+.05)-t*w,o+[x,0,0]+e*(r+.03+hh)-t*.003,o+[x,0,0]+e*(r+.03+hh)+t*.003,o+[x,0,0]+e*(r+.05)+t*w,o+[x,0,0]+e*r+t*(w+.012)]))
        return sweep(np.array(S),None,smooth=20)
    fan=copies(fan_blade(),NB).xf(np.eye(3),(0,0,EZ)); hub=rev([(24.02,.455),(24.45,.60),(24.49,.60)],nq(72)); sp=np.r_[np.linspace(0,.12,8),np.linspace(.12,1.02,nq(14))[1:]]; rp=lambda d: np.where(d<.12,np.sqrt(np.clip(d*(.24-d*.5),0,None))*.36,0)
    k=np.linspace(0,1,nq(26)); prf=np.c_[23.00+1.02*k**1.25,.455*(1-(1-k)**1.32)]; prf[:,1]=.455*np.clip(k,0,1)**.80; spn=rev(prf,nq(72),crease=60)
    def suv(m,off): r=np.hypot(m.P[:,1],m.P[:,2]-EZ)/.46*.48; a=np.arctan2(m.P[:,1],m.P[:,2]-EZ); m=m.copy(); m.UV=np.c_[(.5+r*np.sin(a))*.5+off,.5-r*np.cos(a)]; return m
    pn=pylon(1); dm=beam((30.95,EY,-1.72),(31.05,EY,-2.08),.05,.16,up=(1,0,0),bev=.01)
    for e,(sd,l) in enumerate(((-1,'L'),(1,'R')),1):
        T=(0,sd*EY,0); fl=lambda P,sd=sd: np.c_[np.full(len(P),SPAN_W),np.full(len(P),float(sd))]; W_='Wing'+l
        for (nd,par),ms in base.items():
            for mat,m in ms: sc.add(nd+str(e),mat,m.xf(np.eye(3),T),fl,parent=(par+str(e)) if par else W_)
        sc.add(f'Nacelle{e}','paint_grey',chine(-sd).xf(np.eye(3),T),fl)
        sc.add(f'Fan{e}','fan_blade',fan.xf(np.eye(3),T),fl,parent=f'Nacelle{e}'); sc.add(f'Spinner{e}','metal_dark',hub.xf(np.eye(3),T),fl,parent=f'Nacelle{e}'); sc.add(f'Spinner{e}','spinner',suv(spn,0.).xf(np.eye(3),T),fl); sc.add(f'SpinnerBlur{e}','metal_dark',hub.xf(np.eye(3),T),fl,parent=f'Nacelle{e}'); sc.add(f'SpinnerBlur{e}','spinner',suv(spn,.5).xf(np.eye(3),T),fl)
        # motion-blurred fan: two shallow cones textured with radial streaks
        bl=[]
        for x0,x1 in ((24.02,24.13),(24.20,24.24)): c=rev([(x0,.455),(x1,1.495)],nq(96)); r=np.hypot(c.P[:,1],c.P[:,2]-EZ)/1.5*.49; a=np.arctan2(c.P[:,1],c.P[:,2]-EZ); c.UV=np.c_[.5+r*np.sin(a),.5-r*np.cos(a)]; c=c if c.N[:,0].mean()<0 else c.flip(); bl.append(c)
        sc.add(f'FanBlur{e}','fan_blur',join(bl).xf(np.eye(3),T),fl,parent=f'Nacelle{e}')
        q=pn if sd>0 else pn.mirror(); sc.add(f'Pylon{l}','paint_pylon',q,fl,parent=W_); sc.add(f'Pylon{l}','titanium_nozzle',dm if sd>0 else dm.mirror(),fl)
        pv=[0.,sd*EY,EZ]; P=f'eng/{e}/'
        for nd in ('Fan','Spinner','SpinnerBlur'): AN.append(dict(node=nd+str(e),type='spin',axis=[1,0,0],pivot=pv,prop=P+'fan-angle-deg',factor=1.))
        AN.append(dict(node=f'Fan{e}',type='visible',prop=P+'n1',min=-1,max=32)); AN.append(dict(node=f'Spinner{e}',type='visible',prop=P+'n1',min=-1,max=32)); AN.append(dict(node=f'FanBlur{e}',type='visible',prop=P+'n1',min=32,max=1e9)); AN.append(dict(node=f'SpinnerBlur{e}',type='visible',prop=P+'n1',min=32,max=1e9))
        AN.append(dict(node=f'TRSleeve{e}',type='translate',axis=[1,0,0],prop=P+'rev-pos',factor=.62)); AN.append(dict(node=f'TRBlockers{e}',type='visible',prop=P+'rev-pos',min=.4,max=2.)); AN.append(dict(node=f'TRBlockersStowed{e}',type='visible',prop=P+'rev-pos',min=-1.,max=.4))
    return AN
def up_none(m): return m
def spline2(p,n): d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; return np.c_[CubicSpline(d,p[:,0])(np.linspace(0,d[-1],n)),PchipInterpolator(d,p[:,1])(np.linspace(0,d[-1],n))]
