"""Small exterior hardware of the Boeing types: antennas, probes, wipers, vortex generators, tail skid, lights, static wicks, drain masts, lettering patches (places: SPOTS in the type file).
Generator of ../../airbus/model/details.py; helpers for blades and domes from the A350."""
import numpy as np
from geom import *; import kit, ty, fuselage as fus, wing as W, tail as T, spots as Q
from fuselage import F,Fx,Ux,xU,phi_at_z,phi_at_y,z_top,z_bot
load350=kit.a350; wiper=load350('wiper')
_ls0=wiper.least_squares
def _ls(res,x0,**k):
    """the wiper's own solution; when it ends in a wrong corner, once more from step to step of the sweep"""
    r=_ls0(res,x0,**k)
    if np.abs(r.fun).max()<6.: return r
    n=len(x0)//3; m=len(r.fun)//n; x=np.zeros(3*n)
    for i in range(n):
        def f(v): y=x.copy(); y[3*i:3*i+3]=v; return res(y)[m*i:m*i+m]
        x[3*i:3*i+3]=_ls0(f,x[3*i-3:3*i] if i else np.zeros(3),diff_step=1e-4,x_scale=[1.,1.,4.],max_nfev=40).x
    q=_ls0(res,x,**k); return q if q.cost<r.cost else r
wiper.least_squares=_ls
_a=load350('details'); on,side,blade,dome,base=_a.on,_a.side,_a.blade,_a.dome,_a.base
# wipers: plan position on the A350 windshield -> the same place on this one (affine map of three pane corners)
def _wipermap():
    from ty import PANES; q=np.array(PANES[0],float)[:,:2]; lo0,up0,up1,lo1=q[0],q[1],q[2],q[3]; a=W350; M=np.linalg.solve(np.c_[a,np.ones(3)],np.array([lo0,lo1,up0])); wx=getattr(ty,'WIPER_X',0.); return lambda x,y: tuple(np.array([x,y,1.])@M+[wx*np.clip((y-.2)/.2,0,1),0.])            # WIPER_X: parked blade that far up the glass
W350=np.array([(1.852,.072),(2.425,1.02),(2.375,.072)])                                                # lower inner, lower outer, upper inner corner of the A350 windshield (plan view)
def xz(x,z,sd): return on(x,float(phi_at_z(x,z,sd)))
def yb(x,y): return on(x,float(phi_at_y(x,y,False)))                                                 # belly point at the lateral distance y
def build(sc):
    add=lambda nd,m,*ms,**k: sc.add(nd,m,join([q for q in ms if q is not None]),**k); FU='Fuselage'; A=[]; Li=[]; X=np.array([1.,0,0]); Y=np.array([0,1.,0]); Z=np.array([0,0,1.]); mp=Q.mp; wh=[]
    # ---- antennas
    for x,p in Q.VHF: wh.append(blade(*on(mp(x),float(p)),.36,.40,.20,.26,.11))
    for x,p,h in Q.SMALL: wh.append(blade(*on(mp(x),float(p)),h,.16,.07,.20,.11))
    for x,p in Q.GPS: wh.append(dome(*on(mp(x),float(p)),.105,.06,.022,1.4,sk=.5))
    for x,p in Q.TCAS: wh.append(dome(*on(mp(x),float(p)),.17,.13,.042,1.2,sk=.45))
    for x in Q.ADF: wh.append(dome(*on(mp(x),0.),.34,.21,.045,.5,sk=.1))
    wh.append(dome(*on(mp(Q.MARK[0]),180.),.17,.09,.05,1.,sk=.3)); wh+=[dome(*on(mp(x),float(p)),l_/2,w_/2,h_,.55,40,sk=.16) for x,p,l_,w_,h_ in getattr(Q,'SATCOM',[])]; add(FU,'antenna_white',*wh); add(FU,'paint_grey',*[dome(*on(mp(x),180.),.10,.10,.006,.25) for x in Q.RA])
    # ---- probes
    pm=[];pl=[]
    def pitot(x,z,sd,l=.24,h=.13):
        P,t,b,n=xz(x,z,sd); pl.append(base(P,b,t,n,.075,.003,.05)); q=P+n*h; pm.append(blade(P,t,b,n,h,.105,.06,.02,.22,8)); pm.append(revolve(np.array([(-l*.62,.0055),(-l*.62,.0085),(-l*.45,.0115),(l*.1,.0145),(l*.36,.0125),(l*.42,.004)]),nq(18),q,t,crease=30)); pm.append(revolve(np.array([(-l*.62,.0055),(-l*.55,.005)]),12,q,t).flip())
    [pitot(*p) for p in Q.PITOT]
    for x,z,sd in Q.AOA: P,t,b,n=xz(x,z,sd); pl.append(base(P,b,t,n,.085,.0035)); pm.append(revolve(np.array([(-.002,.036),(.010,.034),(.014,.028),(.015,0)]),nq(24),P,n,crease=25)); pm.append(blade(P+n*.012+t*.02,t,b,n,.10,.085,.05,.055,.16,8))
    for x,z,sd in Q.TAT: P,t,b,n=xz(x,z,sd); pl.append(base(P,b,t,n,.055,.003,.035)); pm.append(blade(P,t,b,n,.055,.06,.05,.006,.30,8)); pm.append(revolve(np.array([(-.045,.010),(-.045,.014),(-.02,.0155),(.045,.0145),(.045,.009)]),nq(18),P+n*.062,t,crease=30))
    for sd in ((1,-1) if Q.FEEL else ()):                                     # pitot probes of the elevator feel on the sides of the fin
        z=T.ZF+Q.FEEL; x=float(T.vle(z))+.62; P=T.FL.pt(np.array([x]),np.array([z]),np.array([1. if sd<0 else 0.]))[0]; P=P if P[1]*sd>0 else P*[1,-1,1]; q=P+Y*sd*.11; sc.add('Fin','probe_metal',join([blade(P,X,Z,Y*sd,.11,.085,.05,.02,.22,8),revolve(np.array([(-.14,.0055),(-.14,.0085),(-.10,.0110),(.02,.0135),(.08,.0115),(.095,.004)]),nq(18),q,X,crease=30)]))
    for x,z in Q.NOSE_VG:                                                    # small plates below the windscreen: quieter flow over the side windows
        for sd in (1,-1): P,t,b,n=xz(x,z,sd); d=unit(t+b*sd*-.30); pl.append(prism([(-.045,0),(.045,0),(.036,.020),(-.012,.022)],-.0012,.0012,o=P,ex=d,ey=n,ez=np.cross(d,n)))
    add(FU,'probe_metal',*pm); add(FU,'metal_bare',*pl); wiper.MAP=_wipermap(); q=np.array(ty.PANES[0]); wiper.XR=(q[:,0].min()-.35,q[:,0].max()+.35); A+=wiper.build(sc)
    # ---- lights on the fuselage
    lens=lambda P,t,b,n,a,w,h,mat: (add(FU,mat,dome(P,t,b,n,a,w,h,.9,sk=.15)),add(FU,'metal_bare',dome(P,t,b,n,a*1.25,w*1.28,h*.16,.3,sk=.12)))
    for i,(x,p) in enumerate(Q.BEACON): fr=on(mp(x),float(p)); lens(*fr,.095,.062,.085,'light_beacon'); Li.append(dict(name='beacon-'+('bottom' if p==180 else 'top' if i==0 else f'top{i+1}'),type='beacon',pos=fr[0]+fr[3]*.10,dir=fr[3],cone=180,color=[1,.03,.02],intensity=1800,prop='controls/light-beacon',pattern='beacon'))
    if Q.TAIL_LIGHT[0]: P,t,b,n=on(*Q.TAIL_LIGHT[0]); lens(P,t,b,n,.075,.035,.045,'light_white'); Li.append(dict(name='nav-tail',type='nav',pos=P+n*.06,dir=[1,0,0],cone=140,color=[1,.96,.9],intensity=60,prop='controls/light-nav',pattern='steady'))
    P,t,b,n=on(*Q.TAIL_LIGHT[1]) if len(Q.TAIL_LIGHT[1])==2 else (np.array(Q.TAIL_LIGHT[1],float),Y,np.cross(Y,X)*-1.,X); lens(P,t,b,n,.075,.035,.045,'light_strobe'); Li.append(dict(name='strobe-tail',type='strobe',pos=P+n*.06,dir=[1,0,-.1],cone=160,color=[.92,.96,1],intensity=9000,prop='controls/light-strobe',pattern='strobe'))
    eo=max(ty.S.engines,key=lambda e: e[1]); wy=.6*W.YT
    for sd,l in ((1,'right'),(-1,'left')):
        for x,z in Q.SCAN: P,t,b,n=xz(x,z,sd); add(FU,'metal_bare',base(P,b,t,n,.085,.003)); add(FU,'light_scan',base(P+n*.003,b,t,n,.066,.002)); Li.append(dict(name=f'wing-scan-{l}',type='spot',pos=P+n*.05,dir=unit(np.array([float(W.le(wy))-.3,sd*wy,.1])-P),cone=26,color=[1,.93,.82],intensity=5000,prop='controls/light-wing',pattern='steady'))
    for x,h in Q.DRAIN: P,t,b,n=on(mp(x),180.); add(FU,'probe_metal',blade(P,t,b,n,h,.17,.10,.10,.24,8)); add(FU,'metal_bare',base(P+t*.02,b,t,n,.13,.003,.06))
    if ty.APU_IN: x,z,_,_,sd=ty.APU_IN; sd=1 if sd=='R' else -1; P,t,b,n=xz(x-.62,z+.05,sd); add(FU,'probe_metal',blade(P,t,b,n,.12,.15,.08,.05,.05,7))                                                   # flow guide ahead of the air inlet of the APU
    if Q.SKID: x,l_,w_,h_=Q.SKID; P,t,b,n=on(x,180.); add(FU,'paint_grey',dome(P,t,b,n,l_/2,w_/2,h_,.55,40,sk=.15)); add(FU,'steel',prism([(-l_*.30,h_*.93),(l_*.30,h_*.93),(l_*.36,h_*1.06),(l_*.10,h_*1.16),(-l_*.22,h_*1.12)],-w_*.26,w_*.26,o=P,ex=t,ey=n,ez=np.cross(t,n),bev=.006)); add(FU,'rubber_seal',base(P,b,t,n,l_*.55,.004,w_*.60))       # tail skid with its shoe
    CAM={}
    for sd,l in (((1,'R'),(-1,'L')) if Q.RETR else ()):                      # retractable landing lights: flush in the fairing, turned down and forward when out
        x,y=Q.RETR; P,t,b,n=yb(x,sd*y); nd='LandingLightRetr'+l; h0=P-t*.10-n*.012; m=[('metal_bare',join([base(P-n*.052,t,b,n,.098,.010),revolve(np.array([(-.050,.098),(0,.098),(.001,.094),(-.002,.086),(-.044,.080)]),nq(36),P,n,crease=30)])),('gear_dark',revolve(np.array([(-.052,.03),(-.05,.075),(-.02,.092),(0,.092)]),nq(26),P-n*.012,n,crease=30)),('light_reflector',base(P-n*.044,t,b,n,.080,.003)),('light_landing_retr_'+l.lower(),base(P-n*.041,t,b,n,.066,.004)),('lens_clear',base(P-n*.006,t,b,n,.086,.003))]; [sc.add(nd,k,q,parent=FU) for k,q in m]
        ax=np.cross(n,-t); ax=unit(ax); rn='right' if sd>0 else 'left'; A.append(dict(node=nd,type='rotate',axis=[round(float(v),6) for v in ax],pivot=[round(float(v),4) for v in h0],prop='controls/light-landing',table=[[0,0],[1,86]]))
        Li.append(dict(name='landing-retr-'+rn,type='landing',pos=P+n*.13-t*.12,dir=unit([-1,sd*.03,-.10]),cone=16,color=[1,.965,.90],intensity=300000,prop='controls/light-landing',pattern='steady'))
    # ---- ram-air inlets of the packs in the front of the belly fairing
    for sd in (1,-1):
        x0,yc,hw,ln,dp=Q.PACK; ph=lambda y,x: float(phi_at_y(x,y,False)); R=[]
        for f in np.linspace(0,1,nq(16)): x=x0+ln*f; w=hw*(.34+.66*f**.8); dep=dp*f**1.35; R.append([Fx(x,ph(yc+q*w,x)*sd)-on(x,ph(yc,x)*sd)[3]*(dep if abs(q)<1 else -.002) for q in (-1,-.999,-.5,0,.5,.999,1)])
        G=np.array(R); m=sweep(G,None,smooth=35,caps=False,closed=False); nrm=on(x0+ln/2,ph(yc,x0+ln/2)*sd)[3]; m=m if (m.N@nrm).mean()>0 else m.flip(); m.P=m.P+nrm*.003; pm=getattr(ty,'PACK_MAT','paint_grey'); add(FU,pm,m)
        a=G[-1]; bk=grid(np.stack([a[1:-1]+nrm*.003,a[0]+(a[6]-a[0])*np.array([.0005,.25,.5,.75,.9995])[:,None]+nrm*.035+[.03,0,0]])); bk=bk if bk.N[:,0].mean()<0 else bk.flip(); add(FU,'bay_dark',bk)
        x1=x0+ln-.02; q=[Fx(x1,ph(yc+k*hw,x1)*sd)+nrm*z_ for k,z_ in ((-1.03,0),(1.03,0),(1.,.055),(-1.,.055))]; q2=[Fx(x1+.6,ph(yc+k*hw,x1+.6)*sd)-nrm*.004 for k in (-1,1)]; m=grid(np.array([[q[0],q[3],q2[0]],[q[1],q[2],q2[1]]])); m=m if (m.N@nrm).mean()>0 else m.flip(); add(FU,pm,m)
    # ---- wing: position lights and strobes in the tip leading edge, landing lights in the root leading edge, static wicks
    e0,em,e1=Q.NAV
    for sd,l in ((1,'R'),(-1,'L')):
        mr=(lambda m:m) if sd>0 else (lambda m:m.mirror()); fx=W.flex(sd); wn='Wing'+l; f=lambda k: e0+(e1-e0)*k; rn='right' if sd>0 else 'left'; so=lambda y: float(W.L.s_of(np.array([y]),np.array([.5]))[0])
        def patch(ya,yb,ta,tb,off,n=(44,34)): y=np.linspace(ya,yb,nq(n[0])); t=np.linspace(ta,tb,nq(n[1])); m=surf(lambda S,t: W.L.W(S,t),y,t,eps=1e-4); m=m if (m.N[:,0].mean()<0) else m.flip(); m.P=m.P+m.N*off; return m
        for a,b,ta,tb,o,mt in ((e0,e1,-.20,.21,.0065,'lens_clear'),(e0+.05,em-.05,-.11,.12,.0035,'light_strobe'),(em+.04,e1-.05,-.11,.12,.0035,'light_green' if sd>0 else 'light_red'),(e0+.015,e1-.015,-.19,.20,.002,'metal_dark')): sc.add(wn,mt,mr(patch(a,b,ta,tb,o)),fx)
        P=W.L.W(np.array([.5*(em+e1)]),np.array([0.]))[0]*[1,sd,1]; Li.append(dict(name='nav-'+rn,type='nav',pos=P+[-.05,sd*.05,0],dir=unit([-1,sd*.9,0]),cone=110,color=[.02,1,.25] if sd>0 else [1,.03,.02],intensity=120,prop='controls/light-nav',pattern='steady'))
        P=W.L.W(np.array([.5*(e0+em)]),np.array([0.]))[0]*[1,sd,1]; Li.append(dict(name='strobe-'+rn,type='strobe',pos=P+[-.06,sd*.06,0],dir=unit([-.6,sd,0]),cone=180,color=[.92,.96,1],intensity=14000,prop='controls/light-strobe',pattern='strobe'))
        s_=e0+.10; P=W.L.pt(W.te(s_),s_,.5)*1.; h=revolve(np.array([(-.16,.004),(-.12,.020),(-.02,.030),(.02,.030)]),nq(22),P,X,crease=30); sc.add(wn,'paint_grey',mr(h),fx); sc.add(wn,'light_white',mr(ellipsoid(P+X*.02,(.026,.028,.028),nq(18),nq(10))),fx); Li.append(dict(name='nav-aft-'+rn,type='nav',pos=P*[1,sd,1]+[.06,0,0],dir=[1,0,0],cone=140,color=[1,.96,.9],intensity=60,prop='controls/light-nav',pattern='steady'))              # white light at the rear edge of the wing tip
        def disc(y0,t0,ry,rt,off): q=np.linspace(0,2*np.pi,nq(36)+1)[:-1]; pg=Polygon(np.c_[y0+ry*np.cos(q),t0+rt*np.sin(q)]); m=trim(W.L.W,np.linspace(y0-ry*1.01,y0+ry*1.01,nq(9)),np.linspace(t0-rt*1.01,t0+rt*1.01,nq(9)),pg); m=m if m.N[:,0].mean()<0 else m.flip(); m.P=m.P+m.N*off; return m
        def pane(ya,yb,ta,tb,off): pg=Polygon(rrect((ya+yb)/2,(ta+tb)/2*4,yb-ya,(tb-ta)*4,.10,n=6,ne=5)*[1,.25]); m=trim(W.L.W,np.linspace(ya,yb,nq(14)),np.linspace(ta,tb,nq(12)),pg); m=m if m.N[:,0].mean()<0 else m.flip(); m.P=m.P+m.N*off; return m
        y0,y1,t0,t1=Q.LAND; sc.add(wn,'metal_dark',mr(pane(y0,y1,t0,t1,.0015)),fx); sc.add(wn,'lens_clear',mr(pane(y0+.015,y1-.015,t0+.004,t1-.004,.012)),fx); tm=.5*(t0+t1)-.006; ys=(y0+.27*(y1-y0),y0+.73*(y1-y0))
        for y,mt in zip(ys,('light_turnoff_'+rn[0],'light_landing')): sc.add(wn,'light_reflector',mr(disc(y,tm,.115,.058,.0045)),fx); sc.add(wn,mt,mr(disc(y,tm,.088,.044,.0075)),fx)
        P=W.L.W(np.array([ys[1]]),np.array([tm]))[0]*[1,sd,1]; Li.append(dict(name='landing-'+rn,type='landing',pos=P+[-.10,0,0],dir=unit([-1,sd*getattr(ty,'LAND_OUT',.02),-.075]),cone=16,color=[1,.965,.90],intensity=450000,prop='controls/light-landing',pattern='steady'))
        P=W.L.W(np.array([ys[0]]),np.array([tm]))[0]*[1,sd,1]; Li.append(dict(name='turnoff-'+rn,type='turnoff',pos=P+[-.10,sd*.05,0],dir=unit([-1,sd*.95,-.16]),cone=58,color=[1,.965,.90],intensity=45000,prop='controls/light-turnoff',pattern='steady'))
        a_,b_,nv,cv_=Q.WING_VG or (0,0,0,0)                                               # vortex generators on the outer wing
        for k,y in enumerate(np.linspace(a_,b_,nv)): x=float(W.le(y)+cv_*(W.te(y)-W.le(y))); P=W.L.pt(x,y,1.)*1.; d=unit(np.array([1.,.33,0.])); n=np.array([0,0,1.]); sc.add(wn,'metal_bare',mr(prism([(-.045,-.004),(.045,-.004),(.036,.024),(-.010,.026)],-.0013,.0013,o=P,ex=d,ey=n,ez=np.cross(d,n))),fx)
        def wick(nd,P,d,f=None): r=revolve(np.array([(-.03,.0),(-.03,.0055),(.02,.0048),(.021,.0026),(.17,.0016),(.171,0)]),8,P,d,crease=25); sc.add(nd,'static_wick',r if sd>0 else r.mirror(),f)
        for nm,a,b in ty.AIL:
            for k in ((.3,.75) if nm!=ty.AIL[-1][0] else (.12,.38,.64,.90)): y=a+(b-a)*k; wick('Aileron'+nm+l,W.L.pt(W.te(y),y,.5)*1.,unit([1,.25,-.02]),f=fx)
        for k in (.06,.50,.66,.80,.93): s=W.YT-1.2+(W.SE-W.YT+1.2)*k; wick(wn,W.L.pt(W.te(s),s,.5),unit([1,.3,.1]),f=fx)
        H=T.H1; el=[('Elevator'+l,(.52,.63,.74,.81))]
        for nd,ks in el: [wick(nd,T.HL.pt(T.hte(H*k),H*k,.5),unit([1,.1,.0])) for k in ks]
        wick('Stab'+l,T.HL.pt(T.hte(H*.955),H*.955,.5),unit([1,.15,0.])); y=.47*H; x=float(T.hle(y))+.60; P=T.HL.pt(x,y,1.)*[1,sd,1]; sc.add('Stab'+l,'light_logo',base(P+[0,0,.001],Y,X,Z,.075,.003,.05)); zm=T.ZF+.62*(T.V1-T.ZF); Li.append(dict(name='logo-'+rn,type='spot',pos=P+[0,0,.05],dir=unit(np.array([float(T.vle(zm)+T.vte(zm))/2,sd*.2,zm])-P),cone=34,color=[1,.95,.86],intensity=2600,prop='controls/light-logo',pattern='steady'))
    for k in (.62,.76,.90): z=T.ZF+(T.V1-T.ZF)*k; r=revolve(np.array([(-.03,.0),(-.03,.0055),(.02,.0048),(.021,.0026),(.17,.0016),(.171,0)]),8,T.FL.pt(T.vte(z),z,.5),unit([1,0,.12]),crease=25); sc.add('Rudder' if z<ty.S.v['hinge'][-1][1]-.12 else 'Fin','static_wick',r)
    if str(ty.T).startswith('b737'): Li.append(dict(name='wheel-well',type='spot',pos=np.array([19.69,0,-1.15]),dir=np.array([0,0,-1.]),cone=140,color=[1,.93,.82],intensity=260,prop='b/x/light-wheel-well',pattern='steady'))      # lamp of the open main wheel well
    # ---- air inlet door of the APU
    if ty.APU_IN: A.append(fus.apu_door())
    # ---- lettering on the wing: patches with their own (never mirrored) picture coordinates
    up,lo=decal_regions()
    for reg in up+lo:
        for sd,l in ((1,'R'),(-1,'L')):
            if l not in reg['sides']: continue
            u=np.linspace(0,1,nq(40)); v=np.linspace(0,1,nq(16)); fn=reg['fn']; nd=reg.get('node','Wing')+l
            def G(U,V): x,y=fn(U,V,sd); return W.L.pt(x,np.abs(y),np.full(np.shape(x),1. if reg['up'] else 0.))*np.array([1,sd,1])
            UU,VV=np.meshgrid(u,v,indexing='ij'); P=G(UU,VV); N=np.cross(G(UU+1e-3,VV)-P,G(UU,VV+1e-3)-P); N=unit(N); N=N if (N[...,2].mean()>0)==reg['up'] else -N; r=reg['rect'][l]; m=grid(P+N*.0022,N=N,uv=np.stack([r[0]+(r[2]-r[0])*UU,r[1]+(r[3]-r[1])*VV],-1)); f=m.P[m.F]; q=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
            if (q[:,2].mean()>0)!=reg['up']: m.F=m.F[:,::-1]
            sc.add(nd,'decals',m,W.flex(sd))
    build.cam=CAM; return A,Li
def decal_regions():
    """areas for the lettering: fn(u,v,side) -> (x,y); registration on top of the right and below the left wing, "no step" rows on the moving surfaces"""
    y0=.47*W.YT; y1=y0+4.9
    def reg(upper):
        def f(u,v,sd): r=u if (sd>0)==upper else 1-u; y=y0+(y1-y0)*r; xm=W.le(y)+(W.te(y)-W.le(y))*.42; return xm+(v-.5)*1.19,y*sd
        return f
    up=[dict(up=True,sides='R',fn=reg(True),rect=dict(R=(0,0,.75,.18)))]; lo=[dict(up=False,sides='L',fn=reg(False),rect=dict(L=(0,.18,.75,.36)))]; ns=dict(R=(0,.40,.18,.44),L=(0,.40,.18,.44))
    def small(y,xf,w,h):
        def f(u,v,sd): r=u if sd>0 else 1-u; yy=y+(r-.5)*w; return xf(yy)+(v-.5)*h,yy*sd
        return f
    put=lambda nd,y,xf,w=.42,h=.069: up.append(dict(up=True,sides='RL',node=nd,fn=small(y,xf,w,h),rect=ns))
    for i,(a,b) in enumerate(W.SPOIL): [put(f'Spoiler{i+1}',a+(b-a)*q,lambda y: .5*(W.x_sp0(y)+W.x_sp1(y))) for q in (.27,.73)]
    for i,(nm,a,b) in enumerate(ty.FLAPS): [put(('FlapAft' if W.FE[i]>1 and W.AFT else 'Flap')+nm,y,lambda y: W.te(y)-.22) for y in np.arange(a+.7,b-.4,1.5)]
    for nm,a,b in ty.AIL: [put('Aileron'+nm,a+(b-a)*q,lambda y: W.x_al(y)+.10,.40,.066) for q in (.3,.75)]
    for i,(a,b) in enumerate(ty.DROOPS): [put('DroopNose'+('' if i==0 else str(i+1)),a+(b-a)*q,lambda y: W.x_su(y)-.16) for q in (.3,.75)]
    for i,(a,b) in enumerate(W.SLATS): put(f'Slat{i+1}',(a+b)/2,lambda y: W.x_su(y)-.11,.40,.066)
    return up,lo
