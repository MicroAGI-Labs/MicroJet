#!/usr/bin/env python3
"""A Boeing type without its models, for flights without graphics (tools/norun.sh): tools/flyable.py b727-200 b727 -> aircraft/zz-b727-200; remove the folder when the real one is packaged"""
import json, os, sys
t, suite = sys.argv[1:3]; d = f"aircraft/zz-{t}"; os.makedirs(d, exist_ok=True); a = json.load(open("aircraft/b737-800/aircraft.json")); f = json.load(open(f"aircraft/{t}/fdm/fdm.json"))
if not os.path.lexists(d + "/fdm"): os.symlink(f"../{t}/fdm", d + "/fdm")
if not os.path.lexists(d + "/sounds") and os.path.isdir(f"aircraft/b737-800/sounds"): os.symlink("../b737-800/sounds", d + "/sounds")
a.update(id=f"zz-{t}", name=t, fdm=f); a["displays"]["suite"] = suite
for m in a["models"]: m["file"] = m["file"] if m["file"].startswith("..") else "../b737-800/" + m["file"]
a["proxy"] = "../b737-800/" + a["proxy"]; json.dump(a, open(d + "/aircraft.json", "w")); print(d, "family", f.get("family"), "suite", suite)
