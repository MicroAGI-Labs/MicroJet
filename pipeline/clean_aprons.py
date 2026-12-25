"""Finds what the aerial photo shows standing on the aprons (aircraft, vehicles, containers, passenger bridges and their shadows) and paints it out, so that only the ground is left;
the game puts 3D aircraft and vehicles there.   clean_aprons.py [ICAO...] -> data/raw/aprons/<ICAO>.npz (origin, 0.2 m mask, 1.6 m ground colour) and the vehicles found in <ICAO>_props.json
clean() is called by bake.py for every picture of the photo airports; everything is fixed to world coordinates, so that all levels and tiles agree."""
import sys,os,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *; import cv2; from functools import lru_cache
D=RAW+'/aprons'; R=.2; Q=8                                                         # mask resolution, colour grid = Q pixels
YARD=('LSZH','LSGG','LFSB')
def polys(a):
    """(aprons, buildings) in LV95"""
    import shapely; from pyproj import Transformer; T=Transformer.from_crs(4326,2056,always_xy=True); E=json.load(open(f'{D}/{a}.json'))['elements']; A=[]; B=[]
    def ring(g): return [T.transform(p['lon'],p['lat']) for p in g]
    for x in E:
        k=x['tags'].get('aeroway'); 
        if k not in('apron','terminal','hangar'): continue
        if x['type']=='way': P=[shapely.Polygon(ring(x['geometry']))] if len(x['geometry'])>3 else []
        else:
            L=lambda r:shapely.get_parts(shapely.polygonize([shapely.LineString(ring(m['geometry'])) for m in x['members'] if m.get('role')==r and m.get('geometry')])); o=shapely.union_all(L('outer')); i=L('inner'); P=[o.difference(shapely.union_all(i)) if len(i) else o]
        (A if k=='apron' else B).extend(shapely.make_valid(p) for p in P if not p.is_empty)
    return A,B
def photo(e0,n0,w,h,r):
    import bake; im=np.zeros((h,w,3),np.uint8); m=np.zeros((h,w),np.uint8)
    bake.fr_image_raw(im,m,e0,n0,w,h,r,(800,1600) if r<.5 else (1600,3200,6400))
    ci,cm=bake.ch_image_raw(e0,n0,w,h,r,('img01','img08','img2'),int(1000/max(r,.1)) if r>.1 else 10000)
    if ci is not None: g=cm>127; im[g]=ci[g]; m[g]=255
    return im,m
def fillmap(v,k,s):
    """spread known colours (weight k) smoothly into the gaps"""
    o=v*0; w=np.zeros(k.shape,np.float32)
    for q in(s*8,s*3,s): b=cv2.GaussianBlur(k,(0,0),q); c=cv2.GaussianBlur(v*k[...,None],(0,0),q)/np.maximum(b,1e-5)[...,None]; t=np.clip(b*12,0,1); o=o*(1-t[...,None])+c*t[...,None]; w=np.maximum(w,t)
    return o,w
def paved(U,B):
    """mapped aprons plus the surveyed pavement around them (Swiss survey), without the runways"""
    import shapely, bake, glob; T=glob.glob(RAW+'/vec/tlm/**/*.gpkg',recursive=True); b=U.buffer(260); G=[]
    if T: _,_,g,f=bake.read_layer(T[0],'tlm_bauten_verkehrsbaute_ply',b.bounds,['objektart']); G=[q for q,o in zip(shapely.force_2d(shapely.from_wkb(g)),f[0]) if any(k in str(o).lower() for k in('hartbelag','rollfeld','flugfeld')) and 'gras' not in str(o).lower()]
    P=shapely.union_all([U]+[q.intersection(b) for q in G]) if G else U
    RW=[shapely.LineString([(p['e'],p['n']) for p in r['ends']]).buffer(r['w']/2+12,cap_style='flat') for k in APT for r in APT[k] if isinstance(r,dict) and 'ends' in r]; f=ROOT+'/data/world/nav.json'
    if os.path.exists(f):
        for v in json.load(open(f))['airports']:
            for r in v['runways']:
                e=r['ends'][0]
                if abs(e['e']-(b.bounds[0]+b.bounds[2])/2)<8000 and abs(e['n']-(b.bounds[1]+b.bounds[3])/2)<8000 and r['hard']: RW.append(shapely.LineString([(e['e'],e['n']),(e['end_e'],e['end_n'])]).buffer(r['width_m']/2+12,cap_style='flat'))
    return P.difference(shapely.union_all(RW)) if RW else P
def props(a,e0,n1,hard,dl,g,only=None):
    """vehicles among the found shapes: position, direction, length, width"""
    P=[]; br=(hard&(dl>-20)).astype(np.uint8); dk=(hard&(dl<=-20)).astype(np.uint8); br=cv2.morphologyEx(br,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); near=cv2.dilate(br,np.ones((13,13),np.uint8))
    for q,dark in((br,0),(cv2.morphologyEx(dk,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),1)):
        n,lb,sa,ce=cv2.connectedComponentsWithStats(q,connectivity=4)
        for i in range(1,n):
            A=sa[i,4]*R*R; x,y,w,h=sa[i,:4]
            if not 3<A<60 or w*h*R*R>260: continue
            z=(lb[y:y+h,x:x+w]==i).astype(np.uint8)
            if dark and near[y:y+h,x:x+w][z>0].mean()>.15: continue                       # the shadow of something bright
            c=max(cv2.findContours(z,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len); (cx,cy),(u,v),t=cv2.minAreaRect(c); u=(u+1)*R; v=(v+1)*R
            if u<v: u,v=v,u; t+=90
            if A/(u*v)<.70 or not 1.2<v<3.6 or not 2.0<u<16 or u/v>6: continue
            P.append([round(e0+(x+cx+.5)*R,2),round(n1-(y+cy+.5)*R,2),round((90+t)%180,1),round(u,1),round(v,1),dark])
    if only is not None: import shapely; shapely.prepare(only); P=[p for p in P if shapely.contains_xy(only,p[0],p[1])]      # not in the car parks beside the apron
    json.dump(P,open(f'{D}/{a}_props.json','w')); print(a,len(P),'vehicles',flush=True)
def roofs(b):
    """open roofs of the Swiss survey (canopies, boarding bridges, roof overhangs of terminals): the ground below them exists"""
    import shapely, glob, pyogrio; g=glob.glob(RAW+'/vec/bld/*.gdb'); O=[]
    if not g: return O
    _,_,q,f=pyogrio.raw.read(g[0],layer='sB20',bbox=b,columns=['OBJEKTART'])
    for p,t in zip(q,f[0]):
        if p is None or not str(t).startswith('Offenes'): continue
        try: O.append(shapely.union_all([shapely.make_valid(x) for x in shapely.get_parts(shapely.force_2d(shapely.from_wkb(p))) if x.area>.01]).buffer(.3).buffer(-.3))
        except Exception: pass
    return [p for p in O if not p.is_empty]
@lru_cache(1)
def seen_():
    import glob; return np.array([r[:7] for f in sorted(glob.glob(RAW+'/vehicles/*.json')) for r in json.load(open(f))])
def objects(b):
    """aircraft and vehicles found by the detector (find_vehicles.py), outlines a little larger"""
    import shapely; V=seen_(); O=[]
    if not len(V): return O
    for e,n,d,L,W,c,s in V[(V[:,0]>b[0])&(V[:,0]<b[2])&(V[:,1]>b[1])&(V[:,1]<b[3])&(V[:,6]>.45)&(V[:,5]>0)]:
        m=.45; t=math.radians(d); u,v=math.cos(t),math.sin(t); O.append(shapely.Polygon([(e+u*x-v*y,n+v*x+u*y) for x,y in((L/2+m,W/2+m),(L/2+m,-W/2-m),(-L/2-m,-W/2-m),(-L/2-m,W/2+m))]))
    f=D+'/planes.json'                                                             # outlines of the aircraft recognised by place_props.py
    if os.path.exists(f): O+=[p.buffer(1.3) for p in map(shapely.Polygon,json.load(open(f))) if p.is_valid and p.intersects(shapely.box(*b))]
    return O
def analyse(a):
    import shapely, bake; A,B=polys(a); U=shapely.union_all(A); U=U if U.is_empty else paved(U,B); 
    if U.is_empty: return
    U0=U
    if a in YARD: V=shapely.union_all([p.buffer(1) for p in B]) if B else shapely.Polygon(); U=shapely.make_valid(U.union(U.buffer(45).difference(V)).buffer(-.5).buffer(.5))     # freight yards and service roads next to the mapped apron
    if bake.bounds2154 and os.path.exists(RAW+'/vec/bld2_fr.gpkg'):                      # French buildings
        _,_,q,_=bake.read_layer(RAW+'/vec/bld2_fr.gpkg','bld',U.buffer(60).bounds,[]); B=B+[shapely.make_valid(p) for p in shapely.force_2d(shapely.from_wkb(q))]
    x0,y0,x1,y1=U.bounds; m=30; e0=math.floor((x0-m)/1.6)*1.6; n0=math.floor((y0-m)/1.6)*1.6; W=int(math.ceil((x1+m-e0)/1.6))*Q; H=int(math.ceil((y1+m-n0)/1.6))*Q; n1=n0+H*R; print(a,'%d x %d px'%(W,H),round(U.area/1e4),'ha',flush=True)
    im=np.zeros((H,W,3),np.uint8); ok=np.zeros((H,W),np.uint8); st=4000
    for y in range(0,H,st):
        for x in range(0,W,st):
            w,h=min(st,W-x),min(st,H-y); ex,ny=e0+x*R,n1-(y+h)*R
            if not U.intersects(shapely.box(ex,ny,ex+w*R,ny+h*R)): continue
            im[y:y+h,x:x+w],ok[y:y+h,x:x+w]=photo(ex,ny,w,h,R)
    ap=bake.raster([U],e0,n1,W,H,R); bl=bake.raster(B,e0,n1,W,H,R) if B else np.zeros_like(ap)
    T=[]                                                                             # building footprints of the surveys
    t=bake.tlm(e0,n0,W//5,H//5,1.0); bl=np.maximum(bl,cv2.resize(t['build'],(W,H),interpolation=cv2.INTER_NEAREST)); bl=cv2.dilate(bl,np.ones((5,5),np.uint8)); F=[p.buffer(1.6) for p in roofs(U.bounds)]; rf=bake.raster(F,e0,n1,W,H,R)>0 if F else np.zeros_like(ap,bool); F=objects(U.bounds); ob=bake.raster(F,e0,n1,W,H,R)>0 if F else np.zeros_like(ap,bool); print(a,'open roofs and objects',int(rf.sum()*R*R),int(ob.sum()*R*R),'m2',flush=True); ob&=ap>0; g=(ap>0)&(bl==0)&(ok>127)
    b=cv2.resize(cv2.GaussianBlur(im,(0,0),4),(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); lm=b.mean(2); nat=((b[...,0]-b[...,2]>21)&(b[...,1]-b[...,2]>13)&(lm<158))|((2*b[...,1]-b[...,0]-b[...,2]>13)&(lm<170)); nat=cv2.morphologyEx(nat.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))   # grass and earth between the pavement
    n,lb,sa,_=cv2.connectedComponentsWithStats(nat,connectivity=4); kp=sa[:,4]*.64>150; kp[0]=False; nat=cv2.dilate(kp[lb].astype(np.uint8),np.ones((3,3),np.uint8)); g&=cv2.resize(nat,(W,H),interpolation=cv2.INTER_NEAREST)==0
    s=cv2.resize(im,(W//Q,H//Q),interpolation=cv2.INTER_AREA).astype(np.float32); k=cv2.resize(g.astype(np.float32),(W//Q,H//Q),interpolation=cv2.INTER_AREA)>.6
    # ground colour: the most common grey around every point; aircraft, shadows and vehicles are minorities
    l=s.mean(2); sat=s.max(2)-s.min(2); v=k&(sat<34)&(l>70)&(l<232); lo,hi,nb=60,236,55; L=np.zeros((nb,)+l.shape,np.float32); ix=np.clip(((l-lo)/(hi-lo)*nb).astype(int),0,nb-1)
    for b in range(nb): L[b]=cv2.GaussianBlur((v&(ix==b)).astype(np.float32),(0,0),22)
    L=cv2.GaussianBlur(L.reshape(nb,-1),(1,5),1.0).reshape(L.shape); tot=L.sum(0)+1e-4; md=lo+(L.argmax(0)+.5)*(hi-lo)/nb; md=cv2.medianBlur(md.astype(np.float32),5)
    # a second tone that covers much of the surroundings (asphalt beside concrete) is ground as well
    L2=L.copy(); ct=lo+(np.arange(nb)+.5)*(hi-lo)/nb
    for b in range(nb): L2[b][np.abs(ct[b]-md)<20]=0
    m2=lo+(L2.argmax(0)+.5)*(hi-lo)/nb; sh=np.zeros_like(md)
    for b in range(nb): sh+=np.where(np.abs(ct[b]-m2)<9,L[b],0)
    two=(sh/tot>.24)&(m2>74); alt=two&(np.abs(l-m2)<13)&(cv2.blur(np.abs(l-m2),(5,5))<16)&k; alt=cv2.morphologyEx(alt.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); n,lb,sa,_=cv2.connectedComponentsWithStats(alt,connectivity=4); kp=sa[:,4]*2.56>500; kp[0]=False; alt=kp[lb]; md=np.where(alt,m2,md)
    near=v&(cv2.resize(ob.astype(np.float32),(W//Q,H//Q),interpolation=cv2.INTER_AREA)<.1)&((np.abs(l-md)<12)|alt)&(cv2.morphologyEx(sat,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))<30); col,_=fillmap(s,near.astype(np.float32),5); sm=cv2.morphologyEx(near.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0; col[sm]=s[sm]     # accepted ground keeps its own colour, so edges between surfaces stay sharp
    # what differs from the ground
    edge=cv2.dilate(alt.astype(np.uint8),np.ones((3,3),np.uint8))-cv2.erode(alt.astype(np.uint8),np.ones((3,3),np.uint8)); g&=cv2.resize(edge,(W,H),interpolation=cv2.INTER_NEAREST)==0; C=cv2.resize(col,(W,H),interpolation=cv2.INTER_LINEAR); f=cv2.GaussianBlur(im.astype(np.float32),(0,0),.7); d=f-C; dl=d.mean(2); lum=f.mean(2); cr=np.abs(d-dl[...,None]).max(2)
    big=np.abs(cv2.blur(dl,(15,15)))
    hard=(dl>42)|((dl<-44)|(lum<62))|(cr>24); soft=(np.abs(dl)>24)|(cr>15); yel=(f[...,0]-f[...,2]>38)&(f[...,1]-f[...,2]>22)&(lum>105)&(lum<235)&(f[...,0]-f[...,1]<45); yel=cv2.dilate(yel.astype(np.uint8),np.ones((5,5),np.uint8))>0; hard=hard&g&~(yel&(cr<70)&(dl>-70)); soft&=g
    op=lambda q,r:cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)); hard=op(hard,2)                      # paint lines are thinner than this
    n,lb,sa,_=cv2.connectedComponentsWithStats(op(soft,2),connectivity=4); has=np.bincount(lb.ravel(),(hard>0).ravel().astype(float),n); ar=sa[:,4]*R*R; keep=(has*R*R>1.0)&((has*R*R/np.maximum(ar,.01)>.25)|(ar<60)); keep[0]=False; M=(keep[lb]|(hard>0)).astype(np.uint8)
    # dollies and pallet frames: fine dark lattices, found by their texture; paint lines are too narrow, zebra crossings brighter than the ground
    u_=cv2.blur(lum,(13,13)); sd=np.sqrt(np.maximum(cv2.blur(lum*lum,(13,13))-u_*u_,0)); lat=(sd>17.5)&g&(cv2.blur(yel.astype(np.float32),(17,17))<.10)&(cv2.blur(dl,(15,15))<8)&(cv2.blur((cr>30).astype(np.float32),(15,15))<.25); lat=op(lat,5)>0; lat=cv2.dilate(lat.astype(np.uint8),np.ones((5,5),np.uint8))>0; M|=lat.astype(np.uint8); del u_,sd; print(a,'lattices',int(lat.sum()*R*R),'m2',flush=True)
    # drop specks, close gaps, grow over blurred edges
    M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); n,lb,sa,_=cv2.connectedComponentsWithStats(M,connectivity=8); keep=sa[:,4]*R*R>1.2; keep[0]=False; M=keep[lb].astype(np.uint8)
    seed=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)))>0; weak=op((np.abs(dl)>15)&g&~yel,1)>0; M|=(seed&weak).astype(np.uint8); M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))   # remnants close to what was found
    inv=1-M; n,lb,sa,_=cv2.connectedComponentsWithStats(inv,connectivity=4); hole=sa[:,4]*R*R<25; hole[0]=False; M|=hole[lb].astype(np.uint8)
    M=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))*255; M[~(ap>0)|(cv2.resize(nat,(W,H),interpolation=cv2.INTER_NEAREST)>0)|(cv2.resize(edge,(W,H),interpolation=cv2.INTER_NEAREST)>0)]=0
    near=cv2.dilate((ap>0).astype(np.uint8),np.ones((41,41),np.uint8))>0; M[(rf&near)|ob]=255
    props(a,e0,n1,hard>0,dl,g,U0)
    np.savez_compressed(f'{D}/{a}.npz',o=np.array([e0,n0]),m=M,c=np.clip(col,0,255).astype(np.uint8),p=(cv2.resize((ap>0).astype(np.float32),(W//Q,H//Q),interpolation=cv2.INTER_AREA)*(cv2.resize(cv2.resize(nat,(W,H),interpolation=cv2.INTER_NEAREST).astype(np.float32),(W//Q,H//Q),interpolation=cv2.INTER_AREA)<.5)*255).astype(np.uint8)); print(a,'covered',round(float((M>0).sum()/max(1,g.sum()))*100,1),'% of the apron',flush=True)
    return e0,n0,im,M,C,g
@lru_cache(8)
def data(a):
    p=f'{D}/{a}.npz'
    if not os.path.exists(p): return None
    z=np.load(p); m=z['m']; P=[m]                                                     # mask in halved resolutions for the coarser pictures
    while P[-1].shape[0]>64: P.append(cv2.resize(P[-1],(P[-1].shape[1]//2,P[-1].shape[0]//2),interpolation=cv2.INTER_AREA))
    return z['o'],P,z['c'],m.shape
@lru_cache(1)
def boxes():
    O={}
    for f in sorted(os.listdir(D)) if os.path.isdir(D) else []:
        if f.endswith('.npz'): z=np.load(f'{D}/{f}'); o=z['o']; c=z['c'].shape; O[f[:-4]]=(o[0],o[1],o[0]+c[1]*Q*R,o[1]+c[0]*Q*R)
    return O
def pavement(e0,n0,w,h,res):
    """0..255: paved ground of the aprons and the yards beside them, for the ground attributes"""
    n1=n0+h*res; O=np.zeros((h,w),np.uint8)
    for a,b in boxes().items():
        if b[0]>e0+w*res or b[2]<e0 or b[1]>n1 or b[3]<n0: continue
        z=np.load(f'{D}/{a}.npz')
        if 'p' not in z.files: continue
        o=z['o']; p=z['p']; r=R*Q; T=o[1]+p.shape[0]*r; O=np.maximum(O,cv2.warpAffine(p,np.float64([[res/r,0,(e0+res/2-o[0])/r-.5],[0,res/r,(T-(n1-res/2))/r-.5]]),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT))
    return O
def clean(img,e0,n0,w,h,res):
    if res>13: return img
    n1=n0+h*res; out=None
    for a,b in boxes().items():
        if b[0]>e0+w*res or b[2]<e0 or b[1]>n1 or b[3]<n0: continue
        from runway_paint import noise
        o,P,C,(H,W)=data(a); k=max(0,min(len(P)-1,int(round(math.log2(max(res/R,1)))))); r=R*2**k; T=o[1]+H*R; wp=lambda q,r,i:cv2.warpAffine(q,np.float64([[res/r,0,(e0+res/2-o[0])/r-.5],[0,res/r,(T-(n1-res/2))/r-.5]]),(w,h),flags=i|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT)
        al=wp(P[k],r,cv2.INTER_LINEAR).astype(np.float32)/255
        if al.max()<.02: continue
        if res<.5: al=cv2.GaussianBlur(al,(0,0),.35/res)
        nz=lambda c,s:noise(e0,n1,w,h,res,c,s); g=nz(23,31)*7+nz(7,32)*7+nz(1.9,33)*5+(nz(.6,34)*7 if res<.7 else 0)+(nz(.22,35)*7 if res<.25 else 0)
        c=wp(C,R*Q,cv2.INTER_LINEAR).astype(np.float32)+g[...,None]*np.float32([1,.99,.96]); al=al[...,None]
        if out is None: out=img.astype(np.float32)
        out=out*(1-al)+c*al
    return img if out is None else np.clip(out+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    for a in sys.argv[1:]:
        r=analyse(a)
        if r is None: continue
        e0,n0,im,M,C,g=r; H,W=M.shape; al=cv2.GaussianBlur(M.astype(np.float32)/255,(0,0),2)[...,None]; o=im*(1-al)+C*al
        cv2.imwrite(f'logs/ap_{a}.jpg',np.concatenate([im,o.astype(np.uint8)],1)[::4,::4,::-1])
