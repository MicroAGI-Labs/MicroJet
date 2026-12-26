#!/usr/bin/env python3
"""Puts the points found by "flicker report <x.pgm>" in red over a picture of the same scene: tools/flickview.py <x.pgm> <picture.png> <out.png> [upper share of the picture to show]"""
import sys
import numpy as np
from PIL import Image
h = Image.open(sys.argv[1]); p = Image.open(sys.argv[2]).convert('RGB').resize(h.size); a = np.asarray(p).copy(); m = np.asarray(h) > 0
g = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((h.width // 2, h.height // 2), Image.BOX)); a = np.asarray(p.resize((h.width // 2, h.height // 2))).copy(); a[g > 50] = [255, 0, 0]
o = Image.fromarray(a); k = float(sys.argv[4]) if len(sys.argv) > 4 else 1; o.crop((0, 0, o.width, int(o.height * k))).save(sys.argv[3])
