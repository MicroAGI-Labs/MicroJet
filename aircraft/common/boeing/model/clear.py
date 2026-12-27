"""Room for the folding gear: frames, pipes and boxes in the wheel bays that stand in the way of legs and wheels are made lower (frames under the ceiling) or left out.  Walls, ceilings and bearing blocks stay as they are.  Called by build.py after all parts are there."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from geom import Mesh, join
import kit, ty
FIT=('primer_bay','gear_dark','cable','steel'); KEEP=[]; GAP=.006
def keep(m):
    """bearing block: may touch the part that turns in it"""
    KEEP.append(m.P.mean(0)); return m
def _parts(m):
    """pieces of a mesh that hang together -> mesh, closed?, numbers of its points"""
    _,i=np.unique(np.round(m.P,5),axis=0,return_inverse=True); i=i.ravel(); F=i[m.F]; n=i.max()+1; e=np.r_[F[:,:2],F[:,1:],F[:,::2]]; _,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False); lf=l[F[:,0]]
    for k in np.unique(lf):
        f=m.F[lf==k]; q=np.sort(np.r_[i[f][:,:2],i[f][:,1:],i[f][:,::2]],1); q=q[q[:,0]!=q[:,1]]; _,c=np.unique(q,axis=0,return_counts=True); u,v=np.unique(f,return_inverse=True); yield Mesh(m.P[u],m.N[u],v.reshape(-1,3),m.UV[u]),(c==1).mean()<.02,u
def _tilts():
    o={}
    for q,s in (('main',('gear/right/','gear/left/')),('body',('gear/body-right/','gear/body-left/'))):
        if q in ty.GEAR: o.update({p:ty.GEAR[q].get('flight_tilt',0.) for p in s})
    return o
def swept(sc,A):
    """points of all legs and wheels over the whole travel"""
    am=kit.a350('preview').anim_mats; gear=[n for n in sc.order if n.startswith(('Main','Nose','Body')) and 'Door' not in n]; T=_tilts(); out=[]
    raw={n:np.concatenate([np.r_[m.P,m.P[m.F].mean(1)] for l in sc.nodes[n].values() for m,_ in l]) for n in gear}
    thin=lambda P,h: P[np.unique(np.round(P/h).astype(np.int64),axis=0,return_index=True)[1]]; raw={n:thin(P,.010) for n,P in raw.items()}
    for k in (0.,.05,.10,.15,.2,.25,.3,.4,.5,.6,.7,.8,.9,1.):
        G={}; [G.update({p+'pos':k,p+'door':1. if 0<k<1 else 0.}) for p in ('gear/right/','gear/left/','gear/nose/','gear/body-right/','gear/body-left/')]; [G.update({p+'bogie-pitch-deg':t*k}) for p,t in T.items()]; M,_=am(A,G)
        def world(n): m=M.get(n,np.eye(4)); p=sc.parent.get(n); return world(p)@m if p and p in sc.nodes else m
        for n in gear: m=world(n); P=raw[n]@m[:3,:3].T+m[:3,3]; out.append(P)
    return np.concatenate(out)
def carve(sc,A,say=True):
    P=swept(sc,A); P=P[np.argsort(P[:,0])]; piv=[np.array(a['pivot'],float) for a in A if a['type']=='rotate' and a['node'].startswith(('Main','Nose','Body')) and 'Door' not in a['node'] and (sc.parent.get(a['node']) or 'Fuselage').startswith(('Fuselage','Wing'))]; log=dict(lower=0,out=0,kept=0)
    for n in ('Fuselage','WingR','WingL'):
        for mat in FIT:
            new=[]
            for m,fx in sc.nodes.get(n,{}).get(mat,[]):
                hit=False; ps=[]; fs=[]
                for q,closed,u in _parts(m):
                    lo,hi=q.P.min(0),q.P.max(0); d=hi-lo; c=.5*(lo+hi)
                    if not (closed or mat in ('cable','steel')) or d.max()>8: ps.append(q); fs.append(fx[u]); continue
                    i,j=np.searchsorted(P[:,0],[lo[0]+.004,hi[0]-.004]); w=P[i:j]; w=w[((w[:,1:]>lo[1:]+.004)&(w[:,1:]<hi[1:]-.004)).all(1)]
                    if not len(w): ps.append(q); fs.append(fx[u]); continue
                    if (any(np.linalg.norm(np.abs(c)-np.abs(k))<.03 for k in KEEP) or (d.max()<.5 and any(np.linalg.norm(c-k)<.32 for k in piv))): ps.append(q); fs.append(fx[u]); log['kept']+=1; continue
                    hit=True; z=w[:,2].max()+GAP
                    if mat=='primer_bay' and d[2]<.12 and hi[2]-z>.018: q=q.copy(); q.P[:,2]=hi[2]-(hi[2]-q.P[:,2])*(hi[2]-z)/d[2]; ps.append(q); fs.append(fx[u]); log['lower']+=1
                    else: log['out']+=1
                new.append((join(ps),np.concatenate(fs)) if hit and ps else (m,fx) if not hit else (join([]),None))
            new=[(m,fx) for m,fx in new if len(m.F)]
            if new: sc.nodes[n][mat]=new
            else: sc.nodes.get(n,{}).pop(mat,None)
    if say: print('room for the gear:',log)
    return sc
