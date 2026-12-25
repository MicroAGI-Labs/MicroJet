#!/usr/bin/env python3
"""Ground effect of the A350-900 from the vortex lattice of vlm_a350.py with a mirror image below the runway.
The aircraft is turned to its angle of attack over a level runway, so the tail comes closer to the ground than the wing. Three shapes (clean, CONF 2,
CONF FULL) at several angles of attack fall on common curves: lift ratio against height and lift coefficient, pitching moment per unit of lift against height and angle of attack, induced
drag per lift squared against height. Those are written to ground.json, which gen_model.py reads.   Usage: vlm_ground.py"""
import numpy as np
from vlm_a350 import *
def rot(v, a): c, s = np.cos(a), np.sin(a); return np.c_[c * v[:, 0] + s * v[:, 2], v[:, 1], -s * v[:, 0] + c * v[:, 2]]     # nose up by a, wind along +x
class Ground:
    def __init__(self, m, al, hb):
        """hb: height of the aerodynamic reference point above the runway / span, None = free air"""
        R = np.asarray(m.ref); self.m = m; self.al = al; g = Model.__new__(Model); g.__dict__.update(m.__dict__); g.A, g.Bv, g.C, g.mid = (R + rot(v - R, al) for v in (m.A, m.Bv, m.C, m.mid)); g.N = rot(m.N, al); g.bodies = []
        zg = None if hb is None else R[2] - hb * m.b; self.g = g; F = np.array([1, 1, -1.])
        def inf(P, sm=False):
            v = g.influence(P, sm)
            if zg is not None: Q = P.copy(); Q[:, 2] = 2 * zg - Q[:, 2]; v = v + g.influence(Q) * F
            return v
        g.V = inf(g.C); g.K = np.einsum('ijk,ik->ij', g.V, g.N); g.Vm = inf(g.mid, True); g.inv = np.linalg.inv(g.K); self.up = m.upwash(m.C, al, 0, (0, 0, 0)); self.up = rot(self.up, al)
    def solve(self, ctl=None):
        g = self.g; W = np.tile([1., 0, 0], (len(g.C), 1)) + self.up; sl = g.sl + (0 if ctl is None else ctl); G = -g.inv @ ((W * g.N).sum(1) + sl * W[:, 0]); Vt = np.array([1., 0, 0]) + np.einsum('ijk,j->ik', g.Vm, G)
        F = 2 * G[:, None] * np.cross(Vt, g.Bv - g.A); M = np.cross(g.mid - g.ref, F).sum(0); f = F.sum(0) / g.S; tail = F[g.own == 1].sum(0)[2] / g.S; return np.array([f[2], f[0], M[1] / (g.S * g.c), tail])
HB = [.078, .085, .10, .12, .15, .20, .25, .30, .40, .50, .70, 1.0]
if __name__ == '__main__':
    rows = []
    for name, M, fl, als in (('clean', .24, 0, (4, 8, 10)), ('CONF 2', .24, .30, (2, 5, 8, 11)), ('CONF FULL', .21, .55, (0, 3, 6, 9))):
        m = model(M, fl, tip=1.4); el = panels(m, 'htail', .985, 8.58, .74)
        for a in als:
            q = Ground(m, np.radians(a), None); s0 = q.solve(); e0 = q.solve(el * 1e-2)[2] - s0[2]; print(f'{name}, angle of attack {a} deg, CL {s0[0]:.3f}')
            for hb in HB:
                if hb < .1 and a > 9: continue                                                    # the tail would touch the runway
                q = Ground(m, np.radians(a), hb); s = q.solve(); e = q.solve(el * 1e-2)[2] - s[2]; r = s[0] / s0[0]; rows.append((HB.index(hb), a, s0[0], r - 1, (s[2] - s0[2]) / s0[0], s[1] / s0[1] / r ** 2, e / e0))
                print(f"   h/b {hb:.2f}  lift x {r:.3f}  induced drag / CL^2 x {rows[-1][5]:.3f}  dCm {s[2] - s0[2]:+.4f} = {rows[-1][4]:+.4f} CL   elevator x {e / e0:.3f}")
    R = np.array(rows); CLS, AS = [.2, .6, 1.0, 1.4, 1.8, 2.2], [0, 4, 8, 12, 16]; out = dict(hb=HB + [1.5], cl=CLS, alpha=AS, lift=[], cm=[], ind=[]); err = np.zeros(2)
    for i in range(len(HB)):
        k = R[R[:, 0] == i]; a = np.polyfit(k[:, 2], k[:, 3], 2); b = np.polyfit(k[:, 1], k[:, 4], 2); w = k[k[:, 2] > .5]
        err = np.maximum(err, [abs(np.polyval(a, k[:, 2]) - k[:, 3]).max(), abs(np.polyval(b, k[:, 1]) - k[:, 4]).max()]); out['lift'].append([round(1 + max(0, float(np.polyval(a, c))), 4) for c in CLS]); out['cm'].append([round(min(0, float(np.polyval(b, min(c, 11)))), 4) for c in AS]); out['ind'].append(round(float(w[:, 5].mean()), 4))
    out['lift'].append([1.0] * len(CLS)); out['cm'].append([0.0] * len(AS)); out['ind'].append(1.0); json.dump(out, open(os.path.join(HERE, 'ground.json'), 'w')); print('largest misfit of the common curves: lift %.3f, moment per CL %.3f' % tuple(err)); print(json.dumps(out))
