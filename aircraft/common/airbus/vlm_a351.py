#!/usr/bin/env python3
"""Vortex lattice of the A350-1000: the A350-900 lattice (a350-900/fdm/tools/vlm_a350.py) with the longer fuselage, the wing 3.81 m and the tail 6.985 m further aft and the
trailing edge drawn out by 0.41 m along flaps and ailerons (wing area 464.3 instead of 443 m2).  Usage: vlm_a351.py [--ground] [--damage]
writes derivs/a350-1000.json, ground/a350-1000.json, damage/a350-1000.json"""
import json, os, sys, types, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "../../a350-900/fdm/tools"); sys.path[:0] = [HERE, A]
import vlm_a350 as a5
DW, DT, TEX, T = 3.81, 6.985, .41, "a350-1000"; PLUGS = ((17.0, 3.81), (43.6, 3.175)); S, MAC, LEMAC = 464.3, 9.13, 32.114
def patch():
    le, te, tl = a5.wle, a5.wte, a5.T; ext = lambda s: TEX * float(np.interp(s, [2.6, 3.4, 29.0, 29.6], [0, 1, 1, 0])); sh = lambda f: (lambda y: np.asarray(f(y)) + DT)
    a5.wle = lambda s: le(s) + DW; a5.wte = lambda s: te(s) + DW + ext(s); a5.T = types.SimpleNamespace(hle=sh(tl.hle), hte=sh(tl.hte), vle=sh(tl.vle), vte=sh(tl.vte)); F = a5.F
    def inv(x):                                                                                      # station of the A350-900 that has the same cross-section
        for a, d in PLUGS: x = np.where(x > a, np.maximum(a, x - d), x) if not np.isscalar(x) else (max(a, x - d) if x > a else x)
        return x
    def body():
        x = np.r_[0.02, .5, 1, 2, 3.5, 5.5, 8, 11, 19, 23, 28, 34, 40, 44, 49, 54, 57, 60, 63, 66, 69, 72.2]; q = [inv(float(v)) for v in x]; w = np.array([float(F.half_b(v)) for v in q]); zt, zb = np.array([float(F.z_top(v)) for v in q]), np.array([float(F.z_bot(v)) for v in q]); zb = np.where((x > 23.8) & (x < 46.8), zb - .45, zb); return a5.Body(x, w, .5 * (zt - zb), .5 * (zt + zb))
    a5.fus_body = body; pods = a5.pods
    def p2(on=(True, True)): return [a5.Body([v + DW for v in (21.2, 21.6, 25.3, 27.6)], [1.62, 1.86, 1.92, 1.30], [1.62, 1.86, 1.92, 1.30], -2.8, y, 0) for y, o in ((-10.5, on[0]), (10.5, on[1])) if o]
    a5.pods = p2; a5.S, a5.MAC, a5.LEMAC = S, MAC, LEMAC; a5.REF = (LEMAC + .25 * MAC, 0, -.6)
patch()
def run():
    out = {}
    for n, (M, CL, fl, _, _) in a5.CASES.items():
        m = a5.model(M, fl); a = m.alpha_for(CL); C = {(k.replace('in', '0').replace('out', '1') if 'ail' in k else k): v for k, v in a5.controls(m, a).items()}; out[n] = dict(alpha=float(np.degrees(a)), CL0=float(m.solve(0.)[0]), **{k: float(v) for k, v in m.derivs(a).items()}, **{k: float(v) for k, v in C.items()})
    return out
def script(name, sub, main=True):
    src = open(os.path.join(A, name)).read().replace("from vlm_a350 import *", "")
    for a, b in sub: assert a in src, a; src = src.replace(a, b)
    ns = {k: v for k, v in vars(a5).items() if not k.startswith("__")}; ns.update(__name__="__main__" if main else "x", __file__=os.path.join(A, name)); exec(compile(src, name, "exec"), ns)
if __name__ == '__main__':
    o = run(); json.dump(o, open(os.path.join(HERE, "derivs", T + ".json"), "w"), indent=1); q9 = json.load(open(os.path.join(HERE, "derivs/a350-900.json")))
    for c in ('clean M0.2', 'conf full'): print(c, ' '.join(f"{k} {o[c][k]:.3f}/{q9[c][k]:.3f}" for k in ('CLa', 'Cma', 'CLq', 'Cmq', 'CYb', 'Clb', 'Cnb', 'Clp', 'Cnp', 'Clr', 'Cnr', 'CL_stab', 'Cm_stab', 'Cm_elev', 'CY_rud', 'Cn_rud', 'Cl_rud', 'Cl_ail_0', 'Cl_ail_1')))
    if '--ground' in sys.argv: script('vlm_ground.py', [("os.path.join(HERE, 'ground.json')", repr(os.path.join(HERE, "ground", T + ".json")))])
    if '--damage' in sys.argv:
        f = tempfile.mktemp(); open(f, 'w').write('{\n "aero": 0,\n}\n'); script('vlm_damage.py', [("os.path.join(HERE, '../fdm.json')", repr(f)), ("sm *= 14800", "sm *= 16600"), ("fu *= 23490", "fu *= 23490")]); l = [x for x in open(f).read().split('\n') if x.startswith(' "damage_aero"')][0]; json.dump(json.loads(l.split(':', 1)[1].rstrip(',')), open(os.path.join(HERE, "damage", T + ".json"), "w")); os.remove(f)
