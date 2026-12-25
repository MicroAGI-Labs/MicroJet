"""Taxiway network and stands of the large airports: data/raw/stands/<ICAO>.json (OpenStreetMap, ODbL) -> <world>/taxi.json
{ICAO: {nodes:[[e,n],..], edges:[[a,b,name],..], stands:[{ref,e,n,hdg,join,line:[[e,n],..]}], term:[[[e,n],..],..]}}   (LV95 metres, hdg = grid heading of the parked nose)
Only stands an A350 (65 m) fits on: clear of terminal buildings and next to stands at least 58 m away, or without neighbours."""
import json, math, os, sys
from pyproj import Transformer
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); T = Transformer.from_crs(4326, 2056, always_xy=True)
def xy(p): e, n = T.transform(p['lon'], p['lat']); return (e, n)
def segd(p, a, b):
    vx, vy = b[0]-a[0], b[1]-a[1]; L = vx*vx+vy*vy; t = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*vx+(p[1]-a[1])*vy)/L)); return math.hypot(p[0]-a[0]-t*vx, p[1]-a[1]-t*vy)
def inside(p, poly):
    r = False
    for a, b in zip(poly, poly[1:]+poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: r = not r
    return r
# stands offered for departure, best first (the others are used after landing if none of these can be reached); checked with the script command `taxitest`
USE = {'LSZH': 'E26 E19 E20 E23 E27 E67', 'LSGG': '71 72 70 69 19 58', 'LFSB': '36 38 22 39A F1', 'LIMC': '509 451 452', 'LIMF': '204 202 201 303 308 603'}
# never used, not even after landing: the gear leaves the pavement or the aircraft gets stuck
BAD = {'LSGG': 'A7 95D 2', 'LFSB': 'F5A', 'LIMF': '309 310'}
def main(outs):
    R = {}
    for ap in ('LSZH', 'LSGG', 'LFSB', 'LIMC', 'LIMF', 'LIME'):
        el = json.load(open(f'{ROOT}/data/raw/stands/{ap}.json'))['elements']; ways = [e for e in el if e['type'] == 'way']
        idx, nodes, edges, term = {}, [], [], []
        def nid(i, g):
            if i not in idx: idx[i] = len(nodes); nodes.append([round(c, 2) for c in xy(g)])
            return idx[i]
        for w in ways:
            k = w['tags']['aeroway']
            if k == 'terminal': term.append([xy(g) for g in w['geometry']])
            if k in ('taxiway', 'taxilane') and 'construction' not in w['tags'] and 'disused' not in w['tags']:
                q = [nid(i, g) for i, g in zip(w['nodes'], w['geometry'])]; edges += [[a, b, w['tags'].get('ref', '')] for a, b in zip(q, q[1:]) if a != b]
        stands = []
        for w in ways:
            t = w['tags']
            if t['aeroway'] != 'parking_position' or 'construction' in t or 'disused' in t or not t.get('ref'): continue
            a, b = w['nodes'][0] in idx, w['nodes'][-1] in idx
            if a == b: continue
            g = [xy(p) for p in w['geometry']]; j = idx[w['nodes'][0 if a else -1]]
            if not a: g = g[::-1]
            L = sum(math.dist(p, q) for p, q in zip(g, g[1:]))
            if L < 25: continue
            i = len(g)-2
            while i > 0 and math.dist(g[i], g[-1]) < 6: i -= 1
            h = math.degrees(math.atan2(g[-1][0]-g[i][0], g[-1][1]-g[i][1])) % 360; stands.append(dict(ref=t['ref'], e=round(g[-1][0], 2), n=round(g[-1][1], 2), hdg=round(h, 2), join=j, line=[[round(c, 2) for c in p] for p in g], L=round(L)))
        ok = []
        for s in stands:
            h = math.radians(s['hdg']); f = (math.sin(h), math.cos(h)); r = (f[1], -f[0]); P = lambda x, y: (s['e']+f[0]*(4.6-x)+r[0]*y, s['n']+f[1]*(4.6-x)+r[1]*y)   # x aft of the nose, y right, nose wheel on the stop mark
            pts = [P(0, 0), P(20, 3), P(20, -3), P(27, 14), P(27, -14), P(38, 32.4), P(38, -32.4), P(43, 32.4), P(43, -32.4), P(62, 9.5), P(62, -9.5), P(66, 0)]; clr = 1e9
            for q in term: clr = min([clr]+[-1 if inside(p, q) else min(segd(p, a, b) for a, b in zip(q, q[1:]+q[:1])) for p in pts])
            side = 1e9
            for o in stands:
                dh = abs((o['hdg']-s['hdg']+180) % 360-180)
                if o is s or dh > 25: continue
                dx, dy = o['e']-s['e'], o['n']-s['n']; lat, lon = abs(dx*r[0]+dy*r[1]), abs(dx*f[0]+dy*f[1])
                if lat > 12 and lon < 45: side = min(side, lat)
            s['clr'], s['side'] = round(clr, 1), round(side, 1)
            if clr > 4.5 and side >= 58: ok.append(s)
        use = USE.get(ap, '').split(); ok = [s for s in ok if s['ref'] not in BAD.get(ap, '').split()]; [s.__setitem__('use', int(s['ref'] in use)) for s in ok]; ok.sort(key=lambda s: use.index(s['ref']) if s['use'] else 99)
        print(ap, len(nodes), 'nodes', len(edges), 'edges', len(stands), 'stands, fit:', [(s['ref'], s['side'], s['clr']) for s in ok])
        R[ap] = dict(nodes=nodes, edges=edges, stands=ok, term=[[[round(c, 1) for c in p] for p in q] for q in term])
    for o in outs: json.dump(R, open(os.path.join(o, 'taxi.json'), 'w'), separators=(',', ':'))
main(sys.argv[1:] or [f'{ROOT}/data/world'])
