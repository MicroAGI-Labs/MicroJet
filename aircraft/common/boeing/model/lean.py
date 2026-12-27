"""Fewer triangles where nobody can see it, and the distant versions.
hero(sc, tol)   takes points out of every surface as long as the surface stays within `tol` (metres; SKIN, ROUND, HIDDEN below), its texture within five times that and the bent wing within about three times that. Edges of a piece
                (gaps, cut-outs, trailing edges) keep all their points, so that neighbouring pieces still meet without cracks; the normals are the exact ones of the points that stay.
lods(...)       exterior_lod1.glb (about 120 000 triangles, same materials) and exterior_proxy.glb (at most 55 000, one material) of the same scene, node names and animations.
Quadric simplification of meshoptimizer; helpers of the A350's lod.py."""
import numpy as np, meshoptimizer as mo, kit, ty; from geom import *
L_=kit.a350('lod'); LOCK=mo.SIMPLIFY_LOCK_BORDER
SKIN,ROUND,HIDDEN,FLAT=.00022*max(1.,ty.HALF/1.88),.00035,.0010,.00010                                          # tolerance: outer skin (in proportion to the radius of the body: the same angle between two facets); tyres, struts, pipes; insides of bays and ducts; lettering patches, which lie 1 to 2 mm over the skin
HID=('primer_bay','wing_cove','tail_cove','cockpit_lining','door_inner','gear_dark','hose_black','cable','cascade','fan_case','light_reflector','metal_dark')
RND=('steel','gear_paint','rim_paint','rubber_tyre','brake_carbon','chrome_oleo','antenna_white','probe_metal','paint_grey','titanium_plug','rubber_seal','gear_paint')
FREE=('steel','hose_black','cable','brake_carbon','rubber_tyre','rim_paint','gear_dark','chrome_oleo','cascade','decals')                                     # closed or loose parts: their edges need no neighbour
SKIP=('fan_blur',); NOSE=float(np.max([np.max(np.array(c,float)[:,0]) for c in ty.PANES]))+.9
def weights(P,N,UV,fx,F,bend,tex=.2):
    """weight of normal, texture and wing bending in the error: metres of texture per unit from the areas"""
    t=P[F]; a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).sum(); u=UV[F]; b=np.abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1])).sum(); mpu=np.sqrt(a/b) if b>1e-9 else 0.
    return np.array([.012]*3+[tex*min(mpu,60.)]*2+[bend],np.float32)
def simplify(d,err,bend=.35,lock=True,attr=1.,prune=False,tex=.2):
    P,N,UV,fx,F=d
    if len(F)<24: return F
    I=np.ascontiguousarray(F.ravel()); out=np.zeros_like(I); at=np.ascontiguousarray(np.c_[N,UV,fx[:,:1]].astype(np.float32)); n=mo.simplify_with_attributes(out,I,np.ascontiguousarray(P),at,weights(P,N,UV,fx,F,bend,tex)*np.float32(attr),target_index_count=0,target_error=float(err),options=mo.SIMPLIFY_ERROR_ABSOLUTE|(LOCK if lock else 0)|(mo.SIMPLIFY_PRUNE if prune else 0))
    return out[:n].reshape(-1,3).copy()
def parts(sc,skip=()):
    get=lambda l: (join([x[0] for x in l]),np.vstack([x[1] for x in l if len(x[0].F)])); return [(n,m,L_.weld(*get(l))) for n in sc.order for m,l in sc.nodes[n].items() if m not in skip and any(len(x[0].F) for x in l)]
def solid(P,F):
    """without triangles of zero area (also none that become one when the writer joins points closer than 5 micrometres)"""
    if not len(F): return F
    ok=np.ones(len(F),bool)
    for Q in (np.asarray(P,np.float32).astype(float),np.round(np.asarray(P,float)*2e5)/2e5): t=Q[F]; ok&=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)>4e-11
    return F[ok]
def tol(m): return FLAT if m=='decals' else HIDDEN if m in HID else ROUND if m in RND else SKIN
def hero(sc,k=1.):
    """the same scene with fewer points"""
    o=Scene(); [o.node(n,sc.parent[n]) for n in sc.order]
    for n,m,d in parts(sc):
        P,N,UV,fx,F=d
        if n=='Fuselage' and m=='paint_fuselage' and ty.HALF>2.5:                # big types: the nose with its small radii round the windows as fine as on the 737; the cut keeps its points
            c=P[F,0].mean(1)<NOSE; F=np.vstack([simplify((P,N,UV,fx,F[c]),.00016*k),simplify((P,N,UV,fx,F[~c]),SKIN*1.15*k)])
        elif m not in SKIP: F=simplify(d,tol(m)*k,lock=m not in FREE,tex=getattr(ty,'PAINT_TEX',.2) if n=='Fuselage' and m=='paint_fuselage' else .2)
        F=solid(P,F)
        if not len(F): continue
        u=np.unique(F); mp=np.zeros(len(P),int); mp[u]=np.arange(len(u)); f=fx[u]; o.add(n,m,Mesh(P[u].astype(float),N[u].astype(float),mp[F],UV[u].astype(float)),lambda _,f=f: f)
    return o
def lods(src,M,MODEL):
    def reduce(A,target,f):
        lo,hi=1e-4,.25; best=None
        for _ in range(12):
            e=np.sqrt(lo*hi); r=[f(d,e) for _,_,d in A]; n=sum(map(len,r))
            if n>target: lo=e
            else: hi=e; best=(e,r,n)
        return best
    big=ty.HALF>2.5 or ty.XE>43; A=parts(src,('static_wick',));  # big types: bolts and other loose parts smaller than the tolerance go as well
    e,r,k=reduce(A,120000,lambda d,e: solid(d[0],simplify(d,e,.1,False,.6,big))); L_.emit(src,A,r,M,MODEL+'/exterior_lod1.glb'); print('exterior_lod1.glb',k,'tris, tolerance',round(e*1000,1),'mm'); B=[]
    for n in src.order:
        l=[x for m,v in src.nodes[n].items() if m not in L_.SKIP and not m.startswith('light_') for x in v]
        if l: B.append((n,'proxy',L_.weld(join([x[0] for x in l]),np.vstack([x[1] for x in l if len(x[0].F)]),pos_only=True)))
    e,r,k=reduce(B,55000,lambda d,e: solid(d[0],L_.simplify(d,e,0.))); L_.emit(src,B,r,dict(proxy=dict(pbrMetallicRoughness=dict(baseColorFactor=[.8,.8,.8,1],metallicFactor=0.,roughnessFactor=.5))),MODEL+'/exterior_proxy.glb'); print('exterior_proxy.glb',k,'tris, tolerance',round(e*1000,1),'mm')
