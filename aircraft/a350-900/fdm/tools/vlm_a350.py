#!/usr/bin/env python3
"""Stability and control derivatives of the A350-900 from the shape of the 3D model (traced from the Airbus drawings), by vortex lattice.
The lattice has no viscosity and no flexible fuselage. Both are taken from the 747, for which flight-matched derivatives are published (NASA CR-2144):
  A350 = lattice(A350) x [NASA 747 / lattice(747)]   for damping and slopes,    A350 = lattice(A350) + [NASA 747 - lattice(747)]   for terms that change sign with lift.
Usage: vlm_a350.py          prints the table and writes derivs.json (a record of the lattice results; the values used are copied into gen_model.py by hand)."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../model/src')]
from vlm import *; import vlm_747 as b7
import wing as W, tail as T, fuselage as F
S, B, MAC, LEMAC = 443.0, 64.75, 9.13, 28.475; REF = (LEMAC + .25 * MAC, 0, -.6); r = np.radians
f1 = lambda f: (lambda s: float(np.asarray(f(np.array([float(s)]))).ravel()[0]))
wle, wte, wzt = f1(W.le), f1(W.te), f1(W.zte); inc, cam = f1(lambda s: W._inc(np.clip(s, W.Y0, W.SE))), f1(W.cam)
def wyz(tip): 
    def g(s): y, z = float(W.yz(np.array([s]))[0][0]), float(W.yz(np.array([s]))[1][0]); return min(y, s) if s < 20 else y, z + tip * float(W.flexw(np.array([y]))[0])
    return g
FLAP = [(3.30, 10.47), (10.53, 20.22)]; AIL = [(20.45, 24.385), (24.40, 29.07)]
def fus_body():
    x = np.r_[0.02, .5, 1, 2, 3.5, 5.5, 8, 11, 19, 21, 24, 30, 36, 40, 43.5, 47, 50, 53, 56, 59, 62, 65.2]; w = np.array([float(F.half_b(v)) for v in x]); zt, zb = np.array([float(F.z_top(v)) for v in x]), np.array([float(F.z_bot(v)) for v in x])
    zb = np.where((x > 20) & (x < 43), zb - .45, zb); return Body(x, w, .5 * (zt - zb), .5 * (zt + zb))
def pods(on=(True, True)): return [Body([21.2, 21.6, 25.3, 27.6], [1.62, 1.86, 1.92, 1.30], [1.62, 1.86, 1.92, 1.30], -2.8, y, 0) for y, o in ((-10.5, on[0]), (10.5, on[1])) if o]
def model(M, flap=0., ext=.13, tip=2.7, stab=0.):
    """flap: slope (rad) of the flap part of the camber line, tuned to the attitude; tip: wing bending (m)"""
    inF = lambda s: any(a <= s <= b for a, b in FLAP); te = lambda s: wte(s) + (ext * (wte(s) - wle(s)) if flap and inF(s) else 0)
    def slope(s, xc): return r(inc(s)) + 4 * cam(s) * (1 - 2 * xc) + (flap if flap and inF(s) and xc > .74 else 0) + (r(8) if flap and any(a <= s <= b for a, b in AIL) and xc > .75 else 0)
    w = Surf('wing', np.r_[0, 1.6, 2.98, 3.30, np.linspace(4.5, 10.5, 6), np.linspace(11.8, 20.3, 7), 22.4, 24.39, 26, 27.6, 29.07, 30.1, 31, 31.9, 32.7, W.SE], wle, te, wyz(tip), slope, 8)
    h = Surf('htail', np.r_[0, .985, np.linspace(2, 8.58, 8), 9.1, 9.6], f1(T.hle), f1(T.hte), lambda s: (s, 1.17 + (max(s, 0) - 1.3) * .1172), None, 8)
    v = Surf('fin', np.r_[1.2, 2.31, np.linspace(3.2, 10.6, 9), 11.1, 11.5], f1(T.vle), f1(T.vte), lambda s: (0., s), None, 8, mirror=False)
    return Model([w, h, v], [fus_body()] + pods(), S, B, MAC, REF, M)
def panels(m, name, y0, y1, xh, side=0):
    """slope field of a control surface: name, span range, hinge (fraction of chord); side 0 both, else +-1"""
    k = [i for i, u in enumerate(m.surfs) if u.name == name][0]; return ((m.own == k) & (m.sm > y0) & (m.sm < y1) & (m.xc > xh) & ((side == 0) | (m.side == side))).astype(float)
def controls(m, al):
    """derivatives per rad: stabiliser, elevator, rudder (+ = trailing edge right), ailerons (right down, left up), incl. the part of the hinge panel that is not covered"""
    u = {}; g = lambda c: m.control(al, c); st = m.control(al, panels(m, 'htail', 0, 9.6, 0)); u['CL_stab'], u['Cm_stab'] = st[0], st[4]
    el = m.control(al, panels(m, 'htail', .985, 8.58, .74)); u['CL_elev'], u['Cm_elev'] = el[0], el[4]
    ru = m.control(al, panels(m, 'fin', 2.31, 11.5, .66)); u['CY_rud'], u['Cl_rud'], u['Cn_rud'] = ru[2], ru[3], ru[5]
    for n, (a, b) in zip(('in', 'out'), AIL): d = panels(m, 'wing', a, b, .75, 1) - panels(m, 'wing', a, b, .75, -1); q = m.control(al, d); u['Cl_ail_' + n], u['Cn_ail_' + n] = q[3], q[5]
    return u
CASES = {'clean M0.2': (.2, .55, 0, 'clean, sea level, M 0.45', None), 'clean M0.5': (.5, .5, 0, 'clean, 20 000 ft, M 0.5', None), 'clean M0.7': (.7, .5, 0, 'clean, 40 000 ft, M 0.7', None), 'clean M0.85': (.85, .5, 0, 'clean, 40 000 ft, M 0.8', None),
         'conf 2': (.24, 1.2, .30, 'approach, flaps 20, 165 kt', 5.6), 'conf full': (.21, 1.45, .55, 'landing, flaps 30, 131 kt', 5.6)}
if __name__ == '__main__':
    R = b7.compare(); K = b7.K; print('                   ' + ''.join(f'{k:>8}' for k in K)); OUT = {}
    for n, (M, CL, fl, ref, alt) in CASES.items():
        m = model(M, fl); a = m.alpha_for(CL); D = m.derivs(a); N, V = R[ref]; C = controls(m, a)
        mul = {k: D[k] * N[k] / V[k] if N[k] is not None else None for k in K}; add = {k: D[k] + N[k] - V[k] if N[k] is not None else None for k in K}
        print(f'{n:12} a={np.degrees(a):4.1f}'); [print(f'   {t:14}  ' + ''.join(f'{x[k]:8.3f}' if x[k] is not None else '       -' for k in K)) for t, x in (('lattice', D), ('x 747 ratio', mul), ('+ 747 offset', add))]
        print('    controls    ' + '  '.join(f'{k} {v:.3f}' for k, v in C.items())); OUT[n] = dict(M=M, CL=CL, alpha=float(np.degrees(a)), lattice={k: float(v) for k, v in D.items()}, mul=mul, add=add, controls={k: float(v) for k, v in C.items()})
    json.dump(OUT, open(os.path.join(HERE, 'derivs.json'), 'w'), indent=1, default=lambda v: None if v is None else float(v))
