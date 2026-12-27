"""The rest of the aircraft package of one Boeing type:   AC_TYPE=b737-800 python aircraft/common/boeing/package.py      (all steps: tools/bo_package.sh <type>)
Reads the exterior (model/exterior.glb, exterior.json) and the flight model (fdm/fdm.json) and writes package.json (name, poses, vehicles round the parked aircraft), effects.json (wipers)
and damage.json (which visible parts go with which failure).  Same rules as aircraft/common/airbus/package.py; single-aisle types are loaded by belt loaders instead of container lifts."""
import os, sys, json, struct, re, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.normpath(HERE + "/../.."); sys.path[:0] = [HERE + "/model", HERE]
import ty
T, S = ty.T, ty.S; D = f"{AC}/{T}"; F = json.load(open(D + "/fdm/fdm.json")); X = json.load(open(D + "/model/exterior.json")); P0 = json.load(open(AC + "/a350-900/package.json")); G = F["gear"]; M = F["mass"]
ENG = [np.array(e, float) for e in F["engines"]]; NE = len(ENG); B = float(S.w["b"]) if "b" in S.w else 2 * float(S.tip); HB = B / 2; XE = float(ty.XE)
NAMES_ = {"b727-200": ("727-200", "3 x Pratt & Whitney JT8D-15"), "b737-800": ("737-800", "2 x CFM International CFM56-7B26"), "b747-400": ("747-400", "4 x General Electric CF6-80C2B1F"), "b757-200": ("757-200", "2 x Rolls-Royce RB211-535E4"),
          "b767-300er": ("767-300ER", "2 x General Electric CF6-80C2B6F"), "b777-300er": ("777-300ER", "2 x General Electric GE90-115B"), "b787-9": ("787-9", "2 x General Electric GEnx-1B74/75")}
EKG = {"b727-200": 2100, "b737-800": 3600, "b747-400": 6900, "b757-200": 5700, "b767-300er": 6900, "b777-300er": 12500, "b787-9": 8800}[T]; NARROW = T[:4] in ("b727", "b737", "b757")
def glb(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); Bn = b[28 + n:]
    def verts(node):
        o = []
        for m in ([J["meshes"][node["mesh"]]] if "mesh" in node else []):
            for p in m["primitives"]: a = J["accessors"][p["attributes"]["POSITION"]]; v = J["bufferViews"][a["bufferView"]]; o.append(np.frombuffer(Bn, np.float32, a["count"] * 3, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3))
        return np.concatenate(o) if o else np.zeros((0, 3))
    return {n["name"]: n for n in J["nodes"] if "name" in n}, verts
NODE, VERTS = glb(D + "/model/exterior.glb"); NAMES = sorted(NODE); r = lambda v, n=3: [round(float(x), n) for x in v]
def pick(*pats): return [n for n in NAMES if any(re.fullmatch(p, n) for p in pats)]
def need(o, what): assert o, f"{T}: no node for {what}"; return o
# ------------------------------------------------------------------ poses: as the flight model settles at 80 % of the take-off weight
BUS = dict(q.split("=", 1) for q in subprocess.run([AC + "/../build/fdmb/fdm_test", "--dir=" + D, "--bus", ""], capture_output=True, text=True).stdout.splitlines() if "=" in q)
legs = {k.split("/")[1]: round(float(v), 3) for k, v in BUS.items() if re.fullmatch(r"gear/[a-z-]+/compression-m", k)}; assert "nose" in legs and "left" in legs, legs
hx = lambda g, l, sag: (G[g]["axle_extended"][0], -G[g]["axle_extended"][2] - legs[l] + G[g]["tyre_radius"] - sag); (xn, hn), (xm_, hm) = hx("nose", "nose", .02 if NARROW else .035), hx("main", "left", .03 if NARROW else .055)
K = (hm - hn) / (xm_ - xn); H0 = hn - K * xn; hgt = lambda x: H0 + K * x; k_b = B / 64.75
board = ty.DOORS[getattr(ty.N, "BOARD", "1L")]; HW = float(S.half(board[0])) - .01
flex = float(np.interp(1, [0, 1], [0, 1])) * k_b; parked = {f"gear/{l}/pos": 1 for l in legs}; parked.update({f"gear/{l}/compression-m": c for l, c in legs.items()}); parked.update({"surf/wing-flex-l": round(-.31 * k_b * (.6 if NARROW else 1), 3), "surf/wing-flex-r": round(-.31 * k_b * (.6 if NARROW else 1), 3)})
flying = {f"eng/{e + 1}/n1": 85 for e in range(NE)}; up = (3.0 if T == "b787-9" else 2.1) * k_b * (.55 if NARROW else 1); flying.update({"surf/stab": -.6, "surf/wing-flex-l": round(up, 2), "surf/wing-flex-r": round(up, 2)})
poses = dict(parked=dict(height_m=round(H0, 3), pitch_deg=round(-float(np.degrees(np.arctan(K))), 3), props=parked, door=dict(x=board[0], y=-round(HW, 2), sill_z=board[2])), flying=dict(props=flying))
# ------------------------------------------------------------------ vehicles: the A350's places, moved piece by piece with doors, holds, gear and tail
xm = float(G["main"]["axle_extended"][0]); C1, C2 = ty.CARGO["Fwd"], ty.CARGO["Aft"]; bulk = ty.CARGO.get("Bulk", C2); front = ty.DOORS["1R"]; rear = ty.DOORS[sorted(k for k in ty.DOORS if k.endswith("R") and not k.startswith("U"))[-1]]
ax = [-60, 0, 6.82, 11.68, 18.86, 33.3, 47.3, 49.99, 52.55, 66.8, 130]; tx = [-60, 0, front[0], max(C1[0], front[0] + 1), max(C1[0] + 3, min(xm - 3, 18.86 * XE / 66.8)), xm, 0, 0, 0, XE, XE + 63.2]
tx[6] = max(C2[0], xm + 2); tx[7] = max(bulk[0], tx[6] + .1); tx[8] = max(rear[0], tx[7] + .1); mx = lambda x: float(np.interp(x, ax, tx)); dw = float(ty.HALF) - 2.98
def my(y): a = abs(y); return float(np.sign(y) * (a + dw if a < 12 else a + dw + (a - 12) * (k_b - 1)))
mp = lambda q: [round(mx(q[0]), 2), round(my(q[1]), 2)]; SP = ty.SPOTS; fx, fy = SP["FUELC"]; serv = lambda t: next(s for s in SP["SERV"] if t in s[5]); xp = serv("EXTERNAL POWER")[0]; xw = serv("WASTE")[0]; right = float(serv("WASTE")[2]) if NARROW else -1
V = []
for v in P0["service"]["vehicles"]:
    v = json.loads(json.dumps(v)); at = v["at"]; v["at"] = mp(at)
    for k in ("out", "in"):
        if k in v: v[k] = [mp(q) for q in v[k]]
    if v["kind"] == "fuel": v["at"] = [round(fx + .2, 2), round(max(fy + 3.0, 6), 2)]; w = v["at"][1]; v["out"] = [[round(fx - 7, 2), round(w + 1.5, 2)], [round(fx - 12, 2), round(w + 8.5, 2)], [round(mx(15), 2), round(w + 9.5, 2)]]
    if v["kind"] == "gpu": v["at"] = [round(xp - 3.7, 2), round(at[1] + dw, 2)]; v["out"] = [[round(xp - 3.7, 2), round(at[1] + dw + 2.3, 2)]]
    if v["kind"] == "lavatory": v["at"] = [round(xw - .3, 2), round(-(2.3 + dw * .5), 2)]
    if v["kind"] == "stairs": v["at"] = [board[0], -round(HW + .02, 2)]
    if v["kind"] == "loader":
        c = C1 if at[0] < 20 else C2; v["at"][0] = c[0]
        if NARROW: v["kind"] = "belt"; v["at"][1] = round(HW - .25, 2); v["back"] = 11.4       # bags go up one by one
    if v["kind"] == "catering": v["at"][0] = (front if at[0] < 20 else rear)[0]; v["at"][1] = round(float(S.half(v["at"][0])) - .03, 2); v["at"][0] = round(v["at"][0] - (.62 if T == "b727-200" and at[0] > 20 else 0), 2)       # 727: clear of the engine beside the rear door
    if v["kind"] == "belt" and at[1] < 0:
        if NARROW and "Bulk" not in ty.CARGO: continue
        v["at"][0] = bulk[0]
    V.append(v)
people = [dict(p, at=mp(p["at"]), home=mp(p["home"])) for p in P0["service"]["people"]]; le_t = float(S.le(S.tip * .97)); eo = max(ENG, key=lambda e: abs(e[1])); xo, yo = eo[0], abs(eo[1])
cones = [[-1.3, 0]] + [[round(le_t + 2, 2), s * round(HB + 1.5, 2)] for s in (1, -1)] + [[round(e[0] - 2.8, 2), round(float(e[1]), 2)] for e in ENG if T != "b727-200"] + [[round(XE + 1.4, 2), 0]]
def chock(g, y): x = G[g]["axle_extended"][0]; h = (G[g].get("axles", 1) - 1) / 2 * G[g].get("bogie_axle", 0) if g != "nose" else 0; d = G[g]["tyre_radius"] + .22; return [[round(x - h - d, 2), y, 0], [round(x + h + d, 2), y, 0]]
ym = G["main"]["axle_extended"][1]; ch = chock("nose", 0) + chock("main", ym) + chock("main", -ym)
if "body" in G: yb = G["body"]["axle_extended"][1]; ch += chock("body", yb) + chock("body", -yb)
service = dict(cargo_sill_z=C1[2], bulk_sill_z=bulk[2], wing_z=round(float(S.w.get("z", -1.2)), 2) if isinstance(S.w.get("z", 0), (int, float)) else -1.2, gpu_plug=[-4.05, -3.7, round(hgt(xp) + SP["SERV"][0][1] - .1 if SP["SERV"][0][1] < 0 else hgt(xp) - .75 * abs(float(S.keel(xp))), 2)], vehicles=V, people=people, cones=cones, chocks=ch)
OWN = os.path.exists(f"{D}/cockpit/cockpit.glb") or os.path.exists(f"{D}/model/cockpit.glb"); cap = F["fuel"]["wing_kg"] * 2 + F["fuel"].get("centre_kg", 0) + F["fuel"].get("trim_kg", 0); q = lambda f, *a: round(float(f(*a)), 2); name, txt = NAMES_[T]; BO = F["speeds"]["boeing"]
W_ = lambda fn: fn; tail = S.t; hy = S.hle.y if hasattr(S, "hle") else [0, 1]
outline = dict(nose_gear_x=G["nose"]["axle_extended"][0], length=round(XE, 2), half_span=round(HB, 2), root_x=q(S.le, ty.ROOT), tip_x=q(S.te, S.tip * .97), stab_root_x=q(S.hle, hy[0]), stab_tip_x=q(S.hte, S.hte.y[-1]), stab_half=round(float(hy[-1]), 2), engine=[round(float(xo), 2), round(float(yo), 2)])
ld = M["oew_kg"] + (M["mzfw_kg"] - M["oew_kg"]) * .6; fuel = min(cap, max(.34 * cap, .06 * M["mtow_kg"])); fuel = min(fuel, M["mlw_kg"] + .05 * M["mtow_kg"] - ld)
old = json.load(open(D + "/package.json")) if os.path.exists(D + "/package.json") else {}
pk = dict(id=T, name="Boeing " + name, engines=txt, manufacturer="Boeing", hidden=old.get("hidden", False), models=[dict(file="model/exterior.glb", where="exterior")] + ([dict(file="cockpit/cockpit.glb" if os.path.exists(f"{D}/cockpit/cockpit.glb") else "model/cockpit.glb", where="interior")] if OWN else []),
          defaults=dict(fuel_kg=int(round(fuel, -2)), payload_kg=int(round((M["mzfw_kg"] - M["oew_kg"]) * .6, -2)), takeoff_flaps={"b737-800": 3, "b727-200": 4}.get(T, 3), approach_ias_kt=BO.get("vref_ref", {}).get("kt", 145) + 35 if isinstance(BO.get("vref_ref"), dict) else 180, final_ias_kt={"b727-200": 140, "b737-800": 145, "b757-200": 138, "b767-300er": 145, "b747-400": 155, "b777-300er": 150, "b787-9": 148}[T]),
          property_defaults={**P0["property_defaults"], **old.get("property_defaults", {})}, outline=outline, mirror={}, poses=poses, service=service)
if not OWN: pk["cockpit"] = dict({"from": "a350-900"}, offset=[-.2, 0, .1])
if T.startswith("b777"):                                                             # ground cameras of the 777-300ER: in the leading edges of the tailplane towards the main wheels, under the belly towards the nose wheels ("taxi": pictures of the CAM page)
    cam = lambda n, eye, yaw, pitch, fov: dict(name=n, type="fixed", eye=eye, yaw=yaw, pitch=pitch, fov=fov, taxi=True)
    pk["views"] = [cam("Left wheel camera", [65.6, -4.0, .55], -3, -12, 26), cam("Right wheel camera", [65.6, 4.0, .55], 3, -12, 26), cam("Nose wheel camera", [13.5, 0, -3.35], 0, -13, 52)]
json.dump(pk, open(D + "/package.json", "w"), indent=1)
# ------------------------------------------------------------------ wipers: the glass each blade clears, from its joint and its mesh
W = []
for s in ("l", "r"):
    a = [q for q in X["animations"] if q["node"] == "Wiper_" + s and q["type"] == "rotate" and "factor" in q][-1]; v = VERTS(NODE["WiperBlade_" + s]); c = np.array(next(q["pivot"] for q in X["animations"] if q["node"] == "WiperBlade_" + s)); u = np.linalg.svd(v - v.mean(0), full_matrices=False)[2][0]; u = u * np.sign(u[0]); t = (v - c) @ u
    W.append(dict(pivot=r(a["pivot"], 4), axis=r(a["axis"], 6), swing=round(float(a["factor"]), 2), tip=r(c, 4), blade=r(u, 4), range=[round(float(t.min()) + .01, 3), round(float(t.max()) - .01, 3)], prop="controls/wiper-" + s))
json.dump(dict(wipers=W), open(D + "/effects.json", "w"), indent=1)
# ------------------------------------------------------------------ damage
SD = (("l", "L", -1), ("r", "R", 1)); eng = lambda e: need(pick(rf"Nacelle{e}", rf"TR[A-Za-z]*{e}(_\d+)?", rf"(Fan|Spinner|SpinnerBlur|FanBlur){e}", rf"Pylon{e}"), f"engine {e}"); WE = [e for e in range(1, NE + 1) if T != "b727-200"]
wing = lambda l, sd: need(pick(f"Wing{l}", rf"Slat\d+{l}", rf"Krueger[A-Za-z]*\d*{l}", rf"Spoiler\d+{l}", f"Flap.*{l}", f"Aileron.*{l}", f"SpAct.*{l}(Rod)?"), "wing") + [n for e in WE if ENG[e - 1][1] * sd > 0 for n in eng(e)]
tail_eng = [n for e in range(1, NE + 1) if e not in WE for n in eng(e)]; fuse = ["Fuselage", "CabinWindows"] + pick("CabinInside", "UpperDeckWindows", "Airstair.*") + ["DoorPax*", "DoorCargo*"]; m = M["oew_kg"] / 135000.; mt = M["mtow_kg"] / 280000.
cuts = [dict(prop="dmg/wing-cut-" + a, axis=[0, sd, 0], end=round(HB, 2), kg_per_m=round(1500 * mt), cd=1.2, nodes=wing(l, sd), leak=1) for a, l, sd in SD]
cuts += [dict(prop="dmg/fus-cut", axis=[1, 0, 0], end=round(XE, 2), kg_per_m=round(1100 * m), cd=1., nodes=fuse + ["Fin"] + pick("Rudder.*", "Stab.", "Elevator.*") + tail_eng), dict(prop="dmg/nose-cut", axis=[1, 0, 0], **{"from": 0}, kg_per_m=round(1500 * m), cd=1., nodes=fuse + ["Cockpit*", "Nose*", "Wiper*"])]
parts = [dict(prop=f"dmg/eng-{e}-on", nodes=eng(e), kg=EKG, fire=f"eng/{e}/fire-int") for e in range(1, NE + 1)]
for a, l, sd in SD:
    tr = sorted(pick(rf"FlapTrack\d+{l}")); parts += [dict(prop="dmg/flap-in-" + a, nodes=need(pick(f"Flap[A-Za-z]*Inbd{l}") + tr[:1], "flap"), kg=round(420 * m)), dict(prop="dmg/flap-out-" + a, nodes=need(pick(rf"Flap[A-Za-z]*(Mid|Outbd2?){l}") + tr[1:], "outer flap"), kg=round(520 * m)), dict(prop="dmg/slat-" + a, nodes=[f"Slat?{l}"], kg=round(60 * m + 15), each=True)]
    kr = pick(rf"Krueger[A-Za-z]*\d*{l}"); parts += [dict(prop="dmg/slat-" + a, min=.95, nodes=kr, kg=round(50 * m + 10), each=True)] if kr else []
    ai, ao = pick(f"Aileron(Tab)?Inbd{l}"), pick(f"Aileron(Tab)?(Mid|Outbd){l}"); parts += ([dict(prop="dmg/ail-in-" + a, nodes=ai, kg=95)] if ai else []) + [dict(prop="dmg/ail-out-" + a, nodes=need(ao, "aileron"), kg=round(90 * m) + 20)]
    parts += [dict(prop="dmg/stab-" + a, nodes=pick(f"Stab{l}", f"Elevator.*{l}"), kg=round(1500 * m)), dict(prop="dmg/elev-" + a, nodes=need(pick(f"Elevator.*{l}"), "elevator"), kg=round(240 * m)), dict(prop="dmg/gear-" + a, nodes=need([n for n in pick("Main.*") if (n.endswith(l) or re.fullmatch(rf"MainWheel{l}\d+", n)) and n not in (f"MainGearDoor{l}",)], "main gear"), kg=round(4300 * m) + 200)]
    dr = [n for n in pick("MainGear(Hinged)?Door.*") if n.endswith(l) and n != f"MainGearDoorLeg{l}"]; parts += [dict(prop=f"dmg/gear-{a}-door", nodes=dr, kg=round(160 * m) + 10, each=True)] if dr else []
    if "body" in G: parts += [dict(prop=f"dmg/gear-b{a}", nodes=need([n for n in pick("Body.*") if (n.endswith(l) or re.fullmatch(rf"BodyWheel{l}\d+", n)) and "Door" not in n], "body gear"), kg=4300), dict(prop=f"dmg/gear-b{a}-door", nodes=need([n for n in pick("BodyGearDoor.*") if n.endswith(l)], "body door"), kg=150, each=True)]
    parts += [dict(prop=f"dmg/spoiler-{a}{k}", nodes=need(pick(f"Spoiler{k}{l}", f"SpAct{k}[ab]?{l}(Rod)?"), "spoiler"), kg=round(38 * m) + 8) for k in range(1, len(ty.SPOIL) + 1)]
parts += [dict(prop="dmg/fin-cut", min=90, nodes=["Fin"] + pick("Rudder.*"), kg=round(2200 * m)), dict(prop="dmg/rudder", nodes=need(pick("Rudder.*"), "rudder"), kg=round(450 * m)), dict(prop="dmg/gear-n", nodes=need([n for n in pick("Nose(Gear|Drag|Lock|Retract|Torque|Wheel).*") if "Door" not in n], "nose gear"), kg=round(1100 * m) + 100), dict(prop="dmg/gear-n-door", nodes=need(pick("NoseGearDoor.*"), "nose doors"), kg=round(45 * m) + 5, each=True), dict(prop="dmg/cargo-door", nodes=["DoorCargoFwd"], kg=round(250 * m))]
# the flight model counts the tyres from left to right, front axle first
axles = lambda g: G[g].get("axles", 1)
def bogie(pre): o = []; n = axles("body" if pre.startswith("Body") else "main"); o += [f"{pre}L{k}" for k in range(1, 2 * n + 1)]; o += [f"{pre}R{2 * k + (2 if s == 0 else 1)}" for k in range(n) for s in (0, 1)]; return o
tyres = ["NoseWheelL", "NoseWheelR"] + bogie("MainWheel") + (bogie("BodyWheel") if "body" in G else [])
for n in tyres: assert n in NODE, (n, pick(".*Wheel.*"))
bz = float(S.keel(xm)); xb = xm; xt = XE - 13.3 * XE / 66.8; tz = float(S.keel(xt)); xt2 = float(ty.XTB) + .45 * (XE - float(ty.XTB)); L_ = XE / 66.8; pod = {"l": [i for i, e in enumerate(ENG) if e[1] < 0 and i + 1 in WE], "r": [i for i, e in enumerate(ENG) if e[1] > 0 and i + 1 in WE]}
def low(i):
    if not pick(rf"Nacelle{i + 1}"): v = np.concatenate([VERTS(NODE[n]) for n in pick(rf"TRDoor.*_{i + 1}")]); return float(ENG[i][2]) - .7, float(ENG[i][0]) - 1.6, float(v[:, 0].max())      # engine inside the tail (727): from the fan to the end of its nozzle
    v = np.concatenate([VERTS(NODE[n]) for n in pick(rf"Nacelle{i + 1}")]); return float(v[:, 2].min()), float(v[:, 0].min()), float(v[:, 0].max())
P_ = {i: low(i) for i in range(NE)}
scars = [dict(scrape="dmg/scrape-tail", pos=[round(xt2 - 1, 2), 0, round(float(S.keel(xt2)) + .2, 2)], half=[round(5.5 * L_, 1), 1.4, .8]), dict(scrape="dmg/scrape-belly", pos=[round(xb - 3.3 * L_, 2), 0, round(bz - .2, 2)], half=[round(17 * L_, 1), 1.9, .8]), dict(scrape="dmg/scrape-nose", pos=[round(5.5 * L_, 2), 0, round(float(S.keel(5.5)) + .1, 2)], half=[round(6 * L_, 1), 1.3, .8])]
for a, q_ in pod.items():
    for i in q_: z, x0, x1 = P_[i]; scars.append(dict(scrape="dmg/scrape-pod-" + a, pos=[round((x0 + x1) / 2, 2), round(float(ENG[i][1]), 2), round(z + .3, 2)], half=[round((x1 - x0) * .6, 1), 1.3, .8]))
tipz = float(np.concatenate([VERTS(NODE["WingL"])])[:, 2][np.abs(VERTS(NODE["WingL"])[:, 1]) > .93 * HB].min()); xtip = float(S.le(S.tip * .97))
hot = lambda i: [round((P_[i][1] + P_[i][2]) / 2 + .8, 2), round(float(ENG[i][1]), 2), round(float(ENG[i][2]) + .7, 2)]
scars += [dict(scrape="dmg/scrape-tip-" + a, pos=[round(xtip + 1, 2), sd * round(HB - 1.5, 2), round(tipz + .3, 2)], half=[3., 2., 1.6]) for a, _, sd in SD] + [dict(burn=f"eng/{i + 1}/fire-int", pos=hot(i), half=[round((P_[i][2] - P_[i][1]) * .75, 1), 1.9 if EKG < 6000 else 2.4, 1.8 if EKG < 6000 else 2.2]) for i in range(NE)] + [dict(burn="dmg/fire-apu", pos=[round(XE - 1.8, 2), 0, round(float(S.crown(XE - 2)) - .4, 2)], half=[2.6, 1.2, 1.4])]
wz = [round(float(G["main"]["axle_extended"][2]), 2), ym]; big = EKG > 5000
fires = [dict(prop=f"eng/{i + 1}/fire-int", alive=f"dmg/eng-{i + 1}-on", pos=hot(i), size=1.1 if big else .8) for i in range(NE)] + [dict(prop="dmg/fire-apu", alive="dmg/tail", pos=[round(XE - 1., 2), 0, round(float(S.crown(XE - 1.2)) - .1, 2)], size=.45), dict(prop="dmg/fire-tank", pos=[round(xb, 2), round(ty.HALF * .9, 2), round(bz + 1.1, 2)], size=round(3.2 * max(.6, L_), 1))] + [dict(prop="dmg/wheel-fire-" + a, alive="dmg/gear-" + a, pos=[round(xb, 2), sd * wz[1], wz[0]], size=.55 if big else .4) for a, _, sd in SD]
yl = B / 5; xl = float(S.te(yl)) - .5; leaks = [dict(prop="dmg/fuel-leak-" + a, pos=[round(xl, 2), sd * round(yl, 2), round(tipz * .3 - .4, 2)]) for a, _, sd in SD] + [dict(prop=f"dmg/eng-{i + 1}-leak", pos=[round(P_[i][2] - .4, 2), round(float(ENG[i][1]), 2), round(float(ENG[i][2]), 2)]) for i in range(NE)]
sparks = [dict(prop="dmg/scrape-tail", pos=[round(xt2, 2), 0, round(float(S.keel(xt2)) - .1, 2)]), dict(prop="dmg/scrape-belly", pos=[round(xb + .7, 2), 0, round(bz - .3, 2)]), dict(prop="dmg/scrape-nose", pos=[round(9 * L_, 2), 0, round(float(S.keel(9 * L_)) - .05, 2)])] + [dict(prop="dmg/scrape-pod-" + a, pos=[round((P_[i][1] + P_[i][2]) / 2, 2), round(float(ENG[i][1]), 2), round(P_[i][0], 2)]) for a, q_ in pod.items() for i in q_]
sparks += [dict(prop="dmg/scrape-tip-" + a, pos=[round(xtip + 1.5, 2), sd * round(HB - 1, 2), round(tipz, 2)]) for a, _, sd in SD] + [dict(prop="dmg/rim", pos=[round(xb + .2, 2), 0, round(wz[0] - G["main"]["tyre_radius"], 2)], spread=wz[1], split=True)]
gl = VERTS(NODE["CockpitGlass"]); g0 = gl[(gl[:, 1] < -.1) & (gl[:, 0] < gl[:, 0].min() + .8)].mean(0)
json.dump(dict(wreck=dict(cuts=cuts, parts=parts, tyres=[dict(prop=f"dmg/tyre-{i}", node=n) for i, n in enumerate(tyres)], scars=scars, fires=fires, leaks=leaks, sparks=sparks, engine_pos=[r(e + [-.2, 0, 0], 2) for e in ENG], glass=dict(prop="dmg/windshield", at=r(g0)))), open(D + "/damage.json", "w"), indent=0)
print(T, "package: height", poses["parked"]["height_m"], "pitch", poses["parked"]["pitch_deg"], "gear", legs, "door", poses["parked"]["door"], "\n wipers", W[1]["swing"], W[1]["range"], "own cockpit", OWN, "parts", len(parts), "scars", len(scars), "\n outline", outline, "\n defaults", pk["defaults"], "\n plug", service["gpu_plug"], "wing", service["wing_z"], "\n", [(v["kind"], v["at"]) for v in V])
