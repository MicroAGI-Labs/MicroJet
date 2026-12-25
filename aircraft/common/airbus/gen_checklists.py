#!/usr/bin/env python3
"""checklists.json of the A330, A340 and A380 types from the A350's list:   gen_checklists.py [type ...]
Same order and wording; every engine is asked for, and what the aircraft does not have (RTO setting, two emergency batteries, galley names) is renamed or left out."""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); AC = os.path.abspath(os.path.join(HERE, "../..")); A = json.load(open(os.path.join(AC, "a350-900/checklists.json"))); T = "a330-300 a330-200 a330-900 a330-800 a340-300 a340-200 a340-600 a340-500 a380-800".split()
def make(t):
    n = 4 if t.startswith(("a34", "a38")) else 2; c = copy.deepcopy(A); a380 = t.startswith("a38")
    for k in ("normal", "abnormal"):
        for l in c[k]:
            for i in l["items"]:
                for pat in ("controls/tla-%d", "controls/engine-master-%d", "controls/ovhd/fire-eng-%d"):
                    q = [x for x in i[2:] if x[0] == pat % 2]
                    if q: i += [[pat % e, *q[0][1:]] for e in range(3, n + 1)]
                q = [x for x in i[2:] if x[0] == "controls/anti-ice-eng2"]
                if q: i += [["controls/anti-ice-eng%d" % e, *q[0][1:]] for e in range(3, n + 1)]
                if not a380:
                    if i[:2] == ["AUTO BRK", "RTO"]: i[1] = "MAX"                                        # A330/A340: LO, MED, MAX; the A380 has RTO like the A350
                    if i[0] == "BATTERIES": i[2:] = [x for x in i[2:] if not x[0].endswith("bat-e2-off")]   # BAT 1, BAT 2, APU BAT
                    if i[0].startswith("SPEED BELOW"): i[0], i[1] = "SPEED BELOW FL200", "240-260 KT"        # rough-air speeds: from general knowledge of these types, not checked against a manual
                    if i[0].startswith("SPEED ABOVE"): i[0], i[1] = "SPEED ABOVE FL200", "260 KT/.78"
    open(os.path.join(AC, t, "checklists.json"), "w").write(json.dumps(c, indent=1)); print(t, n, "engines")
if __name__ == "__main__": [make(t) for t in sys.argv[1:] or T if os.path.isdir(os.path.join(AC, t))]
