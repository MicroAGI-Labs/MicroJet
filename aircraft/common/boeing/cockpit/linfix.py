"""linfix.py <in.glb> <out.glb> <metres> : moves the side surface of the node CockpitLining outwards (against its normals) by that much; rear wall and floor stay
DONE on 27 December for all seven types (88 -> 55 mm, fuselage.py makes it so now): do not run it again on a file of the project, it would move the surface a second time."""
import sys,json,struct,numpy as np
b=bytearray(open(sys.argv[1],'rb').read()); d=float(sys.argv[3]); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(bytes(b[20:20+n])); o0=20+n+8
x=[q for q in j['nodes'] if q.get('name')=='CockpitLining'][0]; print({k:x.get(k) for k in('translation','rotation','scale','matrix')})
for p in j['meshes'][x['mesh']]['primitives']:
    a=j['accessors'][p['attributes']['POSITION']]; c=j['accessors'][p['attributes']['NORMAL']]; print(a['componentType'],a['type'],a['count'],c['componentType'],c.get('normalized'))
    def view(a,dt,k):
        v=j['bufferViews'][a['bufferView']]; o=o0+v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride') or np.dtype(dt).itemsize*k; return o,st
    o,st=view(a,np.float32,3); P=np.array([struct.unpack_from('<3f',b,o+i*st) for i in range(a['count'])]); on,sn=view(c,np.int16 if c['componentType']!=5126 else np.float32,3); f={5126:'<3f',5122:'<3h',5120:'<3b'}[c['componentType']]; N=np.array([struct.unpack_from(f,b,on+i*sn) for i in range(a['count'])],float); N/=np.linalg.norm(N,axis=1,keepdims=True)
    lz=P[N[:,2]>.999][:,2]; LZ=np.median(lz) if len(lz) else -9; side=~((N[:,0]<-.999)|((N[:,2]>.999)&(abs(P[:,2]-LZ)<1e-3))); print('side points',side.sum(),'of',len(P),'floor',LZ); Q=P-N*d*side[:,None]
    for i,q in enumerate(Q): struct.pack_into('<3f',b,o+i*st,*q)
open(sys.argv[2],'wb').write(b)
