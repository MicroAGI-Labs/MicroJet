"""swissBUILDINGS3D 2.0 (+ BD TOPO extrusions in France) -> per L5 tile (1638 m) vertex buffers of 24-byte BldVtx, roof colour from the orthophoto."""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from bake import *; import shapely, pyogrio
from concurrent.futures import ProcessPoolExecutor
import mapbox_earcut as ec
GDB=glob.glob(VEC+'/bld/*.gdb')[0]
DT=np.dtype([('x','<i2'),('y','<i2'),('z','<u2'),('kind','u1'),('seed','u1'),('nx','<i2'),('ny','<i2'),('u','<i2'),('v','<i2'),('col','<u4')])
def octe(n):
    n=n/(np.abs(n).sum(1,keepdims=True)+1e-12); s=np.where(n[:,:2]>=0,1.0,-1.0); o=np.where(n[:,2:3]>=0,n[:,:2],(1-np.abs(n[:,1::-1]))*s); return np.clip(np.round((o*.5+.5-.5)*65535),-32767,32767).astype(np.int16)
def tri_poly(p):  # fan for triangles, earcut otherwise ; returns (n,3,3)
    r=[np.asarray(p.exterior.coords)[:-1]]+[np.asarray(i.coords)[:-1] for i in p.interiors]
    r=[a for a in r if len(a)>=3]
    if not r: return None
    if len(r)==1 and len(r[0])==3: return r[0][None]
    V=np.vstack(r); n=np.zeros(3); a=r[0]; b=np.roll(a,-1,0); n=np.array([((a[:,1]-b[:,1])*(a[:,2]+b[:,2])).sum(),((a[:,2]-b[:,2])*(a[:,0]+b[:,0])).sum(),((a[:,0]-b[:,0])*(a[:,1]+b[:,1])).sum()])
    k=np.argmax(np.abs(n)); d=[i for i in range(3) if i!=k]; 
    idx=ec.triangulate_float64((V[:,d]-V[0,d]).astype(np.float64),np.cumsum([len(a) for a in r]).astype(np.uint32)); return V[idx].reshape(-1,3,3) if len(idx) else None
def emit(tris,org,seed,big,img,io,ires,zb,flip=False):
    """tris (n,3,3) lv95 ; returns structured array"""
    a=tris[:,1]-tris[:,0]; b=tris[:,2]-tris[:,0]; n=np.cross(a,b); l=np.linalg.norm(n,axis=1); ok=l>.02; tris,n,l=tris[ok],n[ok],l[ok]
    if len(tris)==0: return None
    n=n/l[:,None]; c=tris.mean(1); ctr=tris.reshape(-1,3).mean(0); 
    down=n[:,2]<-.25; up=np.abs(n[:,2])>.25
    # drop floors: near-horizontal faces at the base
    floor=(np.abs(n[:,2])>.9)&(c[:,2]<zb+.6); keep=~floor; tris,n,c,up=tris[keep],n[keep],c[keep],up[keep]
    if len(tris)==0: return None
    n=np.where(up[:,None]&(n[:,2:3]<0),-n,n); N=np.repeat(n,3,0); V=tris.reshape(-1,3); U=np.repeat(up,3); o=np.zeros(len(V),DT)
    o['x']=np.clip((V[:,0]-org[0])*32,-32767,32767); o['y']=np.clip((V[:,1]-org[1])*32,-32767,32767); o['z']=np.clip((V[:,2]+100)*10,0,65535); o['kind']=np.where(U,1,0)|(2 if big else 0); o['seed']=seed
    e=octe(N); o['nx']=e[:,0]; o['ny']=e[:,1]
    t=np.stack([-N[:,1],N[:,0]],1); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; u=(V[:,0]-org[0])*t[:,0]+(V[:,1]-org[1])*t[:,1]; 
    d=np.stack([N[:,0],N[:,1]],1); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; vr=((V[:,0]-org[0])*d[:,0]+(V[:,1]-org[1])*d[:,1])/np.maximum(N[:,2],.3)
    u=u-np.floor(u.min()/64)*64 if len(u) else u; o['u']=np.clip(u*16,-32767,32767); o['v']=np.clip(np.where(U,(vr-np.floor(vr.min()/64)*64)*16,(V[:,2]-zb)*16),-32767,32767)
    # roof colour : median of ortho samples inside roof triangles
    rc=c[up]; col=np.array([120,95,80],np.float32)
    if len(rc) and img is not None:
        s=np.vstack([rc[:,:2],(rc[:,:2]+tris[up][:,0,:2])/2,(rc[:,:2]+tris[up][:,1,:2])/2]); px=((s[:,0]-io[0])/ires).astype(int); py=((io[1]-s[:,1])/ires).astype(int); g=(px>=0)&(py>=0)&(px<img.shape[1])&(py<img.shape[0])
        if g.any(): q=img[py[g],px[g]].astype(np.float32); col=np.median(q,0)
    lin=(col/255)**2.2; cc=np.clip(np.sqrt(lin)*255,0,255).astype(np.uint32); o['col']=cc[0]|(cc[1]<<8)|(cc[2]<<16); return o
def ground(e0,n0,w,h,res):
    H=np.full((h,w),np.nan,np.float32); return H
def _stands():
    p=OUT+'/taxi.json'
    return np.array([(s['e'],s['n'],s.get('use',1)) for k,a in json.load(open(p)).items() if k[:2]=='LS' for s in a['stands']]) if os.path.exists(p) else np.zeros((0,3))
STANDS=_stands()
def _gates():
    f=ROOT+'/data/world/taxi.json'
    if not os.path.exists(f): return None
    P=[shapely.make_valid(shapely.Polygon(t)) for a in json.load(open(f)).values() for t in a['term'] if len(t)>2]; g=shapely.union_all(P).buffer(48); shapely.prepare(g); return g
GATES=_gates()
def gate(x,y): return GATES is not None and shapely.contains_xy(GATES,x,y)
def tile(a):
    x,y=a; p=f'{OUT}/bld/{x}_{y}.bin'
    if os.path.exists(p): return 0
    try:
        T=tsize(5); e0,n0=tile_origin(5,x,y); box=(e0,n0,e0+T,n0+T); org=(e0+T/2,n0+T/2); out=[]
        _,_,g,f=pyogrio.raw.read(GDB,layer='sB20',bbox=box,columns=['OBJEKTART'])
        fr=[]; frp=VEC+'/fr_bat.gpkg'
        if os.path.exists(frp) and e0<2600000: _,_,fg,ff=pyogrio.raw.read(frp,layer='bld',bbox=box); fr=list(zip(shapely.from_wkb(fg),ff[0],ff[1]))
        if len(g)==0 and not fr: return 0
        img,_m=ch_image_raw(e0,n0,2048,2048,T/2048,('img08','img2'),1250)
        if img is None: img=np.zeros((2048,2048,3),np.uint8); _m=np.zeros((2048,2048),np.uint8)
        if fr and (_m==0).any(): i2=img.copy(); fr_image_raw(i2,_m.copy(),e0,n0,2048,2048,T/2048,(6400,1600)); img=np.where(_m[...,None]>0,img,i2)
        io=(e0,n0+T); ires=T/2048
        for k,q in enumerate(shapely.from_wkb(g)):
            if q is None: continue
            b=q.bounds; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
            if not(e0<=cx<e0+T and n0<=cy<n0+T): continue
            t=[r for r in (tri_poly(s) for s in shapely.get_parts(q)) if r is not None]
            if not t: continue
            t=np.vstack(t)
            if str(f[0][k])=='Offenes Gebaeude' and t[:,:,2].max()-t[:,:,2].min()<4 and gate(cx,cy):   # canopies, walkways and boarding bridges at airports are surveyed as thin roofs
                R=shapely.MultiPoint(t[:,:,:2].reshape(-1,2)).minimum_rotated_rectangle; flat=t[:,:,2].max()-t[:,:,2].min()<.6
                if R.geom_type=='Polygon':
                    C=np.asarray(R.exterior.coords)[:4]
                    if np.hypot(*(C[1]-C[0]))<np.hypot(*(C[2]-C[1])): C=np.roll(C,-1,0)
                    l,w=np.hypot(*(C[1]-C[0])),np.hypot(*(C[2]-C[1])); z1=float(np.median(t[:,:,2]))
                    if w<7 and l<18: continue                                  # the links of the boarding bridges: place_props.py and src/app/Taxi.mm put 3D ones there
                    def prism(C,z0,z1):
                        r=[]
                        for i in range(4): A,B=C[i],C[(i+1)%4]; r+=[[[*A,z0],[*B,z0],[*B,z1]],[[*A,z0],[*B,z1],[*A,z1]]]
                        for z in(z0,z1): r+=[[[*C[0],z],[*C[1],z],[*C[2],z]],[[*C[0],z],[*C[2],z],[*C[3],z]]]
                        return r
                    if w<7: t=np.array(prism(C,z1-2.8,z1),float)
                    elif w<17 and flat:                                       # a canopy: roof with an edge and posts down into the ground
                        tr=prism(C,z1-.42,z1); u=(C[1]-C[0])/l; v=(C[2]-C[1])/w; n_=max(2,int(round(l/7.5))+1)
                        for a in np.linspace(.35,l-.35,n_):
                            for b_ in(.35,w-.35): q0=C[0]+u*a+v*b_; tr+=prism(np.array([q0-u*.11-v*.11,q0+u*.11-v*.11,q0+u*.11+v*.11,q0-u*.11+v*.11]),z1-7,z1-.4)
                        t=np.array(tr,float)
            zb=t[:,:,2].min(); big=(b[2]-b[0])*(b[3]-b[1])>900 or t[:,:,2].max()-zb>17
            o=emit(t,org,(int(cx*7+cy*13))&255,big,img,io,ires,zb); 
            if o is not None: out.append(o)
        for q,hh,zm in fr:
            c=q.representative_point(); cx,cy=c.x,c.y
            if not(e0<=cx<e0+T and n0<=cy<n0+T) or np.isnan(hh) or np.isnan(zm) or zm<100: continue
            hh=max(2.5,hh)
            for s in shapely.get_parts(q):
                s=shapely.simplify(s,.3); 
                if s.is_empty or s.geom_type!='Polygon': continue
                r=np.asarray(shapely.orient_polygons(s).exterior.coords)[:,:2]; rect=s.minimum_rotated_rectangle; big=s.area>450 or hh>14; tr=[]; z0=zm-1.5; z1=zm+hh
                for i in range(len(r)-1): a_,b_=r[i],r[i+1]; A=[*a_,z0];B=[*b_,z0];C=[*b_,z1];D=[*a_,z1]; tr+=[[A,B,C],[A,C,D]]
                fill=s.area/max(rect.area,1e-6); done=False
                if not big and fill>.86 and rect.geom_type=='Polygon':   # pitched roof on the bounding rectangle
                    R=np.asarray(rect.exterior.coords)[:4,:2]; l1,l2=np.linalg.norm(R[1]-R[0]),np.linalg.norm(R[2]-R[1]); 
                    if l1<l2: R=np.roll(R,-1,0); l1,l2=l2,l1
                    if l2>3:
                        rh=min(l2*.5*.55,4.5); m1=(R[1]+R[2])/2; m0=(R[3]+R[0])/2; ze=z1-rh*.35; zr=ze+rh; P=lambda p,z:[p[0],p[1],z]; k=.5*(R[0]-R[3])/l2; ov=k*1.1
                        a0,a1,a2,a3=R[0]+ov,R[1]+ov,R[2]-ov,R[3]-ov; tr+=[[P(a0,ze-.4),P(a1,ze-.4),P(m1,zr)],[P(a0,ze-.4),P(m1,zr),P(m0,zr)],[P(a2,ze-.4),P(a3,ze-.4),P(m0,zr)],[P(a2,ze-.4),P(m0,zr),P(m1,zr)],[P(R[1],ze-.4),P(R[2],ze-.4),P(m1,zr)],[P(R[3],ze-.4),P(R[0],ze-.4),P(m0,zr)]]; done=True
                if not done:
                    t2=tri_poly(shapely.Polygon(np.column_stack([r,np.zeros(len(r))]))); 
                    if t2 is not None: 
                        z=np.full(t2.shape[:2]+(1,),z1); tr+=np.concatenate([t2[...,:2],z],2).tolist()
                t=np.array(tr,float); o=emit(t,org,(int(cx*7+cy*13))&255,big,img,io,ires,z0+1.5); 
                if o is not None: out.append(o)
        if not out: return 0
        O=np.concatenate(out); os.makedirs(OUT+'/bld',exist_ok=True); z=O['z'].astype(np.float32)/10-100
        with open(p+'.t','wb') as fo: fo.write(struct.pack('<4sI2d2f',b'BLD1',len(O),org[0],org[1],float(z.min()),float(z.max()))); fo.write(O.tobytes())
        os.replace(p+'.t',p); return len(O)
    except Exception: import traceback; print(a,traceback.format_exc(),flush=True); return -1
if __name__=='__main__':
    T=tsize(5); lim=[float(v) for v in sys.argv[1:5]] if len(sys.argv)>4 else [2450,1070,2840,1300]
    J=[(x,y) for x in range(int((lim[0]*1000-OE)//T),int((lim[2]*1000-OE)//T)+1) for y in range(int((lim[1]*1000-ON)//T),int((lim[3]*1000-ON)//T)+1)]
    H=have(); J=[j for j in J if any((int((OE+(j[0]+a)*T)//1000),int((ON+(j[1]+b)*T)//1000)) in H['img2'] for a in(0,.5,1) for b in(0,.5,1)) or OE+j[0]*T<2566000]
    print(len(J),'tiles',flush=True); n=0; t0=time.time()
    with ProcessPoolExecutor(int(os.environ.get('NP','14'))) as ex:
        for i,r in enumerate(ex.map(tile,J,chunksize=4)):
            n+=max(r,0)
            if i%1000==0: print(i,n,round(time.time()-t0),flush=True)
    print('DONE',n,round(time.time()-t0),flush=True)
