"""Livery-independent surface detail: panel lines, fasteners, stencils, metal areas and weathering for the four painted charts, plus small
atlases.  Results are cached as arrays (cache/<chart>.npz) and written as ORM + normal maps; livery.py combines them with a paint scheme."""
import numpy as np, os, sys
from texkit import *; from geom import Polygon,rounded_poly,rrect
import shapely, shapely.affinity, shapely.ops
import fuselage as fus, wing as W, tail as T, engine as E, variant as VA
from fuselage import phi_at_z,phi_at_y,fuse_uv_x,gfrac,XS,SPAN
HERE=os.path.dirname(os.path.abspath(__file__)); MODEL=VA.MODEL; CACHE=os.path.join(MODEL,'src','.cache')
XG=65.; MASKX=2.75                                       # end of the fuselage chart; front part of the lateral pane that the mask joins (other types set their own)
DARK=(26,28,31); GREY=(120,127,134); RED=(176,28,30)
class Chart:
    """layers + helpers for one texture"""
    def __init__(s,name,w,h,mu,mv): s.name,s.w,s.h=name,w,h; s.mu,s.mv=mu,mv; s.mark=Layer(w,h); s.gro=Layer(w,h); s.fas=Layer(w,h); s.metal=Layer(w,h); s.dirt=Layer(w,h); s.ppm=1/np.mean([np.mean(mu),np.mean(mv)])
    def maps(s,pts): """aircraft coords -> list of (pixels,(clip rect))"""; raise NotImplementedError
    def each(s,lay,pts,fn,close=False,step=.12):
        q=dens(pts,step,close)
        for px,cl in s.maps(q): c=lay.c; c.save(); c.clipRect(skia.Rect.MakeLTRB(*cl)); fn(c,polypath(px,close)); c.restore()
    def line(s,pts,w=.0045,a=1.,close=False,lay=None,rgb=(0,0,0),dash=None,blur=0,step=.12): s.each(lay or s.gro,pts,lambda c,p: c.drawPath(p,paint(rgb,a,max(w*s.ppm,1.15),blur=blur*s.ppm,dash=None if dash is None else [d*s.ppm for d in dash])),close,step)
    def fill(s,pts,rgb=DARK,a=1.,lay=None,blur=0,step=.12): s.each(lay or s.mark,pts,lambda c,p: c.drawPath(p,paint(rgb,a,blur=blur*s.ppm)),True,step)
    def dots(s,pts,pitch=.05,r=.0035,a=.8,close=False,off=0.,lay=None,rgb=(0,0,0)):
        q=dens(pts,.02,close); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=max(1,int(L[-1]/pitch)); t=(np.arange(n)+.5)*L[-1]/n; P=np.c_[np.interp(t,L,q[:,0]),np.interp(t,L,q[:,1])]
        if off: d=np.gradient(P,axis=0) if len(P)>1 else np.array([[1.,0]]); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; P=P+np.c_[-d[:,1],d[:,0]]*off
        for px,cl in s.maps(P):
            c=(lay or s.fas).c; c.save(); c.clipRect(skia.Rect.MakeLTRB(*cl)); p=paint(rgb,a); rr=max(r*s.ppm,.75); [c.drawCircle(float(x),float(y),rr,p) for x,y in px if cl[0]-4<x<cl[2]+4 and cl[1]-4<y<cl[3]+4]; c.restore()
    def panel(s,pts,w=.004,a=.9,fast=.055,close=True,tone=0.,fr=.003):
        s.line(pts,w,a,close)
        if fast:
            g=Polygon(dens(pts,.1,True)).buffer(-.022)
            if g.geom_type=='Polygon' and not g.is_empty: s.dots(np.asarray(g.exterior.coords)[:-1],fast,fr,.55,True)
        if tone: s.fill(pts,(0,0,0),tone)
    def text(s,txt,fn,size,rgb=DARK,a=1.,fam='Helvetica Neue',weight=700,track=0.,lay=None,anchor=.5,**k):
        """fn: local metres (reading direction, up) -> aircraft 2-D coords"""
        g,w=text_path(txt,fam,weight,size,track,**k); o=np.array([w*anchor,size*.5])
        n=len(s.maps(fn(np.zeros((1,2)))))
        for i in range(n):
            cl=s.maps(fn(np.zeros((1,2))))[i][1]; p=warp(g,lambda q: s.maps(fn(q-o))[i][0],3); c=(lay or s.mark).c; c.save(); c.clipRect(skia.Rect.MakeLTRB(*cl)); c.drawPath(p,paint(rgb,a)); c.restore()
        return w
    def finish(s,rough,metal_rough=.24,waves=None,ao=None):
        """bake ORM / normal, keep what the livery stage needs"""
        g=s.gro.a().astype(np.float32)/255; f=s.fas.a().astype(np.float32)/255; m=s.metal.a().astype(np.float32)/255; d=np.clip(s.dirt.a().astype(np.float32)/255,0,1)
        H=-.0011*g-.00035*f; N=normal_from_height(H,s.mu,s.mv); os.makedirs(MODEL+'/textures',exist_ok=True); save(N,f'{MODEL}/textures/{s.name}_normal.png'); del N,H
        R=rough*(1-m)+metal_rough*m+.30*d*(1-m*.5)+.22*g; A=1-.55*g-.12*f; o=np.empty((s.h//2,s.w//2,3),np.uint8); half=lambda v: v.reshape(s.h//2,2,s.w//2,2).mean((1,3))
        for i,v in enumerate((A,np.clip(R,.05,1),m)): o[...,i]=np.clip(half(v)*255+.5,0,255)
        save(o,f'{MODEL}/textures/{s.name}_orm.jpg',94); os.makedirs(CACHE,exist_ok=True); np.savez(f'{CACHE}/{s.name}.npz',gro=(g*255).astype(np.uint8),fas=(f*255).astype(np.uint8),metal=(m*255).astype(np.uint8),dirt=(d*255).astype(np.uint8),mark=s.mark.rgba())
# =================================================================== fuselage
class FuseChart(Chart):
    """2-D coords: (x, g) with g = signed girth fraction (+ right); helper converters from side / plan views.  x = design station; with c.plug(): real one"""
    inplug=False
    def plug(s):
        class P:
            def __enter__(p): s.inplug=True; p.r=VA.real(); p.r.__enter__()
            def __exit__(p,*a): s.inplug=False; p.r.__exit__()
        return P()
    def __init__(s,w=8192):
        s.gx=np.linspace(0,66,600); super().__init__('fuselage',w,w,SPAN/w,1.); x=np.linspace(0,1,w)*SPAN-.1
        gm=np.empty((w,w),np.float32); mode=VA.real(); mode.__enter__(); [gm.__setitem__((slice(k*w//2,(k+1)*w//2),slice(None)),(np.maximum(fus.girth(np.clip(x+k*XS,.02,float(VA.R(fus.XE)))),.05)/(.246*w)).astype(np.float32)[None]) for k in (0,1)]; mode.__exit__(); s.mv=gm; s.ppm=w/SPAN
    def maps(s,p):
        p=np.asarray(p,float); o=[]
        if VA.PLUGS and not s.inplug: p=np.c_[VA.R(p[:,0]),p[:,1]]
        for k in (0,1):
            if p[:,0].max()<XS*k-.12 or p[:,0].min()>XS*(k+1)+.12: continue
            o.append((np.c_[(p[:,0]-XS*k+.1)/SPAN*s.w,(.25+.5*k+.246*p[:,1])*s.h],(0,s.h*.5*k,s.w,s.h*.5*(k+1))))
        return o
    def g(s,x,phi): r=gfrac(np.asarray(x,float),np.asarray(phi,float)); return r if np.ndim(x) or np.ndim(phi) else float(np.squeeze(r))
    # line/dens work in mixed units, so convert first with fine metric sampling
    def side(s,xz,sd=1,close=False,step=.10): q=dens(xz,step,close); ph=phi_at_z(q[:,0],q[:,1],sd); return np.c_[q[:,0],s.g(q[:,0],ph)]
    def top(s,xy,up=True,close=False,step=.10): q=dens(xy,step,close); return np.c_[q[:,0],s.g(q[:,0],phi_at_y(q[:,0],q[:,1],up))]
    def phi(s,xp,close=False,step=.5): q=dens(xp,step,close); return np.c_[q[:,0],s.g(q[:,0],q[:,1])]
    def met(s,xc,gc,sd,flip=False):
        """local metres at (xc,gc): reading direction towards the tail on the left side, towards the nose on the right"""
        dr=1 if sd<0 else -1; k=1/fus.girth(xc)
        return lambda q: np.c_[xc+dr*q[:,0],gc-sd*q[:,1]*k]
    def dotsm(s,pts,pitch,r,a,close=False,lay=None,rgb=(0,0,0),off=0.):
        """evenly spaced dots with metric pitch"""
        q=np.vstack([pts,pts[:1]]) if close else np.asarray(pts,float); G=fus.girth(np.clip(q[:,0],.05,XG)); d=np.hypot(np.diff(q[:,0]),np.diff(q[:,1])*(G[1:]+G[:-1])/2); L=np.r_[0,np.cumsum(d)]; n=max(1,int(L[-1]/pitch)); t=(np.arange(n)+.5)*L[-1]/n; P=np.c_[np.interp(t,L,q[:,0]),np.interp(t,L,q[:,1])]
        for px,cl in s.maps(P):
            c=(lay or s.fas).c; c.save(); c.clipRect(skia.Rect.MakeLTRB(*cl)); p=paint(rgb,a); rr=max(r*s.ppm,.8); [c.drawCircle(float(x),float(y),rr,p) for x,y in px]; c.restore()
    def raw(s,lay,q,fn,close=False):
        for px,cl in s.maps(q): c=lay.c; c.save(); c.clipRect(skia.Rect.MakeLTRB(*cl)); fn(c,polypath(px,close)); c.restore()
    def ln(s,q,w=.0045,a=1.,close=False,lay=None,rgb=(0,0,0),dash=None,blur=0): s.raw(lay or s.gro,q,lambda c,p: c.drawPath(p,paint(rgb,a,max(w*s.ppm,1.1),blur=blur*s.ppm,dash=None if dash is None else [d*s.ppm for d in dash])),close)
    def fl(s,q,rgb=DARK,a=1.,lay=None,blur=0): s.raw(lay or s.mark,q,lambda c,p: c.drawPath(p,paint(rgb,a,blur=blur*s.ppm)),True)
    def rect(s,xc,phc,w,h,r=.03,sd=None):
        """rounded rectangle centred at (x, polar angle), metric size -> chart outline"""
        gc=float(s.g(xc,phc)); k=1/fus.girth(xc); o=rrect(0,0,w,h,r,n=5,ne=6); return np.c_[xc+o[:,0],gc+o[:,1]*k]
    def off(s,q,d):
        """metric offset of a chart outline"""
        k=float(fus.girth(q[:,0].mean())); g=Polygon(q*[1,k]).buffer(d,quad_segs=8); return np.asarray(g.exterior.coords)[:-1]/[1,k]
def cockpit_mask():
    """black surround of the flight-deck windows in the developed (x, girth) plane of the right side; closed over the crown line"""
    q=[]; 
    for i in (1,2,3): p=fus.pane(i); x=fus.xU(p[:,0]); q.append(np.c_[x,gfrac(x,p[:,1])*fus.girth(x)])
    H=lambda *a: shapely.MultiPoint(np.vstack(a)).convex_hull
    g=shapely.ops.unary_union([Polygon(a).buffer(.080,quad_segs=12) for a in q]+[H(q[0],q[1][q[1][:,0]<MASKX]).buffer(.055),H(q[1],q[2]).buffer(.072)]); x0,x1=q[0][:,0].min(),q[0][q[0][:,1]<.25][:,0].max(); g=g.union(shapely.box(x0-.075,-.3,x1+.075,.3)); g=g.union(shapely.affinity.scale(g,1,-1,origin=(0,0)))
    g=g.buffer(.75,quad_segs=32).buffer(-.75,quad_segs=32).buffer(-.10,quad_segs=16).buffer(.10,quad_segs=16)
    from scipy.ndimage import gaussian_filter1d as gf
    keep=shapely.ops.unary_union([Polygon(a*[1,s_]).buffer(.052,quad_segs=12) for a in q for s_ in (1,-1)])
    for sig,grow in ((20,.022),(7,.0)): e=g.exterior; t=np.arange(0,e.length,.01); b=np.array([e.interpolate(v).coords[0] for v in t]); g=Polygon(gf(b,sig,axis=0,mode='wrap')).buffer(grow).union(keep).buffer(.25,quad_segs=24).buffer(-.25,quad_segs=24)
    return g
def fuselage(w=8192):
    c=FuseChart(w); L=c.ln; F_=c.fl; M=c.mark
    circ=lambda x,a0=-180,a1=180: c.phi([(x,a0),(x,a1)],step=2.)
    # ---- radome joint + diverter strips
    rj=c.phi([(1.36+.10*(np.abs(a)/180),a) for a in np.linspace(-180,180,181)]); L(rj,.006); c.dotsm(rj+[.03,0],.09,.0045,.7)
    for a in (-150,-110,-70,-30,30,70,110,150): q=c.phi([(x,a) for x in np.linspace(.42,1.26,20)]); L(q,.006,.55,lay=M,rgb=(150,152,150)); c.dotsm(q,.03,.0028,.9,lay=M,rgb=(120,122,120))
    # ---- section joints with double fastener rows and shell splices
    for x in (5.55,8.20,20.05,36.62,41.0,54.15,58.35):
        q=circ(x); L(q,.004,.75)
        for d,p in ((-.028,.045),(.028,.045),(-.062,.06),(.062,.06)): c.dotsm(q+[d,0],p,.0026,.34)
    for a in (-52,52,-122,122):
        for x0,x1 in ((8.2,20.05),(20.05,36.62),(41.0,54.15)): q=c.phi([(x,a) for x in np.linspace(x0,x1,80)]); L(q,.0035,.55); c.dotsm(q+[0,.0022],.055,.0024,.28); c.dotsm(q-[0,.0022],.055,.0024,.28)
    for sd in (1,-1): q=c.phi([(x,sd*np.interp(x,[1.5,5.55],[120,118])) for x in np.linspace(1.46,5.55,30)]); L(q,.0035,.5)
    # nose skin panels and avionics hatch
    L(circ(3.95,62,180)+[0,0],.0035,.5); L(circ(3.95,-180,-62),.0035,.5)
    for q in (c.rect(5.95,180,.62,.80,.05),c.rect(6.75,166,.42,.32,.03),c.rect(5.30,-160,.36,.30,.03),c.rect(4.95,158,.30,.22,.02)): L(q,.005,1.,True); c.dotsm(c.off(q,-.022),.05,.003,.6,True)
    # ---- cockpit surround: gloss black mask, window-frame screws, escape hatch
    k=cockpit_mask(); 
    q=np.asarray(k.exterior.coords)[:-1]; F_(np.c_[q[:,0],q[:,1]/fus.girth(q[:,0])],(10,11,13))
    for sd in (1,-1):
        for i in (1,2,3): p=fus.pane(i); x=fus.xU(p[:,0]); q=np.c_[x,sd*gfrac(x,p[:,1])]; L(c.off(q,.052),.003,.5,True); c.dotsm(c.off(q,.03),.045,.0032,.8,True); c.dotsm(c.off(q,.03),.045,.0028,.8,True,lay=M,rgb=(58,60,64))
    hx=c.top([(3.80,.52),(4.52,.52),(4.52,1.06),(3.80,1.06)],close=True); L(hx,.007,1.,True); c.dotsm(c.off(hx,.03),.05,.003,.6,True); F_(c.top([(4.10,.76),(4.24,.76),(4.24,.82),(4.10,.82)],close=True),GREY,.9)
    # ---- probe area plates, static ports
    for sd in (1,-1):
        for x in (14.70,15.42,16.14):
            q=c.rect(x,float(phi_at_z(x,-2.0,sd)),.30,.22,.02); F_(q,(203,206,209)); F_(q,(255,255,255),1.,c.metal); L(q,.004,.9,True); L(c.off(q,.035),.012,1.,True,M,RED)
            for dx in (-.05,.05): F_(c.rect(x+dx,float(phi_at_z(x,-2.0,sd)),.016,.016,.0079),(20,20,22))
            c.text('STATIC PORT  KEEP CLEAN',c.met(x,float(c.g(x,phi_at_z(x,-2.23,sd))),sd),.032,RED)
        c.text('KEEP CLEAR OF PROBES',c.met(2.55,float(c.g(2.55,phi_at_z(2.55,-1.0,sd))),sd),.036,RED)
    # ---- passenger doors: contrast band, handle, sill placards
    for key,(xc,wd,z0,z1) in fus.DOORS.items():
        for sd in (1,-1):
            b=c.side(fus.door_side(key,.062),sd,True); L(b,.038,1.,True,M,(132,140,149)); gu=c.side(fus.door_side(key,.002),sd,True); L(gu,.010,.5,True,M,(40,42,45)); c.dotsm(c.side(fus.door_side(key,.030),sd,True),.05,.0026,.35,True)
            h=c.side(rrect(xc+.20,.30,.30,.115,.03,n=5,ne=3),sd,True); L(h,.005,1.,True); F_(h,(60,63,67),.55); F_(c.side(rrect(xc+.20,.30,.22,.032,.012,n=4,ne=3),sd,True),(200,203,206))
            v=c.side(rrect(xc,1.60,.16,.07,.02,n=4,ne=3),sd,True); L(v,.004,.9,True)
            for z in (-.28,1.38): 
                for dx in (-.42,.42): F_(c.side(rrect(xc+dx,z,.05,.05,.024,n=5,ne=3),sd,True),(150,155,160),.7)
            c.text('EXIT',c.met(xc-.24,float(c.g(xc,phi_at_z(xc,.30,sd))),sd),.06,RED)
    # ---- cargo doors
    for (xc,wd,z0,z1),sd in ((fus.CARGO_F,1),(fus.CARGO_A,1),(fus.BULK,-1)):
        big=wd>1.5; L(c.side(fus.rect_side(xc,wd,z0,z1,.12,.03),sd,True),.004,.5,True); c.dotsm(c.side(fus.rect_side(xc,wd,z0,z1,.12,.03),sd,True),.05,.0026,.4,True); c.dotsm(c.side(fus.rect_side(xc,wd,z0,z1,.12,-.03),sd,True),.05,.0026,.4,True)
        if big:
            for x in np.linspace(xc-wd/2+.22,xc+wd/2-.22,8): q=c.side(rrect(x,z0+.13,.11,.055,.015,n=4,ne=2),sd,True); L(q,.004,1.,True); F_(q,(70,74,78),.35)
            h=c.side(rrect(xc,z0+.42,.42,.13,.03,n=5,ne=3),sd,True); L(h,.005,1.,True); F_(h,(60,63,67),.5); F_(c.side(rrect(xc,z0+.42,.34,.035,.012,n=4,ne=3),sd,True),(205,207,210))
            pn=c.side(rrect(xc+wd/2+.55,z0+.55,.34,.42,.03,n=5,ne=3),sd,True); L(pn,.005,1.,True); c.dotsm(c.off(pn,-.02),.06,.003,.6,True)
            c.text('CAUTION: DO NOT OPERATE IN WINDS ABOVE 40 KT',c.met(xc,float(c.g(xc,phi_at_z(xc,z0+.68,sd))),sd),.032,DARK); L(c.side([(xc,z0-.01),(xc,z0+.07)],sd),.02,1.,lay=M,rgb=RED)
        else: h=c.side(rrect(xc,z0+.2,.26,.10,.03,n=5,ne=3),sd,True); L(h,.005,1.,True); F_(h,(60,63,67),.5)
    # ---- cabin windows: paint edge around each recess
    for sd in (1,-1):
        with c.plug():
            for x in fus.WIN_X: L(c.side(fus.window_side(x,.010),sd,True,step=.05),.007,.45,True,M,(70,74,80))
    # ---- the longer body: splices and ring joints of the added frames
    for a,b in zip(VA._kr[1:-1:2],VA._kr[2:-1:2]):
        with c.plug():
            for x in (a+.02,b-.02):
                q=circ(x); L(q,.004,.75)
                for d,p in ((-.028,.045),(.028,.045)): c.dotsm(q+[d,0],p,.0026,.34)
            for g in (-52,52,-122,122): q=c.phi([(x,g) for x in np.linspace(a,b,30)]); c.dotsm(q+[0,.0022],.055,.0024,.28); c.dotsm(q-[0,.0022],.055,.0024,.28)
    # ---- belly fairing: outline, panel grid, quick-release fasteners, air-conditioning outlets
    xf=np.linspace(19.0,43.5,90); up=np.interp(xf,[19,20.5,22.5,26,34,38,41,43.5],[128,112,101,97,97,101,110,128])
    for sd in (1,-1):
        q=c.phi(np.c_[xf,sd*up],step=9); L(q,.006,1.); c.dotsm(q+[0,sd*.0022],.065,.0036,.75)
        for a in (112,128,145,162):
            i=up<a-2; q=c.phi(np.c_[xf[i],np.full(i.sum(),sd*float(a))],step=9); L(q,.0045,.9); c.dotsm(q+[0,.0016],.10,.0036,.75); c.dotsm(q-[0,.0016],.10,.0036,.75)
    for a in (180.,): q=c.phi(np.c_[xf,np.full(len(xf),a)],step=9); 
    for x in np.r_[19.6,20.55,22.75,24.1,25.45,26.8,28.15,29.5,30.55,35.25,37.9,39.2,40.5,41.8,43.0]:
        a0=float(np.interp(x,xf,up)); q=c.phi([(x,a) for a in np.linspace(a0,180,40)]); [ (L(q*[1,s_],.0045,.9),c.dotsm(q*[1,s_]+[.022,0],.10,.0036,.75),c.dotsm(q*[1,s_]-[.022,0],.10,.0036,.75)) for s_ in (1,-1)]
    for sd in (1,-1):
        for j in range(9): F_(c.rect(27.92+j*.07,sd*153,.042,.52,.02),(22,23,25))
        q=c.rect(28.2,sd*153,.72,.68,.05); L(q,.005,1.,True)
        q=c.rect(17.62,sd*150,.44,.30,.05); F_(q,(30,32,34)); L(q,.006,1.,True); F_(c.rect(17.62,sd*150,.36,.09,.02),(150,153,156)); q=c.rect(51.2,sd*146,.44,.30,.05); F_(q,(30,32,34)); L(q,.006,1.,True); F_(c.rect(51.2,sd*146,.36,.09,.02),(150,153,156))    # outflow valves
    # ---- service panels
    for x,a,wd,h,t in ((44.9,-158,.52,.40,'POTABLE WATER'),(49.1,164,.50,.42,'WASTE'),(22.1,148,.46,.40,'GROUND AIR'),(23.4,-150,.46,.36,'HYDRAULIC GROUND SERVICE'),(5.05,172,.40,.34,'EXTERNAL POWER 115V 400HZ'),(9.0,-163,.30,.26,'INTERPHONE'),(46.6,150,.36,.30,'FILL / DRAIN')):
        q=c.rect(x,a,wd,h,.035); L(q,.006,1.,True); c.dotsm(c.off(q,-.025),.07,.0034,.8,True); sd=1 if a>0 else -1; c.text(t,c.met(x,float(c.g(x,a))-sd*(h/2+.05)/fus.girth(x),sd),.034,DARK)
        F_(c.rect(x-wd/2+.07,a,.05,.09,.012),GREY,.7)
    # ---- aft fuselage / tail cone: stabiliser cut-out plate, APU doors, intake, fire stencil
    for sd in (1,-1):
        L(c.side([(57.0,.35),(63.9,.75),(63.9,1.55),(57.0,1.95)],sd,True),.004,.8,True); c.dotsm(c.side([(57.0,.35),(63.9,.75),(63.9,1.55),(57.0,1.95)],sd,True),.06,.003,.5,True)
        q=c.phi([(x,sd*128) for x in np.linspace(59.7,63.6,30)]); L(q,.006,1.); c.dotsm(q+[0,sd*.004],.12,.004,.8); c.text('APU  FIRE ACCESS',c.met(61.0,float(c.g(61.0,sd*120)),sd),.05,RED)
    for x in (59.7,61.6,63.6): q=c.phi([(x,a) for a in np.linspace(128,180,20)]); L(q,.006,1.); L(q*[1,-1],.006,1.)
    L(c.phi([(x,180) for x in np.linspace(59.7,63.6,20)]),.006,1.); L(circ(64.55),.005,.9)
    q=c.rect(60.55,38,.62,.44,.05); L(q,.007,1.,True); F_(c.off(q,-.03),(34,36,38)); [F_(c.rect(60.55-.22+.11*j,38,.05,.36,.01),(120,124,128)) for j in range(5)]
    # ---- weathering
    D=c.dirt; rg=np.random.default_rng(5)
    F_(c.phi([(64.2,-180),(66,-180),(66,180),(64.2,180)],True,step=3),(0,0,0),.45,D,blur=.30); F_(c.phi([(64.2,-180),(66,-180),(66,180),(64.2,180)],True,step=3),(52,46,42),.45,M,blur=.35)
    def streak(x,a,ln,wd,al,rgb=(70,62,54)):
        k=1/fus.girth(x); g0=float(c.g(x,a)); 
        for _ in range(9): dg=rg.normal(0,wd*.35)*k; l=ln*rg.uniform(.35,1.); xs=np.linspace(x,x+l,14); q=np.c_[np.r_[xs,xs[::-1]],np.r_[g0+dg+(wd*.10*(1-(xs-x)/l))*k,(g0+dg-(wd*.10*(1-(xs-x)/l))*k)[::-1]]]; F_(q,rgb,al*rg.uniform(.3,1.),M,blur=.012); F_(q,(0,0,0),al*.8,D,blur=.02)
    for x,a,l,wd,al in ((21.25,180,2.6,.12,.16),(45.7,180,3.2,.12,.18),(35.0,168,3.5,.8,.10),(35.0,-168,3.5,.8,.10),(17.85,150,1.8,.3,.09),(17.85,-150,1.8,.3,.09),(51.4,146,2.4,.3,.10),(51.4,-146,2.4,.3,.10),(49.4,164,1.6,.25,.08),(45.2,-158,1.4,.25,.07),(59.5,176,2.4,.08,.14),(62.2,150,2.4,.6,.08),(4.9,172,2.0,.5,.08),(30.4,180,2.6,.5,.09)): streak(x,a,l,wd,al)
    for sd in (1,-1):                                                                                       # rain / dust streaks under windows, door sills
        with c.plug():
            for x in np.r_[fus.WIN_X]: 
                if rg.random()<.75: l=rg.uniform(.12,.45); q=c.side([(x-.05,.46),(x+.05,.46),(x+.02+rg.normal(0,.02),.46-l),(x-.01,.46-l)],sd,True); F_(q,(110,108,104),rg.uniform(.02,.055),M,blur=.018)
    c.finish(.235)
# =================================================================== wing
class LiftChart(Chart):
    """2-D coords: (x, s, up) handled by per-call surface flag"""
    def __init__(s,name,w,h,parts): s.parts=parts; super().__init__(name,w,h,1/250.,1/250.); s.cur=None
    def on(s,part,up): s.cur=(part,up); return s
    def maps(s,p):
        L,cl=s.parts[s.cur[0]]; p=np.asarray(p,float); up=s.cur[1]; x,y=p[:,0],np.clip(p[:,1],L.S0,L.S1); uv=L.uv(y,L.t_of(x,y,up)); r=(cl[0]*s.w,cl[1]*s.h,cl[2]*s.w,cl[3]*s.h); m=(r[1]+r[3])/2; r=(r[0],r[1],r[2],m) if up else (r[0],m,r[2],r[3]); return [(uv*[s.w,s.h],r)]
    def metric(s):
        """texel sizes (m) for the normal map"""
        mu=np.full((s.h,s.w),1/250.,np.float32); mv=np.full((s.h,s.w),1/250.,np.float32)
        for L,cl in s.parts.values():
            y0,y1=int(cl[1]*s.h),int(cl[3]*s.h); x0,x1=int(cl[0]*s.w),int(cl[2]*s.w); S=np.linspace(L.S0,L.S1,x1-x0); c=(L.te(S)-L.le(S)); mu[y0:y1,x0:x1]=(L.S1-L.S0)/(x1-x0); mv[y0:y1,x0:x1]=np.maximum(c,.3)[None]/((y1-y0)/2)
        s.mu,s.mv=mu,mv
def runs(S,e0,gap=.05):
    """slats that touch each other form one strip: (from, to, cut at the inner end)"""
    R=[]
    for i,(a,b) in enumerate(S):
        if R and a-R[-1][1]<=gap: R[-1][1]=b
        else: R.append([a,b,e0 if i==0 else 1])
    return R
def metal_le(c,W,a,b,f,e0=1,cut=True,ck=-.45):
    """bare metal from the leading edge back to x=f(y); its ends follow the slanted cuts of the slats (wing.build), otherwise shiny wedges and hairlines are left at the ends"""
    end=lambda y,k: np.c_[W.L.skewed(np.linspace(float(W.le(y)),float(f(y)),12),np.full(12,float(y)),k,W.le,W._slc)]
    A,B=end(a,ck*e0),end(b,ck if cut else 0.); y=np.linspace(a,b,50); z=np.linspace(B[-1,1],A[-1,1],50)[1:-1]; q=np.vstack([np.c_[W.le(y),y],B,np.c_[f(z),z],A[::-1]])
    c.fill(q,(255,255,255),1.,c.metal); c.fill(q,(196,199,203),1.); c.line(np.vstack([B[-1:],np.c_[f(z),z],A[-1:]]),.0065,.8)
def wing(w=8192):
    L_=W.L; c=LiftChart('wing',w,w,dict(w=(L_,(0,0,1,1)))); c.ppm=w/(W.SE-W.Y0); fs=lambda y: W.le(y)+np.interp(y,[3,6,9.9,11,20,29],[2.6,1.9,1.35,1.05,.88,.66]); rs=lambda y: W.x_sp0(y)-np.interp(y,[3,10,20,29],[.30,.26,.20,.16]) if np.ndim(y)==0 and y<20.3 else np.where(np.asarray(y)<20.3,W.x_sp0(np.minimum(y,20.3))-np.interp(y,[3,10,20,29],[.30,.26,.20,.16]),W.x_al(np.maximum(y,20.4))-.20)
    Y=lambda a,b,n=60: np.linspace(a,b,n); cv=lambda f,a,b,n=60: np.c_[f(Y(a,b,n)),Y(a,b,n)]
    for up in (True,False):
        c.on('w',up); ln=c.line; 
        ln(cv(fs,3.0,29.3,90),.0045,.85); c.dots(cv(fs,3.0,29.3,90)+[.03,0],.05,.0027,.45); c.dots(cv(fs,3.0,29.3,90)-[.03,0],.05,.0027,.45); ln(cv(rs,3.0,29.3,90),.0045,.85); c.dots(cv(rs,3.0,29.3,90)-[.03,0],.05,.0027,.45)
        ln(cv(lambda y: fs(y)+.32,3.2,29.,90),.003,.20); 
        if up:
            for y in np.r_[np.arange(3.9,20.3,1.18),np.arange(20.9,29.1,1.1)]: ln([(float(rs(y)),y),(float(W.x_sp0(y) if y<20.3 else W.x_al(y)),y)],.004,.8)
            ln([(fs(10.95),10.95),(rs(10.95),10.95)],.0035,.5)
            # walkway boundaries
            for f in (lambda y: fs(y)+.12,lambda y: rs(y)-.10): c.each(c.mark,cv(f,3.4,19.6,80),lambda k,p: k.drawPath(p,paint((34,36,40),.85,.022*c.ppm,dash=[.16*c.ppm,.10*c.ppm])))
            ln([(fs(3.45)+.12,3.45),(rs(3.45)-.1,3.45)],.02,.8,lay=c.mark,rgb=(34,36,40)); ln([(fs(19.6)+.12,19.6),(rs(19.6)-.1,19.6)],.02,.8,lay=c.mark,rgb=(34,36,40))
            # hoist points / fuel over-wing gravity port
            for y in (7.2,13.6,18.9,24.4): x=float(.5*(fs(y)+rs(y))); a=np.linspace(0,2*np.pi,25)[:-1]; o=np.c_[x+.06*np.cos(a),y+.06*np.sin(a)]; ln(o,.004,.9,True)
        else:
            a=np.linspace(0,2*np.pi,37)[:-1]
            for i,y in enumerate(np.arange(4.1,28.6,.78)):                                                # tank access manholes
                if abs(y-10.5)<.55 or (4.1<y<6.2): continue
                x=float(fs(y)+(rs(y)-fs(y))*(.40 if i%2 else .47)); o=np.c_[x+.15*np.cos(a),y+.235*np.sin(a)]; ln(o,.005,1.,True); c.dots(o*1.,.055,.0034,.8,True); o2=np.c_[x+.185*np.cos(a),y+.27*np.sin(a)]; ln(o2,.0035,.5,True)
            for y in np.r_[np.arange(4.9,10,.92),np.arange(11.5,29.2,.95)]: x0=float(W.x_sl(y)); ln([(x0,y),(float(fs(y)),y)],.0045,.95); c.dots([(x0+.02,y+.025),(float(fs(y)),y+.025)],.06,.003,.7)
            for y in np.r_[np.arange(3.9,20.3,1.18),np.arange(20.9,29.1,1.1)]: x1=float(W.x_fl(y) if y<20.3 else W.x_al(y)); ln([(float(rs(y)),y),(x1,y)],.0045,.9); c.dots([(float(rs(y)),y+.025),(x1,y+.025)],.06,.003,.6)
            y=26.6; x=float(fs(y)+.9); c.fill([(x,y-.015),(x+.38,y-.085),(x+.42,y-.085),(x+.42,y+.085),(x+.38,y+.085),(x,y+.015)],(18,19,21)); c.fill([(x,y-.015),(x+.38,y-.085),(x+.42,y-.085),(x+.42,y+.085),(x+.38,y+.085),(x,y+.015)],(0,0,0),1.,c.gro)
            y=14.6; x=float(fs(y)-.33); o=rrect(x,y,.30,.62,.04,n=5,ne=4); ln(o,.006,1.,True); c.dots(o,.06,.0034,.7,True)
        # movable surfaces: edge fasteners and stiffener hints
        for a_,b_ in W.SPOIL:
            if up: q=np.array([(W.x_sp0(y)+.05,y) for y in Y(a_+.05,b_-.05,20)]+[(W.x_sp1(y)-.05,y) for y in Y(b_-.05,a_+.05,20)]); c.dots(q,.06,.0026,.35,True)
        for a_,b_ in ((3.35,10.42),(10.6,20.15)):
            f0=(lambda y: W.x_sp1(y)+.10) if up else (lambda y: W.x_fl(y)+.10); f1=lambda y: W.te(y)-.10; ln(cv(f1,a_,b_),.0035,.5); 
            for y in np.arange(a_+.9,b_-.3,1.75): ln([(float(f0(y)),y),(float(f1(y)),y)],.003,.35); c.dots([(float(f0(y)),y+.03),(float(f1(y)),y+.03)],.06,.0024,.3)
        for a_,b_ in ((20.5,24.35),(24.45,29.0)):
            for y in np.arange(a_+.5,b_-.2,.95): ln([(float(W.x_al(y)+.06),y),(float(W.te(y)-.06),y)],.003,.35)
        # winglet joints
        for s_ in (29.35,31.55): ln([(x,s_) for x in np.linspace(float(W.le(s_)),float(W.te(s_)),24)],.0045,.9); c.dots([(x+0,s_+.03) for x in np.linspace(float(W.le(s_)),float(W.te(s_)),24)],.05,.0028,.6)
        # bare metal leading edges: slats, droop nose strip, outer fixed leading edge
        for a_,b_,k,e in [(*W.DROOP,.30,.25)]+[(p,q,.52 if up else .80,e) for p,q,e in runs(W.SLATS,.25)]+[(29.3,W.SE-.02,.5,1)]:
            f=lambda y: W.le(y)+k*(W._slc(np.minimum(y,29.3)) if up else .36*W._slc(np.minimum(y,29.3)))*np.clip((W.SE-np.asarray(y))/3.2,.12,1); metal_le(c,W,a_,b_,f,e,b_<W.SE-.1)
        # weathering: chordwise streaks, exhaust haze behind the engine, gear splash
        rg=np.random.default_rng(3+up)
        def st(y,x0,l,wd,al,rgb=(74,66,58)): q=[(x0,y-wd),(x0,y+wd),(x0+l,y+wd*.4),(x0+l,y-wd*.4)]; c.fill(q,rgb,al,c.mark,blur=.014); c.fill(q,(0,0,0),al,c.dirt,blur=.02)
        for _ in range(150 if up else 230): y=rg.uniform(3.4,29); x0=float(W.x_sp0(min(y,20.2)) if y<20.3 else W.x_al(y))-rg.uniform(0,.4); st(y,x0,rg.uniform(.3,1.5),rg.uniform(.006,.03),rg.uniform(.02,.09))
        for _ in range(120): y=rg.uniform(3.4,29); st(y,float(fs(y))+rg.uniform(-.3,.6),rg.uniform(.4,2.6),rg.uniform(.01,.05),rg.uniform(.01,.035),(96,92,86))
        if not up:
            c.fill([(33.2,8.6),(33.2,12.5),(36.6,12.8),(36.4,8.3)],(52,46,40),.16,c.mark,blur=.35); c.fill([(33.2,8.6),(33.2,12.5),(36.6,12.8),(36.4,8.3)],(0,0,0),.30,c.dirt,blur=.35)
            c.fill([(33.6,3.6),(33.6,6.6),(35.9,6.8),(35.9,3.4)],(84,76,66),.12,c.mark,blur=.3)
            for y in W.FTF:
                for _ in range(26): st(y+rg.normal(0,.22),float(W.te(y))-rg.uniform(.2,2.4),rg.uniform(.3,1.4),rg.uniform(.008,.03),rg.uniform(.03,.11))
    c.metric(); c.finish(.30,.26)
# =================================================================== tail
def tail(w=4096,h=8192):
    c=LiftChart('tail',w,h,dict(f=(T.FL,(0,0,1,.62)),h=(T.HL,(0,.62,1,1)))); c.ppm=330.
    for up in (True,False):
        c.on('f',up); z=np.linspace(2.95,11.05,60); f=lambda k,zz=z: np.c_[T.vle(zz)+k*(T.vte(zz)-T.vle(zz)),zz]; fr=lambda d: np.c_[T.x_ru(z)-d,z]
        for q in (f(.115),fr(.32)): c.line(q,.0045,.9); c.dots(q+[.03,0],.05,.0027,.5); c.dots(q-[.03,0],.05,.0027,.5)
        for z0 in (3.4,4.5,5.6,6.7,7.8,8.9,10.0): x0=float(T.vle(z0)); c.line([(x0,z0),(x0+.115*(float(T.vte(z0))-x0),z0)],.0045,.9); c.line([(float(T.x_ru(z0))-.32,z0),(float(T.x_ru(z0)),z0)],.004,.8)
        c.line([(x,11.08) for x in np.linspace(float(T.vle(11.08)),float(T.vte(11.08)),20)],.0045,1.); c.dots([(x,11.05) for x in np.linspace(float(T.vle(11.05)),float(T.vte(11.05)),20)],.05,.0027,.6)
        x0=float(T.vle(5.2)); c.line([(float(T.vle(a))+b,a) for a,b in ((4.3,.10),(6.5,.10),(6.5,.62),(4.3,.62))],.005,1.,True); c.text('HF ANTENNA  NO STEP',(lambda q,xx=x0,s_=(-1 if up else 1): np.c_[xx+.95-q[:,0]*s_*(1 if up else 1)*(-1 if up else -1)*(1 if up else 1),5.2+q[:,1]]) if False else (lambda q,xx=x0,s_=(1 if up else -1): np.c_[xx+1.15+s_*q[:,0],5.4+q[:,1]]),.045,(150,156,164))
        for zz in np.arange(3.2,11,.95): c.line([(float(T.x_ru(zz))+.06,zz),(float(T.vte(zz))-.05,zz)],.003,.4); c.dots([(float(T.x_ru(zz))+.06,zz+.03),(float(T.vte(zz))-.05,zz+.03)],.06,.0024,.35)
        q=np.vstack([f(0.),f(.017)[::-1]]); c.fill(q,(255,255,255),.0,c.metal)
        c.on('h',up); y=np.linspace(1.2,8.75,50); g=lambda k: np.c_[T.hle(y)+k*(T.hte(y)-T.hle(y)),y]; e=lambda d: np.c_[T.x_el(y)-d,y]
        for q in (g(.13),e(.22)): c.line(q,.0045,.9); c.dots(q+[.03,0],.05,.0027,.5); c.dots(q-[.03,0],.05,.0027,.5)
        for yy in np.arange(1.6,8.6,.9): x0=float(T.hle(yy)); c.line([(x0,yy),(x0+.13*(float(T.hte(yy))-x0),yy)],.0045,.9); c.line([(float(T.x_el(yy))-.22,yy),(float(T.x_el(yy)),yy)],.004,.8); c.line([(float(T.x_el(yy))+.06,yy+.3),(float(T.hte(yy))-.05,yy+.3)],.003,.4)
        c.line([(x,8.66) for x in np.linspace(float(T.hle(8.66)),float(T.hte(8.66)),20)],.0045,.9)
        yy=np.linspace(1.0,9.58,60); q=np.vstack([np.c_[T.hle(yy),yy],np.c_[T.hle(yy)+.20*np.clip((9.6-yy)/1.3,.12,1),yy][::-1]]); c.fill(q,(255,255,255),1.,c.metal); c.fill(q,(196,199,203),1.); c.line(q[60:],.003,.5)
        rg=np.random.default_rng(11+up)
        for _ in range(110): y_=rg.uniform(1.2,8.8); x0=float(T.x_el(min(y_,8.4)))-rg.uniform(0,.5); q=[(x0,y_-.012),(x0,y_+.012),(x0+rg.uniform(.3,1.2),y_)]; c.fill(q,(78,72,66),rg.uniform(.02,.08),c.mark,blur=.012); c.fill(q,(0,0,0),rg.uniform(.03,.1),c.dirt,blur=.02)
    c.metric(); c.finish(.24,.26)
# =================================================================== nacelle
class NacChart(Chart):
    """2-D coords (x, a) with a = arc length [m] from the top (+ towards +Y) at the local radius ~1.93"""
    R0=1.93; X0=21.8; LN=6.4
    def __init__(s,w=4096,h=8192): super().__init__('nacelle',w,h,s.LN/w,2*np.pi*s.R0/h); s.ppm=w/s.LN
    def maps(s,p):
        p=np.asarray(p,float); o=[]; v=p[:,1]/(2*np.pi*s.R0)
        for k in (-1,0,1):
            q=np.c_[(p[:,0]-s.X0)/s.LN*s.w,(v+k)*s.h]
            if q[:,1].max()>-2 and q[:,1].min()<s.h+2: o.append((q,(0,0,s.w,s.h)))
        return o or [(np.c_[(p[:,0]-s.X0)/s.LN*s.w,v*s.h],(0,0,s.w,s.h))]
def nacelle():
    c=NacChart(); C=2*np.pi*c.R0; an=lambda d: np.radians(d)*c.R0; circ=lambda x: np.array([(x,a) for a in np.linspace(-.02,C+.02,200)])
    for x in (22.62,23.62,): c.line(circ(x),.005,1.); c.dots(circ(x+.028),.05,.003,.6); c.dots(circ(x-.028),.05,.003,.6)
    c.dots(circ(22.33),.05,.0032,.7)
    for a in (180,14,-14):
        c.line([(23.62,an(a)),(28.2,an(a))],.006,1.); c.dots([(23.65,an(a)+.03),(26.35,an(a)+.03)],.09,.0032,.5)
    c.line([(22.3,an(180)),(23.62,an(180))],.004,.6)
    for a in (55,-55,118,-118): c.line([(23.62,an(a)),(26.38,an(a))],.003,.22); 
    for x in np.linspace(23.9,26.15,6): o=rrect(x,an(180),.17,.085,.02,n=5,ne=3); c.line(o,.005,1.,True); c.fill(o,(176,180,184)); c.fill(rrect(x,an(180),.12,.03,.01,n=4,ne=2),(90,94,98))
    for x in (26.8,27.5): o=rrect(x,an(180),.17,.085,.02,n=5,ne=3); c.line(o,.005,1.,True); c.fill(o,(176,180,184))
    for sd in (1,-1):
        for x,a,w_,h_,t in ((24.55,sd*102,.44,.34,'OIL TANK SERVICE'),(25.55,sd*132,.34,.30,'STARTER AIR VALVE'),(24.35,sd*146,.26,.22,'IDG'),(25.7,sd*74,.40,.26,'PRESSURE RELIEF'),(22.95,sd*150,.24,.20,'P20/T20')):
            o=rrect(x,an(a),w_,h_,.035,n=6,ne=4); c.line(o,.006,1.,True); c.dots(rrect(x,an(a),w_-.045,h_-.045,.03,n=5,ne=4),.06,.0034,.75,True); r=1 if sd<0 else -1; c.text(t,lambda q,x=x,a=a,r=r,h_=h_,sd=sd: np.c_[x+r*q[:,0],an(a)-sd*(h_/2+.055)-sd*q[:,1]],.032,DARK)
        for x in (24.0,26.05): b=np.linspace(0,2*np.pi,21)[:-1]; o=np.c_[x+.035*np.cos(b),an(sd*30)+.035*np.sin(b)]; c.line(o,.005,1.,True); c.fill(o,(150,154,158)); r=1 if sd<0 else -1; c.text('HOIST POINT',lambda q,x=x,r=r,sd=sd: np.c_[x+r*q[:,0],an(sd*30)+sd*.075-sd*q[:,1]],.026,RED)
        r=1 if sd<0 else -1; c.text('DANGER  AIR INTAKE - KEEP CLEAR',lambda q,r=r,sd=sd: np.c_[23.12+r*q[:,0],an(sd*92)-sd*q[:,1]],.045,RED); o=rrect(23.12,an(sd*92),1.24,.11,.02,n=4,ne=6); c.line(o,.008,1.,True,c.mark,RED)
        c.text('NO STEP',lambda q,r=r,sd=sd: np.c_[25.0+r*q[:,0],an(sd*24)-sd*q[:,1]],.05,DARK); c.text('THRUST REVERSER  STAND CLEAR',lambda q,r=r,sd=sd: np.c_[27.25+r*q[:,0],an(sd*92)-sd*q[:,1]],.036,RED)
    rg=np.random.default_rng(9)
    for _ in range(260):
        a=rg.normal(180,46); x=rg.choice([23.62,26.4,24.8,25.6])+rg.uniform(0,.15); l=rg.uniform(.2,1.4); q=[(x,an(a)-.006),(x,an(a)+.006),(x+l,an(a)+.002),(x+l,an(a)-.002)]; al=rg.uniform(.03,.14); c.fill(q,(70,60,50),al,c.mark,blur=.008); c.fill(q,(0,0,0),al,c.dirt,blur=.012)
    c.fill([(27.7,-.1),(28.4,-.1),(28.4,C+.1),(27.7,C+.1)],(0,0,0),.25,c.dirt,blur=.15); c.fill([(27.85,-.1),(28.4,-.1),(28.4,C+.1),(27.85,C+.1)],(62,54,48),.22,c.mark,blur=.12); c.finish(.225,.24)
# =================================================================== small atlases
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
    n=2048; yy,xx=np.mgrid[0:n,0:n]/n-.5; rr=np.hypot(xx,yy)/.49; th=np.arctan2(yy,xx); al=np.interp(rr,[0,.27,.30,.6,.9,.985,1.,1.02],[0,0,.90,.80,.66,.58,.0,0]); sh=.17+.10*np.cos(2*(th-.6))+.045*np.cos(4*th+1)+.03*np.cos(44*th+rr*9)*np.clip(rr-.3,0,1)*.25; c_=np.clip(sh*np.interp(rr,[0,.3,.8,1],[.55,.62,1.,1.12]),0,1); rgb=to_srgb(np.stack([c_*.98,c_,c_*1.04],-1)); save(np.dstack([rgb,(np.clip(al,0,1)*255).astype(np.uint8)]),d+'fan_blur.png')
    # acoustic liner: perforated sheet, splice lines
    n=1024; l=Layer(n,n); cv=l.c; cv.drawRect(skia.Rect.MakeWH(n,n),paint((172,175,178))); pt=paint((84,87,90)); st=16
    for j in range(n//st+1):
        for i in range(n//st+1): cv.drawCircle(i*st+(st/2 if j%2 else 0),j*st,3.3,pt)
    save(l.rgba()[...,:3],d+'liner.png')
    # tyre: u around, v across (tread in the middle, side walls outside)
    w,h=8192,1024; l=Layer(w,h); cv=l.c; cv.drawRect(skia.Rect.MakeWH(w,h),paint((37,37,39))); cv.drawRect(skia.Rect.MakeLTRB(0,h*.28,w,h*.72),paint((52,51,50)))
    for v,a in ((.735,.5),(.765,.3),(.955,.6),(.985,.5)): 
        for q in (v,1-v): cv.drawRect(skia.Rect.MakeLTRB(0,h*q-1.5,w,h*q+1.5),paint((22,22,23),a))
    cir=2*np.pi*.52; 
    def tx(t,u,v,size,flip,weight=700,rgb=(70,70,72)):
        g,wd=text_path(t,'Helvetica Neue',weight,1.,.12); s_=size; fx=lambda q:(np.c_[u*w-(q[:,0]-wd/2)*s_*w/cir,v*h-(q[:,1]-.5)*s_*h/1.22] if not flip else np.c_[u*w+(q[:,0]-wd/2)*s_*w/cir,(1-v)*h+(q[:,1]-.5)*s_*h/1.22]); cv.drawPath(warp(g,fx,2),paint(rgb))
    for f in (0,1):
        for u,t,s_ in ((.13,'SKYLINE',.062),(.63,'SKYLINE',.062),(.31,'AERO RADIAL',.040),(.81,'AERO RADIAL',.040),(.47,'1400x530R23  40PR  235MPH',.022),(.97,'TUBELESS  REINFORCED',.022)): tx(t,u,.865,s_,f)
    a=l.rgba()[...,:3].astype(np.float32); a*=(1+.10*noise(w,h,64,8,2)[...,None]+.06*noise(w,h,900,120,3,2)[...,None]); a[int(h*.28):int(h*.72)]+=np.array([9,8,6])*(.6+.6*noise(w,int(h*.72)-int(h*.28),30,4,8)[...,None]); save(np.clip(a,0,255).astype(np.uint8),d+'tyre.jpg',92)
if __name__=='__main__':
    import time
    J=sys.argv[1:] or ['fuselage','wing','tail','nacelle','atlases']
    for j in J: t=time.time(); globals()[j](); print(j,round(time.time()-t,1),'s',flush=True)
