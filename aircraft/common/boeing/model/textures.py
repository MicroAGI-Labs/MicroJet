"""Surface detail of the Boeing types without the paint scheme: panel lines, fasteners, stencils, bare metal, weathering.  Chart classes of the A350 generator (textures.py there), wing and tail after ../../airbus/model/textures.py.
Places: doors, windows, bays from the type file, service panels from SPOTS."""
import os, sys, numpy as np
import kit, ty, spots as Q, fuselage as fus, wing as W, tail as T, engine as E
from texkit import *; from geom import Polygon,rounded_poly,rrect
import skia
from fuselage import phi_at_z,phi_at_y
HERE=os.path.dirname(os.path.abspath(__file__)); MODEL=os.path.normpath(os.path.join(HERE,'../../..',ty.T,'model')); CACHE=os.path.join(HERE,'.cache',ty.T); os.makedirs(CACHE,exist_ok=True)
B=kit.a350('textures'); runs,metal_le=B.runs,B.metal_le; B.MODEL,B.CACHE=MODEL,CACHE; B.XG=ty.XE-.5; DARK,GREY,RED=B.DARK,B.GREY,B.RED; FuseChart,LiftChart=B.FuseChart,B.LiftChart; mp=Q.mp
class NacChart(B.NacChart): R0=float(np.mean([E.rout(E.ST[1],t) for t in np.linspace(0,2*np.pi,9)])); X0=-.1; LN=E.XE+.25
def _soft(p,sig=.10):
    """round off a drawn outline"""
    from scipy.ndimage import gaussian_filter1d as gf
    q=dens(p,.02); L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.arange(0,L_[-1],.02); q=np.c_[np.interp(t,L_,q[:,0]),np.interp(t,L_,q[:,1])]; return gf(q,sig/.02,axis=0,mode='nearest')
TB=getattr(ty,'TBELLY',(ty.XE-3.6,ty.XE-2.4,ty.XE-1.15)); SLX=(ty.MB[0]-.2,ty.MB[1]+.2) if hasattr(ty,'MB') else ty.WELL['slot']; NJ=getattr(ty,'NOSE_J',(3.42,2.12,1.92,6.05))                 # doors below the tail, part of the belly without panel lines (gear doors), joints and panels of the nose
T.PPM=8192*.31/(T.V1-T.V0)*.5+4096/(T.V1-T.V0)*.5
def fuselage(w=8192):
    c=FuseChart(w); L=c.ln; F_=c.fl; M=c.mark; XE=ty.XE; circ=lambda x,a0=-180,a1=180: c.phi([(x,a0),(x,a1)],step=2.); rn=ty.RADOME
    rj=c.phi([(rn+.04*(np.abs(a)/180),a) for a in np.linspace(-180,180,181)]); L(rj,.006); c.dotsm(rj+[.025,0],.08,.0042,.7)                       # radome joint and lightning strips
    for a in (-150,-108,-66,-22,22,66,108,150): q=c.phi([(x,a) for x in np.linspace(.40,rn-.08,20)]); L(q,.006,.55,lay=M,rgb=(150,152,150)); c.dotsm(q,.03,.0028,.9,lay=M,rgb=(120,122,120))
    J=[mp(x) for x in Q.JOINTS]
    for x in J:                                                               # skin joints: two rows of fasteners on each side
        q=circ(x); L(q,.004,.75)
        for d,p in ((-.022,.032),(.022,.032),(-.048,.045),(.048,.045)): c.dotsm(q+[d,0],p,.0024,.34)
    for a in ((-24,24,-63,63,-98,98,-122,122,-152,152) if not getattr(ty,'COMPOSITE',False) else ()):                        # lap joints along the body, three rows of rivets
        for x0,x1 in zip(J[:-1],J[1:]):
            q=c.phi([(x,a) for x in np.linspace(x0,x1,60)]); L(q,.0035,.55)
            for d in (.0020,.0055,.0090): c.dotsm(q-[0,np.sign(a)*d],.028,.0021,.24)
    for sd in (1,-1): q=c.phi([(x,sd*118) for x in np.linspace(rn+.1,J[0],30)]); L(q,.0035,.5); q=c.phi([(x,sd*88) for x in np.linspace(3.35,J[0],12)]); L(q,.0035,.5)
    L(circ(NJ[0],62,180),.0035,.5); L(circ(NJ[0],-180,-62),.0035,.5); L(circ(NJ[1],95,180),.0035,.45); L(circ(NJ[1],-180,-95),.0035,.45); nx=ty.NB[1]
    for q in (c.rect(nx+.62,180,.56,.66,.04),c.rect(nx+1.25,-168,.36,.30,.03),c.rect(NJ[2],164,.28,.22,.02),c.rect(NJ[3],180,.50,.44,.04)): L(q,.005,1.,True); c.dotsm(c.off(q,-.022),.05,.003,.6,True)
    # ---- flight-deck windows: retainer frames of bare metal with their screws, wiper sweep left clean
    for sd in (1,-1):
        for i in range(1,len(fus.PN)+1):
            p=fus.pane(i); x=fus.xU(p[:,0]); q=np.c_[x,sd*fus.gfrac(x,p[:,1])]; fr=c.off(q,.040); F_(fr,(168,171,174)); F_(fr,(255,255,255),.7,c.metal); L(c.off(q,.041),.003,.6,True); c.dotsm(c.off(q,.022),.040,.0030,.8,True); c.dotsm(c.off(q,.022),.040,.0026,.8,True,lay=M,rgb=(58,60,64))
    # ---- static ports, probe warnings
    for sd in (1,-1):
        xs,zs=np.mean([(x,z) for x,z,_ in Q.STAT],0); q=c.rect(xs,float(phi_at_z(xs,zs,sd)),.24,abs(Q.STAT[0][1]-Q.STAT[-1][1])+.20,.03); F_(q,(203,206,209)); F_(q,(255,255,255),1.,c.metal); L(q,.004,.9,True); L(c.off(q,.030),.010,1.,True,M,RED)
        for x,z,_ in Q.STAT: a=float(phi_at_z(x,z,sd)); L(c.rect(x,a,.075,.075,.0374),.003,.8,True); [F_(c.rect(x+dx,a+da,.007,.007,.0034),(20,20,22)) for dx in (-.014,0,.014) for da in (-.45,0,.45)]
        c.text('STATIC PORT  KEEP CLEAN',c.met(xs,float(c.g(xs,phi_at_z(xs,Q.STAT[-1][1]-.17,sd))),sd),.030,RED); x,z,_=Q.PITOT[0]; c.text('KEEP CLEAR OF PROBES',c.met(x+.46,float(c.g(x+.46,phi_at_z(x+.46,z+.02,sd))),sd),.030,RED)
    # ---- cabin doors: contrast frame, girt bar marks, handle, hinge covers; emergency exits over the wing
    for key,(xc,wd,z0,z1,kd) in ty.DOORS.items():
        sd=1 if key[-1]=='R' else -1; b=c.side(fus.door_side(key,.050),sd,True); L(b,.030,1.,True,M,(132,140,149)); gu=c.side(fus.door_side(key,.002),sd,True); L(gu,.009,.5,True,M,(40,42,45)); c.dotsm(c.side(fus.door_side(key,.024),sd,True),.045,.0024,.35,True); at=lambda x,z: c.met(x,float(c.g(x,phi_at_z(x,z,sd))),sd)
        if kd=='A':
            zh=z0+.40*(z1-z0); xh=xc-.12*wd; h=c.side(rrect(xh,zh,.27,.11,.03,n=5,ne=3),sd,True); L(h,.005,1.,True); F_(h,(60,63,67),.55); F_(c.side(rrect(xh,zh,.20,.030,.012,n=4,ne=3),sd,True),(200,203,206)); c.text('EXIT',at(xh,zh+.105),.045,RED)
            for z in (z0+.30*(z1-z0),z0+.74*(z1-z0)): q=c.side(rrect(xc-wd/2-.055,z,.085,.17,.02,n=5,ne=3),sd,True); L(q,.004,1.,True); F_(q,(188,191,194),.6)                                                        # hinge arms at the front edge
            L(c.side([(xc-wd/2+.03,z0+.115),(xc+wd/2-.03,z0+.115)],sd),.003,.6); c.dotsm(c.side([(xc-wd/2+.03,z0+.095),(xc+wd/2-.03,z0+.095)],sd),.05,.0024,.4)
        else: h=c.side(rrect(xc,z1-.115,.24,.075,.02,n=5,ne=3),sd,True); L(h,.005,1.,True); F_(h,(60,63,67),.5); zt,rc,ze=getattr(ty,'EXIT_TEXT',(z1-.205,RED,z0+.075)); c.text('PUSH HERE',at(xc,zt),.028,rc); c.text('EMERGENCY EXIT',at(xc,ze),.026,rc)
    for x0,x1 in (((ty.DOORS['2L'][0]-.55,ty.DOORS['3L'][0]+.55),) if '3L' in ty.DOORS and ty.DOORS['3L'][4]=='I' else ()):                                                                                                       # skin doubler round the exits
        for sd in (1,-1): q=c.side(rrect((x0+x1)/2,.32,x1-x0,1.32,.10,n=6,ne=12),sd,True); L(q,.0035,.7,True); c.dotsm(c.off(q,-.02),.03,.0024,.4,True)
    # ---- cargo doors
    for k,(xc,wd,z0,z1) in ty.CARGO.items():
        sd=-1 if k in getattr(ty,'CARGO_L',()) else 1; q=lambda g: c.side(fus.rect_side(xc,wd,z0,z1,.12,g),sd,True); L(q(.05),.004,.7,True); c.dotsm(q(.03),.04,.0025,.4,True); c.dotsm(q(-.03),.04,.0025,.4,True); at=lambda x,z: c.met(x,float(c.g(x,phi_at_z(x,z,sd))),sd)
        h=c.side(rrect(xc,z0+.17,.28,.11,.03,n=5,ne=3),sd,True); L(h,.005,1.,True); F_(h,(60,63,67),.5); F_(c.side(rrect(xc,z0+.17,.22,.030,.012,n=4,ne=3),sd,True),(205,207,210)); v=c.side(rrect(xc,z1-.20,.16,.11,.02,n=4,ne=3),sd,True); L(v,.004,1.,True); c.text('CARGO DOOR  PUSH IN TO OPEN',at(xc,z0+.29),.026,DARK)
        for x in (xc-wd*.32,xc+wd*.32): e=c.side(rrect(x,z1+.015,.16,.05,.012,n=4,ne=3),sd,True); L(e,.004,1.,True); F_(e,(188,191,194),.6)
    for sd,s_ in ((1,'R'),(-1,'L')):
        for w_ in ty.WIN[s_]: L(c.side(fus.window_side(w_,.008),sd,True,step=.05),.006,.45,True,M,(70,74,80))
    # ---- wing-to-body fairing: outline, panels with quick-release fasteners, outlets
    FA=ty.FAIR; fz=np.array(FA['front']); rz=np.array(FA['rear']); X0,X1=ty.BF['x0'],ty.BF['x1']
    for sd in (1,-1):
        top=np.linspace(fz[-1,1],rz[-1,1],20)[1:-1]; o=np.vstack([fz[1:,::-1],np.c_[top,np.full(18,fz[-1,0])],rz[::-1][:-1,::-1]]); o=_soft(o); q=c.side(o,sd); L(q,.006,1.); c.dotsm(q,.045,.0032,.7)
        for a in (128,146,164): q=c.phi(np.c_[(x:=np.linspace(X0+1.1,X1-.9,60)),np.full(60,sd*float(a))],step=9); i=~((x>SLX[0]-.75)&(x<SLX[1]+.75)); [(L(p,.0045,.9),c.dotsm(p+[0,.0016],.08,.0034,.7),c.dotsm(p-[0,.0016],.08,.0034,.7)) for p in (q[x<SLX[0]-.75],q[x>SLX[1]+.75]) if len(p)>1]
    for x in [x for x in np.arange(X0+1.15,X1-.6,1.02) if not (SLX[0]-.45<x<SLX[1]+.45)]: q=c.phi([(x,a) for a in np.linspace(112,180,40)]); [(L(q*[1,s_],.0045,.9),c.dotsm(q*[1,s_]+[.020,0],.08,.0034,.7),c.dotsm(q*[1,s_]-[.020,0],.08,.0034,.7)) for s_ in (1,-1)]
    P=Q.PACK
    for sd in (1,-1):                                                         # louvres of the air-conditioning packs behind their inlets
        xo=P[0]+P[3]+1.75; a=sd*float(phi_at_y(xo,P[1]*.92,False))
        for j in range(8): F_(c.rect(xo+j*.062,a,.036,.46,.016),(22,23,25))
        q=c.rect(xo+.217,a,.60,.58,.04); L(q,.005,1.,True)
    if getattr(Q,'OUTFLOW',None): x,z,sd=Q.OUTFLOW; a=float(phi_at_z(x,z,sd)); q=c.rect(x,a,.40,.26,.04); F_(q,(176,180,184)); F_(q,(255,255,255),.8,c.metal); L(q,.006,1.,True); F_(c.rect(x,a,.32,.075,.02),(24,25,27))                                             # cabin pressure outflow valve
    # ---- service panels at the printed places
    for x,y,_,wd,h,t in Q.SERV:
        a=float(phi_at_y(x,y if y else 1e-3,False)); q=c.rect(x,a,wd,h,.035); L(q,.006,1.,True); c.dotsm(c.off(q,-.022),.06,.0032,.8,True); sd=1 if a>0 else -1; c.text(t,c.met(x,float(c.g(x,a))-sd*(h/2+.045)/fus.girth(x),sd),.028,DARK); F_(c.rect(x-wd/2+.05,a,.04,.07,.010),GREY,.7)
    # ---- tail: cut-out of the trimming tailplane with its scrape plate, access doors of the APU
    h0=float(T.hle(T.H0+.55)); h1=float(T.hte(T.H0+.55)); zt=float(T._hz(T.H0+.45))
    TT=ty.S.h['on']=='fin'
    for sd in (1,-1):
        if not TT: o=[(h0-.35,zt-.42),(h1-.05,zt-.22),(h1-.05,zt+.30),(h0-.35,zt+.62)]; L(c.side(o,sd,True),.004,.8,True); c.dotsm(c.side(o,sd,True),.045,.0028,.5,True)
        q=c.phi([(x,sd*128) for x in np.linspace(TB[0],TB[2],30)]); L(q,.006,1.); c.dotsm(q+[0,sd*.004],.09,.0036,.8); c.text('APU  FIRE ACCESS' if not TT else 'ENGINE 2 ACCESS',c.met(TB[0]+1.,float(c.g(TB[0]+1.,sd*118)),sd),.040,RED)
    for x in TB: q=c.phi([(x,a) for a in np.linspace(128,180,20)]); L(q,.006,1.); L(q*[1,-1],.006,1.)
    L(c.phi([(x,180) for x in np.linspace(TB[0],TB[2],20)]),.006,1.)
    if hasattr(ty,'DUCT'):                                                    # 727: stairs in the belly behind the cabin, closed
        x0,x1,w=ty.DUCT['stairs']
        for sd in (1,-1): k=np.linspace(x0,x1,40); a=np.array([float(phi_at_y(x,w,False)) for x in k]); L(c.phi([(x,sd*v) for x,v in zip(k,a)]),.008,1.); c.dotsm(c.phi([(x,sd*(v-1.6)) for x,v in zip(k,a)]),.06,.0030,.6)
        for x in (x0,x1): a=float(phi_at_y(x,w,False)); [L(c.phi([(x,sd*v) for v in np.linspace(a,180,20)]),.008,1.) for sd in (1,-1)]
        c.text('AFT STAIRS  STAND CLEAR',c.met(x0-.35,float(c.g(x0-.35,150)),1),.034,RED)
    if ty.APU_IN: xc,wd,z0,z1,s_=ty.APU_IN; q=c.side(fus.rect_side(xc,wd,z0,z1,.05,.05),1 if s_=='R' else -1,True); L(q,.006,1.,True); c.dotsm(c.off(q,-.02),.04,.0028,.6,True); c.text('APU AIR INTAKE',c.met(xc,float(c.g(xc,phi_at_z(xc,z1+.12,1 if s_=='R' else -1))),1 if s_=='R' else -1),.034,RED)
    # ---- weathering
    D=c.dirt; rg=np.random.default_rng(5); e=[(XE-1.0,-180),(XE+.7,-180),(XE+.7,180),(XE-1.0,180)]; e=c.phi(e,True,step=3) if not hasattr(ty,'APU_EX') else c.side([(ty.APU_EX[0]+a_,ty.APU_EX[1]+b_) for a_,b_ in ((-.36,-.24),(.30,-.30),(.9,-.42),(.9,.42),(.30,.30),(-.36,.24))],1 if ty.APU_EX[4]=='R' else -1,True); F_(e,(0,0,0),.40,D,blur=.25); F_(e,(52,46,42),.38,M,blur=.30)
    def streak(x,a,ln,wd,al,rgb=(70,62,54)):
        k=1/fus.girth(x); g0=float(c.g(x,a))
        for _ in range(9): dg=rg.normal(0,wd*.35)*k; l=ln*rg.uniform(.35,1.); xs=np.linspace(x,x+l,14); q=np.c_[np.r_[xs,xs[::-1]],np.r_[g0+dg+(wd*.10*(1-(xs-x)/l))*k,(g0+dg-(wd*.10*(1-(xs-x)/l))*k)[::-1]]]; F_(q,rgb,al*rg.uniform(.3,1.),M,blur=.012); F_(q,(0,0,0),al*.8,D,blur=.02)
    for x,_ in Q.DRAIN: streak(mp(x)+.1,180,2.4,.10,.17)
    for s_ in (1,-1): streak(ty.WELL['slot'][1]+.35,s_*158,2.6,.7,.12); streak(P[0]+P[3]+2.3,s_*150,1.6,.4,.08); streak(TB[0]+1.,s_*150,1.8,.5,.08)
    for x,y,_,wd,h,t in Q.SERV:
        if 'WAT' in t or 'WAS' in t: streak(mp(x)+wd/2,float(phi_at_y(mp(x),y or 1e-3,False)),1.3,.2,.08)
    if getattr(Q,'OUTFLOW',None): x,z,sd=Q.OUTFLOW; streak(x+.2,float(phi_at_z(x,z,sd)),2.2,.25,.12)
    streak(TB[0]+.2,176,1.8,.08,.14); streak(ty.NB[1],172,1.6,.4,.08); streak(mp(Q.BEACON[-1][0])+.1,180,1.8,.4,.08)
    for sd,s_ in ((1,'R'),(-1,'L')):
        for x,z in ty.WIN[s_]:
            if rg.random()<.75: l=rg.uniform(.10,.36); zb=z-ty.WIN_H/2-.01; q=c.side([(x-.04,zb),(x+.04,zb),(x+.02+rg.normal(0,.02),zb-l),(x-.01,zb-l)],sd,True); F_(q,(110,108,104),rg.uniform(.02,.055),M,blur=.018)
    c.finish(.235)
def wing(w=8192):
    L_=W.L; c=LiftChart('wing',w,w,dict(w=(L_,(0,0,1,1)))); c.ppm=w/(W.SE-W.Y0); A3=ty.A380; YT=W.YT; r0=ty.ROOT+.2; Fb=W.FLAPS[-1][2] if len(W.FLAPS[-1])>2 else W.FB; Y=lambda a,b,n=60: np.linspace(a,b,n); cv=lambda f,a,b,n=60: np.c_[f(Y(a,b,n)),Y(a,b,n)]; ye=YT-.2
    ch=lambda y: W.te(y)-W.le(y); fs=lambda y: W.le(y)+np.interp(np.asarray(y)/YT,[.11,.29,.4,.7,1.],ty.SPAR_F)*ch(y); hinge=lambda y: np.where(np.asarray(y)<Fb+.1,W.x_sp0(np.minimum(y,Fb)),W.x_al(np.maximum(y,Fb+.2))); _rf=(float(W.x_sp0(Fb))-float(W.le(Fb)))/float(ch(Fb)); rs=lambda y: np.where(np.asarray(y)<Fb,W.x_sp0(np.minimum(y,Fb)),W.le(y)+_rf*ch(y))-np.interp(y,[3,.35*YT,.7*YT,YT],ty.SPAR_R)
    ribs=np.r_[np.arange(r0+.9,Fb,1.18),np.arange(Fb+.5,ye,1.1)]; eng=[abs(e[1]) for e in ty.S.engines if e[1]>0]; near=lambda y,d: any(abs(y-e)<d for e in eng); sl=lambda y: float(W.x_sl(y))
    for up in (True,False):
        c.on('w',up); ln=c.line
        for f,o in ((fs,.03),(rs,-.03)): ln(cv(f,r0,ye,90),.0045,.85); c.dots(cv(f,r0,ye,90)+[o,0],.05,.0027,.45)
        c.dots(cv(fs,r0,ye,90)-[.03,0],.05,.0027,.45); ln(cv(lambda y: fs(y)+.32,r0+.2,ye-.2,90),.003,.20)
        if up:
            for y in ribs: ln([(float(rs(y)),y),(float(hinge(y)),y)],.004,.8)
            for y in ty.SKIN_J: ln([(float(fs(y)),y),(float(rs(y)),y)],.0035,.5)
            y1=Fb-.2
            for f in (lambda y: fs(y)+.12,lambda y: rs(y)-.10): c.each(c.mark,cv(f,r0+.4,y1,80),lambda k,p: k.drawPath(p,paint((34,36,40),.85,.022*c.ppm,dash=[.16*c.ppm,.10*c.ppm])))
            for y in (r0+.45,y1): ln([(float(fs(y))+.12,y),(float(rs(y))-.1,y)],.02,.8,lay=c.mark,rgb=(34,36,40))
            for k in (.24,.47,.65,.84): y=k*YT; x=float(.5*(fs(y)+rs(y))); a=np.linspace(0,2*np.pi,25)[:-1]; ln(np.c_[x+.06*np.cos(a),y+.06*np.sin(a)],.004,.9,True)
            if Q.WGRAV: x,y=mp(Q.WGRAV[0]),Q.WGRAV[1]; x=min(max(x,float(fs(y))+.5),float(rs(y))-.5); a=np.linspace(0,2*np.pi,37)[:-1]; o=np.c_[x+.13*np.cos(a),y+.13*np.sin(a)]; ln(o,.006,1.,True); c.dots(np.c_[x+.17*np.cos(a),y+.17*np.sin(a)],.05,.003,.8,True); c.text('FUEL',lambda q: np.c_[x-.26-q[:,1],y+q[:,0]],.045,RED)          # overwing filler cap
        else:
            a=np.linspace(0,2*np.pi,37)[:-1]
            for i,y in enumerate(np.arange(r0+1.1,YT-.4,.78)):                                              # tank access panels
                if near(y,.6) or (y<ty.GSLOT[2]+.35): continue
                x=float(fs(y)+(rs(y)-fs(y))*(.40 if i%2 else .47)); o=np.c_[x+.15*np.cos(a),y+.235*np.sin(a)]; ln(o,.005,1.,True); c.dots(o*1.,.055,.0034,.8,True); ln(np.c_[x+.185*np.cos(a),y+.27*np.sin(a)],.0035,.5,True)
            for y in np.arange(r0+1.9,ye,.94):
                if near(y,.35): continue
                x0=sl(y); ln([(x0,y),(float(fs(y)),y)],.0045,.95); c.dots([(x0+.02,y+.025),(float(fs(y)),y+.025)],.06,.003,.7)
            for y in ribs: x1=float(W.x_fl(y) if y<Fb else W.x_al(y)); ln([(float(rs(y)),y),(x1,y)],.0045,.9); c.dots([(float(rs(y)),y+.025),(x1,y+.025)],.06,.003,.6)
            y=Q.VENT[1]; x=float(fs(y)+.25); q=[(x,y-.015),(x+.30,y-.070),(x+.33,y-.070),(x+.33,y+.070),(x+.30,y+.070),(x,y+.015)]; c.fill(q,(18,19,21)); c.fill(q,(0,0,0),1.,c.gro)                                                      # NACA vent
            x,y=mp(Q.FUELC[0]),Q.FUELC[1]; x=float(np.clip(x,sl(y)+.22,fs(y)-.18)); o=rrect(x,y,.30,.62,.04,n=5,ne=4); ln(o,.006,1.,True); c.dots(o,.06,.0034,.7,True)                                                                          # refuelling couplings
        for a_,b_ in W.SPOIL:
            if up: q=np.array([(float(W.x_sp0(y))+.05,y) for y in Y(a_+.05,b_-.05,20)]+[(float(W.x_sp1(y))-.05,y) for y in Y(b_-.05,a_+.05,20)]); c.dots(q,.06,.0026,.35,True)
        for _,a_,b_ in ty.FLAPS:
            f0=(lambda y: W.x_sp1(y)+.10) if up else (lambda y: W.x_fl(y)+.10); f1=lambda y: W.te(y)-.10; ln(cv(f1,a_+.05,b_-.05),.0035,.5)
            for y in np.arange(a_+.9,b_-.3,1.75): ln([(float(f0(y)),y),(float(f1(y)),y)],.003,.35); c.dots([(float(f0(y)),y+.03),(float(f1(y)),y+.03)],.06,.0024,.3)
        for _,a_,b_ in ty.AIL:
            for y in np.arange(a_+.5,b_-.2,.95): ln([(float(W.x_al(y)+.06),y),(float(W.te(y)-.06),y)],.003,.35)
        for s_ in ((YT-.02,YT+1.05) if ty.WINGLET else (YT-.35,)): ln([(x,s_) for x in np.linspace(float(W.le(s_)),float(W.te(s_)),24)],.0045,.9); c.dots([(x,s_+.03) for x in np.linspace(float(W.le(s_)),float(W.te(s_)),24)],.05,.0028,.6)
        Ym=W.SLATS[-1][1] if W.SLATS else W.Y0; _nc=(lambda y: W._slc(np.minimum(y,Ym))) if W.SLATS else (lambda y: .62+0*np.asarray(y,float))                    # no slats (747): bare nose of the whole span
        for a_,b_ in ([(max(ty.KRUEGER[0][0],Q.LAND[1]+.05),ty.KRUEGER[-1][1])] if up and ty.KRUEGER else []): metal_le(c,W,a_,b_,lambda y: W.le(y)+.22*W._slc(y),0,False,0.)           # inboard leading edge above the Krueger flaps
        #                                                                                   # bare metal leading edges
        for a_,b_,k,e in [(p,q,.34,e) for p,q,e in runs(ty.DROOPS,.25)]+[(p,q,.50 if up else .80,e) for p,q,e in runs(W.SLATS,1 if ty.DROOPS else .25)]+([(Ym+.05,W.SE-.02,.5,1)] if ty.WINGLET else [(Ym+.05,W.SE-.02,.5,1)]):
            f=lambda y: W.le(y)+k*(_nc(y) if up else .36*_nc(y))*np.clip((W.SE-np.asarray(y))/2.4,.12,1); metal_le(c,W,a_,b_,f,e,b_<W.SE-.1)
        rg=np.random.default_rng(3+up)
        def st(y,x0,l,wd,al,rgb=(74,66,58)): q=[(x0,y-wd),(x0,y+wd),(x0+l,y+wd*.4),(x0+l,y-wd*.4)]; c.fill(q,rgb,al,c.mark,blur=.014); c.fill(q,(0,0,0),al,c.dirt,blur=.02)
        for _ in range(150 if up else 230): y=rg.uniform(r0+.2,ye); st(y,float(hinge(y))-rg.uniform(0,.4),rg.uniform(.3,1.5),rg.uniform(.006,.03),rg.uniform(.02,.09))
        for _ in range(120): y=rg.uniform(r0+.2,ye); st(y,float(fs(y))+rg.uniform(-.3,.6),rg.uniform(.4,2.6),rg.uniform(.01,.05),rg.uniform(.01,.035),(96,92,86))
        if not up:
            for y in eng: x0=float(W.te(y))-.52*float(ch(y)); x1=float(W.te(y))-.25; q=[(x0,y-1.4),(x0,y+1.4),(x1,y+1.8),(x1,y-1.8)]; c.fill(q,(52,46,40),.15,c.mark,blur=.35); c.fill(q,(0,0,0),.28,c.dirt,blur=.35)
            g0,g1,gy=ty.GSLOT; q=[(g0+.1,gy-1.2),(g0+.1,gy+.3),(g1+1.2,gy+.5),(g1+1.2,gy-1.4)]; c.fill(q,(84,76,66),.12,c.mark,blur=.3)
            for y in W.FTF:
                for _ in range(26): st(y+rg.normal(0,.22),float(W.te(y))-rg.uniform(.2,2.4),rg.uniform(.3,1.4),rg.uniform(.008,.03),rg.uniform(.03,.11))
    c.metric(); c.finish(.30,.26)
def tail(w=4096,h=8192):
    c=LiftChart('tail',w,h,dict(f=(T.FL,(0,0,1,.62)),h=(T.HL,(0,.62,1,1)))); c.ppm=T.PPM; z0,z1=T.ZF+.15,(T.HR[1]+.012 if T.HR else T.V1-.42); H0,H1=T.H0+.7,T.H1-.85; ez=T.x_el
    for up in (True,False):
        c.on('f',up); z=np.linspace(z0,z1,60); f=lambda k,zz=z: np.c_[T.vle(zz)+k*(T.vte(zz)-T.vle(zz)),zz]; fr=lambda d: np.c_[T.x_ru(z)-d,z]
        for q in (f(.115),fr(.32)): c.line(q,.0045,.9); c.dots(q+[.03,0],.05,.0027,.5); c.dots(q-[.03,0],.05,.0027,.5)
        for zz in np.arange(z0+.45,z1-.3,1.1): x0=float(T.vle(zz)); c.line([(x0,zz),(x0+.115*(float(T.vte(zz))-x0),zz)],.0045,.9); c.line([(float(T.x_ru(zz))-.32,zz),(float(T.x_ru(zz)),zz)],.004,.8)
        c.line([(x,z1) for x in np.linspace(float(T.vle(z1)),float(T.vte(z1)),20)],.0045,1.); c.dots([(x,z1-.03) for x in np.linspace(float(T.vle(z1-.03)),float(T.vte(z1-.03)),20)],.05,.0027,.6)
        k=(T.V1-T.ZF)/8.5; za,zb=T.ZF+1.9*k,T.ZF+3.6*k; c.line([(float(T.vle(a))+b,a) for a,b in ((za,.10),(zb,.10),(zb,.62),(za,.62))],.005,1.,True); zc=(za+zb)/2; x0=float(T.vle(zc)); c.text('HF ANTENNA',lambda q,xx=x0,s_=(1 if up else -1): np.c_[xx+1.05+s_*q[:,0],zc+q[:,1]],.034,(150,156,164))                         # HF antenna in the fin root (D)
        x0=float(T.vle(z1-.5)); o=rrect(x0+.42*(float(T.vte(z1-.5))-x0),z1-.42,.75,.22,.03,n=5,ne=4); c.line(o,.004,.7,True)                                                                                                                                          # VOR antenna in the fin tip
        for zz in np.arange(z0+.25,z1-.1,.95): c.line([(float(T.x_ru(zz))+.06,zz),(float(T.vte(zz))-.05,zz)],.003,.4); c.dots([(float(T.x_ru(zz))+.06,zz+.03),(float(T.vte(zz))-.05,zz+.03)],.06,.0024,.35)
        c.on('h',up); y=np.linspace(H0,H1,50); g=lambda k: np.c_[T.hle(y)+k*(T.hte(y)-T.hle(y)),y]; e=lambda d: np.c_[ez(y)-d,y]
        for q in (g(.13),e(.22)): c.line(q,.0045,.9); c.dots(q+[.03,0],.05,.0027,.5); c.dots(q-[.03,0],.05,.0027,.5)
        for yy in np.arange(H0+.35,H1-.1,.9): x0=float(T.hle(yy)); c.line([(x0,yy),(x0+.13*(float(T.hte(yy))-x0),yy)],.0045,.9); c.line([(float(ez(yy))-.22,yy),(float(ez(yy)),yy)],.004,.8); c.line([(float(ez(yy))+.06,yy+.3),(float(T.hte(yy))-.05,yy+.3)],.003,.4)
        HJ=getattr(ty,'TIP_E',H1); c.line([(x,HJ) for x in np.linspace(float(T.hle(HJ)),float(T.hte(HJ)),20)],.0045,.9); c.dots([(x,HJ-.03) for x in np.linspace(float(T.hle(HJ-.03)),float(T.hte(HJ-.03)),20)],.05,.0027,.6); yy=np.linspace(H0-.2,getattr(ty,"TIP_E",T.H1-.05),60); q=np.vstack([np.c_[T.hle(yy),yy],np.c_[T.hle(yy)+.20*np.clip((T.H1-yy)/1.3,.12,1),yy][::-1]]); c.fill(q,(255,255,255),1.,c.metal); c.fill(q,(196,199,203),1.); c.line(q[60:],.003,.5)
        rg=np.random.default_rng(11+up)
        for _ in range(110): y_=rg.uniform(H0,H1); x0=float(ez(min(y_,H1-.2)))-rg.uniform(0,.5); q=[(x0,y_-.012),(x0,y_+.012),(x0+rg.uniform(.3,1.2),y_)]; c.fill(q,(78,72,66),rg.uniform(.02,.08),c.mark,blur=.012); c.fill(q,(0,0,0),rg.uniform(.03,.1),c.dirt,blur=.02)
    c.metric(); c.finish(.24,.26)
def nacelle():
    """joints: end of the lip, inlet cowl / fan cowl, fan cowl / reverser sleeve;  a = 0 on top"""
    c=NacChart(); C=2*np.pi*c.R0; an=lambda d: np.radians(d)*c.R0; circ=lambda x: np.array([(x,a) for a in np.linspace(-.02,C+.02,200)]); s0,s1,XE=E.ST[0],E.ST[1],E.XE; l0=E.XLIP if hasattr(E,'XLIP') else .29; mid=.5*(s1+XE); f_=lambda k: s0+(s1-s0)*k; r_=lambda k: s1+(XE-s1)*k
    for x in (s0,s1): c.line(circ(x),.005,1.); c.dots(circ(x+.024),.042,.0028,.6); c.dots(circ(x-.024),.042,.0028,.6)
    c.dots(circ(l0+.03),.042,.0030,.7)
    for a in (180,12,-12): c.line([(s0,an(a)),(XE,an(a))],.006,1.); c.dots([(s0+.03,an(a)+.028),(s1-.03,an(a)+.028)],.07,.0030,.5)
    c.line([(l0,an(180)),(s0,an(180))],.004,.6)
    for a in (55,-55,118,-118): c.line([(s1,an(a)),(XE-.1,an(a))],.003,.22)
    for x in np.r_[np.linspace(s0+.16,s1-.16,3),np.linspace(s1+.25,XE-.35,4)]: o=rrect(x,an(180),.15,.075,.018,n=5,ne=3); c.line(o,.005,1.,True); c.fill(o,(176,180,184)); c.fill(rrect(x,an(180),.105,.026,.01,n=4,ne=2),(90,94,98))                     # latches
    for sd in (1,-1):
        r=1 if sd<0 else -1
        for x,a,w_,h_,t in ((f_(.42),sd*98,.30,.28,'OIL TANK ACCESS'),(f_(.55),sd*134,.26,.22,'STARTER VALVE'),(f_(.30),sd*150,.20,.17,'IDG'),(r_(.22),sd*72,.30,.20,'PRESSURE RELIEF'),(.62*s0,sd*150,.20,.17,'P2/T2')):
            o=rrect(x,an(a),w_,h_,.03,n=6,ne=4); c.line(o,.006,1.,True); c.dots(rrect(x,an(a),w_-.04,h_-.04,.025,n=5,ne=4),.05,.0032,.75,True); c.text(t,lambda q,x=x,a=a,h_=h_: np.c_[x+r*q[:,0],an(a)-sd*(h_/2+.045)-sd*q[:,1]],.026,DARK)
        for x in (f_(.10),f_(.90)): b=np.linspace(0,2*np.pi,21)[:-1]; o=np.c_[x+.028*np.cos(b),an(sd*30)+.028*np.sin(b)]; c.line(o,.005,1.,True); c.fill(o,(150,154,158)); c.text('HOIST POINT',lambda q,x=x: np.c_[x+r*q[:,0],an(sd*30)+sd*.060-sd*q[:,1]],.021,RED)
        c.text('DANGER  AIR INTAKE - KEEP CLEAR',lambda q: np.c_[l0+.52+r*q[:,0],an(sd*112)-sd*q[:,1]],.030,RED); c.line(rrect(l0+.52,an(sd*112),.80,.078,.016,n=4,ne=6),.007,1.,True,c.mark,RED)
        c.text('NO STEP',lambda q: np.c_[f_(.5)+r*q[:,0],an(sd*22)-sd*q[:,1]],.042,DARK); c.text('THRUST REVERSER  STAND CLEAR',lambda q: np.c_[r_(.55)+r*q[:,0],an(sd*104)-sd*q[:,1]],.030,RED)
    rg=np.random.default_rng(9)
    for _ in range(240): a=rg.normal(180,46); x=rg.choice([s0,s1,f_(.4),r_(.4)])+rg.uniform(0,.12); l=rg.uniform(.15,1.0); q=[(x,an(a)-.005),(x,an(a)+.005),(x+l,an(a)+.002),(x+l,an(a)-.002)]; al=rg.uniform(.03,.14); c.fill(q,(70,60,50),al,c.mark,blur=.008); c.fill(q,(0,0,0),al,c.dirt,blur=.012)
    q=lambda a: [(a,-.1),(XE+.2,-.1),(XE+.2,C+.1),(a,C+.1)]; c.fill(q(XE-.35),(0,0,0),.25,c.dirt,blur=.12); c.fill(q(XE-.25),(62,54,48),.20,c.mark,blur=.10); c.finish(.225,.24)
def atlases():
    d=MODEL+'/textures/'; os.makedirs(d,exist_ok=True); rg=np.random.default_rng(4)
    # cabin windows 4x4: tiles 0-11 open / part shade, 12-15 closed
    n=512; B=np.zeros((4*n,4*n,3),np.float32); Em=np.zeros_like(B); y,x=np.mgrid[0:n,0:n]/n
    for t in range(16):
        r,q=divmod(t,4); warm=np.array([1.,.80,.56]) if t%3 else np.array([.72,.82,1.]); g=.030+.045*np.clip(1-((x-.5)**2*2.6+(y-.42)**2*1.6),0,1); col=g[...,None]*np.array([.92,.96,1.05]); em=(.16+.95*np.exp(-((x-.5-rg.uniform(-.25,.25))**2*5+(y-.12)**2*9)))[...,None]*warm*rg.uniform(.45,1.)
        # seat back / passenger silhouettes and side-wall frame
        cx=rg.uniform(.15,.85); ty=rg.uniform(.50,.70); seat=np.clip((1-((np.abs(x-cx)/.30)**3.2+(np.clip(ty+.18-y,0,1)/.18)**2.4))*2.2,0,1)*np.clip((y-ty)*9,0,1)*.8; col=col*(1-.65*seat[...,None])+seat[...,None]*np.array([.012,.016,.026]); em=em*(1-.86*seat[...,None])
        if t%5==1: hx=cx+rg.uniform(-.05,.05); head=np.clip((.115-np.hypot(x-hx,(y-.47)*.9))*30,0,1); col=col*(1-.7*head[...,None]); em=em*(1-.85*head[...,None])
        fr=np.clip((np.maximum(np.abs(x-.5)/.5,np.abs(y-.5)/.5)-.84)*9,0,1)[...,None]; col=col*(1-fr)+fr*np.array([.30,.30,.29]); em=em*(1-fr)+fr*warm*.20
        sh=[0,0,.18,0,.32,0,.5,.12,0,.62,0,.25,1,1,1,.93][t]
        if sh: m=np.clip((sh-y)*n/3,0,1)[...,None]*(1-fr*.0); s_=(.62+.03*np.sin(y*n*.25))[...,None]*np.array([.93,.93,.90]); lip=np.clip(1-np.abs(y-sh)*n/7,0,1)[...,None]; col=col*(1-m)+m*s_*.72*(1-.45*lip); em=em*(1-m)+m*warm*.055
        B[r*n:(r+1)*n,q*n:(q+1)*n]=col; Em[r*n:(r+1)*n,q*n:(q+1)*n]=em
    save(to_srgb(B),d+'cabin_windows.png'); save(to_srgb(np.clip(Em,0,1)),d+'cabin_windows_emissive.png')
    # spinner: left half spiral, right half motion-blurred
    n=1024; l=Layer(2*n,n); cv=l.c; cv.drawRect(skia.Rect.MakeWH(2*n,n),paint((24,25,28))); p=skia.Path(); th=np.linspace(0,2*np.pi*1.05,160); r=.05+.40*(th/th[-1])**.9; wd=.016+.036*np.sin(np.pi*np.clip(th/th[-1],0,1))**.8; o=np.r_[np.c_[(r+wd)*np.cos(th),(r+wd)*np.sin(th)],np.c_[(r-wd)*np.cos(th),(r-wd)*np.sin(th)][::-1]]; cv.drawPath(polypath((o+.5)*n,True),paint((235,237,240)))
    yy,xx=np.mgrid[0:n,0:n]/n-.5; rr=np.hypot(xx,yy); prof=np.interp(rr,r,2*wd/(2*np.pi*np.maximum(r,.03))*.95,left=.3,right=0.); a=l.rgba().copy(); v=to_lin(np.array([24,25,28]))+(to_lin(np.array([235,237,240]))-to_lin(np.array([24,25,28])))*np.clip(prof,0,1)[...,None]; a[:,n:,:3]=to_srgb(v); save(a[...,:3],d+'spinner.png')
    # blurred fan disc
    n=2048; yy,xx=np.mgrid[0:n,0:n]/n-.5; rr=np.hypot(xx,yy)/.49; th=np.arctan2(yy,xx); al=np.interp(rr,[0,.27,.30,.6,.9,.985,1.,1.02],[0,0,.90,.80,.66,.58,.0,0]); sh=.17+.10*np.cos(2*(th-.6))+.045*np.cos(4*th+1)+.03*np.cos(2*E.D['nb']*th+rr*9)*np.clip(rr-.3,0,1)*.25; c_=np.clip(sh*np.interp(rr,[0,.3,.8,1],[.55,.62,1.,1.12]),0,1); rgb=to_srgb(np.stack([c_*.98,c_,c_*1.04],-1)); save(np.dstack([rgb,(np.clip(al,0,1)*255).astype(np.uint8)]),d+'fan_blur.png')
    # acoustic liner: perforated sheet, splice lines
    n=1024; l=Layer(n,n); cv=l.c; cv.drawRect(skia.Rect.MakeWH(n,n),paint((172,175,178))); pt=paint((84,87,90)); st=16
    for j in range(n//st+1):
        for i in range(n//st+1): cv.drawCircle(i*st+(st/2 if j%2 else 0),j*st,3.3,pt)
    save(l.rgba()[...,:3],d+'liner.png')
    # tyre: u around, v across (tread in the middle, side walls outside)
    w,h=8192,1024; l=Layer(w,h); cv=l.c; cv.drawRect(skia.Rect.MakeWH(w,h),paint((37,37,39))); cv.drawRect(skia.Rect.MakeLTRB(0,h*.28,w,h*.72),paint((52,51,50)))
    for v,a in ((.735,.5),(.765,.3),(.955,.6),(.985,.5)): 
        for q in (v,1-v): cv.drawRect(skia.Rect.MakeLTRB(0,h*q-1.5,w,h*q+1.5),paint((22,22,23),a))
    cir=2*np.pi*.92*E.ty.FDM['main']['tyre_radius']; pw=2.45*E.ty.FDM['main']['tyre_w']; 
    def tx(t,u,v,size,flip,weight=700,rgb=(70,70,72)):
        g,wd=text_path(t,'Helvetica Neue',weight,1.,.12); s_=size; fx=lambda q:(np.c_[u*w-(q[:,0]-wd/2)*s_*w/cir,v*h-(q[:,1]-.5)*s_*h/pw] if not flip else np.c_[u*w+(q[:,0]-wd/2)*s_*w/cir,(1-v)*h+(q[:,1]-.5)*s_*h/pw]); cv.drawPath(warp(g,fx,2),paint(rgb))
    for f in (0,1):
        for u,t,s_ in ((.13,'SKYLINE',.048),(.63,'SKYLINE',.048),(.31,'AERO RADIAL',.032),(.81,'AERO RADIAL',.032),(.47,E.ty.TYRE,.018),(.97,'TUBELESS  REINFORCED',.018)): tx(t,u,.865,s_,f)
    a=l.rgba()[...,:3].astype(np.float32); a*=(1+.10*noise(w,h,64,8,2)[...,None]+.06*noise(w,h,900,120,3,2)[...,None]); a[int(h*.28):int(h*.72)]+=np.array([9,8,6])*(.6+.6*noise(w,int(h*.72)-int(h*.28),30,4,8)[...,None]); save(np.clip(a,0,255).astype(np.uint8),d+'tyre.jpg',92)
if __name__=='__main__':
    import time
    for j in sys.argv[1:] or ['fuselage','wing','tail','nacelle','atlases']: t=time.time(); globals()[j](); print(j,round(time.time()-t,1),'s',flush=True)
