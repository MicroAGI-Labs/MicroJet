"""Pictures of a built model without the graphics chip.   softview.py <model dir> <out.png> <columns> "eye x y z|at x y z|fov (or -half height for a drawing-like view)|prop=value ...|mode" ...
Same views as ../../airbus/model/views.py.  Modes: shaded, plain (0/1), back (shows wrong-side faces red).  SIZE=960x600, AA=2, NOTEX=1 leaves the pictures out."""
import ctypes as ct, json, os, subprocess, sys, tempfile, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, "../../../a350-900/model/src")); Image.MAX_IMAGE_PIXELS = None
class Mat(ct.Structure): _fields_ = [("c", ct.c_float * 4), ("mr", ct.c_float * 2), ("em", ct.c_float * 3), ("tb", ct.c_int32), ("tm", ct.c_int32), ("tn", ct.c_int32), ("flags", ct.c_int32)]
class Tex(ct.Structure): _fields_ = [("p", ct.c_void_p), ("w", ct.c_int32), ("h", ct.c_int32)]
class Cam(ct.Structure): _fields_ = [("eye", ct.c_float * 3), ("s", ct.c_float * 3), ("u", ct.c_float * 3), ("f", ct.c_float * 3), ("tanh", ct.c_float), ("asp", ct.c_float), ("ortho", ct.c_float), ("sun", ct.c_float * 3), ("gz", ct.c_float), ("w", ct.c_int32), ("h", ct.c_int32), ("mode", ct.c_int32), ("ground", ct.c_int32)]
def lib():
    so = os.path.join(HERE, ".cache", "softview.dylib"); src = os.path.join(HERE, "softview.cpp"); os.makedirs(os.path.dirname(so), exist_ok=True)
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src): subprocess.check_call(["clang++", "-O3", "-ffast-math", "-std=c++17", "-shared", "-o", so, src])
    return ct.CDLL(so)
class Model:
    """triangles of a posed model; tex = textures too"""
    def __init__(s, d, name="exterior", tex=True):
        from preview import GLB
        s.g = GLB(f"{d}/{name}.glb"); f = d + "/exterior.json"; s.js = json.load(open(f)) if os.path.exists(f) else {}; j = s.g.j; s.T = []; s.keep = []; ix = {}
        def t(ref):
            if not tex or ref is None: return -1
            im = j["images"][j["textures"][ref["index"]]["source"]]
            if im["uri"] not in ix:
                p = os.path.join(d, im["uri"])
                if not os.path.exists(p): return -1
                q = Image.open(p).convert("RGBA"); m = int(os.environ.get("MAXTEX", 8192)); q = q.resize((min(q.width, m), min(q.height, m))) if max(q.size) > m else q; a = np.ascontiguousarray(np.asarray(q)); s.keep.append(a); ix[im["uri"]] = len(s.T); s.T.append((a.ctypes.data, a.shape[1], a.shape[0]))
            return ix[im["uri"]]
        s.M = []
        for m in j["materials"]:
            p = m.get("pbrMetallicRoughness", {}); e = m.get("emissiveFactor", [0, 0, 0]); s.M.append(((*p.get("baseColorFactor", [1, 1, 1, 1]),), (p.get("metallicFactor", 1.), p.get("roughnessFactor", 1.)), [v * .0 for v in e], t(p.get("baseColorTexture")), t(p.get("metallicRoughnessTexture")), t(m.get("normalTexture")), 1 if m.get("alphaMode") == "MASK" else 2 if m.get("alphaMode") == "BLEND" and "baseColorTexture" in p else 0))
        s.par = {c: i for i, n in enumerate(j["nodes"]) for c in n.get("children", [])}
        s.prims = [(i, p.get("material", 0), s.g.acc(p["attributes"]["POSITION"]), s.g.acc(p["attributes"]["NORMAL"]), s.g.acc(p["attributes"]["TEXCOORD_0"]) if "TEXCOORD_0" in p["attributes"] else None, s.g.acc(p["indices"]).ravel()) for i, n in enumerate(j["nodes"]) if "mesh" in n for p in j["meshes"][n["mesh"]]["primitives"]]
    def pose(s, props, hide=()):
        from preview import anim_mats
        A, vis = anim_mats(s.js.get("animations", []), props); N = s.g.j["nodes"]
        def world(i):
            M = A.get(N[i].get("name", ""), np.eye(4)); v = vis.get(N[i].get("name", ""), True) and N[i].get("name", "") not in hide
            if i in s.par: Q, w = world(s.par[i]); return Q @ M, v and w
            return M, v
        P, Nn, U, I, K = [], [], [], [], []; o = 0
        for i, m, p, n, u, ix in s.prims:
            M, v = world(i)
            if not v: continue
            P.append(p @ M[:3, :3].T + M[:3, 3]); Nn.append(n @ M[:3, :3].T); U.append(u if u is not None else np.zeros((len(p), 2))); I.append(ix.astype(np.uint32) + o); K.append(np.full(len(ix) // 3, m, np.int32)); o += len(p)
        return [np.ascontiguousarray(np.concatenate(v).astype(t)) for v, t in zip((P, Nn, U, I, K), ("f4", "f4", "f4", "u4", "i4"))]
def picture(md, geo, eye, at, fov, size, mode=0, gz=-3.3, ground=True, sun=(-.45, -.62, .64), aa=2):
    P, N, U, I, K = geo; e = np.array(eye, float); f = np.array(at, float) - e; f /= np.linalg.norm(f); up = (0, 0, 1) if abs(f[2]) < .995 else (0, 1, 0); r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); W, H = size[0] * aa, size[1] * aa
    c = Cam(tuple(e), tuple(r), tuple(u), tuple(f), float(np.tan(np.radians(max(fov, 1)) / 2)), W / H, float(-fov if fov < 0 else 0), tuple(sun), gz, W, H, mode, int(ground)); out = np.zeros((H, W, 3), np.float32); M = (Mat * len(md.M))(*[Mat(tuple(a), tuple(b), tuple(q), *r_) for a, b, q, *r_ in md.M]); T = (Tex * max(1, len(md.T)))(*[Tex(*t) for t in md.T]); p = lambda a: a.ctypes.data_as(ct.c_void_p)
    picture.lib = getattr(picture, "lib", None) or lib(); picture.lib.render(p(P), p(N), p(U), len(P), p(I), p(K), len(K), M, T, ct.byref(c), p(out))
    if mode == 0: out = out * float(os.environ.get("EXPO", .42)); out = np.clip(out * (2.51 * out + .03) / (out * (2.43 * out + .59) + .14), 0, 1) ** (1 / 2.2)
    a = np.clip(out, 0, 1); a = a.reshape(H // aa, aa, W // aa, aa, 3).mean((1, 3)); return Image.fromarray((a * 255 + .5).astype(np.uint8))
def ground_z(md): z = [p[:, 2].min() for i, m, p, *_ in md.prims if "MainWheel" in md.g.j["nodes"][i].get("name", "")]; return float(min(z)) if z else -3.4
if __name__ == "__main__":
    d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]); md = Model(d, os.environ.get("GLB", "exterior"), not os.environ.get("NOTEX")); W, H = (int(v) for v in os.environ.get("SIZE", "960x600").split("x")); gz = ground_z(md); ims = []; aa = int(os.environ.get("AA", 2))
    for a in sys.argv[4:]:
        q = a.split("|"); f = lambda s: [float(v) for v in s.split()]; w = q[3].split() if len(q) > 3 else []; pr = {k: float(v) for k, v in (x.split("=") for x in w if "=" in x)}; hide = [x[1:] for x in w if x[0] == "-"]
        ims.append(picture(md, md.pose(pr, hide), f(q[0]), f(q[1]), float(q[2]), (W, H), dict(shaded=0, plain=1, back=2)[q[4] if len(q) > 4 and q[4] else "shaded"], gz, "noground" not in pr, aa=aa))
    r = -(-len(ims) // cols); o = Image.new("RGB", (W * cols, H * r)); [o.paste(m, ((i % cols) * W, (i // cols) * H)) for i, m in enumerate(ims)]; o.save(out)
