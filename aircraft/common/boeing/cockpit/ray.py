"""What a pixel of a view shows (node, material, distance, place, normal of the first four surfaces).   ray.py "view name|px,py px,py ...|WxH" ...   or  "eye x y z|px,py ...|WxH|at x y z|fov"
Finds the part behind a hole, a dark spot or something that pokes through in a picture of view.py or of the program."""
import sys,os; CK=os.path.dirname(os.path.abspath(__file__)); A=sys.argv[1:]; sys.argv=sys.argv[:1]; sys.path.insert(0,CK)
import view as V,numpy as np
md=V.md; N=md.g.j['nodes']; from preview import anim_mats
AM,vis=anim_mats(md.js['animations'],V.DEF)
def world(i):
    n=N[i].get('name',''); M=AM.get(n,np.eye(4)); v=vis.get(n,True)
    if i in md.par: Q,w=world(md.par[i]); return Q@M,v and w
    return M,v
T=[];L=[]
for i,m,p,n,u,ix in md.prims:
    M,v=world(i)
    if v: q=p@M[:3,:3].T+M[:3,3]; T.append(q[ix.reshape(-1,3)]); L+=[(N[i].get('name'),md.g.j['materials'][m]['name'])]*(len(ix)//3)
T=np.concatenate(T).astype(float); a,b,c=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0]
def hit(e,d,name):
    d=d/np.linalg.norm(d); h=np.cross(d,c); det=(b*h).sum(1); det[abs(det)<1e-14]=np.nan; k=e-a; U=(k*h).sum(1)/det; Q=np.cross(k,b); Vv=(Q@d)/det; D=(c*Q).sum(1)/det; ok=np.where((U>=0)&(Vv>=0)&(U+Vv<=1)&(D>1e-3))[0]; ok=ok[np.argsort(D[ok])][:4]
    print(name); [print('   ',L[o],'%.4f'%D[o],np.round(e+d*D[o],4),'tri',np.round(T[o],3).tolist() if os.environ.get('TRI') else '','n',np.round(np.cross(b[o],c[o])/(np.linalg.norm(np.cross(b[o],c[o]))+1e-20),2)) for o in ok]
for s in A:
    q=s.split('|'); W,H=map(int,q[2].split('x')); fl=lambda t: np.array([float(k) for k in t.split()])
    if q[0].lower() in V.V: v=V.V[q[0].lower()]; y,p=np.radians(v['yaw']),np.radians(v['pitch']); e=np.array(v['eye'],float); f=np.array([-np.cos(p)*np.cos(y),np.cos(p)*np.sin(y),np.sin(p)]); fov=v['fov']
    else: e,at=fl(q[0]),fl(q[3]); fov=float(q[4]); f=(at-e)/np.linalg.norm(at-e)                    # "eye|px,py ..|WxH|at|fov"
    r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); t=np.tan(np.radians(fov)/2)
    for w in q[1].split(): X,Y=map(float,w.split(',')); hit(e,f+r*((X/W*2-1)*t*W/H)+u*((1-Y/H*2)*t),q[0]+' '+w)
