#!/usr/bin/env python3
"""Replaces a part of the finished film without encoding the rest again.  usage: splice.py film.mp4 part.mp4 from to out.mp4   (both made by cut.py; from and to have to be cuts, where a full picture stands)"""
import sys, av
from fractions import Fraction
a, b, t0, t1, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
A, B, O = av.open(a), av.open(b), av.open(out, 'w', options={'movflags': '+faststart'}); va, vb, sa = A.streams.video[0], B.streams.video[0], A.streams.audio[0]
assert va.codec_context.extradata == vb.codec_context.extradata, 'made with other settings'
v, s = O.add_stream_from_template(va), O.add_stream_from_template(sa); T = lambda p, st: float(p.pts * st.time_base)
old = [p for p in A.demux(va) if p.pts is not None]; new = [p for p in B.demux(vb) if p.pts is not None]; e = 1e-4
assert any(p.is_keyframe and abs(T(p, va) - t0) < e for p in old) and any(p.is_keyframe and abs(T(p, va) - t1) < e for p in old), 'no full picture at the cut'
head, tail = [p for p in old if T(p, va) < t0 - e], [p for p in old if T(p, va) > t1 - e]; d = round(t0 / vb.time_base)
for p in new: p.pts += d; p.dts += d
for p in head + new + tail: p.stream = v; O.mux(p)
A.seek(0)
for p in A.demux(sa):
    if p.pts is not None: p.stream = s; O.mux(p)
O.close(); print('done')
