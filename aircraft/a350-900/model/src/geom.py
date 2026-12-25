"""Mesh toolkit for the parametric aircraft generator (numpy only + shapely for trimming).
All geometry is in the aircraft frame: X aft from nose tip, Y right, Z up, metres."""
import numpy as np, json, struct, os
from shapely.geometry import Polygon, box as sbox, MultiPolygon, GeometryCollection
from shapely.ops import unary_union
from shapely import prepared
import shapely, mapbox_earcut as earcut
Q = float(os.environ.get('A350_Q', '1'))          # global tessellation quality (1 = hero mesh)
def nq(n, lo=3): return max(lo, int(round(n*Q)))
def unit(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-30)

class Mesh:
    __slots__=('P','N','UV','F')
    def __init__(s,P,N,F,UV=None):
        s.P=np.asarray(P,float).reshape(-1,3); s.N=np.asarray(N,float).reshape(-1,3); s.F=np.asarray(F,np.int64).reshape(-1,3)
        s.UV=np.zeros((len(s.P),2)) if UV is None else np.asarray(UV,float).reshape(-1,2)
    def copy(s): return Mesh(s.P.copy(),s.N.copy(),s.F.copy(),s.UV.copy())
    def flip(s): return Mesh(s.P,-s.N,s.F[:,::-1],s.UV)
    def xf(s,R=np.eye(3),t=(0,0,0)):
        R=np.asarray(R,float); m=Mesh(s.P@R.T+np.asarray(t,float),unit(s.N@np.linalg.inv(R)),s.F,s.UV)
        return Mesh(m.P,m.N,m.F[:,::-1],m.UV) if np.linalg.det(R)<0 else m
    def mirror(s): return s.xf(np.diag([1,-1,1.]))
    def uv(s,fn): s.UV=np.asarray(fn(s.P),float); return s
    def uvrect(s,u0,v0,u1,v1): s.UV=s.UV*[u1-u0,v1-v0]+[u0,v0]; return s
    def fix(s):
        """make winding agree with vertex normals, drop degenerate triangles"""
        a,b,c=(s.P[s.F[:,i]] for i in range(3)); g=np.cross(b-a,c-a); A=np.linalg.norm(g,axis=1); k=A>1e-12
        F=s.F[k]; g=g[k]; d=(g*s.N[F].sum(1)).sum(1)<0; F=F.copy(); F[d]=F[d][:,::-1]; return Mesh(s.P,s.N,F,s.UV)
    def volume(s):
        a,b,c=(s.P[s.F[:,i]] for i in range(3)); return (a*np.cross(b,c)).sum()/6
def join(ms):
    ms=[m for m in ms if m is not None and len(m.F)]
    if not ms: return Mesh(np.zeros((0,3)),np.zeros((0,3)),np.zeros((0,3),int))
    o=np.cumsum([0]+[len(m.P) for m in ms])
    return Mesh(np.vstack([m.P for m in ms]),np.vstack([m.N for m in ms]),np.vstack([m.F+k for m,k in zip(ms,o)]),np.vstack([m.UV for m in ms]))
def rot(axis,deg):
    a=unit(axis); t=np.radians(deg); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def about(m,axis,deg,piv): R=rot(axis,deg); p=np.asarray(piv,float); return m.xf(R,p-R@p)

# ---------- structured grids ----------
def grid_faces(nu,nv,cu=False,cv=False):
    i=np.arange(nu if cu else nu-1); j=np.arange(nv if cv else nv-1); I,J=np.meshgrid(i,j,indexing='ij'); I=I.ravel(); J=J.ravel()
    a=I*nv+J; b=((I+1)%nu)*nv+J; c=((I+1)%nu)*nv+(J+1)%nv; d=I*nv+(J+1)%nv
    return np.vstack([np.c_[a,b,c],np.c_[a,c,d]])
def grid_normals(P,cu=False,cv=False):
    def d(A,ax,cl):
        if cl: return np.roll(A,-1,ax)-np.roll(A,1,ax)
        return np.gradient(A,axis=ax,edge_order=2 if A.shape[ax]>2 else 1)
    n=np.cross(d(P,0,cu),d(P,1,cv)); L=np.linalg.norm(n,axis=2,keepdims=True)
    bad=(L[...,0]<1e-12)
    n=n/(L+1e-30)
    if bad.any():                                   # collapsed poles: borrow neighbour average
        for ax in (0,1):
            for e in (0,-1):
                sl=[slice(None)]*2; sl[ax]=e; nb=[slice(None)]*2; nb[ax]=1 if e==0 else -2
                if bad[tuple(sl)].all(): n[tuple(sl)]=unit(n[tuple(nb)].mean(0))
    return n
def grid(P,N=None,uv=None,cu=False,cv=False,out=None):
    """P (nu,nv,3) -> mesh. `out`: reference point/direction fn to orient outward (point = away from it)."""
    P=np.asarray(P,float); nu,nv=P.shape[:2]
    if N is None: N=grid_normals(P,cu,cv)
    if uv is None: u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'); uv=np.stack([u,v],-1)
    m=Mesh(P,N,grid_faces(nu,nv,cu,cv),uv)
    if out is not None:
        o=np.asarray(out,float); d=((P-o)*N).sum(-1).mean() if o.shape==(3,) else (N*o).sum(-1).mean()
        if d<0: m.N=-m.N
    return m.fix()
def surf(fn,u,v,eps=1e-4,flip=False,uvfn=None):
    """sample fn(U,V)->P with analytic (finite-difference) normals"""
    U,V=np.meshgrid(u,v,indexing='ij'); P=fn(U,V); N=fd_normal(fn,U,V,eps,(min(u),max(u)),(min(v),max(v)))
    if flip: N=-N
    uv=np.stack([U,V],-1) if uvfn is None else uvfn(U,V)
    return Mesh(P,N,grid_faces(len(u),len(v)),uv).fix()
def fd_normal(fn,U,V,eps=1e-4,ur=None,vr=None):
    eu,ev=(eps if np.ndim(eps) else (eps,eps))
    u0=U-eu; u1=U+eu; v0=V-ev; v1=V+ev
    if ur: u0=np.clip(u0,*ur); u1=np.clip(u1,*ur)
    if vr: v0=np.clip(v0,*vr); v1=np.clip(v1,*vr)
    return unit(np.cross(fn(u1,V)-fn(u0,V),fn(U,v1)-fn(U,v0)))

# ---------- trimmed surface patches ----------
def _polys(g):
    if g.is_empty: return []
    if isinstance(g,Polygon): return [g]
    if isinstance(g,(MultiPolygon,GeometryCollection)): return [p for q in g.geoms for p in _polys(q)]
    return []
def tri_poly(p):
    rings=[np.asarray(p.exterior.coords)[:-1]]+[np.asarray(r.coords)[:-1] for r in p.interiors]
    V=np.vstack(rings); e=np.cumsum([len(r) for r in rings]).astype(np.uint32)
    return V,earcut.triangulate_float64(V,e).reshape(-1,3).astype(np.int64)
def trim(fn,us,vs,region=None,holes=(),uvfn=None,flip=False,eps=1e-4,nclip=None):
    """Tessellate the part of the parametric surface fn(U,V) lying in `region` minus `holes` (shapely polygons in uv space).
    Uncut cells stay quads; cut cells are clipped exactly, so neighbours share the same edge vertices (watertight)."""
    us=np.asarray(us,float); vs=np.asarray(vs,float); full=sbox(us[0],vs[0],us[-1],vs[-1])
    reg=full if region is None else region.intersection(full)
    hol=unary_union([h for h in holes]) if len(holes) else None
    if hol is not None: reg=reg.difference(hol)
    reg=shapely.set_precision(reg,1e-9) if False else reg
    nu,nv=len(us),len(vs); C=shapely.box(*[a.ravel() for a in (np.repeat(us[:-1,None],nv-1,1),np.repeat(vs[None,:-1],nu-1,0),np.repeat(us[1:,None],nv-1,1),np.repeat(vs[None,1:],nu-1,0))])
    shapely.prepare(reg); ins=shapely.contains_properly(reg,C); cut=shapely.intersects(reg,C)&~ins
    I,J=np.divmod(np.nonzero(ins)[0],nv-1); a=I*nv+J; F=[np.vstack([np.c_[a,a+nv,a+nv+1],np.c_[a,a+nv+1,a+1]])]
    UU,VV=np.meshgrid(us,vs,indexing='ij'); X=[np.c_[UU.ravel(),VV.ravel()]]; off=len(X[0])
    ci=np.nonzero(cut)[0]
    for k,g in zip(ci,shapely.intersection(reg,C[ci])):
        for p in _polys(g):
            if p.area<1e-13: continue
            V,T=tri_poly(p)
            if len(T): X.append(V); F.append(T+off); off+=len(V)
    X=np.vstack(X); F=np.vstack(F)
    K=np.round(X/1e-8).astype(np.int64); _,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); X=X[ix]; F=inv.ravel()[F]
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    used=np.unique(F); m=np.full(len(X),-1); m[used]=np.arange(len(used)); X=X[used]; F=m[F]
    U,V=X[:,0],X[:,1]; P=fn(U,V); N=fd_normal(fn,U,V,eps,(us[0],us[-1]),(vs[0],vs[-1]))
    if flip: N=-N
    return Mesh(P,N,F,X if uvfn is None else uvfn(U,V)).fix()
def ring_uv(poly):
    """boundary rings of a polygon (list of (n,2), open)"""
    return [np.asarray(r.coords)[:-1] for q in _polys(poly) for r in [q.exterior,*q.interiors]]
def reveal(fn,ring,depth,flip=False,eps=1e-4,inward=True,steps=1,lip=0.0):
    """wall going from the surface edge `ring` (uv, closed) to -depth along the normal; faces the inside of the hole"""
    r=np.asarray(ring,float); U,V=r[:,0],r[:,1]; P=fn(U,V); N=fd_normal(fn,U,V,eps)
    if flip: N=-N
    D=np.linspace(0,depth,steps+1); G=P[:,None]-N[:,None]*D[None,:,None]
    c=P.mean(0); T=np.roll(P,-1,0)-np.roll(P,1,0); W=unit(np.cross(T,N)); 
    if ((c-P)*W).sum(1).mean()<0: W=-W
    if not inward: W=-W
    return Mesh(G,np.repeat(W[:,None],steps+1,1),grid_faces(len(r),steps+1,cu=True)).fix()

# ---------- 2-D outlines ----------
def rounded_poly(pts,rad,bulge=None,n=8,ne=6):
    """closed outline through corner points with fillet radii; bulge = sagitta (outward +) per edge i->i+1"""
    p=np.asarray(pts,float); k=len(p); rad=np.broadcast_to(np.asarray(rad,float),(k,)); b=np.zeros(k) if bulge is None else np.broadcast_to(np.asarray(bulge,float),(k,))
    area=0.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); sg=1 if area>0 else -1
    dens=[]
    for i in range(k):                                                   # edges as parabolic arcs
        a,c=p[i],p[(i+1)%k]; t=np.linspace(0,1,41)[:,None]; e=c-a; nrm=np.array([e[1],-e[0]])/np.hypot(*e)*sg
        dens.append((a+e*t+nrm*b[i]*4*t*(1-t)))
    out=[]
    for i in range(k):                                                   # trim each edge by its corner radii then join with quadratic fillets
        e=dens[i]; L=np.r_[0,np.cumsum(np.hypot(*np.diff(e,axis=0).T))]; r0,r1=rad[i],rad[(i+1)%k]
        s=np.linspace(min(r0,L[-1]*.49),L[-1]-min(r1,L[-1]*.49),ne+1); out.append(np.c_[np.interp(s,L,e[:,0]),np.interp(s,L,e[:,1])])
    res=[]
    for i in range(k):
        res.append(out[i]); a=out[i][-1]; c=out[(i+1)%k][0]; q=p[(i+1)%k]; t=np.linspace(0,1,n+2)[1:-1,None]
        if rad[(i+1)%k]>0:                                               # cubic close to a circular arc
            h=.5523; b1=a+(q-a)*h; b2=c+(q-c)*h; res.append((1-t)**3*a+3*(1-t)**2*t*b1+3*(1-t)*t*t*b2+t**3*c)
    r=np.vstack(res); d=np.hypot(*(r-np.roll(r,1,0)).T); return r[d>1e-7]
def rrect(cx,cy,w,h,r,n=8,ne=3): return rounded_poly([(cx-w/2,cy-h/2),(cx+w/2,cy-h/2),(cx+w/2,cy+h/2),(cx-w/2,cy+h/2)],r,n=n,ne=ne)

# ---------- primitives ----------
def _split_profile(p,crease=25.):
    """index runs of a polyline separated at hard corners"""
    p=np.asarray(p,float); d=unit(np.diff(p,axis=0)); c=(d[1:]*d[:-1]).sum(1); br=np.nonzero(c<np.cos(np.radians(crease)))[0]+1
    e=[0,*br,len(p)-1]; return [(a,b) for a,b in zip(e[:-1],e[1:])]
def frame(d):
    d=unit(d); h=np.array([0,0,1.]) if abs(d[2])<.9 else np.array([1.,0,0]); a=unit(np.cross(h,d)); return a,np.cross(d,a)
def revolve(prof,n=48,o=(0,0,0),axis=(1,0,0),crease=25.,a0=0,a1=360,ref=None,scale=None,uvl=None):
    """prof: (k,2) of (axial, radius); outward = right of travel direction with increasing axial (i.e. +radius side)"""
    prof=np.asarray(prof,float); ax=unit(axis); e1,e2=(frame(ax) if ref is None else (unit(ref),np.cross(ax,unit(ref)))); o=np.asarray(o,float)
    full=abs(a1-a0-360)<1e-6; n=max(6,int(n)); th=np.radians(np.linspace(a0,a1,n+1)); L=np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]; L=L/max(L[-1],1e-9); ms=[]
    for a,b in _split_profile(prof,crease):
        p=prof[a:b+1]; t=np.gradient(p,axis=0) if len(p)>2 else np.repeat(np.diff(p,axis=0),2,0); t=unit(t); nx,nr=-t[:,1],t[:,0]
        c,s=np.cos(th),np.sin(th); dirs=np.outer(c,e1)+np.outer(s,e2)
        P=o+p[:,0][:,None,None]*ax+p[:,1][:,None,None]*dirs[None]; N=nx[:,None,None]*ax+nr[:,None,None]*dirs[None]
        uv=np.stack(np.meshgrid(L[a:b+1],np.linspace(0,1,n+1),indexing='ij'),-1); ms.append(Mesh(P,N,grid_faces(len(p),n+1),uv).fix())
    return join(ms)
def cyl(p0,p1,r0,r1=None,n=24,cap=True,bev=None):
    p0=np.asarray(p0,float); p1=np.asarray(p1,float); r1=r0 if r1 is None else r1; L=np.linalg.norm(p1-p0); b=min(.12*min(r0,r1),L*.2) if bev is None else bev
    pr=[(0,0),(0,r0-b),(b,r0),(L-b,r1),(L,r1-b),(L,0)] if cap else [(0,r0),(L,r1)]
    if b==0 and cap: pr=[(0,0),(0,r0),(L,r1),(L,0)]
    return revolve(pr,n,p0,p1-p0,crease=20)
def lathe(p0,p1,prof,n=24): d=np.asarray(p1,float)-np.asarray(p0,float); return revolve(prof,n,p0,d,crease=20)
def tube(path,r,n=10,closed=False,cap=True):
    """swept circle along a polyline (parallel transport)"""
    p=np.asarray(path,float); k=len(p); t=unit(np.gradient(p,axis=0)); a,b=frame(t[0]); A=[];B=[]
    for i in range(k):
        a=unit(a-t[i]*(a@t[i])); b=np.cross(t[i],a); A.append(a); B.append(b)
    th=np.linspace(0,2*np.pi,n+1); r=np.broadcast_to(np.asarray(r,float),(k,)); D=np.array(A)[:,None]*np.cos(th)[None,:,None]+np.array(B)[:,None]*np.sin(th)[None,:,None]
    m=[Mesh(p[:,None]+D*r[:,None,None],D,grid_faces(k,n+1)).fix()]
    if cap:
        for e,s in ((0,-1),(-1,1)): P=np.vstack([p[e],p[e]+D[e]*r[e]]); m.append(Mesh(P,np.repeat([s*t[e]],n+2,0),[(0,i,i+1) for i in range(1,n+1)]).fix())
    return join(m)
def spline(pts,n=24,closed=False):
    from scipy.interpolate import CubicSpline
    p=np.asarray(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; return CubicSpline(d,p)(np.linspace(0,d[-1],n))
def hose(pts,r=.012,n=24,sides=8): return tube(spline(pts,n),r,sides)
def flat(P,F,N=None):
    P=np.asarray(P,float); F=np.asarray(F); a=P[F]; n=unit(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])); return Mesh(a.reshape(-1,3),np.repeat(n,3,0),np.arange(len(F)*3).reshape(-1,3))
def prism(outline,h0,h1,o=(0,0,0),ex=(1,0,0),ey=(0,1,0),ez=None,bev=0.,smooth=30.,holes=()):
    """extrude a 2-D outline (ccw or cw) between h0 and h1 along ez, optional bevel; smooth shading on side runs below `smooth` deg"""
    ex=np.asarray(ex,float); ey=np.asarray(ey,float); ez=np.cross(ex,ey) if ez is None else np.asarray(ez,float); o=np.asarray(o,float)
    pg=shapely.make_valid(Polygon(np.asarray(outline)[:,:2],[np.asarray(h)[:,:2] for h in holes])); pg=max(_polys(pg),key=lambda q:q.area); pg=shapely.geometry.polygon.orient(pg)
    T=lambda q,h: o+q[:,:1]*ex+q[:,1:2]*ey+np.reshape(h,(-1,1))*ez; ms=[]
    inner=pg.buffer(-bev,join_style=2) if bev>0 else pg
    if bev>0 and (inner.is_empty or len(_polys(inner))!=1 or len(_polys(inner)[0].exterior.coords)!=len(pg.exterior.coords)): inner=pg; bev=0
    inner=shapely.geometry.polygon.orient(_polys(inner)[0])
    V,F=tri_poly(inner)
    for h,s in ((h0,-1),(h1,1)): ms.append(Mesh(T(V,np.full(len(V),h)),np.repeat([s*ez],len(V),0),F).fix())
    for kr,(r,ri) in enumerate(zip([pg.exterior,*pg.interiors],[inner.exterior,*inner.interiors])):
        q=np.asarray(r.coords)[:-1]; qi=np.asarray(ri.coords)[:-1]
        if bev>0 and len(q)==len(qi):                                   # match start vertex
            k=np.argmin(((qi-q[0])**2).sum(1)); qi=np.roll(qi,-k,0)
        else: qi=q
        k=len(q); d=unit(np.roll(q,-1,0)-q); en=np.c_[d[:,1],-d[:,0]]                                       # outward for ccw exterior
        prev=np.roll(en,1,0); sm=(en*prev).sum(1)>np.cos(np.radians(smooth)); vn=unit(en+prev); n0=np.where(sm[:,None],vn,en); n1=np.where(np.roll(sm,-1)[:,None],np.roll(vn,-1,0),en)
        j=(np.arange(k)+1)%k
        def quad(qa,ha,qb,hb,nz):
            A=T(qa,np.full(k,ha)); B=T(qa[j],np.full(k,ha)); C=T(qb[j],np.full(k,hb)); D=T(qb,np.full(k,hb))
            m0=unit(n0[:,:1]*ex+n0[:,1:]*ey+nz*ez); m1=unit(n1[:,:1]*ex+n1[:,1:]*ey+nz*ez)
            P=np.stack([A,B,C,D],1).reshape(-1,3); N=np.stack([m0,m1,m1,m0],1).reshape(-1,3); i=np.arange(k)*4; ms.append(Mesh(P,N,np.vstack([np.c_[i,i+1,i+2],np.c_[i,i+2,i+3]])).fix())
        if bev>0: quad(qi,h0,q,h0+bev,-1.); quad(q,h0+bev,q,h1-bev,0.); quad(q,h1-bev,qi,h1,1.)
        else: quad(q,h0,q,h1,0.)
    return join(ms)
def bbox(c,s,R=np.eye(3),bev=None):
    """bevelled box: centre, size"""
    s=np.asarray(s,float); b=min(s)*.12 if bev is None else bev; w,d,h=s/2; m=prism([(-w,-d),(w,-d),(w,d),(-w,d)],-h,h,bev=b); return m.xf(R,c)
def beam(p0,p1,w,h,up=(0,0,1),taper=1.,bev=None):
    """rectangular bar from p0 to p1; w along cross(dir,up), h along up'"""
    p0=np.asarray(p0,float); p1=np.asarray(p1,float); d=unit(p1-p0); s=unit(np.cross(d,up)); u=np.cross(s,d); L=np.linalg.norm(p1-p0); b=min(w,h)*.15 if bev is None else bev
    m=prism([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],0,L,ex=s,ey=u,ez=d,o=p0,bev=b)
    if taper!=1.: t=((m.P-p0)@d)/L; k=1+(taper-1)*t; c=p0+np.outer(t*L,d); m.P=c+(m.P-c)*k[:,None]
    return m
def ibeam(p0,p1,w,h,up=(0,0,1),web=.35,fl=.22):
    """I-section link (forged stay)"""
    p0=np.asarray(p0,float); p1=np.asarray(p1,float); d=unit(p1-p0); s=unit(np.cross(d,up)); u=np.cross(s,d); L=np.linalg.norm(p1-p0); a,b=w/2,h/2; f=h*fl; k=a*web
    return prism([(-a,-b),(a,-b),(a,-b+f),(k,-b+f*1.4),(k,b-f*1.4),(a,b-f),(a,b),(-a,b),(-a,b-f),(-k,b-f*1.4),(-k,-b+f*1.4),(-a,-b+f)],0,L,ex=s,ey=u,ez=d,o=p0,bev=min(w,h)*.04)
def lug(c,axis,r,w,hole=.45,n=28): return revolve([(-w/2,r*hole),(-w/2,r*.93),(-w/2+r*.07,r),(w/2-r*.07,r),(w/2,r*.93),(w/2,r*hole),(-w/2,r*hole)],n,c,axis,crease=20)
def bolt(c,axis,r,h): return prism([(r*np.cos(a),r*np.sin(a)) for a in np.arange(6)*np.pi/3],0,h,o=c,ex=frame(axis)[0],ey=frame(axis)[1],ez=unit(axis),bev=r*.12)
def ellipsoid(c,r,n=20,m=12,half=None):
    u=np.linspace(0,np.pi if half is None else np.pi/2,m); v=np.linspace(0,2*np.pi,n+1); U,V=np.meshgrid(u,v,indexing='ij'); d=np.stack([np.sin(U)*np.cos(V),np.sin(U)*np.sin(V),np.cos(U)],-1); r=np.asarray(r,float)
    return Mesh(np.asarray(c)+d*r,unit(d/r),grid_faces(m,n+1)).fix()
def sweep(sec,frames,smooth=30.,caps=True,closed=True):
    """loft matched section loops: sec list of (k,3) arrays (same count); hard edges along the loop where the angle exceeds `smooth`"""
    S=np.asarray(sec,float); m,k=S.shape[:2]; mid=S[m//2]; nxt=np.roll(mid,-1,0)-mid; d=unit(nxt); L=np.linalg.norm(nxt,axis=1); c=(d*np.roll(d,1,0)).sum(1)
    br=[i for i in range(k) if c[i]<np.cos(np.radians(smooth)) and (closed or 0<i<k-1)]; ms=[]
    if not closed: br=[0]+[b for b in br if 0<b<k-1]+[k-1]
    elif not br: ms.append(grid(np.concatenate([S,S[:,:1]],1),N=(lambda n:np.concatenate([n,n[:,:1]],1))(grid_normals(S,cv=True))))
    if br:
        prs=list(zip(br,br[1:]+([br[0]+k] if closed else []))) if closed else list(zip(br[:-1],br[1:]))
        for a,b in prs:
            ix=np.arange(a,b+1)%k; ms.append(grid(S[:,ix]))
    r=join(ms)
    if closed:
        cap=[]
        for e,s in ((0,-1),(-1,1)): cap.append(cap_loop(S[e]))
        ax=S[-1].mean(0)-S[0].mean(0)
        for cp,s in zip(cap,(-1,1)):
            if (cp.N.mean(0)@ax)*s<0: cp.N=-cp.N; cp.F=cp.F[:,::-1]
        w=join([r,*cap])
        if w.volume()<0: r=r.flip()
        return join([r,*cap]) if caps else r
    return r
def cap_loop(L):
    """planar-ish polygon cap for a 3-D loop"""
    L=np.asarray(L,float); c=L.mean(0); n=unit(np.cross(L-c,np.roll(L,-1,0)-c).sum(0)); a,b=frame(n); q=np.c_[(L-c)@a,(L-c)@b]; p=Polygon(q)
    e=np.array([len(q)],np.uint32); F=earcut.triangulate_float64(q,e).reshape(-1,3).astype(np.int64); return Mesh(L,np.repeat([n],len(L),0),F).fix()

# ---------- scene + GLB ----------
class Scene:
    def __init__(s): s.nodes={}; s.order=[]; s.parent={}
    def node(s,name,parent=None):
        if name not in s.nodes: s.nodes[name]={}; s.order.append(name); s.parent[name]=parent
        elif parent and not s.parent[name]: s.parent[name]=parent
        return name
    def add(s,name,mat,mesh,flex=None,parent=None):
        """flex: None -> (0,0); else fn(P)->(n,2)"""
        if mesh is None or len(mesh.F)==0: return
        s.node(name,parent); mesh=mesh if mesh.UV is not None else mesh; fx=np.zeros((len(mesh.P),2)) if flex is None else flex(mesh.P); s.nodes[name].setdefault(mat,[]).append((mesh,fx))
    def tris(s): return {n:sum(len(m.F) for l in d.values() for m,_ in l) for n,d in s.nodes.items()}
def tangents(P,N,UV,F):
    a,b,c=(P[F[:,i]] for i in range(3)); ua,ub,uc=(UV[F[:,i]] for i in range(3)); e1,e2=b-a,c-a; d1,d2=ub-ua,uc-ua; r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; ok=np.abs(r)>1e-16; r=np.where(ok,1/np.where(ok,r,1),0)
    t=(e1*d2[:,1:2]-e2*d1[:,1:2])*r[:,None]; bt=(e2*d1[:,0:1]-e1*d2[:,0:1])*r[:,None]; A=np.linalg.norm(np.cross(e1,e2),axis=1,keepdims=True); T=np.zeros_like(P); B=np.zeros_like(P)
    for i in range(3): np.add.at(T,F[:,i],unit(t)*A); np.add.at(B,F[:,i],unit(bt)*A)
    bad=np.linalg.norm(T,axis=1)<1e-12; T[bad]=np.cross(N[bad],[.3,.5,.8]); T=unit(T-N*(T*N).sum(1,keepdims=True)); w=np.where((np.cross(N,T)*B).sum(1)<0,-1.,1.); return np.c_[T,w]
def split_mirror(P,N,UV,F):
    """vertices shared by triangles of opposite uv handedness must be split before computing tangents"""
    ua,ub,uc=(UV[F[:,i]] for i in range(3)); s=((ub-ua)[:,0]*(uc-ua)[:,1]-(uc-ua)[:,0]*(ub-ua)[:,1])<0; k=np.repeat(s[:,None],3,1).ravel()*len(P)+F.ravel(); uq,inv=np.unique(k,return_inverse=True); ix=uq%len(P); return ix,inv.reshape(-1,3)
def write_glb(scene,path,mats,textures,extras=None,tan_mats=()):
    """mats: name -> glTF material dict (texture refs as {'tex':'file.png'}); textures are external URIs relative to the glb"""
    js=dict(asset=dict(version='2.0',generator='microjet a350 generator'),scene=0,scenes=[dict(nodes=[],name='exterior')],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[]); buf=bytearray()
    if extras: js['asset']['extras']=extras
    imgs=[]; 
    def tex(t):
        if t not in imgs: imgs.append(t)
        return imgs.index(t)
    def conv(o):
        if isinstance(o,dict):
            if 'tex' in o: r=dict(o); r['index']=tex(r.pop('tex')); return r
            return {k:conv(v) for k,v in o.items()}
        if isinstance(o,(list,tuple)): return [conv(v) for v in o]
        return o
    mi={}
    def view(b,target):
        while len(buf)%4: buf.append(0)
        js['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b),target=target)); buf.extend(b); return len(js['bufferViews'])-1
    def acc(a,ct,ty,target,mm=False):
        d=dict(bufferView=view(a.tobytes(),target),componentType=ct,count=len(a) if ty!='SCALAR' else a.size,type=ty)
        if mm: d['min']=[float(x) for x in a.min(0)]; d['max']=[float(x) for x in a.max(0)]
        js['accessors'].append(d); return len(js['accessors'])-1
    ids={}
    for n in scene.order:
        prim=[]
        for mat,l in scene.nodes[n].items():
            if mat not in mi:
                mi[mat]=len(js['materials']); js['materials'].append(conv(dict(name=mat,**mats[mat])))
            m=join([x[0] for x in l]); fx=np.vstack([x[1] for x in l if len(x[0].F)])
            P,N,UV,F=m.P,m.N,m.UV,m.F
            if mat in tan_mats: ix,F=split_mirror(P,N,UV,F); P,N,UV,fx=P[ix],N[ix],UV[ix],fx[ix]
            # weld identical vertices, drop unused
            K=np.c_[np.round(P*2e5),np.round(N*2000),np.round(UV*4e5),np.round(fx*1e4)].astype(np.int64); used=np.unique(F); K=K[used]; mp=np.full(len(P),-1); mp[used]=np.arange(len(used)); F=mp[F]
            _,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); sel=used[ix]; F=inv.ravel()[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
            # cache friendly order
            o=np.argsort(F.min(1),kind='stable'); F=F[o]; P,N,UV,fx=P[sel],unit(N[sel]),UV[sel],fx[sel]
            at=dict(POSITION=acc(P.astype('<f4'),5126,'VEC3',34962,True),NORMAL=acc(N.astype('<f4'),5126,'VEC3',34962),TEXCOORD_0=acc(UV.astype('<f4'),5126,'VEC2',34962),TEXCOORD_1=acc(fx.astype('<f4'),5126,'VEC2',34962))
            if mat in tan_mats: at['TANGENT']=acc(tangents(P,N,UV,F).astype('<f4'),5126,'VEC4',34962)
            prim.append(dict(attributes=at,indices=acc(F.astype('<u4').ravel(),5125,'SCALAR',34963),material=mi[mat],mode=4))
        nd=dict(name=n)
        if prim: js['meshes'].append(dict(name=n,primitives=prim)); nd['mesh']=len(js['meshes'])-1
        ids[n]=len(js['nodes']); js['nodes'].append(nd)
    for n in scene.order:
        p=scene.parent[n]
        if p: js['nodes'][ids[p]].setdefault('children',[]).append(ids[n])
        else: js['scenes'][0]['nodes'].append(ids[n])
    if imgs:
        js['images']=[dict(uri=t,name=os.path.basename(t)) for t in imgs]; js['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]; js['textures']=[dict(sampler=0,source=i) for i in range(len(imgs))]
    ext={k for m in js['materials'] for k in m.get('extensions',{})}
    if ext: js['extensionsUsed']=sorted(ext)
    while len(buf)%4: buf.append(0)
    js['buffers']=[dict(byteLength=len(buf))]; j=json.dumps(js,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    with open(path,'wb') as f: f.write(struct.pack('<III',0x46546C67,2,12+8+len(j)+8+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+bytes(buf))
    return js
