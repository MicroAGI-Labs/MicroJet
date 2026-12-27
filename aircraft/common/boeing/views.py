#!/usr/bin/env python3
"""Boeing's 3-view CAD drawings as numbers in metres: trace/<type>.json with side (x aft of the nose, z up from the ground line), front (y right, z up from the ground) and plan (x aft of the nose, y right); lists of polylines.
   views.py [type ..]            writes the files and prints the sizes against the published ones
   views.py <type> plan|side|front x0 y0 x1 y1 <out.png>      a part of a view as a picture with a 1 m grid
   views.py <type> segs plan x0 y0 x1 y1 [min length]         the straight pieces in a box, longest first
   views.py <type> cut plan|side|front x|y|z <value> [..]     where the lines cross a station"""
import json, os, sys; import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
#      file, unit in metres, boxes (x0 y0 x1 y1) of side, front, plan in drawing units, published length, span, height
I = .0254
T = {'b727-200':   ('7272', I, (125, -335, 1975, 70), (-1360, -30, -60, 590), (125, 625, 1970, 1930), 46.69, 32.92, 10.36),
     'b737-800':   ('7378', I, (-70, 640, 1487, 1184), (-1712, -330, -357, 265), (-70, -1000, 1487, 352), 39.47, 34.32, 12.55),
     'b737-800w':  ('7378w', I, (-1, -1, 1555, 500), (1694, -40, 3106, 501), (-1, 610, 1555, 2027), 39.47, 35.79, 12.55),
     'b747-400':   ('7474', I, (4115, 3440, 6903, 4268), (570, 2030, 3131, 3008), (4115, 455, 6903, 3067), 70.67, 64.92, 19.40),
     'b757-200':   ('7572', I, (155, 560, 2025, 1084), (-1683, -145, -181, 515), (155, -1265, 2052, 231), 47.32, 38.05, 13.56),
     'b767-300er': ('7673', I, (90, 1270, 2257, 1971), (-2341, 80, -464, 900), (90, -938, 2283, 939), 54.94, 47.57, 15.85),
     'b777-300er': ('7773er', I * 500, (1.27, -2.9, 7.1, -1.38), (-5.25, -3.4, -.08, -1.38), (1.27, -.55, 7.1, 4.62), 73.86, 64.80, 18.5),
     'b787-9':     ('7879', I, (2560, -14, 5043, 660), (-381, -205, 1989, 575), (2560, 555, 5043, 2925), 62.81, 60.12, 17.02)}
def run(n):
    import cad; f, u, bs, bf, bp, Lg, sp, ht = T[n]; L = cad.load(f, .15 if u < 1 else .0004); out = {}
    def take(b): return [q for _, q in L if q[:, 0].min() >= b[0] and q[:, 0].max() <= b[2] and q[:, 1].min() >= b[1] and q[:, 1].max() <= b[3]]
    S, F, Q = take(bs), take(bf), take(bp); m = 2.5 / u; F = [q for q in F if not (len(q) == 2 and np.abs(q[1] - q[0]).min() < .002 * m and np.abs(q[1] - q[0]).max() > m)]                 # dimension and ground lines
    ex = lambda A: (np.concatenate(A).min(0), np.concatenate(A).max(0)); (s0, s1), (f0, f1), (p0, p1) = ex(S), ex(F), ex(Q)
    cy, cx = (p0[1] + p1[1]) / 2, (f0[0] + f1[0]) / 2; r = lambda A, g: [[[round(float(v), 4) for v in g(a)] for a in q] for q in A]
    out['side'] = r(S, lambda a: ((a[0] - s0[0]) * u, (a[1] - s0[1]) * u)); out['front'] = r(F, lambda a: ((a[0] - cx) * u, (a[1] - f0[1]) * u)); out['plan'] = r(Q, lambda a: ((a[0] - p0[0]) * u, (a[1] - cy) * u))
    os.makedirs(H + '/trace', exist_ok=True); json.dump(out, open(f'{H}/trace/{n}.json', 'w')); print(f'{n:11s} pieces {len(S)}/{len(F)}/{len(Q)}  length side {(s1 - s0)[0] * u:.2f} plan {(p1 - p0)[0] * u:.2f} ({Lg})  span front {(f1 - f0)[0] * u:.2f} plan {(p1 - p0)[1] * u:.2f} ({sp})  height side {(s1 - s0)[1] * u:.2f} front {(f1 - f0)[1] * u:.2f} ({ht})')
def get(n): return {k: [np.array(q) for q in v] for k, v in json.load(open(f'{H}/trace/{n}.json')).items()}
def pic(n, v, b, png, w=1500):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = b; k = w / (x1 - x0); h = int((y1 - y0) * k); im = Image.new('RGB', (w, h), 'white'); g = ImageDraw.Draw(im); t = lambda a: (float((a[0] - x0) * k), float(h - (a[1] - y0) * k)); st = 1 if x1 - x0 < 30 else 5
    for i in range(int(np.floor(x0)), int(x1) + 1, st): g.line([t((i, y0)), t((i, y1))], fill=(205, 222, 240)); g.text((t((i, y0))[0] + 2, h - 12), str(i), fill=(60, 90, 160))
    for i in range(int(np.floor(y0)), int(y1) + 1, st): g.line([t((x0, i)), t((x1, i))], fill=(205, 222, 240)); g.text((2, t((x0, i))[1] - 12), str(i), fill=(60, 90, 160))
    for q in get(n)[v]: g.line([t(a) for a in q], fill=(10, 10, 10), width=2)
    im.save(png)
def segs(n, v, b, mn=.5):
    o = []
    for q in get(n)[v]:
        # joins straight neighbours
        i = 0
        while i < len(q) - 1:
            j = i + 1; d = q[j] - q[i]
            while j < len(q) - 1 and abs(d[0] * (q[j + 1] - q[i])[1] - d[1] * (q[j + 1] - q[i])[0]) / (np.linalg.norm(d) + 1e-9) < .004 and np.dot(q[j + 1] - q[j], d) > 0: j += 1; d = q[j] - q[i]
            if np.linalg.norm(d) >= mn and min(q[i][0], q[j][0]) >= b[0] and max(q[i][0], q[j][0]) <= b[2] and min(q[i][1], q[j][1]) >= b[1] and max(q[i][1], q[j][1]) <= b[3]: o.append((np.linalg.norm(d), q[i], q[j]))
            i = j
    o.sort(key=lambda t: -t[0]); seen = set()
    for l, a, c in o:
        a, c = (a, c) if tuple(a) <= tuple(c) else (c, a); k = tuple(np.round([*a, *c], 2))
        if k not in seen: seen.add(k); print(f'  {l:6.2f} m  ({a[0]:.3f},{a[1]:.3f}) - ({c[0]:.3f},{c[1]:.3f})')
def cut(n, v, ax, vals):
    k = 0 if ax == 'x' else 1; V = get(n)[v]
    for c in vals:
        h = sorted({round(float(a[1 - k] + (c - a[k]) / (b[k] - a[k]) * (b[1 - k] - a[1 - k])), 3) for q in V for a, b in zip(q[:-1], q[1:]) if (a[k] - c) * (b[k] - c) <= 0 and a[k] != b[k]}); print(f'  {ax}={c}: {h}')
if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) > 1 and a[1] in ('plan', 'side', 'front'): pic(a[0], a[1], [float(x) for x in a[2:6]], a[6])
    elif len(a) > 1 and a[1] == 'segs': segs(a[0], a[2], [float(x) for x in a[3:7]], float(a[7]) if len(a) > 7 else .5)
    elif len(a) > 1 and a[1] == 'cut': cut(a[0], a[2], a[3], [float(x) for x in a[4:]])
    else:
        for n in a or T: run(n)
