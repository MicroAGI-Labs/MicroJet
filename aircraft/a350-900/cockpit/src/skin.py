"""Keeps the cockpit inside the airframe: clip(scene) cuts every triangle that comes closer than GAP to the outer skin, check(cockpit.glb,exterior.glb)
measures the written files against the real exterior mesh.   Only the window frames and seals (materials FRAME, close to a pane) may go up to GLASS_GAP: that is where the glass is seated."""
import json,struct,numpy as np
from geom import Mesh,grid_normals,unit
from fuselage import F,Fx,xU,pane,radius,z_mid
from scipy.spatial import cKDTree
GAP=.060; GLASS_GAP=.012; R0,R1=.13,.16                                   # frames reach .117 m around the pane outline; blend to the full gap between R0 and R1
FRAME=('trim_frame','rubber_black'); CUT=GAP+.003; GLASS=.0065; EDGE=.07                                                   # target of the cut (margin for float32 and mesh facets), the glass face lies 6 mm below the skin line, edge length used to follow the curved cut
_s={}
def _skin():
    if not _s:
        x=np.linspace(.6,7.,900); p=np.linspace(-180,180,1201)[:-1]; X,Ph=np.meshgrid(x,p,indexing='ij'); S=Fx(X.ravel(),Ph.ravel()).reshape(900,1200,3); N=grid_normals(S,cv=True); C=np.stack([X,0*X,np.repeat(S[...,2].mean(1)[:,None],1200,1)],-1); N=N*np.sign(((S-C)*N).sum(-1,keepdims=True)); S=S.reshape(-1,3)
        dens=[]; ins=[]; import shapely; from shapely.geometry import Polygon
        U=None; near=np.full(len(S),9.)
        for sd in(1,-1):
            for i in(1,2,3):
                q=pane(i)*[1,sd]; q=np.concatenate([q+(np.roll(q,-1,0)-q)*k/8 for k in range(8)]); d,_=cKDTree(F(q[:,0],q[:,1])).query(S,distance_upper_bound=.4); near=np.minimum(near,d)
                b=Polygon(np.c_[xU((pane(i)*[1,sd])[:,0]),(pane(i)*[1,sd])[:,1]]); near[shapely.contains_xy(b,X.ravel(),Ph.ravel())]=0
        _s.update(T=cKDTree(S),S=S,N=N.reshape(-1,3),L=GLASS_GAP+(CUT-GLASS_GAP)*np.clip((near-R0)/(R1-R0),0,1),G=CUT+GLASS*(near<.02))
    return _s
def depth(P,mat=None):
    """depth below the skin (negative = outside) and the depth that is required there; points deeper than about .25 m only get a lower bound"""
    k=_skin(); P=np.asarray(P,float).reshape(-1,3); x=np.clip(P[:,0],.6,7.); zm=z_mid(x); r=radius(x,np.degrees(np.arctan2(P[:,1],P[:,2]-zm)))-np.hypot(P[:,1],P[:,2]-zm); g=r*.45; L=np.full(len(P),CUT); s=np.flatnonzero(r<.55)
    if len(s): _,i=k['T'].query(P[s],workers=4); g[s]=-((P[s]-k['S'][i])*k['N'][i]).sum(1); L[s]=k['L' if mat in FRAME else 'G'][i]
    return g,L
def _slice(T,mat):
    """linear cut of triangles (n,3,attributes) at depth == required depth"""
    g,L=depth(T[:,:,:3],mat); v=(g-L).reshape(-1,3); v[np.abs(v)<1e-6]=0; out=[T[(v>=0).all(1)]]
    for k in range(3):
        t=np.roll(T,-k,1); w=np.roll(v,-k,1)
        def x(i,j,s): r=(w[s,i]/(w[s,i]-w[s,j]))[:,None]; return t[s,i]+(t[s,j]-t[s,i])*r
        s=(w[:,0]>=0)&(w[:,1]<0)&(w[:,2]<0); out.append(np.stack([t[s,0],x(0,1,s),x(0,2,s)],1))
        s=(w[:,0]<0)&(w[:,1]>=0)&(w[:,2]>=0); p,q=x(1,0,s),x(2,0,s); out+=[np.stack([p,t[s,1],t[s,2]],1),np.stack([p,t[s,2],q],1)]
    T=np.concatenate(out); return T[np.linalg.norm(np.cross(T[:,1,:3]-T[:,0,:3],T[:,2,:3]-T[:,0,:3]),axis=1)>1e-9]
def _cut(m,fx,mat):
    g,L=depth(m.P,mat); bad=(g<L)[m.F].any(1)
    if not bad.any(): return m,fx,0
    A=np.hstack([m.P,m.N,m.UV,fx]); T=A[m.F[bad]]; keep=m.F[~bad]; done=[]
    while len(T):                                                            # 1 -> 4 subdivision of the triangles across the limit, until the edges can follow the curved cut
        g,L=depth(T[:,:,:3],mat); g=g.reshape(-1,3); v=g-L.reshape(-1,3); e=np.linalg.norm(T[:,[1,2,0],:3]-T[:,:,:3],axis=2).max(1); ok=(v>=0).all(1); drop=g.max(1)+.6*e<GLASS_GAP; fine=~ok&~drop&(e<=EDGE); done+=[T[ok],_slice(T[fine],mat)]
        t=T[~ok&~drop&~fine]; ab,bc,ca=(t[:,0]+t[:,1])/2,(t[:,1]+t[:,2])/2,(t[:,2]+t[:,0])/2; T=np.concatenate([np.stack([t[:,0],ab,ca],1),np.stack([ab,t[:,1],bc],1),np.stack([ca,bc,t[:,2]],1),np.stack([ab,bc,ca],1)])
    T=np.concatenate(done)
    for _ in range(5): T=_slice(T,mat)
    g,L=depth(T[:,:,:3],mat); T=T[((g-L).reshape(-1,3)>-4e-4).all(1)]
    u,ix=np.unique(keep,return_inverse=True); n=len(u); V,inv=np.unique(np.round(T.reshape(-1,A.shape[1]),7),axis=0,return_inverse=True); B=np.vstack([A[u],V]); return Mesh(B[:,:3],unit(B[:,3:6]),np.vstack([ix.reshape(-1,3),inv.reshape(-1,3)+n]),B[:,6:8]),B[:,8:],int(bad.sum())
def audit(sc):
    r=[]
    for n,d in sc.nodes.items():
        for mat,l in d.items():
            P=np.vstack([m.P[np.unique(m.F)] for m,_ in l if len(m.F)] or [np.zeros((0,3))])
            if len(P): g,L=depth(P,mat); i=(g-L).argmin(); r.append((g[i]-L[i],g[i],n,mat,P[i].round(2),int((g<L-1e-4).sum())))
    return sorted(r,key=lambda x: x[0])
def clip(sc,verbose=False):
    a=audit(sc); w=a[0]
    if verbose: print('\n'.join('  %+.3f depth %.3f %s/%s at %s, %d verts'%x for x in a if x[0]<-1e-4))
    k=0
    for d in sc.nodes.values():
        for mat in d:
            o=[]
            for m,fx in d[mat]:
                if not len(m.F): o.append((m,fx)); continue
                m2,fx2,c=_cut(m,np.asarray(fx,float),mat); k+=c; o.append((m2,fx2))
            d[mat]=o
    b=audit(sc)[0]; print('skin clip: %d triangles cut; closest point relative to the limit %+.3f m (%s/%s at %s) -> %+.4f m (%s/%s)'%(k,w[0],w[2],w[3],w[4],b[0],b[2],b[3])); return a
# ---------------------------------------------------------------- measurement on the written files
def _glb(path):
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); d=b[28+n:]; ty={5126:np.float32,5125:np.uint32,5123:np.uint16}
    def acc(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; w=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]; return np.frombuffer(d,ty[a['componentType']],a['count']*w,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
    for nd in j['nodes']:
        for p in j['meshes'][nd['mesh']]['primitives'] if 'mesh' in nd else []: yield nd.get('name',''),j['materials'][p['material']]['name'],acc(p['attributes']['POSITION']).astype(float),acc(p['indices']).reshape(-1,3).astype(np.int64)
def _split(T,e0):
    while True:
        e=np.linalg.norm(T[:,[1,2,0]]-T,axis=2).max(1); b=e>e0
        if not b.any(): return T
        t=T[b]; ab,bc,ca=(t[:,0]+t[:,1])/2,(t[:,1]+t[:,2])/2,(t[:,2]+t[:,0])/2; T=np.concatenate([T[~b],np.stack([t[:,0],ab,ca],1),np.stack([ab,t[:,1],bc],1),np.stack([ca,bc,t[:,2]],1),np.stack([ab,bc,ca],1)])
def _dist(P,T):
    """distance of points (n,3) to the nearest of their candidate triangles (n,k,3,3)"""
    a,b,c=T[:,:,0],T[:,:,1],T[:,:,2]; p=P[:,None]; n=np.cross(b-a,c-a); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-30; h=((p-a)*n).sum(-1); q=p-h[...,None]*n; ins=np.ones(h.shape,bool); d2=np.full(h.shape,np.inf)
    for u,v in((a,b),(b,c),(c,a)):
        ins&=(np.cross(v-u,q-u)*n).sum(-1)>=0; w=v-u; t=np.clip(((p-u)*w).sum(-1)/((w*w).sum(-1)+1e-30),0,1); d2=np.minimum(d2,((p-u-w*t[...,None])**2).sum(-1))
    d=np.where(ins,np.abs(h),np.sqrt(d2)); return d.min(1)
def check(cockpit,exterior,strict=True):
    """worst penetration of cockpit.glb against the outer skin triangles of exterior.glb"""
    S=[];off=0
    for nd,mt,P,I in _glb(exterior):
        if nd not in('Fuselage','CockpitGlass'): continue
        I=I[(P[I][:,:,0]<6.6).all(1)&(P[I][:,:,0]>.4).any(1)]
        if not len(I): continue
        T=P[I]; g,_=depth(T); k=(np.abs(g.reshape(-1,3))<.0075).all(1); T=T[k]           # paint, frame faces and the outer glass faces (6 mm deep), no reveals or linings
        if mt=='paint_fuselage' and len(T): off=np.percentile(np.abs(depth(T)[0]),99)
        S.append(T)
    S=_split(np.concatenate(S),.09); T=cKDTree(S.mean(1)); R=[]
    for nd,mt,P,I in _glb(cockpit):
        Q=P[np.unique(I)]; t=P[I]; big=np.linalg.norm(t[:,[1,2,0]]-t,axis=2).max(1)>.05; t=t[big]; Q=np.concatenate([Q,t.mean(1),(t[:,0]+t[:,1])/2,(t[:,1]+t[:,2])/2,(t[:,2]+t[:,0])/2]); g,_=depth(Q); s=g<.16
        if s.any(): Q=Q[s]; d=np.where(g[s]<0,-1,1)*np.concatenate([_dist(q,S[T.query(q,24,workers=4)[1]]) for q in np.array_split(Q,1+len(Q)//20000)]); R+=[(d,Q,nd+'/'+mt)]
    out=[]
    for name,sel,lim in(('all but the window frames',lambda n: n.split('/')[1] not in FRAME,GAP),('window frames and seals',lambda n: n.split('/')[1] in FRAME,GLASS_GAP-.002)):
        w=min(((d.min(),n,Q[d.argmin()].round(2).tolist()) for d,Q,n in R if sel(n)),default=(9,'-',[])); out.append((w[0],lim)); print('skin check, %s: closest cockpit point %.4f m inside the exterior.glb skin (limit %.3f) at %s %s%s'%(name,w[0],lim,w[1],w[2],'' if w[0]>=lim else '   <-- VIOLATION'))
    print('skin check: worst penetration through the skin %s, analytic skin vs mesh %.1f mm (p99), %d skin triangles'%('none' if min(o[0] for o in out)>0 else '%.4f m'%-min(o[0] for o in out),off*1e3,len(S)))
    if strict: assert all(a>=b for a,b in out),'cockpit too close to the outer skin'
    return out
