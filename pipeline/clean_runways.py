# Removes the two airliners photographed on the thresholds of LSZH 16 and 28 from the raw orthophotos (0.1 m, 0.8 m, 2 m) and repaints the markings.
import json,os,numpy as np,cv2,rasterio
RAW='data/raw'; F=json.load(open(RAW+'/nav/runway_fix.json')); r=.1
def rd01(e,n):
    with rasterio.open(f'{RAW}/img01/{e}-{n}.tif') as d: return d.read([1,2,3]).transpose(1,2,0)
T={}
def tile(e,n):
    if (e,n) not in T: T[e,n]=rd01(e,n)
    return T[e,n]
def frame(a,b): a=np.array(a);b=np.array(b);d=(b-a)/np.linalg.norm(b-a);return a,d,np.array([d[1],-d[0]])
s=np.arange(-80,260,r); t=np.arange(-36,36,r); S,Q=np.meshgrid(s,t,indexing='ij'); si=lambda v:int(round((v+80)/r)); ti=lambda v:int(round((v+36)/r))
def rect(fr):
    o,d,n=fr; E=o[0]+d[0]*S+n[0]*Q; N=o[1]+d[1]*S+n[1]*Q; out=np.zeros(S.shape+(3,),np.uint8); e=(E//1000).astype(int); m=(N//1000).astype(int)
    for k in set(zip(e.ravel(),m.ravel())):
        g=(e==k[0])&(m==k[1]); a=tile(*k); out[g]=a[np.clip(((k[1]*1000+1000-N[g])/r).astype(int),0,9999),np.clip(((E[g]-k[0]*1000)/r).astype(int),0,9999)]
    return out
f16=frame(*F['LSZH/16']); f28=frame(*F['LSZH/10'][::-1]); f32=frame(*F['LSZH/14'][::-1]); f14=frame(*F['LSZH/14'])
def ramp(x,lo,hi,w): return np.clip((x-lo)/w,0,1)*np.clip((hi-x)/w,0,1)
# ---- runway 28: same surface 50 m further on (one centreline period)
A=rect(f28).astype(np.float32); B=np.roll(A,-si(50)+si(0),0); w=(ramp(S,67.5,106,1.5)*ramp(Q,-27,27,2))[...,None]; O28=A*(1-w)+B*w
# ---- runway 16: rebuild concrete, asphalt, threshold bars and digits
A=rect(f16).astype(np.float32); X=A.copy()
rng=np.random.default_rng(1)
src=A[si(75):si(135),ti(-26):ti(-13)]; src=np.concatenate([src,src[:,::-1]],1); src=np.concatenate([src,src[::-1]],0); n0,n1=si(-8),si(29.8); H,Wd=n1-n0,ti(28)-ti(-28); rep=np.tile(src,(1+H//src.shape[0],1+Wd//src.shape[1],1))[:H,:Wd]
rep=rep-np.median(rep.reshape(-1,3),0)+np.median(A[si(25.5):si(28),ti(12.5):ti(26)].reshape(-1,3),0)
wc=(ramp(S,-7.5,29.6,.8)*ramp(Q,-27.4,27.4,.5))[...,None]; tmp=X.copy(); tmp[n0:n1,ti(-28):ti(28)]=rep; X=X*(1-wc)+tmp*wc
tmp=X.copy(); L0=slice(si(-30),si(-5.8)); tmp[L0,ti(-13):ti(0)]=A[L0,ti(14):ti(27)]; tmp[L0,ti(0):ti(13)]=A[L0,ti(14):ti(27)][:,::-1]; wl=(ramp(S,-29,-5.9,.4)*ramp(Q,-13,13,1))[...,None]; X=X*(1-wl)+tmp*wl   # shadow behind the tail
h=si(57)-si(28.6); side=A[si(104):si(116),ti(-11):ti(11)]; side=np.concatenate([side,side[::-1],side],0)[:h].copy(); c0=ti(-2)-ti(-11); mid=side[:,ti(1.2)-ti(-11):ti(5.2)-ti(-11)]; side[:,c0:c0+mid.shape[1]]=mid
tmp=X.copy(); tmp[si(28.6):si(28.6)+h,ti(-11):ti(11)]=side; wa=(ramp(S,28.6,28.6+h*r,.4)*ramp(Q,-7.5,9,.6))[...,None]; X=X*(1-wa)+tmp*wa
dg=np.zeros(S.shape,np.uint8)
def box(x0,y0,x1,y1): dg[si(y0):si(y1),ti(x0):ti(x1)]=255
def poly(P): cv2.fillPoly(dg,[np.array([[ti(a),si(b)] for a,b in P],np.int32)],255)
for k in range(8):
    for sg in(-1,1): a=sg*(2.1+3.24*k); b=sg*(3.8+3.24*k); box(min(a,b),-5.6,max(a,b),24.4)
box(-5.3,38.4,-3.4,55.6); poly([(-5.3,55.6),(-6.1,54.2),(-6.1,53.2),(-5.3,53.2)])
box(.4,38.4,2.2,48.6);box(.4,38.4,6,40.1);box(4.2,38.4,6,48.6);box(.4,46.9,6,48.6);poly([(.4,48.5),(2.4,48.5),(5.6,55.6),(3.6,55.6)])
wear=cv2.GaussianBlur(rng.random(S.shape).astype(np.float32),(0,0),6); wear=np.clip((wear-wear.mean())/wear.std()*.06+.93,.7,1)
pt=(cv2.GaussianBlur(dg.astype(np.float32)/255,(0,0),1.1)*wear)[...,None]; white=np.median(A[si(75):si(95),ti(-.35):ti(.35)].reshape(-1,3),0); g=rng.normal(0,4,S.shape)[...,None]
O16=X*(1-pt)+(white+(X-cv2.blur(X,(9,9)))*.4+g)*pt
os.makedirs('logs/rw',exist_ok=True)
for nme,o,a in(('16',O16,A),('28',O28,rect(f28))): cv2.imwrite(f'logs/rw/clean_{nme}.jpg',np.concatenate([a,np.clip(o,0,255)],1)[::-1][::2,::2,::-1])
import sys
if 'write' in sys.argv:
    for fr,o,(s0,s1) in((f16,O16,(-29,57)),(f28,O28,(66,107))):
        oo,d,n=fr; o=np.clip(o,0,255).astype(np.float32); c=[oo+d*a+n*b for a in(s0,s1) for b in(-29,29)]; lo=np.min(c,0); hi=np.max(c,0)
        for kind,px,ext in(('img01',10000,'tif'),('img08',1250,'jpg'),('img2',500,'tif')):
            for e in range(int(lo[0]//1000),int(hi[0]//1000)+1):
                for m in range(int(lo[1]//1000),int(hi[1]//1000)+1):
                    p=f'{RAW}/{kind}/{e}-{m}.{ext}'
                    if not os.path.exists(p): continue
                    rr=1000/px
                    if ext=='tif':
                        with rasterio.open(p) as D: im=D.read(); pr=D.profile
                        a=im[:3].transpose(1,2,0).copy()
                    else: a=cv2.imread(p)[:,:,::-1].copy(); 
                    px=a.shape[0]; rr=1000/px; j0,j1=max(0,int((m*1000+1000-hi[1])/rr)),min(px,int((m*1000+1000-lo[1])/rr)+1); i0,i1=max(0,int((lo[0]-e*1000)/rr)),min(px,int((hi[0]-e*1000)/rr)+1)
                    J,I=np.meshgrid(np.arange(j0,j1),np.arange(i0,i1),indexing='ij'); E=e*1000+(I+.5)*rr-oo[0]; N=m*1000+1000-(J+.5)*rr-oo[1]; ss=E*d[0]+N*d[1]; qq=E*n[0]+N*n[1]
                    q=cv2.blur(o,(max(1,int(rr/r)),)*2) if rr>.15 else o
                    v=cv2.remap(q,((qq+36)/r).astype(np.float32),((ss+80)/r).astype(np.float32),cv2.INTER_LINEAR); g=(ss>s0)&(ss<s1)&(np.abs(qq)<29)
                    if not g.any(): continue
                    w=a[j0:j1,i0:i1]; w[g]=v[g]; a[j0:j1,i0:i1]=w
                    if ext=='tif':
                        im[:3]=a.transpose(2,0,1); pr.update(compress='deflate',photometric='rgb'); pr.pop('interleave',None); 
                        with rasterio.open(p+'.t.tif','w',**pr) as D: D.write(im)
                        os.replace(p+'.t.tif',p)
                    else: cv2.imwrite(p,a[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,95])
                    print('patched',p)
