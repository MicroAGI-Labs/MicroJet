#!/usr/bin/env python3
"""Flight model files of the Boeing types. The machinery is that of ../airbus/gen_fdm.py (weights, legs, drag fitted to payload and range, file writers); different here:
  * yardstick of the stability and control derivatives is the 747 of NASA CR-2144 and of Boeing's own data book D6-30643 (NASA CR-114494), the only transport of the family with published values:
    derivative = NASA's value for the 747-100 x lattice(type) / lattice(747-100). The lattice alone puts the neutral point .10 chords too far aft and gives 1.6 times the pitch damping
  * highest lift from published reference speeds, lift at level fuselage from published attitudes, pitching moment from published stabiliser settings (specs.py)
  * flap lever with up to nine notches, cable controls or C*U, own systems and fuel system.
usage: gen_fdm.py [types] [--fit]"""
import copy, importlib.util, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); AIR = os.path.normpath(os.path.join(HERE, "../airbus"))
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
ga = load("air_fdm", os.path.join(AIR, "gen_fdm.py")); bo = load("bo_shape", os.path.join(HERE, "shape.py")); sp = load("bo_specs", os.path.join(HERE, "specs.py")); SPEC, KGL = sp.SPEC, sp.KGL
der = lambda t: json.load(open(os.path.join(HERE, "derivs", t + ".json"))); TUNE = json.load(open(os.path.join(HERE, "tune.json"))) if os.path.exists(os.path.join(HERE, "tune.json")) else {}
ga.HERE, ga.SPEC, ga.Shape, ga.der, ga.TUNE = HERE, SPEC, bo.Shape, der, TUNE; r3, G, KT = ga.r3, ga.G, ga.KT; A35 = ga.A35; D47 = der("b747-100"); CL, FU = "clean M0.2", "conf full"
# the 747 at 25 % chord: CR-2144 tables IX-1 and IX-2, charts pp. 220-226; CR-114494 pp. 115-133 (stabiliser -.0525 per degree, elevators -.0255, damping -23)
# yaw damping: D6-30643 p.6.0-10, -.21 with the flaps up to 10, -.33 with landing flaps; p.6.0-8: moment of the sideslip rate -.026, twice that at M .8
N47 = dict(np=.500, CL_stab=.86, Cm_stab=3.00, CL_elev=.356, Cm_elev=1.40, CLq=5.5, Cmq=-22.0, CLad=1.2, Cmad=-3.3, CYb=-.97, CYr=.60, CY_rud=.195, Cnb=.165, Cnr=-.20, Cnbd=-.024, Cn_rud=.1215)      # rudder: D6-30643 p.6.0-17 to 6.0-19, .0495 at 25 degrees
# turning circles from Boeing's airport manuals in metres (nose gear, wing tip, nose, tailplane tip): section 4.2 "no slip angle" for 30 degrees and the largest angle; section 4.3, the smallest circle in use, with the slip of the tyres
TURN = {"b737-800": ([[30, 31.3, 44.4, 33.4, 39.5], [50, 20.6, 30.7, 23.6, 28.3], [78, 16.2, 21.1, 19.9, 22.4]], [16.6, 23.0, 20.1, 22.8]), "b757-200": ([[30, 37.0, 50.9, 39.9, 45.3], [45, 26.3, 37.6, 30.3, 34.3], [65, 20.6, 28.0, 25.6, 27.6]], [21.6, 30.0, 26.4, 28.9]),
        "b767-300er": ([[30, 46.0, 63.8, 48.0, 55.4], [45, 32.7, 47.4, 35.6, 41.5], [65, 25.6, 35.5, 29.3, 33.1]], [26.5, 37.4, 30.1, 34.3]), "b777-300er": ([[30, 62.1, 86.4, 64.7, 73.6], [50, 41.0, 59.3, 45.1, 51.6], [70, 33.7, 45.2, 38.0, 42.8]], [35.2, 48.8, 40.0, 44.8]),
        "b787-9": ([[30, 52.4, 75.9, 54.9, 63.4], [50, 34.4, 53.3, 38.1, 44.8], [70, 28.3, 41.5, 32.9, 37.2]], [29.3, 43.9, 33.5, 38.7])}

class Type(ga.Type):
    re_k = 1.0                                                                                       # friction at the present height against that at RE_REF
    PODS = {"jt8d": 2100, "cfm56-7b": 3600, "cf6-80c2b1f": 6900, "cf6-80c2b6f": 6900, "rb211-535e4": 5700, "ge90-115b": 12500, "genx-1b": 8800}
    FLEX = {"b73": (2.2, 9.0, 26), "b72": (1.6, 9.5, 27), "b75": (2.3, 7.6, 21), "b76": (2.4, 7.4, 20), "b77": (3.0, 5.8, 15), "b78": (3.8, 5.2, 14), "b74": (3.2, 5.6, 14)}
    # ------------------------------------------------------------------------------------------------ weights
    def mass(self):
        p, s = self.p, self.s; F = -s.ground(np.array([5.3, s.fus[-1, 0] - 11.5])); p.setdefault("fdl", (float(F[0]), float(F[1]))); super().mass(); m = self.m; m.EYE = tuple(p["eye"]); big = s.length > 60
        if "zref" in p: m.ZREF = p["zref"]
        # wing tanks start where the part of the centre tank that lies in the wing roots ends
        yy, V, X = self.span_fuel; V = V / V[-1]; w, c = p["wing_l"] / 2, p.get("centre_wing_l", 0); a = c / (c + w); y = np.interp(np.linspace(a, 1, 60), V, yy); self.main_yx = float(y.mean()), float(np.interp(y, yy, X).mean()); self.wing_at = lambda f0, f1: (lambda q: (float(np.interp(q, yy, X).mean()), float(q.mean())))(np.interp(np.linspace(a + (1 - a) * f0, a + (1 - a) * f1, 40), V, yy))
        T = list(m.TANKS); z = round(float(s.zm(self.main_yx[0])), 2); kg = round(w * KGL, 1); T[0] = ("left wing", (round(self.main_yx[1], 2), -round(self.main_yx[0], 2), z), kg); T[1] = ("right wing", (round(self.main_yx[1], 2), round(self.main_yx[0], 2), z), kg); x, _, zc = T[2][1]; T[2] = ("centre", (x, 0.0, round(float(s.keel(x)) + .9, 2)), T[2][2]); m.TANKS = T
        e = np.array(s.engines); xe = e[:, 0] + .45 * s.nacelle[0]
        if s.duct: xe[1] = s.duct["exhaust"][0] - 1.6                                                            # middle engine of the 727: in the tail, behind its duct
        m.ENGINES = [(round(float(a), 2), round(float(b), 2), round(float(c), 2)) for a, b, c in zip(xe, e[:, 1], e[:, 2])]; P = [q for q in m.PAYLOAD if not q[0].startswith("lost-eng")]; m.PAYLOAD = P[:2] + [(f"lost-eng-{i + 1}", q) for i, q in enumerate(m.ENGINES)] + P[2:]
    # ------------------------------------------------------------------------------------------------ aerodynamics
    def aero(self):
        p, s, m, D, T = dict(self.p), self.s, self.m, self.D, self.tune
        if "cl_area" in p:                                                                                           # lift coefficients of the specification refer to this area, the model to that of the shape
            k = p["cl_area"] / s.S
            for q in ("clmax", "clmax_ref", "cl0", "slope", "cd_add"): p.update({q: type(p[q])(a * k for a in p[q])} if q in p else {})
            p["trim"] = [(a * k, b, c * k) for a, b, c in p["trim"]]
        self.cl_ref = p.get("clmax_ref"); q, n4 = D[CL], D47[CL]; fix = dict(p.get("deriv", {})); r = lambda k, c=CL: float(D[c][k] / D47[c][k]); val = lambda k: fix.get(k, N47[k] * r(k)); d5 = ga.D35; dM = p["mmo"] - .89; self.dM = dM
        sh = lambda y: [float(np.interp(M - dM * max(0, min(1, (M - .5) / .3)), m.MACHS, y)) for M in m.MACHS]                # curves against Mach number: those of the A350, shifted to this wing's limit
        # lift
        sl = p["slope"]; k0 = sl[0] / m.M_SLOPE[0]; m.M_SLOPE = r3([a * k0 for a in sh(m.M_SLOPE)], 5); m.SLOPE = r3([sl[0]] + [sl[1]] * 5, 5); a0 = p["cl0"][0] / sl[0]; m.M_A0 = r3([a - m.M_A0[0] - a0 for a in m.M_A0], 3); m.CL0 = r3(p["cl0"], 4); m.CLMAX = r3(p["clmax"], 3); m.CLA_RAD = round(sl[1] * 57.3 * .985, 3); self.cl_full = p["clmax"][5] - .05
        c1 = p["clmax"][0] / 1.42; hi = p.get("clmax_high", 1.0) * T.get("buffet", 1.0); m.M_CLMAX = r3([a * (c1 + (hi - c1) * max(0, min(1, (M - .3) / .45))) for a, M in zip(sh(m.M_CLMAX), m.MACHS)], 3); m.M_CLMAX[0] = m.CLMAX[0]; m.ROUND = list(p.get("round", m.ROUND))
        # drag
        AR, AR5 = s.b ** 2 / s.S, 64.75 ** 2 / 443; c = "clean M0.5"; ki = lambda d: d[c]["CD"] / d[c]["CL"] ** 2; ke = .5 * (AR5 / AR) + .5 * ki(D) / ki(d5); m.KIND = r3([a * ke * p.get("induced", 1.0) for a in m.KIND], 5); cd = T.get("cd0", .0180); hd = T.get("cdhl", 1.0); f5 = (0, 8, 17, 26, 33, 45); b5 = [a - m.CD0[0] for a in m.CD0[1:]]; b5.append(b5[-1] * 1.45)
        m.CD0 = [cd] + r3([T.get("cdf", cd) + hd * float(np.interp(a, f5, b5)) + e for a, e in zip(p["flap"][1:], p.get("cd_add", [0] * 5))], 5); m.DM = [m.DM[0]] + r3([x + dM + T.get("mdd", 0.0) for x in m.DM[1:-1]]) + [1.0]
        m.RE_SLOPE, m.CD_RUD, m.GE_GAIN = T.get("re", 0.0), p.get("cd_rud", m.CD_RUD), p.get("ge_gain", 1.0)
        g = s.gear_geo; ty = sum((1 if k == "nose" else 2) * 2 * len(v["axles"]) * v["d"] * v["w"] for k, v in g.items()); m.CD_GEAR = round(8.2 * ty / 6.7 / s.S * T.get("gear", 1.0), 4)                          # with the area of the tyres; 6.7 m2 and 8.2 m2: A330
        # pitch
        xn = lambda d: .25 - d["Cma"] / d["CLa"]; x0 = fix.get("np", N47["np"] + .5 * (xn(q) - xn(n4)));                       # half: the rigid lattice overestimates what lies far out on a swept wing that bends
        self.np = x0; m.XNP = r3([a - m.XNP[0] + x0 for a in m.XNP], 4); m.XNP_M = r3([0.0, .5] + [x + dM for x in m.XNP_M[2:]]); m.DXNP = [0.0] * 6
        m.CL_STAB, m.CM_STAB, m.CL_ELEV, m.CM_ELEV = (round(val(k), 4) for k in ("CL_stab", "Cm_stab", "CL_elev", "Cm_elev")); m.CL_Q = round(N47["CLq"] * r("CLq"), 2); m.CM_Q = round(val("Cmq"), 2); m.CL_AD = round(N47["CLad"] * r("CLq"), 2); m.CM_AD = round(N47["Cmad"] * r("Cmq"), 2)
        cg = p["cg"][1]; m.CM0 = r3([cl * (x0 - cg) - m.CM_STAB * np.radians(st) - mt for cl, st, mt in p["trim"]], 4); vol = m.CM_STAB / 2.17; m.CM_POST = (m.CM_POST[0], r3([a * (.45 + .55 * vol) for a in m.CM_POST[1]], 3))
        if "cm_post" in p: m.CM_POST = tuple(p["cm_post"])
        m.CM_BREAK = tuple(p.get("cm_break", m.CM_BREAK))
        # sideways: flaps-out parts (roll with sideslip, roll with yaw rate, yaw with roll rate) are NASA's lines against lift
        m.CY_B = round(fix.get("CYb", N47["CYb"] * r("CYb") ** .8), 4); m.CY_R = round(val("CYr"), 4); m.CY_RUD = round(val("CY_rud"), 4); b = r("Clb"); f = r("Clb", FU); k = fix.get("Clb", 1.0); m.CL_B = (round(.175 * b * k, 4), round(.1185 * f * k, 4), round(.0923 * f * k, 4)); m.CL_P = (round(fix.get("Clp", .45 * r("Clp") ** .8), 4), -.08); m.CL_R = tuple(round(a * r("Clr", c), 4) for a, c in zip(m.CL_R, (CL, CL, FU, FU)))
        dc = lambda c: q["Cnp"] - n4["Cnp"] if c == CL else D[FU]["Cnp"] - D47[FU]["Cnp"]; m.CN_P = (round(m.CN_P[0] + .7 * dc(CL), 4), m.CN_P[1], round(m.CN_P[2] + .7 * dc(FU), 4), m.CN_P[3]); m.CN_R = round(val("Cnr"), 4); self.cn_bd = round(N47["Cnbd"] * r("Cnr"), 4); self.cnr_conf = p.get("cnr_conf", [1, 1, 1.05, 1.30, 1.45, 1.50]); m.CN_RUD = round(val("Cn_rud"), 4); m.CN_B = round(fix.get("Cnb", N47["Cnb"] * r("Cnb")), 4); m.CL_RUD = round(.010 * abs(q["CY_rud"] / n4["CY_rud"]), 4)
        n = len(s.w["ail"]); ai = [abs(q[f"Cl_ail_{i}"]) for i in range(n)]; a5 = .145; ka = .00196 * p.get("ail_eff", .92) / a5; m.CL_AIL_IN = round(ka * ai[0], 6); m.CL_AIL_OUT = round(ka * sum(ai[1:]), 6)          # one aileron only (737, 757): it is never locked, so it counts as the inner one; its loss at high speed is that of an outer aileron
        if n == 1: m.AIL_IN_EFF = [1, .96, .70, .42, .28]
        S = np.array(s.w["spoilers"]); ym = S.mean(1); wd = np.array([(b_ - a_) * float(s.chord(.5 * (a_ + b_))) ** .5 for a_, b_ in S]); wd *= len(wd) / wd.sum(); span = (S[:, 1] - S[:, 0]).sum() / (s.b / 2); self.sp_y, self.sp_w = ym, wd; k = float(np.clip(span / .42, .7, 1.2)); m.CL_SP = r3([a * k for a in m.CL_SP], 3); m.SP_Y, m.SP_W = r3(ym, 2), r3(wd, 3); m.CD_SP = r3([a * k for a, k in zip(m.CD_SP, p.get("sp_drag", [1] * 6))], 4)       # sp_drag: from published rates of descent with speedbrakes
        m.SP_ARM = float((ym * wd).sum() / wd.sum()); m.CL_ROLL_SP = [round(-c_ / 2 * m.SP_ARM / m.B * .92, 4) for c_ in m.CL_SP]; f = os.path.join(HERE, "ground", self.t + ".json"); m.GE_747 = True; m.SP_HM = round(p["cruise"] - .85, 3); m.GE_CONF = list(p.get("ge_conf", [1] * 6)); m.GROUND = f if os.path.exists(f) else os.path.join(A35, "tools/ground.json"); m.FLEX_WING, m.FLEX_TAIL = -.0045, -.0072                          # tail: stabiliser chart of the 747, 32 % less at M .8 at sea level
    def gear(self, c, A):
        """shorter legs than the A350's where the type has them; brakes for the number of wheels: the torque that uses .37 of the load on the wheels at maximum landing weight (A330: the same), discs as heavy per tonne as there"""
        p = self.p; A = copy.deepcopy(A)
        for k, d in (("main", .455), ("nose", .6)):
            f = p.get("stroke", {}).get(k, d) / d; q = A["gear"][k]; q["stroke"] = round(d * f, 3); q["gas_l"] = round(q["gas_l"] * f, 3); q["gas_c"] *= f; q["damp_linear"] /= f ** .5; q["damp_compress"] /= f; q["damp_rebound"] /= f
        super().gear(c, A); g = c["gear"]; n = 2 * p["main_wheels"] + (2 * p["body_gear"]["axles"] * 2 if "body_gear" in p else 0); g["brakes"].update(max_torque=round(.374 * .93 * p["mlw"] * G / n * p["tyre"] / 2 * self.tune.get("brake", 1.0), -2), heat_mass=round(p.get("brake_kg", 585 * p["mtow"] / 230000 / n)))
        if g["main"].get("axles") == 3: g["main"]["aft_braked"] = True; g["steering"]["aft_axle_steer_deg"] = 8                      # 777: brakes on all twelve wheels; the rear axles steer up to 8 degrees against the nose wheels
        if "body_gear" in p: g["steering"]["body_steer_deg"] = p.get("body_steer", 13); g["nose"]["slip_stiffness"] = 4.0
        for k in g:
            if k in ("nose", "main", "body"): g[k]["wheel_inertia"] = round(35 * (g[k]["tyre_radius"] / .7) ** 4, 1)
    def cd(self, M, CL): return super().cd(M, CL) + self.m.CD0[0] * (self.re_k - 1)
    def specific_range(self, w, M, fl):
        p, T, _, V = ga.isa(fl * 30.48, M); mu = 1.716e-5 * (T / 273.15) ** 1.5 * 383.55 / (T + 110.4); self.re_k = self.m.cd_re(V * self.m.MAC * p / (287.053 * T * mu)); return super().specific_range(w, M, fl)
    # ------------------------------------------------------------------------------------------------ fdm.json
    def config(self):
        p, s, m, t = self.p, self.s, self.m, self.t; L = p["lever"]; q = dict(p); p["vfe"] = [p["vmo"]] + [min([l[4] for l in L if l[1] >= c - .01 and l[1] > 0][:1] or [L[-1][4]]) for c in range(1, 6)]; p["alt1"] = {"conf": 1, "from_clean_below_kt": 0, "max_kt": 999}; p["vapp"] = (0, p["mlw"]); c = super().config(); B = bo_systems(self)
        for q_ in c["gear"]["contacts"]:                                                                            # rear fuselage lower than the keel line of the shape where the published tail strike angle asks for it
            if q_["name"].startswith("tail") and q_["name"] != "tailcone": q_["pos"][2] = round(q_["pos"][2] - p.get("tail_down", 0), 2)
        c["control_laws"] = "boeing"; c["autoflight"] = "boeing"; c.pop("rops", None); d = c["surfaces"]; d.pop("lever1_alt", None); nd = len(L); sp6 = len(p["spoiler_max"])
        d.update(lever_conf=[l[1] for l in L], lever_flap_deg=[l[2] for l in L], lever_slat_deg=[l[3] for l in L], lever_name=[l[0] for l in L], approach_det=p["use"], gear_det=p["gear_at"], lever_equiv=[next((k for k, x in enumerate((1.5, 2.5, 3.5, 4.5)) if l[1] < x), 4) if l[1] > 0 else 0 for l in L], stab=list(p["stab"]), stab_ref=0.0, takeoff_trim=p["trims"], spoiler_max=p["spoiler_max"], spoiler_flight=p["spoiler_flight"], spoiler_roll=p.get("spoiler_roll", p["spoiler_flight"]), spoiler_roll_max=p["roll_max"], spoiler_roll_onset=p["roll_onset"], spoiler_ground=p["spoiler_ground"], speedbrake_max=p["speedbrake"], outboard_lock_kt=p.get("lock_kt", 0), outboard_lock_flaps=p.get("lock_flaps", False))
        d["speedbrake_rate"] = 25 if p["kind"] == "cstar" else 30                                                 # degrees per second in flight. 747: the panels follow the hand lever, 75 deg/s (D6-30643 in NASA CR-114494); 777: lever from ARMED to UP in 1.5 s (GCAA A6-EMW); E for the others
        d["rates"].update(elevator=40, aileron=45, rudder=40, flap=p.get("flap_rate", 2.3), slat=p.get("slat_rate", 3.0), stab=.5); rm = p["rudder"]; d["rudder_limit"] = p.get("rudder_limit", [[0, rm], [135, rm], [160, .75 * rm], [200, .48 * rm], [250, .30 * rm], [300, .21 * rm], [340, .16 * rm]]); d["hydraulics"] = B["circuits"]; d.update({"flap_time": p["flap_time"]} if "flap_time" in p else {}); d.update(p.get("surfaces", {}))
        c["limits"].update(vfe_lever_kt=[l[4] for l in L], altn_max="", direct_max="", roll_rate_dps=p.get("roll_rate", 20)); v = c["speeds"]; vr = p.get("v2_vr", 4); v.update(v2=1.13, vls=1.23, vls_to=1.13, vls_clean=1.28, v2_minus_vr_kt=vr if isinstance(vr, (int, float)) else vr[-1][1], **({} if isinstance(vr, (int, float)) else {"v2_vr_by_weight": vr}), **({"v2_by_weight": p["v2_k"]} if "v2_k" in p else {})); v["boeing"] = dict(man_add_kt=[l[5] for l in L], **({"man_heavy": p["man_heavy"]} if "man_heavy" in p else {}), takeoff=p["takeoff"], landing=p["landing"], ref=p["ref"], landing_default=p["landing_default"], vref=1.23, f=p.get("f_det", 3), **({"cl_ref": r3(self.cl_ref, 3)} if self.cl_ref else {})); v["v1_ratio"] = self.tune.get("v1") or [[round(.5 * p["mtow"] / 1000, 1), .90, .90, .90], [round(p["mtow"] / 1000, 1), .97, .98, .98]]
        c["boeing"] = dict(kind=p["kind"], crew=p["crew"], **p.get("boeing", {})); c["autoflight_data"].update(style=p["fam"] if p["fam"] in ("727", "737", "747", "757", "767", "777") else "777", **p.get("autoflight", {})); c["systems"].update(boeing=B["boeing"], ac_volt=115); c["fuel"].update(B["fuel"]); c["fuel"].update(low_kg=p.get("low_fuel", 1800), max_imbalance_kg=p.get("imbalance", 453))
        for k in ("trim_ground_kg", "trim_ground_from_kg", "cg_target", "cg_aft"): c["fuel"].pop(k, None)
        g = c["gear"]; [g[k].update(p["legs"][k]) for k in p.get("legs", {})]; g["steering"].update(pedal_deg=p.get("pedal", 7)); g["brakes"].update(p.get("brakes", {}))
        if "body" in g: g["brakes"]["braked"] = ["main", "body"]
        # what the speed tape needs to know of the wing: its lift curves (gen_model.cl_curve), clean against Mach number
        a = c["aero"]; q_ = [m.clean_params(M) for M in m.MACHS]; a["lift_curve"] = dict(cl0=r3(m.CL0, 4), slope=r3(m.SLOPE, 5), clmax=r3(m.CLMAX, 3), round=list(m.ROUND), cl0_mach=r3([x[0] for x in q_], 4), slope_mach=r3([x[1] for x in q_], 5), clmax_mach=r3([x[2] for x in q_], 3), round_mach=[x[3] for x in q_])
        if "alpha_warn" in p:                                                                                       # stick shaker from published angles instead of the fixed margin; with the flaps up the difference fades out where the Mach number decides
            d0 = p["alpha_warn"][0] - a["alpha_warn"][0]; a["alpha_warn"] = list(p["alpha_warn"]); a["alpha_warn_mach"] = r3([x + d0 * (1 - m.smooth(M, .5, .8)) for x, M in zip(a["alpha_warn_mach"], m.MACHS)], 2)
        self.p.clear(); self.p.update(q); return c
    def systems(self): return bo_systems(self)["systems"]
    def tanks(self): return {}
    def circuits(self): return {}
    def published(self):
        p, s = self.p, self.s; d = json.load(open(os.path.join(HERE, "data", self.t + ".json"))); f = d["performance"]; ch = charts(self.t, d); mid = lambda a, y: round(float(a(y)), 2); yt, yh = float(s.tte.y[-1]), float(s.hle.y[-1])
        o = dict(type=self.t, title=p["title"], length_m=float(s.fus[-1, 0]), turn=TURN[self.t][0] if self.t in TURN else ch["turn"], **({"turn_min": TURN[self.t][1]} if self.t in TURN and TURN[self.t][1] else {}), turn_points=[[round(yt, 2), mid(s.tte, yt)], [round(yh, 2), mid(s.hte, yh)]], vapp_kt=ch["vref"][0], vapp_kg=ch["vref"][1], payload_range=[list(x) for x in p["pr"]], cruise_mach=p["cruise"], tail_angle_deg=list(p["tail_angle"]), fdl_m=list(p["fdl"]), thrust_n=self.deck["static_toga_n"], n_engines=self.ne, tofl=ch["tofl"], tofl15=ch["tofl15"], lfl=ch["lfl"]); o.update(p.get("published", {})); o.update({"handling": p["handling"]} if "handling" in p else {}); return o
    def xml(self):
        """the flight model file of the shared generator with what the 747 data book has in addition: yaw damping that grows with the flaps, yawing moment of the sideslip rate"""
        m = self.m; m.IXZ = round(.033 * m.IYY, -4); x = m.xml().replace("tools/gen_model.py", "common/boeing/gen_fdm.py"); a = x.index('<function name="aero/moment/n-r">'); b = x.index("</function>", a) + len("</function>"); f = x[a:b]; i = f.index("<tableData>") + 11; j = f.index("</tableData>")
        f = f[:i] + "\n" + "\n".join(f"{c} {k}" for c, k in enumerate(self.cnr_conf)) + "\n" + f[j:]
        bd = f"""
      <function name="aero/moment/n-bd"><product><property>aero/qbar-area</property><property>metrics/bw-ft</property><property>aero/sky/b2v</property><property>aero/betadot-rad_sec</property><value>{self.cn_bd}</value>
        <table><independentVar lookup="row">velocities/mach</independentVar><tableData>
0 1
0.4 1
0.6 1.45
0.8 2.1
0.95 2.0
</tableData></table></product></function>"""
        return x[:a] + f + bd + x[b:]
    def write(self, root=None):
        d = os.path.join(root or ga.AC, self.t, "fdm"); os.makedirs(os.path.join(d, "engines"), exist_ok=True); open(os.path.join(d, self.t + ".xml"), "w").write(self.xml()); c = self.config(); c["family"] = int(self.t[1:4]); c.update({"climb_lag_ft": 1300} if c["family"] == 727 else {})
        if "damage_aero" in c:                                                                        # what the fin contributes: such that body and wing alone stay as the lattice has them (727: the lattice sees only a third of the fin under the tailplane)
            q = c["damage_aero"]["fin_cut"]; whole = der(self.t)[CL]["Cnb"]; own = -q[0][1][2]; k = min(3., max(.7, (self.m.CN_B - whole + own) / own)); c["damage_aero"]["fin_cut"] = [[z, [round(v * k, 4) for v in w]] for z, w in q]; print(self.t, "fin without lattice error x %.2f" % k)
        else: raise SystemExit(f"{self.t}: run gen_lattice.py {self.t} first (ground effect, lost parts, wing bending)")
        c["damage"]["bottles_shared"] = 3 if self.t == "b727-200" else 2
        if self.s.h.get("on") == "fin": c["damage"]["t_tail"] = True
        open(os.path.join(d, "fdm.json"), "w").write("{\n" + ",\n".join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in c.items()) + "\n}\n"); json.dump(self.published(), open(os.path.join(d, "published.json"), "w")); e = self.p["engine"] + ".json"; txt = json.dumps(json.load(open(os.path.join(HERE, "engines", e)))); txt = re.sub(r'"toga_mach_n1c": [-.\d]+', f'"toga_mach_n1c": {self.tune.get("tmach", .0):.4f}', txt); open(os.path.join(d, "engines", e), "w").write(txt); return c
def charts(t, d):
    """field lengths, turning radii and approach speed of data/<type>.json in the form of the type tests; weights in tonnes, lengths in metres"""
    f = d["performance"]; val = lambda *k: next((f[q]["v"] for q in k if q in f and f[q].get("v")), []); rows = []; to = val("takeoff_field_length", "takeoff"); T = lambda w: w / 1000 if w > 1000 else w
    if isinstance(to, dict):                                                                                         # 727: {condition: {flaps: [[kg, m]]}}
        for c, by in [(c, by) for c, by in to.items() if isinstance(by, dict)] + [("ISA+13.9", val("takeoff_field_length_isa_plus_13_9").get("SL", {}))]: rows += [(T(w), l, fl, c.replace("_", " ")) for fl, r in by.items() for w, l in r]
    else: rows = [tuple(r) for r in to]
    def tab(hot):
        o = {}
        for w, l, fl, c in rows:
            k = re.search(r"ISA ?\+ ?([\d.]+)", c); both = "ISA and ISA+15" in c                                    # the hot tables are for 14 to 17 degrees above the standard day; the hotter charts belong to another question
            if t == "b787-9" and not both: continue                                                              # GEnx-1B74/75: the curves for high thrust, the same at ISA and ISA+15
            if not both and (bool(k) != hot or (k and not 13 < float(k[1]) < 17.5)): continue
            h = re.search(r"([\d,]+) ?ft", c); o.setdefault(0 if not h else int(h[1].replace(",", "")), {}).setdefault(w, []).append(l)
        return [dict(alt_ft=a, w=sorted(q), len_m=[min(q[w]) for w in sorted(q)]) for a, q in sorted(o.items())]                # the shortest where two flap settings are given
    l = val("landing_field_length", "landing_distance", "landing"); lf = []; name = SPEC[t]["lever"][SPEC[t]["landing_default"]][0]
    if isinstance(l, dict): lf = sorted([a, b] for a, b in l["dry"]) if "dry" in l else sorted([T(r[0]), r[1]] for r in l.get(name, []))
    else: lf = sorted([r[0], r[1]] for r in l if str(r[2]) == name and "dry" in r[3])
    lf = [dict(alt_ft=0, w=[a for a, _ in lf], len_m=[b for _, b in lf])] if lf else []; tr = d["geometry"].get("turn_radii_m", {}).get("v"); turn = [[r[0], r[tr["columns"].index("nose_gear")], r[tr["columns"].index("wing_tip")], r[tr["columns"].index("nose")], r[tr["columns"].index("tail")]] for r in tr["rows"]] if tr else []
    q = d["geometry"].get("turning_radii_m", {}).get("v")
    if q: turn = [[a] + [q[k][i] for k in ("R3_nose_gear", "R4_wing_tip", "R5_nose", "R6_tail_tip")] for i, a in enumerate(q["nose_steer_deg"])]
    return dict(tofl=tab(False), tofl15=tab(True), lfl=lf, turn=turn, vref=SPEC[t].get("vref", (0, 0)))
from systems import bo_systems
if __name__ == "__main__":
    for t in [x for x in sys.argv[1:] if not x.startswith("--")] or list(SPEC):
        k = Type(t)
        if "cd0" not in k.tune or "--fit" in sys.argv: cd = k.fit_range(); TUNE.setdefault(t, {})["cd0"] = cd; json.dump(TUNE, open(os.path.join(HERE, "tune.json"), "w"), indent=1); k = Type(t)
        r = k.range(k.p["mtow"], k.p["oew"] + k.p["pr"][0][1]); full = k.p["oew"] + (k.p["wing_l"] + k.p["centre_l"] + k.p["trim_l"]) * KGL; r2 = k.range(min(full, k.p["mtow"]), k.p["oew"]); b = k.best(.8 * k.p["mtow"], k.p["cruise"]); k.write(); m = k.m
        print(f"{t}: CD0 {m.CD0} KIND {m.KIND[0]:.4f} gear {m.CD_GEAR} L/D {b[1]:.1f} at FL{b[2]}, range {r:.0f} ({k.p['pr'][0][0]}), ferry {r2:.0f} ({k.p['pr'][1][0]}); np {m.XNP[0]:.3f} CM0 {m.CM0}; Cm stab {m.CM_STAB} elev {m.CM_ELEV} q {m.CM_Q}; CnB {m.CN_B} CYb {m.CY_B} ClB {m.CL_B} Clp {m.CL_P} Cnr {m.CN_R} rud {m.CN_RUD}; ail {m.CL_AIL_IN} {m.CL_AIL_OUT} sp {m.CL_ROLL_SP}; tail {m.AREAS}; inertia {m.IXX / 1e6:.2f} {m.IYY / 1e6:.2f} {m.IZZ / 1e6:.2f}; legs {k.legs}; tail touches at {k.strike:.1f} deg ({k.p['tail_angle'][0]})")
