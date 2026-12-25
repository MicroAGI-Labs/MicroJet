"""Small exterior hardware: antennas, probes, wipers, light lenses, static wicks, drain masts, cameras, decal patches (positions: AC sheets 2-10-0, 2-11-0)."""
import numpy as np
from geom import *; import fuselage as fus, wing as W, tail as T, wiper, variant as V
from fuselage import F,Fx,Ux,xU,phi_at_z,phi_at_y,z_top,z_bot
def on(x,phi):
    """point and frame on the fuselage: P, t (aft), b (around, + right/down), n (out)"""
    P=Fx(x,phi); e=1e-3; t=unit(Fx(x+e,phi)-P); b=Fx(x,phi+.05)-P; b=unit(b-(b@t)*t); n=np.cross(b,t); n=n if n@np.array([0,np.sin(np.radians(phi)),np.cos(np.radians(phi))])>0 else -n; return P,t,np.cross(n,t),n
def side(x,z,sd): return on(x,float(phi_at_z(x,z,sd)))
def blade(P,t,b,n,h,c0,c1,sw,th=.10,ns=9):
    """blade antenna: tapered swept airfoil with rounded tip"""
    u=np.linspace(0,1,nq(14)); X=np.r_[u**1.6,u[::-1][1:-1]**1.6]; Y=.5*th*np.r_[1.,-1.][np.r_[np.zeros(len(u),int),np.ones(len(u)-2,int)]]*(2.969*np.sqrt(X)-1.26*X-3.516*X**2+2.843*X**3-1.036*X**4); S=[]
    for f in np.r_[np.linspace(0,.86,ns-4),.93,.97,.99,1.]: k=1. if f<.86 else np.sqrt(max(0,1-((f-.86)/.14)**2))*.97+.03; c=(c0+(c1-c0)*f); S.append(P-n*.004+np.outer(sw*f-c0*.4+c*(.5-.5*k)+X*c*k,t)+np.outer(Y*c*(.35+.65*k),b)+n*h*f)
    m=sweep(np.array(S),None,smooth=50,caps=True); return m if m.volume()>0 else m.flip()
def dome(P,t,b,n,a,w,h,e=1.,k=28,sk=.0):
    """teardrop dome (superellipse plan)"""
    r=np.linspace(0,1,nq(9)); th=np.linspace(0,2*np.pi,nq(k)+1)[:-1]; R,H=np.meshgrid(np.sin(r*np.pi/2),th,indexing='ij'); X=R*np.cos(H); X=np.where(X>0,X*(1+sk),X); G=P-n*.003+(X*a)[...,None]*t+(R*np.sin(H)*w)[...,None]*b+((np.clip(1-R**2,0,1)**(.5*e))*h)[...,None]*n; m=grid(G,cv=True); return m if (m.N.mean(0)@n)>0 else m.flip()
def base(P,b,t,n,r,h=.004,r2=None): o=[(r*np.cos(a),(r2 or r)*np.sin(a)) for a in np.linspace(0,2*np.pi,nq(28)+1)[:-1]]; return prism(o,-.004,h,o=P,ex=t,ey=np.cross(n,t),ez=n,bev=.0015)
def build(sc):
    add=lambda nd,m,*ms,**k: sc.add(nd,m,join([q for q in ms if q is not None]),**k); FU='Fuselage'; A=[]; Li=[]; X=np.array([1.,0,0]); Y=np.array([0,1.,0]); Z=np.array([0,0,1.])
    # ---- antennas
    wh=[]
    for x,h,c0,c1,sw in ((18.0,.36,.40,.20,.26),(39.1,.36,.40,.20,.26),(52.45,.24,.16,.07,.20)): wh.append(blade(*on(x,0.),h,c0,c1,sw,.11))
    wh.append(blade(*on(16.2,180.),.36,.40,.20,.26,.11))
    for x in (11.0,14.7): wh.append(blade(*on(x,180.),.10,.13,.085,.045,.14))
    for x,y in ((8.0,-3.),(8.6,3.)): wh+=[dome(*on(x,y),.105,.06,.022,1.4,sk=.5),]
    for x,p in ((10.4,0.),(12.4,0.),(9.7,180.),(13.1,180.)): wh.append(dome(*on(x,p),.17,.13,.042,1.2,sk=.45))
    wh.append(dome(*on(13.5,0.),.24,.13,.07,1.,sk=.35)); wh.append(dome(*on(15.6,0.),.52,.24,.155,.85,40,sk=.45))
    for x in (28.5,29.9): wh.append(dome(*on(x,0.),.27,.17,.035,.55,sk=.2))
    wh.append(dome(*on(19.0,180.),.15,.08,.05,1.,sk=.3)); add(FU,'antenna_white',*wh)
    ra=[dome(*on(x,180.),.10,.10,.006,.25) for x in (9.95,10.6,11.5,12.5,13.15,13.9)]; add(FU,'paint_grey',*ra)
    # ---- probes (plates + bodies)
    pm=[];pl=[]
    def pitot(x,z,sd,l=.20,h=.13):
        P,t,b,n=side(x,z,sd); pl.append(base(P,b,t,n,.075,.003,.05)); q=P+n*h; pm.append(blade(P,t,b,n,h,.105,.06,.02,.22,8)); pm.append(revolve(np.array([(-l*.62,.0055),(-l*.62,.0085),(-l*.45,.0115),(l*.1,.0145),(l*.36,.0125),(l*.42,.004)]),nq(18),q,t,crease=30))
        pm.append(revolve(np.array([(-l*.62,.0055),(-l*.55,.005)]),12,q,t).flip())
    pitot(1.83,-.57,-1); pitot(1.83,-.57,1); pitot(1.83,-.85,-1,.24,.115); pitot(1.86,-.85,1,.24,.115); pitot(2.02,-1.10,1,.24,.115)
    for sd,z in ((-1,-1.57),(1,-1.57),(1,-1.30)):                                          # AoA vanes
        P,t,b,n=side(1.86,z,sd); pl.append(base(P,b,t,n,.085,.0035)); pm.append(revolve(np.array([(-.002,.036),(.010,.034),(.014,.028),(.015,0)]),nq(24),P,n,crease=25)); pm.append(blade(P+n*.012+t*.02,t,b,n,.10,.085,.05,.055,.16,8))
    for sd,z in ((-1,0.),(1,0.),(1,-.14)): P,t,b,n=side(1.60,z,sd); pl.append(base(P,b,t,n,.05,.003)); pm.append(revolve(np.array([(0,.018),(.004,.016),(.006,0)]),20,P,n))     # side-slip static probes
    for sd in (1,-1):                                                                    # TAT probes, ice detector
        P,t,b,n=side(1.62,-.30,sd); pl.append(base(P,b,t,n,.055,.003,.035)); pm.append(blade(P,t,b,n,.055,.06,.05,.006,.30,8)); pm.append(revolve(np.array([(-.045,.010),(-.045,.014),(-.02,.0155),(.045,.0145),(.045,.009)]),nq(18),P+n*.062,t,crease=30))
        P,t,b,n=side(1.88,-1.82,sd); pl.append(base(P,b,t,n,.045,.003)); pm.append(blade(P,t,b,n,.045,.07,.055,.01,.30,8)); pm.append(cyl(P+n*.04+t*.0,P+n*.085,.0035,n=10))
    add(FU,'probe_metal',*pm); add(FU,'metal_bare',*pl)
    # ---- wipers: animated nodes Wiper_l/r + WiperBlade_l/r (controls/wiper-pos-l|r)
    A+=wiper.build(sc)
    # ---- lights on the fuselage
    lens=lambda P,t,b,n,a,w,h,mat: (add(FU,mat,dome(P,t,b,n,a,w,h,.9,sk=.15)),add(FU,'metal_bare',dome(P,t,b,n,a*1.25,w*1.28,h*.16,.3,sk=.12)))
    for nm,x,p in (('top',13.8,0.),('bottom',30.2,180.)): fr=on(x,p); lens(*fr,.095,.062,.085,'light_beacon'); Li.append(dict(name='beacon-'+nm,type='beacon',pos=fr[0]+fr[3]*.10,dir=fr[3],cone=180,color=[1,.03,.02],intensity=1800,prop='controls/light-beacon',pattern='beacon'))
    P,t,b,n=on(64.75,0.); lens(P,t,b,n,.075,.035,.045,'light_white'); Li.append(dict(name='nav-tail',type='nav',pos=P+n*.06,dir=[1,0,0],cone=140,color=[1,.96,.9],intensity=60,prop='controls/light-nav',pattern='steady'))
    P,t,b,n=on(64.9,180.); lens(P,t,b,n,.075,.035,.045,'light_strobe'); Li.append(dict(name='strobe-tail',type='strobe',pos=P+n*.06,dir=[1,0,-.1],cone=160,color=[.92,.96,1],intensity=9000,prop='controls/light-strobe',pattern='strobe'))
    for sd,l in ((1,'right'),(-1,'left')):
        for dx,nm,tg in ((0.,'wing-scan',(38.5,sd*24,.9)),(.34,'engine-scan',(24.2,sd*10.5,-2.4))):
            P,t,b,n=side(12.05+dx,-.62,sd); add(FU,'metal_bare',base(P,b,t,n,.085,.003)); o=base(P+n*.003,b,t,n,.066,.002); add(FU,'light_scan',o); d=unit(np.array(tg)+[float(V.R(tg[0]))-tg[0],0,0]-P); Li.append(dict(name=f'{nm}-{l}',type='spot',pos=P+n*.05,dir=d,cone=26 if dx else 22,color=[1,.93,.82],intensity=6000 if dx==0 else 3500,prop='controls/light-wing',pattern='steady'))
    # tail-cone / fin / belly cameras, drain masts, APU drain
    for x,h in ((21.15,.17),(45.6,.17)): P,t,b,n=on(x,180.); add(FU,'probe_metal',blade(P,t,b,n,h,.17,.10,.10,.24,8)); add(FU,'metal_bare',base(P+t*.02,b,t,n,.13,.003,.06))
    P,t,b,n=on(59.4,176.); add(FU,'probe_metal',blade(P,t,b,n,.09,.08,.05,.05,.3,7))
    P,t,b,n=on(7.55,180.); add(FU,'antenna_white',dome(P,t,b,n,.16,.10,.075,.8,sk=.5)); add(FU,'lens_clear',dome(P-t*.115+n*.012,-t,b,n,.035,.045,.045)) 
    zf=9.95; xl=float(T.vle(zf)); add('Fin','antenna_white',ellipsoid((xl+.10,0,zf),(.24,.085,.075),nq(28),nq(16))); add('Fin','glass_cockpit',ellipsoid((xl-.115,0,zf-.012),(.045,.045,.045),20,12))
    # ram-air inlets on the belly fairing (pack intakes) and outlets
    for sd in (1,-1):
        x0=20.9; ph=lambda y,x: float(phi_at_y(x,y,False)); R=[]
        for f in np.linspace(0,1,nq(16)): x=x0+1.35*f; w=.10+.20*f**.8; dep=.21*f**1.35; R.append([Fx(x,ph(1.05+q*w,x)*sd)-on(x,ph(1.05,x)*sd)[3]*(dep if abs(q)<1 else -.002) for q in (-1,-.999,-.5,0,.5,.999,1)])
        G=np.array(R); m=sweep(G,None,smooth=35,caps=False,closed=False); nrm=on(21.6,ph(1.05,21.6)*sd)[3]; m=m if (m.N@nrm).mean()>0 else m.flip(); m.P=m.P+nrm*.003; add(FU,'paint_grey',m)
        a=G[-1]; bk=grid(np.stack([a[1:-1]+nrm*.003,a[1:-1]*0+G[-1][[0,2,3,4,6]]+nrm*.035+[.03,0,0]])); bk=bk if bk.N[:,0].mean()<0 else bk.flip(); add(FU,'bay_dark',bk)
        q=[Fx(x,ph(y,x)*sd)+nrm*z_ for x,y,z_ in ((x0+1.33,.72,.0),(x0+1.33,1.38,.0),(x0+1.33,1.36,.05),(x0+1.33,.74,.05))]; q2=[Fx(x0+1.9,ph(y,x0+1.9)*sd)-nrm*.004 for y in (.74,1.36)]; lip=np.array([[q[0],q[3],q2[0]],[q[1],q[2],q2[1]]]); m=grid(lip); m=m if (m.N@nrm).mean()>0 else m.flip(); add(FU,'paint_grey',m)
    # ---- wing lights, landing-light glass, wicks
    for sd,l in ((1,'R'),(-1,'L')):
        mr=(lambda m:m) if sd>0 else (lambda m:m.mirror()); fx=W.flex(sd); wn='Wing'+l
        def patch(ya,yb,ta,tb,off,n=(18,14)): y=np.linspace(ya,yb,nq(n[0])); t=np.linspace(ta,tb,nq(n[1])); m=surf(lambda S,t: W.L.W(S,t),y,t,eps=1e-4); m=m if (m.N[:,0].mean()<0) else m.flip(); m.P=m.P+m.N*off; return m
        sc.add(wn,'lens_clear',mr(patch(29.42,30.42,-.155,.17,.0045)),fx); sc.add(wn,'light_green' if sd>0 else 'light_red',mr(patch(29.47,29.72,-.09,.10,.002)),fx); sc.add(wn,'light_strobe',mr(patch(29.86,30.02,-.08,.09,.002)),fx); sc.add(wn,'light_strobe',mr(patch(30.16,30.32,-.08,.09,.002)),fx); sc.add(wn,'metal_dark',mr(patch(29.44,30.40,-.145,.16,.001)),fx)
        P=W.L.W(np.array([29.6]),np.array([0.]))[0]*[1,sd,1]; Li.append(dict(name='nav-'+('right' if sd>0 else 'left'),type='nav',pos=P+[-.05,sd*.05,0],dir=unit([-1,sd*.9,0]),cone=110,color=[.02,1,.25] if sd>0 else [1,.03,.02],intensity=120,prop='controls/light-nav',pattern='steady'))
        P=W.L.W(np.array([30.1]),np.array([0.]))[0]*[1,sd,1]; Li.append(dict(name='strobe-'+('right' if sd>0 else 'left'),type='strobe',pos=P+[-.06,sd*.06,0],dir=unit([-.6,sd,0]),cone=180,color=[.92,.96,1],intensity=14000,prop='controls/light-strobe',pattern='strobe'))
        # landing lights: glazed panel in the fixed root leading edge
        def disc(y0,t0,ry,rt,off): q=np.linspace(0,2*np.pi,nq(36)+1)[:-1]; pg=Polygon(np.c_[y0+ry*np.cos(q),t0+rt*np.sin(q)]); m=trim(W.L.W,np.linspace(y0-ry*1.01,y0+ry*1.01,nq(9)),np.linspace(t0-rt*1.01,t0+rt*1.01,nq(9)),pg); m=m if m.N[:,0].mean()<0 else m.flip(); m.P=m.P+m.N*off; return m
        def pane(ya,yb,ta,tb,off): pg=Polygon(rrect((ya+yb)/2,(ta+tb)/2*4,yb-ya,(tb-ta)*4,.10,n=6,ne=5)*[1,.25]); m=trim(W.L.W,np.linspace(ya,yb,nq(14)),np.linspace(ta,tb,nq(12)),pg); m=m if m.N[:,0].mean()<0 else m.flip(); m.P=m.P+m.N*off; return m
        sc.add(wn,'metal_dark',mr(pane(3.70,4.38,-.118,.036,.0015)),fx); sc.add(wn,'lens_clear',mr(pane(3.72,4.36,-.114,.032,.0125)),fx)
        for y in (3.89,4.20): sc.add(wn,'light_reflector',mr(disc(y,-.042,.118,.050,.0045)),fx); sc.add(wn,'light_landing',mr(disc(y,-.042,.088,.0372,.0075)),fx)
        P=W.L.W(np.array([4.04]),np.array([-.04]))[0]*[1,sd,1]; Li.append(dict(name='landing-'+('right' if sd>0 else 'left'),type='landing',pos=P+[-.10,0,0],dir=unit([-1,sd*.096,-.075]),cone=16,color=[1,.965,.90],intensity=450000,prop='controls/light-landing',pattern='steady'))
        # static wicks
        def wick(nd,P,d,parent=None,f=None): r=revolve(np.array([(-.03,.0),(-.03,.0055),(.02,.0048),(.021,.0026),(.17,.0016),(.171,0)]),8,P,d,crease=25); sc.add(nd,'static_wick',r if sd>0 else r.mirror(),f)
        for y in (24.9,26.1,27.3,28.5): wick('AileronOutbd'+l,W.L.pt(W.te(y),y,.5)*1.,unit([1,.25,-.02]),f=fx)
        for y in (22.0,23.2): wick('AileronInbd'+l,W.L.pt(W.te(y),y,.5),unit([1,.25,-.02]),f=fx)
        for s in (29.6,30.6,31.6,32.6,33.3): wick(wn,W.L.pt(W.te(s),s,.5),unit([1,.3,.1]),f=fx)
        for y in (5.6,6.6,7.6,8.4): wick('Elevator'+l,T.HL.pt(T.hte(y),y,.5),unit([1,.1,.0]))
        wick('Stab'+l,T.HL.pt(T.hte(8.95),8.95,.5),unit([1,.15,0.]))
        # logo lights in the tailplane upper skin
        y=4.6; x=float(T.hle(y))+.60; P=T.HL.pt(x,y,1.)*[1,sd,1]; sc.add('Stab'+l,'light_logo',base(P+[0,0,.001],Y,X,Z,.075,.003,.05)); Li.append(dict(name='logo-'+('right' if sd>0 else 'left'),type='spot',pos=P+[0,0,.05],dir=unit(np.array([62.4,sd*.2,8.2])-P),cone=34,color=[1,.95,.86],intensity=2600,prop='controls/light-logo',pattern='steady'))
    for z in (10.1,10.7,11.2): r=revolve(np.array([(-.03,.0),(-.03,.0055),(.02,.0048),(.021,.0026),(.17,.0016),(.171,0)]),8,T.FL.pt(T.vte(z),z,.5),unit([1,0,.12]),crease=25); sc.add('Rudder','static_wick',r)
    # ---- wing lettering: conformal patches that carry un-mirrored decal UVs (atlas liveries/<name>/decals.png)
    up,lo=decal_regions(); 
    for reg in up+lo:
        for sd,l in ((1,'R'),(-1,'L')):
            if l not in reg['sides']: continue
            u=np.linspace(0,1,nq(40)); v=np.linspace(0,1,nq(16)); fn=reg['fn']; nd=reg.get('node','Wing')+l
            def G(U,V):
                """u along reading direction, v downwards (as read)"""
                x,y=fn(U,V,sd); return W.L.pt(x,np.abs(y),np.full(np.shape(x),1. if reg['up'] else 0.))*np.array([1,sd,1])
            UU,VV=np.meshgrid(u,v,indexing='ij'); P=G(UU,VV); N=np.cross(G(UU+1e-3,VV)-P,G(UU,VV+1e-3)-P); N=unit(N); N=N if (N[...,2].mean()>0)==reg['up'] else -N; r=reg['rect'][l]; m=grid(P+N*.0022,N=N,uv=np.stack([r[0]+(r[2]-r[0])*UU,r[1]+(r[3]-r[1])*VV],-1)); f=m.P[m.F]; q=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]); 
            if (q[:,2].mean()>0)!=reg['up']: m.F=m.F[:,::-1]
            sc.add(nd,'decals',m,W.flex(sd))
    return A,Li
def decal_regions():
    """lettering areas on the wing: fn(u,v,side)->(x,y); registration reads from the leading edge side: right wing upper, left wing lower"""
    # registration (8.4 m x 2.0 m) between the spars of the outer wing, parallel to the sweep
    def reg(upper):
        def f(u,v,sd):
            y0,y1=13.2,20.4; sw=.705                                       # baseline sweep dx/dy
            # upper surface read by someone behind the wing (text top towards the leading edge); lower surface read from below, same rule
            r=u if (sd>0)==upper else 1-u; r=r if upper else r; y=y0+(y1-y0)*r; c=.40+.0*u; xm=W.le(y)+(W.te(y)-W.le(y))*.42; return xm+(v-.5)*1.75,y*sd
        return f
    L_=dict(R=(0,0,.75,.18),L=(0,.18,.75,.36)); up=[dict(up=True,sides='R',fn=reg(True),rect=dict(R=(0,0,.75,.18)))]; lo=[dict(up=False,sides='L',fn=reg(False),rect=dict(L=(0,.18,.75,.36)))]
    # NO STEP rows on the trailing-edge devices / slat trailing edges
    def small(y,xf,w,h):
        def f(u,v,sd): r=u if sd>0 else 1-u; yy=y+(r-.5)*w; return xf(yy)+(v-.5)*h,yy*sd
        return f
    ns=dict(R=(0,.40,.18,.44),L=(0,.40,.18,.44))
    for i,(a,b) in enumerate(W.SPOIL):
        for q in (.27,.73): up.append(dict(up=True,sides='RL',node=f'Spoiler{i+1}',fn=small(a+(b-a)*q,lambda y: .5*(W.x_sp0(y)+W.x_sp1(y)),.52,.085),rect=ns))
    for a,b,nd in ((4.2,10.2,'FlapInbd'),(11,20,'FlapOutbd')):
        for y in np.arange(a,b,1.9): up.append(dict(up=True,sides='RL',node=nd,fn=small(y,lambda y: W.te(y)-.30,.52,.085),rect=ns))
    for y in (21.4,23.2): up.append(dict(up=True,sides='RL',node='AileronInbd',fn=small(y,lambda y: W.te(y)-.28,.52,.085),rect=ns))
    for y in (25.3,27.4): up.append(dict(up=True,sides='RL',node='AileronOutbd',fn=small(y,lambda y: W.te(y)-.24,.48,.08),rect=ns))
    for y in (6.0,8.3): up.append(dict(up=True,sides='RL',node='DroopNose',fn=small(y,lambda y: W.x_su(y)-.16,.52,.085),rect=ns))
    for i,(a,b) in enumerate(W.SLATS): up.append(dict(up=True,sides='RL',node=f'Slat{i+1}',fn=small((a+b)/2,lambda y: W.x_su(y)-.13,.48,.08),rect=ns))
    return up,lo
