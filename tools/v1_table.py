"""V1/VR of the balanced field (engine failure: stopping distance = distance to 35 ft), flown by the flight model at sea level for every take-off flap setting:  v1_table.py <type> [--write]
--write puts it into aircraft/common/airbus/tune.json as "v1" ([weight t, lever 1, lever 2, lever 3], speeds.v1_ratio of fdm.json); then gen_fdm.py <type>. Run it after a change of drag, brakes, rotation or VR."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); t = sys.argv[1]; m = json.load(open(f"aircraft/{t}/fdm/fdm.json"))["mass"]; EXE = os.environ.get("FDM_TEST", "build/fdm/fdm_test")
W = [round(float(w), 1) for w in np.linspace(m["oew_kg"] * 1.15 / 1000, m["mtow_kg"] / 1000, 7)]
def row(w):
    o = subprocess.run(["nice", "-n", "12", EXE, f"--dir=aircraft/{t}", "--tofl-v1", "0", "0", str(w), str(w), "1"], capture_output=True, text=True).stdout
    return [w] + [round(min(1.0, float(a) / (float(b) - float(d))), 3) if float(b) > 0 else None for a, b, d in re.findall(r" v1 ([\d.]+) vr ([\d.]+) .* dv (\d+)", o)]      # against VR as the computers show it: without what was added for the climb gradient
with ThreadPoolExecutor(2) as p: T = list(p.map(row, W))
for i, r in enumerate(T):
    for c in (1, 2, 3):
        if r[c] is None: r[c] = T[i - 1][c]                                                      # too heavy for this setting: the ratio of the last weight that works
[print(t, *r) for r in T]
if "--write" in sys.argv: p = "aircraft/common/airbus/tune.json"; J = json.load(open(p)); J[t]["v1"] = T; open(p, "w").write(re.sub(r"\[\s*([\d.,\s]+?)\s*\]", lambda m: "[" + re.sub(r"\s+", " ", m[1]) + "]", json.dumps(J, indent=1)) + "\n")
