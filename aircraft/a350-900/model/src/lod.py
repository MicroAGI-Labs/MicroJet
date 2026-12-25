"""Reduced meshes with the node names, hierarchy and animations of the hero model:
   exterior_lod1.glb  ~120k triangles, same materials      exterior_proxy.glb  <=60k triangles, one opaque material (shadows, collision)
Quadric-error simplification (meshoptimizer) at one absolute tolerance for the whole aircraft, found by bisection."""
import ctypes as ct, numpy as np, meshoptimizer as mo; from meshoptimizer import simplifier as _s; from geom import *
_u,_f=ct.POINTER(ct.c_uint),ct.POINTER(ct.c_float); _z=ct.c_size_t
_s.lib.meshopt_simplifyWithAttributes.argtypes=[_u,_u,_z,_f,_z,_z,_f,_z,_f,_z,ct.POINTER(ct.c_ubyte),_z,ct.c_float,ct.c_uint,_f]; _s.lib.meshopt_simplifyWithAttributes.restype=_z   # the wheel leaves this prototype undeclared
def weld(m,fx,pos_only=False):
    P=np.round(m.P*1e5)/1e5; K=np.round(P*1e5).astype(np.int64)
    if pos_only: K=np.c_[K,np.round(fx*200).astype(np.int64)]
    else: K=np.c_[K,np.round(m.N*200),np.round(m.UV*4e5),np.round(fx*1e4)].astype(np.int64)
    _,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); F=inv.ravel()[m.F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    return P[ix].astype(np.float32),m.N[ix].astype(np.float32),m.UV[ix].astype(np.float32),fx[ix].astype(np.float32),F.astype(np.uint32)
def simplify(d,err,attr):
    P,N,UV,fx,F=d
    if len(F)<8: return F
    P=np.ascontiguousarray(P); I=np.ascontiguousarray(F.ravel()); out=np.zeros_like(I); kw=dict(target_index_count=0,target_error=float(err),options=mo.SIMPLIFY_ERROR_ABSOLUTE|mo.SIMPLIFY_PRUNE)
    n=mo.simplify_with_attributes(out,I,P,np.ascontiguousarray(np.c_[N,UV].astype(np.float32)),np.array([.02,.02,.02,.4,.4],np.float32)*attr,**kw) if attr else mo.simplify(out,I,P,**kw)
    return out[:n].reshape(-1,3).copy()
def reduce(parts,target,attr):
    lo,hi=1e-4,.25; best=None
    for _ in range(12):
        e=np.sqrt(lo*hi); r=[simplify(d,e,attr) for _,_,d in parts]; n=sum(map(len,r))
        if n>target: lo=e
        else: hi=e; best=(e,r,n)
    return best
def renormal(P,N,F):
    """area-weighted normals of the simplified surface"""
    c=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); o=np.zeros((len(P),3))
    for i in range(3): np.add.at(o,F[:,i],c)
    return np.where(np.linalg.norm(o,axis=1,keepdims=True)>1e-12,unit(o),N)
def emit(src,parts,res,mats,path):
    sc=Scene()
    for n in src.order: sc.node(n,src.parent[n])
    for (n,mat,(P,N,UV,fx,_)),F in zip(parts,res):
        if len(F): u=np.unique(F); mp=np.zeros(len(P),int); mp[u]=np.arange(len(u)); p=P[u].astype(float); nn=renormal(p,N[u],mp[F]) if mat=='proxy' else N[u].astype(float); m=Mesh(p,nn,mp[F],UV[u].astype(float)); f=fx[u]; sc.add(n,mat,m,lambda _,f=f: f)
    write_glb(sc,path,mats,[]); return sc
SKIP=('decals','fan_blur','lens_clear','static_wick')
def build(scene,M,MODEL):
    src=scene(.5)[0]; get=lambda l: (join([x[0] for x in l]),np.vstack([x[1] for x in l if len(x[0].F)]))
    A=[(n,mat,weld(*get(l))) for n in src.order for mat,l in src.nodes[n].items() if mat not in ('static_wick',)]; e,r,k=reduce(A,120000,1.); emit(src,A,r,M,MODEL+'/exterior_lod1.glb'); print('exterior_lod1.glb',k,'tris, tolerance',round(e*1000,1),'mm')
    B=[]
    for n in src.order:
        l=[x for mat,v in src.nodes[n].items() if mat not in SKIP and not mat.startswith('light_') for x in v]
        if l: B.append((n,'proxy',weld(*get(l),pos_only=True)))
    e,r,k=reduce(B,55000,0.); emit(src,B,r,dict(proxy=dict(pbrMetallicRoughness=dict(baseColorFactor=[.8,.8,.8,1],metallicFactor=0.,roughnessFactor=.5))),MODEL+'/exterior_proxy.glb'); print('exterior_proxy.glb',k,'tris, tolerance',round(e*1000,1),'mm')
if __name__=='__main__':
    import os,build as b,materials; build(b.scene,materials.table('liveries/microjet/'),b.MODEL)
