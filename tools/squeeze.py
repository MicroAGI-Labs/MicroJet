#!/usr/bin/env python3
"""Packs a folder made by tools/ship_pad.sh without any loss, for a phone: large files become <name>.lz (LZMA in blocks, unpacked in memory by unpackFile in src/render/Common.mm);
of files that are the same only one stays, the others say where it is ("MJ=>" and a path); pictures whose packed form is in data/cache/tex are left out, only their size stays (data/cache/sizes.txt, the names of the packed ones depend on it).
usage: tools/squeeze.py <folder>      (a folder that is packed already is packed anew: needed when only some aircraft were taken from it)"""
import collections, ctypes, hashlib, json, os, re, struct, sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import unquote
import numpy as np
O = sys.argv[1]; J = int(os.environ.get('J', 6)); BS = 4 << 20; z = ctypes.c_size_t
lib = ctypes.CDLL('/usr/lib/libcompression.dylib')
for f in (lib.compression_encode_buffer, lib.compression_decode_buffer): f.restype = z; f.argtypes = [ctypes.c_void_p, z, ctypes.c_char_p, z, ctypes.c_void_p, ctypes.c_int]
def lz(b):
    parts = []
    for i in range(0, len(b), BS):
        p = b[i:i + BS]; o = ctypes.create_string_buffer(len(p)); n = lib.compression_encode_buffer(o, len(p), p, len(p), None, 0x306)
        if 0 < n < len(p):
            c = o.raw[:n]; t = ctypes.create_string_buffer(len(p)); assert lib.compression_decode_buffer(t, len(p), c, n, None, 0x306) == len(p) and t.raw == p; parts.append(c)
        else: parts.append(p)
    return struct.pack('<4sIIIQ', b'MJLZ', len(parts), BS, 0, len(b)) + b''.join(struct.pack('<I', len(p)) for p in parts) + b''.join(parts)
def unlz(b):
    _, nb, bs, _, n = struct.unpack_from('<4sIIIQ', b); at = 24 + 4 * nb; out = []
    for i, c in enumerate(struct.unpack_from(f'<{nb}I', b, 24)):
        w = min(bs, n - i * bs); p = b[at:at + c]; at += c
        if c < w: t = ctypes.create_string_buffer(w); assert lib.compression_decode_buffer(t, w, p, c, None, 0x306) == w; p = t.raw
        out.append(p)
    return b''.join(out)
def loosen():
    """packed files back to what they were; what lies in an aircraft that was not taken comes from this project"""
    def one(f):
        p, b = f, open(f'{O}/{f}', 'rb').read()
        while b[:4] == b'MJ=>': p = os.path.normpath(os.path.join(os.path.dirname(p), b[4:].decode())) + '.lz'; b = open(p if not os.path.exists(f'{O}/{p}') else f'{O}/{p}', 'rb').read()
        return f, unlz(b)
    l = [os.path.relpath(os.path.join(d, f), O) for d, _, fs in os.walk(O) for f in fs if f.endswith('.lz')]
    with ThreadPoolExecutor(J) as ex:
        for f, b in ex.map(one, l): open(f'{O}/{f[:-3]}', 'wb').write(b)
    for f in l: os.remove(f'{O}/{f}')
def fnv(name, n):
    """names of the packed pictures as in texcache::fileFor (src/render/TexCache.mm)"""
    h = 1469598103934665603
    for c in name.encode(): h = (h ^ c) * 1099511628211 & (1 << 64) - 1
    h = (h ^ (n * 0x9E3779B97F4A7C15 & (1 << 64) - 1)) * 1099511628211 & (1 << 64) - 1
    b = ''.join(c if c.isascii() and c.isalnum() else '_' for c in name.rsplit('/', 1)[-1]); return {k: f'{b}_{h:016x}{k}.atx' for k in 'sl'}
def glb(p):
    b = open(p, 'rb').read(); n, = struct.unpack_from('<I', b, 12); return b, json.loads(b[20:20 + n]), 20 + n + 8
def main():
    loosen(); S = O + '/data/cache/sizes.txt'; there = {l.split(' ', 1)[1]: int(l.split(' ', 1)[0]) for l in open(S).read().splitlines()} if os.path.exists(S) else {}; there and os.remove(S)
    files = [os.path.relpath(os.path.join(d, f), O) for d, _, fs in os.walk(O) for f in fs]; size = {f: os.path.getsize(f'{O}/{f}') for f in files}; away = [f for f in there if f not in size and os.path.isdir(f'{O}/' + '/'.join(f.split('/')[:2]))]; size |= {f: there[f] for f in away}; files += away; T = 'data/cache/tex/'; tex = {f[len(T):] for f in files if f.startswith(T)}
    used, wants, blank = set(), {}, {}                                     # packed ones somebody reads; picture -> as colours (s), as numbers (l); parts of a model that are not needed
    for f in files:
        if not f.endswith('.glb'): continue
        b, j, start = glb(f'{O}/{f}'); im = j.get('images', []); use = [set() for _ in im]; base = os.path.dirname(f)
        def U(v, k):
            if v is not None and (s := j['textures'][v['index']].get('source')) is not None: use[s].add(k)
        for m in j.get('materials', []): r = m.get('pbrMetallicRoughness', {}); U(r.get('baseColorTexture'), 's'); U(m.get('emissiveTexture'), 's'); U(m.get('normalTexture'), 'l'); U(r.get('metallicRoughnessTexture'), 'l')
        for i, g in enumerate(im):
            if 'bufferView' in g:
                v = j['bufferViews'][g['bufferView']]; q = fnv(f'{f}#{i}', v['byteLength']); have = {q[k] for k in use[i]} & tex; used |= have
                if len(have) == len(use[i]): blank.setdefault(f, []).append((start + v.get('byteOffset', 0), v['byteLength']))
            else:
                p = os.path.normpath(f'{base}/{unquote(g["uri"])}'); wants.setdefault(p, set()).update(use[i])
                if '/liveries/' in p: wants.setdefault('*/' + p.rsplit('/', 1)[-1], set()).update(use[i])   # another livery has the same pictures in a folder of its own
    gone, keep = [], []
    for n in ('detail_c', 'detail_n', 'trees_c', 'trees_n'):                 # ground and trees: eight layers in one file
        f = f'data/world/tex/{n}.bin'; k = 's' if n.endswith('c') else 'l'
        if f in size:
            have = {fnv(f'{f}#{i}', size[f])[k] for i in range(8)} & tex; used |= have; (gone if len(have) == 8 else keep).append(f)
    for f in files:
        w = wants.get(f, set()) | (wants.get('*/' + f.rsplit('/', 1)[-1], set()) if '/liveries/' in f else set())
        if not w: 
            if f.endswith(('.png', '.jpg')): keep.append(f)
            continue
        q = fnv(f, size[f]); have = {q[k] for k in w} & tex; used |= have
        if len(have) == len(w): gone.append(f)
        else: keep.append(f)
    lost = [p for p in wants if not p.startswith('*') and p not in size]
    if lost: print('not there at all:', lost[:10])
    old = [T + x for x in tex - used]
    for f in gone + old:
        if os.path.exists(f'{O}/{f}'): os.remove(f'{O}/{f}')
    left = set(files) - set(gone) - set(old); big = [f for f in left if size[f] > 65536 and f.endswith(('.glb', '.atx', '.png', '.jpg', '.bin')) and not f.startswith('data/world/')]
    def body(f):
        b = bytearray(open(f'{O}/{f}', 'rb').read())
        for a, n in blank.get(f, []): b[a:a + n] = bytes(n)
        if f.startswith('aircraft/common/ground/') and f.endswith('.glb'):    # people and vehicles beside the aircraft: their points to half a millimetre
            _, j, start = glb(f'{O}/{f}'); views = set()
            for m in j['meshes']:
                for p in m['primitives']:
                    for t in [p['attributes']] + p.get('targets', []): views |= {j['accessors'][t[k]].get('bufferView') for k in ('POSITION', 'NORMAL') if k in t and j['accessors'][t[k]]['componentType'] == 5126}
            other = {a.get('bufferView') for a in j['accessors'] if a['componentType'] != 5126 or a['type'] != 'VEC3'}
            for v in views - other - {None}:
                w = j['bufferViews'][v]; at = start + w.get('byteOffset', 0); x = np.frombuffer(b, np.float32, w['byteLength'] // 4, at) if w.get('byteStride', 12) == 12 else None
                if x is not None: r = (np.round(x * 2048) / 2048).astype(np.float32).tobytes(); del x; b[at:at + len(r)] = r
        return bytes(b)
    same = collections.defaultdict(list)
    for f in sorted(big): same[hashlib.sha1(open(f'{O}/{f}', 'rb').read()).digest() + repr(blank.get(f)).encode()].append(f)
    def one(fs):
        f = fs[0]; b = body(f); r = lz(b)
        if len(r) > .97 * len(b) and len(fs) == 1: return 0
        open(f'{O}/{f}.lz', 'wb').write(r); os.remove(f'{O}/{f}')
        for g in fs[1:]: open(f'{O}/{g}.lz', 'w').write('MJ=>' + os.path.relpath(f, os.path.dirname(g))); os.remove(f'{O}/{g}')
        return len(fs)
    with ThreadPoolExecutor(J) as ex: n = sum(ex.map(one, sorted(same.values(), key=lambda f: -size[f[0]])))
    with open(O + '/data/cache/sizes.txt', 'w') as w: w.writelines(f'{size[f]} {f}\n' for f in sorted(size) if f in set(gone) or (f in keep and not os.path.exists(f'{O}/{f}')))
    for d, _, _ in os.walk(O, topdown=False):
        if not os.listdir(d): os.rmdir(d)
    now = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(O) for f in fs)
    print(f'{len(gone)} pictures left out because their packed form is there, {len(keep)} kept ({sum(size[f] for f in keep) / 1e6:.0f} MB), {len(old)} packed pictures nobody reads any more, {n} files packed: {sum(size.values()) / 1e9:.2f} -> {now / 1e9:.2f} GB')
    if os.environ.get('SAY'): print('\n'.join(keep))
main()
