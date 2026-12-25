"""Passenger boarding bridges at the airports with an aerial photo, from OpenStreetMap (ODbL) via the Overpass API -> data/raw/aprons/bridges.json {ICAO: [[[e, n], ...], ...]}"""
import json,os,subprocess,sys,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *
from pyproj import Transformer; A=Transformer.from_crs(2056,4326,always_xy=True); B=Transformer.from_crs(4326,2056,always_xy=True); O={}
for a,(e,n) in {'LSZH':(2684.0,1257.2),'LSGG':(2497.6,1121.4),'LFSB':(2607.8,1271.8),'LSZB':(2604.6,1196.0)}.items():
    lo,la=A.transform([(e-2.6)*1e3,(e+2.6)*1e3],[(n-2.6)*1e3,(n+2.6)*1e3]); q='[out:json][timeout:60];way["aeroway"="jet_bridge"](%f,%f,%f,%f);out body geom;'%(la[0],lo[0],la[1],lo[1])
    for t in range(6):
        r=subprocess.run(['curl','-sS','-m','90','-A','terrain-baker/1.0','--data-urlencode','data='+q,'https://overpass-api.de/api/interpreter'],capture_output=True)
        try: D=json.loads(r.stdout)['elements']; break
        except Exception: print(a,'retry',r.stdout[:80],flush=True); time.sleep(12)
    else: D=[]
    O[a]=[[[round(v,2) for v in B.transform(p['lon'],p['lat'])] for p in w['geometry']] for w in D]; print(a,len(D),flush=True); time.sleep(3)
json.dump(O,open(RAW+'/aprons/bridges.json','w'))
