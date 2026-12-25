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
T=[]; NN=[]
for i,n in enumerate(N):
    if 'mesh' not in n: continue
    M=world(i)
    for p in g.j['meshes'][n['mesh']]['primitives']:
        P=np.array(g.acc(p['attributes']['POSITION']),float)@M[:3,:3].T+M[:3,3]; F=np.array(g.acc(p['indices'])).reshape(-1,3); Q=np.array(g.acc(p['attributes']['NORMAL']),float)@M[:3,:3].T; T.append((n['name'],mats[p['material']],P[F[:,0]],P[F[:,1]],P[F[:,2]])); NN.append((Q[F[:,0]],Q[F[:,1]],Q[F[:,2]]))
import math
Y=int(os.environ.get('DOY','172')); utc=9.5; lat,lon=47.45,8.55; hd=float(os.environ.get('HDG','275'))
g=2*math.pi/365*(Y-1+(utc-12)/24); eq=229.18*(.000075+.001868*math.cos(g)-.032077*math.sin(g)-.014615*math.cos(2*g)-.040849*math.sin(2*g)); de=.006918-.399912*math.cos(g)+.070257*math.sin(g)-.006758*math.cos(2*g)+.000907*math.sin(2*g)
ha=math.radians((utc*60+eq+4*lon)/4-180); la=math.radians(lat); el=math.asin(math.sin(la)*math.sin(de)+math.cos(la)*math.cos(de)*math.cos(ha)); az=math.degrees(math.atan2(math.sin(ha),math.cos(ha)*math.sin(la)-math.tan(de)*math.cos(la)))+180
print('sun azimuth %.1f elevation %.1f'%(az,math.degrees(el))); r=math.radians(az-hd); S=np.array([-math.cos(el)*math.cos(r),math.cos(el)*math.sin(r),math.sin(el)])
def cast(o,r,tmin,cull=False):
    H_=[]
    for nm,mt,a0,b0,c0 in T:
        if mt in('decals','glass'): continue
        e1,e2=b0-a0,c0-a0; pv=np.cross(r,e2); det=(e1*pv).sum(1); ok=np.abs(det)>1e-12; inv=np.where(ok,1/np.where(ok,det,1),0); tv=o-a0; u=(tv*pv).sum(1)*inv; qv=np.cross(tv,e1); v=(qv*r).sum(1)*inv; tt=(e2*qv).sum(1)*inv; h=ok&(u>=0)&(v>=0)&(u+v<=1)&(tt>tmin)
        for j in np.nonzero(h)[0]:
            n=np.cross(e1[j],e2[j]); n/=np.linalg.norm(n); H_.append((round(float(tt[j]),3),nm,mt,'front' if det[j]>0 else 'back',np.round(n,3).tolist(),round(float(n@S),3)))
    return sorted(H_,key=lambda x:x[0])

k=np.tan(fov/2); Y=float(sys.argv[9]); last=None
fi=[i for i,x in enumerate(T) if x[0]=='Fuselage' and x[1]=='paint_fuselage']
for px in range(int(sys.argv[10]),int(sys.argv[11]),int(sys.argv[12])):
    r=fwd+right*(px-960)/540*k+up*(540-Y)/540*k; r/=np.linalg.norm(r); best=None
    for i in fi:
        a0,b0,c0=T[i][2:]; e1,e2=b0-a0,c0-a0; pv=np.cross(r,e2); det=(e1*pv).sum(1); ok=np.abs(det)>1e-12; inv=np.where(ok,1/np.where(ok,det,1),0); tv=e-a0; u=(tv*pv).sum(1)*inv; qv=np.cross(tv,e1); v=(qv*r).sum(1)*inv; tt=(e2*qv).sum(1)*inv; h=np.nonzero(ok&(u>=0)&(v>=0)&(u+v<=1)&(tt>.05))[0]
        for j in h:
            if best is None or tt[j]<best[0]: best=(tt[j],i,j,u[j],v[j])
    t_,i,j,u,v=best; n=NN[i][0][j]*(1-u-v)+NN[i][1][j]*u+NN[i][2][j]*v; n/=np.linalg.norm(n); f=np.cross(T[i][3][j]-T[i][2][j],T[i][4][j]-T[i][2][j]); f/=np.linalg.norm(f)
    c=np.array([T[i][q][j] for q in (2,3,4)]); print(px,'at x %.2f z %.2f'%tuple((e+r*t_)[[0,2]]),'smooth %.3f facet %.3f'%(n@S,f@S),'part',i,'' if j==last else 'triangle x %s z %s N.s %s'%(c[:,0].round(2).tolist(),c[:,2].round(2).tolist(),[round(float(NN[i][q][j]@S),2) for q in range(3)])); last=j
