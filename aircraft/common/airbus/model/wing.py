"""Wing of the A330, A340 and A380 family (from the generator of the A350): plan form, control surfaces and tracks from the Airbus AC drawings (../shape.py), winglet, sharklet or tip fence."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline, interp1d
from geom import *; from lift import *; import fuselage as fus, ty
from fuselage import pspline
Y0=ty.Y0; _w=ty.W; _sh=ty.S; TIPK=_w['tip']['kind']; YT=_w['le'][-1][0]                          # YT: end of the straight wing
def _smooth(pts,rad,ys):
    """straight pieces with rounded corners (moving average of width 2 rad)"""
    y,x=np.array(sorted(pts),float).T; f=lambda v: np.where(v<y[0],x[0]+(v-y[0])*(x[1]-x[0])/(y[1]-y[0]),np.where(v>y[-1],x[-1]+(v-y[-1])*(x[-1]-x[-2])/(y[-1]-y[-2]),np.interp(v,y,x))); k=np.linspace(-1,1,21); return np.mean([f(ys+rad*q) for q in k],0)
_mv=lambda L:[(y,x+_sh.dx) for y,x in L]
_yy=np.unique(np.r_[np.linspace(Y0,ty.ROOT+2.2,60),np.linspace(ty.ROOT+2.2,YT-.4,170),np.linspace(YT-.4,YT-.05,12)])
_lp=_mv(_w['fillet'][:-1])+_mv(_w['le']); _tp=_mv(_w['te']); _tp=[(y,x) for y,x in _tp if y<YT+.3]
_le0=_smooth(_lp,.12,_yy); _te0=_smooth(_tp,.18,_yy)
# ---- tip: arc length s along the spine (y,z); beyond the straight wing the edges follow the drawn winglet, sharklet or rounded tip
_zmid=lambda y: _smooth(_w['zm'],1.2,np.asarray(y,float)); _tw=PchipInterpolator(*ty.TWIST); _incl=lambda y: _tw(np.clip(np.asarray(y,float)/YT,0,1))
_zt0=_zmid(_yy)-.5*(_te0-_le0)*np.sin(np.radians(_incl(_yy)))
_za=float(_zt0[-1]); _sl=float((_zt0[-1]-_zt0[-12])/(_yy[-1]-_yy[-12]))
if TIPK=='fence': _yt=np.linspace(YT,_w['tip']['le'][-1][0]-.02,40)[1:]; _zt1=_za+_sl*(_yt-_yy[-1])
else:
    z=np.array(_w['tip']['z'],float); ye,ze=z[-1]
    if TIPK=='winglet': A,B,C=np.array([YT-.03,_za]),np.array([YT+.20,_za+.21*_sl+.03]),np.array([ye,_za+ze]); D=B+(C-B)*.30; q=np.linspace(0,1,24)[1:,None]; P=np.vstack([(1-q)**2*A+2*q*(1-q)*B+q*q*D,D+(C-D)*np.linspace(0,1,24)[1:,None]])
    else: q=np.linspace(0,1,50)[1:]; yq=YT+(ye-YT)*q; P=np.c_[yq,_za+_sl*(yq-YT)*(1-q)+PchipInterpolator(np.r_[YT-1.5,YT,z[1:,0]],np.r_[0,.02,z[1:,1]])(yq)]
    _yt,_zt1=P.T
_Y=np.r_[_yy,_yt]; _Z=np.r_[_zt0,_zt1]; _S=_yy[0]+np.r_[0,np.cumsum(np.hypot(np.diff(_Y),np.where(np.arange(len(_Y)-1)<len(_yy)-1,0.,np.diff(_Z))))]; SE=float(_S[-1]); SK=float(_S[len(_yy)-1])
_tipx=lambda k,y: PchipInterpolator(*np.array(sorted(_mv(_w['tip'][k]))).T,extrapolate=True)(y)
if TIPK=='fence': _tl=_tipx('le',_yt); _tt=float(_sh.te(YT))+(_yt-YT)*(_w['te'][-1][1]-_w['te'][-2][1])/(_w['te'][-1][0]-_w['te'][-2][0])
else: _tl,_tt=_tipx('le',np.clip(_yt,_w['tip']['le'][0][0],None)),_tipx('te',np.clip(_yt,_w['tip']['te'][0][0],None))
from scipy.ndimage import gaussian_filter1d as _g1
def _edge(a,b,sg):
    v=np.r_[a,b]; S=np.linspace(_S[0],SE,2400); q=np.interp(S,_S,v); w=np.clip((S-SK+1.)/.6,0,1)*np.clip((SE-S)/.25,0,1); f=_g1(q,sg,mode='nearest'); return S,q*(1-w)+f*w
_SS,_l=_edge(_le0,_tl,9); _,_t=_edge(_te0,_tt,9); _,_y=_edge(_yy,_yt,5); _,_z=_edge(_zt0,_zt1,5); _z=_g1(_z,7,mode='nearest') if TIPK!='winglet' else _z
_le,_te,_ysp,_zsp=(PchipInterpolator(_SS[::6].tolist()+[SE],np.r_[q[::6],q[-1]]) if (len(_SS)-1)%6 else PchipInterpolator(_SS[::6],q[::6]) for q in (_l,_t,_y,_z))
_cl=lambda s:np.clip(s,Y0,SE-1e-9)
le=lambda s:_le(_cl(s)); te=lambda s:_te(_cl(s)); zte=lambda s:_zsp(_cl(s))
zle=lambda s: zte(s)+(te(s)-le(s))*np.sin(np.radians(_incl(_cl(s))*np.clip((SE-_cl(s))/(SE-SK+.01),0,1)))
_tcp=np.array(_w['tc'],float); _tc=PchipInterpolator(np.r_[_tcp[:-1,0],SK,SE-.12,SE-.03,SE],np.r_[_tcp[:-1,1],_tcp[-1,1],.078,.055,.006]); tc=lambda s:_tc(_cl(s))
_cm=PchipInterpolator(np.array(ty.CAMBER[0])*YT+np.r_[[0]*6,SE-YT],ty.CAMBER[1]); cam=lambda s:_cm(_cl(s))
def yz(s):
    s=np.asarray(s,float); y=np.where(s<SK,s,_ysp(_cl(s))); z=zte(s); dy=np.where(s<SK,1.,_ysp.derivative()(_cl(s))); dz=_zsp.derivative()(_cl(s)); b=np.clip((s-SK+.9)/.9,0,1); b=b*b*(3-2*b); g=np.arctan2(dz,dy)*b; return y,z,-np.sin(g),np.cos(g)
RF=ty.RF; YF=ty.ROOT+.95; XRL=float(le(ty.ROOT+.15)); XRT=float(te(ty.ROOT+.3))                                                                # root fillet radii upper / lower
def _rf(x,xc,up): f=1. if up else np.clip((x-XRL-1.)/3.4,.02,1.)**1.5; return RF[0 if up else 1]*np.minimum(1,np.sqrt(xc/.05))*np.clip((XRT-1.2-x)/2.2,.12,1.)*f
ZLO,ZHI=ty.KEEL*.98,ty.CROWN*.8
def fillet(y,x,xc,zu,zl):
    """blend the wing into the fuselage side with a circular root fillet"""
    if not np.any(y<YF): return zu,zl
    y,x,xc,zu,zl=(np.array(np.broadcast_to(v,np.broadcast_shapes(np.shape(y),np.shape(x),np.shape(zu))),float) for v in (y,x,xc,zu,zl)); m=y<YF
    for z,sg in ((zu,1),(zl,-1)):
        r=_rf(x[m],xc[m],sg>0); ys_=fus.y_side(x[m],np.clip(z[m]+sg*r,ZLO,ZHI)); d=np.clip((y[m]-ys_+.03)/np.maximum(r,1e-6),0,1); z[m]=z[m]+sg*r*(1-np.sqrt(np.clip(1-(1-d)**2,0,1)))
    return zu,zl
L=Lift(le,te,zle,zte,tc,cam,Y0,SE,yz=yz,fillet=fillet)
def _root_table():
    """station where the (filleted) wing surface meets the body side, as a function of t"""
    t=np.linspace(-1,1,601); y=np.full(t.shape,ty.ROOT+.05); L0=Lift(le,te,zle,zte,tc,cam,Y0,SE)
    for _ in range(80): x=le(y)+(te(y)-le(y))*t*t; up=t>=0; z=L0.zq(y,x,up*1.); r=np.where(up,_rf(x,t*t,True),-_rf(x,t*t,False)); y=.5*y+.5*np.clip(fus.y_side(x,np.clip(z+r,ZLO,ZHI))-.03,Y0+.02,ty.S1-.35)
    from scipy.ndimage import gaussian_filter1d
    return t,gaussian_filter1d(y,4,mode='nearest')-.004
_rt,_ry=_root_table(); L.root=(ty.S1,lambda t: np.interp(t,_rt,_ry))
def flexw(y): e=np.clip((np.abs(y)-ty.ROOT-.2)/(YT+2.-ty.ROOT-.2),0,1); return e*e*(6-4*e+e*e)/3
def flex(side): return lambda P: np.c_[flexw(P[:,1]),np.full(len(P),float(side))]
def rigid(y,side): w=float(flexw(np.array([y]))[0]); return lambda P: np.c_[np.full(len(P),w),np.full(len(P),float(side))]
# ---- control-surface cut lines (absolute x as function of y), measured on the scaled plan
ln=lambda a: interp1d(*np.array(a,float).T,fill_value='extrapolate')
_sx=[(y,x+_sh.dx) for y,x in _w['slat_x']]; _ey=np.linspace(max(ty.S1-.3,_w['slats'][0][0]-.3),_w['slats'][-1][1]+.3,60); _slc=PchipInterpolator(_ey,np.clip(_smooth(_sx,.4,_ey)-le(_ey),.10*(te(_ey)-le(_ey)),None)); _slc_=_slc; _slc=lambda y: _slc_(np.clip(y,_ey[0],_ey[-1])); x_su=lambda y: le(y)+_slc(y); x_sl=lambda y: le(y)+.36*_slc(y)
YK=ty.YK
def _two(P):
    """front line of the spoilers or of the flap: two straight parts that meet with a step at the joint of the flaps"""
    P=[(y,x+_sh.dx) for y,x in P]; a=[p for p in P if p[0]<YK+.03]; b=[p for p in P if p[0]>YK-.03]; b=b if len(b)>1 else [p for p in P if p[0]>=YK-.2]; fa=ln(a) if len(a)>1 else None; fb=ln(b); return lambda y: np.where(np.asarray(y)<YK,fa(y),fb(y))
x_sp0=_two(_w['spoiler_x']); x_sp1=_two(_w['flap_x'])
def x_fl(y): return x_sp0(y)+.30*(x_sp1(y)-x_sp0(y))
x_al=ln(_mv(_w['ail_x']))
FLAPS,SPOIL,AIL,SLATS,DROOPS,FTF=ty.FLAPS,ty.SPOIL,ty.AIL,ty.SLATS,ty.DROOPS,ty.TRACKS; LED=DROOPS+SLATS; ND=len(DROOPS); FA,FB=FLAPS[0][1],FLAPS[-1][2]; AA,AB=AIL[0][1],AIL[-1][2]; FJ=[(a[2]+b[1])/2 for a,b in zip(FLAPS[:-1],FLAPS[1:])]      # flap span, aileron span, joints between the flaps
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
def hinges():
    """hinge line of each flap: below the wing, inside the track fairings"""
    H=[]
    for f,(nm,a,b) in enumerate(FLAPS):
        q=[]
        for y in (a,b): c=float(te(y)-x_sp0(y)); x=float(te(y))-.60*c; q.append(np.array([x,y,float(L.zq(y,x,0.))-.80*float(np.interp(y,FTF,ty.TRACK_D))]))
        H.append(q)
    return H
def build(sc,side):
    s_='R' if side>0 else 'L'; fx=flex(1); put=lambda n,mats,par=None:[sc.add(n,k,(m if side>0 else m.mirror()),flex(side),parent=par) for k,m in mats.items()]
    W='Wing'+s_; hol=[]; AN=[]
    ck=-.45                                                                   # slat ends are cut normal to the swept leading edge
    [hol.append(le_hole(a,b,ck if i else ck*.25,ck,gap=.004)) for i,(a,b) in enumerate(LED)]; bays=list(zip([FA]+FJ,FJ+[FB]))
    [hol.append(te_hole(a+(1e-6 if a==YK else 0),b-(1e-6 if b==YK else 0),x_sp0,True)) for a,b in bays]; [hol.append(te_hole(a+(1e-6 if a==YK else 0),b-(1e-6 if b==YK else 0),x_fl,False,n=80)) for a,b in bays]; hol.append(te_hole(AA,AB,x_al,True)); hol.append(te_hole(AA,AB,x_al,False))
    # main-gear leg slot in the lower skin
    slot=gear_slot(); y=slot[:,1]; hol.append(poly(st(y,L.t_of(slot[:,0],y,False))))
    ss=np.unique(np.r_[Y0+(ty.S1-Y0)*np.linspace(0,1,nq(26))**1.7,np.linspace(ty.S1,SK-.5,nq(104)),np.linspace(SK-.5,SE-.2,nq(50)),SE-np.array([.2,.15,.11,.08,.055,.035,.02,.01,0])]); t=np.linspace(0,1,nq(46)); t=np.r_[-t[::-1],t[1:]]
    main=L.skin(ss,t,hol); main=main if main.N[np.argmax(main.P[:,2]-0*main.P[:,0])][2]>-9 else main
    put(W,{'paint_wing':main}); mats={}
    def merge(d): [mats.setdefault(k,[]).append(m) for k,m in d.items()]
    # tip closing strip
    e=L.W(np.full(41,SE-1e-6),np.linspace(-1,1,41)); mats.setdefault('paint_grey',[]).append((lambda m:m if m.N[0][2]>0 else m.flip())(cap_loop(e[:-1])))
    # fixed leading edges behind slats
    for i,(a,b) in enumerate(LED):
        ys=np.linspace(a-.006,b+.006,nq(14)); k0=ck*.25 if i<1 else ck; k=lambda f,k0=k0:k0+(ck-k0)*f; P=[];
        for y0,f in zip(ys,np.linspace(0,1,len(ys))): x,q,_=nose_curve(y0); x,yy=L.skewed(x,y0,k(f),le,_slc); P.append(L.pt(x,yy,q))
        m=grid(np.array(P)); m=m if m.N[:,0].mean()<0 else m.flip(); merge({'wing_cove':m})
        def lp(y): x,q,_=nose_curve(y); u=np.linspace(-np.sqrt(x_sl(y)-le(y)),np.sqrt(x_su(y)-le(y)),20); return np.r_[x,le(y)+u[1:-1]**2],np.r_[q,(u[1:-1]>=0)*1.],0.
        if i==0 or a>LED[i-1][1]+.05: merge({'wing_cove':L.rib(lp,a-.006,k0,le,1,_slc)})
        if i==len(LED)-1 or LED[i+1][0]>b+.05: merge({'wing_cove':L.rib(lp,b+.006,ck,le,-1,_slc)})
    # rear walls + ribs at the ends of the flap and aileron bays
    for a,b in [(FA-.006 if a==FA else a+1e-6,FB+.006 if b==FB else b-1e-6) for a,b in bays]:
        P=np.array([L.pt(rear_wall(y)[0],y,*rear_wall(y)[1:]) for y in np.linspace(a,b,nq(40))]); m=sweep_open(P); merge({'wing_cove':m if m.N[:,0].mean()>0 else m.flip()})
    def tl(y): x,q,d=rear_wall(y); u=np.linspace(x_sp0(y),te(y),12); l=np.linspace(te(y),x_fl(y),12); return np.r_[u,l,x[::-1][1:-1]],np.r_[u*0+1,l*0,q[::-1][1:-1]],np.r_[u*0,l*0,d[::-1][1:-1]]
    merge({'wing_cove':L.rib(tl,FA-.006,0,x_sp0,1)}); merge({'wing_cove':L.rib(tl,FB+.006,0,x_sp0,-1)})
    runs,cove,_=hinge_control(L,x_al,None)
    P=np.array([L.pt(cove(y)[0],y,*cove(y)[1:]) for y in np.linspace(AA-.006,AB+.006,nq(40))]); m=grid(P); merge({'wing_cove':m if m.N[:,0].mean()>0 else m.flip()})
    def al(y): x,q,_=cove(y); u=np.linspace(x_al(y),te(y),12); return np.r_[u,u[::-1],x[::-1][1:-1]],np.r_[u*0+1,u*0,q[::-1][1:-1]],0.
    merge({'wing_cove':L.rib(al,AA-.006,0,x_al,1)}); merge({'wing_cove':L.rib(al,AB+.006,0,x_al,-1)})
    put(W,{k:join(v) for k,v in mats.items()})
    mir=lambda v:np.asarray(v,float)*[1,side,1]
    def anim(node,ty,ax,piv,prop,**k):
        """right-hand geometry -> for the mirrored side axis (axial vector) flips x,z"""
        ax=np.asarray(ax,float)*(1 if side>0 else np.array([-1,1,-1])); AN.append(dict(node=node,type=ty,axis=[round(float(v),6) for v in ax],pivot=[round(float(v),4) for v in mir(piv)],prop=prop,**k))
    lr='r' if side>0 else 'l'
    # slats & droop nose
    for i,(a,b) in enumerate(LED):
        n=(('DroopNose','DroopNose2')[i] if i<ND else f'Slat{i-ND+1}')+s_; k0=ck*.25 if i<1 else ck; d=L.loft(slat_runs(),np.linspace(a+.003,b-.003,nq(16)),skew=lambda f,k0=k0:k0+(ck-k0)*f,xref=le,scale=_slc); put(n,d,W)
        ya,yb=a+.1,b-.1; c=float(_slc((a+b)/2))
        if i<ND: A=L.pt(x_sl(ya)+.10,ya,0.,-.05); B=L.pt(x_sl(yb)+.05,yb,0.,-.03); anim(n,'rotate',unit(B-A)*-1,A,'surf/droop-nose-deg',factor=1.)
        else: A=L.pt(le(ya)+.55*c,ya,0.,c*1.0); B=L.pt(le(yb)+.55*c,yb,0.,c*1.0); anim(n,'rotate',unit(B-A)*-1,A,'surf/slat-deg',factor=1.)
    # spoilers (+ fixed inboard panel)
    gaps=[(a,b) for a,b in zip([FA]+[q[1] for q in SPOIL],[q[0] for q in SPOIL]+[FB]) if b-a>.03]
    for a,b in gaps:
        for c,d_ in ([(a,b)] if not a<YK<b else [(a,YK-.004),(YK+.004,b)]):
            if d_-c>.03: put(W,L.loft(spoiler_runs(),np.linspace(c+.004,d_-.004,nq(8)),skew=None))
    for i,(a,b) in enumerate(SPOIL):
        n=f'Spoiler{i+1}{s_}'; inn=[k for k,q in enumerate(SPOIL) if q[1]<YK+.1]; out=[k for k in range(len(SPOIL)) if k not in inn]; sk=(lambda f:0.) if i in inn else (lambda f,i=i:-.363*(f if i==out[0] else 1-f if i==out[-1] else 1.)); d=L.loft(spoiler_runs(),np.linspace(a+.004,b-.004,nq(10)),skew=sk,xref=x_sp0); put(n,d,W)
        A=L.pt(x_sp0(a)+.012,a,1.,.035); B=L.pt(x_sp0(b)+.012,b,1.,.035); anim(n,'rotate',unit(B-A),A,f'surf/spoiler-{lr}{i+1}',table=SP_TAB if a>YK-.1 else [[-12,5.2],[0,0],[60,-60]])                # the inner flap rises further in its middle: less droop there keeps the panels clear
    spoiler_bay(sc,put,AN,s_,side,W)
    # flaps: drop-hinge kinematics -> pure rotation about a hinge line inside the track fairings
    HP=hinges()                                                              # inside the pods: about half the flap chord ahead of its edge
    for (nm,a,b),(A,B) in zip(FLAPS,HP):
        n='Flap'+nm+s_; d=L.loft(flap_runs(),np.linspace(a,b,nq(44)),capmat='paint_grey'); put(n,d,W); anim(n,'rotate',unit(B-A),A,'surf/flap-deg',factor=1.)
    # ailerons
    for nm,a,b in AIL:
        n='Aileron'+nm+s_; d=L.loft(runs,np.linspace(a+.01,b-.01,nq(26)),capmat='paint_grey'); put(n,d,W); A,u=hinge_axis(L,x_al,a,b); anim(n,'rotate',u,A,f"surf/aileron-{lr}-{'in' if nm=='Inbd' else 'out'}",factor=1.)
    # flap-track fairings
    for i,yf in enumerate(FTF):
        A,B=HP[ty.TRACK_FLAP[i]]; k=(yf-A[1])/(B[1]-A[1]); fx_,mv=track_fairing(i,(A[0]+(B[0]-A[0])*k,A[2]+(B[2]-A[2])*k)); n=f'FlapTrack{i+1}{s_}'
        put(W,fx_); put(n,mv,W); anim(n,'rotate',unit(B-A),A,'surf/flap-deg',factor=1.)
    if TIPK=='fence': fence(put,W)
    return AN
def fence(put,W):
    """tip fence of the A380: an arrow-shaped plate above and below the wing tip"""
    P=np.array(sorted(_w['tip']['fence']),float); y0=float(_yt[-1]); zc=float(zte(SE)); zz=np.linspace(P[0,0],P[-1,0],nq(41)); a=np.interp(zz,P[:,0],P[:,1]); b=np.interp(zz,P[:,0],P[:,2]); u=np.linspace(0,1,nq(14)); S=[]
    for z,xa,xb in zip(zz,a,b): c=xb-xa; k=min(1.,(1-abs(z)/(P[-1,0]+.01))/.06+.15); X=np.r_[u**1.6,u[::-1][1:-1]**1.6]; h=.5*.055*k*(2.969*np.sqrt(X)-1.26*X-3.516*X**2+2.843*X**3-1.036*X**4)*np.r_[np.ones(len(u)),-np.ones(len(u)-2)]; S.append(np.c_[xa+c*X,y0+h*c,np.full(len(X),zc+z)])
    m=sweep(np.array(S),None,smooth=50); m=m if m.volume()>0 else m.flip(); put(W,{'paint_wing2':m.uv(lambda p: np.c_[(p[:,0]-P[:,1].min())/3.,(p[:,2]-zc)/3.+.5])})
def spoiler_bay(sc,put,AN,s_,side,W):
    """what is seen under a raised spoiler: hinge brackets, hydraulic actuators that really follow the panel, stiffeners on the rear spar, flap drive shaft, pipes and harness.
    Everything stays ahead of the nose of the retracted flap."""
    import geom
    if geom.Q<1:                                                              # too small to see from far away: the reduced models only need the node names
        for i in range(len(SPOIL)):
            for c in ('ab' if SPOIL[i][1]<YK+.1 else 'a'): sc.node(f'SpAct{i+1}{c}{s_}',W); sc.node(f'SpAct{i+1}{c}{s_}Rod',f'SpAct{i+1}{c}{s_}')
        return
    fixed={}; add=lambda k,m: fixed.setdefault(k,[]).append(m); lr='r' if side>0 else 'l'
    wall=lambda y: float(x_sp0(y))-.072
    def pl(y,h,dx=0.):                                                       # point in front of the rear wall, h = 0 lower skin .. 1 upper skin
        x=float(x_sp0(y)); a,b=float(L.zq(y,x-.06,0.)),float(L.zq(y,x,1.)); return np.array([wall(y)+dx,y,a+(b-a)*h])
    for i,(a,b) in enumerate(SPOIL):
        n=f'Spoiler{i+1}{s_}'; A=L.pt(x_sp0(a)+.012,a,1.,.035); B=L.pt(x_sp0(b)+.012,b,1.,.035); u=unit(B-A); e1=unit(np.array([1.,0,0])-u*u[0]); e2=np.cross(e1,u); e2=e2 if e2[2]>0 else -e2; tab=SP_TAB if a>YK-.1 else [[-12,5.2],[0,0],[60,-60]]; mv={}
        hy=lambda f: A+(B-A)*f
        for f in (.16,.84):                            # hinges: fixed plate on the spar with a lug round the pin, fork on the panel
            H=hy(f); w0=wall(H[1])-H[0]
            add('steel',prism([(w0,-.17),(w0,.005),(-.03,.018),(.012,.022),(.030,.004),(.026,-.022),(-.01,-.05)],-.011,.011,o=H,ex=e1,ey=e2,ez=u,bev=.002)); add('steel',cyl(H-u*.034,H+u*.034,.011,n=nq(12)))
            for k in (-1,1): mv.setdefault('steel',[]).append(prism([(-.018,.012),(.014,.016),(.20,-.030),(.20,-.066),(.05,-.066),(-.012,-.022)],-.006,.006,o=H+u*.022*k,ex=e1,ey=e2,ez=u,bev=.0015))
        for f in ((.33,.67) if b<YK+.1 else (.5,)):                        # actuator: cylinder on the spar, rod on the panel
            H=hy(f); y=H[1]; T=float(L.zq(y,x_sp0(y),1.)-L.zq(y,x_sp0(y)-.06,0.)); q0=np.array([.155,-.085]); b0=np.array([wall(y)-H[0]+.055,-min(.62*T,.50)]); d=q0-b0; l0=np.hypot(*d); W3=lambda c: H+e1*c[0]+e2*c[1]; P0,P1=W3(b0),W3(q0); D=unit(P1-P0)
            ps=[-12,-6,0,5,10,15,20,25,30,35,40,45,50,55,60]; R_=[]; S_=[]
            for v in ps:
                an=np.radians(np.interp(v,[t[0] for t in tab],[t[1] for t in tab])); Q=H+rot(u,np.degrees(an))@(P1-H); r=Q-P0; l=np.linalg.norm(r); c=np.dot(np.cross(D,r/l),u); R_.append([v,round(float(np.degrees(np.arcsin(np.clip(c,-1,1)))),3)]); S_.append([v,round(float(l-l0),4)])
            k=f'SpAct{i+1}{chr(97+(f>.5) if b<YK+.1 else 97)}{s_}'; rb=.036; lb=l0*.62
            body=[cyl(P0+D*.035,P0+D*lb,rb,n=nq(18)),cyl(P0+D*(lb-.02),P0+D*(lb+.012),rb*1.18,n=nq(18)),cyl(P0+D*.02,P0+D*.05,rb*1.12,n=nq(18)),lug(P0,u,.030,.034,n=nq(16)),beam(P0+D*.06+e1*.045,P0+D*(lb-.04)+e1*.045,.03,.026,up=e1)]
            put(k,{'primer_bay':join(body[:1]),'steel':join(body[1:4]),'titanium_nozzle':body[4]},W)
            put(k+'Rod',{'chrome_oleo':cyl(P0+D*(lb-.12),P1-D*.02,.017,n=nq(14)),'steel':lug(P1,u,.026,.030,n=nq(14))},k)
            ax=u*(1 if side>0 else np.array([-1,1,-1])); m=np.array([1,side,1]); AN.append(dict(node=k,type='rotate',axis=[round(float(v),6) for v in ax],pivot=[round(float(v),4) for v in P0*m],prop=f'surf/spoiler-{lr}{i+1}',table=R_)); AN.append(dict(node=k+'Rod',type='translate',axis=[round(float(v),6) for v in D*m],prop=f'surf/spoiler-{lr}{i+1}',table=S_))
            for g in (-1,1): add('steel',prism([(-.055,-.045),(-.055,.05),(-.01,.032),(.022,.022),(.026,-.018),(-.01,-.032)],-.006,.006,o=P0+u*.024*g,ex=e1,ey=e2,ez=u))
            add('hose_black',hose([pl(y+.14,.30,.02),pl(y+.11,.22,.05),P0+D*.09+u*.05+e1*.0],.009,nq(14),nq(7)))
            mv.setdefault('steel',[]).extend(prism([(q0[0]-.03,q0[1]+.055),(q0[0]+.035,q0[1]+.05),(q0[0]+.02,q0[1]-.018),(q0[0]-.015,q0[1]-.018)],-.005,.005,o=H+u*.021*g,ex=e1,ey=e2,ez=u) for g in (-1,1))
        put(n,{k:join(v) for k,v in mv.items()},W)
    for a,b in ((FA+.12,YK-.08),(YK+.10,FB-.10)):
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
def gear_slot(): x0,x1,yo=ty.GSLOT; return rounded_poly([(x0,Y0+.2),(x1,Y0+.2),(x1,yo-.80),(x1-.2,yo),(x0+.55,yo),(x0,yo-.85)],[.0,.0,.03,.03,.03,.03],n=3,ne=16)
def _ft():
    """x0, x1, z of the belly, z of the tail, width, radius of the joint round the hinge of each flap-track fairing"""
    o=[]
    for y,x1,w,d,l in zip(ty.TRACKS,ty.TRX,ty.TRACK_W,ty.TRACK_D,ty.TRACK_L): x0=x1-l; t=float(te(y)); xm=x0+.5*l; zl=float(L.zq(y,min(xm,t-.3),0.)); o.append((x0,x1,zl-d,float(zte(y))-.10-.18*d,w,.80*d))
    return o
FT=_ft()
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
