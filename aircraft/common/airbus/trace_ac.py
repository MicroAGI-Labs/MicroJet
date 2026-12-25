#!/usr/bin/env python3
"""Reads the line drawings of the Airbus "Aircraft Characteristics" manuals (vector paths in the PDFs, refs/airbus/ac_*.pdf) and writes them in metres: trace/<type>.json
   side: x aft of the nose, z up from the ground line     front: y right, z up     plan: x aft of the nose, y right
Each view: "outline" (the filled silhouette) and "lines" (all strokes inside it). Scale from the published length and span.   Usage: trace_ac.py [type ...]"""
import json, os, sys, warnings; warnings.filterwarnings('ignore'); import numpy as np, pymupdf
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(H + '/../../../refs/airbus')
#       pdf, page side+front, page plan, length over all (side view), span
T = {'a330-300': ('ac_a330', 61, 62, 63.67, 60.30), 'a330-200': ('ac_a330', 64, 65, 58.82, 60.30), 'a330-900': ('ac_a330', 66, 67, 63.66, 64.00), 'a330-800': ('ac_a330', 68, 69, 58.82, 64.00),
     'a340-300': ('ac_a340_200_300', 39, 40, 63.66, 60.30), 'a340-200': ('ac_a340_200_300', 41, 42, 59.39, 60.30), 'a340-600': ('ac_a340_500_600', 41, 42, 74.77, 63.45), 'a340-500': ('ac_a340_500_600', 43, 44, 67.33, 63.45), 'a380-800': ('ac_a380', 34, 35, 72.73, 79.75)}
def bez(p, n=8): t = np.linspace(0, 1, n + 1)[:, None]; p = np.array(p, float); return (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]
def paths(g):
    """polylines of one drawing object"""
    out = []; cur = []
    for it in g['items']:
        if it[0] == 'l': q = [tuple(it[1]), tuple(it[2])]
        elif it[0] == 'c': q = [tuple(v) for v in bez([tuple(v) for v in it[1:5]])]
        elif it[0] == 're': r = it[1]; q = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1), (r.x0, r.y0)]
        elif it[0] == 'qu': u = it[1]; q = [tuple(u.ul), tuple(u.ur), tuple(u.lr), tuple(u.ll), tuple(u.ul)]
        else: continue
        if cur and np.hypot(cur[-1][0] - q[0][0], cur[-1][1] - q[0][1]) < .02: cur += q[1:]
        else:
            if len(cur) > 1: out.append(cur)
            cur = list(q)
    if len(cur) > 1: out.append(cur)
    return out
def page(doc, p):
    g = doc[p - 1].get_drawings(); fills = [x for x in g if x.get('fill') and x['fill'][0] > .95 and x['fill'][1] > .95 and .6 < x['fill'][2] < .95]; return g, sorted(sorted(fills, key=lambda x: -x['rect'].width * x['rect'].height)[:2], key=lambda x: x['rect'].y0)
def view(g, sil, T_):
    r = sil['rect']; o = [max(paths(sil), key=len)] + [q for q in paths(sil)[0:] if len(q) > 3]; L = []
    for x in g:
        if x is sil or x['type'] != 's': continue
        q = x['rect']
        if q.x0 < r.x0 - 2 or q.x1 > r.x1 + 2 or q.y0 < r.y0 - 2 or q.y1 > r.y1 + 2: continue
        L += paths(x)
    f = lambda q: [[round(float(v), 3) for v in T_(np.array(p, float))] for p in q]; return dict(outline=[f(q) for q in o[1:]] or [f(o[0])], lines=[f(q) for q in L])
def run(name):
    pdf, ps, pp, Lg, sp = T[name]; doc = pymupdf.open(f'{R}/{pdf}.pdf'); g, F = page(doc, ps); side, front = F[0], F[1]; gp, Fp = page(doc, pp); plan = max(Fp, key=lambda x: x['rect'].width * x['rect'].height); out = {}
    rs, rf, rp = side['rect'], front['rect'], plan['rect']; ks, kf, kp = Lg / rs.width, sp / rf.width, sp / rp.height; print(f'{name}: m/pt side {ks:.5f} front {kf:.5f} plan {kp:.5f} (from the length {Lg / rp.width:.5f})', len(paths(side)), len(paths(front)), len(paths(plan)))
    cy = (rp.y0 + rp.y1) / 2; cx = (rf.x0 + rf.x1) / 2
    out['side'] = view(g, side, lambda p: ((p[0] - rs.x0) * ks, (rs.y1 - p[1]) * ks)); out['front'] = view(g, front, lambda p: ((p[0] - cx) * kf, (rf.y1 - p[1]) * kf)); out['plan'] = view(gp, plan, lambda p: ((p[0] - rp.x0) * kp, (p[1] - cy) * kp))
    json.dump(out, open(f'{H}/trace/{name}.json', 'w')); return out
if __name__ == '__main__':
    for n in sys.argv[1:] or T: run(n)
