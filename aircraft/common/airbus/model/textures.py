"""Livery-independent surface detail of the A330 / A340 / A380 family (panel lines, fasteners, stencils, bare metal, weathering).  The chart classes and the small atlases are those of the A350 generator (textures.py there);
here is what each type has where: positions from ty.py (doors, windows, bays), spots.py (service panels, static ports) and nacelles.json (cowl joints)."""
import os, sys, numpy as np
from texkit import *; from geom import Polygon,rounded_poly,rrect
import skia, ty, spots as Q, fuselage as fus, wing as W, tail as T, engine as E
from fuselage import phi_at_z,phi_at_y; from details import load350
HERE=os.path.dirname(os.path.abspath(__file__)); MODEL=os.path.normpath(os.path.join(HERE,'../../..',ty.T,'model')); CACHE=os.path.join(HERE,'.cache',ty.T); os.makedirs(CACHE,exist_ok=True)
B=load350('textures'); runs,metal_le=B.runs,B.metal_le; B.MODEL,B.CACHE=MODEL,CACHE; B.XG=ty.XE-.5; _p=np.array(ty.PANES[1][1]); B.MASKX=float(_p[:,0].min()+.35); atlases=B.atlases; DARK,GREY,RED=B.DARK,B.GREY,B.RED; FuseChart,LiftChart=B.FuseChart,B.LiftChart; mp=Q.mp
class NacChart(B.NacChart): R0=float(np.mean([E.rout(E.ST[1],t) for t in np.linspace(0,2*np.pi,9)])); X0=-.1; LN=E.XE+.25
T.PPM=8192*.31/(T.V1-T.V0)*.5+4096/(T.V1-T.V0)*.5
def fuselage(w=8192):
    c=FuseChart(w); L=c.ln; F_=c.fl; M=c.mark; A3=ty.A380; XE=ty.XE; circ=lambda x,a0=-180,a1=180: c.phi([(x,a0),(x,a1)],step=2.)
    rn=1.55 if A3 else 1.29; rj=c.phi([(rn+.08*(np.abs(a)/180),a) for a in np.linspace(-180,180,181)]); L(rj,.006); c.dotsm(rj+[.03,0],.09,.0045,.7)                       # radome joint and lightning strips
    for a in (-150,-110,-70,-30,30,70,110,150): q=c.phi([(x,a) for x in np.linspace(.42,rn-.10,20)]); L(q,.006,.55,lay=M,rgb=(150,152,150)); c.dotsm(q,.03,.0028,.9,lay=M,rgb=(120,122,120))
    J=[mp(x) for x in Q.JOINTS]
    for x in J:
        q=circ(x); L(q,.004,.75)
        for d,p in ((-.028,.045),(.028,.045),(-.062,.06),(.062,.06)): c.dotsm(q+[d,0],p,.0026,.34)
    for a in ((-40,40,-84,84,-128,128) if A3 else (-52,52,-122,122)):
        for x0,x1 in zip(J[1:-1],J[2:]): q=c.phi([(x,a) for x in np.linspace(x0,x1,80)]); L(q,.0035,.55); c.dotsm(q+[0,.0022],.055,.0024,.28); c.dotsm(q-[0,.0022],.055,.0024,.28)
    for sd in (1,-1): q=c.phi([(x,sd*118) for x in np.linspace(rn+.1,J[0],30)]); L(q,.0035,.5)
    L(circ(3.55,62,180),.0035,.5); L(circ(3.55,-180,-62),.0035,.5); nx=ty.NB_A[1]
    for q in (c.rect(nx+.95,180,.62,.80,.05),c.rect(nx+1.7,166,.42,.32,.03),c.rect(nx+.4,-160,.36,.30,.03),c.rect(max(ty.NB_F[0]-.35,1.75),160,.30,.22,.02)): L(q,.005,1.,True); c.dotsm(c.off(q,-.022),.05,.003,.6,True)
    # ---- flight-deck windows: the A330neo has the black surround, the older types bare window frames
    if ty.NEO: k=B.cockpit_mask(); q=np.asarray(k.exterior.coords)[:-1]; F_(np.c_[q[:,0],q[:,1]/fus.girth(q[:,0])],(10,11,13))
    for sd in (1,-1):
        for i in (1,2,3):
            p=fus.pane(i); x=fus.xU(p[:,0]); q=np.c_[x,sd*fus.gfrac(x,p[:,1])]; fr=c.off(q,.050)
            if not ty.NEO: F_(fr,(150,154,158)); F_(fr,(255,255,255),.55,c.metal)
            L(c.off(q,.052),.003,.6,True); c.dotsm(c.off(q,.03),.045,.0032,.8,True); c.dotsm(c.off(q,.03),.045,.0028,.8,True,lay=M,rgb=(58,60,64))
    x0=ty.PANES[2][1][-2][0]+.45 if A3 else 3.35; hx=c.top([(x0,.45),(x0+.66,.45),(x0+.66,.98),(x0,.98)],close=True); L(hx,.007,1.,True); c.dotsm(c.off(hx,.03),.05,.003,.6,True); F_(c.top([(x0+.28,.70),(x0+.42,.70),(x0+.42,.76),(x0+.28,.76)],close=True),GREY,.9)
    # ---- static ports, probe warnings
    for sd in (1,-1):
        for x,z,_ in Q.STAT:
            a=float(phi_at_z(x,z,sd)); q=c.rect(x,a,.30,.22,.02); F_(q,(203,206,209)); F_(q,(255,255,255),1.,c.metal); L(q,.004,.9,True); L(c.off(q,.035),.012,1.,True,M,RED)
            for dx in (-.05,.05): F_(c.rect(x+dx,a,.016,.016,.0079),(20,20,22))
            c.text('STATIC PORT  KEEP CLEAN',c.met(x,float(c.g(x,phi_at_z(x,z-.21,sd))),sd),.032,RED)
        x,z,_=Q.PITOT[0]; c.text('KEEP CLEAR OF PROBES',c.met(x+.5,float(c.g(x+.5,phi_at_z(x+.5,z+.18,sd))),sd),.036,RED)
    # ---- cabin doors
    for key,(xc,wd,z0,z1,kd) in ty.DOORS.items():
        for sd in (1,-1):
            b=c.side(fus.door_side(key,.062),sd,True); L(b,.038,1.,True,M,(132,140,149)); gu=c.side(fus.door_side(key,.002),sd,True); L(gu,.010,.5,True,M,(40,42,45)); c.dotsm(c.side(fus.door_side(key,.030),sd,True),.05,.0026,.35,True); zh=z0+.36*(z1-z0); w2=wd/2
            h=c.side(rrect(xc+.16*wd,zh,.30,.115,.03,n=5,ne=3),sd,True); L(h,.005,1.,True); F_(h,(60,63,67),.55); F_(c.side(rrect(xc+.16*wd,zh,.22,.032,.012,n=4,ne=3),sd,True),(200,203,206))
            for z in (z0+.10,z1-.16):
                for dx in (-w2+.12,w2-.12): F_(c.side(rrect(xc+dx,z,.05,.05,.024,n=5,ne=3),sd,True),(150,155,160),.7)
            c.text('EXIT',c.met(xc-.2*wd,float(c.g(xc,phi_at_z(xc,zh,sd))),sd),.06,RED)
    # ---- cargo doors
    for (xc,wd,z0,z1),sd in ((ty.CARGO_F,1),(ty.CARGO_A,1),(ty.BULK,1)):
        big=wd>1.5; L(c.side(fus.rect_side(xc,wd,z0,z1,.12,.03),sd,True),.004,.5,True); c.dotsm(c.side(fus.rect_side(xc,wd,z0,z1,.12,.03),sd,True),.05,.0026,.4,True); c.dotsm(c.side(fus.rect_side(xc,wd,z0,z1,.12,-.03),sd,True),.05,.0026,.4,True)
        if big:
            for x in np.linspace(xc-wd/2+.22,xc+wd/2-.22,8): q=c.side(rrect(x,z0+.13,.11,.055,.015,n=4,ne=2),sd,True); L(q,.004,1.,True); F_(q,(70,74,78),.35)
            h=c.side(rrect(xc,z0+.42,.42,.13,.03,n=5,ne=3),sd,True); L(h,.005,1.,True); F_(h,(60,63,67),.5); F_(c.side(rrect(xc,z0+.42,.34,.035,.012,n=4,ne=3),sd,True),(205,207,210)); pn=c.side(rrect(xc+wd/2+.55,z0+.55,.34,.42,.03,n=5,ne=3),sd,True); L(pn,.005,1.,True); c.dotsm(c.off(pn,-.02),.06,.003,.6,True)
            c.text('CAUTION: DO NOT OPERATE IN WINDS ABOVE 40 KT',c.met(xc,float(c.g(xc,phi_at_z(xc,z0+.68,sd))),sd),.032,DARK); L(c.side([(xc,z0-.01),(xc,z0+.07)],sd),.02,1.,lay=M,rgb=RED)
        else: h=c.side(rrect(xc,z0+.2,.26,.10,.03,n=5,ne=3),sd,True); L(h,.005,1.,True); F_(h,(60,63,67),.5)
    for sd in (1,-1):
        for w_ in ty.WIN: L(c.side(fus.window_side(w_,.010),sd,True,step=.05),.007,.45,True,M,(70,74,80))
    # ---- belly fairing: outline, panels, quick-release fasteners, outlets
    X0,X1=ty.BF['x0']-.3,ty.BF['x1']+.5; xf=np.linspace(X0,X1,90); up=np.interp(xf,[X0,X0+1.5,X0+3.6,X0+7,X1-9,X1-5.2,X1-2.4,X1],[130,113,102,98,98,102,112,130])
    for sd in (1,-1):
        q=c.phi(np.c_[xf,sd*up],step=9); L(q,.006,1.); c.dotsm(q+[0,sd*.0022],.065,.0036,.75)
        for a in ((112,122,136,150,165) if A3 else (112,128,145,162)): i=up<a-2; q=c.phi(np.c_[xf[i],np.full(i.sum(),sd*float(a))],step=9); L(q,.0045,.9); c.dotsm(q+[0,.0016],.10,.0036,.75); c.dotsm(q-[0,.0016],.10,.0036,.75)
    xs=[x for x in np.arange(X0+1.4,X1-.4,1.36) if not (ty.MB[0]-.25<x<ty.MB[1]+.25)]
    for x in xs: a0=float(np.interp(x,xf,up)); q=c.phi([(x,a) for a in np.linspace(a0,180,40)]); [(L(q*[1,s_],.0045,.9),c.dotsm(q*[1,s_]+[.022,0],.10,.0036,.75),c.dotsm(q*[1,s_]-[.022,0],.10,.0036,.75)) for s_ in (1,-1)]
    xo=X0+(11.5 if A3 else 7.6)
    for sd in (1,-1):
        for j in range(9): F_(c.rect(xo+j*.07,sd*153,.042,.52,.02),(22,23,25))
        q=c.rect(xo+.28,sd*153,.72,.68,.05); L(q,.005,1.,True)
        for x,a in ((ty.BF['x0']-1.7,150),(mp(51.5) if ty.LONG else 52. if A3 else mp(41.8),146)): q=c.rect(x,sd*a,.44,.30,.05); F_(q,(30,32,34)); L(q,.006,1.,True); F_(c.rect(x,sd*a,.36,.09,.02),(150,153,156))                      # cabin pressure outflow valves
    # ---- service panels at the printed places
    for x,y,_,wd,h,t in Q.SERV:
        x=mp(x); a=float(phi_at_y(x,y if y else 1e-3,False)); q=c.rect(x,a,wd,h,.035); L(q,.006,1.,True); c.dotsm(c.off(q,-.025),.07,.0034,.8,True); sd=1 if a>0 else -1; c.text(t,c.met(x,float(c.g(x,a))-sd*(h/2+.05)/fus.girth(x),sd),.034,DARK); F_(c.rect(x-wd/2+.07,a,.05,.09,.012),GREY,.7)
    # ---- tail: cut-out of the trimming tailplane, APU doors, air intake
    h0=float(T.hle(T.H0+.75)); h1=float(T.hte(T.H0+.75)); zt=float(T._hz(T.H0+.6)); 
    for sd in (1,-1):
        o=[(h0-.7,zt-.62),(h1+.15,zt-.30),(h1+.15,zt+.42),(h0-.7,zt+.85)]; L(c.side(o,sd,True),.004,.8,True); c.dotsm(c.side(o,sd,True),.06,.003,.5,True); q=c.phi([(x,sd*128) for x in np.linspace(XE-5.6,XE-1.7,30)]); L(q,.006,1.); c.dotsm(q+[0,sd*.004],.12,.004,.8); c.text('APU  FIRE ACCESS',c.met(XE-4.3,float(c.g(XE-4.3,sd*120)),sd),.05,RED)
    for x in (XE-5.6,XE-3.7,XE-1.7): q=c.phi([(x,a) for a in np.linspace(128,180,20)]); L(q,.006,1.); L(q*[1,-1],.006,1.)
    L(c.phi([(x,180) for x in np.linspace(XE-5.6,XE-1.7,20)]),.006,1.); L(circ(XE-.75),.005,.9); q=c.rect(XE-4.75,142,.62,.44,.05); L(q,.007,1.,True); F_(c.off(q,-.03),(34,36,38)); [F_(c.rect(XE-4.97+.11*j,142,.05,.36,.01),(120,124,128)) for j in range(5)]
    # ---- weathering
    D=c.dirt; rg=np.random.default_rng(5); e=[(XE-1.1,-180),(XE+.7,-180),(XE+.7,180),(XE-1.1,180)]; F_(c.phi(e,True,step=3),(0,0,0),.45,D,blur=.30); F_(c.phi(e,True,step=3),(52,46,42),.45,M,blur=.35)
    def streak(x,a,ln,wd,al,rgb=(70,62,54)):
        k=1/fus.girth(x); g0=float(c.g(x,a))
        for _ in range(9): dg=rg.normal(0,wd*.35)*k; l=ln*rg.uniform(.35,1.); xs=np.linspace(x,x+l,14); q=np.c_[np.r_[xs,xs[::-1]],np.r_[g0+dg+(wd*.10*(1-(xs-x)/l))*k,(g0+dg-(wd*.10*(1-(xs-x)/l))*k)[::-1]]]; F_(q,rgb,al*rg.uniform(.3,1.),M,blur=.012); F_(q,(0,0,0),al*.8,D,blur=.02)
    for x,_ in Q.DRAIN: streak(mp(x)+.1,180,3.,.12,.17)
    for s_ in (1,-1): streak(ty.MB[1]+.05,s_*165,3.4,.8,.10); streak(ty.BF['x0']-1.5,s_*150,1.8,.3,.09); streak(XE-4.0,s_*150,2.4,.6,.08)
    for x,y,_,wd,h,t in Q.SERV:
        if 'WAT' in t or 'WAS' in t: streak(mp(x)+wd/2,float(phi_at_y(mp(x),y or 1e-3,False)),1.5,.25,.08)
    streak(XE-5.2,176,2.4,.08,.14); streak(ty.NB_A[1],172,2.2,.5,.08); streak(mp(Q.BEACON[-1][0])+.1,180,2.6,.5,.09)
    for sd in (1,-1):
        for x,z in ty.WIN:
            if rg.random()<.75: l=rg.uniform(.12,.45); zb=z-ty.WIN_H/2-.01; q=c.side([(x-.05,zb),(x+.05,zb),(x+.02+rg.normal(0,.02),zb-l),(x-.01,zb-l)],sd,True); F_(q,(110,108,104),rg.uniform(.02,.055),M,blur=.018)
    c.finish(.235)
def wing(w=8192):
    L_=W.L; c=LiftChart('wing',w,w,dict(w=(L_,(0,0,1,1)))); c.ppm=w/(W.SE-W.Y0); A3=ty.A380; YT=W.YT; r0=ty.ROOT+.2; Fb=W.FLAPS[-1][2] if len(W.FLAPS[-1])>2 else W.FB; Y=lambda a,b,n=60: np.linspace(a,b,n); cv=lambda f,a,b,n=60: np.c_[f(Y(a,b,n)),Y(a,b,n)]; ye=YT-.2
    ch=lambda y: W.te(y)-W.le(y); fs=lambda y: W.le(y)+np.interp(y,[3,6,9.9,11,20,29] if not A3 else [4,9,14,20,30,38],[.185,.155,.150,.155,.17,.19] if not A3 else [.13,.13,.14,.15,.16,.18])*ch(y); hinge=lambda y: np.where(np.asarray(y)<Fb+.1,W.x_sp0(np.minimum(y,Fb)),W.x_al(np.maximum(y,Fb+.2))); rs=lambda y: hinge(y)-np.interp(y,[3,.35*YT,.7*YT,YT],[.30,.26,.20,.16])*(1.35 if A3 else 1.)
    ribs=np.r_[np.arange(r0+.9,Fb,1.18),np.arange(Fb+.5,ye,1.1)]; eng=[abs(e[1]) for e in ty.S.engines if e[1]>0]; near=lambda y,d: any(abs(y-e)<d for e in eng); sl=lambda y: float(W.x_sl(y))
    for up in (True,False):
        c.on('w',up); ln=c.line
        for f,o in ((fs,.03),(rs,-.03)): ln(cv(f,r0,ye,90),.0045,.85); c.dots(cv(f,r0,ye,90)+[o,0],.05,.0027,.45)
        c.dots(cv(fs,r0,ye,90)-[.03,0],.05,.0027,.45); ln(cv(lambda y: fs(y)+.32,r0+.2,ye-.2,90),.003,.20)
        if up:
            for y in ribs: ln([(float(rs(y)),y),(float(hinge(y)),y)],.004,.8)
            for y in ((13.5,25.0) if A3 else (10.6,)): ln([(float(fs(y)),y),(float(rs(y)),y)],.0035,.5)
            y1=Fb-.2
            for f in (lambda y: fs(y)+.12,lambda y: rs(y)-.10): c.each(c.mark,cv(f,r0+.4,y1,80),lambda k,p: k.drawPath(p,paint((34,36,40),.85,.022*c.ppm,dash=[.16*c.ppm,.10*c.ppm])))
            for y in (r0+.45,y1): ln([(float(fs(y))+.12,y),(float(rs(y))-.1,y)],.02,.8,lay=c.mark,rgb=(34,36,40))
            for k in (.24,.47,.65,.84): y=k*YT; x=float(.5*(fs(y)+rs(y))); a=np.linspace(0,2*np.pi,25)[:-1]; ln(np.c_[x+.06*np.cos(a),y+.06*np.sin(a)],.004,.9,True)
            if Q.WGRAV: x,y=mp(Q.WGRAV[0]),Q.WGRAV[1]; x=min(max(x,float(fs(y))+.5),float(rs(y))-.5); a=np.linspace(0,2*np.pi,37)[:-1]; o=np.c_[x+.13*np.cos(a),y+.13*np.sin(a)]; ln(o,.006,1.,True); c.dots(np.c_[x+.17*np.cos(a),y+.17*np.sin(a)],.05,.003,.8,True); c.text('FUEL',lambda q: np.c_[x-.26-q[:,1],y+q[:,0]],.045,RED)          # overwing filler cap
        else:
            a=np.linspace(0,2*np.pi,37)[:-1]
            for i,y in enumerate(np.arange(r0+1.1,YT-.4,.78)):                                              # tank access panels
                if near(y,.6) or (ty.GSLOT[2]-2.2<y<ty.GSLOT[2]+.35): continue
                x=float(fs(y)+(rs(y)-fs(y))*(.40 if i%2 else .47)); o=np.c_[x+.15*np.cos(a),y+.235*np.sin(a)]; ln(o,.005,1.,True); c.dots(o*1.,.055,.0034,.8,True); ln(np.c_[x+.185*np.cos(a),y+.27*np.sin(a)],.0035,.5,True)
            for y in np.arange(r0+1.9,ye,.94):
                if near(y,.35): continue
                x0=sl(y); ln([(x0,y),(float(fs(y)),y)],.0045,.95); c.dots([(x0+.02,y+.025),(float(fs(y)),y+.025)],.06,.003,.7)
            for y in ribs: x1=float(W.x_fl(y) if y<Fb else W.x_al(y)); ln([(float(rs(y)),y),(x1,y)],.0045,.9); c.dots([(float(rs(y)),y+.025),(x1,y+.025)],.06,.003,.6)
            y=.90*YT; x=float(fs(y)+.9); q=[(x,y-.015),(x+.38,y-.085),(x+.42,y-.085),(x+.42,y+.085),(x+.38,y+.085),(x,y+.015)]; c.fill(q,(18,19,21)); c.fill(q,(0,0,0),1.,c.gro)                                                      # NACA vent
            x,y=mp(Q.FUELC[0]),Q.FUELC[1]; x=float(np.clip(x,sl(y)+.22,fs(y)-.18)); o=rrect(x,y,.30,.62,.04,n=5,ne=4); ln(o,.006,1.,True); c.dots(o,.06,.0034,.7,True)                                                                          # refuelling couplings
        for a_,b_ in W.SPOIL:
            if up: q=np.array([(float(W.x_sp0(y))+.05,y) for y in Y(a_+.05,b_-.05,20)]+[(float(W.x_sp1(y))-.05,y) for y in Y(b_-.05,a_+.05,20)]); c.dots(q,.06,.0026,.35,True)
        for _,a_,b_ in ty.FLAPS:
            f0=(lambda y: W.x_sp1(y)+.10) if up else (lambda y: W.x_fl(y)+.10); f1=lambda y: W.te(y)-.10; ln(cv(f1,a_+.05,b_-.05),.0035,.5)
            for y in np.arange(a_+.9,b_-.3,1.75): ln([(float(f0(y)),y),(float(f1(y)),y)],.003,.35); c.dots([(float(f0(y)),y+.03),(float(f1(y)),y+.03)],.06,.0024,.3)
        for _,a_,b_ in ty.AIL:
            for y in np.arange(a_+.5,b_-.2,.95): ln([(float(W.x_al(y)+.06),y),(float(W.te(y)-.06),y)],.003,.35)
        for s_ in ((YT+.02,min(YT+1.6,W.SE-.35)) if not A3 else (YT-.02,)): ln([(x,s_) for x in np.linspace(float(W.le(s_)),float(W.te(s_)),24)],.0045,.9); c.dots([(x,s_+.03) for x in np.linspace(float(W.le(s_)),float(W.te(s_)),24)],.05,.0028,.6)
        Ym=W.SLATS[-1][1]                                                                                    # bare metal leading edges
        for a_,b_,k,e in [(p,q,.34,e) for p,q,e in runs(ty.DROOPS,.25)]+[(p,q,.50 if up else .80,e) for p,q,e in runs(W.SLATS,1 if ty.DROOPS else .25)]+[(Ym+.05,W.SE-.02,.5,1)]:
            f=lambda y: W.le(y)+k*(W._slc(np.minimum(y,Ym)) if up else .36*W._slc(np.minimum(y,Ym)))*np.clip((W.SE-np.asarray(y))/2.4,.12,1); metal_le(c,W,a_,b_,f,e,b_<W.SE-.1)
        rg=np.random.default_rng(3+up)
        def st(y,x0,l,wd,al,rgb=(74,66,58)): q=[(x0,y-wd),(x0,y+wd),(x0+l,y+wd*.4),(x0+l,y-wd*.4)]; c.fill(q,rgb,al,c.mark,blur=.014); c.fill(q,(0,0,0),al,c.dirt,blur=.02)
        for _ in range(150 if up else 230): y=rg.uniform(r0+.2,ye); st(y,float(hinge(y))-rg.uniform(0,.4),rg.uniform(.3,1.5),rg.uniform(.006,.03),rg.uniform(.02,.09))
        for _ in range(120): y=rg.uniform(r0+.2,ye); st(y,float(fs(y))+rg.uniform(-.3,.6),rg.uniform(.4,2.6),rg.uniform(.01,.05),rg.uniform(.01,.035),(96,92,86))
        if not up:
            for y in eng: x0=float(W.te(y))-.52*float(ch(y)); x1=float(W.te(y))-.25; q=[(x0,y-1.4),(x0,y+1.4),(x1,y+1.8),(x1,y-1.8)]; c.fill(q,(52,46,40),.15,c.mark,blur=.35); c.fill(q,(0,0,0),.28,c.dirt,blur=.35)
            g0,g1,gy=ty.GSLOT; q=[(g0+.4,gy-2.2),(g0+.4,gy+.5),(g1+1.2,gy+.7),(g1+1.2,gy-2.4)]; c.fill(q,(84,76,66),.12,c.mark,blur=.3)
            for y in W.FTF:
                for _ in range(26): st(y+rg.normal(0,.22),float(W.te(y))-rg.uniform(.2,2.4),rg.uniform(.3,1.4),rg.uniform(.008,.03),rg.uniform(.03,.11))
    c.metric(); c.finish(.30,.26)
def tail(w=4096,h=8192):
    c=LiftChart('tail',w,h,dict(f=(T.FL,(0,0,1,.62)),h=(T.HL,(0,.62,1,1)))); c.ppm=T.PPM; z0,z1=T.ZF+.15,T.V1-.42; H0,H1=T.H0+.7,T.H1-.85; ez=T.x_el
    for up in (True,False):
        c.on('f',up); z=np.linspace(z0,z1,60); f=lambda k,zz=z: np.c_[T.vle(zz)+k*(T.vte(zz)-T.vle(zz)),zz]; fr=lambda d: np.c_[T.x_ru(z)-d,z]
        for q in (f(.115),fr(.32)): c.line(q,.0045,.9); c.dots(q+[.03,0],.05,.0027,.5); c.dots(q-[.03,0],.05,.0027,.5)
        for zz in np.arange(z0+.45,z1-.3,1.1): x0=float(T.vle(zz)); c.line([(x0,zz),(x0+.115*(float(T.vte(zz))-x0),zz)],.0045,.9); c.line([(float(T.x_ru(zz))-.32,zz),(float(T.x_ru(zz)),zz)],.004,.8)
        c.line([(x,z1) for x in np.linspace(float(T.vle(z1)),float(T.vte(z1)),20)],.0045,1.); c.dots([(x,z1-.03) for x in np.linspace(float(T.vle(z1-.03)),float(T.vte(z1-.03)),20)],.05,.0027,.6)
        k=(T.V1-T.ZF)/8.5; za,zb=T.ZF+.55*k,T.ZF+2.4*k; c.line([(float(T.vle(a))+b,a) for a,b in ((za,.10),(zb,.10),(zb,.62),(za,.62))],.005,1.,True); zc=(za+zb)/2; x0=float(T.vle(zc)); c.text('HF ANTENNA  NO STEP',lambda q,xx=x0,s_=(1 if up else -1): np.c_[xx+1.15+s_*q[:,0],zc+q[:,1]],.045,(150,156,164))                         # HF antenna in the fin root (D)
        x0=float(T.vle(z1-.5)); o=rrect(x0+.42*(float(T.vte(z1-.5))-x0),z1-.42,.75,.22,.03,n=5,ne=4); c.line(o,.004,.7,True)                                                                                                                                          # VOR antenna in the fin tip
        for zz in np.arange(z0+.25,z1-.1,.95): c.line([(float(T.x_ru(zz))+.06,zz),(float(T.vte(zz))-.05,zz)],.003,.4); c.dots([(float(T.x_ru(zz))+.06,zz+.03),(float(T.vte(zz))-.05,zz+.03)],.06,.0024,.35)
        c.on('h',up); y=np.linspace(H0,H1,50); g=lambda k: np.c_[T.hle(y)+k*(T.hte(y)-T.hle(y)),y]; e=lambda d: np.c_[ez(y)-d,y]
        for q in (g(.13),e(.22)): c.line(q,.0045,.9); c.dots(q+[.03,0],.05,.0027,.5); c.dots(q-[.03,0],.05,.0027,.5)
        for yy in np.arange(H0+.35,H1-.1,.9): x0=float(T.hle(yy)); c.line([(x0,yy),(x0+.13*(float(T.hte(yy))-x0),yy)],.0045,.9); c.line([(float(ez(yy))-.22,yy),(float(ez(yy)),yy)],.004,.8); c.line([(float(ez(yy))+.06,yy+.3),(float(T.hte(yy))-.05,yy+.3)],.003,.4)
        c.line([(x,H1) for x in np.linspace(float(T.hle(H1)),float(T.hte(H1)),20)],.0045,.9); yy=np.linspace(H0-.2,T.H1-.05,60); q=np.vstack([np.c_[T.hle(yy),yy],np.c_[T.hle(yy)+.20*np.clip((T.H1-yy)/1.3,.12,1),yy][::-1]]); c.fill(q,(255,255,255),1.,c.metal); c.fill(q,(196,199,203),1.); c.line(q[60:],.003,.5)
        rg=np.random.default_rng(11+up)
        for _ in range(110): y_=rg.uniform(H0,H1); x0=float(ez(min(y_,H1-.2)))-rg.uniform(0,.5); q=[(x0,y_-.012),(x0,y_+.012),(x0+rg.uniform(.3,1.2),y_)]; c.fill(q,(78,72,66),rg.uniform(.02,.08),c.mark,blur=.012); c.fill(q,(0,0,0),rg.uniform(.03,.1),c.dirt,blur=.02)
    c.metric(); c.finish(.24,.26)
def nacelle():
    c=NacChart(); C=2*np.pi*c.R0; an=lambda d: np.radians(d)*c.R0; circ=lambda x: np.array([(x,a) for a in np.linspace(-.02,C+.02,200)]); s1,s2,XE=E.ST[1],E.ST[2],E.XE; l0=.056*XE*1.3; k=(XE-s1)/4.5
    for x in [s1,E.ST[0]]+([] if E.CASC or abs(s2-XE)<.1 else [s2]): c.line(circ(x),.005,1.); c.dots(circ(x+.028),.05,.003,.6); c.dots(circ(x-.028),.05,.003,.6)
    c.dots(circ(l0),.05,.0032,.7)
    for a in (180,14,-14): c.line([(s1,an(a)),(XE,an(a))],.006,1.); c.dots([(s1+.03,an(a)+.03),(E.XS-.1,an(a)+.03)],.09,.0032,.5)
    c.line([(l0,an(180)),(s1,an(180))],.004,.6)
    for a in (55,-55,118,-118): c.line([(s1,an(a)),(E.XS,an(a))],.003,.22)
    for x in np.r_[np.linspace(s1+.22,E.XS-.2,5),np.linspace(E.XS+.35,XE-.45,2)]: o=rrect(x,an(180),.17,.085,.02,n=5,ne=3); c.line(o,.005,1.,True); c.fill(o,(176,180,184)); c.fill(rrect(x,an(180),.12,.03,.01,n=4,ne=2),(90,94,98))                     # latches
    xf=lambda f: s1+(max(E.XS,s1+1.2)-s1)*f
    for sd in (1,-1):
        for x,a,w_,h_,t in ((xf(.34),sd*102,.44,.34,'OIL TANK SERVICE'),(xf(.72),sd*132,.34,.30,'STARTER AIR VALVE'),(xf(.27),sd*146,.26,.22,'IDG'),(xf(.78),sd*74,.40,.26,'PRESSURE RELIEF'),(.5*(E.ST[0]+s1),sd*150,.24,.20,'P20/T20')):
            o=rrect(x,an(a),w_,h_,.035,n=6,ne=4); c.line(o,.006,1.,True); c.dots(rrect(x,an(a),w_-.045,h_-.045,.03,n=5,ne=4),.06,.0034,.75,True); r=1 if sd<0 else -1; c.text(t,lambda q,x=x,a=a,r=r,h_=h_,sd=sd: np.c_[x+r*q[:,0],an(a)-sd*(h_/2+.055)-sd*q[:,1]],.032,DARK)
        for x in (xf(.12),xf(.94)): b=np.linspace(0,2*np.pi,21)[:-1]; o=np.c_[x+.035*np.cos(b),an(sd*30)+.035*np.sin(b)]; c.line(o,.005,1.,True); c.fill(o,(150,154,158)); r=1 if sd<0 else -1; c.text('HOIST POINT',lambda q,x=x,r=r,sd=sd: np.c_[x+r*q[:,0],an(sd*30)+sd*.075-sd*q[:,1]],.026,RED)
        r=1 if sd<0 else -1; xd=.62*(E.ST[0]+s1) if .62*(E.ST[0]+s1)+.7<s1 else s1-.72; c.text('DANGER  AIR INTAKE - KEEP CLEAR',lambda q,r=r,sd=sd: np.c_[xd+r*q[:,0],an(sd*92)-sd*q[:,1]],.045,RED); c.line(rrect(xd,an(sd*92),1.24,.11,.02,n=4,ne=6),.008,1.,True,c.mark,RED)
        c.text('NO STEP',lambda q,r=r,sd=sd: np.c_[xf(.5)+r*q[:,0],an(sd*24)-sd*q[:,1]],.05,DARK)
        if E.CASC or 1: c.text('THRUST REVERSER  STAND CLEAR' if not (ty.A380 and 0) else '',lambda q,r=r,sd=sd: np.c_[min(E.XS+.9,XE-.7)+r*q[:,0],an(sd*92)-sd*q[:,1]],.036,RED)
    rg=np.random.default_rng(9)
    for _ in range(260): a=rg.normal(180,46); x=rg.choice([s1,E.XS,xf(.35),xf(.6)])+rg.uniform(0,.15); l=rg.uniform(.2,1.4); q=[(x,an(a)-.006),(x,an(a)+.006),(x+l,an(a)+.002),(x+l,an(a)-.002)]; al=rg.uniform(.03,.14); c.fill(q,(70,60,50),al,c.mark,blur=.008); c.fill(q,(0,0,0),al,c.dirt,blur=.012)
    q=lambda a: [(a,-.1),(XE+.2,-.1),(XE+.2,C+.1),(a,C+.1)]; c.fill(q(XE-.5),(0,0,0),.25,c.dirt,blur=.15); c.fill(q(XE-.35),(62,54,48),.22,c.mark,blur=.12); c.finish(.225,.24)
