"""Small exterior hardware of the A330 / A340 / A380 family: antennas, probes, wipers, lights, static wicks, drain masts, cameras, lettering patches.  Shapes of the A350 generator, positions from spots.py."""
import os, importlib.util, numpy as np
from geom import *; import ty, fuselage as fus, wing as W, tail as T, wiper, spots as Q
from fuselage import F,Fx,Ux,xU,phi_at_z,phi_at_y,z_top,z_bot
def load350(name):
    """module of the A350 generator that shares its name with one of this folder"""
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),f'../../../a350-900/model/src/{name}.py'); s=importlib.util.spec_from_file_location('a350_'+name,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
_a=load350('details'); on,side,blade,dome,base=_a.on,_a.side,_a.blade,_a.dome,_a.base
# wipers: plan position on the A350 windshield -> the same place on this one (affine map of three pane corners)
def _wipermap():
    from ty import PANES; q=np.array(PANES[0][1],float); lo0,up0,up1,lo1=q[0],q[1],q[2],q[3]; a=W350; M=np.linalg.solve(np.c_[a,np.ones(3)],np.array([lo0,lo1,up0])); return lambda x,y: tuple(np.array([x,y,1.])@M)
W350=np.array([(1.852,.072),(2.425,1.02),(2.375,.072)])                                                # lower inner, lower outer, upper inner corner of the A350 windshield (plan view)
def xz(x,z,sd): return on(x,float(phi_at_z(x,z,sd)))
def yb(x,y): return on(x,float(phi_at_y(x,y,False)))                                                 # belly point at the lateral distance y
def build(sc):
    add=lambda nd,m,*ms,**k: sc.add(nd,m,join([q for q in ms if q is not None]),**k); FU='Fuselage'; A=[]; Li=[]; X=np.array([1.,0,0]); Y=np.array([0,1.,0]); Z=np.array([0,0,1.]); mp=Q.mp; wh=[]
    # ---- antennas
    for x,p in Q.VHF: wh.append(blade(*on(mp(x),float(p)),.36,.40,.20,.26,.11))
    for x,p,h in Q.SMALL: wh.append(blade(*on(mp(x),float(p)),h,.16,.07,.20,.11))
    for x,p in Q.ATC: wh.append(blade(*on(mp(x),float(p)),.10,.13,.085,.045,.14))
    for x,p in Q.GPS: wh.append(dome(*on(mp(x),float(p)),.105,.06,.022,1.4,sk=.5))
    for x,p in Q.TCAS: wh.append(dome(*on(mp(x),float(p)),.17,.13,.042,1.2,sk=.45))
    x,a,w,h=Q.SAT; wh.append(dome(*on(mp(x),0.),a,w,h,.85,40,sk=.45))
    for x in Q.ADF: wh.append(dome(*on(mp(x),0.),.30,.17,.040,.55,sk=.2))
    wh.append(dome(*on(mp(Q.MARK[0]),180.),.17,.09,.05,1.,sk=.3)); add(FU,'antenna_white',*wh); add(FU,'paint_grey',*[dome(*on(mp(x),180.),.10,.10,.006,.25) for x in Q.RA])
    # ---- probes
    pm=[];pl=[]
    def pitot(x,z,sd,l=.24,h=.13):
        P,t,b,n=xz(x,z,sd); pl.append(base(P,b,t,n,.075,.003,.05)); q=P+n*h; pm.append(blade(P,t,b,n,h,.105,.06,.02,.22,8)); pm.append(revolve(np.array([(-l*.62,.0055),(-l*.62,.0085),(-l*.45,.0115),(l*.1,.0145),(l*.36,.0125),(l*.42,.004)]),nq(18),q,t,crease=30)); pm.append(revolve(np.array([(-l*.62,.0055),(-l*.55,.005)]),12,q,t).flip())
    [pitot(*p) for p in Q.PITOT]
    for x,z,sd in Q.AOA: P,t,b,n=xz(x,z,sd); pl.append(base(P,b,t,n,.085,.0035)); pm.append(revolve(np.array([(-.002,.036),(.010,.034),(.014,.028),(.015,0)]),nq(24),P,n,crease=25)); pm.append(blade(P+n*.012+t*.02,t,b,n,.10,.085,.05,.055,.16,8))
    for x,z,sd in Q.TAT: P,t,b,n=xz(x,z,sd); pl.append(base(P,b,t,n,.055,.003,.035)); pm.append(blade(P,t,b,n,.055,.06,.05,.006,.30,8)); pm.append(revolve(np.array([(-.045,.010),(-.045,.014),(-.02,.0155),(.045,.0145),(.045,.009)]),nq(18),P+n*.062,t,crease=30))
    for x,z,sd in Q.ICE: P,t,b,n=xz(x,z,sd); pl.append(base(P,b,t,n,.045,.003)); pm.append(blade(P,t,b,n,.045,.07,.055,.01,.30,8)); pm.append(cyl(P+n*.04,P+n*.085,.0035,n=10))
    add(FU,'probe_metal',*pm); add(FU,'metal_bare',*pl); wiper.MAP=_wipermap(); q=np.array(ty.PANES[0][1]); wiper.XR=(q[:,0].min()-.35,q[:,0].max()+.35); A+=wiper.build(sc)
    # ---- lights on the fuselage
    lens=lambda P,t,b,n,a,w,h,mat: (add(FU,mat,dome(P,t,b,n,a,w,h,.9,sk=.15)),add(FU,'metal_bare',dome(P,t,b,n,a*1.25,w*1.28,h*.16,.3,sk=.12)))
    for i,(x,p) in enumerate(Q.BEACON): fr=on(mp(x),float(p)); lens(*fr,.095,.062,.085,'light_beacon'); Li.append(dict(name='beacon-'+('bottom' if p==180 else 'top' if i==0 else f'top{i+1}'),type='beacon',pos=fr[0]+fr[3]*.10,dir=fr[3],cone=180,color=[1,.03,.02],intensity=1800,prop='controls/light-beacon',pattern='beacon'))
    P,t,b,n=on(ty.XE-.55,0.); lens(P,t,b,n,.075,.035,.045,'light_white'); Li.append(dict(name='nav-tail',type='nav',pos=P+n*.06,dir=[1,0,0],cone=140,color=[1,.96,.9],intensity=60,prop='controls/light-nav',pattern='steady'))
    P,t,b,n=on(ty.XE-.40,180.); lens(P,t,b,n,.075,.035,.045,'light_strobe'); Li.append(dict(name='strobe-tail',type='strobe',pos=P+n*.06,dir=[1,0,-.1],cone=160,color=[.92,.96,1],intensity=9000,prop='controls/light-strobe',pattern='strobe'))
    eo=max(ty.S.engines,key=lambda e: (abs(e[1])<16)*e[1]); wy=.8*W.YT
    for sd,l in ((1,'right'),(-1,'left')):
        for (x,z),nm,tg,I in ((Q.SCAN[0],'wing-scan',(float(W.le(wy)),sd*wy,.9),6000),(Q.SCAN[1],'engine-scan',(float(eo[0]),sd*abs(eo[1]),eo[2]+.4),3500)):
            P,t,b,n=xz(mp(x),z,sd); add(FU,'metal_bare',base(P,b,t,n,.085,.003)); add(FU,'light_scan',base(P+n*.003,b,t,n,.066,.002)); Li.append(dict(name=f'{nm}-{l}',type='spot',pos=P+n*.05,dir=unit(np.array(tg)-P),cone=24,color=[1,.93,.82],intensity=I,prop='controls/light-wing',pattern='steady'))
    for x,h in Q.DRAIN: P,t,b,n=on(mp(x),180.); add(FU,'probe_metal',blade(P,t,b,n,h,.17,.10,.10,.24,8)); add(FU,'metal_bare',base(P+t*.02,b,t,n,.13,.003,.06))
    P,t,b,n=on(ty.XE-5.2,176.); add(FU,'probe_metal',blade(P,t,b,n,.09,.08,.05,.05,.3,7))
    CAM={}
    if Q.CAMERA:
        xb=9.6 if ty.LONG else 7.4; P,t,b,n=on(xb,180.); add(FU,'antenna_white',dome(P,t,b,n,.16,.10,.075,.8,sk=.5)); add(FU,'lens_clear',dome(P-t*.115+n*.012,-t,b,n,.035,.045,.045)); zf=T.ZF+.86*(T.V1-T.ZF); xl=float(T.vle(zf)); add('Fin','antenna_white',ellipsoid((xl+.10,0,zf),(.24,.085,.075),nq(28),nq(16))); add('Fin','glass_cockpit',ellipsoid((xl-.115,0,zf-.012),(.045,.045,.045),20,12)); CAM=dict(fin=(xl-.2,0,zf),belly=tuple(P+n*.12))
        for nm,x,ys in (('fwd',xb+2.2,(.55,)),('aft',mp(46.5) if ty.LONG else 40.5,(.9,))):                 # lamps that light up the wheels for the cameras
            for y in ys:
                for sd in (1,-1): P,t,b,n=yb(x,sd*y); add(FU,'metal_bare',base(P,b,t,n,.085,.003)); add(FU,'light_scan',base(P+n*.003,b,t,n,.066,.002)); tg=(ty.FDM['nose' if nm=='fwd' else 'main']['axle_extended'][0],sd*(0 if nm=='fwd' else ty.FDM['main']['axle_extended'][1]),ty.FDM['main']['axle_extended'][2]); Li.append(dict(name=f'camera-{nm}-{"right" if sd>0 else "left"}',type='spot',pos=P+n*.05,dir=unit(np.array(tg)-P),cone=50,color=[1,.93,.82],intensity=1500,prop='controls/light-taxi',pattern='steady'))
    # ---- ram-air inlets of the packs in the front of the belly fairing
    for sd in (1,-1):
        x0=ty.BF['x0']+(4.2 if ty.A380 else 2.6); yc,hw=(2.35,.42) if ty.A380 else (1.02,.32); ln=1.9 if ty.A380 else 1.4; dp=.30 if ty.A380 else .22; ph=lambda y,x: float(phi_at_y(x,y,False)); R=[]
        for f in np.linspace(0,1,nq(16)): x=x0+ln*f; w=hw*(.34+.66*f**.8); dep=dp*f**1.35; R.append([Fx(x,ph(yc+q*w,x)*sd)-on(x,ph(yc,x)*sd)[3]*(dep if abs(q)<1 else -.002) for q in (-1,-.999,-.5,0,.5,.999,1)])
        G=np.array(R); m=sweep(G,None,smooth=35,caps=False,closed=False); nrm=on(x0+ln/2,ph(yc,x0+ln/2)*sd)[3]; m=m if (m.N@nrm).mean()>0 else m.flip(); m.P=m.P+nrm*.003; add(FU,'paint_grey',m)
        a=G[-1]; bk=grid(np.stack([a[1:-1]+nrm*.003,a[1:-1]*0+a[[0,2,3,4,6]]+nrm*.035+[.03,0,0]])); bk=bk if bk.N[:,0].mean()<0 else bk.flip(); add(FU,'bay_dark',bk)
        x1=x0+ln-.02; q=[Fx(x1,ph(yc+k*hw,x1)*sd)+nrm*z_ for k,z_ in ((-1.03,0),(1.03,0),(1.,.055),(-1.,.055))]; q2=[Fx(x1+.6,ph(yc+k*hw,x1+.6)*sd)-nrm*.004 for k in (-1,1)]; m=grid(np.array([[q[0],q[3],q2[0]],[q[1],q[2],q2[1]]])); m=m if (m.N@nrm).mean()>0 else m.flip(); add(FU,'paint_grey',m)
    # ---- wing: position lights and strobes in the tip leading edge, landing lights in the root leading edge, static wicks
    e0=(W.SLATS[-1][1]+.10 if not ty.A380 else W.YT-.02-1.0); e1=W.YT-.03 if not ty.LONG else e0+.95; e1=max(e1,e0+.60); e1=min(e1,W.SE-.4)
    for sd,l in ((1,'R'),(-1,'L')):
        mr=(lambda m:m) if sd>0 else (lambda m:m.mirror()); fx=W.flex(sd); wn='Wing'+l; f=lambda k: e0+(e1-e0)*k; rn='right' if sd>0 else 'left'; so=lambda y: float(W.L.s_of(np.array([y]),np.array([.5]))[0])
        def patch(ya,yb,ta,tb,off,n=(18,14)): y=np.linspace(ya,yb,nq(n[0])); t=np.linspace(ta,tb,nq(n[1])); m=surf(lambda S,t: W.L.W(S,t),y,t,eps=1e-4); m=m if (m.N[:,0].mean()<0) else m.flip(); m.P=m.P+m.N*off; return m
        for a,b,ta,tb,o,mt in ((.02,.98,-.155,.17,.0045,'lens_clear'),(.08,.32,-.09,.10,.002,'light_strobe'),(.42,.58,-.09,.10,.002,'light_strobe'),(.66,.92,-.09,.10,.002,'light_green' if sd>0 else 'light_red'),(.04,.96,-.145,.16,.001,'metal_dark')): sc.add(wn,mt,mr(patch(f(a),f(b),ta,tb,o)),fx)
        P=W.L.W(np.array([f(.8)]),np.array([0.]))[0]*[1,sd,1]; Li.append(dict(name='nav-'+rn,type='nav',pos=P+[-.05,sd*.05,0],dir=unit([-1,sd*.9,0]),cone=110,color=[.02,1,.25] if sd>0 else [1,.03,.02],intensity=120,prop='controls/light-nav',pattern='steady'))
        P=W.L.W(np.array([f(.35)]),np.array([0.]))[0]*[1,sd,1]; Li.append(dict(name='strobe-'+rn,type='strobe',pos=P+[-.06,sd*.06,0],dir=unit([-.6,sd,0]),cone=180,color=[.92,.96,1],intensity=14000,prop='controls/light-strobe',pattern='strobe'))
        def disc(y0,t0,ry,rt,off): q=np.linspace(0,2*np.pi,nq(36)+1)[:-1]; pg=Polygon(np.c_[y0+ry*np.cos(q),t0+rt*np.sin(q)]); m=trim(W.L.W,np.linspace(y0-ry*1.01,y0+ry*1.01,nq(9)),np.linspace(t0-rt*1.01,t0+rt*1.01,nq(9)),pg); m=m if m.N[:,0].mean()<0 else m.flip(); m.P=m.P+m.N*off; return m
        def pane(ya,yb,ta,tb,off): pg=Polygon(rrect((ya+yb)/2,(ta+tb)/2*4,yb-ya,(tb-ta)*4,.10,n=6,ne=5)*[1,.25]); m=trim(W.L.W,np.linspace(ya,yb,nq(14)),np.linspace(ta,tb,nq(12)),pg); m=m if m.N[:,0].mean()<0 else m.flip(); m.P=m.P+m.N*off; return m
        y0,y1,nl=Q.LAND; kt=.62 if ty.A380 else 1.; t0,t1=(-.150,.055) if ty.A380 else (-.118,.036); sc.add(wn,'metal_dark',mr(pane(y0,y1,t0,t1,.0015)),fx); sc.add(wn,'lens_clear',mr(pane(y0+.02,y1-.02,t0+.004,t1-.004,.0125)),fx); pts=[((y0+y1)/2-.155,-.042),((y0+y1)/2+.155,-.042)] if nl==2 else [((y0+y1)/2,v) for v in (-.112,-.050,.012)]; sz=(.118,.050) if nl==2 else (.17,.026)
        for i,(y,t) in enumerate(pts): sc.add(wn,'light_reflector',mr(disc(y,t,*sz,.0045)),fx); sc.add(wn,'light_landing' if i<2 else 'light_taxi',mr(disc(y,t,sz[0]*.75,sz[1]*.75,.0075)),fx)
        P=W.L.W(np.array([(y0+y1)/2]),np.array([-.04]))[0]*[1,sd,1]; Li.append(dict(name='landing-'+rn,type='landing',pos=P+[-.10,0,0],dir=unit([-1,sd*.096,-.075]),cone=16,color=[1,.965,.90],intensity=450000,prop='controls/light-landing',pattern='steady'))
        def wick(nd,P,d,f=None): r=revolve(np.array([(-.03,.0),(-.03,.0055),(.02,.0048),(.021,.0026),(.17,.0016),(.171,0)]),8,P,d,crease=25); sc.add(nd,'static_wick',r if sd>0 else r.mirror(),f)
        for nm,a,b in ty.AIL:
            for k in ((.3,.75) if nm!=ty.AIL[-1][0] else (.12,.38,.64,.90)): y=a+(b-a)*k; wick('Aileron'+nm+l,W.L.pt(W.te(y),y,.5)*1.,unit([1,.25,-.02]),f=fx)
        for k in ((.03,.25,.45,.65,.85) if not ty.A380 else (.1,.4,.7)): s=W.YT-.7+(W.SE-W.YT+.5)*k; wick(wn,W.L.pt(W.te(s),s,.5),unit([1,.3,.1]),f=fx)
        H=T.H1; el=[('Elevator'+l,(.52,.62,.72)),('ElevatorOutbd'+l,(.80,.87))] if ty.A380 else [('Elevator'+l,(.55,.66,.77,.86))]
        for nd,ks in el: [wick(nd,T.HL.pt(T.hte(H*k),H*k,.5),unit([1,.1,.0])) for k in ks]
        wick('Stab'+l,T.HL.pt(T.hte(H*.955),H*.955,.5),unit([1,.15,0.])); y=.47*H; x=float(T.hle(y))+.60; P=T.HL.pt(x,y,1.)*[1,sd,1]; sc.add('Stab'+l,'light_logo',base(P+[0,0,.001],Y,X,Z,.075,.003,.05)); zm=T.ZF+.62*(T.V1-T.ZF); Li.append(dict(name='logo-'+rn,type='spot',pos=P+[0,0,.05],dir=unit(np.array([float(T.vle(zm)+T.vte(zm))/2,sd*.2,zm])-P),cone=34,color=[1,.95,.86],intensity=2600,prop='controls/light-logo',pattern='steady'))
    for k in (.86,.92,.98): z=T.ZF+1.4+(T.V1-.12-T.ZF-1.4)*k; r=revolve(np.array([(-.03,.0),(-.03,.0055),(.02,.0048),(.021,.0026),(.17,.0016),(.171,0)]),8,T.FL.pt(T.vte(z),z,.5),unit([1,0,.12]),crease=25); sc.add('Rudder' if k<.95 else 'Fin','static_wick',r)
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
    y0=.47*W.YT; y1=y0+7.2
    def reg(upper):
        def f(u,v,sd): r=u if (sd>0)==upper else 1-u; y=y0+(y1-y0)*r; xm=W.le(y)+(W.te(y)-W.le(y))*.42; return xm+(v-.5)*1.75,y*sd
        return f
    up=[dict(up=True,sides='R',fn=reg(True),rect=dict(R=(0,0,.75,.18)))]; lo=[dict(up=False,sides='L',fn=reg(False),rect=dict(L=(0,.18,.75,.36)))]; ns=dict(R=(0,.40,.18,.44),L=(0,.40,.18,.44))
    def small(y,xf,w,h):
        def f(u,v,sd): r=u if sd>0 else 1-u; yy=y+(r-.5)*w; return xf(yy)+(v-.5)*h,yy*sd
        return f
    put=lambda nd,y,xf,w=.52,h=.085: up.append(dict(up=True,sides='RL',node=nd,fn=small(y,xf,w,h),rect=ns))
    for i,(a,b) in enumerate(W.SPOIL): [put(f'Spoiler{i+1}',a+(b-a)*q,lambda y: .5*(W.x_sp0(y)+W.x_sp1(y))) for q in (.27,.73)]
    for nm,a,b in ty.FLAPS: [put('Flap'+nm,y,lambda y: W.te(y)-.30) for y in np.arange(a+.9,b-.5,1.9)]
    for nm,a,b in ty.AIL: [put('Aileron'+nm,a+(b-a)*q,lambda y: W.te(y)-.26,.48,.08) for q in (.3,.75)]
    for i,(a,b) in enumerate(ty.DROOPS): [put('DroopNose'+('' if i==0 else str(i+1)),a+(b-a)*q,lambda y: W.x_su(y)-.16) for q in (.3,.75)]
    for i,(a,b) in enumerate(W.SLATS): put(f'Slat{i+1}',(a+b)/2,lambda y: W.x_su(y)-.13,.48,.08)
    return up,lo
