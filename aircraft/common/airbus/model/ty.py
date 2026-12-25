"""Numbers of the outside of each type that shape.py does not have (it has the plan forms): nose and tail lines, doors, windows, belly fairing, flight-deck windows, bays.   Type name: environment variable AC_TYPE.
P = printed in the Airbus "Aircraft Characteristics" manual (section 2-7-0 for the doors), D = read off its drawings (openings.json, trace/), E = estimate from photographs' proportions."""
import json, os, sys; import numpy as np
from scipy.interpolate import PchipInterpolator
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/.."); import shape, specs
T = os.environ.get("AC_TYPE", "a330-300"); S = shape.Shape(T); SP = specs.SPEC[T]; OP = json.load(open(HERE + "/openings.json"))[T]; A380 = T.startswith("a380"); A340 = T.startswith("a340"); NEO = T in ("a330-800", "a330-900"); LONG = T in ("a340-500", "a340-600"); R = S.R
FDM = json.load(open(f"{HERE}/../../../{T}/fdm/fdm.json"))["gear"]
# (top line at x 1-1.75: 3-5 cm under the first tracing, towards the visibility figures 4-4-0 of the manuals, 20 deg down and 25 deg up; the result from the eye point is 15 down and 25 up, A380 16 and 28 instead of 19.5 and 31)
_nose = {False: [[.02, -.177, -.436, .133], [.05, -.101, -.520, .204], [.1, -.009, -.613, .279], [.2, .114, -.741, .376], [.35, .245, -.883, .508], [.5, .351, -.996, .623], [.75, .494, -1.152, .788], [1., .580, -1.284, .919], [1.25, .732, -1.402, 1.033], [1.5, .955, -1.508, 1.144], [1.75, 1.208, -1.606, 1.255], [2., 1.449, -1.694, 1.364], [2.5, 1.729, -1.859, 1.554], [3., 1.929, -2.009, 1.736], [3.5, 2.090, -2.144, 1.895], [4., 2.224, -2.256, 2.042], [4.5, 2.340, -2.356, 2.170], [5., 2.438, -2.445, 2.284], [6., 2.597, -2.600, 2.481], [7., 2.712, -2.715, 2.628], [8., 2.785, -2.787, 2.745], [9., 2.817, -2.818, 2.803]],
         True: [[.02, -1.531, -1.939, .190], [.05, -1.423, -2.051, .302], [.1, -1.295, -2.179, .430], [.2, -1.101, -2.348, .612], [.35, -.862, -2.497, .806], [.5, -.660, -2.631, .959], [.75, -.386, -2.816, 1.177], [1., -.155, -2.964, 1.351], [1.25, .038, -3.081, 1.501], [1.5, .155, -3.187, 1.630], [1.75, .315, -3.280, 1.746], [2., .515, -3.361, 1.854], [2.5, 1.015, -3.496, 2.043], [3., 1.488, -3.596, 2.211], [3.5, 1.875, -3.686, 2.358], [4., 2.213, -3.770, 2.491], [4.5, 2.502, -3.844, 2.613], [5., 2.752, -3.907, 2.722], [6., 3.155, -3.989, 2.915], [7., 3.443, -4.066, 3.079], [8., 3.656, -4.125, 3.215], [9., 3.838, -4.176, 3.329], [10., 3.985, -4.218, 3.421], [11., 4.108, -4.246, 3.491], [12., 4.193, -4.265, 3.542], [13., 4.250, -4.270, 3.567]]}[A380]      # D: x, crown, keel, half breadth
NOSE = np.array(_nose); NT = 14.6 if A380 else 10.2                                        # start of the constant part
CROWN, KEEL, HALF = (4.27, -4.27, 3.57) if A380 else (2.82, -2.82, 2.82); ZT0 = -1.70 if A380 else -.305      # height of the nose tip
TAIL = S.fus[S.fus[:, 0] > (43.5 if A380 else S.fus[-1, 0] - 21)]; XE = float(S.fus[-1, 0]); XTB = 44.0 if A380 else XE - 20.; XTT = 50. if A380 else XE - 8.; XTH = 49. if A380 else XE - 20.   # rear end; start of the taper of keel / crown / sides
ZMID = ([0, .4, 1, 2, 3, 4.5, 6.5, 9, 13, 44, 52, 58, 64, 68.8, XE], [ZT0, -1.66, -1.52, -1.25, -.95, -.62, -.40, -.24, -.15, -.15, -.05, .35, .95, 1.50, 1.72]) if A380 else ([0, .4, 1, 2, 3, 4.5, 6.5, 9, XE - 19, XE - 14, XE - 9.3, XE - 5, XE - 2, XE], [ZT0, -.30, -.27, -.18, -.12, -.05, -.02, 0, 0, .12, .55, 1.35, 1.95, 2.24])
WX = S.t["wx"] + S.w.get("dx", 0) * 0                                                      # shift of everything that belongs to the wing
# belly fairing on the x of the A330-300; the A340-500/600 and A380 have their own
if A380: BF = dict(x0=15.6, x1=47.2, bw=[(15.6, 2.6), (16.4, 3.2), (17.6, 3.62), (19.5, 3.95), (22, 4.16), (25, 4.26), (38, 4.26), (41, 4.12), (43.5, 3.8), (45.5, 3.3), (47.2, 2.5)], bz=[(15.6, -3.7), (16.6, -4.12), (18.0, -4.30), (20.5, -4.42), (22, -4.52), (24, -4.66), (26.5, -4.79), (29.5, -4.85), (36, -4.85), (38.5, -4.76), (41.5, -4.58), (44.5, -4.32), (46.2, -4.12), (47.2, -3.7)], bn=[(15.6, 2.6), (18, 3.4), (22, 5.5), (26, 7.5), (38, 7.5), (42, 5.), (45, 3.4), (47.2, 2.6)], slope=.27, zs=-3.4, on=(97, 118))
else:
    m = (lambda x: float(np.interp(x, [19.4, 28, 38.7], [25.9, 35.0, 46.2])) + WX) if LONG else (lambda x: x + WX); q = lambda *p: [(m(x), v) for x, v in p]; e = -.06 if LONG else 0.
    BF = dict(x0=m(19.4), x1=m(38.7), bw=q((19.4, 1.9), (19.9, 2.25), (20.8, 2.60), (22, 2.88), (23.5, 3.06), (25.5, 3.13), (34, 3.13), (35.6, 3.06), (37, 2.86), (38, 2.5), (38.7, 2.1)), bz=q((19.4, -2.55), (19.9, -2.83), (21, -3.0), (22.5, -3.12), (24.5, -3.21 + e), (27, -3.25 + e), (30, -3.25 + e), (32, -3.23), (34, -3.18), (35, -3.10), (36, -3.0), (37, -2.90), (38, -2.80), (38.7, -2.55)), bn=q((19.4, 2.4), (21, 3.0), (23, 4.8), (26, 7.), (34, 7.), (36, 5.2), (37.5, 3.4), (38.7, 2.4)), slope=.18, zs=-2.2, on=(95, 114))
# doors: name -> centre x, width, z of the sill, z of the top (D for the heights); kind A: large door, I: emergency exit
_M = (-.19, 1.72)
def _d(x, w=1.10, z=_M, k="A"): return (x, w, z[0], z[1], k)
DOORS = {
 "a330-200": {"1": _d(5.85, z=(-.17, 1.74)), "2": _d(14.56), "3": _d(32.77, .70, (.0, 1.66), "I"), "4": _d(45.63, z=(.09, 2.0))}, "a330-300": {"1": _d(5.85, z=(-.17, 1.74)), "2": _d(17.74), "3": _d(35.96, .70, (.0, 1.66), "I"), "4": _d(50.96, z=(.09, 2.0))},
 "a340-200": {"1": _d(5.85, z=(-.17, 1.74)), "2": _d(17.74), "3": _d(33.83, .77, (-.12, 1.74)), "4": _d(46.69, z=(.09, 2.0))}, "a340-300": {"1": _d(5.85, z=(-.17, 1.74)), "2": _d(17.74), "3": _d(35.96, .77, (-.12, 1.74)), "4": _d(50.96, z=(.09, 2.0))},
 "a340-500": {"1": _d(5.85, z=(-.17, 1.74)), "2": _d(18.61), "3": _d(37.67, .70, (.02, 1.68), "I"), "4": _d(54.14, z=(.09, 2.0))}, "a340-600": {"1": _d(5.85, z=(-.17, 1.74)), "2": _d(23.91), "3": _d(34.09, .70, (.02, 1.68), "I"), "5": _d(47.46), "4": _d(61.58, z=(.09, 2.0))},
 "a380-800": {"1": _d(6.32, 1.20, (-1.42, .66)), "2": _d(16.50, 1.20, (-1.38, .68)), "3": _d(32.68, 1.20, (-1.38, .68)), "5": _d(44.74, 1.20, (-1.38, .68)), "4": _d(53.63, 1.20, (-1.38, .68)), "U1": _d(20.94, 1.20, (1.37, 3.40)), "U2": _d(40.30, 1.20, (1.37, 3.40)), "U3": _d(49.19, 1.20, (1.37, 3.40))}}
DOORS["a330-900"] = DOORS["a330-300"]; DOORS["a330-800"] = DOORS["a330-200"]; DOORS = DOORS[T]                                                                                                     # P: centre x
CARGO = {"a330-200": (9.53, 38.98, 42.01), "a330-300": (9.53, 44.36, 47.34), "a340-200": (9.53, 40.09, 43.08), "a340-300": (9.53, 44.36, 47.34), "a340-500": (9.53, 47.55, 50.53), "a340-600": (9.53, 54.98, 57.96), "a380-800": (11.73, 48.07, 51.09)}; CARGO["a330-900"] = CARGO["a330-300"]; CARGO["a330-800"] = CARGO["a330-200"]; CARGO = CARGO[T]    # P
CARGO_F = (CARGO[0], 2.70, -2.18, -.38) if not A380 else (CARGO[0], 3.11, -3.52, -1.75); CARGO_A = (CARGO[1], 2.72, -2.06, -.36) if not A380 else (CARGO[1], 3.11, -3.30, -1.62); BULK = (CARGO[2], .95, -1.72, -.75) if not A380 else (CARGO[2], 1.05, -2.70, -1.75)
def _windows():
    """cabin windows: the traced ones, moved with the doors where the drawing and the printed door positions differ; those hidden behind wing and engines are filled in at the pitch of the frames"""
    W = np.array([w[:2] for w in OP["windows"]]); out = []
    for up in ((False, True) if A380 else (False,)):
        w = W[W[:, 1] > 1.2] if up else W[(W[:, 1] < 1.2) if A380 else np.ones(len(W), bool)]; ds = sorted([(d[0], d[1]) for k, d in DOORS.items() if k.startswith("U") == up]); dr = sorted((d[0], d[2]) for d in OP["doors"] if d[3] > .5 and d[1] > (1.5 if up else (-.6 if A380 else .3)) and (d[1] < 1.5 or up or not A380))
        x = w[:, 0].copy(); kn = [(a[0], b[0]) for a in dr for b in ds if abs(a[0] - b[0]) < .75]
        if len(kn) > 1: kn = np.array(sorted(kn)); x = x + np.interp(x, kn[:, 0], kn[:, 1] - kn[:, 0])
        o = np.argsort(x); x, z = x[o], w[o, 1]; med = float(np.median(np.diff(x)))
        lo, hi = x.min(), x.max(); xs = list(x)
        for a, b in zip(x[:-1], x[1:]):                                                       # gaps without a door in them were hidden
            n = int(round((b - a) / med)) - 1
            if n > 0:
                for k in range(1, n + 1):
                    c = a + (b - a) * k / (n + 1)
                    if all(abs(c - d) > wd / 2 + .36 for d, wd in ds): xs.append(c)
        xs = np.array(sorted(v for v in xs if all(abs(v - d) > wd / 2 + .24 for d, wd in ds))); zz = np.interp(xs, x, np.convolve(np.r_[z[0], z[0], z, z[-1], z[-1]], np.ones(5) / 5, "valid")); out += [(float(a), float(b)) for a, b in zip(xs, zz)]
    return out
WIN = _windows(); WIN_W, WIN_H, WIN_R = (.265, .380, .115) if A380 else (.235, .345, .105)                                                                                         # D: glass size
# flight-deck windows, x in the side view: 1 windscreen (x, y in plan), 2 and 3 side windows (x, z)
if A380: PANES = [("plan", [(1.80, .055), (2.24, .090), (2.62, .74), (2.29, .905)], [.05, .05, .06, .07]), ("side", [(2.44, .43), (3.04, .235), (3.12, .30), (3.12, .905), (2.83, .905)], [.05, .06, .05, .06, .10]), ("side", [(3.22, .22), (3.65, .275), (3.752, .40), (3.752, .74), (3.62, .905), (3.22, .905)], [.05, .08, .08, .12, .10, .05])]
else: PANES = [("plan", [(1.215, .070), (1.66, .070), (2.045, .765), (1.725, .885)], [.04, .06, .05, .05]), ("side", [(1.935, .645), (2.10, .628), (2.518, .628), (2.518, 1.200), (2.19, 1.200), (1.945, .83)], [.05, .10, .035, .035, .05, .06]), ("side", [(2.632, .628), (3.20, .628), (3.208, .93), (3.03, 1.205), (2.632, 1.205)], [.035, .035, .09, .05, .05])]
# bays.  nose gear: forward doors, aft doors (x0, x1, half width);  main gear: door (x0, x1, y of the hinge, z of the outer edge), slot of the leg
_n = FDM["nose"]["axle_extended"][0]; _m = FDM["main"]["axle_extended"][0]
# P: doors of the main gear (first x, length 3.96 / 3.95 m, hinge 1.10 m from the centre line, swing 81 / 79 deg), doors of the centre gear (hinges .97-1.02 m, 90 deg), nose doors of the A380 (62 / 69.2 deg)
MBX = {"a330-300": 29.45, "a330-900": 29.45, "a330-200": 26.79, "a330-800": 26.79, "a340-300": 29.45, "a340-200": 27.31, "a340-500": 31.31, "a340-600": 36.71, "a380-800": 30.91}[T]
CB_F = CB_A = None
if "centre" in FDM: _c = FDM["centre"]["axle_extended"][0]; CB_F, CB_A = (MBX - (.35 if LONG else .05), _c - 1.02, 1.02), (_c - 1.02, _c + (.62 if not LONG else .75), 1.02)
NB_F, NB_A = ((1.95, 4.30, .86), (4.30, 5.72, .70)) if A380 else ((_n - 3.10, _n - .80, .60 + .06 * LONG), (_n - .80, _n + .42, .50))
MB = (MBX, MBX + 3.95, 2.05, -3.55) if A380 else (MBX, MBX + 3.96, 1.10, -2.05); LEGSLOT = (_m - 1.06, _m + .80, -2.60, -1.60) if not A380 else (_m - 1.15, _m + 1.05, -4.0, -2.3)
# doors of the body gear of the A380: node, x0, x1, inner edge (y), outer edge (y, or z on the side of the belly).  P: x, length, edge between inner and outer door 2.25 m; the strip round the leg is the centre door
BD = [('BodyGearDoorInner', 35.67, 40.84, ('y', .93), ('y', 2.20)), ('BodyGearDoorCentre', 35.67, 40.84, ('y', 2.21), ('y', 3.02)), ('BodyGearDoorOuter', 35.67, 40.84, ('y', 3.03), ('z', -3.35))] if A380 else []
# ---- wing: everything of shape.py is on the x of the drawn type; here the lists the surface generator wants
W = dict(S.w, flap_x=[(4.46, 35.42), (11.54, 37.28), (15.03, 38.89), (24.97, 43.06)]) if A380 else S.w; ROOT = W["root"]; YK = (W["flaps"][0][1] + W["flaps"][1][0]) / 2                    # YK: joint of inner and next flap
FLAPS = list(zip(("Inbd", "Mid", "Outbd") if A380 else ("Inbd", "Outbd"), *zip(*W["flaps"]))); AIL = list(zip(("Inbd", "Mid", "Outbd") if A380 else ("Inbd", "Outbd"), *zip(*W["ail"]))); SPOIL = list(W["spoilers"])
SLATS = list(W["slats"]); DROOPS = [SLATS.pop(0), SLATS.pop(0)] if A380 else []
TRACKS = [y for y, _ in W["tracks"]]; TRX = [x + S.dx for _, x in W["tracks"]]; TRACK_FLAP = [0, 1, 1, 2, 2] if A380 else [0, 1, 1, 1]
TRACK_W = [.78, .80, .74, .66, .60] if A380 else [.56, .54, .52, .46]; TRACK_D = [1.10, 1.05, .92, .74, .62] if A380 else [.60, .60, .56, .50]; TRACK_L = [6.4, 6.6, 6.3, 5.6, 5.0] if A380 else [4.9, 5.1, 5.0, 4.7]      # width, depth under the wing, length (D/E)
S1 = 5.0 if A380 else 3.55; Y0 = ROOT - .55; RF = (.55, .30) if A380 else (.36, .18)             # end of the warped root part, inner end of the surface, root fillet radii
TWIST = ([0, .10, .14, .18, .25, .33, .43, .52, .68, .86, 1.0], [1.5, 1.45, .85, .35, -.45, -1.3, -1.55, -1.05, -.65, -.45, -.3])                                                                                            # E: chord line against the horizontal, deg, over the span fraction (as the A350)
CAMBER = ([0, .13, .25, .4, .65, .92, 1.0], [.006, .008, .012, .0135, .014, .012, .008])
_te0 = float(S.te(W["flaps"][0][0])); _q = lambda *p: [(_te0 + x, v) for x, v in p]                                                                     # fairing behind the wing root (D: plan view)
if A380: ROOTAFT = dict(x=(_te0 - 3.6, _te0 + 6.6), yc=3.3, wy=_q((-3.6, 3.6), (-2.2, 4.2), (-.9, 4.50), (.1, 4.48), (1.8, 4.28), (3.8, 3.98), (5.3, 3.72), (6.6, 3.40)), za=_q((-3.6, -1.75), (-2.2, -1.70), (-.9, -1.76), (.1, -1.90), (1.8, -2.20), (3.8, -2.50), (5.3, -2.70), (6.6, -2.86)), zb=_q((-3.6, -2.86), (0, -2.86), (3, -2.88), (6.6, -2.95)))
else: ROOTAFT = dict(x=(_te0 - 2.6, _te0 + 2.9), yc=2.6, wy=_q((-2.6, 2.60), (-1.6, 2.95), (-.8, 3.13), (.0, 3.11), (1.0, 2.98), (1.9, 2.86), (2.9, 2.60)), za=_q((-2.6, -.62), (-1.4, -.62), (-.4, -.75), (.6, -.95), (1.6, -1.2), (2.9, -1.52)), zb=_q((-2.6, -1.60), (0, -1.60), (1.5, -1.63), (2.9, -1.68)))
GSLOT = (LEGSLOT[0], LEGSLOT[1], float(FDM["main"]["axle_extended"][1]) + .62)                # slot for the leg of the main gear in the lower skin
