"""Water, forest and roads outside Switzerland from the OpenStreetMap extracts (raw/osm/*.pbf) -> raw/vec/land_<name>.gpkg, layers water, forest, road (EPSG:2056)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *; import shapely, pyogrio, numpy as np
from pyproj import Transformer
X0,X1,Y0,Y1=2449000,2871000,976000,1401000; T=Transformer.from_crs(4326,2056,always_xy=True); B=Transformer.from_crs(2056,4326,always_xy=True); lo=[B.transform(e,n) for e in(X0,X1) for n in(Y0,Y1)]; box=(min(p[0] for p in lo),min(p[1] for p in lo),max(p[0] for p in lo),max(p[1] for p in lo))
os.environ['OSM_MAX_TMPFILE_SIZE']='8000'
W={'motorway':11,'motorway_link':7,'trunk':10,'trunk_link':7,'primary':8.5,'primary_link':6,'secondary':7.5,'tertiary':6.5,'secondary_link':6,'tertiary_link':6,'unclassified':5,'residential':6,'living_street':5,'rail':3.4}
def go(name):
    p=f'{RAW}/osm/{name}.osm.pbf'; fin=f'{RAW}/vec/land_{name}.gpkg'; out=f'{RAW}/vec/tmpl_{name}.gpkg'
    if os.path.exists(out): os.remove(out)
    tr=lambda g:shapely.transform(shapely.force_2d(shapely.from_wkb(g)),lambda a:np.column_stack(T.transform(a[:,0],a[:,1])))
    _,_,g,f=pyogrio.raw.read(p,layer='multipolygons',columns=['natural','landuse'],where="natural IN ('water','wood') OR landuse IN ('forest','reservoir')",bbox=box); q=tr(g); A=shapely.area(q); w=np.array(['water' in (a,b) or 'reservoir' in (a,b) for a,b in zip(*f)],bool)
    for lay,m,s,mn in(('water',w,.8,250),('forest',~w,1.5,900)):
        m=m&(A>mn); k=shapely.simplify(q[m],s); pyogrio.raw.write(out,shapely.to_wkb(k),[A[m]],['area'],layer=lay,geometry_type='Unknown',crs='EPSG:2056',driver='GPKG',append=os.path.exists(out)); print(name,lay,m.sum(),flush=True)
    _,_,g,f=pyogrio.raw.read(p,layer='lines',columns=['highway','other_tags'],where="highway IN ("+','.join(f"'{k}'" for k in W if k!='rail')+") OR other_tags LIKE '%\"railway\"=>\"rail\"%'",bbox=box); q=tr(g); tg=[str(t) for t in f[1]]
    ok=np.array(['"tunnel"=>' not in t and '"service"=>' not in t for t in tg]); cl=[h if h in W else 'rail' for h in f[0]]; wd=np.array([W[c] for c in cl],float); pyogrio.raw.write(out,shapely.to_wkb(shapely.simplify(q[ok],.6)),[wd[ok],np.array(cl,object)[ok]],['w','cls'],layer='road',geometry_type='Unknown',crs='EPSG:2056',driver='GPKG',append=True); os.replace(out,fin); print('DONE',name,'road',ok.sum(),flush=True)
for n in sys.argv[1:]: go(n)
