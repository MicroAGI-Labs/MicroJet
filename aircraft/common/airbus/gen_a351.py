#!/usr/bin/env python3
"""Flight model files of the A350-1000 (a350-1000/fdm/): the A350-900 with what differs. P published (AC = Airbus "Aircraft Characteristics" A350, July 2026), D derived, E estimate.
Drag from the published payload-range point, stall from the published approach speed, legs from the published standing heights at four loads, everything else from the lattice (vlm_a351.py).
usage: gen_a351.py [--fit]"""
import copy, json, os, re, sys
import numpy as np
import gen_fdm as F
from gen_fdm import Type, module, der, D35, CASE, r3, HERE, AC, A35, KT, G
T = "a350-1000"; DW, DT = 3.81, 6.985
P = dict(name="Airbus A350-1041", title="A350-1000 / Trent XWB-97, WV002 (MTOW 316 t)", engine="trent-xwb-97", oew=155700, mtow=316000, mlw=236000, mzfw=223000,   # P; empty weight D: 223 t less 67.3 t payload, and again from the full-tank corner of the payload-range chart
         wing_l=59900, centre_l=98890, trim_l=0, vapp=(147, 236000), pax=369, mmo=.89, vmo=340, vd=375, md=.96, cruise=.85, ceiling=41450, fac=(1.13, 1.23), att=3.0,          # P: 158 790 l in all; wing tanks as on the A350-900 (E)
         vfe=[340, 260, 231, 219, 206, 192], vmc=(133, 126, 123), cg=(.310, .290), tail_angle=(9.0, 10.6), pr=[(5592, 67260), (9460, 0)])           # VFE, VMCL and the 221 kt of the flaps: two public study cards that agree (second-hand); VMCA, VMCG: E; VMCG checked with type-vspeeds; tail: contact at 9.0 deg in the AAIB report on G-XWBC, limit mark 8.6, warning 9; ferry range of the chart (9663 nm with 0.803 kg/l) at 0.785 kg/l
TURN = [[20, 98.2, 125.2, 99.2, 107.9], [30, 67.4, 91.8, 69.2, 77.1], [40, 52.6, 74.3, 55.0, 62.0], [50, 44.3, 63.2, 47.3, 53.3], [60, 39.5, 55.4, 42.8, 47.9], [70, 36.7, 50.0, 40.3, 44.5]]                                          # P: AC 4-2-0
class S:                                                                                                                # what gen_fdm.Type asks of a shape
    S, b, length, engines = 464.3, 64.75, 73.79, [(0, -10.5, -2.8), (0, 10.5, -2.8)]
class A351(Type):
    def __init__(self, t=T, tune=None):
        self.t, self.p, self.s, self.D, self.m, self.ne = t, P, S, der(t), module(), 2; self.deck = json.load(open(os.path.join(HERE, "engines", P["engine"] + ".json"))); self.tune = dict(F.TUNE.get(t, {}), **(tune or {})); self.mass(); self.aero()
    def mass(self):
        m, p = self.m, self.p; m.S, m.LEMAC = S.S, 32.114; m.XREF = m.LEMAC + .25 * m.MAC; m.OEW = float(p["oew"]); m.OEW_CG = (round(m.LEMAC + p["cg"][0] * m.MAC, 3), 0.0, -.75); m.NAME, m.TITLE = p["name"], p["title"]              # LEMAC: fitted to 27 published gear loads (AC 7-3-0), rms 0.005 % of the weight
        m.IXX, m.IYY = 10.9e6, round(p["oew"] * (.36 * S.length / 2) ** 2, -5); m.IZZ, m.IXZ = round(.955 * (m.IXX + m.IYY), -5), 1.2e6; w, c = p["wing_l"] * .785 / 2, p["centre_l"] * .785; sh = lambda q, d: (round(q[0] + d, 3),) + tuple(q[1:])
        m.TANKS = [(n, sh(q, DW), round(c if n == "centre" else w, 1)) for n, q, _ in m.TANKS]; d = {"payload-fwd": 1.8, "payload-aft": 4.75, "lost-tail": DT}; m.PAYLOAD = [(n, sh(q, d.get(n, DW))) for n, q in m.PAYLOAD]; m.ENGINES = [sh(e, DW) for e in m.ENGINES]; m.AREAS = (82.0, round(31.5 + DT - (32.114 - 28.475), 1), 51.0, round(30.0 + DT - (32.114 - 28.475), 1))
    def aero(self):
        p, m, D, U = self.p, self.m, self.D, self.tune; q, q5 = D["clean M0.2"], D35["clean M0.2"]; ra = lambda k, c=0: D[CASE[c]][k] / D35[CASE[c]][k]; df = lambda k, c=0: D[CASE[c]][k] - D35[CASE[c]][k]; kS = S.S / 443
        mr = {float(n.split("M")[1]): D[n]["CLa"] / D35[n]["CLa"] for n in D if n.startswith("clean")}; ms = sorted(mr); hl = (ra("CLa"), ra("CLa", 3), ra("CLa", 5)); kc = [hl[0], hl[0], .5 * (hl[0] + hl[1]), hl[1], .5 * (hl[1] + hl[2]), hl[2]]
        m.M_SLOPE = r3([a * float(np.interp(M, ms, [mr[x] for x in ms])) for a, M in zip(m.M_SLOPE, m.MACHS)], 5); m.SLOPE = r3([a * b for a, b in zip(m.SLOPE, kc)], 5); m.CLA_RAD = round(m.CLA_RAD * hl[0], 3); a0 = list(m.CL0); m.CL0 = [round(-m.M_A0[0] * m.SLOPE[0], 4)] + r3([a * b for a, b in zip(a0[1:], kc[1:])])
        v, w = p["vapp"]; vs = v * KT / p["fac"][1]; cl = 2 * w * G / (1.225 * S.S * vs * vs); f = (cl + .05) / m.CLMAX[5]; to = U.get("clto", 1.0); self.cl_full = cl; m.CLMAX = r3([m.CLMAX[0] * f] + [a * f * (to if i < 2 else 1 + .6 * (to - 1)) for i, a in enumerate(m.CLMAX[1:5])] + [cl + .05], 3); m.M_CLMAX = r3([a * (1 + (f - 1) * (1 - .5 * min(1, M / .8))) for a, M in zip(m.M_CLMAX, m.MACHS)], 3); m.M_CLMAX[0] = m.CLMAX[0]
        # approach attitude (Airbus visual aids data, as for the other types): moves the lift at zero angle of the flap settings
        want = p["att"]; d = cl / p["fac"][1] ** 2 * (v / (v + 5)) ** 2 - (want + 3 - .4) * m.SLOPE[5] - m.CL0[5]; prop = [0] + [(x - m.CL0[0]) / (m.CL0[5] - m.CL0[0]) for x in m.CL0[1:]]; self.dcl0 = d; m.CL0 = r3([a + d * q_ for a, q_ in zip(m.CL0, prop)], 4)
        c = "clean M0.5"; ki = lambda e: e[c]["CD"] / e[c]["CL"] ** 2; ke = .5 * kS + .5 * ki(D) / ki(D35); m.KIND = r3([a * ke for a in m.KIND], 5); hd = U.get("cdhl", 1.0); base = m.CD0[0]; m.CD0 = [U.get("cd0", .0140)] + r3([U.get("cdf", U.get("cd0", .0140)) + hd * (a - base) for a in m.CD0[1:]], 5); m.CD_GEAR = round(8.2 * 1.4 ** .8 / S.S, 4)
        xn = lambda e: .25 - e["Cma"] / e["CLa"]; self.dx = dx = xn(q) - xn(q5) + U.get("xnp", 0.0); m.XNP = r3([x + dx for x in m.XNP], 4); m.CM0 = r3([a + dx * z for a, z in zip(m.CM0, (.5, .6, .9, 1.0, 1.1, 1.3))])
        m.CL_STAB, m.CL_ELEV, m.CM_STAB, m.CM_ELEV = (round(a * ra(b), 4) for a, b in ((m.CL_STAB, "CL_stab"), (m.CL_ELEV, "CL_elev"), (m.CM_STAB, "Cm_stab"), (m.CM_ELEV, "Cm_elev"))); m.CL_Q, m.CL_AD = round(m.CL_Q * ra("CLq"), 2), round(m.CL_AD * ra("CLq"), 2); m.CM_Q, m.CM_AD = round(m.CM_Q * ra("Cmq"), 2), round(m.CM_AD * ra("Cmq"), 2)
        m.CM_POST = (m.CM_POST[0], r3([a * (.45 + .55 * m.CM_STAB / 2.17) for a in m.CM_POST[1]], 3)); m.CY_B, m.CY_R, m.CY_RUD = (round(a * ra(b), 4) for a, b in ((m.CY_B, "CYb"), (m.CY_R, "CYr"), (m.CY_RUD, "CY_rud"))); m.CL_B = (round(m.CL_B[0] * ra("Clb"), 4), round(m.CL_B[1] * ra("Clb", 5), 4), round(m.CL_B[2] * ra("Clb", 3), 4))
        m.CL_P = (round(m.CL_P[0] * ra("Clp"), 4), m.CL_P[1]); m.CL_R = tuple(round(a * ra("Clr", i), 4) for a, i in zip(m.CL_R, (0, 0, 5, 5))); m.CN_P = (round(m.CN_P[0] + df("Cnp"), 4), m.CN_P[1], round(m.CN_P[2] + .5 * (df("Cnp", 3) + df("Cnp", 5)), 4), m.CN_P[3]); m.CN_R, m.CN_RUD = round(m.CN_R * ra("Cnr"), 4), round(m.CN_RUD * ra("Cn_rud"), 4); m.CN_B = round(m.CN_B + df("Cnb"), 4); m.CL_RUD = round(m.CL_RUD * ra("CY_rud"), 4)
        m.CL_AIL_IN, m.CL_AIL_OUT = round(m.CL_AIL_IN * ra("Cl_ail_0"), 6), round(m.CL_AIL_OUT * ra("Cl_ail_1"), 6); m.GROUND = os.path.join(HERE, "ground", T + ".json")
    def fit_range(self):
        (nm, pay), (nf, _) = self.p["pr"]; zfw = self.p["oew"] + pay; full = self.p["oew"] + (self.p["wing_l"] + self.p["centre_l"]) * .785
        def f(cd): self.tune = dict(self.tune, cd0=cd); self.m = module(); self.mass(); self.aero(); return .9685 * self.range(self.p["mtow"], zfw) / nm - 1 + .985 * self.range(full, self.p["oew"]) / nf - 1          # .9685 and .985: what the A350-900 flies in the simulator (physics_report.py) against the same estimate
        lo, hi = .009, .022
        for _ in range(24): m = .5 * (lo + hi); lo, hi = (m, hi) if f(m) > 0 else (lo, m)
        f(round(.5 * (lo + hi), 5)); return self.tune["cd0"]
    def config(self):
        p, m = self.p, self.m; A = json.load(open(os.path.join(A35, "fdm.json"))); c = copy.deepcopy(A); k = p["mtow"] / 283000
        c.update(type="A350-1041", model=f"fdm/{T}.xml", engine=f"fdm/engines/{p['engine']}.json", pax=p["pax"]); c["aero"] = m.aero_block(m.derived()); c["damage_aero"] = json.load(open(os.path.join(HERE, "damage", T + ".json")))
        d = c["damage"]; d.update(tail_cl_stab=m.CL_STAB, tail_cl_elev=m.CL_ELEV); d["wing"].update(structure_kg=16600, engine_kg=10000, engine_x=round(26.0 + DW, 2)); d["fuselage"] = dict(x_tail=61.5 + DT, x0=3, x1=66, aft=[44, 48.5, 53, 57.5, 62.5], forward=[23.8, 19, 14, 9])
        c["mass"] = dict(oew_kg=p["oew"], oew_cg=p["cg"][0], zfw_cg=p["cg"][1], max_payload_kg=p["mzfw"] - p["oew"], payload_x=[19.4, 49.95], mtow_kg=p["mtow"], mlw_kg=p["mlw"], mzfw_kg=p["mzfw"])
        c["limits"].update(vfe_kt=p["vfe"], pitch_warn_deg=9.0, tailstrike_deg=8.6, ceiling_ft=p["ceiling"], egt_max=self.deck["limits"]["egt_to"])
        c["surfaces"]["lever1_alt"] = dict(c["surfaces"]["lever1_alt"], max_kt=221); c["surfaces"]["sideslip_cy"] = round(m.CY_B + m.CY_RUD * m.CN_B / m.CN_RUD, 3); c["surfaces"]["vortex_points"] = dict(sweep_deg=31.9, stab=[60.8 + DT, 5.0, 1.2], fin=[59.0 + DT, 6.0]); v = c["speeds"]; v["v2"] = 1.17   # the long tail allows only 8.6 degrees with the legs compressed: higher speeds than the 1.13 of the regulations, so that it lifts off before the tail touches (fits the take-off distances of AC 3-3-0)
        v.update(vmca_kt=p["vmc"][0], vmcg_kt=p["vmc"][1], vmcl_kt=p["vmc"][2]); v["v1_ratio"] = self.tune.get("v1") or [[round(a[0] * k, 1)] + a[1:] for a in A["speeds"]["v1_ratio"]]; v["green_dot_cl"] = round(self.tune.get("gd", .604 * (self.tune.get("cdf", m.CD0[0]) / m.KIND[0] / (.0138 / .0440)) ** .5), 4)
        # legs. AC 2-3-0: height of the fuselage datum (door sill + 0.13 m; the datum lies 0.23 m under the middle of the section, as on the A350-900) at 322.9 and 160 t with forward and aft centre of gravity: nose 5.18, 5.22, 5.26, 5.51 m under 265, 185, 153, 65 kN; main 5.32, 5.31, 5.44, 5.43 m under 1451, 1491, 708, 752 kN. Gas springs and extended lengths fitted to them, within 3 cm
        g, g0 = c["gear"], A["gear"]; km = 1490.0 / 1288; kn = 1.1; g["nose"].update(axle_extended=[4.63, 0, -5.578], gas_c=20900, breakout=30000, damp_linear=round(40000 * kn), damp_compress=round(60000 * kn), damp_rebound=round(220000 * kn), ultimate_load=1850000, slip_stiffness=self.tune.get("ns", 8.0))
        g["main"].update(axle_extended=[37.114, 5.367, -5.482], gas_c=77400, breakout=round(180000 * km), damp_linear=round(170000 * km), damp_compress=round(130000 * km), damp_rebound=round(420000 * km), unsprung=5900, ultimate_load=6000000, tyre_radius=.635, twin_spacing=1.400, bogie_axle=1.4355, axles=3, bogie_trim_deg=-9, tyre_k=2100000, slip_stiffness=self.tune.get("ms", 5.0), wheel_inertia=27, tyre_burst=7.2e5, aft_braked=True)      # wheels: AC 7-2-0; bogie angle E, front wheels lowest (P: only so do the lever arms of the visual aids data fit)
        g["brakes"].update(max_torque=round(65000 * km * 4 / 6 * .635 / .70 * self.tune.get("brake", 1.0), -2), heat_mass=70, antiskid_slip=self.tune.get("slip", .0242)); g["steering"].update(tiller_deg=75)
        sh = dict(tail=DT, **{"tail-fwd": DT, "tail-aft": DT, "tailcone": DT, "pod-left": DW, "pod-right": DW, "tip-left": DW, "tip-right": DW, "belly-mid": DW, "belly-aft": 5.5, "crown-aft": 5.5, "fin": DT})
        for q in g["contacts"]: q["pos"][0] = round(q["pos"][0] + sh.get(q["name"], 0), 2)
        # tail contact points on the keel of the 3D model, at the published angle
        self.strike = min(np.degrees(np.arctan2(q["pos"][2] + 5.55, q["pos"][0] - 37.114)) for q in g["contacts"] if q["kind"] == "tail"); c["wing_flex"].update(ref_mass_kg=278000); w = p["wing_l"] * .785 / 2; c["fuel"].update(wing_kg=round(w, 1), centre_kg=round(p["centre_l"] * .785, 1)); c["systems"].update(cabin_volume_m3=round(830 * 59.8 / 52.8)); return c
    def published(self):
        ch = json.load(open(os.path.join(HERE, "charts.json")))[T]
        def q(k):
            alt = {}
            for c in ch[k]: alt.setdefault(c["alt_ft"], []).extend(zip(c["w"], c["len_m"]))
            out = []
            for a, l in sorted(alt.items()): l.sort(); n = max(1, len(l) // 14); l = l[::n] + ([l[-1]] if (len(l) - 1) % n else []); out.append(dict(alt_ft=a, w=[x for x, _ in l], len_m=[y for _, y in l]))
            return out
        p = self.p; return dict(type=T, title=p["title"], turn=TURN, turn_points=[[32.3, 45.1], [9.35, 73.0]], vapp_kt=p["vapp"][0], vapp_kg=p["vapp"][1], payload_range=[list(x) for x in p["pr"]], cruise_mach=p["cruise"], tail_angle_deg=list(p["tail_angle"]), fdl_m=[5.23, 5.42], thrust_n=self.deck["static_toga_n"], n_engines=2, tofl=q("tofl"), tofl15=q("tofl15"), lfl=q("lfl"))
    def write(self):
        d = os.path.join(AC, T, "fdm"); os.makedirs(d + "/engines", exist_ok=True); open(f"{d}/{T}.xml", "w").write(self.m.xml().replace("tools/gen_model.py", "common/airbus/gen_a351.py")); c = self.config(); open(d + "/fdm.json", "w").write("{\n" + ",\n".join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in c.items()) + "\n}\n"); json.dump(self.published(), open(d + "/published.json", "w"))
        t = open(os.path.join(HERE, "engines", P["engine"] + ".json")).read(); t = re.sub(r'"toga_mach_n1c": [-.\d]+', f'"toga_mach_n1c": {self.tune.get("tmach", .055):.4f}', t); open(f"{d}/engines/{P['engine']}.json", "w").write(t); return c
if __name__ == "__main__":
    k = A351()
    if "cd0" not in k.tune or "--fit" in sys.argv: cd = k.fit_range(); F.TUNE.setdefault(T, {})["cd0"] = cd; json.dump(F.TUNE, open(os.path.join(HERE, "tune.json"), "w"), indent=1); k = A351()
    full = P["oew"] + (P["wing_l"] + P["centre_l"]) * .785; r, r2, b = k.range(P["mtow"], P["oew"] + P["pr"][0][1]), k.range(full, P["oew"]), k.best(.8 * P["mtow"], .85); c = k.write(); m = k.m
    print(f"CD0 {m.CD0} KIND {m.KIND} L/D {b[1]:.1f} at FL{b[2]}, range {r:.0f} (5592), ferry {r2:.0f} (9460); CLmax {m.CLMAX} CL0 {m.CL0} shift {k.dcl0:.3f}; neutral point {m.XNP[0]:.3f} ({k.dx:+.3f}); CnB {m.CN_B} Cmq {m.CM_Q} CmStab {m.CM_STAB}; inertia {m.IXX / 1e6:.1f} {m.IYY / 1e6:.1f} {m.IZZ / 1e6:.1f}; tail touches at {k.strike:.1f} deg")
