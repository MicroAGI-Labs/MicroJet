#!/usr/bin/env python3
"""Cuts a smaller scenery out of a packed one, without packing anything again: fine detail only around some places, the rest as seen from high up.
usage: tools/cut_world.py data/world_pad data/world_start 2684290,1257708,25 2496900,1121500,25      (Swiss coordinates and km)"""
import os, shutil, struct, sys
import numpy as np
S, D = sys.argv[1:3]; A = [tuple(map(float, a.split(','))) for a in sys.argv[3:]]
b = open(S + '/index.bin', 'rb').read(); nf, nt = struct.unpack_from('<II', b); o = 8; names = []
for _ in range(nf): l, = struct.unpack_from('<I', b, o); names.append(b[o + 4:o + 4 + l].decode()); o += 4 + l
T = np.dtype([('t', 'u1'), ('L', 'u1'), ('f', '<u2'), ('x', '<u4'), ('y', '<u4'), ('s', '<u4'), ('o', '<u8')]); r = np.frombuffer(b, T, nt, o)
s = 51.2 * 2.0 ** r['L']; e = (r['x'] + .5) * s + 2030569.6; n = (r['y'] + .5) * s + 141139.2
keep = (r['t'] == 3) | ((r['t'] < 2) & (r['L'] >= 6))
for a in A: keep |= np.hypot(e - a[0], n - a[1]) < a[2] * 1000 + s * .71
q = r[keep].copy(); src = np.lexsort((q['o'], q['f'])); q = q[src]
shutil.rmtree(D, ignore_errors=True); os.makedirs(D + '/pak'); new = q.copy(); F = {}; out = None; k = -1; at = 0
for i, x in enumerate(q):
    if out is None or at > 1.4e9: k += 1; out = open(f'{D}/pak/p{k:03d}.pak', 'wb'); at = 0
    f = F.setdefault(int(x['f']), None) or F.__setitem__(int(x['f']), open(f'{S}/pak/{names[x["f"]]}', 'rb')) or F[int(x['f'])]
    f.seek(int(x['o'])); d = f.read(int(x['s'])); assert len(d) == x['s']; pad = -at % 16; out.write(b'\0' * pad); at += pad; new['f'][i] = k; new['o'][i] = at; out.write(d); at += len(d)
out.close(); back = np.empty(len(src), int); back[src] = np.arange(len(src)); new = new[back]                       # the order of the index stays
with open(D + '/index.bin', 'wb') as w:
    w.write(struct.pack('<II', k + 1, len(new)))
    for i in range(k + 1): m = f'p{i:03d}.pak'.encode(); w.write(struct.pack('<I', len(m)) + m)
    w.write(new.tobytes())
for f in os.listdir(S):
    if f in ('pak', 'index.bin', '.cleaned'): continue
    (shutil.copytree if os.path.isdir(f'{S}/{f}') else shutil.copy)(f'{S}/{f}', f'{D}/{f}')
print(f'{len(new)} of {nt} pieces, {new["s"].sum() / 1e9:.2f} GB')
for t in np.unique(new['t']): print('  type', t, ' '.join(f'L{L}:{new["s"][(new["t"] == t) & (new["L"] == L)].sum() / 1e6:.0f}' for L in np.unique(new['L'][new['t'] == t])), 'MB')
