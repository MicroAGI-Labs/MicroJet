import sys; sys.path.insert(0,'.'); from fbx import *
T_=46186158000.0
def eul(r):  # XYZ order: Rz*Ry*Rx, degrees, arrays (...,3)
    r=np.radians(np.asarray(r,float)); c,s=np.cos(r),np.sin(r); cx,cy,cz=c[...,0],c[...,1],c[...,2]; sx,sy,sz=s[...,0],s[...,1],s[...,2]
    return np.stack([np.stack([cy*cz,sx*sy*cz-cx*sz,cx*sy*cz+sx*sz],-1),np.stack([cy*sz,sx*sy*sz+cx*cz,cx*sy*sz-sx*cz],-1),np.stack([-sy,sx*cy,cx*cy],-1)],-2)
class Rig:
    def __init__(s,path):
        _,R=parse(path); s.O=one(R,'Objects'); C=one(R,'Connections'); s.up={}; s.links=[]
        for c in C[2]: s.links.append((c[1][1],c[1][2],c[1][3] if len(c[1])>3 else None))
        s.obj={c[1][0]:c for c in s.O[2]}; s.name={}; s.par={}; s.t={}; s.r={}; s.pre={}; s.ids={}
        for i,c in s.obj.items():
            if c[0]=='Model': n=c[1][1].split('\0')[0].strip('\x00\x01'); n=n.replace('Model::',''); p=props70(c); s.name[i]=n; s.ids[n]=i; g=lambda k:np.array((p.get(k) or [0,0,0])[:3],float); s.t[n]=g('Lcl Translation'); s.r[n]=g('Lcl Rotation'); s.pre[n]=g('PreRotation')
        for a,b,k in s.links:
            if a in s.name and b in s.name and k is None: s.par[s.name[a]]=s.name[b]
    def curves(s):
        """{bone: {'T'|'R': [(times, values)]*3}}"""
        acn={}; cur={}
        for a,b,k in s.links:
            if a in s.obj and b in s.obj:
                if s.obj[a][0]=='AnimationCurveNode' and s.obj[b][0]=='Model' and k: acn[a]=(s.name[b],k)
                if s.obj[a][0]=='AnimationCurve' and s.obj[b][0]=='AnimationCurveNode': cur[(b,k)]=s.obj[a]
        D={}
        for (n,k),c in cur.items():
            if n not in acn: continue
            b,ch=acn[n]; kt=one(c,'KeyTime')[1][0]/T_; kv=one(c,'KeyValueFloat')[1][0]; D.setdefault(b,{}).setdefault(ch,[None]*3)['XYZ'.index(k[-1])]=(kt,kv)
        return D
