# Measures runway centrelines on the 0.1 m (else 0.8 m) orthophoto. usage: measure_runways.py [ICAO...]  -> data/raw/nav/runway_fix.json
import csv,json,math,os,sys,numpy as np,rasterio
from pyproj import Transformer
from PIL import Image
RAW='data/raw'; W=Transformer.from_crs(4326,2056,always_xy=True); ft=.3048
H=set(f[:-4] for f in os.listdir(RAW+'/img01') if f.endswith('.tif')); H8=set(f[:-4] for f in os.listdir(RAW+'/img08') if f.endswith('.tif')); C={}
def tile(e,n):
    k=f'{e}-{n}'
    if k not in C:
        if len(C)>14: C.pop(next(iter(C)))
        p=f'{RAW}/img01/{k}.tif' if k in H else f'{RAW}/img08/{k}.tif' if k in H8 else None
        if p is None: C[k]=None
        else:
            with rasterio.open(p) as d: a=d.read([1,2,3]).astype(np.float32).mean(0)
            C[k]=(a,a.shape[0]/1000.)
    return C[k]
def samp(E,N):
    o=np.full(E.shape,np.nan,np.float32); e=(E//1000).astype(int); n=(N//1000).astype(int)
    for k in set(zip(e.ravel(),n.ravel())):
        t=tile(*k); 
        if t is None: continue
        a,r=t; m=(e==k[0])&(n==k[1]); x=np.clip(((E[m]-k[0]*1000)*r).astype(int),0,a.shape[1]-1); y=np.clip(((k[1]*1000+1000-N[m])*r).astype(int),0,a.shape[0]-1); o[m]=a[y,x]
    return o
want=sys.argv[1:]; out={}
for r in csv.DictReader(open(RAW+'/nav/runways.csv',encoding='utf8')):
    i=r['airport_ident']
    if i not in want or r['closed']=='1' or not r['le_latitude_deg'] or not any(k in r['surface'].upper() for k in('ASP','CON','PEM','BIT')): continue
    a=np.array(W.transform(float(r['le_longitude_deg']),float(r['le_latitude_deg']))); b=np.array(W.transform(float(r['he_longitude_deg']),float(r['he_latitude_deg'])))
    L=np.linalg.norm(b-a); 
    if L<900: continue
    w=float(r['width_ft'])*ft; d=(b-a)/L; n=np.array([d[1],-d[0]])   # n: to the right of a->b
    s=np.arange(-150,L+150,.5); t=np.arange(-60,60,.1); S,T=np.meshgrid(s,t,indexing='ij'); P=samp(a[0]+d[0]*S+n[0]*T,a[1]+d[1]*S+n[1]*T)
    if np.isnan(P).mean()>.3: print(i,r['le_ident'],'no imagery'); continue
    P=np.nan_to_num(P,nan=float(np.nanmedian(P)))
    from numpy.lib.stride_tricks import sliding_window_view as sw
    c=np.cumsum(np.pad(P,((0,0),(1,0))),1); box=lambda h:(c[:,np.clip(np.arange(len(t))+h+1,0,len(t))]-c[:,np.clip(np.arange(len(t))-h,0,len(t))])/(2*h+1)
    hp=np.clip(box(4)-np.maximum(P[:,np.clip(np.arange(len(t))-13,0,len(t)-1)],P[:,np.clip(np.arange(len(t))+13,0,len(t)-1)]),0,60)   # bright stripe about 0.9 m wide
    use=(s>250)&(s<L-250); hs=hp[use]; ss=s[use]/L; best=(-1,)
    def score(t0,t1): j=((t0+(t1-t0)*ss+60)/.1).round().astype(int); return hs[np.arange(len(ss)),np.clip(j,0,len(t)-1)].mean()
    G=[(score(x,y),x,y) for x in np.arange(-14,14.1,.4) for y in np.arange(-14,14.1,.4)]; q=max(G)
    for st in(.2,.1): q=max((score(q[1]+x*st,q[2]+y*st),q[1]+x*st,q[2]+y*st) for x in range(-3,4) for y in range(-3,4))
    bg=np.median([g[0] for g in G]); print(f"{i} {r['le_ident']}/{r['he_ident']} L {L:.0f} w {w:.0f}  offset right: {q[1]:.1f} m at {r['le_ident']}, {q[2]:.1f} m at {r['he_ident']}  score {q[0]:.1f} background {bg:.1f}")
    if q[0]>2.2*bg+1: out[f"{i}/{r['le_ident']}"]=[list(a+n*q[1]),list(b+n*q[2])]
    # picture of both ends, rectified on the measured line (150 m before to 250 m after the published end)
    for e,(s0,u) in enumerate(((0,1),(L,-1))):
        ys=np.arange(-150,350,.5); xs=np.arange(-40,40,.25); Y,X=np.meshgrid(ys,xs,indexing='ij'); s1=s0+u*Y; o=q[1]+(q[2]-q[1])*s1/L+u*X; I=samp(a[0]+d[0]*s1+n[0]*o,a[1]+d[1]*s1+n[1]*o); I=np.nan_to_num(I); I[:,len(xs)//2]=I[:,len(xs)//2]; I[300,:12]=255; I[300,-12:]=255
        Image.fromarray(np.clip(I,0,255).astype(np.uint8)[::-1]).save(f"logs/rw/{i}_{r['le_ident'] if e==0 else r['he_ident']}.png")
json.dump(out,open(RAW+'/nav/runway_fix.json','w'),indent=1); print(out)
