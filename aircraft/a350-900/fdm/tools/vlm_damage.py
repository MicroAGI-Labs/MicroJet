#!/usr/bin/env python3
"""What the aircraft loses when parts of it are gone: vortex lattice of the A350-900 with the panels of that part carrying no lift.
Writes the "damage_aero" line of ../fdm.json.  Coefficients per side LEFT (mirror the signs of roll, yaw, side force for the right side), about 25 % MAC, body axes, alpha in degrees:
c = [CL0, CLa, Cl0, Cla, Cm0, Cma, Cn0, Cna] so that dCL = CL0 + CLa * alpha and so on."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from vlm_a350 import *
EDGE = np.array([2.98, 4.5, 6, 7.5, 9, 10.5, 12, 13.7, 15.4, 17, 18.7, 20.3, 22.4, 24.4, 26, 27.6, 29.07, 30.1, 31, 31.9, 32.6])
def lin(m, dead=None, ctl=None, part=None):
    """difference to the whole aircraft at two angles of attack"""
    v = []
    for a in (0., 8.):
        d = m.solve(np.radians(a), dead=dead, ctl=ctl) - m.solve(np.radians(a)); c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); v.append([d[0], d[3] * c - d[5] * s, d[4], d[5] * c + d[3] * s])
    v = np.array(v); r = []
    for k in range(4): r += [round(float(v[0, k]), 5), round(float((v[1, k] - v[0, k]) / 8), 6)]
    return r
def strips(m, al, ctl=None):
    """vertical force of each wing strip of the left side, divided by q: area units (m2)"""
    if al is None: m.solve(0., ctl=ctl, keep=True)
    else: m.solve(al, ctl=ctl, keep=True)
    return cum(m)
def cum(m):
    """lift between the EDGE stations from the lattice strips (their own edges are different): cumulated and interpolated"""
    K = np.r_[0, 1.6, 2.98, 3.30, np.linspace(4.5, 10.5, 6), np.linspace(11.8, 20.3, 7), 22.4, 24.39, 26, 27.6, 29.07, 30.1, 31, 31.9, 32.7, float(W.SE)]; q = (m.own == 0) & (m.side < 0)
    f = np.array([m.F[q & (m.sm > lo) & (m.sm < hi), 2].sum() for lo, hi in zip(K[:-1], K[1:])]); return np.diff(np.interp(EDGE, K, np.r_[0, np.cumsum(f)]))
def alpha_ref(m):
    c = [m.solve(np.radians(a))[0] for a in (2., 8.)]; k = (c[1] - c[0]) / 6; return [round(2 - c[0] / k, 3), round(k, 5)]
if __name__ == '__main__':
    m = model(.4); L = m.side < 0; w, h, v = (m.own == k for k in range(3)); out = {}
    out['wing_cut'] = [[y, lin(m, dead=w & L & (np.abs(m.mid[:, 1]) > y))] for y in (12.0, 17.0, 20.4, 24.4, 29.0, 31.0)]
    out['stab'] = lin(m, dead=h & L & (m.sm > .985)); out['elevator'] = lin(m, dead=h & L & (m.sm > .985) & (m.sm < 8.58) & (m.xc > .74))
    e = 1e-3; f = lambda dead: ((m.solve(np.radians(3), e, dead=dead) - m.solve(np.radians(3), -e, dead=dead)) / (2 * e))[[2, 3, 5]]; whole = f(None)
    out['fin_cut'] = [[z, [round(float(x), 4) for x in f(v & (m.sm > z)) - whole]] for z in (2.0, 5.0, 8.0)]                 # dCY, dCl, dCn per rad of sideslip
    out['slats'] = 0.55
    n = model(.24, .30); a = np.radians(6); k0 = n.solve(a); tot = n.solve(a, ctl=-.30 * sum(panels(n, 'wing', y0, y1, .74) for y0, y1 in FLAP))
    for nm, (y0, y1) in zip(('flap_in', 'flap_out'), FLAP):
        d = n.solve(a, ctl=-.30 * panels(n, 'wing', y0, y1, .74, -1)) - k0; out[nm] = dict(share=round(float(d[0] / (tot[0] - k0[0])), 4), arm=round(float(d[3] / d[0] * B), 2), cm_cl=round(float(d[4] / d[0]), 3))   # share of the whole flap lift, rolling arm (m), pitching moment per lift
    # ---- spanwise loading, strip by strip: lift of a strip / q = basic (twist) + CL x additional + flap lift x flap + rolling-moment coefficients x aileron part ...; fdm/Damage.cpp adds it up to bending moment and torsion
    out['alpha_cl'] = alpha_ref(m); c = [m.solve(np.radians(x))[0] for x in (0., 6.)]; F0, F1 = strips(m, 0.), strips(m, np.radians(6)); add = (F1 - F0) / (c[1] - c[0]); basic = F0 - add * c[0]
    fl = lambda ctl: (strips(n, a, ctl) - strips(n, a), n.solve(a, ctl=ctl) - k0); d, D = fl(.1 * sum(panels(n, 'wing', y0, y1, .74) for y0, y1 in FLAP)); flap = (d - add * 0) / D[0]
    def anti(y0, y1, xh):
        u = .1 * (panels(m, 'wing', y0, y1, xh, 1) - panels(m, 'wing', y0, y1, xh, -1)); d = strips(m, np.radians(3), u) - strips(m, np.radians(3)); D = m.solve(np.radians(3), ctl=u) - m.solve(np.radians(3)); return d / D[3]          # per unit of rolling moment coefficient to the right (left wing up)
    pr = .03; d = strips(m, np.radians(3)); m.solve(np.radians(3), 0, pr, keep=True); damp = (cum(m) - d) / pr
    y = .5 * (EDGE[1:] + EDGE[:-1]); dy = np.diff(EDGE); ch = np.array([wte(v) - wle(v) for v in y]); tc = np.array([float(np.asarray(W.tc(np.array([v]))).ravel()[0]) for v in y]); box = ch ** 2 * tc * dy                              # volume of the wing box
    sm = ch ** 1.6 * dy; sm *= 14800 / sm.sum(); fu = np.where((y > 7) & (y < 28), box, 0)     # the centre tank reaches into the inner wing: 30 m3 per side need the box from about 7 to 28 m
    fu *= 23490 / fu.sum(); rnd = lambda v, k: [round(float(x), k) for x in v]
    out['strips'] = dict(edge=rnd(EDGE, 3), chord=rnd(ch, 3), tc=rnd(tc, 4), x=rnd([wle(v) + .4 * (wte(v) - wle(v)) for v in y], 2), z=rnd([wzt(v) for v in y], 2), basic=rnd(basic, 4), add=rnd(add, 4), flap=rnd(flap, 4), ail_in=rnd(anti(*AIL[0], .75), 3), ail_out=rnd(anti(*AIL[1], .75), 3), spoiler=rnd(anti(11., 20.2, .65), 3), damp=rnd(damp, 3), structure_kg=rnd(sm, 1), fuel_kg=rnd(fu, 1))
    print(json.dumps(out['strips'])); fn = os.path.join(HERE, '../fdm.json'); t = open(fn).read().split('\n'); line = ' "damage_aero": ' + json.dumps(out) + ','; i = [k for k, l in enumerate(t) if l.startswith(' "damage_aero"')]
    if i: t[i[0]] = line
    else: t.insert([k for k, l in enumerate(t) if l.startswith(' "aero"')][0] + 1, line)
    open(fn, 'w').write('\n'.join(t))
