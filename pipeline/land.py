"""OpenStreetMap land data for the area outside the Swiss surveys (raw/vec/land_*.gpkg, bld2_*.gpkg): water, forest, buildings and roads for the block baker (bake.py)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *; import cv2, glob, shapely, pyogrio
from functools import lru_cache
VEC=RAW+'/vec'
@lru_cache(64)
def info(p,lay): return tuple(pyogrio.read_info(p,layer=lay,force_total_bounds=True)['total_bounds'])
def read(pat,lay,box,cols):
    G=[];F=[]
    for p in sorted(glob.glob(f'{VEC}/{pat}')):
        t=info(p,lay)
        if t[0]>box[2] or t[2]<box[0] or t[1]>box[3] or t[3]<box[1]: continue
        _,_,g,f=pyogrio.raw.read(p,layer=lay,columns=cols,bbox=box)
        if len(g): G.append(shapely.from_wkb(g)); F.append(f)
    if not G: return np.zeros(0,object),[np.zeros(0) for _ in cols]
    return np.concatenate(G),[np.concatenate([f[i] for f in F]) for i in range(len(cols))]
def rast(G,e0,n1,w,h,res,val=255,touch=False):
    from rasterio import features; from rasterio.transform import from_origin
    G=[g for g in G if g is not None and not g.is_empty]
    if not len(G): return np.zeros((h,w),np.uint8)
    return features.rasterize([(g,val) for g in G],out_shape=(h,w),transform=from_origin(e0,n1,res,res),fill=0,all_touched=touch,dtype=np.uint8)
@lru_cache(3)
def masks(e0,n0,w,h,res,buildings=True,big=0):
    n1=n0+h*res; box=(e0,n0,e0+w*res,n1); M={}
    for k in('water','forest'): G,_=read('land_*.gpkg',k,box,[]); M[k]=rast(G,e0,n1,w,h,res)
    M['forest'][M['water']>0]=0
    if buildings:
        G,_=read('bld2_*.gpkg','bld',box,[]); 
        if big and len(G): G=G[shapely.area(G)>big]
        M['build']=rast(G,e0,n1,w,h,res,touch=res<=6)
    return M
def roads(e0,n0,w,h,res):
    """coverage 0..1 of asphalt (and rails) on the raster"""
    n1=n0+h*res; G,f=read('land_*.gpkg','road',(e0-15,n0-15,e0+w*res+15,n1+15),['w','cls']); k=2 if res>1 else 1; A=np.zeros((h*k,w*k),np.uint8); r=res/k
    if not len(G): return np.zeros((h,w),np.float32)
    o=np.argsort(f[0],kind='stable')
    for i in o:
        v=150 if f[1][i] in('residential','living_street') else 130 if f[1][i]=='rail' else 215; t=max(1,int(round(f[0][i]/r)))
        for q in shapely.get_parts(G[i]):
            c=np.asarray(q.coords)[:,:2]; p=np.round(((np.column_stack([(c[:,0]-e0)/r,(n1-c[:,1])/r]))-.5)*16).astype(np.int32); cv2.polylines(A,[p],False,v,t,cv2.LINE_AA,4)
    return cv2.resize(A,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def gblur(x,s):
    """gaussian blur; wide ones are done on a reduced picture"""
    k=int(s/2.5)
    if k<2: return cv2.GaussianBlur(x,(0,0),s)
    h,w=x.shape[:2]; y=cv2.resize(x,(max(1,-(-w//k)),max(1,-(-h//k))),interpolation=cv2.INTER_AREA); f=w/y.shape[1]; return cv2.resize(cv2.GaussianBlur(y,(0,0),max(.3,math.sqrt(max(s*s-f*f/6,.1))/f)),(w,h),interpolation=cv2.INTER_LINEAR)
def sharpen(img,M,res):
    """the 10 m satellite picture smears colours over the edges of woods and lakes: each side is continued up to the mapped edge"""
    fo,wa=M['forest']>0,M['water']>0; o=img.astype(np.float32); r=max(1,int(round(9/res))); K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2); s=14/res
    for c in(fo&~wa,wa,~fo&~wa):
        if not c.any() or c.all(): continue
        inn=cv2.erode(c.astype(np.uint8),K,borderType=cv2.BORDER_REPLICATE); z=c&(inn==0)
        if not z.any(): continue
        v=inn.astype(np.float32); d=gblur(v,s); q=gblur(img.astype(np.float32)*v[...,None],s)/np.maximum(d,1e-4)[...,None]; u=z&(d>.015); o[u]=q[u]
    return np.clip(o+.5,0,255).astype(np.uint8)
def colours(im,res):
    """the 10 m picture has more colour noise than detail: smooth the hue, limit the saturation (green keeps most of it), lift crushed shadows"""
    f=im.astype(np.float32); Y=f@np.float32([.3,.59,.11]); C=f-Y[...,None]; C=gblur(C,max(.6,13/res)); g=C[...,1]-(C[...,0]+C[...,2])*.5; m=np.abs(C).max(2); lim=np.where(g>0,np.minimum(34,Y*.42),np.minimum(17,Y*.2))
    C*=(lim*np.tanh(m/np.maximum(lim,1))/np.maximum(m,1))[...,None]; Y=np.where(Y<62,62-(62-Y)*.55,Y); Y=np.where(Y>150,150+(Y-150)*.55,Y); return Y[...,None]+C
def groves(img,e0,n0,w,h,res):
    """0..1: small dark green spots of the 10 m picture in open country that no map knows: trees, hedges, gardens. The trees stand there in 3D, so the ground under them gets the colour of the field around."""
    key=(e0,n0,w,h,res)
    if _gro.get('k')==key: return _gro['v']
    M=masks(e0,n0,w,h,res,True); f=img.astype(np.float32); Y=cv2.GaussianBlur(f@np.float32([.3,.59,.11]),(0,0),max(.6,5/res)); fo=(M['forest']>0)|(M['water']>0); s=30/res
    v=(~fo).astype(np.float32); D=gblur(v,s*2); Yf=np.where(fo,gblur(Y*v,s*2)/np.maximum(D,.02),Y).astype(np.float32); k=max(1,int(round(8/res))); y=cv2.resize(Yf,(max(1,w//k),max(1,h//k)),interpolation=cv2.INTER_AREA); r=w/y.shape[1]*res
    c=cv2.morphologyEx(y,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(95/r)|1,)*2)); c=cv2.resize(cv2.GaussianBlur(c,(0,0),1.5),(w,h),interpolation=cv2.INTER_LINEAR); C=cv2.GaussianBlur(f,(0,0),max(.6,6/res)); g=(2*C[...,1]-C[...,0]-C[...,2])/(C.sum(2)+1)
    t=np.clip(((c-Y)/(c+8)-.17)*7,0,1)*np.clip((g-.004)*45,0,1)*np.clip((92-Y)/14,0,1); F=cv2.erode((M['forest']>0).astype(np.uint8),np.ones((2*max(1,int(12/res))+1,)*2,np.uint8))>0
    if F.sum()*res*res>4e4:      # scrub and woods missing on the map: as dark and as green as the mapped woods of this block
        yf,sf,gf=float(np.median(Y[F])),float(min(np.std(Y[F]),9)),float(np.median(g[F])); d=np.clip((yf+.7*sf+4-Y)/5,0,1)*np.clip((g-gf+.022)*70,0,1)*np.clip((Y-yf+2.6*sf+6)/5,0,1)*(M['build']==0); d=np.clip(gblur(d.astype(np.float32),11/res)*2.4-1.0,0,1); t=np.maximum(t,d)
    t[fo]=0; _gro.update(k=key,v=t.astype(np.float32)); return _gro['v']
_gro={}
def small(b,res):
    """distance (m) to the next house (footprint under 900 m2): gardens belong to houses, not to terminals and halls"""
    n,lab,st,_=cv2.connectedComponentsWithStats(b.astype(np.uint8),connectivity=4); k=st[:,cv2.CC_STAT_AREA]*res*res<900; k[0]=False; s=k[lab]
    return cv2.distanceTransform((~s).astype(np.uint8),cv2.DIST_L2,3)*res if s.any() else np.full(b.shape,1e6,np.float32)
def paint(img,e0,n0,w,h,res,near=True):
    """satellite picture + mapped edges + roads. near=True: for tiles seen from close by, where the buildings stand in 3D: their smeared roofs are taken out of the ground"""
    M=masks(e0,n0,w,h,res,near); o=sharpen(img,M,res); im=np.where((M['water']>0)[...,None],o,colours(o,res)).astype(np.float32); a=roads(e0,n0,w,h,res); G,_=read('ext_*.gpkg','parking',(e0,n0,e0+w*res,n0+h*res),[]); pk=rast(G,e0,n0+h*res,w,h,res)>0
    fo,wa=M['forest']>0,M['water']>0; land=~fo&~wa; N=lambda c,k:noise(e0,n0,w,h,res,c,k)
    if near:
        t=cv2.dilate(groves(img,e0,n0,w,h,res),np.ones((2*max(1,int(round(6/res)))+1,)*2,np.uint8))*land; v=(land*(1-t)).astype(np.float32); sg=34/res; D=gblur(v,sg); q=gblur(im*v[...,None],sg)/np.maximum(D,1e-3)[...,None]; t=(gblur(t,3/res)*np.clip(D*8,0,1))[...,None]*.85; im=im*(1-t)+q*t
        b=M['build']>0
        if b.any():
            d=cv2.distanceTransform((~b).astype(np.uint8),cv2.DIST_L2,3)*res; z=(d<11)&land; v=(land&~z).astype(np.float32); s=26/res; D=gblur(v,s); q=gblur(im*v[...,None],s)/np.maximum(D,1e-4)[...,None]; dens=gblur(b.astype(np.float32),45/res); u=np.clip(D*14,0,1)*np.clip(1.25-dens*2.4,0,1)
            yard=np.float32([104,102,97])*(1+.22*N(5,31))[...,None]; q=q*u[...,None]+yard*(1-u[...,None]); gr=np.clip((N(13,32)+N(27,33)*.7-.02+(.16-dens)*1.2)*7,0,1)*np.clip(1.1-dens*2.2,0,.8)*np.clip((30-small(b,res))/6,0,1); q=q*(1-gr[...,None])+np.float32([74,88,52])*(1+.35*N(4.5,34))[...,None]*gr[...,None]
            t=np.clip((13-d)/5,0,1)*land; im=im*(1-t[...,None])+q*t[...,None]
        # what a 10 m picture cannot show: structure of the ground of a few metres
        t=(N(3.2,35)*.5+N(7.5,36)*.6+N(17,37)*.45)*np.where(fo,.10,.17); im=im*(1+np.where(wa,0,t))[...,None]
    if pk.any():
        t=gblur((pk&land).astype(np.float32),.6)[...,None]; c=np.float32([99,99,101])*(1+.12*N(9,38)+.35*np.clip(N(4.6,39)-.22,0,1)*4*(.5 if near else 0))[...,None]; im=im*(1-t)+c*t
    if a.max()>0:
        l=gblur(im.mean(2),60/res); c=np.clip(l*.35+68,72,132)[...,None]*np.float32([1.01,1,.98]); im=im*(1-a[...,None])+c*a[...,None]
    return np.clip(im+.5,0,255).astype(np.uint8)
def noise(e0,n0,w,h,res,cell,seed):
    from runway_paint import noise as N; return N(e0,n0+h*res,w,h,res,cell,seed)
def canopy(M,e0,n0,w,h,res,gro=None):
    """tree height (m): mapped woods, rows of trees and single trees, and gardens around houses"""
    f=M['forest']>0; N=lambda c,k:noise(e0,n0,w,h,res,c,k); t=np.clip(15+N(70,11)*9+N(9,12)*7,7,26); t=np.where((N(23,13)+N(11,14)*.6)>.62,t*.45,t); o=np.where(f,t,0).astype(np.float32); box=(e0,n0,e0+w*res,n0+h*res); n1=box[3]
    G,_=read('ext_*.gpkg','row',box,[]); L=[np.round((np.column_stack([(c[:,0]-e0)/res,(n1-c[:,1])/res])-.5)*16).astype(np.int32) for c in (shapely.get_coordinates(g) for g in G)]
    if L: r=np.zeros((h,w),np.uint8); cv2.polylines(r,L,False,255,1,cv2.LINE_8,4); o=np.maximum(o,np.where(r>0,9+N(15,15)*7,0))
    G,_=read('ext_*.gpkg','tree',box,[])
    if len(G):
        c=shapely.get_coordinates(G); x=((c[:,0]-e0)/res).astype(int); y=((n1-c[:,1])/res).astype(int); m=(x>=0)&(y>=0)&(x<w)&(y<h); q=N(8,16)*6+8.5; o[y[m],x[m]]=np.maximum(o[y[m],x[m]],q[y[m],x[m]])
    b=M['build']>0
    if b.any():
        d=cv2.distanceTransform((~b).astype(np.uint8),cv2.DIST_L2,3)*res; dens=gblur(b.astype(np.float32),45/res); g=(d>res*.9)&(small(b,res)<26)&(o==0)&(N(max(6,res*1.3),17)>.33+dens*.5); o=np.where(g,5+(N(8,18)+.5)*6,o)
    if gro is not None: g=(o==0)&(gro>.3+.5*(N(max(7,res*1.3),18)+.25)); o=np.where(g,6.5+(N(9,19)+.35)*9*np.clip(gro,.5,1),o)
    return np.where(b|(M['water']>0),0,o).astype(np.float32)
def lumps(e0,n0,w,h,res):
    """The radar heights (Copernicus DSM) contain large buildings and woods. Returns what to subtract: in flat country everything narrower than ~280 m that stands on mapped buildings or woods, elsewhere part of the canopy height."""
    from bake import dem30_raw
    r=15.; m=60; x0=math.floor(e0/r)-m; y0=math.floor(n0/r)-m; W=int(math.ceil((e0+w*res)/r))+m-x0; H=int(math.ceil((n0+h*res)/r))+m-y0; E0,N0=x0*r,y0*r
    M=masks(E0,N0,W,H,r,True,250); g=(M['forest']>0)|(M['build']>0)
    if not g.any(): return None
    a=dem30_raw(E0,N0,W,H,r).astype(np.float32); el=lambda d:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(d/r)|1,)*2); op=cv2.morphologyEx(a,cv2.MORPH_OPEN,el(285)); rel=cv2.dilate(op,el(620))-cv2.erode(op,el(620)); k=cv2.GaussianBlur(np.clip((36-rel)/20,0,1).astype(np.float32),(0,0),6)
    gate=cv2.GaussianBlur(cv2.dilate(g.astype(np.uint8),el(75)).astype(np.float32),(0,0),1.2); fo=cv2.GaussianBlur((M['forest']>0).astype(np.float32),(0,0),1.6); c=np.maximum((a-op)*k*gate,8*np.clip(fo*1.6-.6,0,1)); c[M['water']>0]=0; c=cv2.GaussianBlur(c,(0,0),.8)
    top=(y0+H)*r; A=np.float64([[res/r,0,(e0+res/2-E0)/r-.5],[0,res/r,(top-(n0+h*res-res/2))/r-.5]]); return cv2.warpAffine(c,A,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
