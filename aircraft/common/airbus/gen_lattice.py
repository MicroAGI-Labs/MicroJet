#!/usr/bin/env python3
"""Ground effect and damage tables of one type from its vortex lattice (vlm_type.py): the same calculations as a350-900/fdm/tools/vlm_ground.py and vlm_damage.py, for any shape.
usage: gen_lattice.py [types]     writes ground/<type>.json and damage/<type>.json, which gen_fdm.py picks up"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from vlm_type import *; from specs import SPEC, KGL
import importlib.util
src = open(os.path.join(A, "vlm_ground.py")).read().replace("from vlm_a350 import *", "from vlm import *"); ns = {"__name__": "vlm_ground_class"}; exec(compile(src, "vlm_ground.py", "exec"), ns); Ground, HB = ns["Ground"], ns["HB"]
W350 = np.array([2.98, 4.5, 6, 7.5, 9, 10.5, 12, 13.7, 15.4, 17, 18.7, 20.3, 22.4, 24.4, 26, 27.6, 29.07, 30.1, 31, 31.9, 32.6])
def ground(L):
    rows = []; span = L.b
    for M, fl, als in ((.24, 0, (4, 8, 10)), (.24, .30, (2, 5, 8, 11)), (.21, .55, (0, 3, 6, 9))):
        m = L.model(M, fl, bend=.045)
        for a in als:
            s0 = Ground(m, np.radians(a), None).solve()
            for hb in HB:
                if hb < .1 and a > 9: continue
                s = Ground(m, np.radians(a), hb).solve(); q = s[0] / s0[0]; rows.append((HB.index(hb), a, s0[0], q - 1, (s[2] - s0[2]) / s0[0], s[1] / s0[1] / q ** 2))
    R = np.array(rows); CLS, AS = [.2, .6, 1.0, 1.4, 1.8, 2.2], [0, 4, 8, 12, 16]; o = dict(hb=HB + [1.5], cl=CLS, alpha=AS, lift=[], cm=[], ind=[])
    for i in range(len(HB)):
        k = R[R[:, 0] == i]; a = np.polyfit(k[:, 2], k[:, 3], 2); b = np.polyfit(k[:, 1], k[:, 4], 2); w = k[k[:, 2] > .5]; o["lift"].append([round(1 + max(0, float(np.polyval(a, c))), 4) for c in CLS]); o["cm"].append([round(min(0, float(np.polyval(b, min(c, 11)))), 4) for c in AS]); o["ind"].append(round(float(w[:, 5].mean()), 4))
    o["lift"].append([1.0] * len(CLS)); o["cm"].append([0.0] * len(AS)); o["ind"].append(1.0); return o
def damage(L, p):
    s = L.s; rt = s.root; semi = s.b / 2; EDGE = rt + (W350 - 2.98) * (semi - .1 - rt) / (32.6 - 2.98); m = L.model(.4); own = {q.name: i for i, q in enumerate(m.surfs)}; left = m.side < 0; w, h, v, tp = (m.own == own[k] for k in ("wing", "htail", "fin", "tip")); out = {}; HR, HE = s.h["root"], s.h["b"] / 2
    sm = np.where(tp, np.maximum(m.sm, s.tip) if L.kind != "fence" else s.tip + .5, m.sm)                                    # position along the span, the tip device counts to the outermost strip
    pan = lambda q, y0, y1, xh, side=0: ((q.own == own["wing"]) & (q.sm > y0) & (q.sm < y1) & (q.xc > xh) & ((side == 0) | (q.side == side))).astype(float)
    def lin(dead):
        r = []
        for a in (0., 8.): d = m.solve(np.radians(a), dead=dead) - m.solve(np.radians(a)); c, z = np.cos(np.radians(a)), np.sin(np.radians(a)); r.append([d[0], d[3] * c - d[5] * z, d[4], d[5] * c + d[3] * z])
        r = np.array(r); return [x for k in range(4) for x in (round(float(r[0, k]), 5), round(float((r[1, k] - r[0, k]) / 8), 6))]
    K = np.r_[L.sy, semi]
    def cum(q):
        z = (q.own == own["wing"]) & (q.side < 0); f = np.array([q.F[z & (q.sm > a) & (q.sm < b), 2].sum() for a, b in zip(K[:-1], K[1:])]); f[-1] = q.F[(q.own == own["tip"]) & (q.side < 0), 2].sum(); return np.diff(np.interp(EDGE, K, np.r_[0, np.cumsum(f)]))
    def strips(q, al, ctl=None): q.solve(al, ctl=ctl, keep=True); return cum(q)
    out["wing_cut"] = [[round(float(y), 1), lin((w & left & (m.sm > y)) | (tp & left))] for y in EDGE[[6, 9, 11, 13, 16, 18]]]
    eh = float(np.mean([(float(s.hel(y)) - float(s.hle(y))) / (float(s.hte(y)) - float(s.hle(y))) for y in (2., 5., .8 * HE)]))
    out["stab"] = lin(h & left & (m.sm > HR)); out["elevator"] = lin(h & left & (m.sm > HR) & (m.sm < .9 * HE) & (m.xc > eh)); e = 1e-3; f = lambda dead: ((m.solve(np.radians(3), e, dead=dead) - m.solve(np.radians(3), -e, dead=dead)) / (2 * e))[[2, 3, 5]]; whole = f(None)
    out["fin_cut"] = [[round(z, 1), [round(float(x), 4) for x in f(v & (m.sm > z)) - whole]] for z in (.18 * s.vtop, .45 * s.vtop, .72 * s.vtop)]; out["slats"] = .55; F = L.FLAP; F2 = [F[0], (F[1][0], F[-1][1])]
    n = L.model(.24, .30); a = np.radians(6); k0 = n.solve(a); tot = n.solve(a, ctl=-.30 * sum(pan(n, *y, .74) for y in F))
    for nm, y in zip(("flap_in", "flap_out"), F2): d = n.solve(a, ctl=-.30 * pan(n, *y, .74, -1)) - k0; out[nm] = dict(share=round(float(d[0] / (tot[0] - k0[0])), 4), arm=round(float(d[3] / d[0] * L.b), 2), cm_cl=round(float(d[4] / d[0]), 3))
    c = [m.solve(np.radians(x))[0] for x in (2., 8.)]; k = (c[1] - c[0]) / 6; out["alpha_cl"] = [round(float(2 - c[0] / k), 3), round(float(k), 5)]
    c = [m.solve(np.radians(x))[0] for x in (0., 6.)]; F0, F1 = strips(m, 0.), strips(m, np.radians(6)); add = (F1 - F0) / (c[1] - c[0]); basic = F0 - add * c[0]; u = .1 * sum(pan(n, *y, .74) for y in F); fl = (strips(n, a, u) - strips(n, a)) / (n.solve(a, ctl=u)[0] - k0[0])
    def anti(y0, y1, xh): u = .1 * (pan(m, y0, y1, xh, 1) - pan(m, y0, y1, xh, -1)); d = strips(m, np.radians(3), u) - strips(m, np.radians(3)); D = m.solve(np.radians(3), ctl=u) - m.solve(np.radians(3)); return d / D[3]
    d = strips(m, np.radians(3)); m.solve(np.radians(3), 0, .03, keep=True); damp = (cum(m) - d) / .03; y = .5 * (EDGE[1:] + EDGE[:-1]); dy = np.diff(EDGE); le = lambda q: float(s.le(q)) if q < s.tip else float(s.tle(q)); te = lambda q: float(s.te(q)) if q < s.tip else float(s.tte(q)); ch = np.array([max(te(q) - le(q), .4) for q in y]); tc = np.array([float(s.tc(min(q, s.tip))) for q in y])
    box = ch ** 2 * tc * dy; ms = ch ** 1.6 * dy; ms *= .052 * p["mtow"] * (.96 if L.name.startswith("a380") else 1) / ms.sum(); fu = np.where((y > rt + .08 * semi) & (y < .87 * semi), box, 0); fu *= p["wing_l"] * KGL / 2 / fu.sum(); A2 = L.AIL; ai = A2[0]; ao = (A2[1][0], A2[-1][1]) if len(A2) > 1 else ai; sp = s.w["spoilers"]; r = lambda x, k: [round(float(z), k) for z in x]
    out["strips"] = dict(edge=r(EDGE, 3), chord=r(ch, 3), tc=r(tc, 4), x=r([le(q) + .4 * (te(q) - le(q)) for q in y], 2), z=r([float(s.zm(min(q, s.tip))) for q in y], 2), basic=r(basic, 4), add=r(add, 4), flap=r(fl, 4), ail_in=r(anti(*ai, .75), 3), ail_out=r(anti(*ao, .75), 3), spoiler=r(anti(sp[0][0] + .2 * semi * 0, sp[-1][1], .65), 3), damp=r(damp, 3), structure_kg=r(ms, 1), fuel_kg=r(fu, 1)); return out
if __name__ == "__main__":
    for k in ("ground", "damage"): os.makedirs(os.path.join(HERE, k), exist_ok=True)
    for t in sys.argv[1:] or list(SPEC):
        L = Lattice(t); g = ground(L); json.dump(g, open(os.path.join(HERE, "ground", t + ".json"), "w")); d = damage(L, SPEC[t]); json.dump(d, open(os.path.join(HERE, "damage", t + ".json"), "w")); q = d["strips"]
        print(t, "lift x near ground", g["lift"][0], "pitch", g["cm"][0], "ind", g["ind"][:3], "| wing cut", d["wing_cut"][2], "stab", d["stab"], "| flap in/out", d["flap_in"], d["flap_out"], "| sum of strips add %.1f (S/2 %.1f)" % (sum(q["add"]), L.S / 2), flush=True)
