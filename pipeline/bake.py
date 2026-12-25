"""Bake the streaming world: per L7 block (6.55 km) composite all sources -> ASTC imagery tiles + height/attribute tiles.
   payload img : 4 mips of 528px ASTC 6x6 sRGB (8 px border)          payload geo : hdr(base,scale,hmin,hmax,lenH,lenA) + deflate(h) + deflate(attr)
   attr RGBA   : canopy height*4, water, rock/scree, paved/urban"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from common import *
import ctypes, zlib, struct, glob, re, json, time, warnings; import cv2; from functools import lru_cache
from pyproj import Transformer
warnings.filterwarnings('ignore'); cv2.setNumThreads(1)
VEC=RAW+'/vec'
_L=None
def lib():
    global _L
    if _L is None:
        _L=ctypes.CDLL(os.path.join(ROOT,'build','libastcwrap.dylib')); _L.astc_size.restype=ctypes.c_long
        _L.astc_enc.argtypes=[ctypes.c_void_p]+[ctypes.c_int]*4+[ctypes.c_float,ctypes.c_void_p]
    return _L
def enc_img(a):  # a: 528x528x3 uint8
    out=[]; im=a
    for m in range(4):
        r=np.dstack([im,np.full(im.shape[:2],255,np.uint8)]).astype(np.uint8); r=np.ascontiguousarray(r); n=lib().astc_size(r.shape[1],r.shape[0],6); o=ctypes.create_string_buffer(n)
        assert lib().astc_enc(r.ctypes.data,r.shape[1],r.shape[0],6,1,20.0,o)==0; out.append(o.raw)
        im=cv2.resize(im,(im.shape[1]//2,im.shape[0]//2),interpolation=cv2.INTER_AREA)
    return b''.join(out)
def dfl(b): c=zlib.compressobj(6,zlib.DEFLATED,-15); return c.compress(b)+c.flush()
def enc_geo(h,at):  # 259x259 float32, 259x259x4 uint8
    lo,hi=float(h.min()),float(h.max()); sc=max((hi-lo)/65535.0,1e-4); q=np.round((h-lo)/sc).astype(np.int32); q=np.clip(q,0,65535)
    d=q.copy(); d[:,1:]-=q[:,:-1]; d[1:,0]-=q[:-1,0]; d=(d&0xffff).astype(np.uint16); zz=np.concatenate([(d&255).astype(np.uint8).ravel(),(d>>8).astype(np.uint8).ravel()]).tobytes()
    zh=dfl(zz); za=dfl(np.ascontiguousarray(at.transpose(2,0,1)).tobytes()); return struct.pack('<4f2I',lo,sc,lo,hi,len(zh),len(za))+zh+za
class Pak:
    def __init__(s,name): s.p=os.path.join(OUT,'pak',name+'.pak'); os.makedirs(os.path.dirname(s.p),exist_ok=True); s.f=open(s.p+'.t','wb'); s.idx=[]; s.off=0
    def add(s,typ,L,x,y,b): s.f.write(b); s.idx.append((typ,L,x,y,s.off,len(b))); s.off+=len(b)
    def close(s): s.f.close(); np.save(s.p+'.idx.npy',np.array(s.idx,np.int64).reshape(-1,6)); os.replace(s.p+'.t',s.p)
# ---------------------------------------------------------------- swiss km tiles
@lru_cache(1)
def have(): return {k:{tuple(map(int,f.split('.')[0].split('-'))) for f in os.listdir(f'{RAW}/{k}') if f[0].isdigit() and not f.endswith('.t')} for k in('img08','img2','img01','dtm2','dsm2')}
def rd(p):
    import rasterio
    with rasterio.open(p) as d: a=d.read(); return a
@lru_cache(16)
def km_img01(e,n):
    a=rd(f'{RAW}/img01/{e}-{n}.tif')[:3].transpose(1,2,0); return a
def km_img(kind,e,n,px):
    try:
        if kind=='img01': a=km_img01(e,n)
        elif kind=='img08': a=cv2.imread(f'{RAW}/img08/{e}-{n}.jpg')[:,:,::-1]
        else: a=rd(f'{RAW}/img2/{e}-{n}.tif')[:3].transpose(1,2,0)
        if a.shape[0]!=px: a=cv2.resize(a,(px,px),interpolation=cv2.INTER_AREA if a.shape[0]>px else cv2.INTER_CUBIC)
        return a
    except Exception as ex: print('bad',kind,e,n,ex,flush=True); return None
def km_h(kind,e,n):
    try:
        a=np.load(f'{RAW}/dsm2/{e}-{n}.npy') if kind=='dsm2' else rd(f'{RAW}/dtm2/{e}-{n}.tif')[0].astype(np.float32)
        a=np.where((a<-50)|(a>4900),np.nan,a); return a if a.shape==(500,500) else cv2.resize(a,(500,500))
    except Exception as ex: print('bad',kind,e,n,ex,flush=True); return None
def ch_image(e0,n0,w,h,res,kinds,px):
    import clean_stands,clean_aprons; im,m=ch_image_raw(e0,n0,w,h,res,kinds,px); return (im if im is None else clean_stands.clean(clean_aprons.clean(im,e0,n0,w,h,res),e0,n0,w,h,res)),m
def ch_image_raw(e0,n0,w,h,res,kinds,px):
    """target raster: top-left = (e0, n0+h*res); returns img, mask. px = source pixels per km."""
    e1=e0+w*res; n1=n0+h*res; ke0,ke1=int((e0-20)//1000),int((e1+20)//1000); kn0,kn1=int((n0-20)//1000),int((n1+20)//1000)
    H=have(); W_=(ke1-ke0+1)*px; H_=(kn1-kn0+1)*px; M=None; V=None
    for e in range(ke0,ke1+1):
        for n in range(kn0,kn1+1):
            for k in kinds:
                if (e,n) in H[k]:
                    a=km_img(k,e,n,px)
                    if a is None: continue
                    if M is None: M=np.zeros((H_,W_,3),np.uint8); V=np.zeros((H_,W_),np.uint8)
                    x=(e-ke0)*px; y=(kn1-n)*px; M[y:y+px,x:x+px]=a; V[y:y+px,x:x+px]=255; break
    if M is None: return None,None
    sr=1000.0/px; k=res/sr; A=np.float64([[k,0,((e0+res/2)-ke0*1000)/sr-.5],[0,k,((kn1+1)*1000-(n1-res/2))/sr-.5]])
    f=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP
    return cv2.warpAffine(M,A,(w,h),flags=f,borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(V,A,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
def fmask(cm,res,m=70.0):
    if cm.min()>127: return np.ones(cm.shape+(1,),np.float32)
    d=cv2.distanceTransform((cm>127).astype(np.uint8),cv2.DIST_L2,3)*res; a=np.clip(d/m,0,1); return (a*a*(3-2*a)).astype(np.float32)[...,None]
def over(img,ci,cm,res): a=fmask(cm,res); return (img*(1-a)+ci*a+.5).astype(np.uint8)
# ---------------------------------------------------------------- generic warp
@lru_cache(8)
def tf(crs): return Transformer.from_crs(2056,crs,always_xy=True)
def maps(crs,e0,n1,w,h,res,gt,st=32,center=.5):
    """map arrays for cv2.remap : target px centre -> source px"""
    gw,gh=max(2,w//st+2),max(2,h//st+2); xs=e0+(np.arange(gw)*st+center)*res; ys=n1-(np.arange(gh)*st+center)*res; X,Y=np.meshgrid(xs,ys)
    U,V=tf(crs).transform(X.ravel(),Y.ravel()); U=np.array(U).reshape(X.shape); V=np.array(V).reshape(X.shape)
    c=(U-gt[0])/gt[1]-.5; r=(V-gt[2])/gt[3]-.5
    ii=(np.arange(w)/st).astype(np.float32); jj=(np.arange(h)/st).astype(np.float32); I,J=np.meshgrid(ii,jj)
    return cv2.remap(c.astype(np.float32),I,J,cv2.INTER_LINEAR), cv2.remap(r.astype(np.float32),I,J,cv2.INTER_LINEAR)
@lru_cache(1)
def fr_list():
    L=[]
    for f in os.listdir(RAW+'/fr'):
        m=re.match(r'([ods])_(\d+)_(\d+)_(\d+)_(\d+)\.(jpg|bil)$',f)
        if m: L.append((m[1],int(m[2]),int(m[3]),int(m[4]),int(m[5]),f'{RAW}/fr/{f}'))
    return L
def bounds2154(e0,n0,e1,n1):
    X=[e0,e1,e0,e1,(e0+e1)/2]; Y=[n0,n0,n1,n1,(n0+n1)/2]; U,V=tf(2154).transform(X,Y); return min(U),min(V),max(U),max(V)
@lru_cache(1)
def calib():
    p=RAW+'/calib.json'; return json.load(open(p)) if os.path.exists(p) else {}
def lut(name):
    c=calib().get(name); return None if c is None else np.array(c,np.uint8).reshape(3,256)
def apply_lut(a,name):
    l=lut(name)
    return a if l is None else np.dstack([l[i][a[...,i]] for i in range(3)])
def no_data(raw):
    """255 where the photo has data. Outside the coverage it is plain white with a ragged edge; white roofs are small and stay"""
    bad=(raw.min(2)>=247).astype(np.uint8); ok=np.full(bad.shape,255,np.uint8)
    if bad.mean()<.002: return ok
    n,lb,st,_=cv2.connectedComponentsWithStats(bad,connectivity=4); big=np.zeros(n,np.uint8); big[1:]=(st[1:,4]>40000)&(st[1:,4]>.5*st[1:,2]*st[1:,3]*.3); m=big[lb]
    if m.any(): ok[cv2.dilate(m,np.ones((15,15),np.uint8))>0]=0
    return ok
def deep_water(img,e0,n0,w,h,res):
    """the photos of large lakes come from different flights and end in mid-lake: from 30 to 110 m off the shore fade to one deep-water colour (only where the shore is more than 125 m away somewhere near). High (glacial) lakes keep their own."""
    gr=8.0; P=60; gw,gh=int(math.ceil(w*res/gr))+2*P,int(math.ceil(h*res/gr))+2*P; a0,b0=e0-P*gr,n0-P*gr; m=tlm(a0,b0,gw,gh,gr)['water']>127
    if not m.any(): return img
    z=dem30(a0,b0,gw,gh,gr); m=m.astype(np.uint8); m[z>700]=0; d=cv2.distanceTransform(cv2.copyMakeBorder(m,1,1,1,1,cv2.BORDER_REPLICATE),cv2.DIST_L2,5)[1:-1,1:-1]*gr
    if d.max()<30: return img
    lake=np.clip((cv2.dilate(d.astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(75,75)))-125)/65,0,1)      # rivers, however wide, keep the colour of the photo
    t=np.clip((d-30)/80,0,1).astype(np.float32)*1; t=t*t*(3-2*t)*lake; n1=n0+h*res; T1=b0+gh*gr
    A=np.float64([[res/gr,0,(e0+res/2-a0)/gr-.5],[0,res/gr,(T1-(n1-res/2))/gr-.5]]); t=cv2.warpAffine(t,A,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)[...,None]
    f=img.astype(np.float32); k=np.clip((f[...,1]-64)/24,0,1)*np.clip((f[...,1]/(f[...,0]+1)-1.35)*4,0,1); q=max(1,int(round(12/res)))|1; t*=1-cv2.blur(k,(q,q))[...,None]      # turquoise shallows stay
    return (f*(1-t)+np.float32(DEEP)*t+.5).astype(np.uint8)
DEEP=(12,46,64)
def fr_image(img,mask,e0,n0,w,h,res,sizes):
    import clean_aprons; r=fr_image_raw(img,mask,e0,n0,w,h,res,sizes)
    if r: img[:]=clean_aprons.clean(img,e0,n0,w,h,res)
    return r
def fr_image_raw(img,mask,e0,n0,w,h,res,sizes):
    """paint IGN blocks (coarse to fine) into img where mask==0 region allowed"""
    n1=n0+h*res; b=bounds2154(e0-20,n0-20,e0+w*res+20,n1+20); any_=False
    acc=np.zeros((h,w),np.uint8)
    for k,s,px,x,y,p in sorted([t for t in fr_list() if t[0]=='o' and t[1] in sizes],key=lambda t:-t[1]):
        if x>b[2] or x+s<b[0] or y>b[3] or y+s<b[1]: continue
        a=cv2.imread(p)
        if a is None: continue
        a=apply_lut(a[:,:,::-1],'fr'); raw=cv2.imread(p)
        ok=no_data(raw)
        f=res/(s/px)
        if f>1.5: r=int(round(f)); a=cv2.resize(a,(px//r,px//r),interpolation=cv2.INTER_AREA); ok=cv2.resize(ok,(px//r,px//r),interpolation=cv2.INTER_AREA); q=px//r
        else: q=px
        mx,my=maps(2154,e0,n1,w,h,res,(x,s/q,y+s,-s/q))
        inb=(mx>=-.5)&(mx<=q-.5)&(my>=-.5)&(my<=q-.5)
        if not inb.any(): continue
        t=cv2.remap(a,mx,my,cv2.INTER_CUBIC if f<1.2 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); o=cv2.remap(ok,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        g=inb&(o>200); img[g]=t[g]; acc[g]=255; any_=True
    if any_: mask[acc>0]=255
    return any_
PYR=lambda lv:360/(256*2**lv)
def fr_height(kind,e0,n0,w,h,res):
    """IGN heights. The service picks the nearest pixel of a lon/lat pyramid (level 15 = 4.8 m, level 16 = 2.4 m), which leaves steps on every slope. Put every sample back into
    its pyramid cell and interpolate from there: no steps, no blur."""
    n1=n0+h*res; b=bounds2154(e0-20,n0-20,e0+w*res+20,n1+20); O=np.full((h,w),np.nan,np.float32); G={}
    for t in fr_list():
        k,s,px,x,y,p=t
        if k!=kind or x>b[2] or x+s<b[0] or y>b[3] or y+s<b[1]: continue
        G.setdefault(16 if k=='s' and s/px<3 else 15,[]).append(t)
    for lv in sorted(G):
        q=PYR(lv); lo,la=tf(4326).transform([e0,e0+w*res]*2+[e0+w*res/2]*2,[n0,n0,n1,n1,n0,n1]); mg=8
        u0,u1=int((min(lo)+180)/q)-mg,int((max(lo)+180)/q)+mg; v0,v1=int((90-max(la))/q)-mg,int((90-min(la))/q)+mg; S=np.full((v1-v0+1,u1-u0+1),np.nan,np.float32)
        for k,s,px,x,y,p in sorted(G[lv],key=lambda t:-t[1]/t[2]):
            r=s/px; x0,x1=max(0,int((b[0]-x)/r)-12),min(px,int((b[2]-x)/r)+12); y0,y1=max(0,int((y+s-b[3])/r)-12),min(px,int((y+s-b[1])/r)+12)
            if x1<=x0 or y1<=y0: continue
            a=np.fromfile(p,np.float32).reshape(px,px)[y0:y1,x0:x1]; H,W=a.shape; st=32; gx,gy=np.arange(W//st+2)*st,np.arange(H//st+2)*st; X,Y=np.meshgrid(x+(x0+gx+.5)*r,y+s-(y0+gy+.5)*r)
            lo,la=TW4().transform(X.ravel(),Y.ravel()); U=(np.array(lo).reshape(X.shape)+180)/q-u0; V=(90-np.array(la).reshape(X.shape))/q-v0
            I,J=np.meshgrid((np.arange(W)/st).astype(np.float32),(np.arange(H)/st).astype(np.float32)); U=cv2.remap(U.astype(np.float32),I,J,cv2.INTER_LINEAR); V=cv2.remap(V.astype(np.float32),I,J,cv2.INTER_LINEAR)
            iu,iv=np.floor(U).astype(np.int32),np.floor(V).astype(np.int32); d=np.maximum(np.abs(U-iu-.5),np.abs(V-iv-.5)); g=(a>-50)&(a<4900)&(iu>=0)&(iv>=0)&(iu<S.shape[1])&(iv<S.shape[0])
            for m in (g&(d<=.47),g&(d<.4)): S[iv[m],iu[m]]=a[m]        # samples on a cell edge may belong to either neighbour: leave them out, prefer central ones
        if not np.isfinite(S).any(): continue
        for ax in (1,0,1):                                              # cells the server skipped (columns are 3.3 m wide, samples 4 m apart)
            l,r=np.roll(S,1,ax),np.roll(S,-1,ax); m=np.isnan(S)&np.isfinite(l)&np.isfinite(r); S[m]=(l[m]+r[m])*.5
        hole=~np.isfinite(S)
        for _ in range(3):                                              # and small leftovers inside the data
            v=np.isfinite(S); c=cv2.boxFilter(v.astype(np.float32),-1,(3,3),normalize=False,borderType=cv2.BORDER_CONSTANT); z=float(np.nanmean(S)); m=~v&(c>4.5); S[m]=(cv2.boxFilter(np.where(v,S-z,0).astype(np.float32),-1,(3,3),normalize=False,borderType=cv2.BORDER_CONSTANT)[m]/c[m])+z
        hole[[0,-1]]=False; hole[:,[0,-1]]=False; hy,hx=np.nonzero(hole&np.isfinite(S))
        for _ in range(30): n4=np.stack([S[hy,hx-1],S[hy,hx+1],S[hy-1,hx],S[hy+1,hx]]); m4=n4.mean(0); S[hy,hx]=np.where(np.isfinite(m4),m4,S[hy,hx])
        ok=np.isfinite(S); f=np.where(ok,S,0).astype(np.float32)
        if not ok.all():                                                # extend the edge a little so that the cubic kernel never sees a hole
            wt=cv2.blur(ok.astype(np.float32),(9,9)); f=np.where(ok,f,cv2.blur(f,(9,9))/np.maximum(wt,1e-6)).astype(np.float32)
        mx,my=maps(4326,e0,n1,w,h,res,(u0*q-180,q,90-v0*q,-q)); t=spline(f,mx,my); g=cv2.remap(ok.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderValue=0)>.99; O[g]=t[g]
    return O
@lru_cache(1)
def TW4(): return Transformer.from_crs(2154,4326,always_xy=True)
def spline(a,mx,my):
    """cubic B-spline interpolation: exact on slopes, no creases on the source grid (OpenCV's cubic has both)"""
    from scipy import ndimage; o=np.empty(mx.shape,np.float32); m=float(np.median(a)); c=ndimage.spline_filter(a.astype(np.float64)-m,3,output=np.float32,mode='nearest'); ndimage.map_coordinates(c,[my,mx],output=o,order=3,mode='nearest',prefilter=False); return o+m
def dem30(e0,n0,w,h,res):
    # 30 m posts: spline interpolation plus a light blur against the noise of the radar heights
    if res>=20: return dem30_raw(e0,n0,w,h,res)
    P=int(math.ceil(45/res)); a=dem30_raw(e0-P*res,n0-P*res,w+2*P,h+2*P,res); return cv2.GaussianBlur(a,(0,0),8/res,borderType=cv2.BORDER_REPLICATE)[P:-P,P:-P].copy()
def dem30_raw(e0,n0,w,h,res):
    n1=n0+h*res; lon,lat=tf(4326).transform([e0,e0+w*res,e0,e0+w*res],[n0,n0,n1,n1]); O=np.full((h,w),np.nan,np.float32); import rasterio
    from rasterio.windows import from_bounds
    for la in range(int(min(lat)-.01),int(max(lat)+.01)+1):
        for lo in range(int(min(lon)-.01),int(max(lon)+.01)+1):
            p=f'{RAW}/dem30/Copernicus_DSM_COG_10_N{la:02d}_00_E{lo:03d}_00_DEM.tif'
            if not os.path.exists(p): continue
            with rasterio.open(p) as d:
                pw=abs(d.transform.a); ph=abs(d.transform.e); L0,B0=max(min(lon)-.004,d.bounds.left),max(min(lat)-.004,d.bounds.bottom); L1,B1=min(max(lon)+.004,d.bounds.right),min(max(lat)+.004,d.bounds.top)
                if L1<=L0 or B1<=B0: continue
                c0=int((L0-d.bounds.left)/pw); c1=int(np.ceil((L1-d.bounds.left)/pw)); r0=int((d.bounds.top-B1)/ph); r1=int(np.ceil((d.bounds.top-B0)/ph)); a=d.read(1,window=((r0,r1),(c0,c1)))
                gt=(d.bounds.left+c0*pw,pw,d.bounds.top-r0*ph,-ph)
            mx,my=maps(4326,e0,n1,w,h,res,gt); H,W=a.shape; inb=(mx>=-1.01)&(mx<=W+.01)&(my>=-1.01)&(my<=H+.01)
            t=spline(a,mx,my); O[inb]=t[inb]
    return np.nan_to_num(O,nan=0.0)
@lru_cache(1)
def s2_list():
    import rasterio; from rasterio.warp import transform_bounds; L=[]
    for p in sorted(glob.glob(RAW+'/s2/*.tif')):
        with rasterio.open(p) as d: L.append((p,d.crs.to_epsg(),tuple(d.bounds)))
    rank={}
    if os.path.exists(ROOT+'/logs/fetch_far.log'):
        for l in open(ROOT+'/logs/fetch_far.log'):
            for i,m in enumerate(re.findall(r"'(S2\w+)'",l)): rank[m]=i
    return sorted(L,key=lambda t:-rank.get(os.path.basename(t[0])[:-4],0))   # best scene painted last
def s2_image(e0,n0,w,h,res):
    import rasterio; n1=n0+h*res; O=np.zeros((h,w,3),np.uint8); V=np.zeros((h,w),np.uint8)
    for p,crs,b in s2_list():
        X,Y=tf(crs).transform([e0,e0+w*res,e0,e0+w*res],[n0,n0,n1,n1]); x0,x1,y0,y1=min(X)-100,max(X)+100,min(Y)-100,max(Y)+100
        if x0>b[2] or x1<b[0] or y0>b[3] or y1<b[1]: continue
        with rasterio.open(p) as d:
            c0=max(0,int((x0-b[0])/10)); c1=min(d.width,int((x1-b[0])/10)+1); r0=max(0,int((b[3]-y1)/10)); r1=min(d.height,int((b[3]-y0)/10)+1)
            if c1<=c0 or r1<=r0: continue
            f=max(1,int(res/10))
            if (r1-r0)<f or (c1-c0)<f: continue
            a=d.read([1,2,3],window=((r0,r1),(c0,c1)),out_shape=(3,(r1-r0)//f,(c1-c0)//f)).transpose(1,2,0); sx=(c1-c0)*10/a.shape[1]; sy=(r1-r0)*10/a.shape[0]
        mx,my=maps(crs,e0,n1,w,h,res,(b[0]+c0*10,sx,b[3]-r0*10,-sy)); t=cv2.remap(a,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0)); g=t.max(2)>3
        if V.any():  # keep the darker (cloud-free) one where the new scene looks like cloud
            br=t.min(2).astype(np.int16); old=O.min(2).astype(np.int16); cloud=(V>0)&(br>150)&(br-old>60); cloud=cv2.dilate(cloud.astype(np.uint8),np.ones((15,15),np.uint8))>0; g&=~cloud
        O[g]=t[g]; V[g]=255
    return apply_lut(O,'s2'),V
def far_mosaic(e0,n0,w,h,res):
    z=9; R=20037508.342789244; s=2*R/2**z; n1=n0+h*res; mx,my=maps(3857,e0,n1,w,h,res,(-R,s/256,R,-s/256),st=8); x0,x1=int(mx.min()//256),int(mx.max()//256); y0,y1=int(my.min()//256),int(my.max()//256)
    I=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256,3),np.uint8); E=np.zeros(I.shape[:2],np.float32)
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            a=cv2.imread(f'{RAW}/far/i_{z}_{x}_{y}.jpg'); b=cv2.imread(f'{RAW}/far/h_{z}_{x}_{y}.png'); ys,xs=(y-y0)*256,(x-x0)*256
            if a is not None: I[ys:ys+256,xs:xs+256]=a[:,:,::-1]
            if b is not None: b=b[:,:,::-1].astype(np.float32); E[ys:ys+256,xs:xs+256]=b[...,0]*256+b[...,1]+b[...,2]/256-32768
    mx=mx-x0*256; my=my-y0*256
    return apply_lut(cv2.remap(I,mx,my,cv2.INTER_LINEAR),'far'), np.maximum(cv2.remap(E,mx,my,cv2.INTER_LINEAR),0)
# ---------------------------------------------------------------- vector masks
def read_layer(path,layer,box,cols=[],where=None):
    import pyogrio; return pyogrio.raw.read(path,layer=layer,bbox=box,columns=cols,where=where)
def raster(geoms,e0,n1,w,h,res,val=255,all_touched=False):
    import rasterio.features,affine
    if len(geoms)==0: return np.zeros((h,w),np.uint8)
    return rasterio.features.rasterize([(g,val) for g in geoms],out_shape=(h,w),transform=affine.Affine(res,0,e0,0,-res,n1),dtype=np.uint8,all_touched=all_touched)
def tlm(e0,n0,w,h,res):
    """returns dict of uint8 masks on the raster"""
    import shapely; T=glob.glob(VEC+'/tlm/**/*.gpkg',recursive=True); n1=n0+h*res; box=(e0,n0,e0+w*res,n1); M={}
    z=lambda: np.zeros((h,w),np.uint8)
    M['water']=z();M['rock']=z();M['forest']=z();M['ice']=z();M['paved']=z();M['build']=z()
    if T:
        _,_,g,f=read_layer(T[0],'tlm_bb_bodenbedeckung',box,['objektart']); G=shapely.force_2d(shapely.from_wkb(g)); a=f[0]
        s=lambda *k:[q for q,o in zip(G,a) if any(t in str(o).lower() for t in k)]
        M['water']=raster(s('gewaesser','gewässer'),e0,n1,w,h,res); M['rock']=np.maximum(raster(s('fels'),e0,n1,w,h,res),raster(s('lockergestein'),e0,n1,w,h,res,180)); M['forest']=raster(s('wald','gehoelz','gehölz','gebueschwald'),e0,n1,w,h,res); M['ice']=raster(s('gletscher'),e0,n1,w,h,res)
        _,_,g,f=read_layer(T[0],'tlm_strassen_strasse',box,['objektart','belagsart','kunstbaute']); 
        G=shapely.force_2d(shapely.from_wkb(g)); wd={'auto':12,'10m':10,'8m':8,'6m':6,'4m':4,'3m':3,'platz':8,'einfahrt':8,'ausfahrt':8}
        R=[]
        for q,o,b,kb in zip(G,f[0],f[1],f[2]):
            o=str(o).lower()
            if 'natur' in str(b).lower() or 'weg' in o or 'unnel' in str(kb) or 'verbindung' in o: continue
            R.append(shapely.buffer(q,next((v/2 for k,v in wd.items() if k in o),3),quad_segs=2))
        M['paved']=raster(R,e0,n1,w,h,res)
        _,_,g,f=read_layer(T[0],'tlm_bauten_verkehrsbaute_ply',box,['objektart']); G=shapely.force_2d(shapely.from_wkb(g)); M['paved']=np.maximum(M['paved'],raster([q for q,o in zip(G,f[0]) if any(k in str(o).lower() for k in('hartbelag','rollfeld','flugfeld','piste')) and 'gras' not in str(o).lower()],e0,n1,w,h,res))
    if T:
        _,_,g,f=read_layer(T[0],'tlm_bauten_gebaeude_footprint',box,[]); M['build']=raster(shapely.force_2d(shapely.from_wkb(g)),e0,n1,w,h,res,all_touched=True)
    for p,lay in ((VEC+'/fr_bat.gpkg','bld'),):
        if os.path.exists(p): _,_,g,f=read_layer(p,lay,box); M['build']=np.maximum(M['build'],raster(shapely.force_2d(shapely.from_wkb(g)),e0,n1,w,h,res,all_touched=True))
    p=VEC+'/fr_water.gpkg'
    if os.path.exists(p): _,_,g,f=read_layer(p,'water',box); M['water']=np.maximum(M['water'],raster(shapely.force_2d(shapely.from_wkb(g)),e0,n1,w,h,res))
    return close_lake_border(M,res)
# ---------------------------------------------------------------- block bake
def close_lake_border(M,res):
    # the Swiss and French lake outlines leave a thin gap along the border in the middle of the lake: fill narrow gaps far from any real shore
    W=(M['water']>127).astype(np.uint8)
    if not W.any() or W.all(): return M
    P=40; q=cv2.copyMakeBorder(W,P,P,P,P,cv2.BORDER_REPLICATE); K=lambda m:np.ones((max(3,int(m/res)|1),)*2,np.uint8); cl=cv2.morphologyEx(q,cv2.MORPH_CLOSE,K(45)); land=cv2.morphologyEx(1-q,cv2.MORPH_OPEN,K(45)); near=cv2.dilate(land,K(260)); f=(cl&(1-near))[P:-P,P:-P]
    M['water']=np.maximum(M['water'],f*255); return M
def smooth(h): return cv2.sepFilter2D(h,-1,np.float32([.25,.5,.25]),np.float32([.25,.5,.25]),borderType=cv2.BORDER_REPLICATE)
def feather(base,top,dist_px):
    v=~np.isnan(top)
    if not v.any(): return base,v
    if v.all(): return top,v
    d=cv2.distanceTransform(v.astype(np.uint8),cv2.DIST_L2,3); a=np.clip(d/dist_px,0,1); a=a*a*(3-2*a); return np.where(v,base*(1-a)+np.nan_to_num(top)*a,base).astype(np.float32),v
def exg(img): f=img.astype(np.float32); s=f.sum(2)+1; return (2*f[...,1]-f[...,0]-f[...,2])/s
def kmhas(e,n,k='img2'): return (int(e//1000),int(n//1000)) in have()[k]
MB=(2560,1080)
def want3(e,n):   # L3 tile centre (m) has 0.8 m sources?
    ek,nk=e/1000,n/1000
    if kmhas(e,n): return in_corridor(ek,nk)
    return math.hypot(ek-MB[0],nk-MB[1])<14.5 or math.hypot(ek-AP_GVA[0],nk-AP_GVA[1])<13 or near('fr',ek,nk,2.6)
def block(bx,by):
    """L7 block"""
    t0=time.time(); L7=tsize(7); e0,n0=tile_origin(7,bx,by); Mg=128.0
    name=f'b7_{bx}_{by}'; 
    if os.path.exists(os.path.join(OUT,'pak',name+'.pak')) and os.path.exists(f'{OUT}/mos/{bx}_{by}.npz'): return 0
    H=have(); kms=[(e,n) for e in range(int((e0-Mg)//1000),int((e0+L7+Mg)//1000)+1) for n in range(int((n0-Mg)//1000),int((n0+L7+Mg)//1000)+1)]
    ch=any(k in H['img2'] or k in H['dtm2'] for k in kms)
    b=bounds2154(e0,n0,e0+L7,n0+L7); fr=any(t[0]=='d' and not(t[3]>b[2] or t[3]+t[1]<b[0] or t[4]>b[3] or t[4]+t[1]<b[1]) for t in fr_list())
    pk=Pak(name); ox,oy=e0-Mg,n0-Mg; S=L7+2*Mg
    lv=4 if (ch or fr) else 5; full=all(k in H['dtm2'] for k in kms); import land as LD      # full: the Swiss surveys cover everything
    # ---- heights on composite grid (pixel centres) ----
    gr=2.0 if lv==4 else 5.0; gw=int(math.ceil((S+40)/gr)); go_e=math.floor((ox-20)/gr)*gr; go_n=math.floor((oy-20)/gr)*gr   # grid cell corners, aligned with km tiles
    base=dem30(go_e,go_n,gw,gw,gr); dsm=None; lump=None if full else LD.lumps(go_e,go_n,gw,gw,gr); base=base if lump is None else (base-lump).astype(np.float32); osm=None if full else LD.masks(go_e,go_n,gw,gw,gr); cv=np.zeros((gw,gw),bool); att={k:np.zeros((gw,gw),np.uint8) for k in('water','rock','forest','ice','paved','build')}
    if fr:
        f=fr_height('d',go_e,go_n,gw,gw,gr); base,v=feather(base,f,60); cv|=v
        if v.any(): 
            s=fr_height('s',go_e,go_n,gw,gw,gr); dsm=np.where(np.isnan(s),base,s)
    if ch:
        T=np.full((gw,gw),np.nan,np.float32); D=np.full((gw,gw),np.nan,np.float32); top=go_n+gw*gr
        for e,n in {(e,n) for e in range(int(go_e//1000),int((go_e+gw*gr)//1000)+1) for n in range(int(go_n//1000),int(top//1000)+1)}:
            x=int(round((e*1000-go_e)/gr)); y=int(round((top-(n+1)*1000)/gr)); xa,xb=max(0,x),min(gw,x+500); ya,yb=max(0,y),min(gw,y+500)
            if xb<=xa or yb<=ya: continue
            for k,A in(('dtm2',T),('dsm2',D)):
                if (e,n) in H[k]:
                    a=km_h(k,e,n)
                    if a is not None: A[ya:yb,xa:xb]=a[ya-y:yb-y,xa-x:xb-x]
        old=base; base,v=feather(base,T,20); cv|=v; dd=np.where(np.isnan(D)|~v,np.nan,D-np.nan_to_num(T)+base) if v.any() else D
        dsm=np.where(np.isnan(dd),dsm if dsm is not None else base,dd)
    if ch or fr:
        m=tlm(go_e,go_n,gw,gw,gr); 
        for k in m: att[k]=m[k]
    if osm:   # outside the surveys: mapped water, woods and buildings
        for k in('water','build'): att[k]=np.maximum(att[k],np.where(cv&(k=='water')&bool(ch),0,osm[k]).astype(np.uint8))
        att['forest']=np.where(cv,att['forest'],np.maximum(att['forest'],osm['forest'])).astype(np.uint8)
        import runway_paint as RP; att['paved']=np.maximum(np.maximum(att['paved'],np.where(cv,0,(LD.roads(go_e,go_n,gw,gw,gr)>.35)*255).astype(np.uint8)),RP.pavement(go_e,go_n,gw,gw,gr,'all'))
    import runway_paint as RP; base=RP.level(base.astype(np.float32),go_e,go_n+gw*gr,gw,gw,gr)
    # ---- imagery ----
    res=BASE*(1<<lv)/512; w=int(round(S/res)); img,mk=s2_image(ox,oy,w,w,res)
    if lv>=5 and (mk==0).any():
        fi,_=far_mosaic(ox,oy,w,w,res); img[mk==0]=fi[mk==0]
    def layers(img):
        if fr: m2=np.zeros((w,w),np.uint8); fr_image(img,m2,ox,oy,w,w,res,(6400,))
        if ch:
            ci,cm=ch_image(ox,oy,w,w,res,('img2','img08'),500)
            if ci is not None: img=over(img,ci,cm,res)
        if ch or fr: img=deep_water(img,ox,oy,w,w,res)
        import runway_paint as RP; return RP.paint(img,ox,oy,w,w,res)
    gro=None if full else LD.groves(img,ox,oy,w,w,res)
    imgF=None if full else cv2.resize(layers(LD.paint(img,ox,oy,w,w,res,False)),(w>>(6-lv),w>>(6-lv)),interpolation=cv2.INTER_AREA)   # levels 6+ are seen from where buildings are not drawn in 3D: the picture keeps its roofs
    if not full: img=LD.paint(img,ox,oy,w,w,res)
    img=layers(img); import runway_paint as RP
    imgs={lv:img}
    n3=1<<(7-3); w3=[(i,j) for i in range(n3) for j in range(n3) if want3(e0+(i+.5)*tsize(3),n0+(j+.5)*tsize(3))] if lv==4 else []
    if w3:
        w8=w*2; i3=cv2.resize(img,(w8,w8),interpolation=cv2.INTER_CUBIC)
        if fr: m2=np.zeros((w8,w8),np.uint8); fr_image(i3,m2,ox,oy,w8,w8,res/2,(3200,1600))
        if ch:
            ci,cm=ch_image(ox,oy,w8,w8,res/2,('img08',),1250)
            if ci is not None: i3=over(i3,ci,cm,res/2)
        i3=RP.paint(deep_water(i3,ox,oy,w8,w8,res/2),ox,oy,w8,w8,res/2); imgs[3]=i3; imgs[4]=cv2.resize(i3,(w,w),interpolation=cv2.INTER_AREA)
    for L in range(lv+1,8): imgs[L]=imgF if L==6 and imgF is not None else cv2.resize(imgs[L-1],(w>>(L-lv),w>>(L-lv)),interpolation=cv2.INTER_AREA)
    for L in sorted(imgs):
        r=BASE*(1<<L)/512; m=int(round(Mg/r)); N=1<<(7-L); A=imgs[L]; Hh=A.shape[0]
        for i in range(N):
            for j in range(N):
                if L==3 and (i,j) not in w3: continue
                x=m+i*512-8; y=Hh-(m+(j+1)*512)-8
                pk.add(0,L,(bx<<(7-L))+i,(by<<(7-L))+j,enc_img(A[y:y+528,x:x+528]))
    # ---- attributes ----
    top=go_n+gw*gr
    ig=cv2.warpAffine(imgs[lv],np.float64([[gr/res,0,(go_e+gr/2-ox)/res-.5],[0,gr/res,((oy+S)-(top-gr/2))/res-.5]]),(gw,gw),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    warp=lambda q:cv2.warpAffine(q,np.float64([[gr/res,0,(go_e+gr/2-ox)/res-.5],[0,gr/res,((oy+S)-(top-gr/2))/res-.5]]),(gw,gw),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    can=np.zeros((gw,gw),np.float32)
    if dsm is not None:
        c=np.clip(dsm-base,0,60).astype(np.float32); c=cv2.medianBlur(c,3); g=exg(ig); bd=cv2.dilate(att['build'],np.ones((3,3),np.uint8))>0; fo=att['forest']>0
        can=np.where((c>2.2)&~bd&(att['water']==0)&(fo|(g>0.03)),c,0).astype(np.float32); can=np.where((c>48)&~fo,0,can)
        if fr and not ch: can=np.where((c>2.2)&(g>0.02)&~bd&(att['water']==0),c,0).astype(np.float32)
    if osm: can=np.where(~cv&(att['water']==0)&(cv2.dilate(att['paved'],np.ones((3,3),np.uint8))==0),np.maximum(can,LD.canopy(osm,go_e,go_n,gw,gw,gr,warp(gro))),can).astype(np.float32)
    f=ig.astype(np.float32); sat=(f.max(2)-f.min(2))/(f.max(2)+1); gx,gy=np.gradient(base,gr); slope=np.hypot(gx,gy)
    rk=att['rock'].astype(np.float32)
    if not ch: rk=np.maximum(rk,255*np.clip((slope-.7)*2,0,1)*np.clip((.02-exg(ig))*30,0,1))
    import clean_aprons; ya=clean_aprons.pavement(go_e,go_n,gw,gw,gr); att['paved']=np.maximum(att['paved'],ya); can=np.where(ya>127,0,can)                       # freight yards beside the aprons: concrete, no grass
    A=np.dstack([np.clip(can*4,0,255),att['water'].astype(np.float32),rk,np.maximum(att['paved'],att['build']).astype(np.float32)]).astype(np.float32)
    # ---- height tiles ----
    glv=lv; 
    def grid(L,src,interp):
        sp=tsize(L)/256; n=int(round(L7/sp))+3; x0=(e0-sp-go_e)/gr-.5; y0=(top-(n0+L7+sp))/gr-.5   # vertex grid, row 0 = north
        s=src
        if sp/gr>1.2: s=cv2.GaussianBlur(src,(0,0),sp/gr*.42)
        return cv2.warpAffine(s,np.float64([[sp/gr,0,x0],[0,sp/gr,y0]]),(n,n),flags=interp|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    lvls=([3] if w3 else [])+list(range(glv,8))
    for L in lvls:
        hh=grid(L,base.astype(np.float32),cv2.INTER_CUBIC); aa=np.clip(grid(L,A,cv2.INTER_LINEAR),0,255).astype(np.uint8); N=1<<(7-L); R=hh.shape[0]
        for i in range(N):
            for j in range(N):
                if L==3 and (i,j) not in w3: continue
                x=i*256; y=R-3-(j+1)*256; pk.add(1,L,(bx<<(7-L))+i,(by<<(7-L))+j,enc_geo(hh[y:y+259,x:x+259],aa[y:y+259,x:x+259]))
    pk.close()
    # ---- mosaic inputs for upper levels ----
    r7=BASE*128/512; m=int(round(Mg/r7)); A7=imgs[7]; os.makedirs(OUT+'/mos',exist_ok=True); hh=grid(7,base.astype(np.float32),cv2.INTER_LINEAR); aa=np.clip(grid(7,A,cv2.INTER_LINEAR),0,255).astype(np.uint8)
    np.savez(f'{OUT}/mos/{bx}_{by}.npz',img=A7[m:m+512,m:m+512],h=hh[1:258,1:258],a=aa[1:258,1:258])
    return time.time()-t0
def fine(bx,by):
    """L5 block (1638 m): L2 imagery (0.4 m) and, at airports, L1/L0 from the 0.1 m originals"""
    name=f'f5_{bx}_{by}'
    if os.path.exists(os.path.join(OUT,'pak',name+'.pak')): return 0
    e0,n0=tile_origin(5,bx,by); T=tsize(5); ec,nc=(e0+T/2)/1000,(n0+T/2)/1000; H=have()
    kms=[(e,n) for e in range(int(e0//1000),int((e0+T)//1000)+1) for n in range(int(n0//1000),int((n0+T)//1000)+1)]; ch=any(k in H['img2'] for k in kms)
    ap=ch and any(k in H['img01'] for k in kms); fr=math.hypot(ec-AP_GVA[0],nc-AP_GVA[1])<14.5 or near('fr',ec,nc,2.4)
    if not (in_fine(ec,nc) and (ch or fr)): return 0
    pk=Pak(name); t0=time.time(); res=.4; M=32; w=int(round(T/res))+2*M; ox,oy=e0-M*res,n0-M*res
    img=np.zeros((w,w,3),np.uint8); mk=np.zeros((w,w),np.uint8)
    if fr: fr_image(img,mk,ox,oy,w,w,res,(1600,))
    if ch:
        ci,cm=ch_image(ox,oy,w,w,res,('img08','img2'),2500)
        if ci is not None: img=over(img,ci,cm,res) if fr else ci; mk[cm>127]=255
    img=deep_water(img,ox,oy,w,w,res)
    for i in range(8):
        for j in range(8):
            x=M+i*512-8; y=w-(M+(j+1)*512)-8
            if mk[y:y+528,x:x+528].min()==0: continue
            pk.add(0,2,(bx<<3)+i,(by<<3)+j,enc_img(img[y:y+528,x:x+528]))
    if ap or (fr and (math.hypot(ec-AP_GVA[0],nc-AP_GVA[1])<4.5 or near('fr',ec,nc,1.6))):   # 0.2 / 0.1 m per L3 sub-tile
        for i in range(4):
            for j in range(4):
                a0,b0=tile_origin(3,(bx<<2)+i,(by<<2)+j); s=tsize(3); M1=32; r=.1; w1=int(round(s/r))+2*M1; q0,q1=a0-M1*r,b0-M1*r; im=np.zeros((w1,w1,3),np.uint8); mm=np.zeros((w1,w1),np.uint8)
                if fr: fr_image(im,mm,q0,q1,w1,w1,r,(800,))
                if ap:
                    ci,cm=ch_image(q0,q1,w1,w1,r,('img01',),10000)
                    if ci is not None: g=cm>127; im[g]=ci[g]; mm[g]=255
                if not mm.any(): continue
                im=deep_water(im,q0,q1,w1,w1,r)
                i2=cv2.resize(im,(w1//2,w1//2),interpolation=cv2.INTER_AREA); m2=cv2.resize(mm,(w1//2,w1//2),interpolation=cv2.INTER_NEAREST)
                for L,A,V,m in((1,i2,m2,16),(0,im,mm,32)):
                    N=1<<(3-L); 
                    for p in range(N):
                        for q in range(N):
                            x=m+p*512-8; y=A.shape[0]-(m+(q+1)*512)-8
                            if V[y:y+528,x:x+528].min()==0: continue
                            if L==0 and not l0_wanted(a0+(p+.5)*tsize(0),b0+(q+.5)*tsize(0)): continue
                            pk.add(0,L,(((bx<<2)+i)<<(3-L))+p,(((by<<2)+j)<<(3-L))+q,enc_img(A[y:y+528,x:x+528]))
    pk.close(); return time.time()-t0
def painted(bx,by):
    """L5 block (1638 m) around an airport without a free photo: satellite picture with the runway drawn on it, L5 to L1"""
    import runway_paint as RP; name=f'a5_{bx}_{by}'; t0=time.time()
    if os.path.exists(os.path.join(OUT,'pak',name+'.pak')): return 0
    e0,n0=tile_origin(5,bx,by); T=tsize(5); H=have(); pk=Pak(name)
    b7=[(e,n) for e in range(int((e0-T*4)//1000),int((e0+T*5)//1000)+1) for n in range(int((n0-T*4)//1000),int((n0+T*5)//1000)+1)]
    def comp(ox,oy,w,res):
        import land as LD; im,_=s2_image(ox,oy,w,w,res); im=LD.paint(im,ox,oy,w,w,res); fr_image(im,np.zeros((w,w),np.uint8),ox,oy,w,w,res,(6400,))
        ci,cm=ch_image(ox,oy,w,w,res,('img2',),500)
        if ci is not None: im=over(im,ci,cm,res)
        return RP.paint(deep_water(im,ox,oy,w,w,res),ox,oy,w,w,res)
    M=64; res=.4; w=int(round(T/res))+2*M; im=comp(e0-M*res,n0-M*res,w,res)
    for L in (2,3,4,5):
        k=1<<(L-2); m=M//k; N=1<<(5-L)
        for i in range(N):
            for j in range(N): x=m+i*512-8; y=im.shape[0]-(m+(j+1)*512)-8; pk.add(0,L,(bx<<(5-L))+i,(by<<(5-L))+j,enc_img(im[y:y+528,x:x+528]))
        if L<5: im=cv2.resize(im,(im.shape[1]//2,)*2,interpolation=cv2.INTER_AREA)
    for i in range(4):
        for j in range(4):
            s=tsize(3); a0,b0=e0+i*s,n0+j*s; q=[(x,y) for x in range(4) for y in range(4) if near('paint',(a0+(x+.5)*s/4)/1000,(b0+(y+.5)*s/4)/1000,.11)]
            if not q: continue
            w1=2048+32; c=comp(a0-16*.2,b0-16*.2,w1,.2)
            for x,y in q: u=16+x*512-8; v=w1-(16+(y+1)*512)-8; pk.add(0,1,(((bx<<2)+i)<<2)+x,(((by<<2)+j)<<2)+y,enc_img(c[v:v+528,u:u+528]))
    pk.close(); return time.time()-t0
def l0_wanted(e,n):
    ek,nk=e/1000,n/1000; return segd(ek,nk,2495.7,1119.7,2499.4,1123.6)<1.1 or (abs(ek-2684)<3 and abs(nk-1257.5)<3) or (abs(ek-2591.5)<1.6 and abs(nk-1118.6)<.5) or near('ch',ek,nk,.3) or near('fr',ek,nk,.3)
def run(a): 
    try: return a,{'b':block,'f':fine,'a':painted}[a[0]](a[1],a[2]),None
    except Exception as ex: import traceback; return a,-1,traceback.format_exc()
