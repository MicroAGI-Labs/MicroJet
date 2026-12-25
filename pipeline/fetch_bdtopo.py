import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from common import *; import urllib.request, json, time, shapely, pyogrio
from concurrent.futures import ThreadPoolExecutor; from pyproj import Transformer
T=Transformer.from_crs(2154,2056,always_xy=True); V=RAW+'/vec'
def q(typ,x,y,s):
    out=[]; st=0
    while True:
        u=f'https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES=BDTOPO_V3:{typ}&SRSNAME=EPSG:2154&BBOX={x},{y},{x+s},{y+s},EPSG:2154&OUTPUTFORMAT=application/json&COUNT=5000&STARTINDEX={st}'
        for a in range(5):
            try: r=json.load(urllib.request.urlopen(u,timeout=120)); break
            except Exception as e: time.sleep(2+a*2); r=None; err=e
        if r is None: print('FAIL',typ,x,y,err,flush=True); return out
        out+=r['features']; st+=5000
        if len(r['features'])<5000: return out
def run(typ,cells,s,cols):
    seen={}; 
    with ThreadPoolExecutor(8) as ex:
        for i,fs in enumerate(ex.map(lambda c:q(typ,*c,s),cells)):
            for f in fs: seen[f['id']]=f
            if i%50==0: print(typ,i,len(cells),len(seen),flush=True)
    G=[];P=[]
    for f in seen.values():
        g=shapely.force_2d(shapely.from_geojson(json.dumps(f['geometry']))); G.append(shapely.transform(g,lambda a:np.column_stack(T.transform(a[:,0],a[:,1])))); P.append([f['properties'].get(c) for c in cols])
    return np.array(G,object),P
def cells(s,cond):
    for x in range(900000//s*s,1030000,s):
        for y in range(6510000//s*s,6610000,s):
            e,n=T.transform(x+s/2,y+s/2)
            if cond(e/1000,n/1000): yield x,y
def save(p,lay,G,P,cols):
    import numpy as np
    pyogrio.raw.write(p,shapely.to_wkb(G),[np.array([r[i] if r[i] is not None else np.nan for r in P],float) for i in range(len(cols))],cols,layer=lay,geometry_type='Unknown',crs='EPSG:2056',driver='GPKG')
c=list(cells(5000,lambda e,n:2470<e<2580 and 1070<n<1170)); G,P=run('surface_hydrographique',c,5000,['x']); save(V+'/fr_water.gpkg','water',G,P,['x']); print('water',len(G),flush=True)
c=list(cells(2000,lambda e,n: math.hypot(e-AP_GVA[0],n-AP_GVA[1])<15 or (2510<e<2560 and 1128<n<1142) or math.hypot(e-2562,n-1085)<9)); co=['hauteur','altitude_minimale_sol','altitude_minimale_toit','altitude_maximale_toit']; G,P=run('batiment',c,2000,co); save(V+'/fr_bat.gpkg','bld',G,P,co); print('DONE bat',len(G),flush=True)
