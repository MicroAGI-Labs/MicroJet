#!/usr/bin/env python3
"""Engine decks of the Boeing types: the method of ../airbus/gen_engine.py (take-off, continuous thrust: type certificates; fuel flow: ICAO databank; cruise consumption: makers' or published figures).
Air flows, N1 at take-off, the position of take-off on the speed scale and climb ratings are E where no source is given in data/*.json.
usage: gen_engine.py            writes engines/<name>.json next to this file and prints a check of each"""
import importlib.util, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); AIR = os.path.join(HERE, "../airbus")
s = importlib.util.spec_from_file_location("air_engine", os.path.join(AIR, "gen_engine.py")); g = importlib.util.module_from_spec(s); s.loader.exec_module(g); from types import SimpleNamespace as N
E = {
 "cfm56-7b26": dict(name="CFM International CFM56-7B26", uid="8CM051", F=116990, mct=115210, W=354, m=.90, n1=1.013, rpm=5175, D=1.549, sfc=(.627, .80, 35000, 24400), clb=(24600, .80, 35000), spools=2, lim=dict(n1=104.0, n2=105.0, n3=105.0, egt_to=950, egt_mct=925, egt_start=725), n3=1.03, egt=1.10, param="n1", accel=1.15, dip=(.20, .62, .14), windmill_cda=.40, idle_ram_loss=.5, n1_droop=[.031, .05, .35, .029, .775, .975], clb_n1c=[[0, .820], [5000, .848], [10000, .876], [20000, .936], [30000, .983], [36000, 1.008], [41000, 1.028], [43000, 1.028]]),
 "cf6-80c2b1f": dict(name="General Electric CF6-80C2B1F", uid="2GE045", F=254260, mct=221566, W=802, m=.895, n1=1.05, rpm=3280, D=2.362, sfc=(.595, .80, 35000, 48000), clb=(52500, .85, 35000), spools=2, lim=dict(n1=117.5, n2=112.5, n3=112.5, egt_to=960, egt_mct=925, egt_start=750), n3=1.09, egt=1.10, param="n1"),
 "cf6-80c2b6f": dict(name="General Electric CF6-80C2B6F", uid="2GE048", F=267030, mct=249857, W=816, m=.905, n1=1.08, rpm=3280, D=2.362, sfc=(.572, .80, 35000, 48000), clb=(54000, .80, 35000), spools=2, lim=dict(n1=117.5, n2=112.5, n3=112.5, egt_to=960, egt_mct=925, egt_start=750), n3=1.10, egt=1.11, param="n1", accel=1.12),
 "rb211-535e4": dict(name="Rolls-Royce RB211-535E4", uid="5RR038", F=176300, mct=156600, W=522, m=.900, n1=1.00, rpm=4500, D=1.882, sfc=(.607, .80, 35000, 35000), clb=(38500, .80, 35000), spools=3, lim=dict(n1=108.8, n2=100.3, n3=99.0, egt_to=850, egt_mct=795, egt_start=570), n3=.975, param="epr", accel=1.12),
 "ge90-115b": dict(name="General Electric GE90-115B", uid="21GE184", F=513900, mct=489300, W=1641, m=.905, n1=1.035, rpm=2355, D=3.251, sfc=(.522, .84, 35000, 84500), clb=(90000, .84, 35000), spools=2, lim=dict(n1=110.5, n2=121.0, n3=121.0, egt_to=1090, egt_mct=1050, egt_start=750), n3=1.15, egt=1.22, param="n1"),
 "genx-1b74": dict(name="General Electric GEnx-1B74/75", uid="17GE177", F=341200, mct=305100, W=1190, m=.900, n1=1.00, rpm=2560, D=2.822, sfc=(.506, .85, 35000, 58000), clb=(63000, .85, 35000), spools=2, lim=dict(n1=108.0, n2=117.5, n3=117.5, egt_to=1065, egt_mct=1030, egt_start=750), n3=1.12, egt=1.20, param="n1"),
 "jt8d-15": dict(name="Pratt & Whitney JT8D-15", uid="1PW010", F=68940, mct=61160, W=147, m=.900, n1=.955, rpm=8600, D=1.03, sfc=(.809, .80, 30000, 20000), clb=(23400, .80, 30000), spools=2, lim=dict(n1=102.4, n2=100.0, n3=100.0, egt_to=620, egt_mct=580, egt_start=575), n3=.96, egt=.622, param="epr", accel=.9, heat=1.65, windmill_cda=.50, idle_ground_n1c=.255, idle_ram_loss=1.3),
}
g.E.clear(); g.E.update(E)
# pressure ratio as the gauge shows it. JT8D: against the corrected fan speed that gives the installed thrust of NASA CR-114678 p.14 at Mach .1, .2 and .3 (the three columns fall on one line within .006); above 1.98 continued (E).
# RB211: a share of the fan's pressure ratio, set by 1.62 in the climb and 1.18 on the approach (Birgenair 301 and G-BYAG reports)
EPR = {"jt8d-15": [[0, 1], [.15, 1.005], [.30, 1.035], [.38, 1.09], [.474, 1.2], [.550, 1.3], [.614, 1.4], [.667, 1.5], [.7155, 1.6], [.757, 1.7], [.7965, 1.8], [.8345, 1.9], [.8625, 1.98], [.90, 2.08], [.95, 2.20], [1.0, 2.31], [1.04, 2.39]], "rb211-535e4": .70}
# speed of the core against the corrected fan speed where the scaled curve of the shared deck does not fit. GE90-115B: 113 % N2 at 92.8 % N1 and 30 degrees (ANSV report on PT-MUG, p.33); up to full thrust below the limit of 121 % (E). Display only
CORE = {"ge90-115b": [[0, 0], [.22, .656], [.5, .885], [.7, 1.035], [.79, 1.100], [.885, 1.137], [1.0, 1.170], [1.04, 1.180]]}
if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "engines"), exist_ok=True)
    for k, e in E.items():
        d = g.make(k); d.update({q: e[q] for q in ("windmill_cda", "clb_n1c", "idle_ground_n1c", "idle_ram_loss", "n1_droop") if q in e})                 # what is known better for this engine than the method gives
        if k in EPR: d["epr"] = EPR[k] if isinstance(EPR[k], list) else [[n, round(1 + EPR[k] * (v - 1), 4)] for n, v in d["fan_pr"]]
        if k in CORE: d["n3c"] = CORE[k]
        json.dump(d, open(os.path.join(HERE, "engines", k + ".json"), "w")); P = lambda n, h, M: g.perf(d, n, g.isa(h * .3048, M)); n0 = g.tab(d["toga_n1c"])(0); c = g.tab(d["clb_n1c"])(35000); T, M, h = e["clb"]; q = g.ICAO[e["uid"]]
        th = lambda n1: P(n1 / 100 / d["n1_scale"], 0, 0)[0] / e["F"]
        print(f"{k:12} static {P(n0, 0, 0)[0] / 1000:.1f} kN at N1 {n0 * d['n1_scale'] * 100:.1f}, M .25 {P(n0, 0, .25)[0] / P(n0, 0, 0)[0]:.3f}, climb FL{h // 100} {P(g.tab(d['clb_n1c'])(h), h, M)[0] / 1000:.1f} kN N1 {g.tab(d['clb_n1c'])(h) * d['n1_scale'] * 100:.1f}(c); ff {P(n0, 0, 0)[1]:.3f} ({q['ff_to']}); share of thrust at N1 70 {th(70):.3f} 80 {th(80):.3f} 89 {th(89):.3f} 92.8 {th(92.8):.3f}; ff_mach {d['ff_mach']}")
