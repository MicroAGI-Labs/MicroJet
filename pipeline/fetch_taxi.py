"""Taxiways, runways and stands of the large airports from OpenStreetMap (ODbL) via the Overpass API -> data/raw/stands/<ICAO>.json"""
import json, os, subprocess, sys, time
AP = {'LSZH': (47.43, 8.52, 47.49, 8.60), 'LSGG': (46.21, 6.07, 46.27, 6.15), 'LFSB': (47.56, 7.49, 47.64, 7.56), 'LIMC': (45.59, 8.68, 45.67, 8.76), 'LIMF': (45.16, 7.61, 45.23, 7.67), 'LIME': (45.65, 9.67, 45.68, 9.73)}
out = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw', 'stands'); os.makedirs(out, exist_ok=True)
for k, b in AP.items():
    f = os.path.join(out, k + '.json')
    if os.path.exists(f): continue
    q = '[out:json][timeout:60];(way["aeroway"~"^(taxiway|taxilane|runway|parking_position|terminal)$"](%f,%f,%f,%f);node["aeroway"~"^(gate|holding_position|parking_position)$"](%f,%f,%f,%f););out body geom;' % (b + b)
    for n in range(5):
        r = subprocess.run(['curl', '-sS', '-m', '90', '-A', 'terrain-baker/1.0', '--data-urlencode', 'data=' + q, 'https://overpass-api.de/api/interpreter'], capture_output=True)
        try: d = json.loads(r.stdout); assert d['elements']; break
        except Exception: print(k, 'retry', r.stdout[:80], flush=True); time.sleep(12)
    else: continue
    json.dump(d, open(f, 'w')); print(k, len(d['elements']), flush=True); time.sleep(4)
