"""Building outlines for the rest of the world: BD TOPO (IGN, official open data) for France, OpenStreetMap extracts (raw/osm/*.pbf) for Italy and Germany -> raw/vec/bld2_*.gpkg (EPSG:2056)
fr: hauteur, altitude_minimale_sol ; osm: height, levels, kind (building tag)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *; import urllib.request, json, time, shapely, pyogrio, numpy as np, re
from concurrent.futures import ThreadPoolExecutor; from pyproj import Transformer
V=RAW+'/vec'; X0,X1,Y0,Y1=2452000,2868000,1000000,1398000
def fr():
    T=Transformer.from_crs(2154,2056,always_xy=True); co=['hauteur','altitude_minimale_sol']; s=4000; C=[]
    for x in range(880000,1100000,s):
        for y in range(6460000,6780000,s):
            e,n=T.transform(x+s/2,y+s/2)
            if X0-2000<e<X1 and Y0<n<Y1 and e<2625000 and near('fr',e/1000,n/1000,14 if e>2600000 else 8): C.append((x,y))      # around the French airports only, one request per second
    def q(c):
        out=[];st=0;x,y=c
        while True:
            u=f'https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES=BDTOPO_V3:batiment&SRSNAME=EPSG:2154&BBOX={x},{y},{x+s},{y+s},EPSG:2154&PROPERTYNAME=hauteur,altitude_minimale_sol,geometrie&OUTPUTFORMAT=application/json&COUNT=5000&STARTINDEX={st}'; r=None
            for a in range(6):
                time.sleep(2)
                try: r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'terrain-baker/1.0'}),timeout=120)); break
                except Exception as e: err=e; time.sleep(10+a*10)
            if r is None: print('FAIL',x,y,err,flush=True); break
            out+=r['features']; st+=5000
            if len(r['features'])<5000: break
        i=[f['id'] for f in out]
        if not i: return [],[],[]
        g=shapely.force_2d(shapely.from_geojson([json.dumps(f['geometry']) for f in out])); g=shapely.transform(g,lambda a:np.column_stack(T.transform(a[:,0],a[:,1]))); g=shapely.simplify(g,.25)
        return i,shapely.to_wkb(g).tolist(),[[f['properties'].get(k) for k in co] for f in out]
    I={};n=0;t=time.time()
    with ThreadPoolExecutor(2) as ex:
        for k,(i,g,p) in enumerate(ex.map(q,C)):
            for a,b,c in zip(i,g,p): I.setdefault(a,(b,c))
            if k%20==0: print('fr',k,len(C),len(I),round(time.time()-t),flush=True)
    G=np.array([v[0] for v in I.values()],object); P=[v[1] for v in I.values()]
    pyogrio.raw.write(V+'/bld2_fr.gpkg',G,[np.array([np.nan if r[i] is None else r[i] for r in P],float) for i in range(2)],co,layer='bld',geometry_type='Unknown',crs='EPSG:2056',driver='GPKG'); print('DONE fr',len(G),flush=True)
def osm(name):
    import pyogrio
    T=Transformer.from_crs(4326,2056,always_xy=True); B=Transformer.from_crs(2056,4326,always_xy=True); lo=[B.transform(e,n) for e in(X0,X1) for n in(Y0,Y1)]; box=(min(p[0] for p in lo),min(p[1] for p in lo),max(p[0] for p in lo),max(p[1] for p in lo))
    os.environ['OSM_MAX_TMPFILE_SIZE']='8000'; os.environ['OGR_INTERLEAVED_READING']='NO'
    _,_,g,f=pyogrio.raw.read(f'{RAW}/osm/{name}.osm.pbf',layer='multipolygons',columns=['building','other_tags'],where='building IS NOT NULL',bbox=box); print(name,len(g),flush=True)
    H=np.full(len(g),np.nan);L=np.full(len(g),np.nan); rh=re.compile(r'"height"=>"([\d.]+)'); rl=re.compile(r'"building:levels"=>"([\d.]+)')
    for i,t in enumerate(f[1]):
        if not t: continue
        m=rh.search(t); 
        if m:
            try: H[i]=float(m[1])
            except ValueError: pass
        m=rl.search(t)
        if m:
            try: L[i]=float(m[1])
            except ValueError: pass
    q=shapely.from_wkb(g); q=shapely.transform(shapely.force_2d(q),lambda a:np.column_stack(T.transform(a[:,0],a[:,1]))); q=shapely.simplify(q,.25); c=shapely.bounds(q); ok=(c[:,0]>X0)&(c[:,2]<X1)&(c[:,1]>Y0)&(c[:,3]<Y1)&~shapely.is_empty(q); k=np.array([str(x)[:24] for x in f[0]],object)
    pyogrio.raw.write(f'{V}/tmpb_{name}.gpkg',shapely.to_wkb(q[ok]),[H[ok],L[ok],k[ok]],['height','levels','kind'],layer='bld',geometry_type='Unknown',crs='EPSG:2056',driver='GPKG'); os.replace(f'{V}/tmpb_{name}.gpkg',f'{V}/bld2_{name}.gpkg'); print('DONE',name,ok.sum(),'height',np.isfinite(H[ok]).sum(),'levels',np.isfinite(L[ok]).sum(),flush=True)
a=sys.argv[1]; fr() if a=='fr' else osm(a)
