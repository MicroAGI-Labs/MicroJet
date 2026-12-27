"""Tunes what the lattice and the A350 cannot give for a new type (drag of the high-lift devices, brake friction) so that the flown take-off and landing lengths meet the charts of the airport manual.
usage: fit_type.py <type> [--write] [--start '{"cdhl":1.05}'] [--par cdhl,slip,thr]      every flight runs in build/fdm/fdm_test on the low-power cores"""
import fcntl, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../..")); os.chdir(ROOT)
if any(a.startswith("b7") for a in sys.argv): HERE = os.path.join(os.path.dirname(HERE), "boeing")          # the Boeing generator has the same interface
sys.path.insert(0, HERE)
import gen_fdm as g, gen_engine as ge
EXE = os.environ.get("FDM_TEST", "build/fdmb/fdm_test" if HERE.endswith("boeing") else "build/fdm/fdm_test")
AFM = {"a340-300": 1.07, "a340-200": 1.07}      # the A340-300 chart is 7 % shorter than the flight-manual distances in the BEA report on F-GLZU (236.3 t, 8000 ft: 35 ft after 3318 m, times 1.15) and than the 3000 m Airbus quotes at 276.5 t
def run(d, *a): return subprocess.run(["taskpolicy", "-b", EXE, "--dir=" + d, *map(str, a)], capture_output=True, text=True).stdout
def build(t, tune, root): os.makedirs(os.path.join(root, t), exist_ok=True); k = g.Type(t, tune); k.write(root); return os.path.join(root, t)
def chart(c, alt, w):
    for q in c:
        if abs(q["alt_ft"] - alt) < 1: return float(np.interp(w, q["w"], q["len_m"])) if q["w"][0] - .1 <= w <= q["w"][-1] + .1 else None
def points(k):
    ch = k.published() if HERE.endswith("boeing") else json.load(open(os.path.join(HERE, "charts.json")))[k.t]; P = []; top = lambda c, a: min([q["w"][-1] for q in c if abs(q["alt_ft"] - a) < 1] + [k.p["mtow"] / 1000])
    for alt, isa, c, fr in ((0, 0, "tofl", (1, .93, .85, .77)), (4000, 0, "tofl", (.95, .85)), (8000, 0, "tofl", (.93,)), (0, 15, "tofl15", (.96,))):
        if not any(abs(q["alt_ft"] - alt) < 1 for q in ch[c]): continue
        for f in fr:
            w = top(ch[c], alt) * f; m = chart(ch[c], alt, w)
            if m: P.append((alt, isa, round(w, 1), m * AFM.get(k.t, 1)))
    return P
def score(t, tune, pool, say=False):
    with tempfile.TemporaryDirectory() as root:
        d = build(t, tune, root); P = points(g.Type(t, tune)); jobs = [pool.submit(run, d, "--tofl", a, i, w, w, 1) for a, i, w, _ in P]; land = pool.submit(run, d, "type-landing", "-v"); e = []; rows = []
        for (a, i, w, m), j in zip(P, jobs):
            L = [(float(x), l) for l in j.result().splitlines() for x in re.findall(r"len (\d+)", l)]; b = min(L, default=(1e5, "")); e.append((b[0] / m - 1) * 100); rows.append(f"  {w:6.1f} t {a:5.0f} ft ISA{i:+d}: {b[0]:6.0f} chart {m:6.0f} {e[-1]:+5.1f} %   {b[1][5:]}")
        ls = [(float(v) / ((float(lo) + float(hi)) / 2) - 1) * 100 for v, lo, hi in re.findall(r"landing field length \d+ t +([\d.]+) +([\d.]+) \.\. ([\d.]+)", land.result())]
    e, ls = np.clip(np.array(e), -40, 40), np.array(ls); c = float(np.mean(e ** 2) + 1.5 * np.mean(ls ** 2)); print(f"{t} {json.dumps({k: round(v, 4) for k, v in tune.items()})}: cost {c:.1f}, take-off mean {e.mean():+.1f} rms {np.sqrt((e ** 2).mean()):.1f} max {np.abs(e).max():.1f}, landing {[round(float(x), 1) for x in ls]}", flush=True)
    if say: print("\n".join(rows))
    return c, e, ls
if __name__ == "__main__":
    t = sys.argv[1]; arg = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d; par = arg("--par", "cdhl,slip,tmach").split(","); x = {"cdhl": 1.05, "slip": .030, "tmach": .0}; x = {k: x.get(k, 1.0) for k in par}; x.update({k: v for k, v in g.TUNE.get(t, {}).items() if k in par}); x.update(json.loads(arg("--start", "{}"))); step = {k: .05 for k in par}; step["slip"] = .004; step["tmach"] = .04; step["clto"] = .04
    lim = {"cdhl": (.8, 1.5), "slip": (.015, .045), "brake": (.7, 1.6), "tmach": ge.lapse_band(g.Type(t, {}).p["engine"]) if not HERE.endswith("boeing") else (-.12, .12), "clto": (.84, 1.06)}; x = {k: float(np.clip(v, *lim.get(k, (.5, 2)))) for k, v in x.items()}; print("bounds", lim, flush=True)
    with ThreadPoolExecutor(int(arg("--jobs", "6"))) as pool:                                              # Gauss-Newton: one flight programme for each parameter gives the slopes, then the best fit
        best, e, ls = score(t, x, pool)
        for rnd in range(int(arg("--rounds", "2"))):
            J, r = [], np.concatenate([e, 1.2 * ls])
            for k in par: y = dict(x); h = step[k] if x[k] + step[k] < lim.get(k, (.5, 2))[1] else -step[k]; y[k] = x[k] + h; _, e2, l2 = score(t, y, pool); J.append((np.concatenate([e2, 1.2 * l2]) - r) / h * step[k])
            A = np.vstack([np.array(J).T, np.eye(len(par)) * 1.0]); dx = np.linalg.lstsq(A, np.concatenate([-r, np.zeros(len(par))]), rcond=None)[0]; f = 1.0
            for _ in range(3):
                y = {k: float(np.clip(x[k] + f * d * step[k], *lim.get(k, (.5, 2)))) for k, d in zip(par, dx)}; c, e2, l2 = score(t, y, pool, True)
                if c < best: best, x, e, ls = c, y, e2, l2; break
                f *= .4
    if "--write" in sys.argv: lock = open(os.path.join(HERE, ".tune.lock"), "w"); fcntl.flock(lock, fcntl.LOCK_EX); T = json.load(open(os.path.join(HERE, "tune.json"))); T.setdefault(t, {}).update({k: round(v, 4) for k, v in x.items()}); json.dump(T, open(os.path.join(HERE, "tune.json"), "w"), indent=1); print("written", x)
