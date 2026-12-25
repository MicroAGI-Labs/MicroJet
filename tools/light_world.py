#!/usr/bin/env python3
"""The light scenery for iPad and iPhone, cut out of the small one (tools/pack_world.sh) without packing photos or heights again: airports and runways keep every detail,
the finer levels end the sooner the further away the next airport is, and far from airports only large buildings stay.
usage: tools/light_world.py data/world_pad data/world_ipad [factor for the distances, 1; for a phone .5]"""
import ctypes, json, os, shutil, struct, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
S, D = sys.argv[1:3]; K = float(sys.argv[3]) if len(sys.argv) > 3 else 1
PHOTO = {0: 9e9, 1: 9e9, 2: 2, 3: 4, 4: 8}                          # km to the next airport up to which a level is kept (levels 0 and 1 exist only at airports); coarser ones everywhere
GROUND = {3: 2, 4: 4, 5: 10}; HOUSES = ((3, 28, 15), (12, 45, 22))      # houses: from this distance only buildings longer or higher than so many metres
if os.path.abspath(D) in map(os.path.abspath, (S, 'data/world', 'data/world_pad', 'data/world_start')): sys.exit('choose another target folder')
b = open(S + '/index.bin', 'rb').read(); nf, nt = struct.unpack_from('<II', b); o = 8; names = []
for _ in range(nf): l, = struct.unpack_from('<I', b, o); names.append(b[o + 4:o + 4 + l].decode()); o += 4 + l
T = np.dtype([('t', 'u1'), ('L', 'u1'), ('f', '<u2'), ('x', '<u4'), ('y', '<u4'), ('s', '<u4'), ('o', '<u8')]); r = np.frombuffer(b, T, nt, o)
s = 51.2 * 2.0 ** r['L']; e = (r['x'] + .5) * s; n = (r['y'] + .5) * s; d = np.full(nt, 1e12)
z = (r['t'] == 0) & (r['L'] == 0); sq, c = np.unique(np.stack([r['x'][z] >> 4, r['y'][z] >> 4], 1), axis=0, return_counts=True); P = [((x + .5) * 819.2, (y + .5) * 819.2) for x, y in sq[c >= 8]]
for a in json.load(open(S + '/nav.json'))['airports']:               # every runway, also those without the finest photos: a point every 400 m
    for w in a['runways']:
        q = w['ends'][0]; k = int(w['length_m'] // 400) + 2; P += [(q['e'] + (q['end_e'] - q['e']) * i / (k - 1) - 2030569.6, q['n'] + (q['end_n'] - q['n']) * i / (k - 1) - 141139.2) for i in range(k)]
for px, py in P: d = np.minimum(d, np.hypot(np.maximum(0, abs(px - e) - s / 2), np.maximum(0, abs(py - n) - s / 2)))
d /= 1000 * K; keep = np.ones(nt, bool)
for t, lim in ((0, PHOTO), (1, GROUND)):
    for L, km in lim.items(): keep &= ~((r['t'] == t) & (r['L'] == L) & (d > km))
lib = ctypes.CDLL('/usr/lib/libcompression.dylib')
for f in (lib.compression_encode_buffer, lib.compression_decode_buffer): f.restype = ctypes.c_size_t; f.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_int]
def large(p, long, high):
    """only buildings longer or higher than this; the faces of one building follow each other and share its number"""
    m, = struct.unpack_from('<I', p, 32); w = np.empty(m * 20, np.uint8)
    if lib.compression_decode_buffer(w.ctypes.data, m * 20, p[36:], len(p) - 36, None, 0x306) != m * 20: raise SystemExit('a building tile cannot be read')
    v = w.reshape(20, m).T.copy(); q = np.frombuffer(v.tobytes(), np.dtype([('x', '<i2'), ('y', '<i2'), ('z', '<u2'), ('kind', 'u1'), ('seed', 'u1'), ('r', 'V12')]))
    tri = m // 3; sd = q['seed'][:tri * 3:3]; st = np.flatnonzero(np.r_[True, sd[1:] != sd[:-1]]) if tri else np.zeros(0, int)
    if not len(st): return b''
    lo = lambda a: np.minimum.reduceat(a[:tri * 3].astype(int), st * 3); hi = lambda a: np.maximum.reduceat(a[:tri * 3].astype(int), st * 3)
    big = (np.maximum(hi(q['x']) - lo(q['x']), hi(q['y']) - lo(q['y'])) > long * 32) | (hi(q['z']) - lo(q['z']) > high * 10)
    g = np.repeat(np.repeat(big, np.diff(np.r_[st, tri])), 3); u = v[:tri * 3][g]
    if not len(u): return b''
    raw = u.T.tobytes(); out = np.empty(len(raw) + len(raw) // 8 + 4096, np.uint8); k = lib.compression_encode_buffer(out.ctypes.data, len(out), raw, len(raw), None, 0x306)
    return p[:4] + struct.pack('<I', len(u)) + p[8:32] + struct.pack('<I', len(u)) + out[:k].tobytes()
fd = [os.open(f'{S}/pak/{x}', os.O_RDONLY) for x in names]
q = r[keep]; dq = d[keep]; order = np.lexsort((q['o'], q['f'])); shutil.rmtree(D, ignore_errors=True); os.makedirs(D + '/pak')
g = r[(r['t'] == 1) & (r['L'] == 4) & ~keep]                            # the highest point of every ground tile that is left out: route planning keeps its exact terrain clearance
with open(D + '/peaks.bin', 'wb') as w: w.write(b''.join(struct.pack('<II', int(x['x']), int(x['y'])) + os.pread(fd[x['f']], 4, int(x['o']) + 12) for x in g))
def piece(i): x = q[i]; p = os.pread(fd[x['f']], int(x['s']), int(x['o'])); assert len(p) == x['s']; h = [w[1:] for w in HOUSES if dq[i] > w[0]] if x['t'] == 2 else []; return large(p, *h[-1]) if h else p
new = q.copy(); ok = np.ones(len(q), bool); k = 0; at = 0; out = open(f'{D}/pak/l000.pak', 'wb')
with ThreadPoolExecutor(6) as ex:
    for a in range(0, len(order), 4096):
        part = order[a:a + 4096]
        for i, p in zip(part, ex.map(piece, part)):
            if not p: ok[i] = False; continue
            if at > 5e8: out.close(); k += 1; at = 0; out = open(f'{D}/pak/l{k:03d}.pak', 'wb')
            pad = -at % 16; out.write(b'\0' * pad + p); at += pad; new['f'][i] = k; new['o'][i] = at; new['s'][i] = len(p); at += len(p)
out.close(); new = new[ok]
with open(D + '/index.bin', 'wb') as w:
    w.write(struct.pack('<II', k + 1, len(new)))
    for i in range(k + 1): m = f'l{i:03d}.pak'.encode(); w.write(struct.pack('<I', len(m)) + m)
    w.write(new.tobytes())
for f in os.listdir(S):
    if f in ('pak', 'index.bin', '.cleaned'): continue
    (shutil.copytree if os.path.isdir(f'{S}/{f}') else shutil.copy)(f'{S}/{f}', f'{D}/{f}')
print(f'{len(new)} of {nt} pieces, {r["s"].sum() / 1e9:.2f} GB -> {new["s"].sum() / 1e9:.2f} GB')
for t in np.unique(new['t']): print('  ' + ('photos', 'ground', 'buildings', 'lights')[t], ' '.join(f'L{L}:{new["s"][(new["t"] == t) & (new["L"] == L)].sum() / 1e6:.0f}' for L in np.unique(new['L'][new['t'] == t])), 'MB')
