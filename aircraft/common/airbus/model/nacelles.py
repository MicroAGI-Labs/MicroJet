"""Reads the outer lines of the nacelles from the coloured outlines on the pages "Nacelle Dimensions" of the Airbus manuals (2-12-0) and writes nacelles.json.
Lengths in metres from the front-most point of the lip, radii from the engine axis; the scale comes from the printed length of each figure (P), the axis from the printed widths or the nozzle."""
import json, os, numpy as np, pymupdf
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../..")
#      file, page (0-based), printed length and the x of its two ends as fraction of the drawn outline (None: whole outline)
PAGES = dict(trent700=("ac_a330", 209, 7.32), trent7000=("ac_a330", 217, 7.68), cfm56=("ac_a340_200_300", 124, 5.69), trent500=("ac_a340_500_600", 130, 7.56), trent900=("ac_a380", 111, 8.39))
def polys(page):
    """filled outlines of a page as point lists"""
    o = []
    for d in page.get_drawings():
        if not d.get("fill") or min(d["fill"]) > .97 or max(d["fill"]) < .3: continue
        p = []
        for it in d["items"]:
            if it[0] == "l": p += [it[1], it[2]]
            elif it[0] == "c":
                a, b, c, e = (np.array(q) for q in it[1:5]); p += [tuple((1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*e) for t in np.linspace(0, 1, 9)]
            elif it[0] == "re": r = it[1]; p += [r.tl, r.tr, r.br, r.bl]
        p = np.array([tuple(q) for q in p], float); o.append((p, d["fill"]))
    return o
# printed data (P, metres) and what was read off the figures (D) or chosen (E). x from the top of the lip.
#   st: ends of nose cowl, fan cowl, reverser, (common nozzle or fan nozzle) | H: largest height | U: share of the height above the axis at the fan cowl and at the nozzle | W: width / height along x | pb: exponent of the lower half of the section
#   rf: fan radius | nb: fan blades | throat: inlet throat radius | tip: spinner tip, fan: middle of the fan blade | core: core cowl (x, r) from the fan nozzle on, last point the core nozzle | plug: (x, r) | rev: kind of thrust reverser
SPEC = {
 "trent700":  dict(st=(1.37, 3.07, 5.60, 7.32), H=3.20, U=(.477, .5), W=((0, .97), (1.37, .955), (3.07, .963), (5.6, .985), (7.32, 1.)), pb=2.6, rf=1.237, nb=26, throat=1.13, tip=.73, fan=1.69, mixed=True, core=((4.9, .70), (5.45, .76)), plug=((5.45, .56), (6.26, 0)), rev="doors", doors=(3.25, 4.75), chine=(1,), pyl=.24),
 "cfm56":  dict(st=(.94, 2.34, 3.94, 5.69), H=2.43, U=(.477, .5), W=((0, .96), (.94, .925), (2.34, .92), (3.2, .97), (3.94, 1.), (5.69, 1.)), pb=1.95, rf=.918, nb=36, throat=.845, tip=.57, fan=1.10, mixed=True, core=((3.2, .50), (3.75, .535)), plug=((3.75, .36), (5.77, .045)), rev="doors", doors=(2.40, 3.22), chine=(), pyl=.155),
 "trent500":  dict(st=(1.64, 3.31, 5.05, 5.05), H=3.14, U=(.477, .5), W=((0, .98), (1.64, 1.), (3.3, 1.), (5.05, 1.)), pb=2.5, rf=1.238, nb=26, throat=1.15, tip=.97, fan=1.83, mixed=False, core=((5.10, .99), (5.60, .90), (6.14, .775), (6.41, .675)), plug=((6.41, .50), (7.56, .045)), rev="cascade", chine=(1,), pyl=.24, lower=(.20,)),
 "trent7000": dict(st=(1.39, 3.59, 5.57, 5.57), H=3.71, U=(.490, .492), W=((0, .98), (1.39, 1.), (3.6, 1.), (5.57, .99)), pb=2.35, rf=1.4225, nb=20, throat=1.355, tip=.72, fan=1.66, mixed=False, core=((5.57, 1.02), (5.88, .87), (6.30, .755)), plug=((6.30, .58), (7.78, .06)), rev="cascade", chine=(1, -1), pyl=.29, L=7.78),
 "trent900":  dict(st=(1.63, 3.81, 6.20, 6.20), H=3.90, U=(.474, .490), W=((0, .985), (1.63, .995), (3.8, 1.), (6.2, 1.)), pb=2.08, rf=1.473, nb=24, throat=1.40, tip=.90, fan=1.90, mixed=False, core=((6.25, 1.13), (6.59, .99), (6.92, .81)), plug=((6.92, .60), (8.39, .07)), rev="cascade", chine=(1,), pyl=.36),
}
def run():
    from shapely.geometry import Polygon, LineString
    out = {}
    for n, (f, pg, L) in PAGES.items():
        S = SPEC[n]; P = pymupdf.open(f"{ROOT}/refs/airbus/{f}.pdf")[pg]; q = [p for p, c in polys(P) if len(p) > 8 and np.ptp(p[:, 0]) > 25 and p[:, 1].max() < 420]; p = max(q, key=lambda a: np.ptp(a[:, 0]))
        if n == "cfm56": p = p[p[:, 0] < p[:, 0].min() + np.ptp(p[:, 0]) * .9865]                                                                                     # without the vent pipe
        L = S.get("L", L); x = (p[:, 0] - p[:, 0].min()) * L / np.ptp(p[:, 0]); g = Polygon(np.c_[x, p[:, 1]]).buffer(0); end = S["st"][3] if S["mixed"] else S["st"][2]
        def cut(v):
            b = g.intersection(LineString([(v, -999), (v, 999)])).bounds; return b[1], b[3]
        # lower lip: the front edge runs straight from the upper to the lower lip
        i = np.argmin(x); low = p[:, 1] > (p[:, 1].min() + p[:, 1].max()) / 2; k = np.where(low)[0][np.argmin(x[low])]; xb = float(x[k]); yl = float(p[k, 1]); xb, yl = (S["lower"][0], cut(S["lower"][0] + .02)[1] - .05 * np.ptp(p[:, 0]) / L) if "lower" in S else (xb, yl); yu = float(p[i, 1])
        xs = np.unique(np.r_[.03, .08, .16, .3, .5, np.linspace(.75, end - .02, 22)]); C = np.array([cut(v) for v in xs]); h = C[:, 1] - C[:, 0]; ks = S["H"] / h.max(); w = np.interp(xs, [S["st"][0], S["st"][1], S["st"][2]], [S["U"][0], S["U"][0], S["U"][1]])
        ax = C[:, 0] + w * h; m = xs > .6; pa = np.polyfit(xs[m], ax[m], 1); axl = np.polyval(pa, xs) if not S["mixed"] else np.full(len(xs), np.median(ax[m]))                      # axis of the engine in the figure
        t = [(0., float((np.interp(0, xs, axl) - yu) * ks))] + [(float(a), float((c - b) * ks)) for a, b, c in zip(xs, C[:, 0], axl)]
        b = [(0., float((yl - np.interp(xb, xs, axl)) * ks))] + [(float(a - xb), float((d - c) * ks)) for a, d, c in zip(xs, C[:, 1], axl) if a > xb + .02]
        out[n] = dict(S, xb=round(xb, 3), top=[[round(v, 3) for v in q] for q in t], bot=[[round(v, 3) for v in q] for q in b]); r = lambda T, v: float(np.interp(v, *np.array(T).T))
        print(f"{n}: lower lip {xb:.2f} m behind, height scale {ks:.3f}/{L / np.ptp(p[:, 0]):.3f}, axis slope {pa[0] * ks:.3f}; U {r(t, 1.5):.2f} V {r(b, 1.5 - xb):.2f}; end {t[-1][1]:.2f} {b[-1][1]:.2f}; lip {t[0][1]:.2f} {b[0][1]:.2f}")
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nacelles.json"), "w"), indent=0)
    return out
if __name__ == "__main__": run()
