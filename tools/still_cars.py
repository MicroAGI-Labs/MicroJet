#!/usr/bin/env python3
"""Tablet and phone draw no moving cars: cut <folder>/traffic.bin down to the list of photographed cars to leave out (178 MB -> 12 kB).
usage: tools/still_cars.py data/world_pad   (the full file stays in data/world)"""
import os, struct, sys
p = sys.argv[1] + '/traffic.bin'
with open(p, 'rb') as f:
    m, nc, n, nh, ni = struct.unpack('<4s4I', f.read(20)); assert m == b'TRF1'; f.seek(20 + nc * 48 + n * 20); hide = f.read(nh * 4)
assert len(hide) == nh * 4
with open(p + '.t', 'wb') as f: f.write(struct.pack('<4s4I', b'TRF1', 0, 0, nh, ni) + hide)
os.replace(p + '.t', p); print(p, os.path.getsize(p), 'bytes')
