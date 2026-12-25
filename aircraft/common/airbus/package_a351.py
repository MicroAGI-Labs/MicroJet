"""The rest of the A350-1000's package, made from the A350-900's:   python aircraft/common/airbus/package_a351.py   (after the exterior and the flight model)
Writes package.json, effects.json, damage.json and checklists.json.  Same flight deck, same nose, same wing and tail parts; everything along the body moves with the
inserted frames (wing, engines, main gear +3.81 m; rear body and tail +6.985 m), doors to their own places (AC 2-7-0), main gear with six wheels each side."""
import copy, json, os, re, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.normpath(HERE + "/../.."); D = AC + "/a350-1000"; D9 = AC + "/a350-900"; WING, TAIL, L = 3.81, 6.985, 73.79
F = json.load(open(D + "/fdm/fdm.json")); G = F["gear"]; P0 = json.load(open(D9 + "/package.json")); X = json.load(open(D + "/model/exterior.json"))
# ------------------------------------------------------------------ poses: standing as the flight model settles at 80 % of the take-off weight
BUS = dict(q.split("=", 1) for q in subprocess.run([os.environ.get("FDMT", AC + "/../build/fdm/fdm_test"), "--dir=" + D, "--bus", ""], capture_output=True, text=True).stdout.splitlines() if "=" in q)
legs = {k.split("/")[1]: round(float(v), 3) for k, v in BUS.items() if re.fullmatch(r"gear/(nose|left|right)/compression-m", k)}; assert len(legs) == 3, legs
hx = lambda g, l, sag: (G[g]["axle_extended"][0], -G[g]["axle_extended"][2] - legs[l] + G[g]["tyre_radius"] - sag); (xn, hn), (xm, hm) = hx("nose", "nose", .035), hx("main", "left", .055); K = (hm - hn) / (xm - xn); H0 = hn - K * xn
pk = copy.deepcopy(P0); parked = pk["poses"]["parked"]; parked.update(height_m=round(H0, 3), pitch_deg=round(-float(np.degrees(np.arctan(K))), 3)); parked["props"].update({f"gear/{l}/compression-m": c for l, c in legs.items()}); parked["door"]["x"] = 23.30
pk.update(id="a350-1000", name="Airbus A350-1000", engines="2 x Rolls-Royce Trent XWB-97", models=[dict(file="model/exterior.glb", where="exterior")], cockpit={"from": "a350-900", "offset": [0, 0, 0]},
          defaults=dict(fuel_kg=42000, payload_kg=40000, takeoff_flaps=2, approach_ias_kt=180),
          outline=dict(nose_gear_x=4.63, length=L, half_span=32.4, root_x=26.63 + WING, tip_x=41.63 + WING, stab_root_x=60.63 + TAIL, stab_tip_x=64.63 + TAIL, stab_half=9.4, engine=[round(23.63 + WING, 2), 10.5]))
# ------------------------------------------------------------------ vehicles and crew: piece by piece with doors, holds, gear and tail
ax = [-60, 0, 6.82, 11.68, 18.86, 33.3, 47.3, 49.99, 52.55, 66.8, 130]; tx = [-60, 0, 6.82, 11.68, 23.30, xm, 54.28, 56.89, 59.53, L, L + 63.2]; mp = lambda q: [round(float(np.interp(q[0], ax, tx)), 2), *q[1:]]; S = pk["service"]
for v in S["vehicles"]:
    v["at"] = mp(v["at"])
    for k in ("out", "in"):
        if k in v: v[k] = [mp(q) for q in v[k]]
    if v["kind"] == "fuel": v["at"][0] = round(31.5 + WING, 2)          # the couplings under the right wing
    if v["kind"] == "lavatory": v["at"][0] = round(57.5 + TAIL, 2)
for p in S["people"]: p["at"], p["home"] = mp(p["at"]), mp(p["home"])
S["cones"] = [[-1.3, 0], [43.3 + WING, 33.9], [43.3 + WING, -33.9], [19.3 + WING, 10.5], [19.3 + WING, -10.5], [68.2 + TAIL, 0]]; h = G["main"]["bogie_axle"] + .88; S["chocks"] = [[4.01, 0, 0], [5.25, 0, 0]] + [[round(xm + a, 2), y, 0] for y in (5.367, -5.367) for a in (-h, h)]
json.dump(pk, open(D + "/package.json", "w"), indent=1)
open(D + "/effects.json", "w").write(open(D9 + "/effects.json").read()); open(D + "/checklists.json", "w").write(open(D9 + "/checklists.json").read())
# ------------------------------------------------------------------ damage
W = json.load(open(D9 + "/damage.json")); w = W["wreck"]; w["cuts"][2]["end"] = 74; tail = lambda q: any(s in json.dumps(q) for s in ("tail", "apu")); nose = lambda q: "nose" in json.dumps(q)
for k in ("scars", "fires", "leaks", "sparks"):
    for q in w[k]: q["pos"][0] = round(q["pos"][0] + (TAIL if tail({**q, "alive": 0} if q.get("prop") != "dmg/fire-apu" else q) else 0 if nose(q) else WING), 2)
next(q for q in w["scars"] if q.get("scrape") == "dmg/scrape-belly")["half"][0] = 20
for q in w["parts"]:
    if q["prop"] in ("dmg/gear-l", "dmg/gear-r"): q["kg"] = 5900        # as the unsprung mass and leg of the flight model
w["tyres"] = [dict(prop=f"dmg/tyre-{i}", node=n) for i, n in enumerate(["NoseWheelL", "NoseWheelR"] + [f"MainWheelL{k}" for k in range(1, 7)] + [f"MainWheelR{k}" for k in (2, 1, 4, 3, 6, 5)])]; w["engine_pos"] = [[round(22.5 + WING, 2), y, -2.7] for y in (-10.5, 10.5)]
json.dump(W, open(D + "/damage.json", "w"), indent=0)
# every node named here must exist
b = open(D + "/model/exterior.glb", "rb").read(); n = int.from_bytes(b[12:16], "little"); names = {q.get("name") for q in json.loads(b[20:20 + n])["nodes"]}; import fnmatch
bad = [t["node"] for t in w["tyres"] if t["node"] not in names] + [(q["prop"], p) for q in w["parts"] + w["cuts"] for p in q["nodes"] if not fnmatch.filter([m for m in names if m], p) and not p.startswith("Cockpit")]
print("a350-1000 package: height", parked["height_m"], "pitch", parked["pitch_deg"], "gear", legs, "missing nodes", bad)
