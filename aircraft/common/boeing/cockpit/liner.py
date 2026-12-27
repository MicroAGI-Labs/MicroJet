"""One smooth surface for window frames, posts and the lining around them.  Every window has a reveal (from the glass inwards, rounded over at its crest); between the crests and the edge of the window lining lies one mesh whose inner points
follow from the least bending (thin plate): posts, corners and the joints with the ceiling come out rounded and nothing overlaps.  Where two windows stand close together their reveals are made slimmer so that a rounded post remains between them."""
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.spatial import Delaunay,cKDTree
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon,Point,LineString
from shapely import contains_xy,distance as sdist,points as spoints
from ck import Mesh,fd_normal
#      depth below the skin, distance outwards from the edge of the pane: wide frame, slim frame
WIDE=[(.0262,-.006),(.034,-.011),(.040,-.012),(.062,-.011),(.080,-.0080),(.092,-.0035),(.101,.0025),(.1072,.0092)]
SLIM=[(.0262,-.006),(.033,-.011),(.038,-.012),(.066,-.0117),(.077,-.0102),(.085,-.0074),(.0915,-.0040),(.0965,.0002)]         # (the black lining of the outside model lies .088 below the skin: no crest may stay above it)
unit=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
class Liner:
    def __init__(s,F,panes,belt,LIN,h=.016,cut=(),lines=(),us=(0.,1.),dep=(WIDE,SLIM),nose=.026,vmax=130.,nring=150,cat=None):
        """F(U,phi) skin; panes = outlines (U,phi) of the right-hand windows; belt = polygon (U,phi) of the window lining, both sides; LIN(U,phi) = lining around it; cut = polygons without lining; lines = curves (U,phi) that the edges of the mesh follow (borders between two colours); nose = smallest width that is left on a post"""
        s.F=F; uu=np.linspace(*us,160); vv=np.linspace(-vmax,vmax,261); G=F(np.repeat(uu,len(vv)),np.tile(vv,len(uu))).reshape(len(uu),len(vv),3); ds=np.linalg.norm(np.diff(G,axis=1),axis=2); A=np.c_[np.zeros(len(uu)),np.cumsum(ds,1)]; A-=A[:,[130]]; su=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,130+45],axis=0),axis=1))]
        s.map=(uu,vv,A,su)
        # ---- rings of the windows
        R=[]
        for q in panes:
            for sd in(1,-1):
                e=np.linalg.norm(np.diff(F(*np.r_[q,q[:1]].T),axis=0),axis=1); t=np.r_[0,np.cumsum(e)]; n=nring; tt=np.linspace(0,t[-1],n,endpoint=False); qq=np.stack([np.interp(tt,t,np.r_[q,q[:1]][:,k]) for k in(0,1)],1); P=F(qq[:,0],qq[:,1]); N=fd_normal(F,qq[:,0],qq[:,1]); N=unit(gaussian_filter1d(N,2.,axis=0,mode='wrap')); T=np.roll(P,-1,0)-np.roll(P,1,0); W=unit(np.cross(T,N)); c=P.mean(0); W=W if ((P-c)*W).sum()>0 else -W; W=unit(gaussian_filter1d(W,1.2,axis=0,mode='wrap'))
                m=np.array([1.,sd,1.]); R.append(dict(q=qq*[1,sd],P=P*m,N=N*m,W=W*m,sd=sd))
        wide,slim=(np.array(d) for d in dep); at=lambda r,pr: r['P'][:,None]-r['N'][:,None]*pr[None,:,:1]+r['W'][:,None]*pr[None,:,1:]
        for i,r in enumerate(R):
            g=[]
            for pr in(wide,slim):
                me=at(r,pr)[:,-1]; ot=np.concatenate([at(o,pr)[:,-1] for k,o in enumerate(R) if k!=i]); wo=np.concatenate([o['W'] for k,o in enumerate(R) if k!=i]); opp=(r['W']@wo.T)<-.25; near=((ot[None]-me[:,None])**2).sum(2); d=((ot[None]-me[:,None])*r['W'][:,None]).sum(2); lat=np.sqrt(np.maximum(near-d*d,0)); d=np.where((lat<.03)&(near<.0225)&opp,d,9.); g.append(d.min(1))
            t=np.clip((nose-g[0])/np.maximum(g[1]-g[0],1e-3),0,1); t=np.where(g[0]>nose,0,np.where(g[1]<nose,1,t)); t=gaussian_filter1d(np.maximum.reduce([np.roll(t,k) for k in range(-3,4)]),3.,mode='wrap'); r['t']=t; r['gap']=g; pr=wide[None]*(1-t[:,None,None])+slim[None]*t[:,None,None]; r['G']=r['P'][:,None]-r['N'][:,None]*pr[...,:1]+r['W'][:,None]*pr[...,1:]
            # place of the crest on the skin
            e_=1e-4; u,v=r['q'].T; Fu=(F(u+e_,v)-F(u-e_,v))/(2*e_); Fv=(F(u,v+.01)-F(u,v-.01))/.02; J=np.stack([Fu,Fv],2); w=r['W']*pr[:,-1,1:]; r['qc']=r['q']+np.stack([np.linalg.lstsq(J[k],w[k],rcond=None)[0] for k in range(len(u))]); r['x']=s.to(r['qc'])
        # ---- flat mesh
        b=Polygon(s.to(_dens(belt))).buffer(0); rings=[Polygon(r['x']).buffer(0) for r in R]
        full=b; cp=[Polygon(s.to(_dens(c))).buffer(0) for c in cut]
        for c in cp: b=b.difference(c)
        b=max(b.geoms,key=lambda g:g.area) if hasattr(b,'geoms') else b; big=full.buffer(2.4*h)
        for c in cp: big=big.difference(c)
        smp=_walk; B=np.concatenate([smp(l,h) for l in(b.exterior,*b.interiors)]); pb=spoints(B); B=B[np.logical_and.reduce([~contains_xy(p,B[:,0],B[:,1])&(sdist(pb,p)>.45*h) for p in rings])]; LN=[LineString(s.to(_dline(l))) for l in lines]; K=np.concatenate([smp(l,h*.8) for l in LN]+[np.zeros((0,2))]); pk=spoints(K); k_=contains_xy(b,K[:,0],K[:,1])&(sdist(pk,b.boundary)>.3*h); [np.logical_and(k_,sdist(pk,p)>.5*h,out=k_) for p in rings]; K=K[k_]
        x0,y0,x1,y1=big.bounds; hy=h*.8660254; g=[]
        for j in range(0,int(max(y1,-y0)/hy)+2): xs=np.arange(x0,x1,h)+(h/2 if j%2 else 0); g+=[np.c_[xs,np.full(len(xs),k*j*hy)] for k in((1,-1) if j else (1,))]
        g=np.concatenate(g); pt=spoints(g); ok=contains_xy(big,g[:,0],g[:,1])&(sdist(pt,b.boundary)>.62*h); [np.logical_and(ok,sdist(pt,p)>.55*h,out=ok) for p in rings]; [np.logical_and(ok,sdist(pt,l)>.6*h,out=ok) for l in LN]; g=np.r_[K,g[ok]]; inside=contains_xy(b,g[:,0],g[:,1]); no=len(B); hold=np.ones(no,bool)                      # every edge lies on LIN: a free edge would shrink back to the windows
        X=np.concatenate([r['x'] for r in R]+[B,g]); nr=sum(len(r['x']) for r in R); T=Delaunay(X).simplices; c=X[T].mean(1); k=contains_xy(big,c[:,0],c[:,1])
        for p in rings: k&=~contains_xy(p,c[:,0],c[:,1])
        T=T[k]; e1,e2=X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]; a=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; T=T[np.abs(a)>1e-9]; a=a[np.abs(a)>1e-9]; T[a<0]=T[a<0][:,::-1]; use=contains_xy(b,*X[T].mean(1).T)
        Q=s.back(X); V=LIN(Q[:,0],Q[:,1]); o=0
        for r in R: r['o']=o; V[o:o+len(r['x'])]=r['G'][:,-1]; o+=len(r['x'])
        fixed=np.zeros(len(X),bool); fixed[:nr]=True; fixed[nr:nr+no]=hold; fixed[nr+no:]=~inside
        # ---- two more rows of each reveal take part, so that the surface leaves the crest in its direction
        m_=R[0]['G'].shape[1]; VV=[V]; TT=[T]; X3=[np.c_[X,np.zeros(len(X))]]; o=len(V)
        for r in R:
            n=len(r['x']); r['r']=[r['o']+np.arange(n)]
            for k in(2,3): VV.append(r['G'][:,-k]); r['r'].append(o+np.arange(n)); o+=n
            for lo,up in((r['r'][1],r['r'][0]),(r['r'][2],r['r'][1])): i=np.arange(n); j=(i+1)%n; TT.append(np.r_[np.c_[lo[i],lo[j],up[j]],np.c_[lo[i],up[j],up[i]]])
        V=np.concatenate(VV); TA=np.concatenate(TT); fx=np.r_[fixed,np.ones(len(V)-len(fixed),bool)]; W0=np.concatenate([X3[0]]+[np.zeros((0,3))])
        # weights: first from the flat mesh, then from the shape found
        lone=np.ones(len(V),bool); lone[TA]=False; fx|=lone; flat=V.copy(); flat[:len(X)]=X3[0]
        for r in R:
            cx=X[r['r'][0]]; d=cx-cx.mean(0); nn=unit(np.c_[np.roll(cx,-1,0)-np.roll(cx,1,0)][:,::-1]*[1,-1]); nn=nn if (nn*d).sum()>0 else -nn
            for q_,k in((1,2),(2,3)): flat[r['r'][q_]]=np.c_[cx-nn*np.linalg.norm(r['G'][:,-1]-r['G'][:,-k],axis=1)[:,None],np.zeros(len(cx))]
        for it in range(3):
            Y=flat if it==0 else V; L,M=_cot(Y,TA); A=(L.T@sp.diags(1/M)@L).tocsr(); f=np.where(~fx)[0]; c_=np.where(fx)[0]; B_=A[f][:,f]; V[f]=spsolve((B_+sp.identity(len(f))*(1e-9*abs(B_).max())).tocsc(),-(A[f][:,c_]@V[c_]))
        # ---- one mesh: reveals and liner
        P_=[V[:len(X)]]; F_=[T[use]]; o=len(X)
        for r in R:
            n=len(r['x']); rows=[]
            for k in range(m_-1): P_.append(r['G'][:,k]); rows.append(o+np.arange(n)); o+=n
            rows.append(r['o']+np.arange(n)); i=np.arange(n); j=(i+1)%n; ff=np.concatenate([np.r_[np.c_[a[i],a[j],b_[j]],np.c_[a[i],b_[j],b_[i]]] for a,b_ in zip(rows,rows[1:])]); r['ff']=ff; F_.append(ff)
        P_=np.concatenate(P_); t0=F_[0]; Q3=s.back(X[t0].mean(1)); n_in=-fd_normal(F,Q3[:,0],Q3[:,1]); fn=np.cross(P_[t0[:,1]]-P_[t0[:,0]],P_[t0[:,2]]-P_[t0[:,0]])
        if (fn*n_in).sum()<0: F_[0]=t0[:,::-1]
        for i,r in enumerate(R):
            ff=r['ff']; n=len(r['x']); q_=ff[-2*n:]; fn=np.cross(P_[q_[:,1]]-P_[q_[:,0]],P_[q_[:,2]]-P_[q_[:,0]]); F_[i+1]=ff if (fn*np.r_[-r['N'],-r['N']]).sum()>0 else ff[:,::-1]
        s.X,s.T,s.V=X,T[use],V[:len(X)]; s.nf=len(F_[0]); s.cen=s.back(X[T[use]].mean(1)); F_=np.concatenate(F_); used=np.unique(F_); mp=-np.ones(len(P_),int); mp[used]=np.arange(len(used)); P_=P_[used]; F_=mp[F_]; fn=np.cross(P_[F_[:,1]]-P_[F_[:,0]],P_[F_[:,2]]-P_[F_[:,0]]); Nn=np.zeros_like(P_); [np.add.at(Nn,F_[:,k],fn) for k in range(3)]; s.mesh=Mesh(P_,unit(Nn),F_,None); s.R=R; s.belt=b
        s.t=[r['t'] for r in R]; s.gap=[float(np.minimum(*r['gap']).min()) for r in R]
        s.tri=P_[F_]; s.tree=cKDTree(s.tri.mean(1)); s.reach=np.linalg.norm(s.tri-s.tri.mean(1)[:,None],axis=2).max()
    def part(s,poly=None,invert=False):
        """the faces of the liner inside the polygon (U,phi); the window frames belong to it, invert = the rest"""
        k=np.ones(len(s.mesh.F),bool); k[:s.nf]=contains_xy(poly,s.cen[:,0],s.cen[:,1]) if poly is not None else True; k=~k if invert else k; m=s.mesh; u=np.unique(m.F[k]); mp=-np.ones(len(m.P),int); mp[u]=np.arange(len(u)); return Mesh(m.P[u],m.N[u],mp[m.F[k]],None)
    def to(s,q):
        uu,vv,A,su=s.map; q=np.asarray(q,float); k=np.clip((q[:,0]-uu[0])/(uu[1]-uu[0]),0,len(uu)-1.001); i=k.astype(int); f=k-i; a=(q[:,1]-vv[0])/(vv[1]-vv[0]); a=np.clip(a,0,len(vv)-1.001); j=a.astype(int); g=a-j; y=(A[i,j]*(1-f)+A[i+1,j]*f)*(1-g)+(A[i,j+1]*(1-f)+A[i+1,j+1]*f)*g; return np.c_[np.interp(q[:,0],uu,su),y]
    def back(s,p):
        uu,vv,A,su=s.map; p=np.asarray(p,float); U=np.interp(p[:,0],su,uu); k=np.clip((U-uu[0])/(uu[1]-uu[0]),0,len(uu)-1.001); i=k.astype(int); f=(k-i)[:,None]; row=A[i]*(1-f)+A[i+1]*f; return np.c_[U,[np.interp(y,r,vv) for y,r in zip(p[:,1],row)]]
    def along(s,q):
        """points of the surface that belong to the parameters q (U,phi), and normals towards the cabin"""
        p=s.to(q); c=s.X[s.T].mean(1); a,b,c_=(s.X[s.T[:,k]] for k in range(3)); n=np.zeros_like(s.V); fn=np.cross(s.V[s.T[:,1]]-s.V[s.T[:,0]],s.V[s.T[:,2]]-s.V[s.T[:,0]]); [np.add.at(n,s.T[:,k],fn) for k in range(3)]; n=unit(n); O,M=[],[]
        for x,near in zip(p,cKDTree(c).query(p,k=14)[1]):
            e1,e2,w=b[near]-a[near],c_[near]-a[near],x-a[near]; d=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; u=(w[:,0]*e2[:,1]-w[:,1]*e2[:,0])/d; v=(e1[:,0]*w[:,1]-e1[:,1]*w[:,0])/d; m=np.minimum.reduce([u,v,1-u-v]); k=int(np.argmax(m)); l=np.clip([1-u[k]-v[k],u[k],v[k]],0,1); l/=l.sum(); f=s.T[near[k]]; O.append(l@s.V[f]); M.append(l@n[f])
        M=unit(np.array(M)); O=np.array(O); m=s.mesh; g=np.sign((M*m.N[cKDTree(m.P).query(O)[1]]).sum()); return O,M*g
    def depth(s,P,N,far=.17):
        """depth below the skin point P (normal N) at which the surface lies, None outside of it"""
        t=s.hit(P-N*.02,-N,far-.02); return None if t is None else t+.02
    def hit(s,o,d,far=1.):
        """distance from o along the unit vector d to the first face, or None"""
        n=max(1,int(np.ceil(far/.12))); k=np.unique(np.concatenate([np.asarray(q,int) for q in s.tree.query_ball_point(o+np.outer((np.arange(n)+.5)*far/n,d),far/n/2+s.reach)]))
        if not len(k): return None
        t=s.tri[k]; e1,e2=t[:,1]-t[:,0],t[:,2]-t[:,0]; h=np.cross(d,e2); a=(e1*h).sum(1); ok=np.abs(a)>1e-13; a=np.where(ok,a,1.); w=o-t[:,0]; u=(w*h).sum(1)/a; q=np.cross(w,e1); v=(q*d).sum(1)/a; r=(e2*q).sum(1)/a; ok&=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(r>0)&(r<far); return float(r[ok].min()) if ok.any() else None
def _walk(l,d,turn=25.):
    """points about every d along a line or ring, its corners included"""
    q=np.asarray(l.coords); ring=l.is_ring; q=q[np.r_[True,np.linalg.norm(np.diff(q,axis=0),axis=1)>1e-9]]; q=q[:-1] if ring and np.allclose(q[0],q[-1]) else q; n=len(q); a=unit(q-np.roll(q,1,0)); b=unit(np.roll(q,-1,0)-q); k=np.where((a*b).sum(1)<np.cos(np.radians(turn)))[0]
    if ring: k=k if len(k) else np.array([0]); q=np.roll(q,-k[0],0); k=np.r_[k-k[0],n]; q=np.r_[q,q[:1]]
    else: k=np.unique(np.r_[0,k,n-1])
    O=[]
    for i,j in zip(k,k[1:]):
        w=q[i:j+1]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(w,axis=0),axis=1))]; m=max(1,int(round(s[-1]/d))); u=np.linspace(0,s[-1],m+1)[:-1]; O.append(np.stack([np.interp(u,s,w[:,0]),np.interp(u,s,w[:,1])],1))
    return np.concatenate(O+([] if ring else [q[-1:]]))
def _dline(q,n=10): q=np.asarray(q,float); return np.r_[np.stack([q[:-1]+(q[1:]-q[:-1])*k/n for k in range(n)],1).reshape(-1,2),q[-1:]]
def _dens(q,n=10): q=np.asarray(q.exterior.coords)[:-1] if hasattr(q,'exterior') else np.asarray(q,float); return np.concatenate([q+(np.roll(q,-1,0)-q)*k/n for k in range(n)],1).reshape(-1,2)
def _cot(Y,T):
    n=len(Y); I,J,W=[],[],[]; M=np.zeros(n); a=Y[T]; ar=.5*np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1); ar=np.maximum(ar,1e-9); [np.add.at(M,T[:,k],ar/3) for k in range(3)]
    for k in range(3): i,j,o=T[:,k],T[:,(k+1)%3],T[:,(k+2)%3]; w=((Y[i]-Y[o])*(Y[j]-Y[o])).sum(1)/(4*ar); w=np.clip(w,.02,2.); I+=[i,j]; J+=[j,i]; W+=[w,w]
    A=sp.csr_matrix((np.concatenate(W),(np.concatenate(I),np.concatenate(J))),(n,n)); return sp.diags(np.asarray(A.sum(1)).ravel())-A,np.maximum(M,.35*np.median(M[M>1e-8]))
