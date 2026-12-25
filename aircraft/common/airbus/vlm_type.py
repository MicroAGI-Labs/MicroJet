#!/usr/bin/env python3
"""Stability and control derivatives of every type in shape.py by the vortex lattice of a350-900/fdm/tools/vlm.py, with the A350-900 as the measuring stick:
the A350's values in gen_model.py were tied to NASA's 747 and then checked against flight recorder data, so for a new type
   value = A350 value x lattice(type) / lattice(A350)     for slopes and damping,       value = A350 value + lattice(type) - lattice(A350)    where the sign changes with lift.
Usage: vlm_type.py [types]     writes derivs/<type>.json (A350: derivs/a350-900.json)"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "../../a350-900/fdm/tools"); sys.path[:0] = [HERE, A]
from vlm import *
from shape import Shape, TYPES, Poly
r = np.radians
class Lattice:
    """model(M, flap) and the control panels of one type"""
    def __init__(self, name):
        s = Shape(name); self.s, self.name = s, name; w = s.w; self.S, self.b, self.mac = s.S, s.b, s.mac; self.ref = (s.lemac + .25 * s.mac, 0, -.6 if not name.startswith("a380") else -.9); self.FLAP, self.AIL = w["flaps"], w["ail"]; self.kind = w["tip"]["kind"]
        kink = w["zm"][1][0]; self.twist = np.array([(0, 4.2), (s.root, 4.0), (kink, 1.4), (.6 * s.tip, .2), (s.tip, -2.0)]).T; self.camb = np.array([(0, .004), (kink, .012), (s.tip, .018)]).T
        a, b = float(w["flaps"][0][0]), float(w["ail"][-1][1]); self.sy = np.unique(np.round(np.r_[0, .5 * s.root, s.root, np.concatenate([np.linspace(p, q, 5 if q - p > 6 else 3) for p, q in w["flaps"]]), np.concatenate([np.linspace(p, q, 3) for p, q in w["ail"]]), np.linspace(b, s.tip, 4)], 3))
        k = [0]; [k.append(i) for i in range(1, len(self.sy)) if self.sy[i] - self.sy[k[-1]] > .25 or i == len(self.sy) - 1]; self.sy = self.sy[k]
    def model(self, M, flap=0., ext=.13, bend=.075, gear=False):
        s = self.s; tip = bend * s.tip; flexw = lambda y: tip * max(0., min((y - s.root) / (s.tip - s.root), 1.08)) ** 2; inF = lambda y: any(a <= y <= b for a, b in self.FLAP)
        te = lambda y: float(s.te(y)) + (ext * float(s.chord(y)) if flap and inF(y) else 0); yz = lambda y: (y, float(s.zm(y)) + flexw(y))
        def slope(y, xc): return r(np.interp(y, *self.twist)) + 4 * np.interp(y, *self.camb) * (1 - 2 * xc) + (flap if flap and inF(y) and xc > .74 else 0) + (r(8) if flap and any(a <= y <= b for a, b in self.AIL) and xc > .75 else 0)
        S = [Surf('wing', self.sy, lambda y: float(s.le(y)), te, yz, slope, 8)]
        h = s.h; hb = h["b"] / 2; S.append(Surf('htail', np.r_[0, h["root"], np.linspace(h["root"] + .7, .86 * hb, 8), .92 * hb, .965 * hb], self.tipped(s.hle, h, s.t["tx"]), lambda y: float(s.hte(y)), lambda y: (y, float(s.hz(max(y, 1.0)))), None, 8))
        z0 = float(s.hz(1.0)) + .2; S.append(Surf('fin', np.r_[z0, 2.8 if self.kind != "fence" else 3.4, np.linspace(3.7 if self.kind != "fence" else 4.6, s.vtop - .5, 9), s.vtop], lambda z: float(s.vle(z)), lambda z: float(s.vte(z)), lambda z: (0., z), None, 8, mirror=False))
        zt = float(s.zm(s.tip)) + tip
        if self.kind == "fence":
            fc = np.array(s.w["tip"]["fence"]) + [0, s.dx, s.dx]; S.append(Surf('tip', np.linspace(-1.15, 1.15, 7), lambda v: float(np.interp(v, fc[:, 0], fc[:, 1])), lambda v: float(np.interp(v, fc[:, 0], fc[:, 2])), lambda v: (39.85, zt + v), None, 6))
        else:
            y1 = s.b / 2 - .02; S.append(Surf('tip', np.linspace(s.tip, y1, 6), lambda y: float(s.tle(y)), lambda y: float(s.tte(y)), lambda y: (y, zt + float(s.tz(y))), lambda y, xc: r(-1.0), 6))
        f = s.fus; x = np.unique(np.r_[f[:, 0], np.linspace(10, s.lemac + 3 * s.mac, 12)]); w = s.half(x); zt_, zb = s.crown(x), s.keel(x); zb = np.where((x > s.lemac - .9 * s.mac) & (x < s.lemac + 1.7 * s.mac), zb - .4, zb); x[0] = .02
        l, e, R = s.nacelle; pods = [Body([ex, ex + .4, ex + .55 * l, ex + e], [.86 * R, R, .98 * R, .66 * R], [.86 * R, R, .98 * R, .66 * R], z, y, 0) for ex, y, z in s.engines]
        return Model(S, [Body(x, np.maximum(w, .02), np.maximum(.5 * (zt_ - zb), .02), .5 * (zt_ + zb))] + pods, self.S, self.b, self.mac, self.ref, M)
    def tipped(self, le, h, tx):
        t = np.array(h["tip"]); y0 = t[0, 0]; return lambda y: float(np.interp(y, t[:, 0], t[:, 1] + tx)) if y > y0 else float(le(y))
    def ctl(self, m, al):
        """derivatives per rad: stabiliser, elevator, rudder (+ = trailing edge right), ailerons (right down, left up) with the hinge lines of the drawing"""
        s = self.s; u = {}; k = {q.name: i for i, q in enumerate(m.surfs)}; own = lambda n: m.own == k[n]; g = lambda c: m.control(al, c.astype(float)); hb = s.h["b"] / 2
        hinge = lambda le, te, hi, y: (float(hi(y)) - float(le(y))) / (float(te(y)) - float(le(y))); st = g(own('htail')); u['CL_stab'], u['Cm_stab'] = st[0], st[4]
        eh = np.mean([hinge(s.hle, s.hte, s.hel, y) for y in (2., 5., .8 * hb)]); el = g(own('htail') & (m.sm > s.h["root"]) & (m.sm < .90 * hb) & (m.xc > eh)); u['CL_elev'], u['Cm_elev'], u['hinge_elev'] = el[0], el[4], eh
        rh = np.mean([hinge(s.vle, s.vte, s.vhi, z) for z in (4., 7., 10.)]); ru = g(own('fin') & (m.sm > 2.5) & (m.xc > rh)); u['CY_rud'], u['Cl_rud'], u['Cn_rud'], u['hinge_rud'] = ru[2], ru[3], ru[5], rh
        for i, (a, b) in enumerate(self.AIL):
            y = .5 * (a + b); ah = hinge(s.le, s.te, s.ail_x, y); p = own('wing') & (m.sm > a) & (m.sm < b) & (m.xc > ah - .02); q = m.control(al, p * (m.side * 1.0)); u[f'Cl_ail_{i}'], u[f'Cn_ail_{i}'], u[f'hinge_ail_{i}'] = q[3], q[5], ah
        return u
CASES = {'clean M0.2': (.2, .55, 0), 'clean M0.5': (.5, .5, 0), 'clean M0.7': (.7, .5, 0), 'clean M0.85': (.85, .5, 0), 'conf 2': (.24, 1.2, .30), 'conf full': (.21, 1.45, .55)}
def run(name):
    L = Lattice(name) if name != "a350-900" else None
    if L is None:
        import vlm_a350 as a5
    out = {}
    for n, (M, CL, fl) in CASES.items():
        m = L.model(M, fl) if L else a5.model(M, fl); a = m.alpha_for(CL); D = m.derivs(a); C = L.ctl(m, a) if L else {(k.replace('in', '0').replace('out', '1') if 'ail' in k else k): v for k, v in a5.controls(m, a).items()}
        no = m.solve(0.)[0]; out[n] = dict(alpha=float(np.degrees(a)), CL0=float(no), **{k: float(v) for k, v in D.items()}, **{k: float(v) for k, v in C.items()})
    return out
if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, "derivs"), exist_ok=True); T = sys.argv[1:] or ["a350-900"] + list(TYPES)
    for t in T:
        o = run(t); json.dump(o, open(os.path.join(HERE, "derivs", t + ".json"), "w"), indent=1); q = o['clean M0.2']; f = o['conf full']; print(t, 'alpha %.1f / FULL %.1f' % (q['alpha'], f['alpha']), ' '.join(f"{k} {q[k]:.3f}" for k in ('CLa', 'Cma', 'CLq', 'Cmq', 'CYb', 'Clb', 'Cnb', 'Clp', 'Cnp', 'Clr', 'Cnr', 'CL_stab', 'Cm_stab', 'CL_elev', 'Cm_elev', 'CY_rud', 'Cn_rud', 'Cl_rud', 'Cl_ail_0', 'Cl_ail_1')), flush=True)
