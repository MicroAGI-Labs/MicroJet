"""A350-900 wing: planform from AC sheets 2-2-0 / 8-0-0, gull TE + thickness from the rear views of 2-3-0, winglet spine from front/side views."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline, interp1d
from geom import *; from lift import *; import fuselage as fus, variant as V
from fuselage import pspline
Y0=2.30
_yl=np.r_[Y0,2.7,3.05,3.2,3.4,3.7,4,4.4,4.6,5,6,7,7.86,8.5,9,9.5,9.9,10.3,10.6,11.8,12.75,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,28.5,29,29.4,29.8,30.2,30.6,31]
_xl=np.r_[20.6,21.45,22.02,22.30,22.56,22.93,23.21,23.51,23.66,23.97,24.73,25.49,26.15,26.63,27.01,27.39,27.70,28.01,28.23,29.07,29.73,30.61,31.3,32.0,32.70,33.40,34.11,34.80,35.49,36.19,36.89,37.59,38.29,38.99,39.69,40.40,40.75,41.09,41.36,41.65,41.96,42.29,42.64]
_yt=np.r_[Y0,3.05,4,5,6,7,8,9,9.5,10.3,11,11.8,12.75,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,29.4,29.8,30.2,30.6,31]
_xt=np.r_[35.81,35.82,35.84,35.865,35.89,35.93,35.955,36.0,36.06,36.2,36.37,36.61,36.92,37.41,37.79,38.18,38.57,38.98,39.38,39.77,40.18,40.59,41.01,41.43,41.86,42.27,42.70,43.12,43.54,43.70,43.88,44.07,44.26,44.47]
_xt=_xt+V.TEX*np.interp(_yt,[2.6,3.4,29.0,29.6],[0,1,1,0])
_zt=lambda y: np.interp(y,_yz[:,0],_yz[:,1])
_yz=np.array([(Y0,-2.02),(3.05,-1.84),(3.5,-1.715),(4,-1.584),(5,-1.324),(6,-1.083),(7,-.86),(8,-.645),(9,-.46),(10,-.30),(11,-.155),(12,-.03),(13,.077),(14,.179),(15,.271),(16,.364),(17.5,.50),(18,.55),(19,.642),(20,.735),(21,.832),(22,.921),(23,1.007),(24,1.092),(25,1.177),(26,1.260),(27,1.345),(28,1.428),(29,1.51)])
# winglet spine beyond y=29: (y,z,xle,xte)
_wt=np.array([(29.0,1.510,41.09,43.54),(29.4,1.546,41.36,43.70),(29.8,1.590,41.65,43.88),(30.2,1.648,41.96,44.07),(30.6,1.739,42.29,44.26),(31.0,1.887,42.64,44.47),(31.3,2.073,42.94,44.68),(31.6,2.345,43.33,44.96),(31.8,2.600,43.68,45.20),(32.0,2.965,44.22,45.55),(32.12,3.290,44.80,45.87),(32.20,3.600,45.36,46.19),(32.255,3.870,45.90,46.55)])
_ds=np.r_[0,np.cumsum(np.hypot(np.diff(_wt[:,0]),np.diff(_wt[:,1])))]; SE=29+_ds[-1]; _sw=29+_ds
_k=lambda a:np.asarray(a,float)
_ks=_k([Y0,3.1,3.8,5,8,10,11,12.5,16,21,26,29,30.2,31.0,31.8,32.6,33.4,SE])
_le=pspline(np.r_[_yl[_yl<29],_sw],np.r_[_xl[_yl<29],_wt[:,2]],_ks,2e-4); _te=pspline(np.r_[_yt[_yt<29],_sw],np.r_[_xt[_yt<29],_wt[:,3]],_k([Y0,5,8,9.5,11,12.5,15,20,26,29,30.2,31.0,31.8,32.6,33.4,SE]),2e-4)
_wy=_wt[:,0]+.105*(lambda t:t*t*(3-2*t))(np.clip((_wt[:,0]-29)/2.6,0,1))   # drawing trace -> published span 64.75 m; the arc parameter (chords, textures) is unchanged
_ys=pspline(np.r_[np.arange(20,29.),_sw],np.r_[np.arange(20,29.),_wy],_k([20,26,29,30,31,32,33,SE]),1e-4); _zs=pspline(np.r_[_yz[_yz[:,0]<29,0],_sw],np.r_[_yz[_yz[:,0]<29,1],_wt[:,1]],_k([Y0,4,6,8,10,12,15,20,26,29,30,31,32,33,SE]),2e-4)
_cl=lambda s:np.clip(s,Y0,SE-1e-9)
le=lambda s:_le(_cl(s)); te=lambda s:_te(_cl(s)); zte=lambda s:_zs(_cl(s))
_inc=PchipInterpolator([Y0,3.05,4,5,7,9,12,15,20,25,29,SE],[1.45,1.4,.85,.35,-.45,-1.3,-1.55,-1.05,-.65,-.45,-.3,0.])
zle=lambda s: zte(s)+(te(s)-le(s))*np.sin(np.radians(_inc(_cl(s))))
_tc=PchipInterpolator([Y0,3.5,4,5,6,7,8,9,10,12,14,16,20,24,29,31,32.5,SE-.12,SE-.03,SE],[.150,.147,.143,.135,.129,.1245,.121,.1175,.114,.1035,.0965,.0925,.094,.096,.096,.094,.088,.080,.060,.006]); tc=lambda s:_tc(_cl(s))
_cm=PchipInterpolator([Y0,4,8,12,20,29,31,SE],[.006,.008,.012,.0135,.014,.012,.006,.003]); cam=lambda s:_cm(_cl(s))
def yz(s):
    s=np.asarray(s,float); y=np.where(s<20,s,_ys(np.clip(s,20,SE-1e-9))); z=zte(s); dy=np.where(s<20,1.,_ys.derivative()(np.clip(s,20,SE-1e-9))); dz=_zs.derivative()(_cl(s)); b=np.clip((s-28.4)/1.8,0,1); b=b*b*(3-2*b); g=np.arctan2(dz,dy)*b; return y,z,-np.sin(g),np.cos(g)
RF=(.40,.20)                                                                # root fillet radii upper / lower
def _rf(x,xc,up): f=1. if up else np.clip((x-23.6)/3.4,.02,1.)**1.5; return RF[0 if up else 1]*np.minimum(1,np.sqrt(xc/.05))*np.clip((34.6-x)/2.2,.12,1.)*f
def fillet(y,x,xc,zu,zl):
    """blend the wing into the fuselage side with a circular root fillet"""
    if not np.any(y<3.75): return zu,zl
    y,x,xc,zu,zl=(np.array(np.broadcast_to(v,np.broadcast_shapes(np.shape(y),np.shape(x),np.shape(zu))),float) for v in (y,x,xc,zu,zl)); m=y<3.75
    for z,sg in ((zu,1),(zl,-1)):
        r=_rf(x[m],xc[m],sg>0); ys_=fus.y_side(x[m],np.clip(z[m]+sg*r,-3.05,2.5)); d=np.clip((y[m]-ys_+.03)/np.maximum(r,1e-6),0,1); z[m]=z[m]+sg*r*(1-np.sqrt(np.clip(1-(1-d)**2,0,1)))
    return zu,zl
L=Lift(le,te,zle,zte,tc,cam,Y0,SE,yz=yz,fillet=fillet)
def _root_table():
    """station where the (filleted) wing surface meets the body side, as a function of t"""
    t=np.linspace(-1,1,601); y=np.full(t.shape,2.9); L0=Lift(le,te,zle,zte,tc,cam,Y0,SE)
    for _ in range(80): x=le(y)+(te(y)-le(y))*t*t; up=t>=0; z=L0.zq(y,x,up*1.); r=np.where(up,_rf(x,t*t,True),-_rf(x,t*t,False)); y=.5*y+.5*np.clip(fus.y_side(x,np.clip(z+r,-3.05,2.5))-.03,1.2,3.2)
    from scipy.ndimage import gaussian_filter1d
    return t,gaussian_filter1d(y,4,mode='nearest')-.004
_rt,_ry=_root_table(); L.root=(4.0,lambda t: np.interp(t,_rt,_ry))
def flexw(y): e=np.clip((np.abs(y)-3.0)/(32.3-3.0),0,1); return e*e*(6-4*e+e*e)/3
def flex(side): return lambda P: np.c_[flexw(P[:,1]),np.full(len(P),float(side))]
def rigid(y,side): w=float(flexw(np.array([y]))[0]); return lambda P: np.c_[np.full(len(P),w),np.full(len(P),float(side))]
# ---- control-surface cut lines (absolute x as function of y), measured on the scaled plan
ln=lambda a: interp1d(*np.array(a,float).T,fill_value='extrapolate')
_slc=PchipInterpolator([4.4,5,6,7,7.86,8.5,9,9.5,10,10.9,12.75,14,16,18,20,22,24,26,28,29.3],[1.11,1.07,1.05,1.00,.97,.945,.92,.88,.85,.77,.755,.735,.71,.665,.62,.595,.565,.545,.505,.47]); x_su=lambda y: le(y)+_slc(y); x_sl=lambda y: le(y)+.36*_slc(y)
x_sp0=ln([(3,34.53),(4,34.41),(5.98,34.145),(8.16,34.18),(10.5,34.26),(10.8,34.40),(20.3,38.485)]); x_sp1=ln([(3,35.19),(3.75,34.945),(5.98,34.99),(8.16,35.06),(10.5,35.135),(20.3,39.30)])
def x_sp0(y): return np.where(np.asarray(y)<10.5,np.interp(y,[3,4,5.98,8.16,10.5],[34.53,34.41,34.145,34.18,34.26]),34.27+(np.asarray(y)-10.5)*.4300)
def x_sp1(y): return np.where(np.asarray(y)<10.5,np.interp(y,[3,3.75,5.98,8.16,10.5],[35.19,34.945,34.99,35.06,35.135]),35.145+(np.asarray(y)-10.5)*.4260)
def x_fl(y): return x_sp0(y)+.30*(x_sp1(y)-x_sp0(y))
def x_al(y): return 38.88+(np.asarray(y)-20.45)*.4640
FLAPS=[('Inbd',3.30,10.47),('Outbd',10.53,20.22)]; SPOIL=[(5.98,8.16),(8.16,10.50),(10.66,12.72),(12.72,14.67),(14.67,16.54),(16.54,18.40),(18.40,20.20)]; AIL=[('Inbd',20.45,24.385),('Outbd',24.40,29.07)]
SLATS=[(11.08,14.24),(14.24,17.32),(17.32,20.28),(20.28,23.16),(23.16,25.92),(25.92,29.18)]; DROOP=(4.53,9.90); FTF=[7.86,12.75,17.02]
THMAX=38.
def poly(pts): return Polygon(np.asarray(pts,float)).buffer(0)
def cutline(y0,k,xa,xb,up,n=7,xref=le):
    """points (s,t) along a cut from x=xa(y0) to xb(y0) (offset distances from the reference line)"""
    x=np.linspace(xa,xb,n); y=y0+k*(x-xref(y0)); return np.c_[y,L.t_of(x,y,up)]
def st(y,t): return np.c_[L.s_of(np.asarray(y,float),np.asarray(t,float)),t]
def le_hole(y0,y1,k0,k1,gap=.006):
    """(s,t) hole of a leading-edge device wrapping the nose"""
    def side(y,k):
        c=np.r_[(x_su(y)-le(y))*np.linspace(1,0,10)**2,(x_sl(y)-le(y))*np.linspace(0,1,8)[1:]**2]; up=np.r_[np.ones(10,bool),np.zeros(7,bool)]; yy=y+k*c; c=c*_slc(yy)/_slc(y); return np.c_[yy,np.where(up,1,-1)*np.sqrt(c/(te(yy)-le(yy)))]
    a=side(y0-gap,k0); b=side(y1+gap,k1); ya=np.linspace(a[0,0],b[0,0],60)[1:-1]; yb=np.linspace(b[-1,0],a[-1,0],60)[1:-1]
    r=np.vstack([a[::-1],np.c_[ya,L.t_of(x_su(ya),ya,True)],b,np.c_[yb,L.t_of(x_sl(yb),yb,False)]]); return poly(st(r[:,0],r[:,1]))
def te_hole(y0,y1,xf,up,gap=.006,n=60):
    y=np.linspace(y0-gap,y1+gap,n); t=L.t_of(xf(y),y,up); e=1.02 if up else -1.02; f=np.linspace(0,1,9)[1:]; r=np.vstack([np.c_[y,t],np.c_[np.full(8,y[-1]),t[-1]+(e-t[-1])*f],np.c_[np.full(8,y[0]),t[0]+(e-t[0])*f[::-1]]]); return poly(st(r[:,0],r[:,1]))
# ---- section loops
def nose_curve(y,off=0.,n=18):
    """fixed leading edge behind a slat: (x,q,dz) from the upper cut round to the lower cut; off = forward offset"""
    a=le(y); xu,xl=x_su(y),x_sl(y); w=xu-a; xn=a+.30*w-off; t=np.linspace(0,1,n); zq=lambda x,q: L.zq(y,x,q)
    P0=np.array([xu-off*.0,zq(xu,1)-.004+off*.3]); P3=np.array([xl,zq(xl,0)+.004-off*.3]); d0=np.array([zq(xu,1)-zq(xu-.02,1)])/.02; c1=P0+np.array([-(xu-xn)*.95,-(xu-xn)*.95*d0[0]*1.1]); c2=np.array([xn-(xl-xn)*.1,P3[1]+(P0[1]-P3[1])*.12]); B=bez([P0,c1,c2,P3],n)
    zu,zl=zq(B[:,0],1),zq(B[:,0],0); q=(B[:,1]-zl)/np.maximum(zu-zl,1e-4); return B[:,0],q,0.*q
def slat_runs():
    def out(y,n=30): u=np.linspace(np.sqrt((x_su(y)-le(y))),-np.sqrt((x_sl(y)-le(y))),n); return le(y)+u*u,(u>=0).astype(float),0.
    def back(y): x,q,d=nose_curve(y,.014); return x[::-1],q[::-1],0.
    def outu(y,n=18): u=np.linspace(np.sqrt(x_su(y)-le(y)),0,n); return le(y)+u*u,1.,0.
    def outl(y,n=12): u=np.linspace(0,np.sqrt(x_sl(y)-le(y)),n); return le(y)+u*u,0.,0.
    def tu(y): x,q,d=nose_curve(y,.014); return np.array([x_su(y),x[0]]),np.array([1.,q[0]]),0.
    def tl(y): x,q,d=nose_curve(y,.014); return np.array([x[-1],x_sl(y)]),np.array([q[-1],0.]),0.
    return [(outu,'paint_wing',1),(outl,'paint_wing',1),(lambda y:tuple(v[::-1] if np.ndim(v) else v for v in tl(y)),'wing_cove',0),(back,'wing_cove',0),(lambda y:tuple(v[::-1] if np.ndim(v) else v for v in tu(y)),'wing_cove',0)]
def sp_dz(y,x): f=(x-x_sp0(y))/(x_sp1(y)-x_sp0(y)); T=L.zq(y,x_sp0(y),1)-L.zq(y,x_sp0(y),0); return .009+(1-f)*np.minimum(.075,T*.30)
SP_TAB=[[-12,12],[0,0],[60,-60]]                                                # + = trailing edge up; negative = droop behind the extended flap
def spoiler_runs():
    def top(y): return np.linspace(x_sp0(y)+.006,x_sp1(y),9),1.,0.
    def bot(y): x=np.linspace(x_sp1(y),x_sp0(y)+.012,7); return x,1.,sp_dz(y,x)
    def tip(y): return np.full(2,x_sp1(y)),1.,np.array([0,.009])
    def fr(y): d=sp_dz(y,x_sp0(y)+.012); return np.array([x_sp0(y)+.012,x_sp0(y)-.004,x_sp0(y)+.006]),1.,np.array([d,d*.5,0.])
    return [(top,'paint_wing',1),(tip,'wing_cove',0),(bot,'wing_cove',0),(fr,'wing_cove',0)]
def flap_runs():
    def up(y): return np.linspace(x_sp1(y)+.004,te(y),16),1.,0.
    def tee(y): return np.full(3,te(y)),np.array([1,.5,0]),0.
    def lo(y): return np.linspace(te(y),x_fl(y)+.004,18),0.,0.
    def nose(y):
        x0,x1,xf=x_sp0(y),x_sp1(y),x_fl(y); w=x1-x0; xn=x0+.10*w; z=lambda x,q:L.zq(y,x,q); xa=xn+.42*w; A=np.array([xa,z(xa,1)-sp_dz(y,xa)-.012]); D=np.array([xf+.004,z(xf,0)]); zm=(A[1]+D[1])/2+.01; N=np.array([xn,zm])
        s1=bez([D,D+[-(xf-xn)*.55,-(xf-xn)*.55*(z(xf,0)-z(xf-.05,0))/.05*1.0],[xn,zm-(zm-D[1])*.62],N],9); s2=bez([N,[xn,zm+(A[1]-zm)*.62],A+[-(xa-xn)*.55,-(xa-xn)*.45*(z(xa,1)-z(xa-.05,1))/.05],A],9)[1:]; xx=np.linspace(xa,x1,6)[1:]; s3=np.c_[xx,z(xx,1)-sp_dz(y,xx)-.012+.006*np.linspace(0,1,6)[1:]]
        B=np.vstack([s1,s2,s3,[[x1+.004,z(x1+.004,1)]]]); zu,zl=z(B[:,0],1),z(B[:,0],0); q=(B[:,1]-zl)/np.maximum(zu-zl,1e-4); return B[:,0],q,0.*q
    return [(up,'paint_wing',1),(tee,'paint_wing',1),(lo,'paint_wing',1),(nose,'paint_grey',0)]
def rear_wall(y):
    """fixed structure behind the rear spar seen through the flap/spoiler gaps: from the upper cut to the lower shroud edge"""
    x0,xf=x_sp0(y),x_fl(y); zu=L.zq(y,x0,1); zl=L.zq(y,x0-.06,0); T=zu-zl; return np.array([x0,x0,x0-.045,x0-.075,x0-.075,x0-.05,x0,xf-.02,xf]),np.array([1,1,1,1,0,0,0,0,0.]),np.array([0,.012,.03,.09,-T*.22,-.028,-.016,-.012,0.])
def te_loop(y,lo=x_fl): return np.r_[np.linspace(x_sp0(y),te(y),12),np.linspace(te(y),lo(y),12)],np.r_[np.ones(12),np.zeros(12)],0.
def build(sc,side):
    s_='R' if side>0 else 'L'; fx=flex(1); put=lambda n,mats,par=None:[sc.add(n,k,(m if side>0 else m.mirror()),flex(side),parent=par) for k,m in mats.items()]
    W='Wing'+s_; hol=[]; AN=[]
    ck=-.45                                                                   # slat ends are cut normal to the swept leading edge
    hol.append(le_hole(*DROOP,0. if False else ck*.25,ck)); [hol.append(le_hole(a,b,ck if i else ck*.25,ck,gap=.004)) for i,(a,b) in enumerate(SLATS)]
    hol.append(te_hole(3.30,10.5,x_sp0,True)); hol.append(te_hole(10.5,20.22,x_sp0,True)); hol.append(te_hole(3.30,20.22,x_fl,False,n=120)); hol.append(te_hole(20.45,29.07,x_al,True)); hol.append(te_hole(20.45,29.07,x_al,False))
    # main-gear leg slot in the lower skin
    slot=gear_slot(); y=slot[:,1]; hol.append(poly(st(y,L.t_of(slot[:,0],y,False))))
    ss=np.unique(np.r_[Y0+(4-Y0)*np.linspace(0,1,nq(26))**1.7,np.linspace(4.0,29,nq(104)),np.linspace(29,SE-.2,nq(46)),SE-np.array([.2,.15,.11,.08,.055,.035,.02,.01,0])]); t=np.linspace(0,1,nq(46)); t=np.r_[-t[::-1],t[1:]]
    main=L.skin(ss,t,hol); main=main if main.N[np.argmax(main.P[:,2]-0*main.P[:,0])][2]>-9 else main
    put(W,{'paint_wing':main}); mats={}
    def merge(d): [mats.setdefault(k,[]).append(m) for k,m in d.items()]
    # tip closing strip
    e=L.W(np.full(41,SE-1e-6),np.linspace(-1,1,41)); mats.setdefault('paint_grey',[]).append((lambda m:m if m.N[0][2]>0 else m.flip())(cap_loop(e[:-1])))
    # fixed leading edges behind slats
    for i,(a,b) in enumerate([DROOP]+SLATS):
        ys=np.linspace(a-.006,b+.006,nq(14)); k0=ck*.25 if i<2 else ck; k=lambda f,k0=k0:k0+(ck-k0)*f; P=[];
        for y0,f in zip(ys,np.linspace(0,1,len(ys))): x,q,_=nose_curve(y0); x,yy=L.skewed(x,y0,k(f),le,_slc); P.append(L.pt(x,yy,q))
        m=grid(np.array(P)); m=m if m.N[:,0].mean()<0 else m.flip(); merge({'wing_cove':m})
        def lp(y): x,q,_=nose_curve(y); u=np.linspace(-np.sqrt(x_sl(y)-le(y)),np.sqrt(x_su(y)-le(y)),20); return np.r_[x,le(y)+u[1:-1]**2],np.r_[q,(u[1:-1]>=0)*1.],0.
        if i in (0,1): merge({'wing_cove':L.rib(lp,a-.006,k0,le,1,_slc)})
        if i in (0,6): merge({'wing_cove':L.rib(lp,b+.006,ck,le,-1,_slc)})
    # rear walls + ribs at the ends of the flap and aileron bays
    for a,b in ((3.294,10.5),(10.5,20.226)):
        P=np.array([L.pt(rear_wall(y)[0],y,*rear_wall(y)[1:]) for y in np.linspace(a,b,nq(40))]); m=sweep_open(P); merge({'wing_cove':m if m.N[:,0].mean()>0 else m.flip()})
    def tl(y): x,q,d=rear_wall(y); u=np.linspace(x_sp0(y),te(y),12); l=np.linspace(te(y),x_fl(y),12); return np.r_[u,l,x[::-1][1:-1]],np.r_[u*0+1,l*0,q[::-1][1:-1]],np.r_[u*0,l*0,d[::-1][1:-1]]
    merge({'wing_cove':L.rib(tl,3.294,0,x_sp0,1)}); merge({'wing_cove':L.rib(tl,20.226,0,x_sp0,-1)})
    runs,cove,_=hinge_control(L,x_al,None)
    P=np.array([L.pt(cove(y)[0],y,*cove(y)[1:]) for y in np.linspace(20.444,29.076,nq(40))]); m=grid(P); merge({'wing_cove':m if m.N[:,0].mean()>0 else m.flip()})
    def al(y): x,q,_=cove(y); u=np.linspace(x_al(y),te(y),12); return np.r_[u,u[::-1],x[::-1][1:-1]],np.r_[u*0+1,u*0,q[::-1][1:-1]],0.
    merge({'wing_cove':L.rib(al,20.444,0,x_al,1)}); merge({'wing_cove':L.rib(al,29.076,0,x_al,-1)})
    put(W,{k:join(v) for k,v in mats.items()})
    mir=lambda v:np.asarray(v,float)*[1,side,1]
    def anim(node,ty,ax,piv,prop,**k):
        """right-hand geometry -> for the mirrored side axis (axial vector) flips x,z"""
        ax=np.asarray(ax,float)*(1 if side>0 else np.array([-1,1,-1])); AN.append(dict(node=node,type=ty,axis=[round(float(v),6) for v in ax],pivot=[round(float(v),4) for v in mir(piv)],prop=prop,**k))
    lr='r' if side>0 else 'l'
    # slats & droop nose
    for i,(a,b) in enumerate([DROOP]+SLATS):
        n=('DroopNose' if i==0 else f'Slat{i}')+s_; k0=ck*.25 if i<2 else ck; d=L.loft(slat_runs(),np.linspace(a+.003,b-.003,nq(16)),skew=lambda f,k0=k0:k0+(ck-k0)*f,xref=le,scale=_slc); put(n,d,W)
        ya,yb=a+.1,b-.1; c=float(_slc((a+b)/2))
        if i==0: A=L.pt(x_sl(ya)+.10,ya,0.,-.05); B=L.pt(x_sl(yb)+.05,yb,0.,-.03); anim(n,'rotate',unit(B-A)*-1,A,'surf/droop-nose-deg',factor=1.)
        else: A=L.pt(le(ya)+.55*c,ya,0.,c*1.0); B=L.pt(le(yb)+.55*c,yb,0.,c*1.0); anim(n,'rotate',unit(B-A)*-1,A,'surf/slat-deg',factor=1.)
    # spoilers (+ fixed inboard panel)
    fixed=L.loft(spoiler_runs(),np.linspace(3.30,5.974,nq(10)),skew=None); put(W,fixed); put(W,L.loft(spoiler_runs(),np.linspace(10.506,10.654,3)))
    for i,(a,b) in enumerate(SPOIL):
        n=f'Spoiler{i+1}{s_}'; sk=(lambda f:0.) if i<2 else (lambda f,i=i:-.363*(1. if i>2 else f) if i<6 else -.363*(1-f)); d=L.loft(spoiler_runs(),np.linspace(a+.004,b-.004,nq(10)),skew=sk,xref=x_sp0); put(n,d,W)
        A=L.pt(x_sp0(a)+.012,a,1.,.035); B=L.pt(x_sp0(b)+.012,b,1.,.035); anim(n,'rotate',unit(B-A),A,f'surf/spoiler-{lr}{i+1}',table=SP_TAB if i>1 else [[-12,5.2],[0,0],[60,-60]])                # the inner flap rises further in its middle: less droop there keeps the panels clear
    spoiler_bay(sc,put,AN,s_,side,W)
    # flaps: drop-hinge kinematics -> pure rotation about a hinge line inside the track fairings
    HP=[((34.64,3.3,-2.334),(34.317,10.47,-1.299)),((34.526,10.53,-1.24),(38.656,20.22,.13))]              # inside the pods: 0.6-0.7 m below the wing, about half the flap chord
    for (nm,a,b),(A,B) in zip(FLAPS,HP):
        n='Flap'+nm+s_; d=L.loft(flap_runs(),np.linspace(a,b,nq(44)),capmat='paint_grey'); put(n,d,W); A,B=np.array(A),np.array(B); anim(n,'rotate',unit(B-A),A,'surf/flap-deg',factor=1.)
    # ailerons
    for nm,a,b in AIL:
        n='Aileron'+nm+s_; d=L.loft(runs,np.linspace(a,b,nq(26)),capmat='paint_grey'); put(n,d,W); A,u=hinge_axis(L,x_al,a,b); anim(n,'rotate',u,A,f"surf/aileron-{lr}-{'in' if nm=='Inbd' else 'out'}",factor=1.)
    # flap-track fairings
    for i,yf in enumerate(FTF):
        A,B=(np.array(v) for v in HP[0 if i==0 else 1]); k=(yf-A[1])/(B[1]-A[1]); fx_,mv=track_fairing(i,(A[0]+(B[0]-A[0])*k,A[2]+(B[2]-A[2])*k)); n=f'FlapTrack{i+1}{s_}'
        put(W,fx_); put(n,mv,W); anim(n,'rotate',unit(B-A),A,'surf/flap-deg',factor=1.)
    return AN
def spoiler_bay(sc,put,AN,s_,side,W):
    """what is seen under a raised spoiler: hinge brackets, hydraulic actuators that really follow the panel, stiffeners on the rear spar, flap drive shaft, pipes and harness.
    Everything stays ahead of the nose of the retracted flap."""
    import geom
    if geom.Q<1:                                                              # too small to see from far away: the reduced models only need the node names
        for i in range(len(SPOIL)):
            for c in ('ab' if i<2 else 'a'): sc.node(f'SpAct{i+1}{c}{s_}',W); sc.node(f'SpAct{i+1}{c}{s_}Rod',f'SpAct{i+1}{c}{s_}')
        return
    fixed={}; add=lambda k,m: fixed.setdefault(k,[]).append(m); lr='r' if side>0 else 'l'
    wall=lambda y: float(x_sp0(y))-.072
    def pl(y,h,dx=0.):                                                       # point in front of the rear wall, h = 0 lower skin .. 1 upper skin
        x=float(x_sp0(y)); a,b=float(L.zq(y,x-.06,0.)),float(L.zq(y,x,1.)); return np.array([wall(y)+dx,y,a+(b-a)*h])
    for i,(a,b) in enumerate(SPOIL):
        n=f'Spoiler{i+1}{s_}'; A=L.pt(x_sp0(a)+.012,a,1.,.035); B=L.pt(x_sp0(b)+.012,b,1.,.035); u=unit(B-A); e1=unit(np.array([1.,0,0])-u*u[0]); e2=np.cross(e1,u); e2=e2 if e2[2]>0 else -e2; tab=SP_TAB if i>1 else [[-12,5.2],[0,0],[60,-60]]; mv={}
        hy=lambda f: A+(B-A)*f
        for f in (.16,.84) if i else (.14,.5,.86):                            # hinges: fixed plate on the spar with a lug round the pin, fork on the panel
            H=hy(f); w0=wall(H[1])-H[0]
            add('steel',prism([(w0,-.17),(w0,.005),(-.03,.018),(.012,.022),(.030,.004),(.026,-.022),(-.01,-.05)],-.011,.011,o=H,ex=e1,ey=e2,ez=u,bev=.002)); add('steel',cyl(H-u*.034,H+u*.034,.011,n=nq(12)))
            for k in (-1,1): mv.setdefault('steel',[]).append(prism([(-.018,.012),(.014,.016),(.20,-.030),(.20,-.066),(.05,-.066),(-.012,-.022)],-.006,.006,o=H+u*.022*k,ex=e1,ey=e2,ez=u,bev=.0015))
        for f in ((.33,.67) if i in (0,1) else (.5,)):                        # actuator: cylinder on the spar, rod on the panel
            H=hy(f); y=H[1]; T=float(L.zq(y,x_sp0(y),1.)-L.zq(y,x_sp0(y)-.06,0.)); q0=np.array([.155,-.085]); b0=np.array([wall(y)-H[0]+.055,-min(.62*T,.50)]); d=q0-b0; l0=np.hypot(*d); W3=lambda c: H+e1*c[0]+e2*c[1]; P0,P1=W3(b0),W3(q0); D=unit(P1-P0)
            ps=[-12,-6,0,5,10,15,20,25,30,35,40,45,50,55,60]; R_=[]; S_=[]
            for v in ps:
                an=np.radians(np.interp(v,[t[0] for t in tab],[t[1] for t in tab])); Q=H+rot(u,np.degrees(an))@(P1-H); r=Q-P0; l=np.linalg.norm(r); c=np.dot(np.cross(D,r/l),u); R_.append([v,round(float(np.degrees(np.arcsin(np.clip(c,-1,1)))),3)]); S_.append([v,round(float(l-l0),4)])
            k=f'SpAct{i+1}{chr(97+(f>.5) if i<2 else 97)}{s_}'; rb=.036; lb=l0*.62
            body=[cyl(P0+D*.035,P0+D*lb,rb,n=nq(18)),cyl(P0+D*(lb-.02),P0+D*(lb+.012),rb*1.18,n=nq(18)),cyl(P0+D*.02,P0+D*.05,rb*1.12,n=nq(18)),lug(P0,u,.030,.034,n=nq(16)),beam(P0+D*.06+e1*.045,P0+D*(lb-.04)+e1*.045,.03,.026,up=e1)]
            put(k,{'primer_bay':join(body[:1]),'steel':join(body[1:4]),'titanium_nozzle':body[4]},W)
            put(k+'Rod',{'chrome_oleo':cyl(P0+D*(lb-.12),P1-D*.02,.017,n=nq(14)),'steel':lug(P1,u,.026,.030,n=nq(14))},k)
            ax=u*(1 if side>0 else np.array([-1,1,-1])); m=np.array([1,side,1]); AN.append(dict(node=k,type='rotate',axis=[round(float(v),6) for v in ax],pivot=[round(float(v),4) for v in P0*m],prop=f'surf/spoiler-{lr}{i+1}',table=R_)); AN.append(dict(node=k+'Rod',type='translate',axis=[round(float(v),6) for v in D*m],prop=f'surf/spoiler-{lr}{i+1}',table=S_))
            for g in (-1,1): add('steel',prism([(-.055,-.045),(-.055,.05),(-.01,.032),(.022,.022),(.026,-.018),(-.01,-.032)],-.006,.006,o=P0+u*.024*g,ex=e1,ey=e2,ez=u))
            add('hose_black',hose([pl(y+.14,.30,.02),pl(y+.11,.22,.05),P0+D*.09+u*.05+e1*.0],.009,nq(14),nq(7)))
            mv.setdefault('steel',[]).extend(prism([(q0[0]-.03,q0[1]+.055),(q0[0]+.035,q0[1]+.05),(q0[0]+.02,q0[1]-.018),(q0[0]-.015,q0[1]-.018)],-.005,.005,o=H+u*.021*g,ex=e1,ey=e2,ez=u) for g in (-1,1))
        put(n,{k:join(v) for k,v in mv.items()},W)
    for a,b in ((3.42,10.40),(10.66,20.12)):
        ys=np.arange(a+.12,b,.46)
        for j,y in enumerate(ys):                                             # stiffeners with a flange
            q=[pl(y,h) for h in (.04,.93)]; add('primer_bay',beam(q[0],q[1],.007,.085,up=(1,0,0))); add('primer_bay',beam(q[0]+[.04,0,0],q[1]+[.028,0,0],.036,.005,up=(1,0,0)))
            if j%3==1: add('steel',cyl(pl(y-.02,.15,.05),pl(y+.02,.15,.05),.034,n=nq(14))); add('steel',beam(pl(y,.03,.05),pl(y,.15,.05),.03,.02,up=(1,0,0)))
        yy=np.linspace(a,b,nq(40)); add('titanium_nozzle',tube(np.array([pl(y,.15,.05) for y in yy]),.021,nq(12)))
        for h,dx,r,m in ((.30,.022,.0095,'steel'),(.36,.022,.0095,'steel'),(.44,.020,.0065,'titanium_nozzle'),(.70,.024,.015,'hose_black'),(.77,.020,.009,'hose_black')): add(m,tube(np.array([pl(y,h+.006*np.sin(5*y+9*h),dx) for y in yy]),r,nq(8)))
        for y in np.arange(a+.3,b,.46): add('steel',beam(pl(y,.27,.024),pl(y,.39,.024),.024,.026,up=(1,0,0))); add('rubber_seal',beam(pl(y,.675,.028),pl(y,.795,.022),.020,.030,up=(1,0,0)))
    put(W,{k:join(v) for k,v in fixed.items()})
def sweep_open(P):
    """open swept strip with hard edges where the profile kinks"""
    return sweep(P,None,smooth=35,caps=False,closed=False)
def gear_slot(): return rounded_poly([(32.15,1.6),(34.12,1.6),(34.12,5.05),(33.904,5.95),(32.744,5.95),(32.15,5.05)],[.0,.0,.03,.03,.03,.03],n=3,ne=16)
FT=[(32.05,36.97,-1.86,-1.20,.66,.52),(33.45,37.88,-1.02,-.41,.66,.50),(35.15,39.58,-.42,.17,.60,.46)]        # x0,x1,z bottom,z tail,width (sheets 2-2-0 of the airport manual), radius of the joint round the hinge
def track_fairing(i,H):
    """flap-track fairing: fixed nose under the wing and a tail that swings with the flap. The joint is a cylinder round the flap hinge H=(x,z), so the gap stays closed at every flap angle.
    Near-vertical sides, round belly, flat deck behind the flap edge that runs down to a small blunt tip."""
    x0,x1,zb,zt,w,rj=FT[i]; y=FTF[i]; hx,hz=H; m=nq(26); te0=float(te(y)); zte=float(L.zq(y,te0-.02,0.))
    tip=.115                                                                  # height of the tip above/below zt
    def width(x):
        f=np.clip((x-x0)/(te0-x0),0,1); a=w/2*np.clip(1-(1-np.minimum(f/.62,1))**2.1,0,1)**.62; k=np.clip((x-te0+.25)/(x1-te0+.25),0,1); b=w/2+(.062-w/2)*k**1.12; r=np.clip((x-(x1-.07))/.07,0,1); return np.minimum(a,b)*np.sqrt(np.clip(1-.72*r*r,0,1))
    def belly(x):
        f=np.clip((x-x0)/(x1-x0),0,1); g=np.sin(np.pi*np.clip(f/.50,0,1)/2)**1.25; z0=float(L.zq(y,x0,0.)); k=np.clip((f-.50)/.50,0,1); r=np.clip((x-(x1-.07))/.07,0,1)
        return np.where(f<.50,z0+(zb-z0)*g,zb+(zt-tip-zb)*(k**1.75))+.05*(1-np.sqrt(np.clip(1-r*r,0,1)))
    def top(x,yy,mov):
        """under the fixed wing and inside the flap, then the deck behind the trailing edge"""
        t=te(yy); xx=np.minimum(x,t-.02); lo=L.zq(yy,xx,0.); th=L.zq(yy,xx,1.)-lo; e=np.minimum(.035,.4*th)*np.clip((t-.03-x)/.12,0,1)
        if mov: e=np.where(x<x_fl(yy)+.05,-.012,e)
        k=np.clip((x-t)/(x1-t),0,1); r=np.clip((x-(x1-.07))/.07,0,1); return (lo+e)*(1-k)+(zt+tip)*k-.014*np.clip((x-t+.10)/.10,0,1)*(1-k)-.05*(1-np.sqrt(np.clip(1-r*r,0,1)))
    b=.016; ang=np.linspace(0,np.pi/2,m); half=np.vstack([[1.,0.,-b,0.],[1.,0.,-.3*b,-.3*b],np.c_[np.cos(ang)**.50,np.sin(ang)**.86,0*ang,-b*np.cos(ang)**6]]) # half width, depth, bevel in y and z
    a_=np.r_[half[:,0],half[::-1][1:,0]]; d_=np.r_[half[:,1],half[::-1][1:,1]]; by=np.r_[half[:,2],half[::-1][1:,2]]; bz=np.r_[half[:,3],half[::-1][1:,3]]; sg=np.r_[np.ones(len(half)),-np.ones(len(half)-1)]; n=len(a_)
    def P(X,mov):
        """X: (k,n) stations of every line along the pod -> points"""
        h=width(X); Y=y+sg*(h*a_+by*np.minimum(1,h/.05)); t=np.stack([top(X[:,q],np.full(len(X),y+sg[q]*float(1)*0)+sg[q]*h[:,q]*a_[q],mov) for q in range(n)],1); bo=np.minimum(belly(X),t-.004); return np.stack([X,Y,t-(t-bo)*d_+bz*np.minimum(1,(t-bo)/.05)],2)
    def front(z,r):
        """the joint seen from the side: a circle round the hinge, above 50 degrees its tangent up to the wing"""
        dz=z-hz; c=np.sin(np.radians(50)); u=np.clip(dz/r,-.999,c); x=hx-r*np.sqrt(1-u*u); return x+np.maximum(dz-r*c,0)*np.tan(np.radians(50))
    def cut(r,mov):
        lo=np.full(n,x0+.05); hi=np.full(n,hx+.45)
        for _ in range(40):
            mi=(lo+hi)/2; z=P(mi[None],mov)[0,:,2]; g=mi>front(z,r); hi=np.where(g,mi,hi); lo=np.where(g,lo,mi)
        return (lo+hi)/2
    def body(xa,xb,k,pw,mov):
        u=np.linspace(0,1,k)[:,None]; u=u**pw if pw>0 else 1-(1-u)**(-pw); X=xa*(1-u)+xb*u; Q=P(X,mov); g=grid(Q); g=g if ((g.P-Q.mean((0,1)))*g.N)[:,1:].sum(1).mean()>0 else g.flip(); lid=grid(np.stack([Q[:,0],Q[:,-1]],1)); lid=lid if lid.N[:,2].mean()>0 else lid.flip(); return Q,join([g,lid])
    def face(E,d):
        """ruled wall across the open end (E: the end ring)"""
        k=(len(E)+1)//2; g=grid(np.stack([E[:k],E[::-1][:k]],1)); return g if g.N[:,0].mean()*d>0 else g.flip()
    uv=lambda g: g.uv(lambda q: np.c_[(q[:,0]-x0)/(x1-x0),np.clip((q[:,2]-zb)/1.2,0,1)])
    cf,cm=cut(rj+.013,False),cut(rj-.013,True)
    Qf,F=body(np.full(n,x0),cf,nq(26),1.8,False); xs=np.r_[0.]; Qm,M=body(cm,np.full(n,x1),nq(54),-1.35,True)
    rec=Qf[-1].copy(); rec[:,0]-=.05; rec[:,1]=y+(rec[:,1]-y)*.97                                                                          # dark recess in the end of the fixed nose
    lip=grid(np.stack([Qf[-1],rec],0)); lip=lip if ((lip.P-Qf[-1].mean(0))*lip.N)[:,1:].sum(1).mean()<0 else lip.flip()
    e=Qm[-1]; endc=face(e,1)
    fx={'paint_wing2':uv(F),'wing_cove':join([lip,face(rec,1)])}; mv={'paint_wing2':uv(join([M,endc])),'wing_cove':face(Qm[0],-1)}
    # rubber block between the deck and the flap edge
    q=[(te(y+s*w*.36)-.045,y+s*w*.36) for s in (-1,1)]; B=[]
    for (xa,ya) in q: zz=float(L.zq(ya,xa,0.)); B.append([[xa,ya,zz+.004],[xa+.085,ya,zz-.006],[xa+.085,ya,zz-.035],[xa,ya,zz-.045]])
    B=np.array(B); mv['rubber_seal']=(lambda g: g if ((g.P-B.mean((0,1)))*g.N).sum(1).mean()>0 else g.flip())(sweep(B,None,smooth=20.,caps=True,closed=True))
    # hinge bracket: two plates from the rear spar down to the hinge pin, seen in the slot when the flap is out
    zl=float(L.zq(y,hx-.42,0.)); o=[(hx-.62,zl+.03),(hx-.10,float(L.zq(y,hx-.10,0.))+.03),(hx+.055,hz+.03),(hx+.03,hz-.05),(hx-.05,hz-.05),(hx-.46,zl-.16)]
    fx['steel']=join([prism([(a,c) for a,c in o],-.012,.012,o=(0,y+s*.10,0),ex=(1,0,0),ey=(0,0,1),ez=(0,-1,0)) for s in (-1,1)]+[cyl((hx,y-.14,hz),(hx,y+.14,hz),.032,n=nq(14))])
    ar=[(hx-.05,hz-.045),(hx+.05,hz-.05),(hx+.42,float(L.zq(y,hx+.42,0.))-.10),(hx+.42,float(L.zq(y,hx+.42,0.))+.03),(hx+.10,float(L.zq(y,x_fl(y)+.10,0.))+.03)]
    mv['steel']=prism(ar,-.03,.03,o=(0,y,0),ex=(1,0,0),ey=(0,0,1),ez=(0,-1,0))
    return fx,mv
