#!/usr/bin/env python3
"""Doors, cabin windows and flight-deck windows of each type, read from the traced side views (../trace/<type>.json). The strokes of one opening are joined where their ends meet.
Result in the frame of the simulator (z from the centre of the fuselage section): openings.json.   usage: openings.py"""
import json, os, sys; import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/.."); import shape
def groups(L, tol=.045):
    """joins strokes whose ends touch"""
    n = len(L); p = list(range(n))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    E = np.array([[q[0], q[-1]] for q in L]).reshape(-1, 2)
    for i in range(n):
        for k in (0, 1):
            for j in np.where(np.hypot(*(E - E[2 * i + k]).T) < tol)[0] // 2: p[f(j)] = f(i)
    G = {}; [G.setdefault(f(i), []).append(L[i]) for i in range(n)]; return list(G.values())
def ring(g, tol=.06):
    """one closed outline from its strokes"""
    g = [np.array(q) for q in g]; r = g.pop(0)
    while g:
        d = [(min((np.hypot(*(r[-1] - q[0])), 0), (np.hypot(*(r[-1] - q[-1])), 1)), i) for i, q in enumerate(g)]; (e, rev), i = min(d); 
        if e > tol * 3: break
        q = g.pop(i); r = np.vstack([r, (q[::-1] if rev else q)[1:]])
    return r
def read(t):
    d = json.load(open(f"{H}/../trace/{t}.json"))["side"]; s = shape.Shape(t); O = np.array(max(d["outline"], key=len)); lim = 4.6 if t.startswith("a380") else 3.6
    # line of the section centre above the ground in the drawing, from the crown and keel of the constant part
    def edge(x, up):
        z = [];
        for q in d["outline"]:
            q = np.array(q)
            for a, b in zip(q[:-1], q[1:]):
                if min(a[0], b[0]) <= x <= max(a[0], b[0]) and abs(b[0] - a[0]) > 1e-6: z.append(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
        return max(z) if up else min(z)
    xa, xb = (13.5, 16.5) if not t.startswith("a380") else (13.5, 17.5); ya, yb = ((edge(x, True) + edge(x, False)) / 2 for x in (xa, xb)); k = (edge(xa + 18, True) - edge(xa, True)) / 18 if not t.startswith("a380") else 0.; off = -1.126 if t == "a340-200" else 0.                 # its outline has the wheels in it
    zc = lambda x: (ya + yb) / 2 - off + k * (x - (xa + xb) / 2)
    L = [q for q in d["lines"] if len(q) > 1 and np.ptp(np.array(q)[:, 0]) < 4.5 and np.ptp(np.array(q)[:, 1]) < 3.2]; W, D, P, X = [], [], [], []
    for g in groups(L):
        q = np.vstack([np.array(v) for v in g]); lo, hi = q.min(0), q.max(0); sz = hi - lo; m = (lo + hi) / 2
        if not (-lim < m[1] - zc(m[0]) < lim): continue
        e = [round(float(m[0]), 3), round(float(m[1] - zc(m[0])), 3), round(float(sz[0]), 3), round(float(sz[1]), 3)]
        if .15 < sz[0] < .36 and .25 < sz[1] < .60 and m[0] > 4.5: W.append(e)
        elif m[0] < 5.5 and .4 < sz[0] < 2.0 and .3 < sz[1] < 1.3 and e[1] > 0: r = ring(g); P.append([[round(float(a), 3), round(float(b - zc(a)), 3)] for a, b in r])
        elif .5 < sz[0] < 3.6 and .5 < sz[1] < 2.6: D.append(e)
    return dict(windows=sorted(W), doors=sorted(D), panes=sorted(P), centre=round(zc(0), 3), slope=round(k, 5))
if __name__ == "__main__":
    R = {}
    for t in shape.TYPES: r = R[t] = read(t); print(t, "windows", len(r["windows"]), "panes", [len(p) for p in r["panes"]], "centre", r["centre"], r["slope"]); print("   doors", r["doors"])
    json.dump(R, open(H + "/openings.json", "w"))
