#!/usr/bin/env python3
"""The very small scenery for a phone, cut out of data/world_pad (tools/pack_world.sh): runways, taxiways and stands stay sharp, everything else gets coarse quickly with the distance.
With -m the medium one for iPad and Mac (data/world_mid): the same idea with everything kept much further out.
usage: tools/phone_world.py [-m] [data/world_pad] [data/world_phone] [-n: only say how large it gets]"""
import ctypes, json, os, shutil, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
a = [x for x in sys.argv[1:] if x not in ('-n', '-m')]; DRY, MID = '-n' in sys.argv, '-m' in sys.argv; S = a[0] if a else 'data/world_pad'; D = a[1] if len(a) > 1 else 'data/world_mid' if MID else 'data/world_phone'
if os.path.abspath(D) in map(os.path.abspath, (S, 'data/world', 'data/world_pad', 'data/world_ipad', 'data/world_start')): sys.exit('choose another target folder')
ALL = 1e12
# metres up to which a level is kept: from runways an airliner can use, from taxiways and stands, from the other (small) runways; then the quality of the photo.  A point is .1 m at level 0, twice that at each further one
PHOTO = {0: (45, 0, 0, .60), 1: (150, 60, 0, .50), 2: (500, 200, 60, .40), 3: (1200, 600, 200, .33), 4: (2500, 1500, 500, .30), 5: (5000, 0, 1200, .27), 6: (15000, 0, 3000, .25), 7: (60000, 0, 0, .25)}
FAR = .30                                                                # photos of level 8 and coarser: everywhere
GROUND = {3: (90, 60, 0, 0, 0), 4: (500, 200, 100, .05, 8), 5: (1800, 0, 400, .1, 8), 6: (6000, 0, 1200, .4, 32), 7: (22000, 0, 3000, 1, 32)}   # the same for heights; then steps of height (m) and of tree height (1/4 m); 0: exact, wheels touch it
GFAR = (1.5, 64); HOUSES = ((0, 16, 8), (500, 30, 12), (1500, 55, 22), (3000, 100, 40)); HOUSES_END = 7000    # beyond so many metres only buildings longer or higher than this; then none
if MID:                                                                  # quality or step 0: the piece stays as it is
    PHOTO = {0: (400, 200, 60, 0), 1: (900, 400, 150, 0), 2: (2000, 800, 400, .5), 3: (3500, 1500, 1000, .42), 4: (8000, 0, 2500, .38), 5: (18000, 0, 6000, .34), 6: (ALL, 0, 0, .3), 7: (ALL, 0, 0, .3)}; FAR = 0
    GROUND = {3: (400, 200, 60, 0, 0), 4: (2000, 800, 400, .05, 8), 5: (6000, 0, 2000, .1, 8), 6: (20000, 0, 8000, .3, 16), 7: (ALL, 0, 0, .5, 32)}; GFAR = (0, 0)
    HOUSES = ((0, 0, 0), (1500, 16, 8), (3500, 30, 12), (7000, 50, 24)); HOUSES_END = 14000
b = open(S + '/index.bin', 'rb').read(); nf, nt = struct.unpack_from('<II', b); o = 8; names = []
for _ in range(nf): l, = struct.unpack_from('<I', b, o); names.append(b[o + 4:o + 4 + l].decode()); o += 4 + l
T = np.dtype([('t', 'u1'), ('L', 'u1'), ('f', '<u2'), ('x', '<u4'), ('y', '<u4'), ('s', '<u4'), ('o', '<u8')]); r = np.frombuffer(b, T, nt, o)
s = 51.2 * 2.0 ** r['L']; e = (r['x'] + .5) * s; n = (r['y'] + .5) * s
big, small, taxi = [], [], []; OE, ON = 2030569.6, 141139.2
for p in json.load(open(S + '/nav.json'))['airports']:
    use = max(w['length_m'] for w in p['runways']) >= 1500
    for w in p['runways']:
        q = w['ends'][0]; k = int(w['length_m'] // 40) + 2; (big if use else small).extend((q['e'] + (q['end_e'] - q['e']) * i / (k - 1) - OE, q['n'] + (q['end_n'] - q['n']) * i / (k - 1) - ON) for i in range(k))
seen = set()
for p in json.load(open(S + '/taxi.json')).values():
    for x in p['nodes']:
        k = (round(x[0] / 40), round(x[1] / 40))
        if k not in seen: seen.add(k); taxi.append((x[0] - OE, x[1] - ON))
def dist(P):
    """distance of every piece to the nearest of these points, metres"""
    d = np.full(nt, ALL); P = np.array(P); cell = np.unique((P // 4000).astype(int), axis=0)
    fine = r['L'] <= 7
    for cx, cy in cell:                                                  # near pieces exactly, far ones by the 4 km square of the points
        q = P[(P[:, 0] // 4000 == cx) & (P[:, 1] // 4000 == cy)]; x0, y0 = q.min(0); x1, y1 = q.max(0)
        far = np.hypot(np.maximum(0, np.maximum(x0 - e - s / 2, e - s / 2 - x1)), np.maximum(0, np.maximum(y0 - n - s / 2, n - s / 2 - y1))); m = fine & (far < 10000) & (far < d); d = np.where(m | (far >= d), d, far)
        i = np.flatnonzero(m); best = d[i]
        for px, py in q: best = np.minimum(best, np.hypot(np.maximum(0, abs(px - e[i]) - s[i] / 2), np.maximum(0, abs(py - n[i]) - s[i] / 2)))
        d[i] = best
    return d
db, dt, ds = dist(big), dist(taxi), dist(small); L = r['L']; t = r['t']; keep = np.zeros(nt, bool)
for kind, table in ((0, PHOTO), (1, GROUND)):
    for lv, c in table.items(): keep |= (t == kind) & (L == lv) & ((db <= c[0]) | ((dt <= c[1]) & (c[1] > 0)) | ((ds <= c[2]) & (c[2] > 0)))
keep |= ((t < 2) & (L >= 8)) | (t == 3) | ((t == 2) & (np.minimum(db, dt) <= HOUSES_END))
if DRY:
    tot = 0; RATIO = {(0, 0): 42, (0, 1): 36, (0, 2): 21, (0, 3): 18, (0, 4): 17, (0, 5): 13, (0, 6): 18, (0, 7): 16, (1, 3): 96, (1, 4): 42, (1, 5): 45, (1, 6): 50, (1, 7): 50}
    for k in range(4):
        for lv in np.unique(L[t == k]):
            m = keep & (t == k) & (L == lv); mb = m.sum() * RATIO[(k, lv)] / 1e3 if (k, lv) in RATIO else r['s'][m].sum() / 1e6 * (.65 if k < 2 else .4 if k == 2 else 1); tot += mb; print(('photos', 'ground', 'buildings', 'lights')[k], f'L{lv}: {m.sum()} of {((t == k) & (L == lv)).sum()}, about {mb:.0f} MB')
    print(f'about {tot:.0f} MB'); sys.exit()
if not os.path.exists('build/librecode.dylib') or os.path.getmtime('build/librecode.dylib') < os.path.getmtime('tools/recode.mm'):
    subprocess.check_call(['clang++', '-std=c++20', '-O3', '-fobjc-arc', '-shared', '-framework', 'Foundation', '-framework', 'ImageIO', '-framework', 'CoreGraphics', '-lcompression', '-o', 'build/librecode.dylib', 'tools/recode.mm', 'src/render/PackedWorld.mm', 'third_party/astc-encoder/build/Source/libastcenc-neon-static.a'])
re = ctypes.CDLL(os.path.abspath('build/librecode.dylib')); z = ctypes.c_size_t; re.re_photo.restype = re.re_ground.restype = z
re.re_photo.argtypes = [ctypes.c_char_p, z, ctypes.c_double, ctypes.c_char_p, z]; re.re_ground.argtypes = [ctypes.c_char_p, z, ctypes.c_double, ctypes.c_int, ctypes.c_char_p, z]
lib = ctypes.CDLL('/usr/lib/libcompression.dylib')
for f in (lib.compression_encode_buffer, lib.compression_decode_buffer): f.restype = z; f.argtypes = [ctypes.c_void_p, z, ctypes.c_char_p, z, ctypes.c_void_p, ctypes.c_int]
def large(p, long, high):
    """only buildings longer or higher than this; the faces of one building follow each other and share its number"""
    m, = struct.unpack_from('<I', p, 32); w = np.empty(m * 20, np.uint8)
    if lib.compression_decode_buffer(w.ctypes.data, m * 20, p[36:], len(p) - 36, None, 0x306) != m * 20: raise SystemExit('a building tile cannot be read')
    v = w.reshape(20, m).T.copy(); q = np.frombuffer(v.tobytes(), np.dtype([('x', '<i2'), ('y', '<i2'), ('z', '<u2'), ('kind', 'u1'), ('seed', 'u1'), ('r', 'V12')]))
    tri = m // 3; sd = q['seed'][:tri * 3:3]; st = np.flatnonzero(np.r_[True, sd[1:] != sd[:-1]]) if tri else np.zeros(0, int)
    if not len(st): return b''
    lo = lambda a: np.minimum.reduceat(a[:tri * 3].astype(int), st * 3); hi = lambda a: np.maximum.reduceat(a[:tri * 3].astype(int), st * 3)
    ok = (np.maximum(hi(q['x']) - lo(q['x']), hi(q['y']) - lo(q['y'])) > long * 32) | (hi(q['z']) - lo(q['z']) > high * 10)
    u = v[:tri * 3][np.repeat(np.repeat(ok, np.diff(np.r_[st, tri])), 3)]
    if not len(u): return b''
    raw = u.T.tobytes(); out = np.empty(len(raw) + len(raw) // 8 + 4096, np.uint8); k = lib.compression_encode_buffer(out.ctypes.data, len(out), raw, len(raw), None, 0x306)
    return p[:4] + struct.pack('<I', len(u)) + p[8:32] + struct.pack('<I', len(u)) + out[:k].tobytes()
fd = [os.open(f'{S}/pak/{x}', os.O_RDONLY) for x in names]; q = r[keep]; dq = np.minimum(db, dt)[keep]; order = np.lexsort((q['o'], q['f'])); shutil.rmtree(D, ignore_errors=True); os.makedirs(D + '/pak')
g = r[(t == 1) & (L == 4) & ~keep]                                        # the highest point of every ground tile that is left out: route planning keeps its exact terrain clearance
with open(D + '/peaks.bin', 'wb') as w:
    if os.path.exists(S + '/peaks.bin'): w.write(open(S + '/peaks.bin', 'rb').read())
    w.write(b''.join(struct.pack('<II', int(x['x']), int(x['y'])) + os.pread(fd[x['f']], 4, int(x['o']) + 12) for x in g))
def piece(i):
    x = q[i]; p = os.pread(fd[x['f']], int(x['s']), int(x['o'])); assert len(p) == x['s']; k, lv = int(x['t']), int(x['L'])
    if k == 2: return large(p, *[w[1:] for w in HOUSES if dq[i] >= w[0]][-1])
    if k == 3: return p
    out = ctypes.create_string_buffer(1 << 20)
    if k == 0:
        w = PHOTO[lv][3] if lv in PHOTO else FAR
        if not w: return p
        m = re.re_photo(p, len(p), w, out, len(out))
    else:
        st, cv = GROUND[lv][3:] if lv in GROUND else GFAR
        if not st: return p
        m = re.re_ground(p, len(p), st, cv, out, len(out))
    if not m: raise SystemExit(f'piece {k} {lv} {x["x"]} {x["y"]} cannot be packed')
    return out.raw[:m] if m < len(p) else p
new = q.copy(); ok = np.ones(len(q), bool); k = 0; at = 0; out = open(f'{D}/pak/s000.pak', 'wb')
with ThreadPoolExecutor(int(os.environ.get('J', 6))) as ex:
    for a0 in range(0, len(order), 4096):
        part = order[a0:a0 + 4096]
        for i, p in zip(part, ex.map(piece, part)):
            if not p: ok[i] = False; continue
            if at > 2.5e8: out.close(); k += 1; at = 0; out = open(f'{D}/pak/s{k:03d}.pak', 'wb')
            pad = -at % 16; out.write(b'\0' * pad + p); at += pad; new['f'][i] = k; new['o'][i] = at; new['s'][i] = len(p); at += len(p)
out.close(); new = new[ok]
with open(D + '/index.bin', 'wb') as w:
    w.write(struct.pack('<II', k + 1, len(new)))
    for i in range(k + 1): m = f's{i:03d}.pak'.encode(); w.write(struct.pack('<I', len(m)) + m)
    w.write(new.tobytes())
for f in os.listdir(S):
    if f in ('pak', 'index.bin', '.cleaned', 'peaks.bin'): continue
    if os.path.isdir(f'{S}/{f}'): subprocess.check_call(['cp', '-Rc', f'{S}/{f}', f'{D}/{f}'])
    else: subprocess.check_call(['cp', '-c', f'{S}/{f}', f'{D}/{f}'])
print(f'{len(new)} of {nt} pieces, {r["s"].sum() / 1e9:.2f} GB -> {new["s"].sum() / 1e9:.2f} GB')
for k in np.unique(new['t']): print('  ' + ('photos', 'ground', 'buildings', 'lights')[k], ' '.join(f'L{lv}:{new["s"][(new["t"] == k) & (new["L"] == lv)].sum() / 1e6:.0f}' for lv in np.unique(new['L'][new['t'] == k])), 'MB')
