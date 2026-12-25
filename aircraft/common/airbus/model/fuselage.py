"""Fuselage of the A330, A340 and A380 family (from the generator of the A350): crown/keel/half-breadth lines measured on the Airbus AC drawings (ty.py) and fitted with
constrained smoothing splines; belly fairing blended into the same surface.  Param space (U,phi): x=U^2/(U+1), phi = polar angle from the
crown (deg, + right) around the waterline centre."""
import numpy as np
from scipy.interpolate import BSpline, PchipInterpolator, RegularGridInterpolator
from geom import *
import ty
XE=ty.XE                                                                   # tail-cone end (APU exhaust plane)
def pspline(x,y,knots,lam,cons=(),w=None,k=5,m=3):
    """penalised B-spline LSQ with equality constraints [(x,deriv,value)]"""
    x=np.asarray(x,float); y=np.asarray(y,float); t=np.r_[[knots[0]]*k,knots,[knots[-1]]*k]; n=len(t)-k-1; w=np.ones(len(x)) if w is None else np.asarray(w,float)
    B=BSpline.design_matrix(np.clip(x,knots[0],knots[-1]-1e-9),t,k).toarray(); I=np.eye(n); g=np.linspace(knots[0],knots[-1]-1e-9,400)
    D=np.column_stack([BSpline(t,I[i],k).derivative(m)(g) for i in range(n)]); A=B.T@(w[:,None]*B)+lam*D.T@D/len(g); b=B.T@(w*y)
    C=np.array([[BSpline(t,I[i],k).derivative(d)(min(cx,knots[-1]-1e-9)) if d else BSpline(t,I[i],k)(min(cx,knots[-1]-1e-9)) for i in range(n)] for cx,d,_ in cons]).reshape(len(cons),n); d=np.array([c[2] for c in cons])
    K=np.block([[A,C.T],[C,np.zeros((len(cons),)*2)]]); s=np.linalg.lstsq(K,np.r_[b,d],rcond=None)[0][:n]; return BSpline(t,s,k)
_sx=np.sqrt(np.r_[0,ty.NOSE[:,0]]); _kn=np.sqrt(np.r_[0,.06,.3,.8,1.25,1.7,2.2,3.0,4.0,5.2,6.8,8.4,ty.NT]); _k2=np.sqrt(np.r_[0,.1,.5,1.3,2.6,4.2,6.4,8.4,ty.NT]); ZT0=ty.ZT0
_nx=np.r_[ty.NOSE[:,0],ty.NT-.6,ty.NT-.3]; _pad=lambda k,v: np.r_[ty.NOSE[:,k],v,v]; _ec=lambda v:[(np.sqrt(ty.NT),0,v),(np.sqrt(ty.NT),1,0),(np.sqrt(ty.NT),2,0)]
_NT=pspline(np.sqrt(_nx),_pad(1,ty.CROWN),_kn,3e-6,[(0,0,ZT0)]+_ec(ty.CROWN)); _NB=pspline(np.sqrt(_nx),_pad(2,ty.KEEL),_k2,1e-5,[(0,0,ZT0)]+_ec(ty.KEEL)); _NH=pspline(np.sqrt(_nx),_pad(3,ty.HALF),_k2,1e-5,[(0,0,0)]+_ec(ty.HALF))
def _tail(k,x0,c,n):
    """rear end: smooth curve through the traced points"""
    t=ty.TAIL; m=t[:,0]>x0+.4; x=np.linspace(x0+.5,XE,60); p=PchipInterpolator(np.r_[x0-3,x0,t[m,0]],np.r_[c,c,t[m,k]])(x); return pspline(x,p,np.r_[np.linspace(x0,XE-1.5,n),XE+.01],2e-2,[(x0,0,c),(x0,1,0),(x0,2,0)])
_TT=_tail(1,ty.XTT,ty.CROWN,5); _TB=_tail(2,ty.XTB,ty.KEEL,8); _TH=_tail(3,ty.XTH,ty.HALF,8)
def line(n,t,x,n1,t0,c):
    x=np.asarray(x,float); s=np.sqrt(np.clip(x,0,None)); return np.where(x<n1,n(np.minimum(s,np.sqrt(n1)-1e-9)),np.where(x>t0,t(np.clip(x,t0,XE)),c))
def z_top(x): return line(_NT,_TT,x,ty.NT,ty.XTT,ty.CROWN)
def z_bot(x): return line(_NB,_TB,x,ty.NT,ty.XTB,ty.KEEL)
def half_b(x): return line(_NH,_TH,x,ty.NT,ty.XTH,ty.HALF)
_zm=PchipInterpolator(*ty.ZMID)
def z_mid(x): return _zm(np.clip(x,0,XE))
# ---- belly fairing: half width, bottom and shape exponent along x; the sides lean in above zs
_bw,_bz,_bn=(PchipInterpolator(*np.array(ty.BF[k]).T) for k in ('bw','bz','bn')); BX0,BX1=ty.BF['x0'],ty.BF['x1']
def softmax(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b*(1-h)+a*h+k*h*(1-h)
def ramp(t,w=.45): return np.where(t>w,t,np.where(t<-w,0.,(t+w)**2/(4*w)))   # max(t,0) with a soft bend instead of a crease (a crease shaded the side in steps)
def xU(U): U=np.asarray(U,float); return U*U/(U+1.)
def Ux(x): x=np.asarray(x,float); return (x+np.sqrt(x*x+4*x))/2
def radius(x,phi,belly=True):
    x,phi=np.broadcast_arrays(np.asarray(x,float),np.asarray(phi,float))
    if x.ndim==0: return radius(x[None],phi[None],belly)[0]
    p=np.abs(phi); s,c=np.abs(np.sin(np.radians(phi))),np.cos(np.radians(phi)); w=np.maximum(half_b(x),1e-9); zm=z_mid(x); hu=np.maximum(z_top(x)-zm,1e-9); hl=np.maximum(zm-z_bot(x),1e-9)
    q=np.clip((p-62)/56,0,1); h=hu+(hl-hu)*q*q*q*(q*(6*q-15)+10); r=1/np.sqrt((s/w)**2+(c/h)**2)
    if not belly: return r
    m=(x>BX0)&(x<BX1)&(p>60)
    if np.any(m):
        xm=x[m]; sm,cm,rm=s[m],-c[m],r[m]; zmm=zm[m]; n=_bn(xm); wb=_bw(xm); hb=zmm-_bz(xm)
        rb=1/((sm/wb)**n+(np.maximum(cm,0)/hb)**n)**(1/n); on=np.clip((p[m]-ty.BF["on"][0])/(ty.BF["on"][1]-ty.BF["on"][0]),0,1); on=on*on*(3-2*on)
        for _ in range(4): wz=np.maximum(wb-ty.BF["slope"]*np.minimum(ramp(zmm-rb*cm-ty.BF["zs"]),3.),.5*wb); rb=1/((sm/wz)**n+(np.maximum(cm,0)/hb)**n)**(1/n); rb=rm-.4+on*(rb-rm+.4)
        r=r.copy(); r[m]=softmax(rb,rm,.06+(.20 if ty.A380 else .12)*np.clip(1-np.minimum(xm-BX0,BX1-xm)/(5. if ty.A380 else 4.),0,1))
    return r
def F(U,phi):
    U,phi=np.broadcast_arrays(np.asarray(U,float),np.asarray(phi,float)); x=xU(U); r=radius(x,phi); a=np.radians(phi); return np.stack([x,r*np.sin(a),z_mid(x)+r*np.cos(a)],-1)
def Fx(x,phi): return F(Ux(x),phi)
def phi_at_z(x,z,side=1,belly=True):
    """polar angle on the side of the fuselage at height z"""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); a=np.zeros(x.shape); b=np.full(x.shape,180.); zm=z_mid(x)
    for _ in range(44): m=(a+b)/2; hi=zm+radius(x,m,belly)*np.cos(np.radians(m))>z; a=np.where(hi,m,a); b=np.where(hi,b,m)
    return side*(a+b)/2
def phi_at_y(x,y,top=True):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); s=np.where(y<0,-1,1); y=np.abs(y); a=np.zeros(x.shape) if top else np.full(x.shape,180.); b=np.full(x.shape,90.)
    for _ in range(44): m=(a+b)/2; lo=radius(x,m)*np.sin(np.radians(m))<y; a=np.where(lo,m,a); b=np.where(lo,b,m)
    return s*(a+b)/2
def y_side(x,z,belly=True): p=phi_at_z(x,z,1,belly); return radius(np.asarray(x,float),p,belly)*np.sin(np.radians(p))
# ---- girth chart -> UV.  strips: x 0..33 (v .0-.5) and 33..66 (v .5-1); g in [-1,1] = signed fraction of the half girth from the crown
XS=round(XE/2,1); SPAN=XE-XS+.35; _gx=np.unique(np.r_[xU(np.linspace(0,8,260)),np.linspace(6,XE,520)]); _gp=np.linspace(0,180,361)
_X,_P=np.meshgrid(_gx,_gp,indexing='ij'); _pt=F(Ux(_X),_P); _G=np.concatenate([np.zeros((len(_gx),1)),np.cumsum(np.linalg.norm(np.diff(_pt,axis=1),axis=2),axis=1)],1); GIRTH=np.maximum(_G[:,-1],1e-6); _G=_G/GIRTH[:,None]; _G[0]=_G[1]
_gi=RegularGridInterpolator((_gx,_gp),_G,bounds_error=False,fill_value=None)
def gfrac(x,phi): return np.sign(phi)*_gi(np.stack([np.clip(x,0,XE),np.abs(phi)],-1))
def girth(x): return np.interp(x,_gx,GIRTH)
def phi_of_g(x,g):
    """inverse chart: x (n,), g (m,) -> phi (n,m)"""
    out=np.empty((len(x),len(g))); ag=np.abs(g)
    for i,xx in enumerate(x):
        k=np.clip(np.searchsorted(_gx,xx)-1,0,len(_gx)-2); t=(xx-_gx[k])/(_gx[k+1]-_gx[k]); out[i]=np.sign(g)*np.interp(ag,(1-t)*_G[k]+t*_G[k+1],_gp)
    return out
def fuse_uv(strip):
    def f(U,phi):
        x=xU(U); g=gfrac(x,phi); return np.stack([(x-(XS if strip else 0.)+.1)/SPAN,(.75 if strip else .25)+.246*g],-1)
    return f
def fuse_uv_x(x,phi): s=np.asarray(x)>XS; g=gfrac(x,phi); return np.stack([(x-np.where(s,XS,0.)+.1)/SPAN,np.where(s,.75,.25)+.246*g],-1)
# ---- outlines (x,z side view) -> (U,phi) polygons
def dens(p,n=4): p=np.asarray(p,float); q=np.roll(p,-1,0); return np.concatenate([p+(q-p)*t for t in np.linspace(0,1,n,endpoint=False)],1).reshape(-1,2)
def side_poly(xz,side=1): p=np.asarray(xz,float); ph=phi_at_z(p[:,0],p[:,1],side); return np.c_[Ux(p[:,0]),ph]
def plan_poly(xy,top=True): p=np.asarray(xy,float); return np.c_[Ux(p[:,0]),phi_at_y(p[:,0],p[:,1],top)]
WIN=ty.WIN; WIN_X=np.array([w[0] for w in WIN]); WIN_W,WIN_H,WIN_R=ty.WIN_W,ty.WIN_H,ty.WIN_R; DOORS=ty.DOORS
def window_side(w,grow=0.): return rrect(w[0],w[1],WIN_W+2*grow,WIN_H+2*grow,WIN_R+grow,n=6,ne=2)
def door_side(k,grow=0.):
    xc,w,z0,z1,kind=DOORS[k]; w=w/2+grow; z=np.array([z0-grow,z1+grow]); a=1 if k=='1' else 0; zm=(z0+z1)/2-.3                     # door 1 follows the tapered nose frames
    f=lambda x,zz: x+.030*(zz-zm)**2*np.sign(zz-zm)*a
    p=rounded_poly([(xc-w,z[0]),(xc+w,z[0]),(xc+w,z[1]),(xc-w,z[1])],(.15 if not ty.A380 else .19)+grow,n=8,ne=6); p[:,0]=f(p[:,0],p[:,1]); return p
def rect_side(xc,w,z0,z1,r=.12,grow=0.): return rounded_poly([(xc-w/2-grow,z0-grow),(xc+w/2+grow,z0-grow),(xc+w/2+grow,z1+grow),(xc-w/2-grow,z1+grow)],r+grow,n=8,ne=8)
CARGO_F,CARGO_A,BULK=ty.CARGO_F,ty.CARGO_A,ty.BULK
# cockpit panes: windshield from the plan view (x,y), side panes from the side view (x,z)
_fp={}
def flat_pane(p,rr):
    """windshield: corners from the plan view, edges straight as seen square to the pane"""
    if 'q' in _fp: return _fp['q']
    from scipy.interpolate import LinearNDInterpolator
    p=np.array(p,float); C=np.array([Fx(x,float(phi_at_y(x,y,True))) for x,y in p]); n=unit(np.cross(C[2]-C[0],C[3]-C[1])); e1=unit(C[3]-C[0]-((C[3]-C[0])@n)*n); e2=np.cross(n,e1); o=C.mean(0)
    U,A=np.meshgrid(np.linspace(Ux(p[:,0].min()-.35),Ux(p[:,0].max()+.4),160),np.linspace(-12,95,260),indexing='ij'); S=F(U,A)-o; f=LinearNDInterpolator(np.c_[(S@e1).ravel(),(S@e2).ravel()],np.c_[U.ravel(),A.ravel()]); c=np.c_[(C-o)@e1,(C-o)@e2]
    _fp['q']=f(rounded_poly(c,rr,bulge=[.006]*4,n=9,ne=9)); assert np.isfinite(_fp['q']).all(); return _fp['q']
def pane(i,grow=0.):
    """(U,phi) outline of cockpit pane 1 (windshield) 2 (lateral) 3 (aft), right hand side"""
    k,p,rr=ty.PANES[i-1]
    if k=='plan': q=flat_pane(p,rr)
    else: q=side_poly(rounded_poly(p,rr,bulge=[.004]*len(p),n=9,ne=9))
    return q if grow==0 else offset_uvphi(q,grow)
def offset_uvphi(q,d):
    """offset an outline by d metres measured on the surface"""
    c=q.mean(0); x=xU(c[0]); P0=Fx(x,c[1]); su=np.linalg.norm(F(c[0]+1e-3,c[1])-P0)/1e-3; sv=np.linalg.norm(F(c[0],c[1]+1e-2)-P0)/1e-2; g=Polygon(q*[su,sv]).buffer(d,quad_segs=6); return np.asarray(g.exterior.coords)[:-1]/[su,sv]

# ---------- mesh build ----------
NB_F,NB_A,MB,LEGSLOT=ty.NB_F,ty.NB_A,ty.MB,ty.LEGSLOT                          # nose-gear fwd/aft doors (x0,x1,|y|), main door (x0,x1,y hinge,z outer edge), opening between belly door and wing root for the leg
PAIRS={'F':(*NB_F,'NoseGearDoorFwd'),'A':(*NB_A,'NoseGearDoorAft')}               # doors that meet at the centre line: x0, x1, half width, node
if ty.CB_F: PAIRS.update(CF=(*ty.CB_F,'CentreGearDoorFwd'),CA=(*ty.CB_A,'CentreGearDoorAft'))
def nose_door(which,side,grow=0.):
    x0,x1,w=PAIRS[which][:3]; q=dens([(x0-grow,-grow),(x1+grow,-grow),(x1+grow,w+grow),(x0-grow,w+grow)],10); p=plan_poly(np.c_[q[:,0],np.maximum(q[:,1],0)],top=False); p[:,1]=np.where(q[:,1]<=0,180.+0*q[:,1],p[:,1]); return p*[1,side]
def belly_door(d,side,grow=0.):
    """door in the flat belly or up its side: d = (node, x0, x1, inner edge, outer edge), edges at a distance y or a height z"""
    _,x0,x1,a,b=d; X=np.array([x0-grow,x1+grow]); f=lambda e,s: phi_at_y(X,e[1]+s*grow,False) if e[0]=='y' else phi_at_z(X,e[1]+s*grow); pi=f(a,-1); po=f(b,1); return rounded_poly([(Ux(X[0]),pi[0]),(Ux(X[1]),pi[1]),(Ux(X[1]),po[1]),(Ux(X[0]),po[0])],[.05,.05,.05,.05],n=5,ne=16)*[1,side]
def main_door(side,grow=0.,part='all'):
    """belly door ('door') and the narrower panel that closes the side of the leg slot up to the wing root ('ext': carried by the leg, it would swing into the wheels with the belly door); 'all': the opening"""
    x0,x1,yi,zo=MB; g=grow; pi=phi_at_y(np.array([x0,x1]),yi-g,False); po=phi_at_z(np.array([x0+.35,x1-.45]),zo+g); q=rounded_poly([(Ux(x0-g),pi[0]),(Ux(x1+g),pi[1]),(Ux(x1+g-.05),po[1]),(Ux(x0-g+.05),po[0])],[.05,.05,.35,.35],n=8,ne=14)
    a0,a1=LEGSLOT[0]-g,LEGSLOT[1]+g; z0,z1=zo-.17,LEGSLOT[3]+.06; e=side_poly(np.vstack([np.linspace(a,b,14)[:-1] for a,b in (((a0,z0),(a1,z0)),((a1,z0),(a1,z1)),((a1,z1),(a0,z1)),((a0,z1),(a0,z0)))])); m=Polygon(q).union(Polygon(e)) if part=='all' else Polygon(q) if part=='door' else Polygon(e).difference(Polygon(offset_uvphi(q,.006)))
    if part=='door': return q*[1,side]
   
    if g<=0: w=side_poly(np.vstack([np.c_[np.linspace(a0-.15,a1+.18,20),np.interp(np.linspace(a0-.15,a1+.18,20),[a0,a1],[MB_TOP[0],MB_TOP[1]])],[(a1+.18,z1+.15),(a0-.15,z1+.15)]])); m=m.difference(Polygon(w))
    m=max(m.geoms,key=lambda k:k.area) if m.geom_type=='MultiPolygon' else m; return np.asarray(m.exterior.coords)[:-1]*[1,side]
MB_TOP=(LEGSLOT[3]-.02,LEGSLOT[3]-.02)                                            # top edge of the door extension (just under the wing root), set by the wing junction
def leg_slot(side):
    x0,x1,z0,z1=LEGSLOT; q=side_poly(np.vstack([np.linspace(a,b,12)[:-1] for a,b in (((x0,z0),(x1,z0)),((x1,z0),(x1,z1)),((x1,z1),(x0,z1)),((x0,z1),(x0,z0)))]),side); return q
def skin_grid():
    x=np.unique(np.round(np.r_[xU(np.linspace(1e-3,Ux(4.2),nq(74))),np.linspace(4.2,11,nq(48)),np.linspace(11,BX0-.1,nq(18)),np.linspace(BX0-.1,BX0+4.5,nq(26)),np.linspace(BX0+4.5,BX1-8,nq(24)),np.linspace(BX1-8,BX1+.1,nq(44)),np.linspace(BX1+.1,XE,nq(64)),np.linspace(BX0,BX0+1.6,nq(16)),np.linspace(BX1-(6.5 if ty.A380 else 3.6),BX1+.1,nq(84 if ty.A380 else 44)),XS],6))
    k=nq(56); up=np.linspace(0,84,k//2); lo=np.linspace(84,180,nq(72 if ty.A380 else 58)); ph=np.r_[up,lo[1:]]; return Ux(x),np.r_[-ph[::-1],ph[1:]]
def wpoly(p): return Polygon(p)
def span_nodes(us,a,b):
    """grid nodes that enclose [a,b]"""
    i,j=np.searchsorted(us,[a,b]); return us[max(i-1,0):j+1]
def panel(fn,poly,us,vs,thick,uvfn,flip=False):
    """skin panel: outer surface + inner surface/edges (split at the texture strip seam)"""
    pg=Polygon(poly) if not isinstance(poly,Polygon) else poly; k=float(Ux(XS)); st=[(us[us<=k+1e-9],0),(us[us>=k-1e-9],1)] if us[0]<k-1e-6<us[-1] else [(us,None)]
    out=join([trim(fn,u,vs,pg.intersection(sbox(u[0],vs[0],u[-1],vs[-1])),uvfn=uvfn if i is None else fuse_uv(i),flip=flip) for u,i in st]); inn=out.copy(); inn.P=out.P-out.N*thick; inn=inn.flip()
    ed=join([reveal(fn,r,thick,inward=False,flip=flip) for r in ring_uv(pg.intersection(sbox(us[0],vs[0],us[-1],vs[-1])))]); return out,join([inn,ed])

def build(sc):
    us,vs=skin_grid(); xs=xU(us); holes=[]; dt=[]; add=lambda n,m,me,par=None: sc.add(n,m,me,parent=par)
    split=np.searchsorted(us,Ux(XS)-1e-7)
    def tr(poly=None,hol=()):
        """trim over both texture strips"""
        out=[]
        for st,(a,b) in enumerate(((0,split),(split,len(us)-1))):
            u=us[a:b+1]; bx=sbox(u[0],vs[0],u[-1],vs[-1]); h=[g for g in hol if g.intersects(bx)]
            if poly is not None and not poly.intersects(bx): continue
            out.append(trim(F,u,vs,poly,h,uvfn=fuse_uv(st)))
        return join(out)
    def uvp(U,phi): return fuse_uv_x(xU(U),phi)
    # cockpit panes: openings with frame thickness, glass as separate mesh
    fr=[]; gl=[]
    for sd in (1,-1):
        for i in (1,2,3):
            q=pane(i)*[1,sd]; holes.append(Polygon(q)); fr.append(reveal(F,q,.085,steps=2)); pg=Polygon(q); m=trim(F,np.linspace(q[:,0].min()-1e-3,q[:,0].max()+1e-3,nq(14)),np.linspace(q[:,1].min()-1e-2,q[:,1].max()+1e-2,nq(14)),pg)
            o=m.copy(); o.P=m.P-m.N*.006; inn=m.copy(); inn.P=m.P-m.N*.034; gl+=[o,inn.flip()]
            ri=Polygon(q).difference(Polygon(offset_uvphi(q,-.022))); s2=trim(F,np.linspace(q[:,0].min()-1e-3,q[:,0].max()+1e-3,8),np.linspace(q[:,1].min()-1e-2,q[:,1].max()+1e-2,8),ri); s2.P=s2.P-s2.N*.0045; fr.append(s2)   # gasket ring over the glass edge
    add('Fuselage','cockpit_frame',join(fr)); add('CockpitGlass','glass_cockpit',join(gl),'Fuselage')
    # dark lining behind the flight-deck openings (outside of any cockpit interior model, stops see-through)
    ph=[Polygon(pane(i)*[1,sd]) for sd in (1,-1) for i in (1,2,3)]; LX0,LX1,LZ=(1.0,4.6,-.75) if ty.A380 else (.75,3.95,-.62); ul=np.linspace(Ux(LX0),Ux(LX1),nq(40)); vl=np.linspace(-128,128,nq(70)); ln=trim(F,ul,vl,None,ph); ln.P=ln.P-ln.N*.088; ln=ln.flip()
    a=np.linspace(-180,180,49)[:-1]; bk=cap_loop(Fx(np.full(48,LX1),a)*[1,.97,.97]); bk=bk if bk.N[0][0]<0 else bk.flip(); xq=np.linspace(LX0+.2,LX1,14); fl=grid(np.array([[(x,s_*max(float(y_side(x,LZ))-.07,.05),LZ) for s_ in (-1,1)] for x in xq])); fl=fl if fl.N[0][2]>0 else fl.flip(); add('CockpitLining','cockpit_lining',join([ln,bk,fl]),'Fuselage')
    # cabin windows
    cg=[]; cr=[]; rng=np.random.default_rng(7); 
    for sd in (1,-1):
        for x in WIN:
            q=side_poly(window_side(x),sd); holes.append(Polygon(q)); cr.append(reveal(F,q,.016)); m=trim(F,np.linspace(q[:,0].min(),q[:,0].max(),4),np.linspace(q[:,1].min(),q[:,1].max(),4),Polygon(q)); m.P=m.P-m.N*.013
            c=int(rng.choice(16,p=np.r_[np.full(12,.068),np.full(4,.046)])); lo,hi=q.min(0),q.max(0); t=(m.UV-lo)/(hi-lo); t[:,1]=np.where(sd>0,t[:,1],1-t[:,1]); m.UV=np.c_[(c%4+.03+.94*t[:,0])/4,(c//4+.03+.94*t[:,1])/4]; cg.append(m)
    add('Fuselage','window_seal',join(cr)); add('CabinWindows','glass_cabin',join(cg),'Fuselage')
    # doors (separate nodes; 7 mm perimeter gap, 45 mm deep jamb)
    def door(name,xz,sd,mat='paint_fuselage',thick=.05,gap=.007,win=None):
        q=side_poly(xz(0.),sd); h=side_poly(xz(gap),sd); holes.append(Polygon(h)); rv=reveal(F,h,.09); add('Fuselage','door_jamb',rv); pg=Polygon(q); hl=[]
        if win is not None: w=side_poly(win,sd); hl=[Polygon(w)]; m=trim(F,np.linspace(w[:,0].min(),w[:,0].max(),4),np.linspace(w[:,1].min(),w[:,1].max(),4),Polygon(w)); m.P=m.P-m.N*.013; m.UV=m.UV*0+.12; add(name,'glass_cabin',m,'Fuselage'); add(name,'window_seal',reveal(F,w,.016),'Fuselage')
        a,b=np.searchsorted(us,[q[:,0].min(),q[:,0].max()]); uu=us[max(a-1,0):b+1]; vv=vs[(vs>q[:,1].min()-4)&(vs<q[:,1].max()+4)]; pg2=pg.difference(hl[0]) if hl else pg
        o=trim(F,uu,vv,pg2,uvfn=uvp); add(name,mat,o,'Fuselage'); inn=trim(F,uu,vv,pg2); inn.P=inn.P-inn.N*thick; ed=[reveal(F,q,thick,inward=False)]; add(name,'door_inner',join([inn.flip(),*ed]),'Fuselage'); return q
    for k in DOORS:
        for sd,s_ in ((1,'R'),(-1,'L')):
            xc,wd,z0,z1,kind=DOORS[k]; door('DoorPax'+k+s_,lambda g,k=k: door_side(k,g),sd,win=rrect(xc,(z0+z1)/2+(.32 if not ty.A380 else .38),.17,.27,.08,n=6,ne=2) if kind=='A' else rrect(xc,(z0+z1)/2+.05,WIN_W,WIN_H,WIN_R,n=6,ne=2))
    door('DoorCargoFwd',lambda g: rect_side(*CARGO_F,.12,g),1); door('DoorCargoAft',lambda g: rect_side(*CARGO_A,.12,g),1); door('DoorCargoBulk',lambda g: rect_side(*BULK,.10,g),1)
    # gear doors: openings in the skin; the panels are separate animated nodes
    jam=[]
    for sd,s_ in ((1,'R'),(-1,'L')):
        for w in PAIRS:
            nm=PAIRS[w][3]
            q=nose_door(w,sd); q[:,1]=np.where(np.abs(q[:,1])>179.99,sd*180.,q[:,1]); h=nose_door(w,sd,.006); h[:,1]=np.clip(h[:,1],-180,180); holes.append(Polygon(h)); uu=span_nodes(us,q[:,0].min(),q[:,0].max()); vv=span_nodes(vs,q[:,1].min(),q[:,1].max())
            q2=shapely.affinity.scale(Polygon(q),1,1) ; o,i=panel(F,Polygon(q).buffer(0),uu,np.unique(np.r_[vv,sd*180.]),.035,uvp); add(nm+s_,'paint_fuselage',o); add(nm+s_,'primer_bay',i)
        for d in ty.BD: q=belly_door(d,sd); h=belly_door(d,sd,.004); holes.append(Polygon(h)); uu=span_nodes(us,q[:,0].min(),q[:,0].max()); vv=span_nodes(vs,q[:,1].min(),q[:,1].max()); o,i=panel(F,Polygon(q),uu,vv,.04,uvp); add(d[0]+s_,'paint_fuselage',o); add(d[0]+s_,'primer_bay',i)
        q=main_door(sd,0.,'door'); h=main_door(sd,.008); holes.append(Polygon(h)); uu=span_nodes(us,q[:,0].min(),q[:,0].max()); vv=span_nodes(vs,q[:,1].min(),q[:,1].max()); o,i=panel(F,Polygon(q),uu,vv,.05,uvp); add('MainGearDoor'+s_,'paint_fuselage',o); add('MainGearDoor'+s_,'primer_bay',i)
        jam.append(reveal(F,h,.12))
    # wing/gear-leg slot in the belly side is hidden by the leg door; skin itself:
    sk=tr(None,holes); add('Fuselage','paint_fuselage',sk); add('Fuselage','primer_bay',join(jam))
    # aft wing-root fairing (wedge behind the flap root, rear view of sheet 2-3-0)
    # it narrows over its last five metres and runs out flush with the skin
    RFA=ty.ROOTAFT; XA,XF=RFA['x']; n=nq(76); X=np.linspace(XA,XF,n); k=18; wy,za,zb=(PchipInterpolator(*np.array(RFA[q]).T) for q in ('wy','za','zb'))
    sec=[]
    for x in X:
        y0=lambda z: y_side(x,z,False)-.015
        XM=XA+.45*(XF-XA); e=np.clip((x-XM)/(XF-.15-XM),0,1); e=e*e*(3-2*e); ys=float(y_side(x,zb(x)))-.012
        A=np.array([y0(za(x)),za(x)]); B=np.array([wy(x)*(1-e)+ys*e,zb(x)]); T=np.array([y0(za(x)-.05)-A[0],-.05]); T/=np.hypot(*T); L=np.hypot(*(B-A)); t=np.linspace(0,1,k)[:,None]; c1=A+T*.36*L; c2=B-(B-A)*.38
        up=(1-t)**3*A+3*(1-t)**2*t*c1+3*(1-t)*t*t*c2+t**3*B; C=np.array([min(RFA['yc'],float(y_side(x,zb(x)-.36))-.03),zb(x)-.36]); lo=B+(C-B)*np.linspace(0,1,7)[:,None]; lo[:,1]-=.05*(1-e)*np.sin(np.pi*np.linspace(0,1,7)); sec.append((up,lo))
    for sd in (1,-1):
        for q in (0,1):
            P=np.array([np.c_[np.full(len(s_[q]),x),s_[q]] for x,s_ in zip(X,sec)]); P[...,1]*=sd; m=grid(P,out=((XA+XF)/2,0,float(zb((XA+XF)/2))+.4)); m.uv(lambda p: fuse_uv_x(p[:,0],np.degrees(np.arctan2(p[:,1],p[:,2]-z_mid(p[:,0]))))); add('Fuselage','paint_fuselage',m)
    # APU exhaust: end ring, inner pipe
    p=np.radians(np.linspace(0,360,nq(72)+1)); E=F(np.full(p.shape,Ux(XE)),np.degrees(p)-180); c=np.array([XE,0,z_mid(XE)+.0]); c[2]=E[:,2].mean()
    rg=[(1,0),(.93,0.),(.90,-.02),(.88,-.6),(.60,-.9),(0,-.9)]; G=np.stack([c+(E-c)*[1,k,k]+[dx,0,0] for k,dx in rg]); g1=grid(G[:3],out=None); g1=g1 if g1.N[:,0].mean()>0 else g1.flip(); add('Fuselage','titanium_nozzle',g1); g2=grid(G[2:]); d=((g2.P-c)*g2.N)[:,1:].sum(); g2=g2.flip() if d>0 else g2; add('Fuselage','exhaust_dark',g2)
    return holes
