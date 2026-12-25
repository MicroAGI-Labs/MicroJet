"""car parks, rows of trees and single trees from the OpenStreetMap extracts (raw/osm/*.osm.pbf) -> raw/vec/ext_<region>.gpkg (LV95). Usage: extract_extra.py <region>"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *; import shapely, pyogrio, numpy as np
from pyproj import Transformer
r=sys.argv[1]; p=f'{RAW}/osm/{r}.osm.pbf'; o=f'{RAW}/vec/ext_{r}.gpkg'; T=Transformer.from_crs(4326,2056,always_xy=True)
os.environ['OSM_MAX_TMPFILE_SIZE']='8000'
W,S,E,N=5.0,44.3,11.9,48.7; box=(W,S,E,N)
def tr(g):
    q=shapely.from_wkb(g); return shapely.transform(q,lambda c:np.column_stack(T.transform(c[:,0],c[:,1])))
def save(q,lay):
    if os.path.exists(o+'.t') and lay=='parking': os.remove(o+'.t')
    pyogrio.raw.write(o+'.t',shapely.to_wkb(q),[np.zeros(len(q),np.int8)],['z'],layer=lay,driver='GPKG',geometry_type={'parking':'MultiPolygon','row':'LineString','tree':'Point'}[lay],crs='EPSG:2056',append=os.path.exists(o+'.t'),promote_to_multi=lay=='parking'); print(r,lay,len(q),flush=True)
_,_,g,_=pyogrio.raw.read(p,layer='multipolygons',columns=[],where="amenity='parking'",bbox=box); q=tr(g); save(q[shapely.area(q)>250],'parking')
_,_,g,_=pyogrio.raw.read(p,layer='lines',columns=[],where="other_tags LIKE '%\"natural\"=>\"tree_row\"%'",bbox=box); save(tr(g),'row')
_,_,g,_=pyogrio.raw.read(p,layer='points',columns=[],where="other_tags LIKE '%\"natural\"=>\"tree\"%'",bbox=box); save(tr(g),'tree')
os.replace(o+'.t',o)
