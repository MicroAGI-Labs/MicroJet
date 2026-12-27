#!/usr/bin/env python3
"""Fuselage of the seven Boeing types out of the traced 3-view drawings (trace/<type>.json) -> lines.json, in the frame of the simulator (x aft of the nose tip, y right, z up from the middle between crown and keel of the constant section):
   crown, keel, half: [x, value] along the length;  section: [angle from the crown in degrees, radius] of the constant part read off the front view (747: also the part behind the upper deck);  ground: height of the drawn ground line;
   windows, doors, panes: openings of the side view.          usage: read_lines.py [type ..] [--pic]"""
import json, os, sys; import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import views
#   c: stations of the constant part; nose: up to here the outline is simply the highest / lowest line; fin: front of the fin on the crown; cs, ks, hs: point (x, height in the drawing / half breadth) on the rear crown, keel and side from which the line is
#   followed forward; ce, ke: end points where the tailplane hides the line; side: side of the body free of wing and engines; keel: front end of the free rear keel
T = {'b727-200': dict(c=(8.5, 14.), fin=30.5, cs=(39.9, 4.20), ce=[(41.5, 3.95)], ks=(39.0, 2.78), ke=[(39.95, 2.97), (41.5, 3.20)], keel=28.5, side=(17, 27), hs=(40., .60), he=[(41.5, .37)]),
     'b737-800': dict(c=(10., 12.), fin=28.4, cs=(36.5, 5.25), ce=[(37.2, 5.16), (38.0, 4.84)], ks=(37., 3.76), ke=[(37.47, 3.90), (37.65, 3.98), (37.9, 4.36), (38.0, 4.80)], keel=24.5, side=(11, 23), hs=(37.4, .36), he=[(37.95, .14)]),
     'b747-400': dict(top=31., c=(39.5, 43.), fin=52.5, cs=(65., 10.02), ce=[(67.4, 10.02), (67.9, 9.93), (68.3, 9.62), (68.62, 9.0), (68.66, 8.8)], ks=(62., 6.30), ke=[(67.4, 7.46), (67.9, 7.62), (68.3, 8.05), (68.62, 8.7), (68.66, 8.8)], keel=42., side=(20, 40), hs=(66., .75), he=[(68.0, .37), (68.5, .2), (68.66, .02)]),
     'b757-200': dict(c=(8.5, 13.), fin=35.8, cs=(44., 5.62), ce=[(46.95, 4.94)], ks=(45., 3.89), ke=[(46.95, 4.60)], keel=31., side=(15, 30), hs=(45.5, .84), he=[(46.95, .16)]),
     'b767-300er': dict(c=(9., 16.), fin=42.3, cs=(50., 6.63), ce=[(51.6, 6.39), (52.4, 6.21), (53.1, 5.97), (53.65, 5.70)], ks=(50., 4.18), ke=[(52.7, 4.80), (53.2, 5.03), (53.65, 5.35)], keel=36., side=(18, 31), hs=(52., .73), he=[(53.6, .28), (53.66, .2)]),
     'b777-300er': dict(c=(12., 23.), fin=59.7, cs=(70., 8.79), ce=[(71.4, 8.65), (73.05, 8.46)], ks=(70., 6.54), ke=[(72.87, 7.20), (73.05, 7.9)], keel=47., side=(25, 44), hs=(71., .53), he=[(72.9, .09), (73.05, .05)]),
     'b787-9': dict(c=(11., 18.), fin=48.8, cs=(58., 7.33), ce=[(59.5, 7.05), (61.05, 6.71), (62.0, 6.48)], ks=(60., 5.42), ke=[(62.0, 6.02)], keel=40., side=(20, 37), hs=(60., .62), he=[(62.0, .24)])}
class View:
    def __init__(s, L): s.a = np.concatenate([q[:-1] for q in L]); s.b = np.concatenate([q[1:] for q in L])
    def cut(s, k, v):
        a, b = s.a, s.b; m = ((a[:, k] - v) * (b[:, k] - v) <= 0) & (a[:, k] != b[:, k]); a, b = a[m], b[m]; return a[:, 1 - k] + (v - a[:, k]) / (b[:, k] - a[:, k]) * (b[:, 1 - k] - a[:, 1 - k])
def track(V, x0, v0, xs, tol=.035, sg=0):
    """follows one line through the crossings, bridging short gaps"""
    P = [(x0, v0)]; miss = 0
    for x in xs:
        if abs(x - P[-1][0]) < 1e-6: continue
        k = P[-min(len(P), 6):]; s = (k[-1][1] - k[0][1]) / (k[-1][0] - k[0][0]) if len(k) > 1 else 0.; p = P[-1][1] + s * (x - P[-1][0]); c = V.cut(0, x)
        if len(c):
            i = np.argmin(np.abs(c - p)); t = tol + abs(x - P[-1][0]) * .10
            if abs(c[i] - p) < t: P.append((x, float(c[i])))
    return P
def thin(P, e=.0025):
    """drops points that lie on the line between their neighbours"""
    P = np.array(sorted({round(a, 4): b for a, b in P}.items())); keep = [0, len(P) - 1]
    def rec(i, j):
        if j < i + 2: return
        l = P[i, 1] + (P[j, 1] - P[i, 1]) * (P[i + 1:j, 0] - P[i, 0]) / (P[j, 0] - P[i, 0]); d = np.abs(P[i + 1:j, 1] - l); k = int(np.argmax(d))
        if d[k] > e: m = i + 1 + k; keep.append(m); rec(i, m); rec(m, j)
    rec(0, len(P) - 1); return [[round(float(a), 3), round(float(b), 3)] for a, b in P[sorted(keep)]]
def run(n):
    t = T[n]; d = views.get(n); ground = [q for q in d['side'] if len(q) == 2 and abs(q[1][0] - q[0][0]) > 25 and max(q[0][1], q[1][1]) < .8]; S = View([q for q in d['side'] if not any(q is g for g in ground)]); Q = View(d['plan']); a, b = t['c']; xc = (a + b) / 2; J = np.arange
    y = Q.cut(0, xc); y = y[np.abs(y) < 3.6]; yc = (y.max() + y.min()) / 2; hb = (y.max() - y.min()) / 2; ex = lambda V, x, f: next(f(V.cut(0, x + e)) for e in (0, .003, .01, .03, .06, .1) if len(V.cut(0, x + e))); near = lambda x: np.r_[.004, .01, .02, .04, .07, .1, .15, .2, .3, .4, .55, .7, .85, J(1., x, .1)]
    snap = lambda V, p: (p[0], float(min(V.cut(0, p[0]), key=lambda v: abs(v - p[1]))))
    cr = [(x, float(ex(S, x, np.max))) for x in near(t.get('top', 5.))]; cr += track(S, *cr[-1], J(t.get('top', 5.), t['fin'], .1))[1:]; cr += track(S, *snap(S, t['cs']), J(t['cs'][0] - .1, t['fin'], -.1)) + t['ce']
    kl = [(x, float(ex(S, x, np.min))) for x in near(1.8)]; kl += track(S, *kl[-1], J(1.8, b + .1, .1))[1:]; kl += track(S, *snap(S, t['ks']), J(t['ks'][0] - .1, t['keel'], -.1)) + t['ke']
    if n == 'b747-400': kl = [(x, max(v, 2.812)) for x, v in kl if x < 10.] + [(x, 2.812) for x in (10., 20., 30., 39.)] + [(x, v) for x, v in kl if x > 39.5 and v < 4 + (x - 40) * .3 and not x < 44]          # the drawn bottom line ahead of the wing is that of the belly fairing (front view: body 2.79, fairing 2.54 above the same ground)
    hf = [(x, float((ex(Q, x, np.max) - ex(Q, x, np.min)) / 2)) for x in near(t['side'][0])]; hs = snap(Q, (t['hs'][0], t['hs'][1] + yc)); hf += [(x, v - yc) for x, v in track(Q, *hs, J(hs[0] - .1, t['side'][1], -.1))] + t['he']
    z0, z1 = (float(np.interp(xc, *np.array(sorted(P)).T)) for P in (kl, cr)); zc = (z0 + z1) / 2
    out = dict(centre_z=round(float(zc), 4), plan_y0=round(float(yc), 4), width=round(float(2 * hb), 3), height=round(float(z1 - z0), 3)); out['crown'] = thin([(x, v - zc) for x, v in cr]); out['keel'] = thin([(x, v - zc) for x, v in kl]); out['half'] = thin(hf); out['end'] = t['ce'][-1][0]
    g = [sorted(map(tuple, q)) for q in ground]; out['ground'] = [[round(float(p[0]), 3), round(float(p[1] - zc), 3)] for p in g[0]] if g else None; return out, d, zc, yc
if __name__ == '__main__':
    f = H + '/lines.json'; R = json.load(open(f)) if os.path.exists(f) else {}; a = [x for x in sys.argv[1:] if not x.startswith('-')] or list(T)
    for n in a:
        o, d, zc, yc = run(n); R[n] = dict(R.get(n, {}), **o); print(n, 'centre', o['centre_z'], 'plan y0', o['plan_y0'], 'size', o['width'], o['height'], 'points', len(o['crown']), len(o['keel']), len(o['half']), 'ground', o['ground'], 'end', o['crown'][-1], o['keel'][-1], o['half'][-1])
        if '--pic' in sys.argv:
            from PIL import Image, ImageDraw
            L = max(q[:, 0].max() for q in d['side']); w = 2400; k = w / L; im = Image.new('RGB', (w, int(k * 21)), 'white'); g = ImageDraw.Draw(im); c1, c2 = k * 7.2, k * 16.5
            for q in d['side']: g.line([(p[0] * k, c1 - (p[1] - zc) * k) for p in q], fill=(170, 170, 170))
            for q in d['plan']: g.line([(p[0] * k, c2 - (p[1] - yc) * k) for p in q], fill=(170, 170, 170))
            for key, c in (('crown', c1), ('keel', c1), ('half', c2)): g.line([(p[0] * k, c - p[1] * k) for p in o[key]], fill=(220, 0, 0), width=2)
            im.save(f'{H}/../../../shots/bo/ext/tr/lines_{n}.png')
    json.dump(R, open(f, 'w'))
