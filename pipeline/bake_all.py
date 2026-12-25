"""calib | blocks | fine | upper | index    (bake driver)"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); import bake as B; from bake import *; from concurrent.futures import ProcessPoolExecutor,as_completed; import random
NP=int(os.environ.get('NP','16'))
def match(src,dst,keep=.12):
    L=[]
    for c in range(3):
        a=np.bincount(src[:,c],minlength=256).cumsum().astype(float); b=np.bincount(dst[:,c],minlength=256).cumsum().astype(float); a/=a[-1]; b/=b[-1]
        x=np.interp(a,b+np.arange(256)*1e-9,np.arange(256)); lo,hi=np.searchsorted(a,.004),np.searchsorted(a,.985)   # extrapolate the tails with the slope of the body
        x[:lo]=x[lo]*np.arange(lo)/max(lo,1); k=(255-x[hi])/max(255-hi,1); x[hi:]=x[hi]+(np.arange(hi,256)-hi)*k
        x=cv2.GaussianBlur(x.reshape(1,-1).astype(np.float32),(0,0),4,borderType=cv2.BORDER_REPLICATE).ravel(); x=(1-keep)*x+keep*np.arange(256); L+=np.clip(np.maximum.accumulate(x)+.5,0,255).astype(int).tolist()
    return L
def calib():
    if os.path.exists(RAW+'/calib.json'): os.remove(RAW+'/calib.json')
    B.calib.cache_clear(); H=have(); rnd=random.Random(5); C={}
    K=[k for k in H['img2'] if all((k[0]+a,k[1]+b) in H['img2'] for a in(-3,0,3) for b in(-3,0,3)) ]; rnd.shuffle(K); S=[];D=[]
    for e,n in K[:90]:
        ci,m=ch_image(e*1000-2000,n*1000-2000,400,400,10,('img2',),100); si,v=s2_image(e*1000-2000,n*1000-2000,400,400,10); g=(m>250)&(v>0)&(ci.min(2)<225)&(si.min(2)<225); S.append(si[g]);D.append(ci[g])
    C['s2']=match(np.vstack(S),np.vstack(D)); S=[];D=[]
    F=[t for t in fr_list() if t[0]=='o' and t[1]==6400]; rnd.shuffle(F)
    it=Transformer.from_crs(2154,2056,always_xy=True); 
    for t in F:
        e,n=it.transform(t[3]+3200,t[4]+3200)
        if sum((int(e//1000)+a,int(n//1000)+b) in H['img2'] for a in(-3,0,3) for b in(-3,0,3))<3: continue
        o=np.zeros((640,640,3),np.uint8); m=np.zeros((640,640),np.uint8); fr_image(o,m,e-3200,n-3200,640,640,10,(6400,)); ci,cm=ch_image(e-3200,n-3200,640,640,10,('img2',),100)
        if ci is None: continue
        g=(m>0)&(cm>250)&(ci.min(2)<235)&(o.min(2)<235); S.append(o[g]);D.append(ci[g])
        if len(S)>40: break
    print('fr overlap',len(S),sum(map(len,S))); C['fr']=match(np.vstack(S),np.vstack(D)); json.dump(C,open(RAW+'/calib.json','w')); B.calib.cache_clear(); S=[];D=[]
    for e,n in K[:60]:
        q=8000; a,_=far_mosaic(e*1000-q,n*1000-q,160,160,100); b,v=s2_image(e*1000-q,n*1000-q,160,160,100); g=(v>0)&(b.min(2)<225); S.append(a[g]);D.append(b[g])
    C['far']=match(np.vstack(S),np.vstack(D)); json.dump(C,open(RAW+'/calib.json','w')); print({k:[v[i*256+j] for i in range(3) for j in(40,90,140)] for k,v in C.items()})
def inch(e,n): return (int(e//1000),int(n//1000)) in have()['dtm2']
def needs_fr(x,y): 
    T=tsize(7); e,n=tile_origin(7,x,y); return e<2606000 and n<1268000 and not all(inch(e+a*T,n+b*T) for a in np.linspace(-.05,1.05,9) for b in np.linspace(-.05,1.05,9))
def pool(J):
    t0=time.time(); bad=0
    with ProcessPoolExecutor(NP) as ex:
        for i,f in enumerate(as_completed([ex.submit(run,j) for j in J])):
            a,t,e=f.result()
            if e: bad+=1; print('ERR',a,e,flush=True)
            if i%50==0: print(i,len(J),round(time.time()-t0),flush=True)
    print('POOL DONE',len(J),'bad',bad,round(time.time()-t0),flush=True)
def upper():
    """L8..L15 from the L7 mosaics + far ring"""
    # L13 raster of L8 pixels : 1 L7 mosaic = 256 px at L8 ; far ring resampled at L11 pixels (204.8 m)
    pk=Pak('upper'); N=64; bx0,by0=64,128; W=N*256; I=np.zeros((W,W,3),np.uint8); Hh=np.zeros((N*128+1,N*128+1),np.float32); A=np.zeros((N*128+1,N*128+1,4),np.uint8)
    for i in range(N):
        for j in range(N):
            p=f'{OUT}/mos/{bx0+i}_{by0+j}.npz'
            if not os.path.exists(p): continue
            z=np.load(p); y=(N-1-j); I[y*256:(y+1)*256,i*256:(i+1)*256]=cv2.resize(z['img'],(256,256),interpolation=cv2.INTER_AREA); Hh[y*128:y*128+129,i*128:i*128+129]=z['h'][::2,::2]; A[y*128:y*128+129,i*128:i*128+129]=z['a'][::2,::2]
    F=tsize(15); nf=16*512; res=F/nf; fi,_=far_mosaic(OE,ON,nf,nf,res); fh=far_mosaic(OE-F/4096/2,ON-F/4096/2,4097,4097,F/4096)[1]   # L11 far ring : 16x16 tiles of 512 px , heights 4097 vertices
    # paste near data (L13 tile (1,2)) into the L15 rasters with a feathered border
    near=cv2.resize(I,(2048,2048),interpolation=cv2.INTER_AREA); hasn=(cv2.resize((I.max(2)>0).astype(np.uint8),(2048,2048),interpolation=cv2.INTER_AREA)>0); d=cv2.distanceTransform(np.pad(hasn.astype(np.uint8),1),cv2.DIST_L2,3)[1:-1,1:-1]; w=np.clip(d/40,0,1)[...,None]
    y0=(4-1-2)*2048; x0=2048; fi[y0:y0+2048,x0:x0+2048]=(fi[y0:y0+2048,x0:x0+2048]*(1-w)+near*w).astype(np.uint8)
    nh=Hh[::8,::8]; s=fh[1024:1024+1025,1024:1024+1025]; e=np.minimum.outer(np.minimum(np.arange(1025),1024-np.arange(1025)),np.full(1025,9999)); e=np.minimum(e,e.T); w=np.clip(e/20,0,1); s[:]=s*(1-w)+nh*w
    fa=np.zeros((4097,4097,4),np.uint8); fa[...,1]=(cv2.GaussianBlur((fh<=0.5).astype(np.float32),(3,3),0)>.6)*255; fa[1024:2049,1024:2049]=A[::8,::8]
    # blend the border of the L8 mosaic toward the far ring so that no seam is visible
    up=cv2.resize(fi[y0:y0+2048,x0:x0+2048],(W,W),interpolation=cv2.INTER_CUBIC); ed=np.minimum(np.arange(W),W-1-np.arange(W)); 
    for r in range(0,W,1024):
        e=np.minimum(ed[r:r+1024][:,None],ed[None,:]).astype(np.float32); w=np.clip(e/320,0,1)[...,None]; blk=I[r:r+1024]; w=w*(blk.max(2)>0)[...,None]; I[r:r+1024]=(blk*w+up[r:r+1024]*(1-w)).astype(np.uint8)
    jobs=[]
    def tiles(L,im,hh,aa,x0,y0,n,near):
        P=np.pad(im,((8,8),(8,8),(0,0)),mode='edge'); Hp=np.pad(hh,1,mode='reflect',reflect_type='odd'); Ap=np.pad(aa,((1,1),(1,1),(0,0)),mode='edge')
        for i in range(n):
            for j in range(n):
                r=(n-1-j); yield 0,L,x0+i,y0+j,P[r*512:r*512+528,i*512:i*512+528].copy(); yield 1,L,x0+i,y0+j,(Hp[r*256:r*256+259,i*256:i*256+259].copy(),Ap[r*256:r*256+259,i*256:i*256+259].copy())
    im,hh,aa=I,Hh,A
    def gen():
        nonlocal im,hh,aa
        for L in range(8,13):
            n=1<<(13-L); yield from tiles(L,im,hh,aa,1*n,2*n,n,True); im=cv2.resize(im,(im.shape[1]//2,)*2,interpolation=cv2.INTER_AREA); hh=cv2.GaussianBlur(hh,(3,3),.6)[::2,::2]; aa=aa[::2,::2]
        im,hh,aa=fi,fh,fa
        for L in range(11,16):
            n=1<<(15-L)
            for t in tiles(L,im,hh,aa,0,0,n,False):
                if L<=12 and (t[2]>>(13-L),t[3]>>(13-L))==(1,2): continue
                yield t
            if n>1: im=cv2.resize(im,(im.shape[1]//2,)*2,interpolation=cv2.INTER_AREA); hh=cv2.GaussianBlur(hh,(3,3),.6)[::2,::2]; aa=aa[::2,::2]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(NP) as ex:
        fs=[(t[:4],ex.submit(enc_img,t[4]) if t[0]==0 else ex.submit(enc_geo,*t[4])) for t in gen()]
        for k,f in fs: pk.add(*k,f.result())
    pk.close(); print('upper',len(fs)); cv2.imwrite(ROOT+'/logs/world_l11.jpg',cv2.resize(fi,(2048,2048),interpolation=cv2.INTER_AREA)[:,:,::-1])
def index():
    fs=sorted(glob.glob(OUT+'/pak/*.pak')); dt=np.dtype([('typ','u1'),('L','u1'),('file','<u2'),('x','<u4'),('y','<u4'),('size','<u4'),('off','<u8')]); R=[]; best={}
    for i,p in enumerate(fs):
        a=np.load(p+'.idx.npy'); r=np.zeros(len(a),dt); r['typ'],r['L'],r['file'],r['x'],r['y'],r['off'],r['size']=a[:,0],a[:,1],i,a[:,2],a[:,3],a[:,4],a[:,5]; R.append(r)
    R=np.concatenate(R)
    with open(OUT+'/index.bin.t','wb') as f:
        f.write(struct.pack('<2I',len(fs),len(R)))
        for p in fs: b=os.path.basename(p).encode(); f.write(struct.pack('<I',len(b))+b)
        f.write(R.tobytes())
    os.replace(OUT+'/index.bin.t',OUT+'/index.bin'); print('index',len(fs),'files',len(R),'tiles',round(R['size'].sum()/1e9,1),'GB')
if __name__=='__main__':
    T=tsize(7); allb=[(x,y) for x in range(64,128) for y in range(128,192)]; key=lambda b:min(math.hypot(OE+(b[0]+.5)*T-a*1000,ON+(b[1]+.5)*T-c*1000) for a,c in(AP_GVA,)); allb.sort(key=key)
    for c in sys.argv[1:]:
        if c=='calib': calib()
        elif c=='nofr': pool([('b',*b) for b in allb if not needs_fr(*b)])
        elif c=='blocks':
            pool([('b',*b) for b in allb])
        elif c.startswith('last'): pool([('b',*b) for b in allb[::-1][:int(c[4:])]])   # helper for the far end of 'blocks', to run next to it
        elif c=='gva': pool([('b',*b) for b in allb[:60]])
        elif c=='fine':
            F=set(); 
            for x in range(64*4,128*4):
                for y in range(128*4,192*4):
                    e,n=tile_origin(5,x,y); e=(e+tsize(5)/2)/1000; n=(n+tsize(5)/2)/1000
                    if in_fine(e,n): F.add((x,y))
            F=sorted(F,key=lambda q:math.hypot(OE+q[0]*tsize(5)-2497600,ON+q[1]*tsize(5)-1121600)); pool([('f',*q) for q in F])
        elif c=='paint':
            T5=tsize(5); pool([('a',x,y) for x in range(64*4,128*4) for y in range(128*4,192*4) if near('paint',(OE+(x+.5)*T5)/1000,(ON+(y+.5)*T5)/1000,1.5)])
        elif c=='upper': upper()
        elif c=='index': index()
