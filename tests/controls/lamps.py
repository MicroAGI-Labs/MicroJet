"""Lamps, flags and needles of a cockpit that never moved in a set of test runs:  lamps.py <type> <ranges file>
The file is written by the program with SKY_RANGES=<file> (one line per property: name, smallest, largest value; several runs append).
Every "visible" animation has a range [min, max] of its property in which it is lit; one that was never reached is listed."""
import json, sys
t, f = sys.argv[1:3]; r = {}
for l in dict.fromkeys(open(f)):
    p = l.split()
    if len(p) != 3: continue
    a, b = float(p[1]), float(p[2])
    if a > b: continue
    o = r.get(p[0], (1e30, -1e30)); r[p[0]] = (min(o[0], a), max(o[1], b))
never, always, still = {}, {}, set()
for a in json.load(open(f'aircraft/{t}/aircraft.json'))['animations']:
    p = a.get('prop')
    if isinstance(p, dict) and 'sum' in p:      # the lamp test is not counted: a lamp that only the test lights is one that never lit
        q = [(n, k) for n, k in p['sum'] if 'lights-test' not in n and 'lamp-test' not in n]; n_ = '+'.join(n for n, k in q); z = [(r.get(n, (0, 0)), k) for n, k in q]
        r[n_] = (sum(min(v[0] * k, v[1] * k) for v, k in z), sum(max(v[0] * k, v[1] * k) for v, k in z)); p = n_
    elif isinstance(p, dict): p = p.get('prop') or p.get('name')
    if not isinstance(p, str): continue
    lo, hi = r.get(p, (0, 0))
    if a['type'] == 'visible':
        x, y = a.get('min', .5), a.get('max', 1e9)
        if hi < x or lo > y: never.setdefault(p, []).append(a['node'])
    elif lo == hi: still.add(p)
print(f'{t}: {len(never)} lamp values never reached'); [print('  ', p, r.get(p, 'NOT SET'), ' '.join(n[:3])) for p, n in sorted(never.items())]
print(f'{len(still)} values of moving parts never moved:', ' '.join(sorted(still)))
