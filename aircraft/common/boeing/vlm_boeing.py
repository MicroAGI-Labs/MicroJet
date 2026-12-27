#!/usr/bin/env python3
"""Stability and control derivatives of the Boeing types with the lattice of ../airbus/vlm_type.py (measuring stick: the A350-900, see there). Differences: relative stations for the smaller tails, tailplane on the fin (727).
Usage: vlm_boeing.py [types]     writes derivs/<type>.json"""
import importlib.util, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); AIR = os.path.join(HERE, "../airbus")
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
bo = load("bo_shape", os.path.join(HERE, "shape.py")); sys.path[:0] = [AIR]; vt = load("vlm_type", os.path.join(AIR, "vlm_type.py")); from vlm import *
r = np.radians; vt.Shape = bo.Shape
ZREF = {"b737-800": -.45, "b727-200": -.05, "b757-200": -.45, "b767-300er": -.55, "b777-300er": -.65, "b787-9": -.6, "b747-400": -.7, "b747-100": -.7}
class Lattice(vt.Lattice):
    def __init__(self, name): super().__init__(name); self.ref = (self.ref[0], 0, ZREF[name])
    def model(self, M, flap=0., ext=.13, bend=.075, gear=False):
        s = self.s; m = super().model(M, flap, ext, bend, gear); tail = s.h.get("on") == "fin"; S = [q for q in m.surfs if q.name != "fin"]; hb = s.h["b"] / 2
        z0 = float(s.crown(float(s.vle(s.vtop * .5)))) + .05 if tail else float(s.hz(1.0)) + .15; z1 = max(z0 + .3, s.v["le"][0][0]); top = s.vtop - (.15 if not tail else .0)
        fin = Surf('fin', np.unique(np.round(np.r_[z0, np.linspace(z1, top - .35, 10), top], 3)), lambda z: float(s.vle(z)), lambda z: float(s.vte(z)), lambda z: (0., z), None, 8, mirror=False); i = [q.name for q in m.surfs].index("fin"); S.insert(i, fin)
        return Model(S, m.bodies, self.S, self.b, self.mac, self.ref, M)
    def ctl(self, m, al):
        s = self.s; u = {}; k = {q.name: i for i, q in enumerate(m.surfs)}; own = lambda n: m.own == k[n]; g = lambda c: m.control(al, c.astype(float)); hb = s.h["b"] / 2; hi = lambda le, te, h, y: (float(h(y)) - float(le(y))) / (float(te(y)) - float(le(y)))
        st = g(own('htail')); u['CL_stab'], u['Cm_stab'] = st[0], st[4]; ys = (.3 * hb, .5 * hb, .78 * hb); eh = float(np.mean([hi(s.hle, s.hte, s.hel, y) for y in ys])); el = g(own('htail') & (m.sm > s.h["elev"][0][0]) & (m.sm < min(s.h["elev"][-1][0], .92 * hb)) & (m.xc > eh)); u['CL_elev'], u['Cm_elev'], u['hinge_elev'] = el[0], el[4], eh
        za, zb = s.v["hinge"][0][0], s.vtop; zz = (za + .25 * (zb - za), .5 * (za + zb), za + .75 * (zb - za)); rh = float(np.mean([hi(s.vle, s.vte, s.vhi, z) for z in zz])); ru = g(own('fin') & (m.sm > za) & (m.xc > rh)); u['CY_rud'], u['Cl_rud'], u['Cn_rud'], u['hinge_rud'] = ru[2], ru[3], ru[5], rh
        for i, (a, b) in enumerate(self.AIL):
            y = .5 * (a + b); ah = hi(s.le, s.te, s.ail_x, y); p = own('wing') & (m.sm > a) & (m.sm < b) & (m.xc > ah - .02); q = m.control(al, p * (m.side * 1.0)); u[f'Cl_ail_{i}'], u[f'Cn_ail_{i}'], u[f'hinge_ail_{i}'] = q[3], q[5], ah
        return u
vt.Lattice = Lattice
if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, "derivs"), exist_ok=True)
    for t in sys.argv[1:] or list(bo.TYPES):
        o = vt.run(t); json.dump(o, open(os.path.join(HERE, "derivs", t + ".json"), "w"), indent=1); q = o['clean M0.2']; f = o['conf full']; print(t, 'alpha %.1f / FULL %.1f' % (q['alpha'], f['alpha']), ' '.join(f"{k} {q[k]:.3f}" for k in q if k in ('CLa', 'Cma', 'CLq', 'Cmq', 'CYb', 'Clb', 'Cnb', 'Clp', 'Cnp', 'Clr', 'Cnr', 'CL_stab', 'Cm_stab', 'CL_elev', 'Cm_elev', 'CY_rud', 'Cn_rud', 'Cl_rud', 'Cl_ail_0', 'Cl_ail_1')), flush=True)
