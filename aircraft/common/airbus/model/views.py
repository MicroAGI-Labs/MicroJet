"""Several preview pictures of a built model in one run: views.py <dir with exterior.glb + exterior.json> <out.png> <columns> "eye x y z|at x y z|fov|prop=value ...|mode" ...   (run it through tools/gpu.sh)"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../../a350-900/model/src")); import preview
from PIL import Image
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]); V = preview.Viewer(d + "/exterior.glb", js=json.load(open(d + "/exterior.json")), maxtex=2048); ims = []
J = V.g.j; GZ = min([min(V.g.acc(p['attributes']['POSITION'])[:, 2].min() for p in J['meshes'][n['mesh']]['primitives']) for n in J['nodes'] if 'mesh' in n and 'MainWheel' in n.get('name', '')] or [-5.6])     # ground under the hanging wheels
W, H = (int(v) for v in os.environ.get("SIZE", "960x600").split("x"))
for i, a in enumerate(sys.argv[4:]):
    q = a.split("|"); f = lambda s: [float(v) for v in s.split()]; pr = {k: float(v) for k, v in (x.split("=") for x in (q[3].split() if len(q) > 3 else []))}
    V.render(f"{out}.{i}.png", f(q[0]), f(q[1]), float(q[2]), (W, H), pr, q[4] if len(q) > 4 else "shaded", 0, GZ, (-.45, -.62, .64), ground="noground" not in pr); ims.append(Image.open(f"{out}.{i}.png").convert("RGB")); os.remove(f"{out}.{i}.png")
r = -(-len(ims) // cols); o = Image.new("RGB", (W * cols, H * r)); [o.paste(m, ((i % cols) * W, (i // cols) * H)) for i, m in enumerate(ims)]; o.save(out)
