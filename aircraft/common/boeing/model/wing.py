"""Wing of the Boeing types.  Surface, slats, spoilers and what lies under them come from the Airbus generator (kit.airbus('wing')) with Boeing's edges; new here: slotted flaps that run aft on tracks (main and aft element),
Krueger flaps, aileron tabs, flap track fairings whose tail follows the flap, openings of the main gear."""
import numpy as np
from geom import *; from lift import *; import kit, ty, fuselage as fus
A=kit.airbus('wing')
globals().update({k:v for k,v in vars(A).items() if not k.startswith('__') and k not in ('A','build','track_fairing','hinges','FT','HL')})
W_=ty.W; KRU=ty.KRUEGER; TAB=W_.get('ail_tab') or []; AFT=ty.S.flap_aft is not None; FE=[k if AFT else 1 for k in W_['flap_kind']]
_TCH=[b[1]-a[2]<.2 for a,b in zip(FLAPS[:-1],FLAPS[1:])]                                                                   # neighbouring flaps that touch share one opening; between the others lies a flaperon or a fixed trailing edge
BAYS=list(zip([FA]+[j if t else b[1] for j,t,b in zip(FJ,_TCH,FLAPS[1:])],[j if t else a[2] for j,t,a in zip(FJ,_TCH,FLAPS[:-1])]+[FB])); _free=lambda v: all(abs(v-j)>1e-9 for j,t in zip(FJ,_TCH) if t)
def _wide(a,b):
    """an aileron or flaperon right beside a flap reaches up to it"""
    for _,c,d in FLAPS: a=d+.012 if 0<a-d<.1 else a; b=c-.012 if 0<c-b<.1 else b
    return a,b
AIL=[(n,*_wide(a,b)) for n,a,b in AIL]
def _in_bay(a,b): f=max(BAYS,key=lambda q: min(b,q[1])-max(a,q[0])); return max(a,f[0]),min(b,f[1])
SPOIL=[_in_bay(*q) for q in SPOIL]; A.SPOIL=SPOIL
x_a=_two(W_['flap_aft']) if AFT else None; x_a0=lambda y: x_a(y)-ty.AFT_LAP                                   # aft element: front line on top and below
# ---------------------------------------------------------------- flap elements
def _z(x,y,q): return L.zq(y,x,q)
def _ys(a,b,n):
    """stations along a panel, closer together where it begins at the rounding between wing and body"""
    y=np.linspace(a,b,n); return y if a>ty.ROOT+.7 else np.unique(np.r_[y[(y==a)|(y>a+.62)],a+np.array([.03,.06,.09,.13,.17,.22,.28,.35,.45,.60])])
def _loop(y,B):
    """points (x,z) of a section -> x and share q between lower and upper skin"""
    zu,zl=_z(B[:,0],y,1),_z(B[:,0],y,0); return B[:,0],(B[:,1]-zl)/np.maximum(zu-zl,1e-4),0*B[:,0]
def _nose(y,xn,xu,xl,lid,lap):
    """round nose of a flap element from its lower front edge xl round xn to its upper front edge xu; between nose and xu it runs lid(x) below the skin (spoiler or element ahead of it lie on top)"""
    xa=xn+lap*(xu-xn); D=np.array([xl,_z(xl,y,0)]); T_=np.array([xa,_z(xa,y,1)-lid(xa)]); zm=.5*(D[1]+T_[1])+.10*(T_[1]-D[1]); sl=lambda x,q: float(_z(x+.02,y,q)-_z(x-.02,y,q))/.04; N=np.array([xn,zm]); a=xl-xn; b=xa-xn
    s1=bez([D,D-[.55*a,.55*a*sl(xl,0)],[xn,zm-.60*(zm-D[1])],N],9); s2=bez([N,[xn,zm+.60*(T_[1]-zm)],T_-[.55*b,.45*b*sl(xa,1)],T_],9)[1:]; xx=np.linspace(xa,xu,7)[1:]; s3=np.c_[xx,_z(xx,y,1)-lid(xx)*np.linspace(1,.35,6)]; return _loop(y,np.vstack([s1,s2,s3,[[xu+.004,_z(xu+.004,y,1)]]]))
VN=[k==3 and hasattr(ty,'VANE') and AFT for k in W_['flap_kind']]                                              # triple slotted: a vane ahead of the main element, below it when stowed
def x_v(y): f=x_fl(y); return f+ty.VANE['rear']*(x_a0(y)-f)                                                   # rear edge of the vane, in the lower skin
def _lid(y): return lambda x: sp_dz(y,x)+.014
def _vtop(y,n=13):
    """upper side of the vane from its thickest point under the spoiler down to its rear edge: points x, z"""
    w=x_sp1(y)-x_sp0(y); xa=x_sp0(y)+.30*w; e=x_v(y); A_=np.array([xa,_z(xa,y,0)+ty.VANE['h']*(_z(xa,y,1)-_z(xa,y,0))]); E=np.array([e,_z(e,y,0)+.006]); l=e-xa; m=.4*float(_z(xa+.03,y,1)-_z(xa,y,1))/.03; sl=float(_z(e,y,0)-_z(e-.05,y,0))/.05; return bez([A_,A_+[.42*l,.42*l*(m-.02)],E+[-.40*l,-.40*l*sl+.30*(A_[1]-E[1])],E],n)
def vane_runs():
    def up(y): return _loop(y,_vtop(y))
    def tee(y): e=x_v(y); return np.full(2,e),0.,np.array([.006,0.])
    def lo(y): return np.linspace(x_v(y),x_fl(y)+.004,8),0.,0.
    def nose(y): w=x_sp1(y)-x_sp0(y); xl,xn=x_fl(y)+.004,x_sp0(y)+.10*w; T_=_vtop(y)[0]; D=np.array([xl,_z(xl,y,0)]); zm=.5*(D[1]+T_[1])+.10*(T_[1]-D[1]); a=xl-xn; b=T_[0]-xn; sl=lambda x,q: float(_z(x+.02,y,q)-_z(x-.02,y,q))/.04; N=np.array([xn,zm]); return _loop(y,np.vstack([bez([D,D-[.55*a,.55*a*sl(xl,0)],[xn,zm-.60*(zm-D[1])],N],9),bez([N,[xn,zm+.60*(T_[1]-zm)],T_-[.55*b,.45*b*sl(T_[0],1)],T_],9)[1:]]))
    return [(up,'paint_grey',0),(tee,'paint_grey',0),(lo,'paint_wing',1),(nose,'paint_grey',0)]
def _nose_v(y):
    """nose of the main element behind a vane: its lower side follows the upper side of the vane at a small distance, then it turns round to the underside of the spoiler"""
    C=_vtop(y,31)[::-1]; g=ty.VANE.get('gap',.012); t=np.gradient(C,axis=0); n=np.c_[-t[:,1],t[:,0]]; n/=np.linalg.norm(n,axis=1)[:,None]; n*=np.sign(n[:,1:].sum()); Q=C+n*g*np.minimum(np.linspace(0,8,31),1)[:,None]; lid=_lid(y); h=_z(Q[:,0],y,1)-lid(Q[:,0])-Q[:,1]; k=max(int(np.argmax(h<max(.34*h[2],1.10*h.min()))),6); P=Q[k]; d=unit(Q[k]-Q[k-1]); hk=float(h[k]); xu=x_sp1(y); xt=min(P[0]+1.3*hk,xu-.10); T_=np.array([xt,_z(xt,y,1)-lid(xt)]); sl=float(_z(xt+.02,y,1)-_z(xt-.02,y,1))/.04
    a=bez([P,P+d*.70*hk,T_-[1.75*hk,1.75*hk*sl],T_],11)[1:]; xx=np.linspace(xt,xu,7)[1:]; b=np.c_[xx,_z(xx,y,1)-lid(xx)*np.linspace(1,.35,6)]; D=np.array([[x_v(y)+.005,_z(x_v(y)+.005,y,0)]]); i=np.unique(np.linspace(1,k,8).astype(int)); return _loop(y,np.vstack([D,Q[i],a,b,[[xu+.004,_z(xu+.004,y,1)]]]))
def main_runs(slotted,vane=False):
    xe=(lambda y: x_a(y)) if slotted else te
    def up(y): return np.linspace(x_sp1(y)+.004,xe(y),14),1.,0.
    def nose(y): w=x_sp1(y)-x_sp0(y); return _nose(y,x_sp0(y)+.10*w,x_sp1(y),x_fl(y)+.004,lambda x: sp_dz(y,x)+.014,.45)
    if not slotted: return [(up,'paint_wing',1),(lambda y:(np.full(3,te(y)),np.array([1,.5,0]),0.),'paint_wing',1),(lambda y:(np.linspace(te(y),x_fl(y)+.004,18),0.,0.),'paint_wing',1),(nose,'paint_grey',0)]
    def cove(y):
        a,b=x_a(y),x_a0(y); P=np.array([a,_z(a,y,1)-.007]); Q=np.array([b,_z(b,y,0)]); xn=b-ty.AFT_NOSE-.03; zm=.55*_z(xn,y,1)+.45*_z(xn,y,0); s=float(_z(a,y,1)-_z(a-.04,y,1))/.04
        return _loop(y,np.vstack([bez([P,P-[.10,.10*s+.004],[xn,zm+.05],[xn,zm]],8),bez([[xn,zm],[xn,zm-.05],Q+[-.05,.012],Q],6)[1:]]))
    def lip(y): return np.full(2,x_a(y)),1.,np.array([0,.007])
    def lo(y): return np.linspace(x_a0(y),x_fl(y)+.004 if not vane else x_v(y)+.005,16),0.,0.
    return [(up,'paint_wing',1),(lip,'paint_grey',0),(cove,'paint_grey',0),(lo,'paint_wing',1),(nose if not vane else _nose_v,'paint_grey',0)]
def aft_runs():
    def up(y): return np.linspace(x_a(y)+.004,te(y),10),1.,0.
    def tee(y): return np.full(3,te(y)),np.array([1,.5,0]),0.
    def lo(y): return np.linspace(te(y),x_a0(y)+.005,10),0.,0.
    def nose(y): return _nose(y,x_a0(y)-ty.AFT_NOSE,x_a(y),x_a0(y)+.005,lambda x: .013+0*x,.5)
    return [(up,'paint_wing',1),(tee,'paint_wing',1),(lo,'paint_wing',1),(nose,'paint_grey',0)]
def flap_axis(a,b):
    """line through the noses of the main element: the element turns about it while the carriage runs along the track"""
    P=[np.array([x_sp0(y)+.12*(x_sp1(y)-x_sp0(y)),y,float(_z(x_sp0(y)+.12*(x_sp1(y)-x_sp0(y)),y,.45))]) for y in (a,b)]; u=unit(P[1]-P[0]); return P[0],u
def aft_axis(a,b): P=[np.array([x_a0(y)-.6*ty.AFT_NOSE,y,float(_z(x_a0(y)-.6*ty.AFT_NOSE,y,.5))]) for y in (a,b)]; return P[0],unit(P[1]-P[0])
# ---------------------------------------------------------------- Krueger flaps: a panel of the lower skin that turns forward round its front edge
def kr_lines(): return (lambda y: le(y)+ty.KRU[0]*_slc(y)),(lambda y: le(y)+ty.KRU[1]*_slc(y))
def kr_poly(a,b,g=0.):
    f,r=kr_lines(); y=np.linspace(a-g,b+g,24); P=np.vstack([np.c_[y,L.t_of(f(y)-g,y,False)],np.c_[y[::-1],L.t_of(r(y[::-1])+g,y[::-1],False)]]); return poly(st(P[:,0],P[:,1]))
def krueger(put,AN,s_,side,W,anim):
    f,r=kr_lines(); uvw=lambda S_,t: L.uv(L.yst(S_,t),t)
    for i,(a,b) in enumerate(KRU):
        n=f'Krueger{i+1}{s_}'; pg=kr_poly(a+.004,b-.004); c=pg.bounds; sg=np.linspace(c[0],c[2],nq(16)); tg=np.linspace(c[1],c[3],nq(12)); o=trim(L.W,sg,tg,pg,uvfn=uvw); o=o if o.N[:,2].mean()<0 else o.flip(); th=.030; i_=o.copy(); i_.P=o.P-o.N*th; q=ring_uv(pg)[0]; P=L.W(q[:,0],q[:,1]); N=fd_normal(L.W,q[:,0],q[:,1]); N=N if N[:,2].mean()<0 else -N; G=np.stack([P,P-N*th],1); e=grid(G,cu=True); m_=G.mean((0,1)); e=e if ((e.P-m_)*e.N).sum(1).mean()>0 else e.flip()
        ys=np.linspace(a+.03,b-.03,nq(12)); hin=lambda y: L.pt(f(y)+.012,y,0.,-.020); A_,B_=hin(a+.05),hin(b-.05); u=unit(B_-A_); put(n,{'paint_wing2':o,'primer_bay':join([i_.flip(),e])},W)
        rib=[]; st_=[]
        for y in np.linspace(a+.14,b-.14,4):                                    # goose-neck hinges and ribs on the inner side
            p0=L.pt(f(y)+.02,y,0.,-th-.01); p1=L.pt(r(y)-.05,y,0.,-th-.012); rib.append(beam(p0,p1,.020,.035,up=(0,0,1))); st_.append(cyl(hin(y)-u*.03,hin(y)+u*.03,.014,n=nq(12)))
        k0,k1=ty.KRU_AT[i] if hasattr(ty,'KRU_AT') else (0,ty.SLAT_DEG[0]); put(n,{'primer_bay':join(rib),'steel':join(st_)},W); anim(n,'rotate',u,A_,'surf/slat-deg',table=([[0,0]] if k0 else [])+[[k0,0],[k1,ty.KRU[2]]])
        # bull nose: folded against the inner side, it swings out to form the round front edge
        if ty.KRU[3] is None: continue
        nb='KruegerNose%d%s'%(i+1,s_); hb=lambda y: L.pt(r(y)-.028,y,0.,-th*.5); ang=np.linspace(-90,90,nq(12)); S=[]
        for y in np.linspace(a+.012,b-.012,nq(10)): h=hb(y); S.append([h+[-.105+.0,0,.052]+np.array([-.036*np.cos(np.radians(v))*1.3,0,.036*np.sin(np.radians(v))]) for v in ang]+[h+[0,0,.030],h+[0,0,.018],h+[-.10,0,.018]])
        m=sweep(np.array(S),None,smooth=50); m=m if m.volume()>0 else m.flip(); put(nb,{'paint_wing2':m},n); h0,h1=hb(a+.05),hb(b-.05); anim(nb,'rotate',unit(h1-h0),h0,'surf/slat-deg',table=[[0,0],[round(k0+.35*(k1-k0),2),0],[k1,ty.KRU[3]]])
KGR=[]                                                                           # groups of panels without a gap between them (the pylons part them)
for _a,_b in KRU:
    if KGR and _a-KGR[-1][1]<.3: KGR[-1]=(KGR[-1][0],_b)
    else: KGR.append((_a,_b))
def kr_bay(put,W,G_):
    """box behind the Krueger flaps: front spar side with ribs, seen through the open slot"""
    f,r=kr_lines(); S=[]; a,b=G_[0]-.01,G_[1]+.01; ys=np.linspace(a,b,nq(30))
    for y in ys: x0,x1=f(y)-.004,r(y)+.004; T=lambda x: float(_z(x,y,1)-_z(x,y,0)); S.append([L.pt(x0,y,0.,-.0),L.pt(x0,y,0.,-min(.10,.42*T(x0))),L.pt(.5*(x0+x1),y,0.,-min(.16,.40*T(.5*(x0+x1)))),L.pt(x1,y,0.,-min(.16,.40*T(x1))),L.pt(x1,y,0.,0.)])
    S=np.array(S); m=sweep(S,None,smooth=30,caps=False,closed=False); c=S.mean((0,1)); m=m if m.N[:,2].mean()<0 else m.flip(); out=[m]
    for i,s in ((0,1),(-1,-1)): e=cap_loop(S[i]); out.append(e if e.N[0][1]*s>0 else e.flip())
    rb=[beam(L.pt(f(y)+.03,y,0.,-.05),L.pt(r(y)-.02,y,0.,-.09),.012,.07,up=(0,0,1)) for y in np.linspace(a+.2,b-.2,nq(9))]; put(W,{'primer_bay':join(out+rb)})
# ---------------------------------------------------------------- flap track fairings
def _mv(ax,piv,ang,mv): R=rot(ax,ang); return lambda P: (np.asarray(P)-piv)@R.T+piv+mv
def pod_turn(i,ka,kd):
    """angles of the moving tail of a track fairing: just steep enough that it hangs below the flap (main and aft element) in every position; ka, kd = shares of the flap's travel aft and down"""
    K=ty.FLAP_RUN; j=ty.TRACK_FLAP[i]; a,b=FLAPS[j][1:3]; A,u=flap_axis(a,b); back=unit(np.cross(u,[0,0,1.])); back=back*np.sign(back[0]); cf=float(te((a+b)/2)-x_sp0((a+b)/2)); two=AFT and W_['flap_kind'][j]>1; Aa,ua=aft_axis(a,b) if two else (None,None); J=canoe(i)[2]; yt=ty.TRACKS[i]; h=.36*ty.TRACK_W[i]; o=[]; n=30
    for k,dg in enumerate(K['deg']):
        g=lambda q: K[q][k]; m=_mv(u,A,g('turn'),back*g('aft')*cf-[0,0,g('down')*cf]); ma=_mv(ua,Aa,g('tab_turn'),back*g('tab_aft')*cf-[0,0,g('tab_down')*cf]) if two else None; L_=[]
        for y in (yt-h,yt,yt+h):
            f=lambda x0,x1: L.pt(np.linspace(x0,x1,n),np.full(n,y),0.); xe,xf=float(te(y)),float(x_fl(y))
            low=[m(f(xf,float(x_a0(y))))]+[m(ma(f(float(x_a0(y)),xe)))] if two else [m(f(xf,xe))]; L_.append((L.pt(np.linspace(xf+.1,xe-.03,40),np.full(40,y),0.,-.004),low))
        def over(t):
            p=_mv(u,J,t,back*g('aft')*cf*ka-[0,0,g('down')*cf*kd]); w=-9.
            for T_,low in L_:
                q=p(T_)
                for l in low:
                    s_=(q[:,0]>l[0,0])&(q[:,0]<l[-1,0])
                    if s_.any(): w=max(w,float((q[s_,2]-np.interp(q[s_,0],l[:,0],l[:,2])).max()))
            return w
        t=float(g('turn'))*.5; e=.005 if k else 1.
        while over(t)>-e*min(k,2) and t<75 and k: t+=.5
        o.append(t if k else 0.)
    return np.maximum.accumulate(np.array(o))
def canoe(i):
    """fixed nose under the wing and a tail piece on the flap; the joint is just ahead of the flap's lower front edge.  returns fixed, moving, joint point"""
    y=ty.TRACKS[i]; x0,x1,w,d=ty.TRF[i],ty.TRX[i],ty.TRACK_W[i],ty.TRACK_D[i]; t=float(te(y)); xj=float(x_fl(y))-.06; m=nq(22); ang=np.linspace(0,np.pi/2,m); half=np.c_[np.cos(ang)**.62,np.sin(ang)**.80]; a_=np.r_[half[:,0],half[::-1][1:,0]]; d_=np.r_[half[:,1],half[::-1][1:,1]]; sg=np.r_[np.ones(m),-np.ones(m-1)]
    zr=float(zte(y))-.10; xm=x0+.55*(xj-x0); zlow=lambda x: float(L.zq(y,min(x,t-.02),0.))
    def width(x): f=np.clip((x-x0)/(xm-x0),0,1); k=np.clip((x-(t-.55))/(x1-t+.55),0,1); return w/2*np.sqrt(np.maximum(1-(1-f)**2.2,0))*(1-.86*k**1.5)
    def belly(x): f=np.clip((x-x0)/(xm-x0),0,1); g=np.sin(.5*np.pi*f)**1.1; k=np.clip((x-xj)/(x1-xj),0,1); zb=zlow(xm)-d; return (zlow(x0)+.0)*(1-g)+(zb+.0)*g+(zr-.05-zb)*k**1.7
    def top(x,yy,mv): lo=np.array([zlow(v) for v in x]) if 0 else L.zq(np.clip(yy,ty.ROOT+.05,None),np.minimum(x,te(yy)-.02),0.); k=np.clip((x-te(yy)+.02)/(x1-t),0,1); return (lo+(.03 if not mv else -.004))*(1-k)+(zr+.05)*k
    def body(X,mv):
        S=[]
        for x in X: h=width(x); Y=y+sg*h*a_; T=top(np.full(len(Y),x),Y,mv); b=np.minimum(belly(x),T-.004); S.append(np.c_[np.full(len(Y),x),Y,T-(T-b)*d_])
        return np.array(S)
    uv=lambda g: g.uv(lambda q: np.c_[(q[:,0]-x0)/(x1-x0),np.clip((q[:,2]-zlow(xm)+d)/1.2,0,1)])
    fx=body(np.r_[x0+(xj-x0)*np.linspace(0,1,nq(30))**1.7],False); mv=body(xj+.014+(x1-xj-.014)*(1-(1-np.linspace(0,1,nq(40)))**1.25),True)
    def close(S,caps):
        m=sweep(S,None,smooth=40,caps=False,closed=True); c=S.mean(1,keepdims=True); m=m if ((m.P-S.reshape(-1,3).mean(0))*m.N)[:,1:].sum(1).mean()>0 else m.flip(); o=[m]
        for e,s in caps: q=cap_loop(S[e]); o.append(q if q.N[0][0]*s>0 else q.flip())
        return o
    f=close(fx,[]); g=close(mv,[(-1,1)]); wl=[]
    for S,e,s in ((fx,-1,1),(mv,0,-1)):                                         # recessed walls at the joint
        E=S[e]; I=E.copy(); I[:,0]-=s*.05; I[:,1]=y+(I[:,1]-y)*.96; r=grid(np.stack([E,I],0),cv=True); r=r if ((r.P-E.mean(0))*r.N)[:,1:].sum(1).mean()<0 else r.flip(); q=cap_loop(I); wl.append((r,q if q.N[0][0]*s>0 else q.flip()))
    return {'paint_wing2':uv(join(f)),'wing_cove':join(wl[0])},{'paint_wing2':uv(join(g)),'wing_cove':join(wl[1])},np.array([xj,y,belly(xj)*.45+zlow(xj)*.55])
def track(i):
    """rail and carriage: seen when the flap is out"""
    y=ty.TRACKS[i]; xj=float(x_fl(y)); z0=float(L.zq(y,xj,0.)); d=ty.TRACK_D[i]; X=np.linspace(max(xj-.55,ty.TRF[i]+.12),xj+.42,nq(18)); Z=z0-.20*d-.32*np.clip((X-xj+.1)/.52,0,2)**2*.28; r=[tube(np.c_[X,np.full(len(X),y+s*.055),Z],.022,nq(10)) for s in (1,-1)]; web=[beam((x,y-.055,z),(x,y+.055,z),.03,.05,up=(0,0,1)) for x,z in zip(X[1::3],Z[1::3])]; return join(r+web)
def slot_parts():
    """openings for a leg with a bogie in the lower skin (x,y): piece carried by the leg, hinged piece outboard of it, piece over the front brace"""
    return {k:Polygon(getattr(ty,n)).buffer(0) for k,n in (('leg','LEGDOOR'),('hinged','HINGED'),('strut','STRUTDOOR')) if hasattr(ty,n)}
def _slot_poly(g=0.):
    q=unary_union([p.buffer(.004) for p in slot_parts().values()]).buffer(.06).buffer(-.12).buffer(.056-g).intersection(sbox(0,Y0+.2,99,99)); q=max(q.geoms,key=lambda k: k.area) if q.geom_type=='MultiPolygon' else q; r=np.array(q.exterior.segmentize(.08).coords)[:-1]; return r
def gear_slot(g=0.):
    """opening for the main leg in the lower skin (x,y)"""
    if hasattr(ty,'LEGDOOR'): return _slot_poly(g)
    x0,x1,yo=ty.GSLOT; x0,x1,yo=x0+g,x1-g,yo-g; return rounded_poly([(x0,Y0+.2),(x1,Y0+.2),(x1,yo),(x0,yo)],[.0,.0,.14,.14],n=8,ne=14)
# ---------------------------------------------------------------- everything of one wing
def build(sc,side):
    s_='R' if side>0 else 'L'; put=lambda n,mats,par=None:[sc.add(n,k,(m if side>0 else m.mirror()),flex(side),parent=par) for k,m in mats.items()]; W='Wing'+s_; hol=[]; AN=[]; lr='r' if side>0 else 'l'; ck=-.45
    [hol.append(le_hole(a,b,ck,ck,gap=.004)) for a,b in SLATS]; [hol.append(kr_poly(a,b,.004)) for a,b in KGR]; bays=BAYS; e_=lambda a,b: (a+(1e-6 if a==YK else 0),b-(1e-6 if b==YK else 0))
    [hol.append(te_hole(*e_(a,b),x_sp0,True)) for a,b in bays]; [hol.append(te_hole(*e_(a,b),x_fl,False,n=80)) for a,b in bays]; [hol.append(te_hole(a,b,x_al,u,gap=.011 if any(0<a-d<.02 or 0<c-b<.02 for _,c,d in FLAPS) else .006)) for _,a,b in AIL for u in (True,False)]
    sl=gear_slot(); y=sl[:,1]; slot=poly(st(y,L.t_of(sl[:,0],y,False))); hol.append(slot)
    ss=np.unique(np.r_[Y0+(ty.S1-Y0)*np.linspace(0,1,nq(26))**1.7,np.linspace(ty.S1,SK-.5,nq(110)),np.linspace(SK-.5,SE-.2,nq(80)),SE-np.array([.2,.15,.11,.08,.055,.035,.02,.01,0])]); t=np.linspace(0,1,nq(46)); t=np.r_[-t[::-1],t[1:]]
    put(W,{'paint_wing':L.skin(ss,t,hol)}); mats={}; merge=lambda d:[mats.setdefault(k,[]).append(m) for k,m in d.items()]
    e=L.W(np.full(41,SE-1e-6),np.linspace(-1,1,41)); mats.setdefault('paint_grey',[]).append((lambda m:m if m.N[0][1]>0 else m.flip())(cap_loop(e[:-1])))
    # fixed leading edges behind the slats
    for i,(a,b) in enumerate(SLATS):
        ys=np.linspace(a-.006,b+.006,nq(14)); P=[]
        for y0 in ys: x,q,_=nose_curve(y0); x,yy=L.skewed(x,y0,ck,le,_slc); P.append(L.pt(x,yy,q))
        m=grid(np.array(P)); merge({'wing_cove':m if m.N[:,0].mean()<0 else m.flip()})
        def lp(y): x,q,_=nose_curve(y); u=np.linspace(-np.sqrt(x_sl(y)-le(y)),np.sqrt(x_su(y)-le(y)),20); return np.r_[x,le(y)+u[1:-1]**2],np.r_[q,(u[1:-1]>=0)*1.],0.
        if i==0 or a>SLATS[i-1][1]+.05: merge({'wing_cove':L.rib(lp,a-.006,ck,le,1,_slc)})
        if i==len(SLATS)-1 or SLATS[i+1][0]>b+.05: merge({'wing_cove':L.rib(lp,b+.006,ck,le,-1,_slc)})
    # rear walls and ribs at the ends of the flap and aileron bays
    for a,b in [(a-.006 if _free(a) else a+1e-6,b+.006 if _free(b) else b-1e-6) for a,b in bays]:
        P=np.array([L.pt(rear_wall(y)[0],y,*rear_wall(y)[1:]) for y in _ys(a,b,nq(40))]); m=sweep_open(P); merge({'wing_cove':m if m.N[:,0].mean()>0 else m.flip()})
    def tl(y): x,q,d=rear_wall(y); u=np.linspace(x_sp0(y),te(y),12); l=np.linspace(te(y),x_fl(y),12); return np.r_[u,l,x[::-1][1:-1]],np.r_[u*0+1,l*0,q[::-1][1:-1]],np.r_[u*0,l*0,d[::-1][1:-1]]
    [merge({'wing_cove':L.rib(tl,a-.006,0,x_sp0,1)}) for a,_ in bays if _free(a)]; [merge({'wing_cove':L.rib(tl,b+.006,0,x_sp0,-1)}) for _,b in bays if _free(b)]; runs,cove,_=hinge_control(L,x_al,None)
    def al(y): x,q,_=cove(y); u=np.linspace(x_al(y),te(y),12); return np.r_[u,u[::-1],x[::-1][1:-1]],np.r_[u*0+1,u*0,q[::-1][1:-1]],0.
    for _,a,b in AIL:
        P=np.array([L.pt(cove(y)[0],y,*cove(y)[1:]) for y in np.linspace(a-.006,b+.006,nq(40))]); m=grid(P); merge({'wing_cove':m if m.N[:,0].mean()>0 else m.flip()}); merge({'wing_cove':L.rib(al,a-.006,0,x_al,1)}); merge({'wing_cove':L.rib(al,b+.006,0,x_al,-1)})
    put(W,{k:join(v) for k,v in mats.items()}); mir=lambda v:np.asarray(v,float)*[1,side,1]
    def anim(node,ty_,ax,piv,prop,**k):
        """right-hand geometry -> for the mirrored side the axis of a rotation flips x,z, the direction of a movement flips y"""
        ax=np.asarray(ax,float); ax=ax if side>0 else ax*([-1,1,-1] if ty_=='rotate' else [1,-1,1]); AN.append(dict(node=node,type=ty_,axis=[round(float(v),6) for v in ax],**(dict(pivot=[round(float(v),4) for v in mir(piv)]) if piv is not None else {}),prop=prop,**k))
    # slats: turn about a line below the wing (track arc)
    for i,(a,b) in enumerate(SLATS):
        n=f'Slat{i+1}{s_}'; put(n,L.loft(slat_runs(),np.linspace(a+.003,b-.003,nq(16)),skew=lambda f:ck,xref=le,scale=_slc),W); ya,yb=a+.1,b-.1; c=float(_slc((a+b)/2)); A_=L.pt(le(ya)+.55*c,ya,0.,c*ty.SLAT_ARC); B=L.pt(le(yb)+.55*c,yb,0.,c*ty.SLAT_ARC); anim(n,'rotate',unit(B-A_)*-1,A_,'surf/slat-deg',factor=1.)
        sl_=[]                                                               # slat tracks in the fixed nose
        for y in (a+.22*(b-a),a+.78*(b-a)): u=unit(B-A_); c_=A_+(B-A_)*((y-ya)/(yb-ya)); r=L.pt(le(y)+.42*c,y,.5)-c_; sl_.append(tube(np.array([c_+rot(u,v)@r for v in np.linspace(0,ty.SLAT_IN,nq(14))]),.020,nq(8)))
        put(n,{'steel':join(sl_)},W)
    if KRU: krueger(put,AN,s_,side,W,anim); [kr_bay(put,W,g_) for g_ in KGR]
    # spoilers and the fixed panels between them
    pn=[(max(a,f0),min(b,f1)) for f0,f1 in ([(FA,FB)] if all(_TCH) else bays) for a,b in zip([FA]+[q[1] for q in SPOIL],[q[0] for q in SPOIL]+[FB]) if min(b,f1)-max(a,f0)>.03]
    for a,b in pn:
        for c,d_ in ([(a,b)] if not a<YK<b else [(a,YK-.004),(YK+.004,b)]):
            if d_-c>.03: put(W,L.loft(spoiler_runs(),np.linspace(c+.004,d_-.004,nq(8)),skew=None))
    for i,(a,b) in enumerate(SPOIL):
        n=f'Spoiler{i+1}{s_}'; put(n,L.loft(spoiler_runs(),np.linspace(a+.004,b-.004,nq(10)),skew=None,xref=x_sp0),W); A_=L.pt(x_sp0(a)+.012,a,1.,.035); B=L.pt(x_sp0(b)+.012,b,1.,.035); anim(n,'rotate',unit(B-A_),A_,f'surf/spoiler-{lr}{i+1}',factor=-1.)
    import geom; q_=geom.Q; geom.Q=max(q_,1.) if q_>.7 else q_; spoiler_bay(sc,put,AN,s_,side,W); geom.Q=q_                              # below 1 the Airbus module leaves out the actuators under the spoilers
    # flaps: turn about the nose of the element while the carriage runs aft and down along the track
    K=ty.FLAP_RUN; f_=K['deg']; tb=lambda v: [[float(x),round(float(y),4)] for x,y in zip(f_,v)]; PR='surf/flap-deg'
    for i,(nm,a,b) in enumerate(FLAPS):
        n='Flap'+nm+s_; sl2=FE[i]>1 and AFT; put(n,L.loft(main_runs(sl2,VN[i]),_ys(a,b,nq(40)),capmat='paint_grey'),W); A_,u=flap_axis(a,b); back=unit(np.cross(u,[0,0,1.])); back=back*np.sign(back[0]); cf=float(te((a+b)/2)-x_sp0((a+b)/2)); anim(n,'rotate',u,A_,PR,table=tb(K['turn'])); anim(n,'translate',back,None,PR,table=tb(np.array(K['aft'])*cf)); anim(n,'translate',[0,0,-1.],None,PR,table=tb(np.array(K['down'])*cf))
        if sl2: na='FlapAft'+nm+s_; put(na,L.loft(aft_runs(),_ys(a,b,nq(40)),capmat='paint_grey'),n); A_,u=aft_axis(a,b); anim(na,'rotate',u,A_,PR,table=tb(K['tab_turn'])); anim(na,'translate',back,None,PR,table=tb(np.array(K['tab_aft'])*cf)); anim(na,'translate',[0,0,-1.],None,PR,table=tb(np.array(K['tab_down'])*cf))
        if VN[i]: nv='FlapFwd'+nm+s_; put(nv,L.loft(vane_runs(),_ys(a,b,nq(40)),capmat='paint_grey'),n); P_=[np.array([float(x_v(y)),y,float(_z(x_v(y),y,0))+.01]) for y in (a,b)]; anim(nv,'rotate',unit(P_[1]-P_[0]),P_[0],PR,table=tb(K['vane_turn'])); anim(nv,'translate',back,None,PR,table=tb(np.array(K['vane_aft'])*cf)); anim(nv,'translate',[0,0,-1.],None,PR,table=tb(np.array(K['vane_down'])*cf))
    # ailerons with their balance tabs
    for nm,a,b in AIL:
        n='Aileron'+nm+s_; tabs=[t for t in TAB if t[0]>=a-.02 and t[1]<=b+.02]; A_,u=hinge_axis(L,x_al,a,b); pr=f"surf/aileron-{lr}-{'in' if nm=='Inbd' else 'out'}"
        x_t=lambda y: te(y)-ty.AIL_TAB*(te(y)-x_al(y)); cuts=[(a+.01,b-.01,False)] if not tabs else [q for q in [(a+.01,tabs[0][0]-.0,False),(max(a+.01,tabs[0][0]+.0),tabs[0][1],True),(tabs[0][1]+.004,b-.01,False)] if q[1]-q[0]>.05]
        for c,d_,tb_ in cuts:
            if not tb_: put(n,L.loft(runs,np.linspace(c,d_,nq(18)),capmat='paint_grey'),W); continue
            put(n,L.loft(cut_runs(runs,x_al,x_t),np.linspace(c,d_,nq(18)),capmat='paint_grey'),W); tr,_,_=hinge_control(L,x_t,None,n_c=8,gap=.004); nt='AileronTab'+nm+s_; put(nt,L.loft(tr,np.linspace(c+.006,d_-.006,nq(16)),capmat='paint_grey'),n); P_,v=hinge_axis(L,x_t,c,d_); anim(nt,'rotate',v,P_,pr,factor=ty.AIL_TAB_GEAR)
        anim(n,'rotate',u,A_,pr,factor=1.)
    # flap track fairings
    for i,yf in enumerate(ty.TRACKS):
        fx_,mv,J=canoe(i); n=f'FlapTrack{i+1}{s_}'; put(W,fx_); put(W,{'steel':track(i)}); put(n,mv,W); a,b=FLAPS[ty.TRACK_FLAP[i]][1:3]; _,u=flap_axis(a,b); back=unit(np.cross(u,[0,0,1.])); back=back*np.sign(back[0]); cf=float(te((a+b)/2)-x_sp0((a+b)/2)); anim(n,'rotate',u,J,PR,table=tb(pod_turn(i,*K['pod']))); anim(n,'translate',back,None,PR,table=tb(np.array(K['aft'])*cf*K['pod'][0])); anim(n,'translate',[0,0,-1.],None,PR,table=tb(np.array(K['down'])*cf*K['pod'][1]))
    for y,x0,x1,w,d in getattr(ty,'OVALS',[]): put(W,{'paint_wing2':oval(y,x0,x1,w,d)})
    return AN
def oval(y,x0,x1,w,d):
    """closed drop-shaped fairing on the lower skin (hinges and drive of a flaperon)"""
    v=np.linspace(0,1,nq(30)); X=x0+(x1-x0)*(.5-.5*np.cos(np.pi*v)); k=np.maximum(np.sin(np.pi*np.clip((X-x0)/(x1-x0),0,1)**.8),0)**.62; a=np.linspace(0,np.pi,nq(22)); G=[]
    for x,q in zip(X,k): Yq=y+w/2*q*np.cos(a); G.append(np.c_[np.full(len(a),x),Yq,L.zq(Yq,np.full(len(a),x),0.)+.012-(d*q+.012)*np.sin(a)**.85])
    m=grid(np.array(G)); m=m if m.N[:,2].mean()<0 else m.flip(); return m.uv(lambda q: np.c_[(q[:,0]-x0)/(x1-x0),np.clip((q[:,1]-y)/w+.5,0,1)])
def cut_runs(runs,xh,xt,L_=None,skin='paint_wing',wall='wing_cove'):
    """section of a control surface whose tail is cut off at xt for a tab: the two skins end there, a hollow wall takes the nose of the tab"""
    nose=runs[3]; _,cv,_=hinge_control(L_ or L,xt,None,gap=.004)
    def up(y): return np.linspace(xh(y),xt(y),9),1.,0.
    def lo(y): return np.linspace(xt(y),xh(y),9),0.,0.
    return [(up,skin,1),(cv,wall,0),(lo,skin,1),nose]
