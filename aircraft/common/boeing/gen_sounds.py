#!/usr/bin/env python3
"""Sound definition (sounds/sounds.json) of the Boeing types:   gen_sounds.py [type ...]     needs aircraft/<type>/fdm/fdm.json (engine positions, engine deck, family); a type without it is skipped.
Engines, airflow, wheels and cabin come from the A350's definition with the rules of aircraft/common/airbus/gen_sounds.py (imported, unchanged): rotor speeds, fan blades, fan diameter, jet velocity of the type's own deck.
What is different on a Boeing is written here: the warning tones (aircraft/common/boeing/sounds, made by tools/audio/build_boeing.py, measured: see SOURCES.md there) and which property starts them, a man's voice for the ground
proximity calls, no detents in the thrust levers, the loud thin jet of the 727's JT8D and its engines far behind the flight deck, no bleed air on the 787."""
import importlib.util, json, math, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.abspath(os.path.join(HERE, "../.."))
def airbus():
    s = importlib.util.spec_from_file_location("airbus_gen_sounds", os.path.join(AC, "common/airbus/gen_sounds.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
G = airbus()
# rpm at 100 % (N1, N2 = middle shaft or 0, core), fan blades, fan diameter (m).  Speeds and diameters: gen_engine.py here (certificates); JT8D core 12250 rpm: FAA engine data sheet of the JT8D family.
# Fan blades: CFM56-7B 24, CF6-80C2 38, GE90-115B 22, GEnx-1B 18 found in print (SOURCES.md); RB211-535E4 22 and JT8D 27: no document found, ESTIMATE
G.ENG.update({"cfm56-7b26": (5175, 0, 14460, 24, 1.549), "cf6-80c2b1f": (3280, 0, 9827, 38, 2.362), "cf6-80c2b6f": (3280, 0, 9827, 38, 2.362), "rb211-535e4": (4500, 7000, 10611, 22, 1.882), "ge90-115b": (2355, 0, 9332, 22, 3.251), "genx-1b74": (2560, 0, 11377, 18, 2.822), "jt8d-15": (8600, 0, 12250, 27, 1.03)})
G.LEN.update({"b727-200": 46.68, "b737-800": 39.47, "b747-400": 70.67, "b757-200": 47.32, "b767-300er": 54.94, "b777-300er": 73.86, "b787-9": 62.81})      # overall length, airport manuals
TYPES = ["b727-200", "b737-800", "b747-400", "b757-200", "b767-300er", "b777-300er", "b787-9"]
W = "../../common/boeing/sounds/"                                                                      # seen from aircraft/<type>/sounds
NOT = lambda *p: {"of": {"max": list(p)}, "table": [[0, 1], [.5, 0]]}
AND = lambda *p: {"mul": list(p)}

# ---- warnings.  Real warning units let the shaker (a motor on the column) sound together with everything; bell, clacker and horn of the 727 and 737 are separate devices too.  One electric horn does both horn patterns there: take-off / cabin altitude first.
# On the types with a message screen one loudspeaker computer sounds the bell before the siren (the flight model already leaves warn/siren off under warn/bell) and keeps quiet under PULL UP.
# warn/siren covers the disconnected autopilot as well; only when nothing else holds it on is it the wailer (757, 767: the same two-tone siren for everything).
def gates(fam, eicas):
    g = lambda name, f, db, on, gap=0: {"name": name, "file": W + f + ".wav", "db": db, **({"gap": gap} if gap else {}), "on": on}
    old = [g("stick shaker", "shaker_737", -4, "warn/shaker")]
    if fam in ("727", "737"):
        old += [g("overspeed clacker", "clacker_" + fam, 0 if fam == "737" else 2, "warn/clacker"), g("take-off and cabin altitude horn", "horn_to_" + fam, -2 if fam == "737" else -6, "warn/to-horn"), g("landing gear horn", "horn_gear_" + fam, -6 if fam == "737" else -8.5, AND("warn/gear-horn", NOT("warn/to-horn"))), g("fire bell", "bell_" + fam, 0 if fam == "737" else -3.5, "warn/bell")]
        if fam == "737": old.append(g("autopilot disconnect wailer", "wailer_737", -4, "warn/wailer"))
        return old
    pre = fam in ("757", "767"); s = "siren_757" if pre else "siren_787" if fam == "787" else "siren_eicas"; w = "wailer_787" if fam == "787" else "wailer_eicas"; other = ("warn/config", "warn/gear-not-down", "warn/overspeed", "b/lt/cabin-alt"); quiet = NOT("warn/pull-up", "warn/bell")
    out = [g("stick shaker", "shaker_wide", -4, "warn/shaker"), g("fire bell", "bell_757" if pre else "bell_747" if fam == "747" else "bell_eicas", -2, "warn/bell", 9.1 if pre else 2.7 if fam == "747" else 2.9)]
    if pre: return out + [g("warning siren", s, -3, AND("warn/siren", quiet))]
    return out + [g("warning siren", s, -7.5 if fam != "787" else -6, AND("warn/siren", {"max": list(other)}, quiet)), g("autopilot disconnect wailer", w, -5, AND("warn/siren", NOT(*other), quiet))]
def tones(fam, eicas):
    e = lambda name, on, f, db, **k: {"name": name, "on": on, "files": [f if "/" in f or f.startswith("chime") else W + f + ".wav"], "in": {"db": db}, "warn": True, "pitch_rand": 0, **k}
    out = [e("flight deck call", {"counter": "ui/call-seq"}, "chime_hilo.wav", -9), e("datalink message waiting", {"rise": "atc/ring"}, "chime_hilo.wav", -9, min_gap=2)]
    if fam in ("727", "737"):
        out.append(e("altitude alert, leaving", {"rise": "@alt-alert"}, "alt_alert_" + fam, -7, min_gap=2, group=3))
        if fam == "727": out.append(e("altitude alert, approaching", {"counter": "@alt-alert-seq"}, "alt_alert_727", -7, min_gap=3, group=3))
        return out
    b = "beeper_757" if fam in ("757", "767") else "beeper_eicas"; d = -3 if b == "beeper_757" else -6
    return out + [e("caution beeper", {"counter": "warn/beeper"}, b, d, min_gap=1, group=3), e("altitude alert", {"rise": "@alt-alert"}, b, d, min_gap=1, group=3)]
# the callouts the flight model really sends for a Boeing (Systems.cpp, BoeingSystems.cpp, Traffic.mm)
CALLS = ["2500", "1000", "500", "400", "300", "200", "100", "50", "40", "30", "20", "10", "5", "V1", "ROTATE", "SINK RATE", "PULL UP", "TERRAIN", "TERRAIN AHEAD", "BANK ANGLE", "DONT SINK", "TOO LOW GEAR", "TOO LOW FLAPS", "TOO LOW TERRAIN", "GLIDESLOPE", "WINDSHEAR", "WINDSHEAR AHEAD", "GO AROUND WINDSHEAR AHEAD", "TRAFFIC TRAFFIC"]
DROP = ("single chime", "autopilot disconnect", "approach capability", "altitude alert", "cabin call buzzer", "datalink message", "thrust detent")

def boeing(j, t, F):
    b = F["systems"]["boeing"]; fam, eicas = b["family"], b["eicas"]; have = {e["name"].split(" $")[0] for e in j["events"]}
    for d in DROP: assert any(n.startswith(d) for n in have), f"the A350's definition has no event '{d}' any more: look here"
    j["events"] = [e for e in j["events"] if not e["name"].startswith(DROP)] + tones(fam, eicas); j["gates"] = gates(fam, eicas)
    v = j["voices"]; v["map"] = {c: v["map"][c] for c in CALLS}; v["dir"] = v["alt_dir"] = "voice_male"; v.pop("suppress", None); v["silent"] = ["CONFIG", "STALL", "RETARD", "PITCH PITCH", "SPEED SPEED SPEED"]
    for c, f in (("MINIMUMS", "minimums"), ("APPROACHING MINIMUMS", "approaching_minimums")): v["map"][c] = f"../../../common/boeing/sounds/voice/{f}.wav"
    if b.get("airspeed_low") and fam == "737": v["map"]["AIRSPEED LOW"] = "../../../common/boeing/sounds/voice/airspeed_low.wav"      # seen from aircraft/a350-900/sounds/voice_male
    def low(d):                                                                                        # the decks give no usable jet speed at 10 % N1: same course as on the A350
        T = d.get("table")
        if d.get("prop") == "eng/$/n1" and T and len(T) == 9 and T[1][0] == 10: T[1][1] = round(T[2][1] * 25 / 62, 1)
    G.walk(j["layers"], low); cab = lambda front, back: {"prop": "@cabin", "db": [[0, front], [1, back]]}
    if fam in ("727", "737"):                                                                          # the wheels beside the thrust levers run up in about two seconds
        j["layers"].append({"name": "trim wheels", "type": "loop", "file": W + "trim_737.wav", "in": {"mul": [{"prop": "warn/trim-clack", "lag": [.08, .10]}, cab(-24, -60)]}, "pitch": {"prop": "warn/trim-clack", "table": [[0, .75], [1, 1]], "lag": [1.2, .3]}})
    keys = {"727": ("b/x/comm-test-1", "b/x/comm-test-2"), "737": ("b/x/comm-test-1", "b/x/comm-test-2"), "757": ("b/x/com-test-l", "b/x/com-test-c", "b/x/com-test-r"), "767": ("b/x/com-test-l", "b/x/com-test-c", "b/x/com-test-r")}.get(fam)
    if keys: j["layers"].append({"name": "radio test", "type": "noise", "filters": [["hp", 420, .8], ["bp", 1500, .35], ["lp1", 2700]], "in": {"mul": [{"of": {"max": list(keys)}, "lag": [.01, .02]}, "sys/elec/dc", cab(-27, -60)]}})      # COMM TEST opens the squelch: the noise of an empty channel
    if fam == "787": j["layers"] = [l for l in j["layers"] if not l["name"].startswith(("starter air", "starter turbine", "bleed valves"))]                          # electric starters, no bleed air
    if fam == "727": jt8d(j, F)
    return j
def jt8d(j, F):
    """low bypass: the jet is thin and fast, so it is loud, high and crackles; the small fan is a whine behind it.  The engines sit 30 m behind the pilots: there the wind is what they hear"""
    far = {"prop": "@cam-x", "db": [[3, -16], [15, -9], [28, -2], [36, 0]]}; keep = []
    for l in j["layers"]:
        n = l["name"]
        if n.startswith(("jet mixing", "jet lumps")):                                                  # the A350's curves end at 330 m/s; from there on 90 log v (jet noise grows with the eighth power of the speed and more when it is hot): ESTIMATE
            def ext(d):
                if isinstance(d.get("db"), list) and d["db"][-1][0] == 330: d["db"] += [[v, round(d["db"][-1][1] + 90 * math.log10(v / 330), 1)] for v in (380, 430, 480)]
            G.walk(l, ext)
        if n.startswith(("fan tones", "buzz-saw", "fan broadband")): l["out"]["mul"].append({"db": -5 if "aft" in n else -2})                                       # mixed exhaust in one long duct
        if n.startswith(("N1 rumble inside", "N3 hum inside", "start rumble inside", "starter air inside")): l["in"]["mul"].append(far)
        keep.append(l)
    j["layers"] = keep; m = next(l for l in keep if l["name"].startswith("jet mixing")); cr = {**{k: m[k] for k in ("foreach", "type", "to")}, "name": "jet crackle $", "filters": [["hp", 350, .6], ["bp", 1100, .5], ["lp1", 5000]], "mod": [7, 28], "out": {"of": {"add": [{"prop": "eng/$/n1", "table": vel(m)}, {"prop": "vel/tas-kt", "factor": -.34}]}, "db": [[250, -100], [300, -44], [360, -27], [420, -19], [480, -14]]}}
    keep.insert(keep.index(m) + 1, cr)
    for s in j["sources"]:
        if s["name"] == "eng$":
            for c in s["channels"]: c["in_gain"] = {"mul": [c["in_gain"], far]} if "@cam-x" not in json.dumps(c["in_gain"]) else {"prop": "@cam-x", "db": [[3, -30], [15, -20], [28, -8], [36, -2]]}
        elif s["name"] == "apu": a = F["gear"]["main"]["axle_extended"]; s["pos"] = [round(a[0], 1), 0, -1.2]                                                          # between the main wheel wells
def vel(m):
    r = []; G.walk(m, lambda d: r.append(d["table"]) if d.get("prop") == "eng/$/n1" and len(d.get("table", [])) == 9 else None); return r[0]

def make(t):
    p = os.path.join(AC, t, "fdm/fdm.json")
    if not os.path.exists(p): print(f"{t}: no fdm/fdm.json yet, skipped"); return False
    with tempfile.TemporaryDirectory() as tmp:                                                         # the Airbus script writes next to the fdm folder: let it do that in a folder of its own
        os.makedirs(os.path.join(tmp, t)); os.symlink(os.path.join(AC, t, "fdm"), os.path.join(tmp, t, "fdm")); G.AC, G.HERE = tmp, HERE; G.make(t); j = json.loads(G.strip(open(os.path.join(tmp, t, "sounds/sounds.json")).read()))
    j = boeing(j, t, json.load(open(p))); o = os.path.join(AC, t, "sounds/sounds.json"); miss = [f for f in files(j) if not found(t, f)]
    if miss: raise SystemExit(f"{t}: files missing: {miss}")
    os.makedirs(os.path.dirname(o), exist_ok=True); open(o + ".new", "w").write("// written by aircraft/common/boeing/gen_sounds.py from the A350's definition: change that, not this\n" + json.dumps(j, indent=1)); os.replace(o + ".new", o); return True
def files(j):
    r = []; G.walk({k: j[k] for k in ("layers", "events", "gates")}, lambda d: r.extend(([d["file"]] if isinstance(d.get("file"), str) else []) + (d["files"] if isinstance(d.get("files"), list) else []) + ([f for l in d["by"].values() for f in l] if "by" in d else [])))
    return sorted(set(r)) + [j["voices"]["dir"] + "/" + f for f in j["voices"]["map"].values()]
def found(t, f): return any(os.path.exists(os.path.join(AC, d, f)) for d in (f"{t}/sounds", "a350-900/sounds", "common/sounds"))
if __name__ == "__main__":
    for t in sys.argv[1:] or TYPES: make(t)
