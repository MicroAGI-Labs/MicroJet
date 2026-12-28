"""The rest of the aircraft package of one type of the A330 / A340 / A380 family:   AC_TYPE=a330-300 python aircraft/common/airbus/package.py      (all types: tools/family_packages.sh)
Reads the exterior (model/exterior.glb, exterior.json) and the flight model (fdm/fdm.json) and writes package.json (name, poses, vehicles round the parked aircraft, stand-in cockpit),
effects.json (wipers) and damage.json (which visible parts go with which failure).  The ground layout is the A350's, moved to the doors, holds and tanks of the type."""
import os, sys, json, struct, re, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.normpath(HERE + "/../.."); sys.path[:0] = [HERE, HERE + "/model", AC + "/a350-900/model/src"]
import ty, spots, specs
T, S, SP, A3, A4, LONG = ty.T, ty.S, ty.SP, ty.A380, ty.A340, ty.LONG; D = f"{AC}/{T}"; F = json.load(open(D + "/fdm/fdm.json")); X = json.load(open(D + "/model/exterior.json")); P0 = json.load(open(AC + "/a350-900/package.json")); G = F["gear"]; NE = len(S.engines)
# pilot's eye (P: 2.4 m behind the nose, .53 m from the centre line; A380 2.92 m, 7.17 m over the ground), moved up to 40 cm (forward and up) so that the edges of the windows come within 5 deg of the angles in figure 4-4-0 of the manuals
EYE = (2.30, .53, 1.05) if not A3 else (2.86, .53, .74); OFF = tuple(round(a - b, 3) for a, b in zip(EYE, (3.04, .53, .89)))      # last: eye of the A350 cockpit
def glb(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
    def verts(node):
        o = []
        for m in ([J["meshes"][node["mesh"]]] if "mesh" in node else []):
            for p in m["primitives"]: a = J["accessors"][p["attributes"]["POSITION"]]; v = J["bufferViews"][a["bufferView"]]; o.append(np.frombuffer(B, np.float32, a["count"] * 3, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3))
        return np.concatenate(o) if o else np.zeros((0, 3))
    return {n["name"]: n for n in J["nodes"] if "name" in n}, verts
NODE, VERTS = glb(D + "/model/exterior.glb"); NAMES = sorted(NODE); r = lambda v, n=3: [round(float(x), n) for x in v]
def pick(*pats): o = [n for n in NAMES if any(re.fullmatch(p, n) for p in pats)]; return o
def need(o, what): assert o, f"{T}: no node for {what}"; return o
# ------------------------------------------------------------------ poses
# standing at 80 % of the take-off weight, as the flight model settles (it is set to the published ground clearances)
BUS = dict(q.split("=", 1) for q in subprocess.run([AC + "/../build/fdm/fdm_test", "--dir=" + D, "--bus", ""], capture_output=True, text=True).stdout.splitlines() if "=" in q); num = lambda k: float(BUS[k])
legs = {k.split("/")[1]: round(float(v), 3) for k, v in BUS.items() if re.fullmatch(r"gear/[a-z-]+/compression-m", k)}; hx = lambda g, l, sag: (G[g]["axle_extended"][0], -G[g]["axle_extended"][2] - legs[l] + G[g]["tyre_radius"] - sag)
(xn, hn), (xm_, hm) = hx("nose", "nose", .035), hx("main", "left", .055); K = (hm - hn) / (xm_ - xn); H0 = hn - K * xn; hgt = lambda x: H0 + K * x; k_b = S.b / 64.75
HW = 2.81 if not A3 else 3.40        # half width at the door sill
d2 = ty.DOORS["2"]; parked = {f"gear/{l}/pos": 1 for l in legs}; parked.update({f"gear/{l}/compression-m": c for l, c in legs.items()}); parked.update({"surf/stab": 2.3, "surf/wing-flex-l": round(-.31 * k_b, 3), "surf/wing-flex-r": round(-.31 * k_b, 3)})
flying = {f"eng/{e + 1}/n1": 85 for e in range(NE)}; flying.update({"surf/stab": -.6, "surf/wing-flex-l": round(2.1 * k_b, 2), "surf/wing-flex-r": round(2.1 * k_b, 2)})
poses = dict(parked=dict(height_m=round(H0, 3), pitch_deg=round(-float(np.degrees(np.arctan(K))), 3), props=parked, door=dict(x=d2[0], y=-round(HW, 2), sill_z=d2[2])), flying=dict(props=flying))
# ------------------------------------------------------------------ vehicles: the A350's places, moved piece by piece with doors, holds, gear and tail
xm = float(G["main"]["axle_extended"][0]); ax = [-60, 0, 6.82, 11.68, 18.86, 33.3, 47.3, 49.99, 52.55, 66.8, 130]; tx = [-60, 0, ty.DOORS["1"][0], ty.CARGO[0], max(d2[0], ty.CARGO[0] + 4.5), xm, ty.CARGO[1], ty.CARGO[2], max(ty.DOORS["4"][0], ty.CARGO[2] + 2.), ty.XE, ty.XE + 63.2]
mx = lambda x: float(np.interp(x, ax, tx)); dw = ty.HALF - 2.98
def my(y): a = abs(y); return float(np.sign(y) * (a + dw if a < 12 else a + dw + (a - 12) * (k_b - 1)))        # near the fuselage: keep the gap; further out: with the span
mp = lambda q: [round(mx(q[0]), 2), round(my(q[1]), 2)]
fx, fy = spots.FUELC; fx = float(fx + (ty.WX if not A3 else 0)); xp = next(s[0] for s in spots.SERV if "EXTERNAL POWER" in s[5]); xw = spots.mp(next(s[0] for s in spots.SERV if s[5] == "WASTE"))
V = []
for v in P0["service"]["vehicles"]:
    v = json.loads(json.dumps(v)); at = v["at"]; v["at"] = mp(at)
    for k in ("out", "in"):
        if k in v: v[k] = [mp(q) for q in v[k]]
    if v["kind"] == "fuel": v["at"] = [round(fx + .2, 2), round(fy + 3.0, 2)]; w = v["at"][1]; v["out"] = [[round(fx - 7, 2), round(w + 1.5, 2)], [round(fx - 12, 2), round(w + 8.5, 2)], [round(mx(15), 2), round(w + 9.5, 2)]]      # the couplings of the right wing
    if v["kind"] == "gpu": v["at"] = [round(xp - 3.7, 2), at[1]]; v["out"] = [[round(xp - 3.7, 2), at[1] + 2.3]]
    if v["kind"] == "lavatory": v["at"] = [round(xw - .3, 2), round(-(2.3 + dw * .5), 2)]
    if v["kind"] == "stairs": v["at"] = [d2[0], -round(HW + .02, 2)]
    if v["kind"] == "belt": v["at"][0] = ty.CARGO[2]
    V.append(v)
people = [dict(p, at=mp(p["at"]), home=mp(p["home"])) for p in P0["service"]["people"]]; tip = S.tip; le_t = float(S.le(S.tip * .97)); xo, yo = S.engines[-1][0], abs(S.engines[-1][1]); xi, yi = S.engines[NE // 2][0], abs(S.engines[NE // 2][1])
cones = [[-1.3, 0]] + [[round(le_t + 2, 2), s * round(S.b / 2 + 1.5, 2)] for s in (1, -1)] + [[round(e[0] - 2.8, 2), round(float(e[1]), 2)] for e in S.engines] + [[round(ty.XE + 1.4, 2), 0]]
def chock(g, y):
    x = G[g]["axle_extended"][0]; h = (G[g].get("axles", 1) - 1) / 2 * G[g].get("bogie_axle", 0) if g != "nose" else 0; d = .62 if g == "nose" else .88; return [[round(x - h - d, 2), y, 0], [round(x + h + d, 2), y, 0]]
ym = G["main"]["axle_extended"][1]; ch = chock("nose", 0) + chock("main", ym) + chock("main", -ym)
if "body" in G: yb = G["body"]["axle_extended"][1]; ch += chock("body", yb) + chock("body", -yb)
service = dict(cargo_sill_z=ty.CARGO_F[2], bulk_sill_z=ty.BULK[2], wing_z=round(float(S.engines[0][2]) + 1.3, 2) if not A3 else -.4, gpu_plug=[-4.05, -3.7, round(hgt(xp) - 2.75, 2) if not A3 else round(hgt(xp) - 4.05, 2)], vehicles=V, people=people, cones=cones, chocks=ch)
# ------------------------------------------------------------------ one switch of the stand-in cockpit works the systems of two engines
c = "controls/"; o = c + "ovhd/"; mirror = {}; pairs = {3: 2, 4: 1} if NE == 4 else {}               # outer and inner engines go together, so nothing pulls to one side
for e, s in pairs.items():
    mirror.update({f"{c}engine-master-{e}": f"{c}engine-master-{s}", f"{c}tla-{e}": f"{c}tla-{s}", f"{o}man-start-{e}": f"{o}man-start-{s}", f"{o}bleed-{e}-off": f"{o}bleed-{s}-off", f"{o}fire-eng-{e}": f"{o}fire-eng-{s}", f"{o}agent-eng-{e}-1": f"{o}agent-eng-{s}-1", f"{o}agent-eng-{e}-2": f"{o}agent-eng-{s}-2"})
if NE == 4: mirror.update({c + "anti-ice-eng3": c + "anti-ice-eng2", c + "anti-ice-eng4": c + "anti-ice-eng"})
for g, s in enumerate(("1a", "1b", "2a", "2b") if NE == 4 else ("1a", "2a"), 1): mirror.update({f"{o}gen-{g}-off": f"{o}gen-{s}-off", f"{o}drive-{g}-disc": f"{o}drive-{s}-disc"})
if A3: mirror.update({o + "hyd-y-eng3-off": o + "hyd-y-eng1-off", o + "hyd-y-eng4-off": o + "hyd-y-eng2-off"})
elif NE == 4: mirror.update({o + "hyd-g-eng4-off": o + "hyd-g-eng2-off", o + "hyd-b-eng2-off": o + "hyd-y-eng1-off", o + "hyd-y-eng3-off": o + "hyd-y-eng2-off"})
else: mirror.update({o + "hyd-b-eng1-off": o + "hyd-y-eng1-off"})
DECK = lambda t: os.path.exists(f"{AC}/{t}/cockpit/cockpit.json") and os.path.exists(f"{AC}/{t}/model/cockpit.glb"); OWN = DECK(T)      # a type with its own flight deck needs neither the stand-in cockpit nor its coupled switches
DONOR = None if A3 or OWN else "a340-300" if A4 else "a330-300"; DONOR = DONOR if DONOR and DECK(DONOR) else None      # one flight deck for all A330, one for all A340: same nose, so no offset
if OWN or DONOR: mirror = {}
cap = F["fuel"]["wing_kg"] * 2 + F["fuel"].get("centre_kg", 0) + F["fuel"].get("trim_kg", 0)
txt = {"trent-772b": "2 x Rolls-Royce Trent 772B-60", "trent-7000": "2 x Rolls-Royce Trent 7000-72", "cfm56-5c4": "4 x CFM International CFM56-5C4", "trent-553": "4 x Rolls-Royce Trent 553-61", "trent-556a2": "4 x Rolls-Royce Trent 556A2-61", "trent-970b": "4 x Rolls-Royce Trent 970B-84"}[SP["engine"]]
outline = dict(nose_gear_x=G["nose"]["axle_extended"][0], length=round(ty.XE, 2), half_span=round(S.b / 2, 2), root_x=round(float(S.le(S.root)), 2), tip_x=round(float(S.te(S.tip * .97)), 2), stab_root_x=round(float(S.hle(S.hle.y[0])), 2), stab_tip_x=round(float(S.hte(S.hte.y[-1])), 2), stab_half=round(float(S.hle.y[-1]), 2), engine=[round(float(xo), 2), round(float(yo), 2)])
pk = dict(id=T, name=SP["name"].replace("A330-343", "A330-300").replace("A330-243", "A330-200").replace("A330-941", "A330-900neo").replace("A330-841", "A330-800neo").replace("A340-313", "A340-300").replace("A340-213", "A340-200").replace("A340-642", "A340-600").replace("A340-541", "A340-500").replace("A380-841", "A380-800"),
          engines=txt, manufacturer="Airbus", models=[dict(file="model/exterior.glb", where="exterior")] + ([dict(file="model/cockpit.glb", where="interior")] if OWN else []), **({} if OWN else dict(cockpit=dict({"from": DONOR}, offset=[0, 0, 0])) if DONOR else dict(cockpit=dict({"from": "a350-900"}, offset=list(OFF)))),
          defaults=dict(fuel_kg=int(round(cap * .34, -3)), payload_kg=int(round((SP["mzfw"] - SP["oew"]) * .6, -3)), takeoff_flaps=2, approach_ias_kt=180), property_defaults=P0["property_defaults"], outline=outline, mirror=mirror, poses=poses, service=service)
json.dump(pk, open(D + "/package.json", "w"), indent=1)
# ------------------------------------------------------------------ wipers: the glass each blade clears, from its joint and its mesh
W = []
for s in ("l", "r"):
    a = [q for q in X["animations"] if q["node"] == "Wiper_" + s and q["type"] == "rotate"][-1]; v = VERTS(NODE["WiperBlade_" + s]); c = np.array(next(q["pivot"] for q in X["animations"] if q["node"] == "WiperBlade_" + s)); u = np.linalg.svd(v - v.mean(0), full_matrices=False)[2][0]; u = u * np.sign(u[0]); t = (v - c) @ u; sw = a["factor"]
    W.append(dict(pivot=r(a["pivot"], 4), axis=r(a["axis"], 6), swing=round(float(sw), 2), tip=r(c, 4), blade=r(u, 4), range=[round(float(t.min()) + .01, 3), round(float(t.max()) - .01, 3)], prop="controls/wiper-" + s))
json.dump(dict(wipers=W), open(D + "/effects.json", "w"), indent=1)
# ------------------------------------------------------------------ damage
SD = (("l", "L", -1), ("r", "R", 1)); eng = lambda e: need(pick(rf"Nacelle{e}", rf"TR[A-Za-z]*{e}(_\d+)?", rf"(Fan|Spinner|SpinnerBlur|FanBlur){e}", rf"Pylon{e}"), f"engine {e}"); left = [e for e in range(1, NE + 1) if S.engines[e - 1][1] < 0]
wing = lambda l, sd: need(pick(f"Wing{l}", f"DroopNose[A-Za-z0-9]*{l}", rf"Slat\d+{l}", rf"Spoiler\d+{l}", f"Flap.*{l}", f"Aileron.*{l}", f"SpAct.*{l}(Rod)?"), "wing") + [n for e in range(1, NE + 1) if S.engines[e - 1][1] * sd > 0 for n in eng(e)]
fuse = ["Fuselage", "CabinWindows"] + pick("CabinInside") + ["DoorPax*", "DoorCargo*"]; m = SP["oew"] / 135000.; cuts = [dict(prop="dmg/wing-cut-" + a, axis=[0, sd, 0], end=round(S.b / 2, 2), kg_per_m=round(1500 * SP["mtow"] / 280000), cd=1.2, nodes=wing(l, sd), leak=1) for a, l, sd in SD]
cuts += [dict(prop="dmg/fus-cut", axis=[1, 0, 0], end=round(ty.XE, 2), kg_per_m=round(1100 * m), cd=1., nodes=fuse + ["Fin"] + pick("Rudder.*", "Stab.", "Elevator.*")), dict(prop="dmg/nose-cut", axis=[1, 0, 0], **{"from": 0}, kg_per_m=round(1500 * m), cd=1., nodes=fuse + ["Cockpit*", "Nose*", "Wiper*"])]
ekg = {"trent-772b": 7300, "trent-7000": 7800, "cfm56-5c4": 4300, "trent-553": 6700, "trent-556a2": 6700, "trent-970b": 8200}[SP["engine"]]; parts = [dict(prop=f"dmg/eng-{e}-on", nodes=eng(e), kg=ekg, fire=f"eng/{e}/fire-int") for e in range(1, NE + 1)]
for a, l, sd in SD:
    parts += [dict(prop="dmg/flap-in-" + a, nodes=need(pick(f"FlapInbd{l}", f"FlapTrack1{l}"), "flap"), kg=round(420 * m)), dict(prop="dmg/flap-out-" + a, nodes=pick(f"FlapMid{l}", f"FlapOutbd{l}", rf"FlapTrack[2-9]{l}"), kg=round(520 * m)), dict(prop="dmg/slat-" + a, nodes=[f"Slat?{l}"], kg=60, each=True)]
    parts += [dict(prop="dmg/ail-in-" + a, nodes=[f"AileronInbd{l}"], kg=95), dict(prop="dmg/ail-out-" + a, nodes=pick(f"AileronMid{l}", f"AileronOutbd{l}"), kg=90)]
    parts += [dict(prop="dmg/stab-" + a, nodes=pick(f"Stab{l}", f"Elevator.*{l}"), kg=round(1500 * m)), dict(prop="dmg/elev-" + a, nodes=need(pick(f"Elevator.*{l}"), "elevator"), kg=round(240 * m)), dict(prop="dmg/gear-" + a, nodes=[n for n in pick("Main.*") if (n.endswith(l) or re.fullmatch(f"MainWheel{l}\\d", n)) and n != f"MainGearDoor{l}"], kg=4300 if not A3 else 5600)]
    parts += [dict(prop=f"dmg/gear-{a}-door", nodes=[f"MainGearDoor{l}", f"MainGearHingedDoor{l}"], kg=160, each=True)]
    if A3: parts += [dict(prop=f"dmg/gear-b{a}", nodes=need([n for n in pick("Body.*") if (n.endswith(l) or re.fullmatch(f"BodyWheel{l}\\d", n)) and "Door" not in n], "body gear"), kg=6200), dict(prop=f"dmg/gear-b{a}-door", nodes=need([n for n in pick("BodyGearDoor.*") if n.endswith(l)], "body door"), kg=170, each=True)]
    parts += [dict(prop=f"dmg/spoiler-{a}{k}", nodes=pick(f"Spoiler{k}{l}", f"SpAct{k}[ab]{l}Rod"), kg=38) for k in range(1, len(ty.SPOIL) + 1)]
if "centre" in G: parts += [dict(prop="dmg/gear-c", nodes=need([n for n in pick("Centre.*") if "Door" not in n], "centre gear"), kg=1800 if not LONG else 3200), dict(prop="dmg/gear-c-door", nodes=pick("CentreGearDoor.*"), kg=90, each=True)]
parts += [dict(prop="dmg/fin-cut", min=90, nodes=["Fin"] + pick("Rudder.*"), kg=round(2200 * m)), dict(prop="dmg/rudder", nodes=need(pick("Rudder.*"), "rudder"), kg=round(450 * m)), dict(prop="dmg/gear-n", nodes=[n for n in pick("Nose(Gear|Drag|Lock|Retract|Torque|Wheel).*") if "Door" not in n], kg=1100 if not A3 else 1900), dict(prop="dmg/gear-n-door", nodes=pick("NoseGearDoor.*"), kg=45, each=True), dict(prop="dmg/cargo-door", nodes=["DoorCargoFwd"], kg=250)]
tyres = ["NoseWheelL", "NoseWheelR"] + ["MainWheelL1", "MainWheelL2", "MainWheelL3", "MainWheelL4", "MainWheelR2", "MainWheelR1", "MainWheelR4", "MainWheelR3"]                          # the flight model counts from left to right, front axle first
if "centre" in G: tyres += [f"CentreWheel{s}{a + 1}" for a in range(G["centre"].get("axles", 1)) for s in "LR"]
if A3: tyres += [f"BodyWheelL{k}" for k in (1, 2, 3, 4, 5, 6)] + [f"BodyWheelR{k}" for k in (2, 1, 4, 3, 6, 5)]
for n in tyres: assert n in NODE, n
bz = -2.85 if not A3 else -4.3; xb = float(xm); tz = float(np.interp(ty.XE - 13, ty.TAIL[:, 0], ty.TAIL[:, 2])) if ty.TAIL.shape[1] > 2 else -2.; el = S.engines[left[-1] - 1]; er = S.engines[left[-1]]; rp = float(S.nacelle[2]); tx_, tz_ = float(S.le(S.tip * .97)), float(S.tz(S.tz.y[-1])) if hasattr(S.tz, "y") else 2.
scars = [dict(scrape="dmg/scrape-tail", pos=[round(ty.XE - 13.3, 2), 0, round(tz + .2, 2)], half=[5.5, 1.5, .9]), dict(scrape="dmg/scrape-belly", pos=[round(xb - 3.3, 2), 0, round(bz - .3, 2)], half=[17, 2.2, .8]), dict(scrape="dmg/scrape-nose", pos=[5.5, 0, round(bz + .2, 2)], half=[6, 1.4, .8])]
E_ = [np.array(e[:3], float) for e in S.engines]; pod = {"l": [e - 1 for e in left], "r": [e for e in range(NE) if e + 1 not in left]}
for a, q in pod.items():
    for e in q: scars.append(dict(scrape="dmg/scrape-pod-" + a, pos=r(E_[e] + [2.6, 0, -rp + .35]), half=[4.2, 1.4, .8]))
scars += [dict(scrape="dmg/scrape-tip-" + a, pos=[round(tx_ + 1, 2), sd * round(S.b / 2 - 1.5, 2), round(tz_ + .3, 2)], half=[3.5, 2., 1.6]) for a, _, sd in SD] + [dict(burn=f"eng/{e + 1}/fire-int", pos=r(E_[e] + [5.4, 0, 1.2]), half=[6., 2.4, 2.2]) for e in range(NE)] + [dict(burn="dmg/fire-apu", pos=[round(ty.XE - 2.3, 2), 0, 1.8 if not A3 else 1.7], half=[3., 1.4, 1.6])]
wz = [round(float(G["main"]["axle_extended"][2]), 2), ym]
fires = [dict(prop=f"eng/{e + 1}/fire-int", alive=f"dmg/eng-{e + 1}-on", pos=r(E_[e] + [4.8, 0, 1.1]), size=1.1 if ekg > 5000 else .8) for e in range(NE)] + [dict(prop="dmg/fire-apu", alive="dmg/tail", pos=[round(ty.XE - 1.2, 2), 0, 1.9], size=.5), dict(prop="dmg/fire-tank", pos=[round(xb, 2), 3, round(bz + 1.3, 2)], size=3.2)] + [dict(prop="dmg/wheel-fire-" + a, alive="dmg/gear-" + a, pos=[round(xb, 2), sd * wz[1], wz[0]], size=.55) for a, _, sd in SD]
yl = S.b / 5; xl = float(S.te(yl)) - .6; leaks = [dict(prop="dmg/fuel-leak-" + a, pos=[round(xl, 2), sd * round(yl, 2), .2]) for a, _, sd in SD] + [dict(prop=f"dmg/eng-{e + 1}-leak", pos=r(E_[e] + [7.2, 0, .5])) for e in range(NE)]
sparks = [dict(prop="dmg/scrape-tail", pos=[round(ty.XE - 14.3, 2), 0, round(tz - .3, 2)]), dict(prop="dmg/scrape-belly", pos=[round(xb + .7, 2), 0, round(bz - .5, 2)]), dict(prop="dmg/scrape-nose", pos=[9, 0, round(bz, 2)])] + [dict(prop="dmg/scrape-pod-" + a, pos=r(E_[e] + [3.2, 0, -rp + .05])) for a, q in pod.items() for e in q] + [dict(prop="dmg/scrape-tip-" + a, pos=[round(tx_ + 1.5, 2), sd * round(S.b / 2 - 1, 2), round(tz_, 2)]) for a, _, sd in SD] + [dict(prop="dmg/rim", pos=[round(xb + .2, 2), 0, round(wz[0] - .75, 2)], spread=wz[1], split=True)]
json.dump(dict(wreck=dict(cuts=cuts, parts=parts, tyres=[dict(prop=f"dmg/tyre-{i}", node=n) for i, n in enumerate(tyres)], scars=scars, fires=fires, leaks=leaks, sparks=sparks, engine_pos=[r(e + [-.2, 0, 0], 2) for e in E_], glass=dict(prop="dmg/windshield", at=r(np.array([2.4, -.55, .85]) + OFF)))), open(D + "/damage.json", "w"), indent=0)
print(T, "package: height", poses["parked"]["height_m"], "pitch", poses["parked"]["pitch_deg"], "gear", legs, "door", poses["parked"]["door"], "wipers", W[1]["swing"], W[1]["range"], "cockpit", T if OWN else DONOR or "a350-900 (stand-in)", "parts", len(parts), "scars", len(scars), "outline", outline)
