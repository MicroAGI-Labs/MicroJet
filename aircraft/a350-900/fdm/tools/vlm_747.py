#!/usr/bin/env python3
"""How far can the vortex lattice be trusted?  The 747 of NASA CR-2144: geometry scaled from its figure IX-2 (page 213), derivatives from tables IX-1, IX-2 and the figures on pages 220-226."""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from vlm import *
I = np.interp; r = np.radians
# wing (y: x of leading / trailing edge) scaled from the plan view; extended to the centre line
wl = lambda y: 20.3 + .885 * (y - 3.5); wt = lambda y: I(y, [0, 3.5, 13.2, 29.82], [33.9, 34.6, 37.8, 47.5]); wz = lambda y: -2.1 + np.maximum(y - 3.0, 0) * .1228 + 1.5 * (np.maximum(np.abs(y) - 3, 0) / 26.8) ** 2      # 7 deg dihedral, about 1.5 m of bending in 1 g flight
twist = lambda y: r(I(y, [0, 3.5, 13.2, 29.82], [2.0, 2.0, 1.0, -1.5]))
FL = ((3.5, 11.6), (13.6, 20.8))                                                                         # flap span from the plan view
def wingslope(flap):
    def f(s, xc): v = twist(s) + r(2.0) * (1 - 2 * xc) ; return v + (flap if any(a < s < b for a, b in FL) and xc > .72 else 0)
    return f
hl = lambda y: 56.2 + .927 * y; ht = lambda y: 65.75 + .285 * y; hz = lambda y: 2.7 + .15 * y
vl = lambda z: 54.3 + 1.11 * (z - 4.4); vt = lambda z: 65.4 + .365 * (z - 4.35)
def model(M, flap=0., eh=1.0, ext=.22):                                                                 # flap: slope in rad; the slotted flaps also run aft by ext of the chord
    te = (lambda y: wt(y)) if not flap else (lambda y: wt(y) + ext * (wt(y) - wl(y)) * any(a - 1e-6 <= y <= b + 1e-6 for a, b in FL))
    w = Surf('wing', np.r_[0, 1.75, np.linspace(3.5, 11.6, 7), np.linspace(13.6, 20.8, 7), tipspace(20.8, 29.82, 8)[1:]], wl, te, lambda s: (s, wz(s)), wingslope(flap), 8)
    h = Surf('htail', np.r_[0, tipspace(1.2, 11.05, 10)], hl, ht, lambda s: (s, hz(s)), None, 6, eff=eh)
    v = Surf('fin', np.r_[2.7, 4.3, tipspace(4.4, 14.5, 10)[1:]], vl, vt, lambda s: (0 * s, s), None, 8, mirror=False)
    x = np.array([0, 1, 2.5, 5, 8, 12, 45, 50, 55, 60, 65, 68.6]); hw = np.array([0, .9, 1.7, 2.6, 3.1, 3.3, 3.3, 3.1, 2.4, 1.6, .7, 0]); hh = np.array([0, 1.0, 1.9, 3.0, 3.8, 4.0, 3.75, 3.4, 2.7, 1.9, 1.0, 0]); zc = I(x, [0, 5, 12, 45, 68.6], [-.5, 0, .0, .1, 3.0])
    B = [Body(x, hw, hh, zc)] + [Body([a, a + .3, a + 4.5, a + 5.8], [1.1, 1.25, 1.2, .7], [1.1, 1.25, 1.2, .7], z, y, 0) for a, z, y in ((24.2, -3.4, 12.0), (24.2, -3.4, -12.0), (32.6, -2.3, 21.0), (32.6, -2.3, -21.0))]
    return Model([w, h, v], B, 511.0, 59.64, 8.324, (31.35, 0, -.4), M)
K = ['CLa', 'Cma', 'CLq', 'Cmq', 'CYb', 'Clb', 'Cnb', 'Clp', 'Cnp', 'Clr', 'Cnr']
#      Mach  CL   flap                 CLa   Cma   CLq   Cmq    CYb   Clb   Cnb   Clp    Cnp    Clr   Cnr
REF = {'landing, flaps 30, 131 kt': (.198, 1.76, .74, [5.67, -1.45, 5.65, -21.4, -1.08, -.281, .184, -.502, -.222, .195, -.36]),
       'approach, flaps 20, 165 kt': (.249, 1.11, .425, [5.70, -1.26, 5.4, -20.8, -.96, -.221, .150, -.45, -.121, .101, -.30]),
       'clean, sea level, M 0.45': (.45, .386, 0, [4.4, -.97, None, -18.8, -.86, -.178, .143, -.32, -.033, .117, -.254]),
       'clean, 20 000 ft, M 0.5': (.5, .68, 0, [4.65, -1.15, None, -20.6, -.90, -.193, .147, -.325, -.070, .213, -.277]),
       'clean, 40 000 ft, M 0.7': (.7, .861, 0, [5.0, -1.14, None, -22.8, -.89, -.163, .170, -.32, -.060, .287, -.318]),
       'clean, 40 000 ft, M 0.8': (.8, .66, 0, [4.92, -1.02, None, -23.9, -.88, -.28, .195, -.33, -.041, .304, -.326])}
def compare():
    """{case: (NASA, VLM)} as dictionaries"""
    R = {}
    for n, (M, CL, fl, v) in REF.items(): m = model(M, fl); R[n] = (dict(zip(K, v)), m.derivs(m.alpha_for(CL)))
    return R
if __name__ == '__main__':
    rat = {k: [] for k in K}
    for n, (M, CL, fl, v) in REF.items():
        m = model(M, fl); a = m.alpha_for(CL); D = m.derivs(a); print(f'\n{n}: CL {CL}, alpha {np.degrees(a):.1f}'); print('        ' + ''.join(f'{k:>8}' for k in K)); print('  NASA  ' + ''.join(f'{x:8.3f}' if x is not None else '       -' for x in v)); print('  VLM   ' + ''.join(f'{D[k]:8.3f}' for k in K))
        for k, x in zip(K, v):
            if x is not None: rat[k].append(D[k] / x)
    m = model(.249, .425); a = m.alpha_for(1.11); k = lambda i, a_, b_, xh: ((m.own == i) & (m.sm > a_) & (m.sm < b_) & (m.xc > xh)).astype(float)
    e = m.control(a, k(1, 1.6, 10.6, .70)); u = m.control(a, k(2, 4.4, 14.2, .66)); s = m.control(a, k(1, 0, 11.1, 0)); print(f'\ncontrols, flaps 20: elevator CL {e[0]:.3f} (NASA .338)  Cm {e[4]:.3f} (-1.34);  rudder CY {-u[2]:.3f} (.175)  Cn {u[5]:.3f} (.109);  stabiliser Cm {s[4]:.2f}')
    print('\nratio VLM / NASA, mean and spread'); [print(f'  {k:4} {np.mean(x):5.2f}   {min(x):5.2f} .. {max(x):5.2f}') for k, x in rat.items()]
