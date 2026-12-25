"""Neighbouring countries: Copernicus GLO-30 DEM + Sentinel-2 L2A true colour; far ring: EOX s2cloudless-2016 (CC-BY 4.0) + AWS terrarium."""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from common import *; import urllib.request, json, time
from concurrent.futures import ThreadPoolExecutor
from pyproj import Transformer
def get(u,p,hd={}):
    if os.path.exists(p): return True
    for a in range(5):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'terrain-baker/1.0',**hd}),timeout=600).read(); open(p+'.t','wb').write(b); os.replace(p+'.t',p); return True
        except Exception as e:
            if '404' in str(e): return False
            err=e; time.sleep(2+a)
    print('FAIL',u,err,flush=True); return False
for d in('dem30','s2','far'): os.makedirs(f'{RAW}/{d}',exist_ok=True)
J=[]
for la in range(43,50):
    for lo in range(4,13):
        n=f'Copernicus_DSM_COG_10_N{la:02d}_00_E{lo:03d}_00_DEM'; J.append((f'https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif',f'{RAW}/dem30/{n}.tif'))
t=Transformer.from_crs(2056,3857,always_xy=True); R=20037508.342789244
def rng(z):
    xs=[];ys=[]
    for a in np.linspace(0,1,9):
        for b in np.linspace(0,1,9):
            x,y=t.transform(OE+a*tsize(15),ON+b*tsize(15)); s=2*R/2**z; xs.append(int((x+R)//s)); ys.append(int((R-y)//s))
    return min(xs),max(xs),min(ys),max(ys)
z=9; x0,x1,y0,y1=rng(z)
for x in range(x0,x1+1):
    for y in range(y0,y1+1):
        J.append((f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg',f'{RAW}/far/i_{z}_{x}_{y}.jpg'))
        J.append((f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',f'{RAW}/far/h_{z}_{x}_{y}.png'))
print(len(J),'far jobs',flush=True)
with ThreadPoolExecutor(12) as ex: print('ok',sum(ex.map(lambda j:get(*j),J)),flush=True)
# Sentinel-2: least cloudy late-summer scene(s) per MGRS tile
best={}
bbox=[5.0,44.6,11.0,48.4]
for yr in range(2019,2025):
    body={"collections":["sentinel-2-l2a"],"bbox":bbox,"datetime":f"{yr}-07-10T00:00:00Z/{yr}-09-20T00:00:00Z","query":{"eo:cloud_cover":{"lt":8}},"limit":200}
    u='https://earth-search.aws.element84.com/v1/search'; nx=body
    for _ in range(8):
        r=json.load(urllib.request.urlopen(urllib.request.Request(u,json.dumps(nx).encode(),{'content-type':'application/json'}),timeout=60))
        for f in r['features']:
            p=f['properties']; g=p.get('grid:code') or f['id'].split('_')[1]; nod=p.get('s2:nodata_pixel_percentage',0); snow=p.get('s2:snow_ice_percentage',0)
            best.setdefault(g,[]).append((p['eo:cloud_cover']+nod*1.0,f['id'],f['assets']['visual']['href'],nod))
        n=[l for l in r.get('links',[]) if l['rel']=='next']
        if not n: break
        nx=n[0].get('body',nx)
J=[]
for g,l in sorted(best.items()):
    l.sort(); 
    for s in l[:2]: J.append((s[2],f'{RAW}/s2/{s[1]}.tif')); 
    print(g,[(round(a[0],1),a[1]) for a in l[:2]],flush=True)
print(len(J),'s2 scenes',flush=True)
with ThreadPoolExecutor(6) as ex: print('ok',sum(ex.map(lambda j:get(*j),J)),flush=True)
print('DONE',flush=True)
