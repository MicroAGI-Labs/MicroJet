"""Numbers of one Boeing type for the exterior generator.   AC_TYPE=b737-800 (default) picks types/<id with _>.py
Edges of wing, tail, body and the engines come from ../shape.py (measured on Boeing's drawings); the type file adds doors, windows, gear bays, control surface details, antennas and lights.
Same names as ../../airbus/model/ty.py wherever the meaning is the same, so that the shared modules (tail, lift, livery ...) run unchanged.  Metres, x aft of the nose, y right, z up."""
import os, sys, importlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, HERE + "/..") if p not in sys.path]
import shape
T = os.environ.get("AC_TYPE", "b737-800")
N = importlib.import_module("types_." + T.replace("-", "_")) if os.path.isdir(HERE + "/types_") else importlib.import_module(T.replace("-", "_"))
if hasattr(N, "TIP_Y"):                                                                                # wing tip brought to the published span: the points of the tip outboard of y0 move in or out up to dy at the end
    _t = shape.TYPES[T] = dict(shape.TYPES[T]); _w = _t["wing"] = dict(_t["wing"]); _y0, _dy = N.TIP_Y; _y1 = _w["tip"]["le"][-1][0]; _w["tip"] = {k: v if k == "kind" else [(y + _dy * max(0., (y - _y0) / (_y1 - _y0)), q) for y, q in v] for k, v in _w["tip"].items()}
S = shape.Shape(T); S.v.update(getattr(N, "FIN_FIX", {})); S.t.setdefault("tx", 0.); S.v.setdefault("of", "a380-800"); S.v.setdefault("fillet", None)
XE = S.fus_end; W = S.w; ROOT = W["root"]; Y0 = ROOT - .75; S1 = ROOT + 1.2; CROWN = float(S.crown(.45 * XE)); KEEL = float(S.keel(.45 * XE)); HALF = float(S.half(.45 * XE))
A380 = A340 = LONG = NEO = False; CB_F = CB_A = None; BD = []                                       # switches of the Airbus modules
globals().update({k: v for k, v in vars(N).items() if k[0] != "_"})
FLAPS = [(n, *f) for n, f in zip(("Inbd", "Outbd", "Outbd2"), W["flaps"])]; YK = .5 * (W["flaps"][0][1] + W["flaps"][1][0])
AIL = [("Outbd" if k == "outboard" else "Inbd", *a) for a, k in zip(W["ail"], W["ail_kind"])]; SPOIL = W["spoilers"]
SLATS = [(a, b) for a, b, k in S.leading if k == "slat"]; KRUEGER = [(a, b) for a, b, k in S.leading if k == "krueger"]; DROOPS = []
