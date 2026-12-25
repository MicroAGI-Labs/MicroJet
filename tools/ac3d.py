"""Minimal AC3D reader -> list of objects {name, tex, mats, verts, tris(uv, mat, smooth)}."""
import numpy as np, shlex
def load(path):
    f=open(path,encoding='latin1'); L=f.read().split('\n'); i=0; mats=[]; objs=[]
    while i<len(L) and not L[i].startswith('OBJECT'):
        if L[i].startswith('MATERIAL'):
            t=shlex.split(L[i]); g=lambda k,n:[float(x) for x in t[t.index(k)+1:t.index(k)+1+n]]
            mats.append(dict(name=t[1],rgb=g('rgb',3),amb=g('amb',3),emis=g('emis',3),spec=g('spec',3),shi=g('shi',1)[0],trans=g('trans',1)[0]))
        i+=1
    def obj(i,M,O):
        typ=L[i].split()[1]; i+=1; o=dict(name='',tex=None,verts=np.zeros((0,3)),faces=[],crease=45.0,texrep=(1,1),texoff=(0,0)); R=np.eye(3); loc=np.zeros(3)
        while i<len(L):
            s=L[i].strip()
            if not s: i+=1; continue
            k,_,r=s.partition(' ')
            if k=='name': o['name']=r.strip('"'); i+=1
            elif k=='texture': o['tex']=r.strip('"'); i+=1
            elif k=='crease': o['crease']=float(r); i+=1
            elif k=='texrep': o['texrep']=tuple(map(float,r.split())); i+=1
            elif k=='texoff': o['texoff']=tuple(map(float,r.split())); i+=1
            elif k=='rot': R=np.array(r.split(),float).reshape(3,3); i+=1
            elif k=='loc': loc=np.array(r.split(),float); i+=1
            elif k=='data': n=int(r); i+=1; c=0
            elif k=='numvert':
                n=int(r); o['verts']=np.array([L[i+1+j].split()[:3] for j in range(n)],float).reshape(-1,3); i+=1+n
            elif k=='numsurf':
                n=int(r); i+=1
                for _ in range(n):
                    fl=int(L[i].split()[1],16); i+=1; m=0
                    if L[i].startswith('mat'): m=int(L[i].split()[1]); i+=1
                    nr=int(L[i].split()[1]); i+=1; o['faces'].append((fl,m,[tuple(L[i+j].split()) for j in range(nr)])); i+=nr
            elif k=='kids':
                n=int(r); i+=1; T=M@R; P=O+M@loc
                o['wverts']=o['verts']@T.T+P; objs.append(o)
                for _ in range(n): i=obj(i,T,P)
                return i
            else: i+=1
        return i
    while i<len(L):
        if L[i].startswith('OBJECT'): i=obj(i,np.eye(3),np.zeros(3))
        else: i+=1
    return mats,objs
def mesh(path,flt=None):
    mats,objs=load(path); P=[];U=[];C=[];T=[]
    for o in objs:
        if flt and not flt(o['name']): continue
        for fl,m,rf in o['faces']:
            if fl&0xF!=0 or len(rf)<3: continue
            ids=[int(a[0]) for a in rf]; uv=[(float(a[1])*o['texrep'][0]+o['texoff'][0],float(a[2])*o['texrep'][1]+o['texoff'][1]) for a in rf]
            for k in range(1,len(ids)-1):
                for q in (0,k,k+1): P.append(o['wverts'][ids[q]]); U.append(uv[q]); C.append(mats[m]['rgb']); 
                T.append(o['tex'])
    return np.array(P,'f4'),np.array(U,'f4'),np.array(C,'f4'),T,objs
