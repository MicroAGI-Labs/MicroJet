#!/usr/bin/env python3
"""Flight model files of the A330, A340 and A380 family: <type>/fdm/<type>.xml, fdm.json, engines/, ground.json, published.json.
The A350-900 (a350-900/fdm/tools/gen_model.py and its fdm.json) is the starting point: it was fitted to flight recorder data. For another type every number is replaced by
  * a published one (specs.py, DATA.md, charts.json),
  * the A350's value moved by the difference between the vortex lattices of the two shapes (derivs/*.json, vlm_type.py),
  * or the A350's value scaled with size (inertias with mass x length^2, springs with the load on the leg, limit loads with the area).
Drag is then set so that the aircraft flies the published payload-range point with its engine deck, lift so that it stalls where the published approach speed says.
usage: gen_fdm.py [types] [--damage]        --damage also computes the lattice without the lost parts (slow, needed once per shape)"""
import re, copy, importlib.util, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.normpath(os.path.join(HERE, "../..")); A35 = os.path.join(AC, "a350-900/fdm"); sys.path[:0] = [HERE]
from specs import SPEC, KGL
from shape import Shape
from gen_engine import perf, tab, isa, solve, E as ENG
KT, G = .514444, 9.80665
der = lambda t: json.load(open(os.path.join(HERE, "derivs", t + ".json"))); D35 = der("a350-900"); CASE = {0: "clean M0.2", 3: "conf 2", 5: "conf full"}
RUD_G = {"a330": 1.025, "a340-2": 1.045, "a340-3": 1.045, "a340-5": 1.04, "a340-6": 1.0, "a380": 1.05}      # on top of `rud` of tune.json, which was fitted to VMCG while the rudder still rolled the aircraft the wrong way: with the right sign it leans into the swing and goes .6 to 1.9 m further aside at the light end, this takes it back below 9.1 m (28 December); the A340-600 stays below by itself, and with more its fin load in rudder reversals at 330 kt goes above the limit
def module():
    s = importlib.util.spec_from_file_location("gen_model_copy", os.path.join(A35, "tools/gen_model.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def cas(M, p): return 340.294 * np.sqrt(5 * ((((1 + .2 * M * M) ** 3.5 - 1) * p / 101325 + 1) ** (1 / 3.5) - 1)) / KT
r3 = lambda v, n=4: [round(float(x), n) for x in v]

class Type:
    PODS = {"trent700": 8900, "trent7000": 9600, "cfm56": 4600, "trent500": 7300, "trent900": 8700}; FLEX = {"a33": (2.5, 7.2, 19), "a34": (2.9, 6.2, 16), "a38": (4.1, 4.6, 12)}      # engine, nacelle and pylon in kg (E); wing: lift gain, frequencies
    def __init__(self, t, tune=None):
        self.t, self.p, self.s = t, SPEC[t], Shape(t); self.D = der(t); self.m = module(); self.deck = json.load(open(os.path.join(HERE, "engines", self.p["engine"] + ".json"))); self.tune = dict(TUNE.get(t, {}), **(tune or {})); self.ne = len(self.s.engines); self.mass(); self.aero()
    # ------------------------------------------------------------------------------------------------ weights
    def mass(self):
        p, s, m = self.p, self.s, self.m; L = s.length; big = t380 = self.t.startswith("a380"); m.S, m.B, m.MAC, m.LEMAC = s.S, s.b, s.mac, s.lemac; m.XREF = m.LEMAC + .25 * m.MAC; m.ZREF = -.6 if not big else -.9
        pod = self.PODS[s.t["pod"]]; self.pod_kg = pod                          # engine, nacelle and pylon (E)
        m.OEW = float(p["oew"]); m.OEW_CG = (round(m.LEMAC + p["cg"][0] * m.MAC, 3), 0.0, -.75 if not big else -.35); e = np.array(s.engines); xe = e[:, 0] + .45 * s.nacelle[0]; af = m.OEW - self.ne * pod; h = s.b / 2
        # radii of gyration of the A350 without its engines; the engines are added where they hang
        ix = af * (.251 * h) ** 2 + pod * (e[:, 1] ** 2).sum(); iy = m.OEW * (.36 * L / 2) ** 2; iz = .955 * (af * (.251 * h) ** 2 + iy) + pod * (e[:, 1] ** 2).sum() * .98
        m.IXX, m.IYY, m.IZZ, m.IXZ = round(ix, -4), round(iy, -4), round(iz, -4), round(.044 * iy, -4)
        # wing tanks: the space between the spars (15 to 62 % chord) from the root to 85 % span. Its volume comes out within 3 % of the published one (A330 91.3, A340-600 131.3 m3), so its centre is used as the centre of the fuel
        yy = np.linspace(s.root, .85 * s.tip, 300); ch = np.array([float(s.chord(a)) for a in yy]); ar = ch * ch * np.interp(yy / s.tip, [0, .12, .35, .6, 1], [.150, .145, .12, .11, .105]); yt = float(np.trapezoid(ar * yy, yy) / np.trapezoid(ar, yy)); xt = float(np.trapezoid(ar * (np.array([float(s.le(a)) for a in yy]) + .385 * ch), yy) / np.trapezoid(ar, yy)); cr = float(s.chord(s.root)); xc = float(s.le(s.root)) + .42 * cr + (1.3 if self.t == "a340-500" else 0); xtr = float(s.hle(3.0)) + .45 * float(s.hte(3.0) - s.hle(3.0)); w = p["wing_l"] * KGL / 2; self.span_fuel = (yy, np.concatenate([[0], np.cumsum((ar[1:] + ar[:-1]) / 2 * np.diff(yy))]), np.array([float(s.le(a)) for a in yy]) + .385 * ch)
        m.TANKS = [("left wing", (round(xt, 2), -round(yt, 2), round(float(s.zm(yt)), 2)), round(w, 1)), ("right wing", (round(xt, 2), round(yt, 2), round(float(s.zm(yt)), 2)), round(w, 1)), ("centre", (round(xc, 2), 0.0, -1.65), round(max(p["centre_l"] * KGL, 1.0), 1)), ("trim", (round(xtr, 2), 0.0, round(float(s.hz(3.0)), 2)), round(p["trim_l"] * KGL, 1))]
        self.px = (round(.263 * L, 1), round(.677 * L, 1)); z = -.35 if not big else .4; tip = .74 * s.tip; xl = float(s.le(tip)) + .4 * float(s.chord(tip)); self.xtail = round(float(s.vle(5.0)) + 2.2, 1)
        order = [i for i in range(self.ne)]; m.PAYLOAD = [("payload-fwd", (self.px[0], 0, z)), ("payload-aft", (self.px[1], 0, z))] + [(f"lost-eng-{i + 1}", (round(float(xe[i]), 2), round(float(e[i, 1]), 2), round(float(e[i, 2]), 2))) for i in order] + [("lost-wing-l", (round(xl, 1), -round(tip, 1), 1.0)), ("lost-wing-r", (round(xl, 1), round(tip, 1), 1.0)), ("lost-tail", (self.xtail, 0, 2.6))]
        m.ENGINES = [(round(float(xe[i]), 2), round(float(e[i, 1]), 2), round(float(e[i, 2]), 2)) for i in order]; m.EYE = (2.9, -.53, .95) if not big else (3.3, -.53, .55); m.NAME, m.TITLE = p["name"], p["title"]
        hr = s.h["b"] / 2; y = np.linspace(s.h["root"], hr - .15, 200); Sh = 2 * np.trapezoid(s.hte(y) - s.hle(y), y) + 2 * s.h["root"] * float(s.hte(s.h["root"]) - s.hle(s.h["root"])); z = np.linspace(s.v["le"][0][0], s.vtop, 200); Sv = np.trapezoid(s.vte(z) - s.vle(z), z)
        ah = float(np.mean(s.hle(y) + .25 * (s.hte(y) - s.hle(y)))) - m.XREF; av = float(np.mean(s.vle(z) + .25 * (s.vte(z) - s.vle(z)))) - m.XREF; m.AREAS = (round(Sh, 1), round(ah, 1), round(Sv, 1), round(av, 1)); self.Sh, self.Sv = Sh, Sv
    # ------------------------------------------------------------------------------------------------ aerodynamics
    def aero(self):
        p, s, m, D, T = self.p, self.s, self.m, self.D, self.tune; q, q5 = D["clean M0.2"], D35["clean M0.2"]; ra = lambda k, c=0, lo=.4, hi=2.5: float(np.clip(D[CASE[c]][k] / D35[CASE[c]][k], lo, hi)); df = lambda k, c=0: D[CASE[c]][k] - D35[CASE[c]][k]
        mr = {.2: 1, .5: 1, .7: 1, .85: 1}; mr = {float(n.split("M")[1]): D[n]["CLa"] / D35[n]["CLa"] for n in D if n.startswith("clean")}; ms = sorted(mr); k = lambda M: float(np.interp(M, ms, [mr[x] for x in ms])); dM = p["mmo"] - .89; self.dM = dM
        hl = (ra("CLa"), ra("CLa", 3), ra("CLa", 5)); kc = [hl[0], hl[0], .5 * (hl[0] + hl[1]), hl[1], .5 * (hl[1] + hl[2]), hl[2]]
        m.M_SLOPE = r3([a * k(M) for a, M in zip(m.M_SLOPE, m.MACHS)], 5); m.M_A0 = r3([a + T.get("a0", .15) for a in m.M_A0], 3); m.SLOPE = r3([a * b for a, b in zip(m.SLOPE, kc)], 5); m.CLA_RAD = round(m.CLA_RAD * hl[0], 3)
        # lift at zero angle of attack: the A350's increments of the flaps with this wing's slope, moved so that the approach is flown at the attitude reported for the type
        m.CL0 = [round(-m.M_A0[0] * m.SLOPE[0], 4)] + r3([a * b * T.get("cl0", 1.0) for a, b in zip(m.CL0[1:], kc[1:])])
        v, w = p["vapp"]; vs = v * KT / p["fac"][1]; cl = 2 * w * G / (1.225 * s.S * vs * vs); f = (cl + .05) / m.CLMAX[5]; self.cl_full = cl; to = T.get("clto", 1.0)                      # final approach speed of the airport manual = VLS = 1.23 VS1g
        c1 = T.get("clean", .5 + .5 * f); m.CLMAX = r3([m.CLMAX[0] * c1, m.CLMAX[1] * (.5 * c1 + .5 * f)] + [a * (1 + (f - 1) * g) * (to[i] if isinstance(to, list) else to if i < 2 else 1 + .6 * (to - 1)) for i, (a, g) in enumerate(zip(m.CLMAX[2:5], (.85, .92, 1.0)))] + [cl + .05], 3)
        sh = lambda y: r3([np.interp(M - dM * max(0, min(1, (M - .5) / .3)), m.MACHS, y) for M in m.MACHS], 4); m.M_CLMAX = sh(m.M_CLMAX); m.M_CLMAX = r3([a * (1 + (c1 - 1) * (1 - .5 * min(1, M / .8))) for a, M in zip(m.M_CLMAX, m.MACHS)], 3); bu = T.get("buffet", 1.0) - 1; m.M_CLMAX = r3([a * (1 + bu * max(0, min(1, (M - .5) / .3))) for a, M in zip(m.M_CLMAX, m.MACHS)], 3); m.M_CLMAX[0] = m.CLMAX[0]; m.M_SLOPE = sh(m.M_SLOPE); m.M_SLOPE = r3(m.M_SLOPE, 5)
        # approach attitude (specs "att", -3 deg path, maximum landing weight, 5 kt over VLS): sets the lift at zero angle in CONF FULL, the other settings in the A350's proportion; att[1] = share of the change that is wing setting (also clean), the rest is flaps. 0.4 deg = lift of the wing that balances the tail
        want, share = p["att"]; a5 = m.CL0; sl = m.SLOPE[5]; d = cl / p["fac"][1] ** 2 * (v / (v + 5)) ** 2 - (want + 3 - .4) * sl - m.CL0[5]; prop = [0] + [(x - a5[0]) / (a5[5] - a5[0]) for x in a5[1:]]; self.dcl0 = d
        m.M_A0 = r3([a - share * d / m.SLOPE[0] for a in m.M_A0], 3); m.CL0 = r3([a + d * (share + (1 - share) * q_) for a, q_ in zip(m.CL0, prop)], 4)
        # drag: parasite drag fitted to range (tune), high-lift parts of the A350, induced drag from the aspect ratio and the lattice
        AR, AR5 = s.b ** 2 / s.S, 64.75 ** 2 / 443; c = "clean M0.5"; ki = lambda d: (d[c]["CD"] - .0) / d[c]["CL"] ** 2; ke = .5 * (AR5 / AR) + .5 * ki(D) / ki(D35); m.KIND = r3([m.KIND[0] * ke * T.get("ki", 1.0)] + [a * ke for a in m.KIND[1:]], 5); cd = T.get("cd0", .0140); hd = T.get("cdhl", 1.0); f5 = (0, 8, 17, 26, 33); d5 = [a - m.CD0[0] for a in m.CD0[1:]]; m.CD0 = [cd] + r3([T.get("cdf", cd) + hd * float(np.interp(a, f5, d5)) for a in p["flap"][1:]], 5)      # drag of slats and flaps: the A350's against the flap angle
        m.DM = [m.DM[0]] + r3([x + dM + T.get("mdd", 0.0) for x in m.DM[1:-1]]) + [1.0]; wh = {"a330": 10, "a340": 12, "a380": 22}[self.t[:4]] + (2 if self.t[:6] in ("a340-5", "a340-6") else 0); m.CD_GEAR = round(8.2 * (wh / 10) ** .8 / s.S * T.get("gear", 1.0), 4)
        # pitch: neutral point, tail and damping from the lattice; zero-lift moment so that the stabiliser stands where the A350's does at the same lift
        xn = lambda d: .25 - d["Cma"] / d["CLa"]; dx = xn(q) - xn(q5) + T.get("xnp", 0.0); self.dx = dx; m.XNP = r3([x + dx for x in m.XNP], 4); m.XNP_M = r3([0.0, .5] + [x + dM for x in m.XNP_M[2:]]); m.CM0 = r3([a + (dx - (p["cg"][1] - .29)) * z for a, z in zip(m.CM0, (.5, .6, .9, 1.0, 1.1, 1.3))])
        m.CL_STAB, m.CL_ELEV, m.CM_STAB, m.CM_ELEV = (round(a * ra(b), 4) for a, b in ((m.CL_STAB, "CL_stab"), (m.CL_ELEV, "CL_elev"), (m.CM_STAB, "Cm_stab"), (m.CM_ELEV, "Cm_elev"))); m.CL_Q = round(m.CL_Q * ra("CLq"), 2); m.CM_Q = round(m.CM_Q * ra("Cmq"), 2); m.CL_AD = round(m.CL_AD * ra("CLq"), 2); m.CM_AD = round(m.CM_AD * ra("Cmq"), 2); vol = m.CM_STAB / 2.17
        m.CM_POST = (m.CM_POST[0], r3([a * (.45 + .55 * vol) for a in m.CM_POST[1]], 3))
        # sideways
        m.CY_RUD, m.CN_RUD, m.CL_RUD = m.RUD0; m.CY_B, m.CY_R, m.CY_RUD = (round(a * ra(b), 4) for a, b in ((m.CY_B, "CYb"), (m.CY_R, "CYr"), (m.CY_RUD, "CY_rud"))); m.CL_B = (round(m.CL_B[0] * ra("Clb"), 4), round(m.CL_B[1] * ra("Clb", 5), 4), round(m.CL_B[2] * ra("Clb", 3), 4)); m.CL_P = (round(m.CL_P[0] * ra("Clp"), 4), round(m.CL_P[1] * (D["clean M0.85"]["Clp"] - q["Clp"]) / (D35["clean M0.85"]["Clp"] - q5["Clp"]), 4)); m.CL_R = tuple(round(a * ra("Clr", c), 4) for a, c in zip(m.CL_R, (0, 0, 5, 5)))
        m.CN_P = (round(m.CN_P[0] + df("Cnp"), 4), m.CN_P[1], round(m.CN_P[2] + .5 * (df("Cnp", 3) + df("Cnp", 5)), 4), m.CN_P[3]); m.CN_R = round(m.CN_R * ra("Cnr"), 4); m.CN_RUD = round(m.CN_RUD * ra("Cn_rud"), 4); m.CN_B = round(m.CN_B + df("Cnb"), 4); cr = lambda d: d["Cl_rud"] * np.cos(np.radians(d["alpha"])) - d["Cn_rud"] * np.sin(np.radians(d["alpha"])); m.CL_RUD = round(m.CL_RUD * float(cr(q) / cr(q5)), 4); m.CY_RUD, m.CN_RUD, m.CL_RUD = (round(a * T.get("rud", 1.0) * RUD_G[t[:6] if t[:4] == "a340" else t[:4]], 4) for a in (m.CY_RUD, m.CN_RUD, m.CL_RUD))      # rudder power: fitted to the minimum control speed on the ground (DATA.md)
        ai = [abs(q[f"Cl_ail_{i}"]) for i in range(3) if f"Cl_ail_{i}" in q]; a5 = [abs(q5[f"Cl_ail_{i}"]) for i in range(2)]; m.CL_AIL_IN = round(.00098 * ai[0] / a5[0], 6); m.CL_AIL_OUT = round(.00098 * sum(ai[1:]) / a5[1], 6)
        sp = np.array(s.w["spoilers"]); ym = sp.mean(1); wd = np.array([(b - a) * float(s.chord(.5 * (a + b))) ** .5 for a, b in sp]); wd *= len(wd) / wd.sum(); span = (sp[:, 1] - sp[:, 0]).sum() / (s.b / 2); self.sp_y, self.sp_w = ym, wd; k = float(np.clip(span / .42, .8, 1.2)); m.CL_SP = r3([a * k for a in m.CL_SP], 3); m.SP_Y, m.SP_W = r3(ym, 2), r3(wd, 3)
        m.SP_ARM = float((ym * wd).sum() / wd.sum()); m.CL_ROLL_SP = [round(-c / 2 * m.SP_ARM / m.B * .92, 4) for c in m.CL_SP]; g = json.load(open(os.path.join(HERE, "ground", self.t + ".json"))) if os.path.exists(os.path.join(HERE, "ground", self.t + ".json")) else None
        m.GROUND = os.path.join(HERE, "ground", self.t + ".json") if g else os.path.join(A35, "tools/ground.json"); m.FLEX_WING = -.0042 if self.t[:4] != "a380" else -.0048
    # ------------------------------------------------------------------------------------------------ performance with the engine deck, without flying: used to set the drag
    def cd(self, M, CL):
        m = self.m; st = .0000105 * (4.2 * 57.3 / 57.3) ** 2 * 0; return m.CD0[0] + float(np.interp(0, m.CONF, m.KIND)) * CL * CL + m.cd_wave(M, CL) + st
    def specific_range(self, w, M, fl):
        a = isa(fl * 30.48, M); q = .5 * a[0] / (287.053 * a[1]) * a[3] ** 2; CL = w * G / (q * self.s.S); Dr = q * self.s.S * self.cd(M, CL); n = tab(self.deck["clb_n1c"])(fl * 100)
        if CL > float(np.interp(M, self.m.MACHS, self.m.M_CLMAX)) / 1.3 - .02 or self.ne * perf(self.deck, n, a)[0] < Dr * 1.02 + w * G * 1.0 / a[3]: return None
        n = solve(lambda n: self.ne * perf(self.deck, n, a)[0] - Dr, .3, 1.1); return a[3] / KT / 3600 / (self.ne * perf(self.deck, n, a)[1]), CL / self.cd(M, CL), fl                             # nm per kg
    def best(self, w, M): return max((r for r in (self.specific_range(w, M, f) for f in range(270, self.p["ceiling"] // 100 + 1, 20)) if r), default=None)
    def range(self, tow, zfw):
        M = self.p["cruise"]; W = np.linspace(.92 * zfw, tow, 9); B = [self.best(w, M) for w in W]; W, B = zip(*[(w, b) for w, b in zip(W, B) if b]); sr = lambda w: float(np.interp(w, W, [b[0] for b in B])); self.B = B
        d = sr(zfw); hold = .5 * 215 / (.443 * d); div = 200 / (.53 * d) + 1750 * tow / 280000; climb = 1700 * tow / 280000; lo, hi = zfw, tow          # 30 minutes at 1500 ft, 200 nm at FL250 (factors: the A350 of the simulator, flown by fdm_test), 5 % of the trip
        for _ in range(40):
            lw = .5 * (lo + hi); trip = tow - lw; lo, hi = (lo, lw) if lw - zfw >= hold + div + .05 * trip else (lw, hi)
        nm, w = 0.0, tow - climb
        while w > hi: d = min(1000.0, w - hi); nm += sr(w - d / 2) * d; w -= d
        self.info = (hold, div); return nm
    def fit_range(self):
        (nm, pay), (nf, _) = self.p["pr"]; zfw = self.p["oew"] + pay; full = min(self.p["mtow"], self.p["oew"] + (self.p["wing_l"] + self.p["centre_l"] + self.p["trim_l"]) * KGL)
        def f(cd): self.tune = dict(self.tune, cd0=cd); self.m = module(); self.mass(); self.aero(); return 1.044 * self.range(self.p["mtow"], zfw) / nm - 1 + 1.024 * self.range(full, self.p["oew"]) / nf - 1          # 1.044 and 1.024: the simulator flies further than this estimate (mean of four types, fdm_test type-range)         # half of the error at each end of the chart
        lo, hi = .009, .022
        for _ in range(24): m = .5 * (lo + hi); lo, hi = (m, hi) if f(m) > 0 else (lo, m)
        f(round(.5 * (lo + hi), 5)); return self.tune["cd0"]
    # ------------------------------------------------------------------------------------------------ fdm.json
    def config(self):
        p, s, m, t = self.p, self.s, self.m, self.t; A = json.load(open(os.path.join(A35, "fdm.json"))); c = copy.deepcopy(A); big = t.startswith("a380"); dv = m.derived()
        if t[:3] in ("a33", "a34"): dv["alpha_warn"][0] = 10.0; dv["alpha_warn_mach"] = [10.0, 10.0, 7.9, 6.8, 5.8, 4.2, 3.6, 3.4, 3.4]                                    # P: stall warning, clean, as recorded on an A330-200 (BEA report on F-GZCP, figures 11 and 62); between the points and for the other types with this wing section: E
        kw = p["mtow"] / 283000; ne = self.ne; g = s.gear
        c.update(model=f"fdm/{t}.xml", engine=f"fdm/engines/{p['engine']}.json"); c["aero"] = m.aero_block(dv); c["engines"] = [list(e) for e in m.ENGINES]; c["engine_y"] = round(max(e[1] for e in m.ENGINES), 2); f = os.path.join(HERE, "damage", t + ".json"); c.pop("damage_aero"); 
        if os.path.exists(f): c["damage_aero"] = json.load(open(f))
        ws = .052 * p["mtow"] * (.96 if big else 1); L = s.length; x0 = s.fus[:, 0]; cone = float(x0[-1]) - 20 if not big else 48.3; a = np.linspace(s.lemac + 1.25 * m.MAC, float(s.vle(3.)) + .3, 5); fw = np.linspace(s.lemac - .9 * m.MAC, 8, 4); vol = self.Sv / 51.0; hvol = self.Sh / 82.0
        c["damage"] = dict(A["damage"], vd_kt=p["vd"], md=p["md"], flutter_kt=round(1.152 * p["vd"]), flutter_mach=round(p["md"] + .07, 3), flutter_hz=2.6 if not big else 1.9, fin_limit_n=round(280000 * vol * m.CY_B / -.8 * s.S / 443 / vol * 1.0, -3), tailplane_limit_n=round(380000 * (hvol * .5 + .5 * kw), -3), tail_kg=round(9000 * (.5 * vol + .5 * hvol), -2), tail_cl_stab=m.CL_STAB, tail_cl_elev=m.CL_ELEV, tail_arm_y=round(.42 * s.h["b"] / 2, 2), spoiler_circuit=p["hyd"],
                           wing=dict(structure_kg=round(ws, -2), engine_kg=self.pod_kg, engine_x=m.ENGINES[-1][0], nacelle_lift_m2=round(45 * (s.nacelle[2] / 1.95) ** 2), nacelle_side_m2=round(20 * (s.nacelle[2] / 1.95) ** 2)), fuselage=dict(x_tail=self.xtail, x0=3, x1=round(L - 7.8), aft=r3(a, 1), forward=r3(fw, 1)), spoiler_y=r3(self.sp_y, 2))
        c["damage"]["wing"]["engines"] = [[e[0], abs(e[1])] for e in m.ENGINES if e[1] > 0]
        c["mass"] = dict(oew_kg=p["oew"], oew_cg=p["cg"][0], zfw_cg=p["cg"][1], max_payload_kg=p["mzfw"] - p["oew"], payload_x=list(self.px), mtow_kg=p["mtow"], mlw_kg=p["mlw"], mzfw_kg=p["mzfw"])
        c.pop("rops", None)                                                                      # runway overrun protection and brake to vacate: A350 and A380
        if self.t.startswith("a380"): c["rops"] = dict(one_state=False, dry=3.0, wet=2.3, btv=2.0)
        c["limits"] = dict(A["limits"], flare_ft=100, flare_down_deg=.3, altn_max="310/.86" if self.t.startswith("a380") else "330/.82", direct_max="310/.86" if self.t.startswith("a380") else "305/.80", vmo_kt=p["vmo"], mmo=p["mmo"], vfe_kt=p["vfe"], vle_kt=p["vle"], mle=p["mle"], v_breakup_kt=round(1.147 * p["vd"]), m_breakup=round(p["md"] + .025, 3), pitch_warn_deg=round(p["tail_angle"][0] - .6, 1), tailstrike_deg=round(p["tail_angle"][0] - .4, 1), ceiling_ft=p["ceiling"], egt_max=self.deck["limits"]["egt_to"], crosswind_kt=p["crosswind"], tailwind_kt=p["tailwind"])
        sw = np.degrees(np.arctan((float(s.le(.85 * s.tip)) + .25 * float(s.chord(.85 * s.tip)) - float(s.le(.35 * s.tip)) - .25 * float(s.chord(.35 * s.tip))) / (.5 * s.tip))); hx = float(s.hle(.5 * s.h["b"] / 2)) + .3 * float(s.hte(.5 * s.h["b"] / 2) - s.hle(.5 * s.h["b"] / 2)); vz = .55 * s.vtop
        S = c["surfaces"]; S.update(lever1_alt=p["alt1"], elevator=list(p["elevator"]), aileron_max=p["ail"], rudder_max=p["rudder"], stab=list(p["stab"]), vortex_points=dict(sweep_deg=round(float(sw), 1), stab=[round(hx, 1), round(.5 * s.h["b"] / 2, 1), round(float(s.hz(.5 * s.h["b"] / 2)), 1)], fin=[round(float(s.vle(vz)) + 2.0, 1), round(vz, 1)]),
                 spoiler_ground=p["spoiler_ground"], spoiler_arm=r3(self.sp_y / m.SP_ARM, 3), spoiler_weight=r3(self.sp_w, 3), speedbrake_max=p["speedbrake"], slat_deg=p["slat"], flap_deg=p["flap"], aileron_droop=p["ail_droop"], spoiler_droop=[0] * 6, takeoff_trim=p.get("to_trim") or ([[15, 6.4], [45, 2.4]] if not big else [[29, 5.4], [44, 2.2]]))
        rm = p["rudder"]; S["rudder_limit"] = [[a, round(b * rm / 34, 1)] for a, b in A["surfaces"]["rudder_limit"]]; S["outboard_lock_kt"] = 190 if not big else 240; S["rates"] = dict(A["surfaces"]["rates"], elevator=30 if not big else 37, aileron=30 if not big else 35, rudder=30, flap=1.2 if not big else 1.1, slat=1.5); S.pop("spoiler_roll_onset") if False else None
        if t[0] == "b":                                                                          # the Boeing laws do not read these
            for k in ("sideslip_full", "sideslip_cy", "sideslip_release"): S.pop(k)
            S.update(sideslip_rate=2.0, sideslip_limit=[[120, 7], [160, 6], [250, 3.5], [340, 2]])
        elif big: S["sideslip_cy"] = round(m.CY_B + m.CY_RUD * m.CN_B / m.CN_RUD, 3)                 # pedals: sideslip on the A380 as on the A350, rudder angle on the A330 and A340 (P: Airbus Safety First, "Use of Rudder", April 2025). For the law: what the rudder does to the aircraft
        else:
            for k in ("sideslip_full", "sideslip_cy", "sideslip_rate", "sideslip_release"): S.pop(k, None)
            S["pedal_rudder"] = dict(cn_beta=[round(.96 * m.CN_B * k, 4) for k in (1, 1, 1.05, 1.08, 1.14, 1.20)], cn_beta_mach=[[0, 1], [.5, 1.05], [.8, 1.18], [.89, 1.15], [.95, 1.05]], cn_r=m.CN_R, cy_beta=m.CY_B, cy_rudder=m.CY_RUD); S["speedbrake_to_alpha_max"] = True      # .96: fitted, so that the rudder comes out in proportion (type-pedals; E). P: speedbrakes go in by themselves above alpha max (BEA report on F-GLZU, A340-300)
        c["autoflight_data"] = dict(climb_cas_kt=p["clb"][0], climb_mach=p["clb"][1], cruise_mach=p["cruise"], descent_cas_kt=p["des"][0], descent_mach=p["des"][1])
        v = c["speeds"]; v.update({} if big else dict(f_app2=1.45, f_app3=1.35) if t in ("a340-500", "a340-600") else dict(f_app2=1.38, f_app3=1.32)); [v.pop(k) for k in ("f_app2", "f_app3", "s_app") if t[0] == "b"]; v.update(vmca_kt=p["vmc"][0], vmcg_kt=p["vmc"][1], vmcl_kt=p["vmc"][2], green_dot_cl=round(self.tune.get("gd", .604 * (self.tune.get("cdf", m.CD0[0]) / m.KIND[0] / (.0138 / .0440)) ** .5), 4)); q = p["mtow"] / 283000; v["v1_ratio"] = self.tune.get("v1") or [[round(a[0] * q, 1)] + a[1:] for a in A["speeds"]["v1_ratio"]]
        if p.get("gd_alt"): v["green_dot_alt"] = p["gd_alt"]                                     # kt per 1000 ft above FL200 (DATA.md, "Green dot high up")
        if "v2" in p: v["v2"] = p["v2"]                                                          # V2 / VS1g above the 1.13 of the regulations where the tail limits the rotation (VMU; as on the A350-1000)
        if "dvr" in p: v["v2_minus_vr_kt"] = p["dvr"]                                            # V2 - VR of published take-offs (DATA.md); A350-1000: that of the A350-900
        if "dvr_light" in p: v["v2_minus_vr_light_kt"] = p["dvr_light"]                          # the same where VMCA holds VR up: a light twin gains more speed before 35 ft
        # flare: elevator per full stick and per degree per second. A330-300: read from its flight recorder (Taipei Taoyuan 2016, tests/fdm/recorded/tpe.json); the A340-300 fits it (Cayenne 2001: half stick, 2 to 3 degrees of attitude). A340-500/-600: the same (E). A380: between it and the A350 (E)
        c["gains"] = dict(c["gains"], flare_stick=15.5 if t.startswith("a380") else 13.0, flare_damping=1.3 if t.startswith("a380") else .8)
        # rotation at take-off (Airbus Safety First, "A focus on the takeoff rotation"): direct stick-to-elevator law on the A330-200/-300 and A340-200/-300 (only the A340-300 of these keeps its tail off the ground), pitch-rate law on all later types
        if t in ("a330-200", "a330-300", "a340-200", "a340-300"): c["gains"] = dict(c["gains"], rotation_direct=True, rotation_gain=self.tune.get("rotg", .78), rotation_damping=self.tune.get("rotq", .80), rotation_rate_limit=4.0, tail_protection=t == "a340-300", blend_time=2.5)
        self.gear(c, A); c["wing_flex"] = dict(A["wing_flex"], ref_mass_kg=round(p["mtow"] * .88, -3), lift_gain=self.FLEX[t[:3]][0], offset=.45, omega1=self.FLEX[t[:3]][1], omega2=self.FLEX[t[:3]][2])
        w = p["wing_l"] * KGL / 2; c["fuel"] = dict(wing_kg=round(w, 1), centre_kg=round(max(p["centre_l"] * KGL, 1.0), 1), trim_kg=round(p["trim_l"] * KGL, 1), max_imbalance_kg=3000, trim_x=m.TANKS[3][1][0], cg_target=round(p["cg"][1] + (.07 if not big else .04), 3), cg_aft=.385 if not big else .43)
        c["fuel"].update(low_kg=3300 if t[3] != "5" and ne < 4 or t in ("a340-200", "a340-300") else 5000 if not big else 6000); c["fuel"].update(dict(trim_ground_kg=2400, trim_ground_from_kg=36500) if not big else {})                       # E, from training notes
        c["fuel"].update(self.tanks())
        area, vol = (np.pi / 4 * 5.64 ** 2, 1) if not big else (47.2, 1); c["systems"] = dict(A["systems"], cabin_alt=p["cabin"][1], max_diff_psi=p["cabin"][0], apu_start_s=60 if not big else 75, cabin_volume_m3=round(830 * area * (L - 14) / (28.5 * 52.8)), pack_flow_kgps=round(2.0 * p["pax"] / 325, 2), **self.systems()); S["hydraulics"] = self.circuits(); S["spoiler_roll_from"] = 1 if not big else 2
        if big: c["reversers"] = [2, 3]                                                              # P: only the inner engines have them
        c["pax"] = p["pax"]; return c
    def systems(self):
        """who drives what. A380: Airbus lecture on its flight controls (HAW Hamburg, 27 Sep 2007): 2 hydraulic systems, 4 engine pumps each, electric back-up; A330: training cards (3000 psi, green on engines 1+2, blue 1, yellow 2). A340 and the generator ratings: E"""
        t = self.t
        if t.startswith("a380"): return dict(gen_kva=150, apu_kva=240, ext_kva=360, load_scale=1.4, generators=[0, 1, 2, 3], hydraulics=dict(psi=5000, low_psi=2900, electric_actuators=True, pumps=[[1, 2], [3, 4]], gear=0, steering=0, brakes=[0, 1], flaps=[0, 1], slats=[0, -1]))
        h = dict(psi=3000, low_psi=1450, electric_actuators=False, electric_auto=False, rat_green=True, pumps=[[1, 2], [2], [1]] if self.ne == 2 else [[1, 4], [3], [2]], gear=0, steering=0, brakes=[0, 2], flaps=[0, 1], slats=[2, 0])
        return dict(gen_kva=115 if self.ne == 2 else 75, apu_kva=115, ext_kva=180, load_scale=.5, generators=[0, -1, 1, -1] if self.ne == 2 else [0, 1, 2, 3], hydraulics=h)
    def tanks(self):
        """every tank by itself. Volumes: type certificates (A340-600: outer 12 442, inner 1+4 49 178, inner 2+3 69 648 l; A380: all eleven tanks). A330 and A340-200/-300: the certificate gives only the wing, outer tank 3 650 l each (training notes)"""
        t, p, w = self.t, self.p, self.p["wing_l"] / 2; yy, V, X = self.span_fuel; V = V / V[-1]
        def at(a, b): y = np.interp(np.linspace(a, b, 40), V, yy); return round(float(np.interp(y, yy, X).mean()), 2), round(float(y.mean()), 2)     # centre of the part of the wing's fuel between the shares a and b, from the root
        cells = []; add = lambda i, n, side, g, l, x, y: cells.append(dict(id=i, name=n, side=side, group=g, kg=round(l * KGL, 1), x=x, y=y)); trim, ctr = self.m.TANKS[3][1], self.m.TANKS[2][1]; LR = (("l", "L", 0, -1), ("r", "R", 1, 1)); P = lambda key, cell, eng=0, stby=False: dict(key=key, cell=cell, eng=eng, stby=stby)
        if t.startswith("a380"):
            L = dict(feed_in=29349, inner=46142, mid=36461, feed_out=27632, outer=10340); a = np.cumsum([0, L["feed_in"] + L["inner"], L["mid"], L["feed_out"], L["outer"]]) / w; k = L["inner"] / (L["inner"] + L["feed_in"])
            for q, n, side, sg in LR:
                x, y = at(a[0], a[1]); add("f2" if side == 0 else "f3", "FEED TK " + "23"[side], side, 0, L["feed_in"], round(x - 3.3 * k, 2), sg * (y - 1.2)); add(q + "i", n + " INR TK", side, 0, L["inner"], round(x + 3.3 * (1 - k), 2), sg * (y + .8)); x, y = at(a[1], a[2]); add(q + "m", n + " MID TK", side, 1, L["mid"], x, sg * y); x, y = at(a[2], a[3]); add("f1" if side == 0 else "f4", "FEED TK " + "14"[side], side, 2, L["feed_out"], x, sg * y); x, y = at(a[3], a[4]); add(q + "o", n + " OUTR TK", side, 3, L["outer"], x, sg * y)
            add("trim", "TRIM TK", 3, 0, p["trim_l"], trim[0], 0); F = ["f1", "f2", "f3", "f4"]; I, M, U = ["li", "ri"], ["lm", "rm"], ["lo", "ro"]
            pumps = [P(k, f, n + 1) for n, (k, f) in enumerate(zip(("l-main", "l-main2", "r-main2", "r-main"), F))] + [P(k, f, n + 1, True) for n, (k, f) in enumerate(zip(("l-stby", "l-stby2", "r-stby2", "r-stby"), F))] + [P(c + str(i), c) for c in I + M for i in (1, 2)] + [P(c + "1", c) for c in U] + [P("tr1", "trim"), P("tr2", "trim")]
            # order of the automatic refuelling: levels per tank in kg, as published by the FlyByWire A380X project
            ref = [(F, [4500] * 4), (U, [4000] * 2), (F, [7000] * 4), (I, [5500] * 2), (F, [20558, 21836, 21836, 20558]), (M, [27127] * 2), (I, [34330] * 2), (U, [7693] * 2)]
            return dict(scheme="a380", cells=cells, engine_cell=F, apu_cell="f4", pumps=pumps, refuel=[dict(cells=a, to=b) for a, b in ref], trim_by_fuel=[[47000, 0], [50000, 3000], [53000, 4500], [60000, 5500], [80000, 6500], [100000, 7500], [140000, 8500], [160000, 9000], [200000, 12500], [220000, 14500], [240000, 13500]], jettison=dict(kgps=41.7, leave_kg=8000, **{"from": I + M + ["trim"]}))
        tr = [[0, 0], [36499, 0], [36500, 2400]]; C = ["ctr"]
        if t in ("a340-500", "a340-600"):
            L = dict(i2=34824, i1=24589, o=6221); a = np.cumsum([0, L["i2"], L["i1"], L["o"]]) / w
            for q, n, side, sg in LR:
                for g, (i, l) in enumerate(((("i2", "i3")[side], L["i2"]), (("i1", "i4")[side], L["i1"]), ("o" + q, L["o"]))): x, y = at(a[g], a[g + 1]); add(i, ("INR TK " + i[1]) if i[0] == "i" else n + " OUTR TK", side, g, l, x, sg * y)
            inn = ["i1", "i2", "i3", "i4"]; ref = [(inn, [4500] * 4), (["ol", "or"], [1e6] * 2), (inn, [1e6] * 4), (C, [1e6])]; eng = inn; jet = dict(kgps=22, leave_kg=20000, **{"from": C + inn})
        else:
            o = 3650; a = [0, 1 - o / w, 1]
            for q, n, side, sg in LR:
                for g, (i, l) in enumerate((("i" + q, w - o), ("o" + q, o))): x, y = at(a[g], a[g + 1]); add(i, n + (" OUTR TK" if g else " INR TK"), side, g, l, x, sg * y)
            inn = ["il", "ir"]; ref = [(inn, [4500] * 2), (["ol", "or"], [1e6] * 2), (inn, [1e6] * 2), (C, [1e6])]; eng = inn if self.ne == 2 else ["il", "il", "ir", "ir"]; jet = dict(kgps=16.7, leave_kg=10000, **{"from": C + inn})
        add("ctr", "CTR TK", 2, 0, max(p["centre_l"], 1), ctr[0], 0); add("trim", "TRIM TK", 3, 0, p["trim_l"], trim[0], 0)
        if self.ne == 2: pumps = [P("l-main", "il", 1), P("l-main2", "il", 1), P("l-stby", "il", 1, True), P("r-main", "ir", 2), P("r-main2", "ir", 2), P("r-stby", "ir", 2, True)]
        else: pumps = [P(k, eng[n], n + 1) for n, k in enumerate(("l-main", "l-main2", "r-main2", "r-main"))] + [P(k, eng[n], n + 1, True) for n, k in enumerate(("l-stby", "l-stby2", "r-stby2", "r-stby"))]
        d = dict(scheme="a346" if t in ("a340-500", "a340-600") else "a330", cells=cells, engine_cell=eng, apu_cell=eng[0], pumps=pumps + [P("ctr-l", "ctr"), P("ctr-r", "ctr")], refuel=[dict(cells=a, to=b) for a, b in ref], trim_by_fuel=tr)
        if self.ne == 4: d["jettison"] = jet
        return d
    def circuits(self): return {} if self.t.startswith("a380") else dict(aileron_l_in=[0, 2], aileron_l_out=[0, 1], aileron_r_in=[0, 2], aileron_r_out=[0, 1], elevator_l=[2, 0], elevator_r=[1, 0], rudder=[0, 1, 2], stabiliser=[2, 1])       # stabiliser, elevators, rudder: training cards; ailerons and spoilers: E
    def gear(self, c, A):
        """legs so that the aircraft stands at the published heights: springs of the A350 scaled with the load, extended length from the height at maximum weight"""
        p, s, m = self.p, self.s, self.m; g, G0 = s.gear, A["gear"]; W = (p["mtow"] + 900) * G; cg = m.LEMAC + p["cg"][1] * m.MAC; f0, f1 = p["fdl"]; big = self.t.startswith("a380"); d0, d1 = (5.3, s.fus[-1, 0] - 11.5) if not big else (6.6, 50.5); fdl = lambda x: f0 + (f1 - f0) * (x - d0) / (d1 - d0); y = p["track"] / 2
        extra = p.get("centre_gear") or p.get("body_gear"); legs = [dict(k="nose", x=g["nose"], y=0, n=1, ref=G0["nose"], wheels=2, R=p["nose_wheel"][0] / 2, twin=p["nose_wheel"][1], tk=1.2e6 if not big else 2.0e6), dict(k="main", x=g["main"], y=y, n=2, ref=G0["main"], wheels=p.get("main_wheels", 4), R=p["tyre"] / 2, twin=p["bogie"][1], ax=p["bogie"][0], tk=p["tyre_k"])]
        if extra:
            sh = extra["share"]; xg = g["nose"] + extra["base"]; legs.append(dict(k="centre" if "centre_gear" in p else "body", x=xg, y=extra.get("track", 0) / 2, n=1 if "centre_gear" in p else 2, ref=G0["main"], wheels=2 * extra["axles"], R=p["tyre"] / 2 if "centre_gear" not in p or extra["axles"] > 1 else .70, twin=extra["twin"], ax=p["bogie"][0] if extra["axles"] > 1 else 0, tk=extra["tyre_k"], share=sh[1] / sh[0]))
        xm = legs[1]["x"]; r = legs[2]["share"] * legs[2]["n"] / 2 if extra else 0; xe = (xm + r * legs[2]["x"]) / (1 + r) if extra else xm; Fn = W * (xe - cg) / (xe - g["nose"]); Fm = (W - Fn) / 2 / (1 + r); F = [Fn, Fm] + ([Fm * legs[2]["share"]] if extra else [])
        ref = [.075 * 283900 * G, .925 * 283900 * G / 2]; out = c["gear"]; heights = []
        for q, L in enumerate(legs):
            R0 = L["ref"]; k = F[q] / ref[0 if L["k"] == "nose" else 1]; f = 1 if L["k"] != "nose" else 1; gc, gl, sm = R0["gas_c"] * k, R0["gas_l"], R0["stroke"]; xt = p.get("leg_travel", 0) if L["k"] == "main" else 0; gl, sm = gl + xt, sm + xt; st = gl - gc / F[q]; st = min(st, sm); defl = F[q] / (L["tk"] * L["wheels"]); h = fdl(L["x"]); zs = -(h - L["R"] + defl); ext = zs - st
            leg = dict(R0, axle_extended=[round(L["x"], 3), round(L["y"], 3), round(float(ext), 3)], gas_c=round(gc), breakout=round(R0["breakout"] * k), damp_linear=round(R0["damp_linear"] * k), damp_compress=round(R0["damp_compress"] * k), damp_rebound=round(R0["damp_rebound"] * k), unsprung=round(R0["unsprung"] * L["wheels"] / (2 if L["k"] == "nose" else 4)), ultimate_load=round(R0["ultimate_load"] * k, -4), tyre_radius=L["R"], twin_spacing=L["twin"], tyre_k=L["tk"])
            if xt: leg.update(gas_l=round(gl, 3), stroke=round(sm, 3))
            if L["k"] == "nose" and L["R"] > .55: leg["tyre_burst"] = 1.05e6 if big else 9.5e5          # burst load: 650 kN of the A350 nose tyre (E) times pressure x width x diameter
            if L.get("ax"): leg["bogie_axle"] = L["ax"]; leg["axles"] = L["wheels"] // 2
            elif L["k"] != "nose": leg.pop("bogie_axle", None); leg.pop("bogie_trim_deg", None)
            if L.get("ax"): leg["bogie_trim_deg"] = p["bogie_tilt"][0 if L["k"] == "main" else 1] if "bogie_tilt" in p else (-8 if L["k"] == "main" else -6) if big else 9        # A330/A340: the rear wheels hang lowest, A380 (and A350): the front ones. P: only so do the lever arms of the Airbus eye-to-wheel table fit; angles E
            out[L["k"]] = leg; heights.append((L["k"], round(F[q] / G / 1000, 1), round(ext, 3)))
        self.legs = heights; k = Fm / ref[1]; out["brakes"] = dict(G0["brakes"], max_torque=round(G0["brakes"]["max_torque"] * k * self.tune.get("brake", 1.0), -2), heat_mass=round(85 * k), antiskid_slip=self.tune.get("slip", .0242), braked=["main"] + (["centre"] if p.get("centre_gear", {}).get("axles") == 2 else ["body"] if big else [])); out["steering"] = dict(G0["steering"], tiller_deg=72 if not big else 70)
        out["steering"]["tiller_deg"] = p.get("tiller", 72)
        if self.t.startswith("a380"): out["brakes"]["autobrake_hi"] = 3.5                          # settings LO, 2, 3, HI (E)
        if big:                                                                                         # tyre scrub of the 20 wheels: fitted to the effective steering angles of the turning table (17.9 deg at 20 deg)
            out["nose"]["slip_stiffness"] = 4.0
            for k in ("main", "body"): out[k]["slip_stiffness"] = 6.5
        else: out["nose"]["slip_stiffness"] = 4.5                                                       # fitted to the turning tables of all eight A330 and A340 types (AC 4-2-0): the nose wheels skid 8 to 11 deg at full steering
        if big: out["steering"]["body_steer_deg"] = 13                                                  # the rear axle of each six-wheel body bogie turns against the nose wheel (P: angle E)
        # what touches the ground when the legs do not hold it: tail contact line through the published tail-strike angle, pods, tips
        S = self.s; zk = lambda x: float(S.keel(x)); main = out["main"]; con = []; xt = np.linspace(m.LEMAC + 2.2 * m.MAC, S.fus[-1, 0] - 1, 60); zw = -(fdl(main["axle_extended"][0])); ang = np.array([(zk(x) - zw) / (x - main["axle_extended"][0]) for x in xt]); i = int(ang.argmin()); xk = float(xt[i]); a = np.tan(np.radians(p["tail_angle"][0])); dz = min(0.0, (zw + a * (xk - main["axle_extended"][0])) - zk(xk)); self.strike = float(np.degrees(np.arctan(ang.min())))
        dz = float(np.clip(dz, -.45, 0)); C = lambda n, x, y, z, k, kind: con.append(dict(name=n, pos=[round(float(x), 2), round(float(y), 2), round(float(z), 2)], k=k, kind=kind)); kk = p["mtow"] / 283000
        C("tail", xk, 0, zk(xk) + dz * 0, 4e6 * kk, "tail"); C("tail-fwd", xk - 1.4, 0, zk(xk - 1.4), 4e6 * kk, "tail"); C("tail-aft", xk + 1.4, 0, zk(xk + 1.4), 4e6 * kk, "tail"); C("tailcone", S.fus[-1, 0], 0, zk(S.fus[-1, 0] - .2), 3e6 * kk, "body")
        for i, e in enumerate(m.ENGINES): C(f"pod-{i + 1}", e[0] - .5, e[1], e[2] - S.nacelle[2], 5e6, "pod")
        yt, xl = S.b / 2 - .1, float(S.tle(S.b / 2 - .1)) + .3; zt = float(S.zm(S.tip)) + float(S.tz(S.b / 2 - .1)) * (1 if S.w["tip"]["kind"] != "winglet" else .1) - .1
        for n, k in (("tip-left", -1), ("tip-right", 1)): C(n, xl, k * yt, zt, 1.5e6, "tip")
        half = float(S.fus[:, 1].max()); C("nose", 3.0, 0, zk(3.0) + .05, 6e6 * kk, "nose"); xw = m.LEMAC + .4 * m.MAC
        for n, x, z in (("belly-fwd", .24 * S.length, 0), ("belly-mid", xw - 3, -.42), ("belly-aft", .66 * S.length, 0)): C(n, x, 0, zk(x) + z, 8e6 * kk, "body")
        for n, x in (("crown-fwd", .18 * S.length), ("crown-aft", .66 * S.length)): C(n, x, 0, float(S.crown(x)), 8e6 * kk, "body")
        C("fin", float(S.vle(S.vtop)) + 2, 0, S.vtop, 2e6, "body"); out["contacts"] = con
    # turning radii of the turning tables (AC 4-2-0, symmetric thrust, no braking): steering angle, nose gear R3, wing tip R4, nose R5, tailplane tip R6 (m)
    TURN = {"a330-300": [[20, 76.9, 102.7, 78.9, 87.7], [40, 41.1, 62.7, 45.1, 52.2], [60, 30.8, 48.0, 36.2, 41.4], [72, 28.5, 43.7, 34.4, 38.7]],
            "a330-200": [[20, 68.0, 94.4, 69.9, 79.1], [40, 36.5, 59.4, 40.5, 48.2], [60, 27.4, 46.8, 32.7, 38.8], [72, 25.4, 43.2, 31.2, 36.5]],
            "a330-900": [[20, 76.9, 104.7, 78.9, 87.7], [40, 41.1, 64.9, 45.1, 52.2], [60, 30.8, 50.4, 36.2, 41.4], [72, 28.5, 46.1, 34.4, 38.7]],
            "a330-800": [[20, 68.0, 96.4, 69.9, 79.1], [40, 36.5, 61.6, 40.5, 48.2], [60, 27.4, 48.9, 32.7, 38.8], [72, 25.4, 45.4, 31.2, 36.5]],
            "a340-300": [[20, 77.2, 102.9, 79.1, 87.9], [40, 41.3, 62.9, 45.3, 52.4], [60, 30.9, 48.2, 36.3, 41.5], [70, 28.9, 44.4, 34.7, 39.1]],
            "a340-200": [[20, 71.4, 97.6, 73.4, 82.2], [40, 38.3, 60.8, 42.3, 49.4], [60, 28.8, 47.5, 34.1, 39.4], [70, 27.0, 44.4, 32.7, 37.4]],
            "a340-600": [[25, 80.2, 104.7, 82.8, 91.1], [40, 53.0, 73.2, 56.9, 63.1], [60, 39.8, 53.6, 44.9, 48.0], [75, 36.6, 46.8, 42.1, 43.6]],
            "a340-500": [[20, 83.5, 110.4, 85.3, 94.9], [40, 44.6, 67.1, 48.5, 56.1], [60, 33.3, 50.8, 38.6, 43.9], [70, 30.9, 46.2, 36.6, 40.9]],
            "a380-800": [[20, 100.16, 135.45, 101.01, 115.87], [40, 50.59, 81.61, 52.89, 66.84], [50, 42.61, 71.43, 45.45, 58.57]]}
    def published(self):
        p = self.p; CH = json.load(open(os.path.join(HERE, "charts.json"))); ch = CH[self.t]; ch = dict(ch, lfl=CH["a340-300"]["lfl"]) if self.t == "a340-200" else ch; q = lambda k: [dict(alt_ft=c["alt_ft"], w=c["w"][::max(1, len(c["w"]) // 14)] + [c["w"][-1]], len_m=c["len_m"][::max(1, len(c["w"]) // 14)] + [c["len_m"][-1]]) for c in ch[k]]
        s = self.s; mid = lambda a, b, y: round(.5 * (float(a(y)) + float(b(y))), 2); yt, yh = float(s.tle.y[-1]), float(s.hle.y[-1])
        return dict(type=self.t, title=p["title"], turn=self.TURN[self.t], turn_points=[[round(yt, 2), mid(s.tte, s.tte, yt)], [round(yh, 2), mid(s.hte, s.hte, yh)]], vapp_kt=p["vapp"][0], vapp_kg=p["vapp"][1], payload_range=[list(x) for x in p["pr"]], cruise_mach=p["cruise"], tail_angle_deg=list(p["tail_angle"]), fdl_m=list(p["fdl"]), thrust_n=self.deck["static_toga_n"], n_engines=self.ne, tofl=q("tofl"), tofl15=q("tofl15"), lfl=q("lfl"))
    def write(self, root=None):
        d = os.path.join(root or AC, self.t, "fdm"); os.makedirs(os.path.join(d, "engines"), exist_ok=True); open(os.path.join(d, self.t + ".xml"), "w").write(self.m.xml().replace("tools/gen_model.py", "common/airbus/gen_fdm.py")); c = self.config(); c["family"] = 345 if self.t[:6] in ("a340-5", "a340-6") else int(self.t[1:4]); c["systems"]["ac_volt"] = 115
        open(os.path.join(d, "fdm.json"), "w").write("{\n" + ",\n".join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in c.items()) + "\n}\n"); pub = self.published(); pub.update(tofl_factor=1.07, tofl_tol=12, tofl_low=10) if self.t in ("a340-200", "a340-300") else None; pub.update(tofl_light=11.5) if self.t.startswith("a380") else None; json.dump(pub, open(os.path.join(d, "published.json"), "w")); txt = open(os.path.join(HERE, "engines", self.p["engine"] + ".json")).read(); txt = re.sub(r'"toga_mach_n1c": [-.\d]+', f'"toga_mach_n1c": {self.tune.get("tmach", .055):.4f}', txt); open(os.path.join(d, "engines", self.p["engine"] + ".json"), "w").write(txt); return c
TUNE = json.load(open(os.path.join(HERE, "tune.json"))) if os.path.exists(os.path.join(HERE, "tune.json")) else {}
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")] or list(SPEC)
    for t in a:
        k = Type(t)
        if "cd0" not in k.tune or "--fit" in sys.argv: cd = k.fit_range(); TUNE.setdefault(t, {})["cd0"] = cd; json.dump(TUNE, open(os.path.join(HERE, "tune.json"), "w"), indent=1); k = Type(t)
        r = k.range(k.p["mtow"], k.p["mzfw"] if False else k.p["oew"] + k.p["pr"][0][1]); full = k.p["oew"] + (k.p["wing_l"] + k.p["centre_l"] + k.p["trim_l"]) * KGL; r2 = k.range(min(full, k.p["mtow"]), k.p["oew"]); b = k.best(.8 * k.p["mtow"], k.p["cruise"]); c = k.write(); m = k.m
        print(f"{t}: S wet/ref {m.CD0[0] / .0026:.2f} CD0 {m.CD0[0]:.5f} KIND {m.KIND[0]:.4f} L/D {b[1]:.1f} at FL{b[2]}, range {r:.0f} ({k.p['pr'][0][0]}), ferry {r2:.0f} ({k.p['pr'][1][0]}); CLmax {m.CLMAX}; neutral point {m.XNP[0]:.3f}; CnB {m.CN_B}, Cmq {m.CM_Q}; tail {m.AREAS}; inertia {m.IXX / 1e6:.1f} {m.IYY / 1e6:.1f} {m.IZZ / 1e6:.1f}; legs {k.legs}; tail touches at {k.strike:.1f} deg ({k.p['tail_angle'][0]})")
