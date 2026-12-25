"""Main roads and railway bridges outside Switzerland with their bridge, tunnel, one-way and lane tags, from the OpenStreetMap extracts (raw/osm/*.pbf) -> raw/vec/road_<name>.gpkg (EPSG:2056). Used by bake_roads.py."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *; import shapely, pyogrio, numpy as np, re
from pyproj import Transformer
X0,X1,Y0,Y1=2449000,2871000,985000,1331000; T=Transformer.from_crs(4326,2056,always_xy=True); B=Transformer.from_crs(2056,4326,always_xy=True); lo=[B.transform(e,n) for e in(X0,X1) for n in(Y0,Y1)]; box=(min(p[0] for p in lo),min(p[1] for p in lo),max(p[0] for p in lo),max(p[1] for p in lo))
os.environ['OSM_MAX_TMPFILE_SIZE']='8000'
C=('motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary','tertiary')
def go(name):
    out=f'{RAW}/vec/road_{name}.gpkg'; tmp=f'{RAW}/vec/tmpr_{name}.gpkg'
    if os.path.exists(tmp): os.remove(tmp)
    _,_,g,f=pyogrio.raw.read(f'{RAW}/osm/{name}.osm.pbf',layer='lines',columns=['highway','other_tags'],where="highway IN ("+','.join(f"'{k}'" for k in C)+") OR (other_tags LIKE '%\"bridge\"=>%' AND (highway IN ('unclassified','residential') OR other_tags LIKE '%\"railway\"=>\"rail\"%'))",bbox=box)
    q=shapely.transform(shapely.force_2d(shapely.from_wkb(g)),lambda a:np.column_stack(T.transform(a[:,0],a[:,1]))); tag=lambda t,k:(re.search(r'"%s"=>"([^"]*)"'%k,t) or [0,''])[1]
    R=[]
    for h,t in zip(*f):
        t=str(t); w=tag(t,'oneway'); b=tag(t,'bridge'); l=re.match(r'\d+',tag(t,'lanes')); R.append((h or 'rail',1 if w=='yes' or h=='motorway' else -1 if w=='-1' else 0,int(b not in('','no')),int(tag(t,'tunnel') not in('','no') or tag(t,'covered')=='yes'),int(l[0]) if l else 0))
    R=list(zip(*R)); pyogrio.raw.write(tmp,shapely.to_wkb(q),[np.array(R[0],object)]+[np.array(r,np.int32) for r in R[1:]],['cls','oneway','bridge','tunnel','lanes'],layer='road',geometry_type='Unknown',crs='EPSG:2056',driver='GPKG'); os.replace(tmp,out); print('DONE',name,len(q),'bridges',sum(R[2]),'tunnels',sum(R[3]),flush=True)
for n in sys.argv[1:]: go(n)
