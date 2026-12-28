#!/usr/bin/env python3
"""Engine decks (format of a350-900/fdm/engines/trent-xwb-84.json) for the engines of the A330, A340 and A380 and for the A350-1000, from published figures.
The deck of the Trent XWB-84 gives the shape of the curves (fan flow and pressure against speed, spool-up). Every other engine is put on it by
  * its take-off thrust and maximum continuous thrust (type certificate data sheets) and its air flow at take-off: these fix the pressure ratio of the equivalent single jet,
  * its fuel flow at 7, 30, 85 and 100 % thrust from the ICAO engine emissions databank (OpenAP copy, refs/engines/engines.csv) plus 2 % for bleed and power off-take,
  * its cruise fuel consumption, from which the deck takes the loss with Mach number.
Speeds inside the deck are normalised so that 1.0 is the design speed of the fan; "n1_scale" turns them into the N1 of the real engine.
usage: gen_engine.py            writes engines/<name>.json next to this file and prints a check of each"""
import math, copy, csv, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "../../.."); X = json.load(open(os.path.join(HERE, "../../a350-900/fdm/engines/trent-xwb-84.json")))
ICAO = {r["uid"]: r for r in csv.DictReader(open(os.path.join(HERE, "engines_icao.csv")))}
tab = lambda t: (lambda v: float(np.interp(v, [p[0] for p in t], [p[1] for p in t])))
P0, T0 = 101325.0, 288.15
def isa(h, M, dT=0.0):
    T = max(T0 - .0065 * h, 216.65); p = P0 * (T / T0) ** 5.25588 if h < 11000 else 22632.06 * np.exp(-9.80665 * (h - 11000) / (287.053 * 216.65)); T += dT; return p, T, M, M * np.sqrt(1.4 * 287.053 * T)
def perf(d, n, a):
    """the same arithmetic as EngineDeck::perf in src/fdm/Engine.cpp: net thrust N, fuel flow kg/s, normalised jet power"""
    p, T, M, V = a; Tt = T * (1 + .2 * M * M); pt = p * (1 + .2 * M * M) ** 3.5 * .995; th = np.sqrt(Tt / T0); dl = pt / P0; W = tab(d["fan_flow_kgps"])(n) * dl / th; f = tab(d["fan_pr"])(n); tau = 1 + (f ** .2857 - 1) / d["eta_fan"]; pr = max(1.0, pt * f / p)
    Vj = np.sqrt(2 * 1005 * Tt * tau * d.get("jet_heat", 1.0) * max(0.0, 1 - pr ** -.2857)) * d["cv"]; c = dl * th; Pj = max(0.0, .5 * W * (Vj * Vj - V * V)) / (c * 1e6); return W * (max(0.0, Vj - d.get("idle_ram_loss", 0) * V * max(0.0, 1 - n / .45)) - V), c * tab(d["ff_vs_jet_power"])(Pj) * (1 - d["ff_mach"] * M), Pj
def solve(f, lo, hi):
    for _ in range(60):
        m = .5 * (lo + hi); lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    return .5 * (lo + hi)
#  F: installed take-off thrust (N, data sheet), mct: maximum continuous, W: air flow at take-off (kg/s), m: position of take-off on the normalised speed scale (larger = fan closer to its limit at take-off, less in hand for the climb),
#  clb: maximum climb thrust (N, Mach, ft), P for the Trent 772B and the CFM56-5C, E for the Trent 7000 and 970B (the Airbus climb better with it, no published figure found); top: speed at which this thrust comes, by a fan that does more above .95 (the XWB curve carried on); same: the other ratings keep their thrust at the new speeds; idle: on the ground (E, towing charts of the A380);
#  n1: N1 at take-off, ISA, sea level, D: fan diameter (m), sfc: cruise fuel consumption (lb/lbf/h) at (Mach, ft, thrust N), lim: take-off / continuous / start EGT and rotor speeds in %
E = {
 "trent-772b": dict(name="Rolls-Royce Trent 772B-60", uid="14RR071", F=316300, mct=282700, W=897, m=.925, n1=.945, rpm=3900, D=2.474, sfc=(.565, .82, 35000, 51000), clb=(68440, .82, 35000), idle=.24, spools=3, lim=dict(n1=99.0, n2=103.3, n3=100.0), n3=1.015, param="epr"),
 "trent-7000": dict(name="Rolls-Royce Trent 7000-72", uid="19RR098", F=324000, mct=289200, W=1290, m=.895, n1=.905, rpm=2683, D=2.845, sfc=(.506, .82, 35000, 50000), clb=(67300, .82, 35000), top=1.02, idle=.24, spools=3, lim=dict(n1=101.5, n2=103.5, n3=101.5), n3=1.02, param="tpr"),
 "cfm56-5c4": dict(name="CFM International CFM56-5C4", uid="2CM015", F=151240, mct=133710, W=483, m=.900, n1=.985, rpm=4784, D=1.836, sfc=(.545, .80, 35000, 29400), clb=(33700, .80, 35000), top=.992, same=True, spools=2, lim=dict(n1=104.2, n2=105.0, n3=105.0, egt_to=950, egt_mct=915, egt_start=725), n3=1.045, egt=1.07, param="n1", accel=1.15),
 # EASA.E.060: thrust, 100 % speeds, limits; in reverse at most 69.0 % N1 (rev: reached at 35 deg C); the 553 is the same engine at the fan speed where it gives 248.1 kN
 "trent-553": dict(name="Rolls-Royce Trent 553-61", uid="8RR044", F=248100, mct=197320, W=858, m=.8604, n1=.8506, rpm=3900, D=2.474, sfc=(.542, .83, 35000, 47000), rev=.675, spools=3, lim=dict(n1=92.5, n2=99.4, n3=97.4), n3=1.0, param="epr"),
 "trent-556a2": dict(name="Rolls-Royce Trent 556A2-61", uid="8RR045", F=260100, mct=197320, W=880, m=.880, n1=.870, rpm=3900, D=2.474, sfc=(.542, .83, 35000, 47000), rev=.675, spools=3, lim=dict(n1=92.5, n2=99.4, n3=97.4), n3=1.0, param="epr"),
 "trent-560a2": dict(name="Rolls-Royce Trent 560A2-61", uid="8RR045", F=275350, mct=197320, W=905, m=.895, n1=.885, rpm=3900, D=2.474, sfc=(.542, .83, 35000, 47000), rev=.675, spools=3, lim=dict(n1=92.5, n2=99.4, n3=97.4), n3=1.0, param="epr"),
 "trent-970b": dict(name="Rolls-Royce Trent 970B-84", uid="18RR082", F=348310, mct=319600, W=1225, m=.900, n1=.875, rpm=2900, D=2.950, sfc=(.518, .85, 35000, 56000), clb=(80000, .85, 35000), top=1.028, idle=.26, spools=3, lim=dict(n1=97.2, n2=98.7, n3=97.8), n3=1.0, param="thr"),
 "gp7270": dict(name="Engine Alliance GP7270", uid="9EA001", F=332440, mct=305400, W=1180, m=.900, n1=.905, rpm=2738, D=2.955, sfc=(.516, .85, 35000, 56194), spools=2, lim=dict(n1=99.0, n2=101.0, n3=101.0, egt_to=1035, egt_mct=1000, egt_start=725), n3=1.03, egt=1.12, param="n1"),
 "trent-xwb-97": dict(name="Rolls-Royce Trent XWB-97", uid="21RR100", F=431500, mct=369600, W=1530, m=.915, n1=.945, rpm=2700, D=2.997, sfc=(.4975, .85, 37000, 60000), spools=3, lim=dict(n1=104.3, n2=102.6, n3=102.2), n3=1.0, param="thr"),
}
def make(key):
    e = E[key]; d = copy.deepcopy(X); q = ICAO[e["uid"]]; wx, fx = tab(X["fan_flow_kgps"]), tab(X["fan_pr"]); m = e["m"]; s = isa(0, 0)
    if "heat" in e: d["jet_heat"] = e["heat"]          # low bypass ratio: hot jet
    d["name"] = e["name"]; d["static_toga_n"] = e["F"]; d["n1_ref_rpm"] = e["rpm"]; d["n1_scale"] = round(e["n1"] / m, 4); d["spools"] = e["spools"]; d["thrust_parameter"] = e["param"]; d["fan_diameter_m"] = e["D"]
    d["fan_flow_kgps"] = [[n, round(w * e["W"] / wx(m), 1)] for n, w in X["fan_flow_kgps"]]; dp = e.get("dip"); w = (lambda n: 1 - dp[0] * math.exp(-((n - dp[1]) / dp[2]) ** 2)) if dp else (lambda n: 1); g = lambda k: [[n, round(1 + k * w(n) * (f - 1), 5)] for n, f in X["fan_pr"]]      # dip (depth, place, width): less thrust in the middle of the speed range than the XWB
    def F(k): d["fan_pr"] = g(k); return perf(d, m, s)[0] - e["F"]
    d["fan_pr"] = g(solve(F, .3, 4.0)); at = lambda T: solve(lambda n: perf(d, n, s)[0] - T, .1, 1.04)
    # fuel: databank points on the jet power of the deck; below idle and above take-off the slope of the XWB deck
    F00 = float(q["max_thrust"]); pts = [(perf(d, at(min(f * F00, .999 * perf(d, 1.04, s)[0])), s)[2], 1.02 * float(q[c])) for f, c in ((.07, "ff_idl"), (.30, "ff_app"), (.85, "ff_co"), (1.0, "ff_to"))]; p0 = pts[0]; k = (pts[3][1] - pts[2][1]) / (pts[3][0] - pts[2][0])
    d["ff_vs_jet_power"] = [[0, round(.80 * p0[1], 4)], [round(.12 * p0[0], 3), round(.86 * p0[1], 4)]] + [[round(a, 3), round(b, 4)] for a, b in pts] + [[round(1.6 * pts[3][0], 2), round(pts[3][1] + k * .6 * pts[3][0], 3)]]
    sf, M, h, T = e["sfc"]; a = isa(h * .3048, M); n = solve(lambda n: perf(d, n, a)[0] - T, .3, 1.2); d["ff_mach"] = 0.0; ff = perf(d, n, a)[1]; d["ff_mach"] = round((1 - sf * T / 4.44822 * .45359237 / 3600 / ff) / M, 4)
    d["idle_ground_n1c"] = e.get("idle", .22)
    if "rev" in e: d["max_reverse_n1c"] = e["rev"]
    # ratings: take-off speed at sea level, the flat-rated lapse with height of the XWB, continuous thrust from the data sheet
    mx, r = .885, lambda v: v; tg = tab(X["toga_n1c"]); c = at(e["mct"]); up = lambda t, base, b0: [[h, round(base + (v - b0) / (1.038 - b0) * (1.038 - base), 4)] for h, v in t]
    d["toga_n1c"] = up(X["toga_n1c"], m, .885); d["mct_n1c"] = up(X["mct_n1c"], c, .845); cl = min(c, m - .02); d["clb_n1c"] = up(X["clb_n1c"], cl, .845)
    if "top" in e:
        T, M, h = e["clb"]; a = isa(h * .3048, M); W0, P0_ = d["fan_flow_kgps"], d["fan_pr"]; at0 = lambda t, x: tab(t)(x) if x <= 1.04 else t[-1][1] + (x - 1.04) * (t[-1][1] - t[-2][1]) / (t[-1][0] - t[-2][0]); N = [p[0] for p in W0 if p[0] < .95] + [.95, .97, .985, 1.0, 1.02, 1.04]
        def F(k): d["fan_flow_kgps"], d["fan_pr"] = ([[n, round(at0(t, n + k * max(0, n - .95)), r)] for n in N] for t, r in ((W0, 1), (P0_, 5))); return perf(d, e["top"], a)[0] - T
        k = solve(F, 0, 3); F(k)
        if "same" in e:
            for q in ("toga_n1c", "mct_n1c", "clb_n1c"): d[q] = [[h, round(min(n, (n + .95 * k) / (1 + k)), 4)] for h, n in d[q]]
    if "clb" in e: T, M, h = e["clb"]; a = isa(h * .3048, M); v = tab(d["clb_n1c"])(h); n = solve(lambda n: perf(d, n, a)[0] - T, .5, 1.2); d["clb_n1c"] = [[q, round(cl + (w - cl) * (n - cl) / (v - cl), 4)] for q, w in d["clb_n1c"]]          # published maximum climb thrust
    if "same" in e: q = tab(d["clb_n1c"]); d["mct_n1c"] = [[h, round(max(n, q(h) + .012 * min(1, h / 36000)), 4)] for h, n in d["mct_n1c"]]          # continuous thrust: about 1 % more fan speed than climb thrust (E)
    d["egt_ratio"] = [[a, round(1.8 + (b - 1.8) * e.get("egt", 1.0) if a else b, 3)] for a, b in X["egt_ratio"]]; d["n3c"] = [[a, round(b * (1 + (e["n3"] - 1) * min(1, a / .8)), 4)] for a, b in X["n3c"]]
    d["accel"] = [[a, round(b * e.get("accel", 1.0), 4)] for a, b in X["accel"]]; d["windmill_cda"] = round(2.9 * (e["D"] / 2.997) ** 2, 2); L = d["limits"]; L.update(e["lim"]); L["egt_to"] = e["lim"].get("egt_to", 900); L["egt_mct"] = e["lim"].get("egt_mct", 850)
    # exhaust temperature: a take-off on the warmest day of the flat rating stays 25 degrees below the limit (engine in mid-life, E)
    hot = lambda: (T0 + d["flat_rating_isa_dev"]) * tab(d["egt_ratio"])(m) - 273.15; want = L["egt_to"] - 25
    if hot() > want: k = ((want + 273.15) / (T0 + d["flat_rating_isa_dev"]) - 1.8) / (tab(d["egt_ratio"])(m) - 1.8); d["egt_ratio"] = [[a, round(1.8 + (b - 1.8) * k if a else b, 3)] for a, b in d["egt_ratio"]]
    d["windmill_n1"] = 1.0; return d
def lapse_band(k, M=.24, G=1.1):
    """how much the take-off thrust may rise or fall with speed ("toga_mach_n1c") so that thrust(M)/thrust(0) stays between two published formulas for the bypass ratio of the engine
    (Torenbeek/Mattingly and Bartel & Young 2008).  A fit to a runway chart must not leave this band: it would hide an error in drag or lift behind thrust the engine does not have."""
    d = json.load(open(os.path.join(HERE, "engines", k + ".json"))); l = float(ICAO[E[k]["uid"]]["bpr"]); n = tab(d["toga_n1c"])(0); F0 = perf(d, n, isa(0, 0))[0]; r = []
    for want in (1 - .45 * (1 + l) / np.sqrt((1 + .75 * l) * G) * M + (.6 + .11 * l / G) * M * M, 1 - .377 * (1 + l) / np.sqrt((1 + .82 * l) * G) * M + (.23 + .19 * np.sqrt(l)) * M * M): r.append(round(solve(lambda t: perf(d, n + t * M, isa(0, M))[0] / F0 - want, -.5, .5), 4))
    return min(r), max(r)
if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "engines"), exist_ok=True)
    for k in E:
        d = make(k); txt = "{\n" + ",\n".join(f' "{a}": {json.dumps(b)}' for a, b in d.items()) + "\n}\n"; open(os.path.join(HERE, "engines", k + ".json"), "w").write(txt); c = isa(35000 * .3048, E[k]["sfc"][1]); clb = tab(d["clb_n1c"])(35000); f = perf(d, clb, c)
        n = solve(lambda n: perf(d, n, c)[0] - E[k]["sfc"][3], .3, 1.2); v = isa(0, .24); g = perf(d, tab(d["toga_n1c"])(0) + d["toga_mach_n1c"] * .24, v)
        print(f"{k:13} jet pressure ratio {tab(d['fan_pr'])(E[k]['m']):.3f}, max climb FL350 {f[0] / 1000:.1f} kN = {f[0] / E[k]['F']:.3f} of take-off, sfc there {f[1] * 3600 / .45359 / (f[0] / 4.44822):.3f}, cruise at n {n:.3f} N1 {100 * n * d['n1_scale'] * np.sqrt(c[1] * (1 + .2 * c[2] ** 2) / T0):.0f} %, take-off at M .24 {g[0] / 1000:.0f} kN, mct n {d['mct_n1c'][0][1]:.3f}, ff_mach {d['ff_mach']}")
    s = isa(35000 * .3048, .85); print("XWB-84 climb %.3f" % (perf(X, 1.028, s)[0] / 374500), "take-off M.24 %.0f" % (perf(X, .885 + .055 * .24, isa(0, .24))[0] / 1000))
