#!/usr/bin/env python3
"""Ground effect and damage tables of the Boeing types from their own vortex lattice: the calculations of ../airbus/gen_lattice.py with the shapes and the tail arrangement of vlm_boeing.py.
usage: gen_lattice.py [types]     writes ground/<type>.json and damage/<type>.json, which gen_fdm.py picks up (needed once per shape)"""
import importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AIR = os.path.normpath(os.path.join(HERE, "../airbus"))
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
vb = load("vlm_boeing", os.path.join(HERE, "vlm_boeing.py")); sys.path.insert(0, AIR); gl = load("air_lattice", os.path.join(AIR, "gen_lattice.py")); sp = load("bo_specs", os.path.join(HERE, "specs.py")); gl.KGL = sp.KGL
if __name__ == "__main__":
    for k in ("ground", "damage"): os.makedirs(os.path.join(HERE, k), exist_ok=True)
    for t in sys.argv[1:] or list(sp.SPEC):
        L = vb.Lattice(t); g = gl.ground(L); json.dump(g, open(os.path.join(HERE, "ground", t + ".json"), "w")); d = gl.damage(L, sp.SPEC[t]); json.dump(d, open(os.path.join(HERE, "damage", t + ".json"), "w")); q = d["strips"]
        print(t, "lift x near ground", g["lift"][0], "pitch", g["cm"][0], "ind", g["ind"][:3], "| wing cut", d["wing_cut"][2], "stab", d["stab"], "fin", d["fin_cut"][0], "| flap in/out", d["flap_in"], d["flap_out"], "| sum of strips add %.1f (S/2 %.1f)" % (sum(q["add"]), L.S / 2), flush=True)
