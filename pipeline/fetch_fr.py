"""IGN France (Licence Ouverte): ortho + DTM + DSM blocks in Lambert-93 around Geneva / Savoie / Jura / Mont Blanc."""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from common import *; import urllib.request, time
from concurrent.futures import ThreadPoolExecutor
from pyproj import Transformer
T=Transformer.from_crs(2154,2056,always_xy=True); W=Transformer.from_crs(2154,4326,always_xy=True)
U='https://data.geopf.fr/wms-r/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=%s&STYLES=&CRS=EPSG:2154&BBOX=%d,%d,%d,%d&WIDTH=%d&HEIGHT=%d&FORMAT=%s'
O='ORTHOIMAGERY.ORTHOPHOTOS'; D='ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES'; S=D+'.MNS'
def ch():  # km cells fully covered by swisstopo
    import re; return {(int(a),int(b)) for a,b in re.findall(r'_(\d{4})-(\d{4})_2_',open(RAW+'/ch.swisstopo.swissalti3d_2.0.csv').read())}
CH=ch()
def inside_ch(e,n): return all((int(e+dx),int(n+dy)) in CH for dx in(-1,0,1) for dy in(-1,0,1))
jobs=[]
def add(kind,x,y,s,px):
    lay,fmt,ext={'o':(O,'image/jpeg','jpg'),'d':(D,'image/x-bil;bits=32','bil'),'s':(S,'image/x-bil;bits=32','bil')}[kind]
    p=f'{RAW}/fr/{kind}_{s}_{px}_{x}_{y}.{ext}'
    if not os.path.exists(p): jobs.append((U%(lay,x,y,x+s,y+s,px,px,fmt),p))
def cells(s): 
    for x in range(860000//s*s,1080000,s):
        for y in range(6400000//s*s,6700000,s):
            pts=[T.transform(x+a*s,y+b*s) for a in(0,.5,1) for b in(0,.5,1)]; pts=[(e/1000,n/1000) for e,n in pts]
            if all(inside_ch(*p) for p in pts): continue
            lon,lat=W.transform(x+s/2,y+s/2)
            if lon>7.35 or (lat<45.6 and lon>7.2): continue
            yield x,y,pts[4]
for x,y,(e,n) in cells(6400):
    if 2452<=e<=2600 and 1000<=n<=1262:
        add('o',x,y,6400,4000); add('d',x,y,6400,1600); add('s',x,y,6400,1600)
for x,y,(e,n) in cells(3200):
    if math.hypot(e-2560,n-1080)<16: add('o',x,y,3200,4000); add('d',x,y,3200,1600)
for x,y,(e,n) in cells(1600):
    if math.hypot(e-AP_GVA[0],n-AP_GVA[1])<14: add('o',x,y,1600,4000); add('d',x,y,1600,800); add('s',x,y,1600,800)
for x,y,(e,n) in cells(800):
    if math.hypot(e-AP_GVA[0],n-AP_GVA[1])<4.2: add('o',x,y,800,4000)
def around(s,d,kinds,big=lambda r:True):
    R=[r for r in APT['fr'] if big(r)]
    for x in range(820000//s*s,1090000,s):
        for y in range(6400000//s*s,6790000,s):
            e,n=T.transform(x+s/2,y+s/2); e/=1000; n/=1000
            if any(segd(e,n,r['ends'][0]['e']/1000,r['ends'][0]['n']/1000,r['ends'][1]['e']/1000,r['ends'][1]['n']/1000)<d for r in R) and not all(inside_ch(*[v/1000 for v in T.transform(x+a*s,y+b*s)]) for a in(0,1) for b in(0,1)):
                for k in kinds: add(k,x,y,s,{800:4000,1600:4000 if k=='o' else 800,6400:4000 if k=='o' else 1600}[s])
around(6400,8,'ods'); around(6400,24,'ods',lambda r:r['apt']=='LFSB'); around(1600,3.4,'ods'); around(800,1.0,'o'); jobs=list(dict.fromkeys(jobs))
os.makedirs(RAW+'/fr',exist_ok=True); print(len(jobs),'jobs',flush=True); k=[0,0]
def go(j):
    u,p=j
    for a in range(6):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'terrain-baker/1.0'}),timeout=180).read()
            if b[:5]==b'<?xml' or b[:8]==b'<Service': raise RuntimeError(b[:200])
            open(p+'.t','wb').write(b); os.replace(p+'.t',p); k[0]+=1
            if k[0]%100==0: print(k,flush=True)
            return
        except Exception as e: err=e; time.sleep(2+3*a)
    k[1]+=1; print('FAIL',p,str(err)[:200],flush=True)
with ThreadPoolExecutor(12) as ex: list(ex.map(go,jobs))
print('DONE',k,flush=True)
