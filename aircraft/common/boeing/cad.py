#!/usr/bin/env python3
"""Reads Boeing's 3-view CAD drawings for airport planning (refs/boeing/dwg/<file>/*.dxf, inches; DWG files converted with LibreDWG) into plain polylines: load(file) -> [(layer, Nx2 array)].   usage: cad.py <file> <out.png>"""
import glob, os, sys; import numpy as np, ezdxf
from ezdxf import recover, path as ep
R = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../../../refs/boeing/dwg')
def load(f, flat=.4):
    d = recover.readfile(max(glob.glob(f'{R}/{f}/*.dxf'), key=os.path.getsize))[0]; out = []
    def walk(es, lay=None, n=0):
        for e in es:
            t = e.dxftype(); l = e.dxf.layer if lay is None else lay
            if t == 'INSERT':
                if n < 8: walk(e.virtual_entities(), l if e.dxf.layer != '0' else lay, n + 1)
            elif t == 'DIMENSION': continue
            elif t in ('LINE', 'ARC', 'CIRCLE', 'POLYLINE', 'LWPOLYLINE', 'SPLINE', 'ELLIPSE'):
                try: p = ep.make_path(e)
                except Exception: continue
                q = np.array([(v.x, v.y) for v in p.flattening(flat)])
                if len(q) > 1 and np.isfinite(q).all(): out.append((l, q))
    walk(d.modelspace()); return out
def draw(L, png, w=2400, box=None, col=(20, 20, 20)):
    from PIL import Image, ImageDraw
    A = np.concatenate([q for _, q in L]); lo, hi = (A.min(0), A.max(0)) if box is None else (np.array(box[:2], float), np.array(box[2:], float)); k = w / (hi[0] - lo[0]); h = int((hi[1] - lo[1]) * k) + 1; im = Image.new('RGB', (w, h), 'white'); g = ImageDraw.Draw(im)
    for _, q in L: g.line([(float((a - lo[0]) * k), float(h - (b - lo[1]) * k)) for a, b in q], fill=col, width=1)
    im.save(png); return lo, hi, k
if __name__ == '__main__':
    L = load(sys.argv[1]); lo, hi, k = draw(L, sys.argv[2]); print(sys.argv[1], len(L), 'pieces, box', lo.round(1), hi.round(1), 'layers', sorted({l for l, _ in L})[:12])
