#!/usr/bin/env python3
"""Sound definition (sounds/sounds.json) of the A330, A340 and A380 types, derived from the A350's:   gen_sounds.py [type ...]
What is known goes in as data: 100 % rotor speeds, number of fan blades, fan diameter, engine positions, jet velocity from the type's own engine deck.  From these follow
  * every tone (blade passing, shaft orders) and its shift with N1,
  * the N1 at which the fan tones rise and the buzz-saw starts: both go with the speed of the blade tips, so the A350's curves are shifted to the same tip speed,
  * jet noise: velocity table of the deck; level with the jet's area, pitch with velocity / diameter.
Not known and therefore as on the A350: compressor and turbine blade numbers, liners, the sound of the cabin.  The recordings themselves are shared ("files_from")."""
import copy, json, math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.abspath(os.path.join(HERE, "../..")); sys.path.insert(0, HERE); import gen_engine as ge
# rpm at 100 %: Trent 700, 7000 (= Trent 1000), 900, XWB: certificates (refs/engines/caa_3259, 3973, 4014, 4022); CFM56-5C: caa2/caa_3542 (4985 rpm = 104.2 %, 15183 = 105 %); Trent 500: secondary source only, ESTIMATE
ENG = {"xwb": (2700, 8200, 12600, 22, 2.997), "trent-772b": (3900, 7000, 10611, 26, 2.474), "trent-7000": (2683, 8937, 13391, 20, 2.845), "cfm56-5c4": (4784, 0, 14460, 36, 1.836), "trent-556a2": (3900, 9100, 13300, 26, 2.474), "trent-970b": (2900, 8300, 12200, 24, 2.950)}
ENG["trent-xwb-97"] = ENG["xwb"]            # A350-1000: same fan and reference speeds; more thrust comes from higher N1
DET = [1, 1.0024, .9985, 1.0041]                                                                       # no two engines run at exactly the same speed
def strip(t): return re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*', lambda m: m.group(1) or "", t)
A = json.loads(strip(open(os.path.join(AC, "a350-900/sounds/sounds.json")).read()))
def vjet(d, pct):
    """jet velocity (m/s) of the deck, standing at sea level, at an indicated N1 (%)"""
    n = pct / 100 / d.get("n1_scale", 1); f = ge.tab(d["fan_pr"])(n); tau = 1 + (f ** .2857 - 1) / d["eta_fan"]; pr = max(1., .995 * f); return math.sqrt(2 * 1005 * ge.T0 * tau * max(0., 1 - pr ** -.2857)) * d["cv"]
def walk(j, f):
    if isinstance(j, dict): f(j); [walk(v, f) for v in list(j.values())]
    elif isinstance(j, list): [walk(v, f) for v in j]
def has(j, s): return s in json.dumps(j)
def make(t):
    F = json.load(open(os.path.join(AC, t, "fdm/fdm.json"))); P = json.load(open(os.path.join(HERE, "published.json")))[t] if os.path.exists(os.path.join(HERE, "published.json")) else {}
    pos = F.get("engines") or [[28.31, -10.5, -2.8], [28.31, 10.5, -2.8]]; n = len(pos); name = F["engine"].split("/")[-1].replace(".json", ""); r1, r2, r3, B, D = ENG[name]; X1, X2, X3, XB, XD = ENG["xwb"]; q = os.path.join(HERE, "engines", name + ".json"); deck = json.load(open(q if os.path.exists(q) else os.path.join(AC, t, "fdm/engines", name + ".json"))); L = LEN[t]; xs = L / 66.8
    tip = (XD * X1) / (D * r1); bpf = B * r1 / (XB * X1); area = 20 * math.log10(D / XD); two = r2 == 0; j = copy.deepcopy(A); ids = [str(i + 1) for i in range(n)]
    v = [[x, y * vjet(deck, x) / max(vjet(ge.X, x), 1)] for x, y in ([0, 0], [10, 25], [22, 62], [40, 118], [60, 186], [80, 258], [90, 292], [100, 325], [104, 338])]; v[1][1] = v[2][1] * 25 / 62; vj = [[x, round(y, 1)] for x, y in v]; vr = v[6][1] / 292       # at 10 % N1 the decks give no usable jet speed: same course as on the A350
    for e in j["shafts"]:
        k = e["name"][:2]
        if k in ("n1", "n2", "n3"):
            rpm = {"n1": r1, "n2": r2 or r3, "n3": r3}[k]; e["foreach"] = ids; e.pop("per", None); e["hz"]["factor"] = round(rpm / 6000, 5); e["per"] = {i: {"hz": {"prop": f"eng/{i}/{k}", "factor": round(rpm / 6000 * DET[q], 5)}} for q, i in enumerate(ids)}
    for s in j["sources"]:
        if s["name"] == "eng$": s["foreach"] = ids; s["per"] = {i: {"pos": pos[q]} for q, i in enumerate(ids)}
        elif s["name"] == "airframe": s["pos"] = [round(33 * xs, 1), 0, -2.5]
        elif s["name"] == "apu": s["pos"] = [round(L - .9, 1), 0, 1.6]
    j["ref_point"][0] = round(31.3 * xs, 1); mv = lambda T, k: [[round(x * k, 2), y] for x, y in T]
    keep = []
    for l in j["layers"] + j.get("events", []):
        nm = l["name"]
        if two and nm.startswith(("IPC whine b", "spool growl", "N2 hum")): continue                    # the CFM56 has two shafts: its core speed is N3 here, N2 on the screens
        if two and nm.startswith("IPC whine a"): l.update(name="booster whine $", shaft="n1-$", order=66); walk(l, lambda d: d.update(prop="eng/$/n1") if d.get("prop") == "eng/$/n2" else None)
        if l.get("foreach") == ["1", "2"]:
            l["foreach"] = ids
            if "per" in l:
                for q, i in enumerate(ids[2:]): p = copy.deepcopy(l["per"].get(ids[q % 2], {})); l["per"][i] = {**p, **({"seed": p["seed"] + 200} if "seed" in p else {})}
        fan = nm.startswith(("fan tones", "buzz-saw", "fan broadband")); jet = nm.startswith(("jet ", "core rumble", "light-off")) or nm.startswith("reverse")
        if l.get("blades") == XB:
            l["blades"] = B; k = B / XB; l["orders"] = int(round(l["orders"] * min(k, 1.25))); l["shape"] = [[max(1, round(o * k)) if o > 1 else 1, d] for o, d in l["shape"]]; l["shape"] = [q for i, q in enumerate(l["shape"]) if i == 0 or q[0] > l["shape"][i - 1][0]]
        if nm.startswith("loose blades"): l["rate"]["factor"] = round(B * r1 / 6000, 2)
        def f(d):
            if d.get("prop") == "eng/$/n1":
                if fan:
                    for k in ("db", "table"):
                        if k in d: d[k] = mv(d[k], tip)
                if "table" in d and len(d["table"]) == 9 and d["table"][7] == [100, 325]: d["table"] = vj
            if d.get("prop") == "@cam-x":
                for k in ("db", "table"):
                    if k in d: d[k] = [[round(x if x <= 6 else 6 + (x - 6) * (L - 6) / 60.8, 1), y] for x, y in d[k]]
            for k, u in list(d.items()):
                if isinstance(u, list) and u and all(isinstance(q, str) for q in u):
                    for pat in ("eng/%s/rev-pos", "eng/%s/n1", "eng/%s/fire-int"):
                        if pat % 1 in u and pat % 2 in u: u[:] = [q for q in u if q not in (pat % 1, pat % 2)] + [pat % i for i in ids]
                elif k == "max" and isinstance(u, list) and "eng/1/fire-int" in u: u[:] = [q for q in u if not (isinstance(q, str) and q.startswith("eng/"))] + [f"eng/{i}/fire-int" for i in ids]
        walk(l, f)
        for q in l.get("filters", []):                                                                 # pitch of the noise: fan noise with blade passing, jet noise with velocity / diameter
            k = bpf if nm.startswith("fan broadband") else vr * XD / D if jet and not nm.startswith("light-off") else 1
            if k != 1:
                if isinstance(q[1], dict) and "table" in q[1]: q[1]["table"] = [[a, round(b * k)] for a, b in q[1]["table"]]
                elif isinstance(q[1], (int, float)): q[1] = round(q[1] * k)
        if (fan or jet) and "out" in l: o = l["out"]; l["out"] = {"mul": [o, {"db": round(area, 1)}]}
        if nm == "elec hyd pump $" and F.get("family") in (330, 340, 345): l["foreach"] = ["green", "blue", "yellow"]; l["per"]["blue"] = {"hz": 379}
        keep.append(l)
    m = len(j["layers"]); drop = {id(l) for l in j["layers"]} - {id(l) for l in keep}; j["layers"] = [l for l in j["layers"] if id(l) not in drop]; j["files_from"] = "../a350-900/sounds"
    os.makedirs(os.path.join(AC, t, "sounds"), exist_ok=True); p = os.path.join(AC, t, "sounds/sounds.json"); open(p + ".new", "w").write("// written by aircraft/common/airbus/gen_sounds.py from the A350's definition: change that, not this\n" + json.dumps(j, indent=1)); os.replace(p + ".new", p)
    print(f"{t:9} {name:11} {n} engines, blade passing {B * r1 / 60:.0f} Hz at 100 % N1 (A350 {XB * X1 / 60:.0f}), buzz-saw from N1 {70 * tip:.0f} % (A350 70), jet {v[6][1]:.0f} m/s at 90 % ({vr:.2f} x), size {area:+.1f} dB, {len(j['layers'])} layers")
LEN = {"a330-300": 63.66, "a330-200": 58.82, "a330-900": 63.66, "a330-800": 58.82, "a340-300": 63.69, "a340-200": 59.42, "a340-600": 75.36, "a340-500": 67.93, "a380-800": 72.72, "a350-1000": 73.79}     # overall length, airport manuals
if __name__ == "__main__":
    for t in sys.argv[1:] or LEN: make(t)
