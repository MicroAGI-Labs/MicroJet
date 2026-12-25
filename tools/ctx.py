"""tools/ctx.py <regex> [-n matches per file] [-w characters] files...: matches with their surroundings, for files with very long lines"""
import sys, re
a = sys.argv[1:]; n, w = 4, 150
if "-n" in a: i = a.index("-n"); n = int(a[i + 1]); del a[i:i + 2]
if "-w" in a: i = a.index("-w"); w = int(a[i + 1]); del a[i:i + 2]
for f in a[1:]:
    k = 0
    for ln, l in enumerate(open(f, errors="ignore"), 1):
        for m in re.finditer(a[0], l):
            if k < n: print(f"{f.split('/')[-1]}:{ln}: …{l[max(0, m.start() - w):m.end() + w].strip()}…")
            k += 1
