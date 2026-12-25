# lists baked files to redo: Zurich threshold photos + lake blocks that hold both the Swiss and the French shoreline
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bake import *; import json,shapely,glob
F=json.load(open(RAW+'/nav/runway_fix.json')); out=set()
for p in (F['LSZH/16'][0],F['LSZH/10'][1]):
    T=tsize(5)
    for dx in(-60,0,60):
        for dy in(-60,0,60): out.add('f5_%d_%d'%(int((p[0]+dx-OE)//T),int((p[1]+dy-ON)//T)))
T=tsize(7); g7=glob.glob(VEC+'/tlm/**/*.gpkg',recursive=True)[0]
_,_,g,f=read_layer(g7,'tlm_bb_bodenbedeckung',(2480000,1110000,2570000,1160000),['objektart']); S=[q for q,o in zip(shapely.force_2d(shapely.from_wkb(g)),f[0]) if 'gew' in str(o).lower()]; S=shapely.union_all([q for q in S if q.area>2e6])
_,_,g,f=read_layer(VEC+'/fr_water.gpkg','water',(2480000,1110000,2570000,1160000)); R=[q for q in shapely.force_2d(shapely.from_wkb(g)) if q.area>2e6]; R=shapely.union_all(R)
for x in range(64,128):
    for y in range(128,192):
        b=shapely.box(OE+x*T,ON+y*T,OE+x*T+T,ON+y*T+T)
        if S.intersects(b) and R.intersects(b): out.add(f'b7_{x}_{y}')
print(' '.join(sorted(out)))
