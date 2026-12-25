#!/usr/bin/env python3
"""Reads the performance charts of the Airbus "Aircraft Characteristics" manuals from their vector paths -> charts.json
   tofl / tofl15: take-off field length (m) against weight (t) for airport heights 0,2000,.. ft at ISA / ISA+15    lfl: landing field length    payrange: payload (t) against range (nm)"""
import json, os, re, warnings; warnings.filterwarnings('ignore'); import numpy as np, pymupdf
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(H + '/../../../refs/airbus')
#  type: pdf, payload-range, take-off ISA, take-off ISA+15, landing
P = {'a330-200': ('ac_a330', 271, 282, 293, 305), 'a330-200f': ('ac_a330', 273, 285, 296, 308), 'a330-300': ('ac_a330', 276, 287, 298, 310), 'a330-800': ('ac_a330', 278, 289, 300, 312), 'a330-900': ('ac_a330', 279, 290, 301, 313),
     'a340-300': ('ac_a340_200_300', 175, 181, 188, 196), 'a340-200': ('ac_a340_200_300', 174, 182, 189, 197), 'a340-600': ('ac_a340_500_600', 178, 181, 184, 188), 'a340-500': ('ac_a340_500_600', 179, 182, 185, 189), 'a380-800': ('ac_a380', 134, 137, 140, 144), 'a380-861': ('ac_a380', 135, 138, 141, 144)}
def bez(p, n=6): t = np.linspace(0, 1, n + 1)[:, None]; p = np.array(p, float); return (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]
def poly(g):
    out = []
    for it in g['items']:
        if it[0] == 'l': out += [tuple(it[1]), tuple(it[2])]
        elif it[0] == 'c': out += [tuple(v) for v in bez([tuple(v) for v in it[1:5]])]
    return np.array(out)
def axis(words, i, rect):
    """groups of numbers that stand in a line outside the plot and rise evenly: [(slope, offset, values)]; i = 0: along x, 1: along y"""
    W = [(float(w[4].replace(',', '')), (w[0] + w[2]) / 2, (w[1] + w[3]) / 2) for w in words if re.fullmatch(r'\d+(\.\d+)?', w[4])]; G = []
    lo, hi = (rect.x0, rect.x1) if i == 0 else (rect.y0, rect.y1)
    for w in W:
        for g in G:
            if abs(g[0][2 - i] - w[2 - i]) < 2.5: g.append(w); break
        else: G.append([w])
    out = []
    for g in G:
        g = [w for w in g if lo - 6 < w[1 + i] < hi + 6]
        if len({w[0] for w in g}) < 3: continue
        p = np.array([w[1 + i] for w in g]); v = np.array([w[0] for w in g]); k = np.polyfit(p, v, 1); e = np.abs(np.polyval(k, p) - v).max()
        if e < .02 * np.ptp(v): out.append((k, sorted(v), g[0][2 - i]))
    return out
def chart(doc, pn):
    pg = doc[pn - 1]; D = pg.get_drawings(); words = pg.get_text('words'); F = [x['rect'] for x in D if x.get('fill') and x['fill'][0] > .95 and .6 < x['fill'][2] < .95]; rect = max(F, key=lambda r: r.width * r.height)
    C = {}
    for x in D:
        c = x.get('color')
        if c is None or max(c) - min(c) < .15 or x['rect'].width + x['rect'].height < 1.5: continue
        q = poly(x)
        if len(q) > 1: C.setdefault(tuple(round(v, 2) for v in c), []).append(q)
    return rect, C, axis(words, 0, rect), axis(words, 1, rect)
def pick(A, lo, hi, n=3):
    """the axis whose numbers lie in lo..hi"""
    c = [a for a in A if a[1][0] >= lo and a[1][-1] <= hi and len(a[1]) >= n]; return max(c, key=lambda a: (len(a[1]), a[1][-1])) if c else None
def chains(L, tol=1.8, turn=28):
    """join the pieces of a curve end to end, only where the direction continues"""
    L = [np.array([v for k, v in enumerate(q) if k == 0 or np.hypot(*(v - q[k - 1])) > 1e-3]) for q in L]; L = [q for q in L if len(q) > 1]
    def tan(q, e):                                                           # direction out of the end e
        a = q[::-1] if e == 0 else q; k = len(a) - 2
        while k > 0 and np.hypot(*(a[-1] - a[k])) < 3: k -= 1
        d = a[-1] - a[k]; return d / np.hypot(*d)
    while True:
        best = None; E = [(q[0], q[-1], tan(q, 0), tan(q, 1)) for q in L]
        for a in range(len(L)):
            for b in range(a + 1, len(L)):
                for ea in (0, 1):
                    for eb in (0, 1):
                        d = np.hypot(*(E[a][ea] - E[b][eb]))
                        if d > tol: continue
                        g = np.degrees(np.arccos(np.clip(-E[a][2 + ea] @ E[b][2 + eb], -1, 1)))
                        if g < turn and (best is None or d * 10 + g < best[0]): best = (d * 10 + g, a, b, ea, eb)
        if best is None: return L
        _, a, b, ea, eb = best; A = L[a] if ea else L[a][::-1]; B = L[b][::-1] if eb else L[b]; L[a] = np.vstack([A, B[1:] if np.hypot(*(A[-1] - B[0])) < .05 else B]); L.pop(b)
RULE = dict(tofl=((150, 660), (1, 5.6)), tofl15=((150, 660), (1, 5.6)), lfl=((70, 460), (1, 3.6)), payrange=((0, 91), (0, 11100)))        # weight or payload (t); length (km) or range (nm)
LEG = {(1., 0., 1.): 0, (0., 0., 1.): 1, (0., .6, 0.): 2, (1., 0., 0.): 3, (.2, .6, .6): 4}
def convert(key, n, rect, C, AX, AY):
    (w0, w1), (l0, l1) = RULE[key]; big = n.startswith('a380'); w1 = w1 if big or key == 'payrange' else 260 if n[:4] == 'a330' else 310 if n[5] in '23' else 450
    def side(A, B):
        W = pick(A, w0, w1); L = pick(B, l0, l1); f = 1000. if key != 'payrange' else 1.
        if key == 'payrange': L = pick(B, 0, 11100, 8); L = L if L and L[1][-1] > 5000 else None; W = [a for a in A if a[1][-1] <= 91 and len(a[1]) >= 8]; W = min(W, key=lambda a: abs(a[0][0]) * -1 if False else a[1][-1]) if W else None
        elif L is None: L = pick(B, 1300, 5600); f = 1.
        if L is None and key == 'lfl': L = pick(B, 2.5, 10); f = 304.8
        return W, L, f
    Wx, Ly, f = side(AX, AY); xw = Wx is not None and Ly is not None
    if not xw: Wy, Lx, f = side(AY, AX); assert Wy is not None and Lx is not None, (n, key, [a[1] for a in AX], [a[1] for a in AY])
    curves = []
    for c, L in C.items():
        for q in chains(L):
            if xw: w, l = np.polyval(Wx[0], q[:, 0]), np.polyval(Ly[0], q[:, 1]) * f
            else: w, l = np.polyval(Wy[0], q[:, 1]), np.polyval(Lx[0], q[:, 0]) * f
            q2 = np.c_[w * (.45359 if key == 'payrange' and n in ('a340-200', 'a340-300') else 1), l]; k = 0 if key != 'payrange' else 1; curves.append((c, q2 if q2[-1, k] >= q2[0, k] else q2[::-1]))
    return curves, xw, (Wx, Ly) if xw else (Wy, Lx)
def main():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; out = {}; fig, ax = plt.subplots(len(P), 4, figsize=(26, 5 * len(P)))
    for r, (n, (pdf, pr, t0, t15, lf)) in enumerate(P.items()):
        doc = pymupdf.open(f'{R}/{pdf}.pdf'); o = out[n] = {}
        for k, (key, pn) in enumerate((('payrange', pr), ('tofl', t0), ('tofl15', t15), ('lfl', lf))):
            rect, C, AX, AY = chart(doc, pn); cv, xw, A = convert(key, n, rect, C, AX, AY); a = ax[r][k]; a.set_title(f'{n} {key} p.{pn} axes {A[0][1][0]:.0f}-{A[0][1][-1]:.0f}, {A[1][1][0]:.1f}-{A[1][1][-1]:.1f}'); a.grid(alpha=.4)
            cv = [q for q in cv if len(q[1]) > 1 and np.ptp(q[1][:, 0]) + np.ptp(q[1][:, 1]) > 4]
            if key != 'payrange':                                            # sort by airport height: the lower, the shorter
                cv = [q for q in cv if np.ptp(q[1][:, 0]) > .22 * (A[0][1][-1] - A[0][1][0]) and np.ptp(q[1][:, 1]) > (900 if key != 'lfl' else 220) and np.diff(q[1][:, 0]).min() > -1.5 and np.diff(q[1][:, 1]).min() > -12]
                if len({c for c, _ in cv}) > 2: cv.sort(key=lambda q: LEG.get(q[0], 9)); H_ = [2000 * LEG.get(c, 9) for c, _ in cv]
                else:
                    m = np.median([q[:, 0].mean() for _, q in cv]); cv.sort(key=lambda q: np.interp(m, q[1][:, 0], q[1][:, 1])); H_ = [2000 * i for i in range(len(cv))]
                o[key] = [dict(alt_ft=h, w=[round(float(v), 2) for v in q[:, 0]], len_m=[round(float(v), 1) for v in q[:, 1]]) for h, (_, q) in zip(H_, cv)]
                for h, (_, q) in zip(H_, cv): a.plot(q[:, 0], q[:, 1], '.-', ms=3, lw=1, label=f'{h} ft'); a.text(q[-1, 0], q[-1, 1], str(h), fontsize=8)
            else:
                cv = [q for q in cv if np.ptp(q[1][:, 0]) > 15]                # not the legend or the passenger line
                o[key] = [dict(nm=[round(float(v), 1) for v in q[:, 1]], payload=[round(float(v), 2) for v in q[:, 0]]) for _, q in cv]
                for _, q in cv: a.plot(q[:, 1], q[:, 0], '.-', ms=4)
    json.dump(out, open(H + '/charts.json', 'w'), separators=(',', ':')); plt.tight_layout(); plt.savefig(os.environ.get('CHART_PNG', '/dev/null'), dpi=48, format='png')
    for n, o in out.items(): print(n, 'curves', {k: len(v) for k, v in o.items()}, ' payload', [(max(q['payload']), max(q['nm'])) for q in o['payrange']])
if __name__ == '__main__': main()
