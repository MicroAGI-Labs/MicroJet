# what is seen at a picture point: hit.py <type> ex ey ez tx ty tz fov  px,py ...   (picture 1920x1080)
import os,sys
t=sys.argv[1]; os.environ['AC_TYPE']=t if not t.startswith('a350') else 'a330-300'; H='aircraft/common/airbus/model'; os.chdir(H); sys.path[:0]=['.','../../../a350-900/model/src']
import numpy as np, preview, json
e=np.array(list(map(float,sys.argv[2:5]))); q=np.array(list(map(float,sys.argv[5:8]))); fov=np.radians(float(sys.argv[8]))
d=q-e; d/=np.linalg.norm(d); fwd=d; right=np.cross(fwd,[0,0,1.]); right/=np.linalg.norm(right); 
# model axes: x aft, y right, z up is left-handed for a viewer: check with both signs
up=np.cross(right,fwd); up*=np.sign(up[2])
js=json.load(open(f'../../../{t}/model/exterior.json')); props=dict((a.split('=')[0],float(a.split('=')[1])) for a in sys.argv[9:] if '=' in a)
for l in ('nose','left','right','centre','body-left','body-right'): props.setdefault(f'gear/{l}/pos',1.)
A,vis=preview.anim_mats(js.get('animations',[]),props); g=preview.GLB(f'../../../{t}/model/exterior.glb'); mats=[m.get('name','') for m in g.j['materials']]; N=g.j['nodes']; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}
def world(i): M=A.get(N[i].get('name',''),np.eye(4)); p=par.get(i); return world(p)@M if p is not None else M
T=[]
for i,n in enumerate(N):
    if 'mesh' not in n: continue
    M=world(i)
    for p in g.j['meshes'][n['mesh']]['primitives']:
        P=np.array(g.acc(p['attributes']['POSITION']),float)@M[:3,:3].T+M[:3,3]; F=np.array(g.acc(p['indices'])).reshape(-1,3); T.append((n['name'],mats[p['material']],P[F[:,0]],P[F[:,1]],P[F[:,2]]))
for a in sys.argv[9:]:
    if '=' in a: continue
    px,py=map(float,a.split(',')); k=np.tan(fov/2)
    for sgn in (1,):
        r=fwd+right*sgn*(px-960)/540*k*1.+up*(540-py)/540*k; r/=np.linalg.norm(r); H_=[]
        for nm,mt,a0,b0,c0 in T:
            e1,e2=b0-a0,c0-a0; pv=np.cross(r,e2); det=(e1*pv).sum(1); ok=np.abs(det)>1e-12; inv=np.where(ok,1/np.where(ok,det,1),0); tv=e-a0; u=(tv*pv).sum(1)*inv; qv=np.cross(tv,e1); v=(qv*r).sum(1)*inv; tt=(e2*qv).sum(1)*inv; h=ok&(u>=0)&(v>=0)&(u+v<=1)&(tt>.05)
            for j in np.nonzero(h)[0]: H_.append((float(tt[j]),nm,mt,np.round(e+r*tt[j],2).tolist()))
        print(a,sgn,sorted(H_)[:4])
