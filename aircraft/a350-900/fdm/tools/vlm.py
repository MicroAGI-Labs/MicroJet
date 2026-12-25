#!/usr/bin/env python3
"""Vortex-lattice method for whole aircraft: horseshoe lattice on every lifting surface, Prandtl-Glauert compressibility, slender-body fuselage and nacelles.
Axes: x aft, y right, z up (metres). Forces by Kutta-Joukowski on the bound legs with the complete local velocity, so the parts that depend on lift
(dihedral effect of sweep, roll due to yaw, yaw due to roll) come out as well.   Used by vlm_a350.py; checked on the 747 by vlm_747.py."""
import numpy as np

class Surf:
    """one half-surface given by functions of a spanwise parameter s: le(s), te(s) -> x;  yz(s) -> y, z;  slope(s, xc) -> camber-line slope incl. incidence (rad, nose-up positive)"""
    def __init__(self, name, s, le, te, yz, slope=None, nc=8, mirror=True, hinge=None, group=None, eff=1.0):
        self.name, self.s, self.le, self.te, self.yz, self.nc, self.mirror, self.eff = name, np.asarray(s, float), le, te, yz, nc, mirror, eff
        self.slope = slope or (lambda s, xc: 0 * xc); self.hinge = hinge or {}; self.group = group or name

class Body:
    """slender body: x stations, half width, half height, centre height"""
    def __init__(self, x, w, h, zc=0.0, y=0.0, k=1.0): self.x, self.w, self.h = (np.asarray(v, float) for v in (x, w, h)); self.zc = np.broadcast_to(np.asarray(zc, float), self.x.shape); self.y, self.k = y, k

class Model:
    def __init__(self, surfs, bodies, S, b, c, ref, M=0.0):
        self.S, self.b, self.c, self.ref, self.B, self.bodies = S, b, c, np.asarray(ref, float), np.sqrt(1 - M * M), bodies
        A, Bv, C, N, dS, cs, xc, sm, own, side, strip, wd, ch, hin = ([] for _ in range(14)); ns = 0
        for k, u in enumerate(surfs):
            for sg in ((1, -1) if u.mirror else (1,)):
                for j in range(len(u.s) - 1):
                    s0, s1 = u.s[j] + 1e-4, u.s[j + 1] - 1e-4; m = .5 * (s0 + s1); P = lambda s, f: np.array([u.le(s) + f * (u.te(s) - u.le(s)), u.yz(s)[0] * sg, u.yz(s)[1]], float)
                    for i in range(u.nc):
                        f0, f1 = i / u.nc, (i + 1) / u.nc; fb, fc = f0 + .25 / u.nc, f0 + .75 / u.nc; a, b_ = P(s0, fb), P(s1, fb); cp = P(m, fc)
                        if sg < 0: a, b_ = b_, a
                        t = P(m, f1) - P(m, f0); sp = P(s1, f0) - P(s0, f0); sp = sp * (1 if sg > 0 else -1); sp[0] = 0; n = np.cross([1., 0, 0], sp); n /= np.linalg.norm(n) + 1e-12
                        A.append(a); Bv.append(b_); C.append(cp); N.append(n); own.append(k); side.append(sg); strip.append(ns); xc.append(fc); sm.append(m); wd.append(np.linalg.norm(sp)); ch.append(float(u.te(m) - u.le(m))); dS.append(u.slope(m, fc))
                    ns += 1
        self.A, self.Bv, self.C, self.N = map(np.array, (A, Bv, C, N)); self.sl = np.array(dS, float); self.own, self.side, self.strip, self.xc, self.sm, self.wd, self.ch = map(np.array, (own, side, strip, xc, sm, wd, ch)); self.surfs = surfs
        self.mid = .5 * (self.A + self.Bv); self.eff = np.array([surfs[k].eff for k in self.own]); self.V = self.influence(self.C); self.K = np.einsum('ijk,ik->ij', self.V, self.N); self.Vm = self.influence(self.mid, True); self.inv = np.linalg.inv(self.K)
    def influence(self, P, self_mid=False):
        s = np.array([1 / self.B, 1, 1]); p = P * s; a0, b0 = self.A * s, self.Bv * s; a = p[:, None] - a0[None]; b = p[:, None] - b0[None]; X = np.array([1., 0, 0]); rc2 = .03 ** 2
        na, nb = (np.sqrt((v ** 2).sum(-1) + 1e-12) for v in (a, b)); cr = np.cross(a, b); d = na * nb + (a * b).sum(-1); g = np.where(d > 1e-6, (1 / na + 1 / nb) / np.where(d > 1e-6, d, 1), 0)
        if self_mid: np.fill_diagonal(g, 0)
        v = cr * g[..., None]
        for w, nw, q in ((a, na, 1), (b, nb, -1)): h = np.cross(w, X); r2 = (h ** 2).sum(-1); v += q * h * ((1 / nw) * (nw + w[..., 0]) / (r2 + rc2))[..., None]          # (r x X)/(|r|-r.X)/|r| with a small core
        v /= 4 * np.pi; v[..., 0] /= self.B; return v
    def wind(self, P, al, be, p, q, r):
        """air velocity seen at points P for V = 1 and body rates p, q, r (rad/s per m/s, body axes)"""
        U = np.array([np.cos(al) * np.cos(be), -np.sin(be), np.sin(al) * np.cos(be)]); om = np.array([-p, q, -r]); return U - np.cross(om, P - self.ref)
    def solve(self, al=0., be=0., p=0., q=0., r=0., ctl=None, keep=False, dead=None, bodies=True, sl0=1.0):
        """p, q, r: non-dimensional pb/2V, qc/2V, rb/2V; ctl: array of additional panel slopes. Returns CL CD CY Cl Cm Cn in stability axes."""
        rate = (p * 2 / self.b, q * 2 / self.c, r * 2 / self.b); W = self.wind(self.C, al, be, *rate); sl = self.sl * sl0 + (0 if ctl is None else ctl)
        if self.bodies and bodies: W = W + self.upwash(self.C, al, be, rate)
        if dead is None: G = -self.inv @ ((W * self.N).sum(1) + sl * W[:, 0])
        else:                                                                                           # panels that are gone carry no circulation
            on = ~dead; G = np.zeros(len(sl)); G[on] = np.linalg.solve(self.K[np.ix_(on, on)], -((W * self.N).sum(1) + sl * W[:, 0])[on])
        G = G * self.eff; Vt = self.wind(self.mid, al, be, *rate) + np.einsum('ijk,j->ik', self.Vm, G); F = 2 * G[:, None] * np.cross(Vt, self.Bv - self.A); Mo = np.cross(self.mid - self.ref, F)
        f, m = F.sum(0), Mo.sum(0)
        if bodies:
            for B in self.bodies: fb, mb = self.body(B, al, be, rate); f = f + fb; m = m + mb
        if keep: self.G, self.F = G, F
        c, s = np.cos(al), np.sin(al); fx, fy, fz = f / self.S; l, mm, n = -m[0] / (self.S * self.b), m[1] / (self.S * self.c), -m[2] / (self.S * self.b)
        return np.array([fz * c - fx * s, fz * s + fx * c, fy, l * c + n * s, mm, n * c - l * s])
    def upwash(self, P, al, be, rate):
        """cross-flow around the fuselage (doublet of the slender body): makes the sidewash at the fin and the upwash at the wing root"""
        v = np.zeros_like(P)
        for B in self.bodies:
            if B.y or B.k <= 0: continue
            w = np.interp(P[:, 0], B.x, B.w, 0, 0); h = np.interp(P[:, 0], B.x, B.h, 0, 0); zc = np.interp(P[:, 0], B.x, B.zc); a2 = w * h * B.k; Y, Z = P[:, 1], P[:, 2] - zc; r2 = Y * Y + Z * Z; ins = r2 < 1.0001 * a2; r2 = np.maximum(r2, np.maximum(a2, 1e-3))
            xx = P[:, 0] - self.ref[0]; vy = -np.sin(be) + rate[2] * xx; vz = np.sin(al) + rate[1] * xx                                      # cross-flow velocity of the air at that station (v = -r*x.. in these axes)
            k = a2 / r2; c2, s2 = (Y * Y - Z * Z) / r2, 2 * Y * Z / r2; dy = -k * (vy * c2 + vz * s2); dz = -k * (vy * s2 - vz * c2); dy = np.where(ins, 0, dy); dz = np.where(ins, 0, dz); v[:, 1] += dy; v[:, 2] += dz
        return v
    def body(self, B, al, be, rate):
        """Munk slender-body forces; the pressure recovery over the afterbody is limited by the boundary layer (0.6 of the theoretical negative lift)"""
        x = B.x; xm = .5 * (x[1:] + x[:-1]); Sx = np.pi * B.w * B.h * 1.0; fin = (x[-1] - x[0]) / (2 * np.sqrt((B.w * B.h).max())); k21 = 1 - 1.4 / fin ** 1.35 if fin > 2 else .5
        xx = xm - self.ref[0]; vz = np.sin(al) + rate[1] * xx; vy = -np.sin(be) + rate[2] * xx; dS = np.diff(Sx); g = np.where(dS > 0, 1.0, .6) * k21; hw = .5 * (B.h[1:] + B.h[:-1]) / np.maximum(.5 * (B.w[1:] + B.w[:-1]), 1e-3)
        fz = 2 * g * vz * dS / np.sqrt(hw); fy = 2 * g * vy * dS * np.sqrt(hw); r = np.c_[xx, np.full_like(xx, B.y - self.ref[1]), .5 * (B.zc[1:] + B.zc[:-1]) - self.ref[2]]; F = np.c_[0 * fz, fy, fz]; return F.sum(0), np.cross(r, F).sum(0)
    def alpha_for(self, CL, **k):
        a, b = 0., .1; fa, fb = self.solve(a, **k)[0], self.solve(b, **k)[0]
        for _ in range(6):
            if abs(fb - fa) < 1e-9: break
            a, b, fa = b, b + (CL - fb) * (b - a) / (fb - fa), fb; fb = self.solve(b, **k)[0]
        return b
    def derivs(self, al, **k):
        e = 1e-3; D = {}; base = self.solve(al, **k); D['CL'], D['CD'], D['Cm'] = base[0], base[1], base[4]
        for n, kw in (('a', 'al'), ('b', 'be'), ('p', 'p'), ('q', 'q'), ('r', 'r')):
            hi = dict(al=al); lo = dict(al=al); hi[kw] = hi.get(kw, 0) + e; lo[kw] = lo.get(kw, 0) - e; d = (self.solve(**hi, **k) - self.solve(**lo, **k)) / (2 * e)
            if n in 'pr':                                                                              # rates about stability axes
                z = dict(al=al); c, s = np.cos(al), np.sin(al); u = {'p': (c, s), 'r': (-s, c)}[n]; d = (self.solve(al, p=u[0] * e, r=u[1] * e, **k) - self.solve(al, p=-u[0] * e, r=-u[1] * e, **k)) / (2 * e)
            if n in 'aq': D['CL' + n], D['Cm' + n] = d[0], d[4]
            else: D['CY' + n], D['Cl' + n], D['Cn' + n] = d[2], d[3], d[5]
        return D
    def control(self, al, ctl, **k):
        e = 1e-3; return (self.solve(al, ctl=ctl * e, **k) - self.solve(al, ctl=-ctl * e, **k)) / (2 * e)
def cosspace(a, b, n): t = np.linspace(0, np.pi, n + 1); return a + (b - a) * .5 * (1 - np.cos(t))
def tipspace(a, b, n): t = np.linspace(0, np.pi / 2, n + 1); return a + (b - a) * np.sin(t)

