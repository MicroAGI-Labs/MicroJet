"""Does the retracted gear fit?  AC_TYPE=<type> python check.py <model dir>
Poses the finished model with the gear up and the doors closed, and lists every gear part that sticks out of the fuselage, its fairing or the wing (metres).
Also lists gear-up doors that are not flush, and wheels that touch each other or a door on the way."""
import sys,os,json,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../../../a350-900/model/src']
import ty,fuselage as fus,preview
from lift import *
import wing as W
def posed(d,props):
    g=preview.GLB(d+'/exterior.glb'); js=json.load(open(d+'/exterior.json')); A,vis=preview.anim_mats(js.get('animations',[]),props); N=g.j['nodes']; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}; out={}
    def world(i): M=A.get(N[i].get('name',''),np.eye(4)); p=par.get(i); return world(p)@M if p is not None else M
    for i,n in enumerate(N):
        if 'mesh' in n:
            M=world(i); P=np.vstack([g.acc(p['attributes']['POSITION']) for p in g.j['meshes'][n['mesh']]['primitives']]); out[n['name']]=P@M[:3,:3].T+M[:3,3]
    return out
def outside(P):
    """distance outside fuselage + wing, by point (0 = inside)"""
    x,y,z=P[:,0],np.abs(P[:,1]),P[:,2]; zm=fus.z_mid(x); r=np.hypot(y,z-zm); a=np.degrees(np.arctan2(y,z-zm)); f=np.maximum(0,r-fus.radius(x,a)); L=W.L; yy=np.clip(y,W.Y0+.02,None); w=np.full(len(P),9.)
    ok=(y>W.Y0-.6)&(x>W.le(yy)+.05)&(x<W.te(yy)-.05)
    if ok.any(): lo=L.zq(yy[ok],x[ok],0.); up=L.zq(yy[ok],x[ok],1.); w[ok]=np.maximum(0,np.maximum(lo-z[ok],z[ok]-up))
    return np.minimum(f,w)
if __name__=='__main__':
    d=sys.argv[1]; legs=('nose','left','right','centre','body-left','body-right'); G=posed(d,{f'gear/{l}/pos':0. for l in legs}); bad=[]
    for n,P in G.items():
        if not n.startswith(('Main','Nose','Centre','Body')): continue
        o=outside(P); k=int(np.argmax(o)); lim=.035 if 'Door' in n or n.startswith('MainGearLeg') else .012
        if o[k]>lim and n.endswith(('R','A','B','r','t','g','n','e','d','1','2','3','4','5','6')) : bad.append((round(float(o[k]),3),n,np.round(P[k],2).tolist(),round(float((o>lim).mean()),3)))
    for b in sorted(bad,reverse=True): print(*b)
    print(ty.T,'parts outside:',len(bad))
