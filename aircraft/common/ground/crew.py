"""Ground crew from Microsoft Rocketbox (MIT licence, data/raw/people): three workers in high-visibility vests, posed with recorded movements.
crew.py  -> aircraft/common/ground/crew/crew.glb, textures and crew.json. Each frame of a movement is a mesh of its own with the same vertex order; the vertex shader blends between
two neighbouring frames (ModelInst.flags bit 1), so few frames give smooth movement. x forward, y left, z up, origin on the ground."""
import os,sys,json,struct,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from skin import *; import cv2
RAW=os.path.join(H,'../../../data/raw/people/'); OUT=os.path.join(H,'crew/'); os.makedirs(OUT,exist_ok=True)
MEN=dict(walk='m_walk_fast_01',idle='m_idle_neutral_01',look='m_idle_look_around_01',talk='m_gestic_talk_neutral_02',listen='m_gestic_listen_neutral_01',work='m_work_mid')
WHO=[('a','Construction_Male_07',MEN),('b','Construction_Male_08',MEN),('c','Construction_Female_01',{**MEN,'walk':'f_walk_fast_01','idle':'f_idle_neutral_01','talk':'f_gestic_talk_neutral_02'})]
def M4(R,t): m=np.zeros(R.shape[:-2]+(4,4)); m[...,:3,:3]=R; m[...,:3,3]=t; m[...,3,3]=1; return m
class Avatar:
    def __init__(s,f):
        s.rig=r=Rig(RAW+f+'.fbx'); g=[c for c in r.O[2] if c[0]=='Geometry'][0]; V=one(g,'Vertices')[1][0].reshape(-1,3); I=one(g,'PolygonVertexIndex')[1][0].copy(); I=np.where(I<0,~I,I)
        N=one(one(g,'LayerElementNormal'),'Normals')[1][0].reshape(-1,3); L=one(g,'LayerElementUV'); ui=one(L,'UVIndex')[1][0]; UV=one(L,'UV')[1][0].reshape(-1,2)[ui]; s.mat=one(one(g,'LayerElementMaterial'),'Materials')[1][0]
        s.names=[r.obj[a][1][1].split('\0')[0] for a,b,k in r.links if a in r.obj and r.obj[a][0]=='Material']
        K=np.c_[I,ui,np.round(N*200).astype(int),np.repeat(s.mat,3)]; _,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); s.F=inv.reshape(-1,3); vi=I[ix]; s.N=N[ix]; s.UV=np.c_[UV[ix][:,0],1-UV[ix][:,1]]; s.V=V[vi]
        s.bones=[]; s.bind=[]; W=np.zeros((len(V),0))
        cl={a:c for a,c in r.obj.items() if c[0]=='Deformer' and c[1][-1]=='Cluster'}; bone={b:r.name[a] for a,b,k in r.links if b in cl and a in r.name}
        for a,c in cl.items():
            w=np.zeros(len(V)); q=one(c,'Indexes')
            if q is not None: w[q[1][0]]=one(c,'Weights')[1][0]
            s.bones.append(bone[a]); s.bind.append(one(c,'Transform')[1][0].reshape(4,4).T); W=np.c_[W,w]
        s.W=(W/np.maximum(W.sum(1,keepdims=True),1e-9))[vi]; s.bind=np.array(s.bind)
    def pose(s,anim,times,loop_root=True):
        """vertex positions and normals (frames, n, 3) for the movement at the given times"""
        r=s.rig; D=anim.curves(); G={}; n=len(times)
        def ch(b,k,d):
            c=D.get(b,{}).get(k); return np.stack([np.full(n,d[i]) if c is None or c[i] is None else np.interp(times,c[i][0],(np.unwrap(c[i][1],period=360) if k=='Lcl Rotation' else c[i][1])) for i in range(3)],-1)
        def glob(b):
            if b in G: return G[b]
            R=eul(r.pre[b])@eul(ch(b,'Lcl Rotation',r.r[b])); t=np.repeat(r.t[b][None],n,0); p=r.par.get(b)
            if b=='Bip01':
                q=ch(b,'Lcl Translation',r.t[b]); k=r.t[b][1]/89.8; q=q*k; c=D[b]['Lcl Translation']; T1=c[2][0][-1]
                for i in(0,2): q[:,i]-=(c[i][1][-1]-c[i][1][0])*k*times/T1+c[i][1][0]*k                 # walking on the spot: the game moves the person
                t=q
            m=M4(R,t); G[b]=m if p is None else glob(p)@m; return G[b]
        B=np.stack([glob(b) for b in s.bones],1)@s.bind                                                 # frames, bones, 4, 4
        S=np.einsum('vb,fbij->fvij',s.W,B); P=np.einsum('fvij,vj->fvi',S[...,:3,:],np.c_[s.V,np.ones(len(s.V))]); Q=np.einsum('fvij,vj->fvi',S[...,:3,:3],s.N); f=lambda a:np.stack([a[...,2],a[...,0],a[...,1]],-1); return f(P)/100,f(Q)/np.linalg.norm(Q,axis=-1,keepdims=True)
def seated(who,anim='m_sit_table_idle_neutral_01',t=0.):
    """a person sitting: [(material name, positions, normals, uv, triangles)], hips at the origin"""
    f={k:v for k,v,_ in WHO}[who]; A=Avatar(f); P,N=A.pose(Rig(RAW+anim+'.max.fbx'),np.array([t])); h=A.W@np.array([[1. if b in('Bip01 Pelvis','Bip01') else 0.] for b in A.bones]); c=P[0][h[:,0]>.6].mean(0); o=[]
    for i,m in enumerate(A.names): F=A.F[A.mat==i]; u=np.unique(F); mp=np.zeros(len(A.V),int); mp[u]=np.arange(len(u)); o.append(('crew_'+m,P[0][u]-c,N[0][u],A.UV[u],mp[F]))
    return o
def material(m): p=m.split('_')[2]; return dict(pbrMetallicRoughness=dict(baseColorTexture=dict(tex='../../common/ground/crew/'+m[5:]+'_c.jpg'),roughnessFactor=dict(body=.82,head=.52).get(p,.32),metallicFactor=0),normalTexture=dict(tex='../../common/ground/crew/'+m[5:]+'_n.jpg'))
def tex(src,dst,size):
    from PIL import Image; a=np.asarray(Image.open(RAW+src).convert('RGB'))[...,::-1]; a=cv2.resize(a,(size,size*a.shape[0]//a.shape[1]),interpolation=cv2.INTER_AREA) if a.shape[1]!=size else a; cv2.imwrite(OUT+dst,a,[cv2.IMWRITE_JPEG_QUALITY,93]); return dst
if __name__=='__main__':
    js=dict(asset=dict(version='2.0',generator='microjet crew.py; people: Microsoft Rocketbox, MIT licence'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],images=[],textures=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]); buf=bytearray(); info={}
    def acc(a,ct,ty,mm=False):
        while len(buf)%4: buf.append(0)
        js['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes)); buf.extend(a.tobytes()); d=dict(bufferView=len(js['bufferViews'])-1,componentType=ct,count=len(a) if a.ndim>1 else a.size,type=ty)
        if mm: d['min']=[float(x) for x in a.min(0)]; d['max']=[float(x) for x in a.max(0)]
        js['accessors'].append(d); return len(js['accessors'])-1
    def T(f): js['images'].append(dict(uri=f)); js['textures'].append(dict(sampler=0,source=len(js['images'])-1)); return dict(index=len(js['textures'])-1)
    for key,file,clips in WHO:
        A=Avatar(file); mats=[]; info[key]={}; 
        for i,m in enumerate(A.names):
            part=m.split('_')[1]; sz=2048 if part=='body' else 1024 if part=='head' else 512
            js['materials'].append(dict(name='crew_'+m,pbrMetallicRoughness=dict(baseColorTexture=T(tex(m+'_color.tga',m+'_c.jpg',sz)),roughnessFactor=dict(body=.82,head=.52).get(part,.32),metallicFactor=0),normalTexture=T(tex(m+'_normal.tga',m+'_n.jpg',1024 if part=='body' else sz)))); mats.append(len(js['materials'])-1)
        parts=[]                                                                                          # own vertex range for each material
        for i in range(len(A.names)):
            F=A.F[A.mat==i]; u=np.unique(F); mp=np.zeros(len(A.V),int); mp[u]=np.arange(len(u)); parts.append((u,acc(A.UV[u].astype('<f4'),5126,'VEC2'),acc(mp[F].astype('<u4').ravel(),5125,'SCALAR')))
        for c,f in clips.items():
            r=Rig(RAW+f+'.max.fbx'); q=r.curves()['Bip01']['Lcl Translation']; L=min(14.4,float(q[2][0][-1])); n=14 if c=='walk' else int(round(L/.36)); P,N=A.pose(r,np.arange(n)*L/n); st=float(q[2][1][-1]-q[2][1][0])/100*A.rig.t['Bip01'][1]/89.8
            info[key][c]=dict(first=f'Crew_{key}_{c}_0',n=n,len=round(L,3),**(dict(stride=round(st,3)) if c=='walk' else {})); print(key,c,n,'frames',round(L,2),'s',info[key][c].get('stride',''),'height',np.round(P[...,2].min(),3),np.round(P[...,2].max(),3))
            for k in range(n):
                js['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=acc(P[k][u].astype('<f4'),5126,'VEC3',True),NORMAL=acc(N[k][u].astype('<f4'),5126,'VEC3'),TEXCOORD_0=uv),indices=ix,material=mats[i],mode=4) for i,(u,uv,ix) in enumerate(parts)])); js['nodes'].append(dict(name=f'Crew_{key}_{c}_{k}',mesh=len(js['meshes'])-1)); js['scenes'][0]['nodes'].append(len(js['nodes'])-1)
        info[key]['tris']=len(A.F); info[key]['verts']=sum(len(p[0]) for p in parts)
    while len(buf)%4: buf.append(0)
    js['buffers']=[dict(byteLength=len(buf))]; j=json.dumps(js,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    with open(OUT+'crew.glb','wb') as f: f.write(struct.pack('<III',0x46546C67,2,12+8+len(j)+8+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+bytes(buf))
    json.dump(info,open(OUT+'crew.json','w'),indent=1); print(len(buf)/1e6,'MB',{k:(v['tris'],v['verts']) for k,v in info.items()})
