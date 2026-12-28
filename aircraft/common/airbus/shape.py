#!/usr/bin/env python3
"""Outer shape of the A330, A340 and A380 family as numbers, read from the vector drawings of the Airbus "Aircraft Characteristics" manuals (trace/<type>.json, made by trace_ac.py).
Frame of the simulator: metres, x aft of the nose tip, y to the right, z up from the centre of the fuselage section. The drawings stand on their wheels, 0.39 deg nose low for the A330.
Checks (usage: shape.py): with the chord held constant through the fuselage, as Airbus counts it, the traced A330-300 wing has 362.9 m2 and a mean chord of 7.29 m (published 361.6 m2, 7.27 m), its leading edge
starts at x = 28.14 m, and the gear loads printed for two centres of gravity put it at 28.12 m. A340-600: 434.9 m2, 8.39 m (437.3, 8.37). A380: 844.5 m2 with the edges extended to the centre line (845)."""
import numpy as np
from scipy.interpolate import PchipInterpolator

class Poly:
    """straight pieces through (y, x), the end pieces extended"""
    def __init__(self, pts): p = np.array(pts, float); self.y, self.x = p[:, 0], p[:, 1]
    def __call__(self, y):
        y = np.asarray(y, float); r = np.interp(y, self.y, self.x); a = (self.x[1] - self.x[0]) / (self.y[1] - self.y[0]); b = (self.x[-1] - self.x[-2]) / (self.y[-1] - self.y[-2])
        r = np.where(y < self.y[0], self.x[0] + a * (y - self.y[0]), r); return np.where(y > self.y[-1], self.x[-1] + b * (y - self.y[-1]), r)

# ------------------------------------------------------------------------------------------------ wings: edges as (y, x), in the x of the type named in "of"
W330 = dict(of="a330-300", s=361.6, mac=7.27, lemac=28.12, b=60.3, root=2.82,
    le=[(4.28, 23.73), (28.83, 39.02)], te=[(3.08, 33.39), (8.44, 33.98), (9.24, 34.23), (13.94, 35.80), (23.70, 39.44), (28.81, 41.54)],
    fillet=[(2.83, 21.61), (3.47, 22.90), (3.98, 23.49), (4.28, 23.73)],
    tip=dict(kind="winglet", le=[(28.83, 39.02), (28.97, 39.55), (30.15, 41.48)], te=[(28.81, 41.54), (28.99, 41.59), (30.13, 42.21)], z=[(28.83, 0.0), (30.15, 1.55)]),
    zm=[(2.82, -1.33), (9.3, -0.45), (28.75, 1.24)], tc=[(0, .152), (2.82, .150), (9.3, .118), (18, .110), (28.8, .105)],
    flaps=[(3.10, 9.20), (9.26, 19.60)], flap_x=[(2.83, 32.49), (9.22, 33.21), (19.60, 37.03)], ail=[(19.80, 23.85), (23.98, 27.91)], ail_x=[(20.19, 36.90), (27.91, 40.60)],
    spoilers=[(5.33, 7.89), (9.24, 11.26), (11.26, 13.30), (13.30, 15.34), (15.34, 17.38), (17.38, 19.60)], spoiler_x=[(5.32, 32.19), (7.89, 32.49), (9.22, 32.37), (19.60, 36.39)],
    slats=[(3.70, 8.80), (9.62, 12.80), (12.80, 16.12), (16.12, 18.95), (18.95, 22.62), (22.62, 25.80), (25.80, 28.70)], slat_x=[(4.03, 24.59), (8.69, 27.39), (9.55, 27.91), (28.46, 39.28)],
    tracks=[(7.42, 35.19), (10.85, 36.05), (14.17, 37.17), (17.61, 38.44)])
W330N = dict(W330, of="a330-900", b=64.0, le=[(3.67, 23.07), (29.03, 39.12)], te=[(3.08, 33.44), (8.48, 34.03), (9.27, 34.28), (13.99, 35.85), (23.78, 39.50), (28.64, 41.50)],
    fillet=[(2.83, 21.87), (3.06, 22.36), (3.67, 23.07)],
    tip=dict(kind="sharklet", le=[(29.03, 39.12), (29.80, 39.89), (30.56, 40.84), (31.27, 41.94), (31.92, 43.19), (32.00, 43.72)], te=[(28.64, 41.50), (29.35, 41.86), (30.54, 42.64), (31.52, 43.41), (31.99, 43.89)],
             z=[(28.9, 0.0), (30.13, .16), (30.71, .29), (31.24, .52), (31.57, .76), (32.0, 1.20)]))
W340 = dict(W330, of="a340-300", s=363.1, mac=7.29, lemac=28.13)
W346 = dict(of="a340-600", s=437.3, mac=8.37, lemac=34.62, b=63.45, root=2.82, dx=1.245,                                       # the plan view is drawn 1.25 m short ahead of the wing: printed gear loads and wheelbase give the offset
    le=[(4.00, 28.20), (30.12, 45.52)], te=[(3.28, 39.59), (8.37, 40.13), (14.37, 42.15), (23.25, 45.46), (30.49, 48.41)],
    fillet=[(2.81, 25.62), (3.24, 27.27), (3.37, 27.54), (3.75, 28.01), (4.00, 28.20)],
    tip=dict(kind="winglet", le=[(30.12, 45.52), (30.40, 45.85), (30.58, 46.48), (31.73, 48.30)], te=[(30.49, 48.41), (31.69, 49.09)], z=[(30.16, 0.0), (31.73, 1.62)]),
    zm=[(2.82, -1.35), (9.2, -0.50), (30.28, 1.32)], tc=[(0, .146), (2.82, .144), (9.2, .115), (18, .108), (30.3, .103)],
    flaps=[(3.30, 9.10), (9.16, 19.30)], flap_x=[(3.30, 38.65), (9.13, 39.26), (19.30, 43.24)], ail=[(19.81, 23.40), (23.57, 27.70)], ail_x=[(19.98, 43.03), (27.68, 46.62)],
    spoilers=[(5.40, 7.95), (9.13, 11.17), (11.17, 13.20), (13.20, 15.24), (15.24, 17.28), (17.28, 19.30)], spoiler_x=[(5.42, 38.20), (7.97, 38.46), (9.12, 38.58), (19.28, 42.53)],
    slats=[(3.70, 8.55), (9.30, 12.60), (12.60, 15.73), (15.73, 18.40), (19.62, 22.28), (22.28, 25.18), (25.18, 30.05)], slat_x=[(3.52, 28.99), (8.35, 32.09), (9.15, 32.61), (29.89, 45.91)],
    tracks=[(7.26, 41.32), (10.73, 42.23), (14.11, 43.34), (17.54, 44.51)])
W380 = dict(of="a380-800", s=845.0, mac=12.30, lemac=28.76, b=79.75, root=3.57,
    le=[(5.41, 20.81), (14.18, 28.05), (15.71, 29.24), (38.38, 45.92)], te=[(4.46, 37.26), (11.54, 39.16), (26.34, 45.13), (39.82, 51.01)],
    fillet=[(3.58, 18.54), (3.93, 19.13), (4.39, 19.75), (4.90, 20.34), (5.41, 20.81)],
    tip=dict(kind="fence", le=[(38.38, 45.92), (38.75, 46.24), (39.30, 47.02), (39.69, 48.03), (39.88, 49.07)], te=[(38.38, 50.38), (39.82, 51.01)], z=[(38.38, 0.0), (39.88, .05)], fence=[(-1.15, 49.4, 51.3), (0.0, 49.07, 51.4), (1.15, 51.0, 52.15)]),
    zm=[(3.57, -2.55), (9.0, -1.45), (14.7, -0.70), (25.6, 0.18), (39.6, 1.12)], tc=[(0, .150), (3.57, .146), (9.0, .125), (14.7, .108), (25.6, .098), (39.6, .092)],
    flaps=[(4.46, 11.50), (11.58, 19.50), (19.56, 25.60)], flap_x=[(4.46, 34.14), (6.71, 36.09), (11.54, 37.28), (15.03, 38.89), (24.97, 43.06)], ail=[(26.40, 28.45), (28.45, 31.10), (31.10, 34.90)], ail_x=[(26.61, 43.55), (34.96, 47.75)],
    spoilers=[(6.88, 9.25), (9.25, 11.54), (11.54, 13.33), (13.33, 15.30), (15.30, 17.20), (17.20, 19.72), (19.72, 22.02), (22.02, 24.97)], spoiler_x=[(4.46, 34.14), (11.54, 36.04), (24.97, 42.52)],
    slats=[(7.24, 10.40), (10.40, 13.95), (15.65, 18.50), (18.50, 21.60), (21.60, 24.75), (26.58, 30.28), (30.28, 33.96), (33.96, 38.30)], slat_x=[(7.24, 23.58), (13.73, 28.67), (15.65, 30.59), (24.49, 36.77), (26.58, 38.24), (38.08, 46.35)],
    tracks=[(9.46, 39.62), (13.56, 41.04), (17.61, 44.0), (21.89, 45.63), (26.09, 46.91)])

# ------------------------------------------------------------------------------------------------ tailplanes and fins: (y, x) and (z, x), x from the rear end of the fuselage (exhaust)
#   A330/A340-200/300: span 19.4, A340-500/600: 22.6, A380: 30.37
H330 = dict(of="a330-300", b=19.42, le=[(1.52, 56.23), (8.55, 60.87)], te=[(.77, 60.80), (9.71, 63.66)], tip=[(8.55, 60.87), (9.13, 61.45), (9.37, 61.93), (9.63, 63.07), (9.71, 63.66)], elev=[(1.19, 59.75), (8.77, 62.58)], z=[(2.2, 1.40), (9.6, 2.16)], root=1.2, tc=.10)
H346 = dict(of="a340-600", b=22.59, le=None, te=None, elev=None, z=[(2.2, 1.44), (11.2, 2.36)], root=1.2, tc=.10)
H380 = dict(of="a380-800", b=30.37, le=[(3.26, 59.94), (13.87, 68.05)], te=[(1.03, 67.64), (15.23, 72.78)], tip=[(13.87, 68.05), (14.33, 68.75), (14.63, 69.73), (15.23, 72.78)], elev=None, z=[(3.3, 1.15), (15.0, 2.45)], root=1.6, tc=.10)
V330 = dict(of="a330-300", le=[(2.90, 52.42), (11.14, 60.44)], te=[(2.72, 60.06), (11.28, 63.49)], hinge=[(2.80, 57.70), (11.28, 62.49)], fillet=[(2.79, 50.69), (3.22, 51.82), (3.73, 52.87), (4.62, 54.15)], top=11.28, tc=.11)
V332 = dict(of="a330-200", le=[(2.90, 47.09), (12.05, 55.85)], te=[(2.72, 54.73), (12.14, 58.50)], hinge=None, fillet=None, top=12.14, tc=.11)                       # the short A330-200 has a fin 0.9 m taller: the trailing edge of the A330-300 carried on upwards = 47.5 m2 (published 47.65; the drawing has a deeper root, 52 m2, DATA.md "Fins")
V346 = dict(of="a330-300", le=[(2.90, 52.42), (12.05, 61.18)], te=[(2.72, 60.06), (12.14, 63.83)], hinge=None, fillet=V330["fillet"], top=11.65, tc=.11)            # A340-500/600: the fin of the A330-200 cut by 0.5 m and 1.5 m2 = 46.1 m2 (Flight International, 12 June 2001)
V380 = dict(of="a380-800", le=[(2.95, 53.93), (17.06, 67.57)], te=[(2.95, 65.99), (17.56, 72.73)], hinge=[(3.42, 62.55), (17.56, 71.43)], fillet=[(4.20, 53.18), (4.41, 54.42), (4.74, 55.56), (5.04, 55.94)], top=17.56, tc=.11)

# ------------------------------------------------------------------------------------------------ fuselages: x, crown z, keel z, half breadth; the A330/A340 nose and tail are common, the middle is cut or lengthened
NOSE = np.array([(0.0, -.31, -.31, 0.0), (.09, -.03, -.58, .27), (.34, .24, -.90, .50), (.67, .46, -1.13, .73), (1.11, .66, -1.31, .97), (2.01, 1.45, -1.67, 1.37), (2.75, 1.82, -1.90, 1.66), (3.53, 2.09, -2.13, 1.91), (4.81, 2.40, -2.41, 2.25), (6.29, 2.63, -2.65, 2.54), (7.88, 2.77, -2.77, 2.74), (9.06, 2.82, -2.82, 2.82)])
TAIL = np.array([(-20.0, 2.82, -2.82, 2.82), (-18.5, 2.82, -2.80, 2.79), (-16.3, 2.82, -2.55, 2.69), (-14.1, 2.82, -2.25, 2.55), (-12.7, 2.82, -1.98, 2.44), (-9.3, 2.82, -1.12, 1.97), (-6.7, 2.80, -.33, 1.50), (-4.2, 2.77, .55, 1.12), (-2.8, 2.71, .98, .86), (-.75, 2.59, 1.51, .47), (0.0, 2.44, 2.05, .24)])
A380F = np.array([(0, -1.66, -1.66, 0), (.09, -1.25, -2.25, .41), (.28, -.96, -2.42, .69), (.61, -.55, -2.76, 1.06), (.98, -.20, -2.97, 1.34), (1.62, .25, -3.25, 1.68), (2.78, 1.27, -3.60, 2.14), (3.59, 1.94, -3.71, 2.38), (5.48, 2.96, -3.95, 2.82), (7.64, 3.58, -4.10, 3.17), (9.8, 3.95, -4.21, 3.40), (12.77, 4.24, -4.27, 3.57),
    (44.0, 4.27, -4.27, 3.57), (48.31, 4.27, -4.01, 3.57), (51.35, 4.27, -3.47, 3.54), (55.54, 4.09, -2.69, 3.12), (58.9, 3.70, -1.95, 2.57), (61.7, 3.45, -1.36, 2.15), (65.12, 3.03, -.50, 1.62), (68.8, 2.62, .47, .71), (70.4, 2.46, 1.05, .22)])

def fuselage(L):
    """A330/A340 fuselage of length L (nose to exhaust)"""
    t = TAIL.copy(); t[:, 0] += L; return np.r_[NOSE, t]
FUS = {"a330-200": (57.51, 58.82), "a330-300": (62.84, 63.67), "a330-800": (57.51, 58.82), "a330-900": (62.84, 63.67), "a340-200": (58.57, 59.39), "a340-300": (62.84, 63.67), "a340-500": (66.03, 67.33), "a340-600": (73.46, 74.77)}

# ------------------------------------------------------------------------------------------------ engines: y, z of the axis, x of the inlet lip, x of the fan nozzle, x of the primary nozzle / plug, largest nacelle radius
PODS = {"trent700": dict(y=[9.265], z=[-2.77], lip=[21.28], fan=28.33, end=28.9, r=1.555), "trent7000": dict(y=[9.41], z=[-2.50], lip=[21.05], fan=26.58, end=28.9, r=1.87),
        "cfm56": dict(y=[9.27, 19.50], z=[-2.55, -1.45], lip=[22.47, 29.08], fan=26.4, end=27.4, r=1.24), "trent500": dict(y=[9.25, 19.12], z=[-2.62, -1.45], lip=[26.60, 32.90], fan=30.96, end=32.3, r=1.60),
        "trent900": dict(y=[14.72, 25.51], z=[-3.45, -2.29], lip=[22.23, 29.94], fan=28.54, end=29.6, r=1.93)}

#              wing, x of the wing part, tailplane, fin, x of the tail part, engines, x of the nose / main (centre / body) gear axles
TYPES = {
 "a330-300": dict(wing=W330, wx=0.0, h=H330, v=V330, tx=0.0, pod="trent700", gear=dict(nose=6.67, main=32.05)),
 "a330-200": dict(wing=W330, wx=-3.20, h=H330, v=V332, tx=-5.33, pod="trent700", gear=dict(nose=6.67, main=28.85)),
 "a330-900": dict(wing=W330N, wx=0.0, h=H330, v=V330, tx=0.0, pod="trent7000", gear=dict(nose=6.67, main=32.05)),
 "a330-800": dict(wing=W330N, wx=-3.20, h=H330, v=V332, tx=-5.33, pod="trent7000", gear=dict(nose=6.67, main=28.85)),
 "a340-300": dict(wing=W340, wx=0.0, h=H330, v=V330, tx=0.0, pod="cfm56", gear=dict(nose=6.67, main=32.05, centre=33.04)),
 "a340-200": dict(wing=W340, wx=-2.14, h=H330, v=V330, tx=-4.27, pod="cfm56", gear=dict(nose=6.67, main=29.91, centre=30.91)),
 "a340-600": dict(wing=W346, wx=0.0, h=H346, v=V346, tx=10.62, pod="trent500", gear=dict(nose=6.58, main=39.46, centre=40.21)),
 "a340-500": dict(wing=W346, wx=-5.30, h=H346, v=V346, tx=3.18, pod="trent500", gear=dict(nose=6.58, main=34.16, centre=34.91)),
 "a380-800": dict(wing=W380, wx=0.0, h=H380, v=V380, tx=0.0, pod="trent900", gear=dict(nose=4.97, main=33.58, body=36.85))}

class Shape:
    """edges and sizes of one type in its own frame"""
    def __init__(self, name):
        t = TYPES[name]; w = t["wing"]; self.name, self.t, self.w = name, t, w; self.dx = dx = t["wx"] + w.get("dx", 0); self.S, self.b, self.mac, self.lemac = w["s"], w["b"], w["mac"], w["lemac"] + t["wx"]
        mv = lambda k: Poly([(y, x + dx) for y, x in w[k]]); self.le, self.te, self.flap_x, self.ail_x, self.spoiler_x, self.slat_x = (mv(k) for k in ("le", "te", "flap_x", "ail_x", "spoiler_x", "slat_x")); self.zm = Poly(w["zm"]); self.tc = lambda y: np.interp(y, *np.array(w["tc"]).T)
        self.root, self.tip = w["root"], w["le"][-1][0]; tp = w["tip"]; self.tle, self.tte, self.tz = (Poly([(y, x + (dx if k != "z" else 0)) for y, x in tp[k]]) for k in ("le", "te", "z"))
        tx = t["tx"]; h = dict(t["h"]); v = dict(t["v"])
        if h["le"] is None:                                                                                             # A340-500/600: the tailplane of the A340-600 drawing; its x comes from the printed length of the rear body
            h.update(H346P)
        if h.get("elev") is None: h["elev"] = [(y, lx + .72 * (float(Poly(h["te"])(y)) - lx)) for y in (h["root"] + .4, .90 * h["b"] / 2) for lx in [float(Poly(h["le"])(y))]]
        vx = 0.0 if v["of"] in ("a330-200", "a380-800") else tx
        self.h, self.v = h, v; self.hle, self.hte, self.hel = (Poly([(y, x + tx) for y, x in h[k]]) for k in ("le", "te", "elev")); self.hz = Poly(h["z"]); self.vle, self.vte = (Poly([(z, x + vx) for z, x in v[k]]) for k in ("le", "te"))
        hg = v["hinge"] or [(z, lx + .69 * (float(self.vte(z)) - lx) - vx) for z in (2.8, v["top"]) for lx in [float(self.vle(z))]]; self.vhi = Poly([(z, x + vx) for z, x in hg]); self.vtop = v["top"]
        f = A380F if name.startswith("a380") else fuselage(FUS[name][0]); self.fus = f; self.length = 72.73 if name.startswith("a380") else FUS[name][1]; self.R = f[:, 3].max(); self.crown, self.keel, self.half = (PchipInterpolator(f[:, 0], f[:, k]) for k in (1, 2, 3))
        p = PODS[t["pod"]]; self.pod = p; off = t["wx"] + (w.get("dx", 0) if t["pod"] == "trent500" else 0); self.engines = [(l + off, s * y, z) for y, z, l in reversed(list(zip(p["y"], p["z"], p["lip"]))) for s in (-1,)] + [(l + off, y, z) for y, z, l in zip(p["y"], p["z"], p["lip"])]
        self.nacelle = (p["fan"] - p["lip"][0], p["end"] - p["lip"][0], p["r"]); self.gear = t["gear"]
    def chord(self, y): return self.te(y) - self.le(y)
H346P = dict(le=[(1.57, 55.31), (10.45, 61.45)], te=[(.59, 60.67), (11.27, 64.15)], tip=[(10.45, 61.45), (10.85, 61.99), (10.97, 62.29), (11.27, 64.15)], elev=[(.91, 58.72), (10.09, 62.85)])        # read from the A340-600 plan view, placed by its rearmost point

def area(s, const=True):
    y = np.linspace(s.root, s.tip, 4000); c = s.chord(y); S = 2 * np.trapezoid(c, y); m = 2 * np.trapezoid(c * c, y); l = 2 * np.trapezoid(c * s.le(y), y); r = 2 * s.root * float(s.chord(s.root)); cr = float(s.chord(s.root)); lr = float(s.le(s.root)); return S + r, (m + r * cr) / (S + r), (l + r * lr) / (S + r)
if __name__ == "__main__":
    for n in TYPES:
        s = Shape(n); a = area(s); print(f"{n}: S {a[0]:.1f} ({s.S}), MAC {a[1]:.3f} ({s.mac}), LEMAC {a[2]:.2f} ({s.lemac:.2f}); tail le root {float(s.hle(s.h['root'])):.2f}, fin {float(s.vle(2.9)):.2f}, engines {[tuple(round(float(v), 2) for v in e) for e in s.engines]}, length {s.length}")
