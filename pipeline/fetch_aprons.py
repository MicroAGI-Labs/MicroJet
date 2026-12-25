"""Aprons, car parks and terminals of the airports that show an aerial photo, from OpenStreetMap (ODbL) via the Overpass API -> data/raw/aprons/<ICAO>.json"""
import json, os, subprocess, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from pyproj import Transformer; T = Transformer.from_crs(2056, 4326, always_xy=True)
AP = {'LSZH': (2683.9, 1257.6, 3.2), 'LSGG': (2497.6, 1121.6, 3.0), 'LSGS': (2591.6, 1118.6, 1.8)}
for k in ('ch', 'fr'):
    for r in APT.get(k, ()): AP.setdefault(r['apt'], (sum(p['e'] for p in r['ends']) / 2000, sum(p['n'] for p in r['ends']) / 2000, 2.6))
out = RAW + '/aprons'; os.makedirs(out, exist_ok=True); print(AP)
for k, (e, n, d) in AP.items():
    f = f'{out}/{k}.json'
    if os.path.exists(f): continue
    lo, la = T.transform([(e - d) * 1e3, (e + d) * 1e3], [(n - d) * 1e3, (n + d) * 1e3]); b = (la[0], lo[0], la[1], lo[1])
    q = '[out:json][timeout:90];(way["aeroway"~"^(apron|terminal|hangar)$"](%f,%f,%f,%f);relation["aeroway"~"^(apron|terminal|hangar)$"](%f,%f,%f,%f);way["amenity"="parking"](%f,%f,%f,%f);relation["amenity"="parking"](%f,%f,%f,%f););out body geom;' % (b * 4)
    for t in range(6):
        r = subprocess.run(['curl', '-sS', '-m', '120', '-A', 'terrain-baker/1.0', '--data-urlencode', 'data=' + q, 'https://overpass-api.de/api/interpreter'], capture_output=True)
        try: D = json.loads(r.stdout); assert D['elements']; break
        except Exception: print(k, 'retry', r.stdout[:80], flush=True); time.sleep(12)
    else: continue
    json.dump(D, open(f, 'w')); from collections import Counter; print(k, Counter(x['tags'].get('aeroway') or x['tags'].get('amenity') + '/' + x['tags'].get('parking', '') for x in D['elements']), flush=True); time.sleep(4)
