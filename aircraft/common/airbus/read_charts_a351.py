#!/usr/bin/env python3
"""The A350-1000 charts of the A350 manual (axis numbers there are split at the thousands, so the plot frame gives the scale) -> added to charts.json"""
import json, os, warnings; warnings.filterwarnings('ignore'); import numpy as np, pymupdf, read_charts as R
H = os.path.dirname(os.path.abspath(__file__)); doc = pymupdf.open(H + '/../../../refs/a350-ac.pdf'); N = 'a350-1000'
#  key: page, value at the right edge, left edge (along x), value at the bottom, top edge (along y), which of the two is the weight
P = dict(payrange=(230, 0, 70, 500, 10500, 'x'), tofl=(233, 150, 330, 1500, 5500, 'x'), tofl15=(235, 150, 330, 1500, 5500, 'x'), lfl=(239, 1600, 2800, 150, 240, 'y')); o = {}
for key, (pn, xr, xl, yb, yt, wax) in P.items():
    r, C, _, _ = R.chart(doc, pn); fx = lambda x: xr + (r.x1 - x) / (r.x1 - r.x0) * (xl - xr); fy = lambda y: yb + (r.y1 - y) / (r.y1 - r.y0) * (yt - yb); cv = []
    for c, L in C.items():
        for q in R.chains(L):
            a, b = fx(q[:, 0]), fy(q[:, 1]); w, l = (a, b) if wax == 'x' else (b, a); q2 = np.c_[w, l]
            if len(q2) < 2 or np.ptp(w) + np.ptp(l) / 50 < 12: continue
            k = 1 if key == 'payrange' else 0; cv.append((c, q2 if q2[-1, k] >= q2[0, k] else q2[::-1]))
    if key == 'payrange': o[key] = [dict(nm=[round(float(v), 1) for v in q[:, 1]], payload=[round(float(v), 2) for v in q[:, 0]]) for _, q in cv]
    else:
        cv.sort(key=lambda q: R.LEG.get(q[0], 9)); o[key] = [dict(alt_ft=2000 * R.LEG.get(c, 9), w=[round(float(v), 2) for v in q[:, 0]], len_m=[round(float(v), 1) for v in q[:, 1]]) for c, q in cv]
f = H + '/charts.json'; J = json.load(open(f)); J[N] = o; json.dump(J, open(f, 'w'), separators=(',', ':'))
for k, v in o.items(): print(k, [(q.get('alt_ft'), len(q.get('w', q.get('nm'))), (q.get('w') or q['payload'])[0], (q.get('w') or q['payload'])[-1], (q.get('len_m') or q['nm'])[0], (q.get('len_m') or q['nm'])[-1]) for q in v])
