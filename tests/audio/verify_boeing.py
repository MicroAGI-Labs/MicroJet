#!/usr/bin/env python3
"""Measures the warning tones of the Boeing types (aircraft/common/boeing/sounds) and compares them with what was measured in recordings (SOURCES.md there): pitch, rhythm, seam of the loops, loudness as played next to the Airbus warnings.
usage: .venv/bin/python tests/audio/verify_boeing.py [repo root] [<out dir>]      (nothing is played; ends with the number of failures)
<out dir>: also listens to what the sound system makes of it, one folder a type: for t in b727-200 b737-800 ...; do AC_TYPE=$t ./build/audio/audiotest "$PWD" <out dir>/$t boeing; done"""
import json, os, re, sys
import numpy as np
R = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); sys.path.insert(0, R + "/tools/audio")
from dsp import *
D = R + "/aircraft/common/boeing/sounds/"; bad = 0; T = lambda s: int(s * SR)
def ck(n, v, lo, hi, u=""):
    global bad; ok = bool(lo <= v <= hi); bad += not ok; print(f"  {'ok    ' if ok else 'FAILED'} {n:66s} {v:9.2f} {u:5s} [{lo:.4g} .. {hi:.4g}]")
def near(n, v, want, tol, u="Hz"): ck(n, v, want - tol, want + tol, u)
def rd(n): return load(D + n + ".wav")[1]
def peak(x, lo, hi):
    m = x.mean(1); m = m * np.hanning(len(m)); N = max(1 << 18, len(m)); F = np.abs(np.fft.rfft(m, N)); f = np.fft.rfftfreq(N, 1 / SR); q = (f > lo) & (f < hi); return f[q][np.argmax(F[q])]
def envelope(x, ms=3., hp=0): m = x.mean(1); m = highpass(m, hp, 2) if hp else m; k = T(ms / 1000); w = np.hanning(k + 2)[1:-1]; return np.sqrt(np.convolve(m * m, w / w.sum(), "same"))
def rate(x, lo, hi, hp=0):
    """repetition of the envelope (Hz) in a range: strongest line of its spectrum over 20 s of the loop"""
    e = np.tile(envelope(x, 3, hp), int(20 * SR / len(x)) + 1)[::48]; e = e - e.mean(); F = np.abs(np.fft.rfft(e * np.hanning(len(e)), 1 << 18)); f = np.fft.rfftfreq(1 << 18, .001); q = (f > lo) & (f < hi); return f[q][np.argmax(F[q])]
def on_time(x, lev=.25): e = envelope(np.tile(x, (3, 1)), 6)[len(x):2 * len(x)]; return (e > lev * e.max()).sum() / SR
def glide(x, a, b, lo, hi, w=.045): m = x[T(a):T(b)]; c = (a + b) / 2; return peak(x[max(0, T(c - w / 2)):T(c + w / 2)], lo, hi)
print("horns")
x = rd("horn_to_737"); near("737 take-off horn: period", len(x) / SR, .52, .005, "s"); near("737 take-off horn: blast", on_time(x), .22, .02, "s"); near("737 take-off horn: 12th harmonic", peak(np.tile(x, (1, 1))[:T(.22)], 2300, 2520) / 12, 201.75, .5); near("737 take-off horn: 7th harmonic", peak(x[:T(.22)], 1330, 1490) / 7, 201.75, .8)
x = rd("horn_gear_737"); near("737 gear horn: 12th harmonic", peak(x, 2300, 2520) / 12, 201.75, .1); e = envelope(np.tile(x, (2, 1)), 30)[T(.1):-T(.1)]; ck("737 gear horn: steady (loudest / softest)", 20 * np.log10(e.max() / e.min()), 0, 1.5, "dB")
x = rd("horn_to_727"); near("727 take-off horn: period", len(x) / SR, .80, .005, "s"); near("727 take-off horn: blast", on_time(x), .50, .03, "s"); near("727 take-off horn: 5th harmonic", peak(x[:T(.5)], 2900, 3300) / 5, 620, 10)
x = rd("horn_gear_727"); near("727 gear horn: 5th harmonic", peak(x, 2900, 3300) / 5, 620, 10)
print("overspeed clackers")
def strokes(x, turn):
    """mean course of the level (dB) over one turn, above 1.2 kHz, starting 10 ms before the first stroke"""
    n = int(round(len(x) / SR * turn)); m = envelope(np.tile(x, (2, 1)), 4, 1200)[:len(x)] ** 2; k = len(x) // n; q = np.mean([m[i * len(x) // n:i * len(x) // n + k] for i in range(n)], 0); return 10 * np.log10(np.roll(q, T(.010)) / q.max())
for n, r, g, lo, hi, dec in (("737", 8.24, .034, 1850, 2600, 10), ("727", 7.29, .040, 340, 400, 7)):
    x = rd("clacker_" + n); near(f"{n} clacker: strokes a second", rate(x, 5, 11, 700), r, .05); c = strokes(x, r); up = np.diff(c[::48], prepend=c[0]); w = slice(int(g * 1000) - 8 + 10, int(g * 1000) + 9 + 10); near(f"{n} clacker: second stroke after", w.start - 10 + np.argmax(up[w]) - np.argmax(up[:20]) + 10, g * 1000, 4, "ms"); ck(f"{n} clacker: loudest note", peak(x, 300, 6000), lo, hi, "Hz"); ck(f"{n} clacker: decay before the second stroke", -c[T(.010 + g - .006)], dec, 30, "dB")
print("stick shakers")
for n, r in (("737", 16.36), ("wide", 17.29)): ck(f"{n} shaker: turns a second (or its double)", min((abs(rate(rd('shaker_' + n), a, b) - k * r) for a, b, k in ((14, 20, 1), (30, 37, 2)))), 0, .15, "Hz")
for n, r, lo, hi in (("737", 16.36, 5, 14), ("wide", 17.29, 3, 9)): x = rd("shaker_" + n); k = len(x) / SR * r; m = envelope(x, 8) ** 2; q = np.array([np.mean([m[int((i + p) * SR / r) % len(x)] for i in range(int(k))]) for p in np.arange(0, 1, .02)]); ck(f"{n} shaker: depth of the rattle in one turn", 10 * np.log10(q.max() / q.min()), lo, hi, "dB")
print("autopilot disconnect")
x = rd("wailer_737"); near("737 wailer: period", len(x) / SR, .76, .005, "s"); near("737 wailer: sounding", on_time(x, .12), .62, .03, "s")
def comb(y, lo, hi):
    """fundamental of a note with many harmonics: best comb"""
    m = y.mean(1); m = m * np.hanning(len(m)); F = np.log(np.abs(np.fft.rfft(m, 1 << 17)) + 1e-4); f = np.fft.rfftfreq(1 << 17, 1 / SR); c = np.arange(lo, hi, .5); return c[np.argmax([np.mean([F[int(k * q * (1 << 17) / SR)] - F[int((k - .5) * q * (1 << 17) / SR)] for k in range(4, 14)]) for q in c])]
for a in (.20, .55): near(f"737 wailer: note at {a} s", comb(x[T(a - .04):T(a + .04)], 90, 200), 175 - 100 * np.exp(-a / .28), 6)
for n, f1, h in (("eicas", 333, 0), ("787", 545, 0)):
    x = rd("wailer_" + n); f0 = 140 if n == "eicas" else 150; near(f"{n} wailer: period", len(x) / SR, .40, .003, "s"); near(f"{n} wailer: note after 0.10 s", glide(x, .08, .12, 100, 700), f0 + (f1 - f0) * .25, 8); near(f"{n} wailer: note after 0.30 s", glide(x, .28, .32, 100, 700), f0 + (f1 - f0) * .75, 8)
print("two-tone sirens")
for n, lo, hi, a, b in (("757", 220.8, 898, .235, .205), ("eicas", 248.7, 953.4, .25, .25), ("787", 250, 950, .24, .26)):
    x = rd("siren_" + n); near(f"{n} siren: period", len(x) / SR, a + b, .003, "s"); near(f"{n} siren: low note", peak(x[T(.03):T(a - .01)], 180, 300), lo, 3 if n != "757" else 6); near(f"{n} siren: high note", peak(x[T(a + .03):], 800, 1100), hi, 2)
print("fire bells")
for n, r, p in (("737", 36.7, 2084), ("727", 36.7, 4110), ("757", 14.89, 1847), ("747", 14.89, 2075), ("eicas", 14.89, 2052)):
    x = rd("bell_" + n); near(f"{n} bell: strongest partial", peak(x, 400, 6000), p, 6)
    v = rate(x, r * .8, r * 1.2) if n in ("737", "727") else None
    if v is None: e = envelope(x[:T(.8)], 3)[::48]; e = e - e.mean(); F = np.abs(np.fft.rfft(e * np.hanning(len(e)), 1 << 16)); f = np.fft.rfftfreq(1 << 16, .001); q = (f > 11) & (f < 19); v = f[q][np.argmax(F[q])]
    near(f"{n} bell: strokes a second", v, r, .6)
print("caution, altitude alert")
for n, at, one in (("757", .08, .15), ("eicas", 0, .17)):
    x = rd("beeper_" + n); m = envelope(x, 5, 800); on = [m[T(at + .19 * k + .06):T(at + .19 * k + .12)].mean() for k in range(4)]; off = [m[T(at + .19 * k + one + .012):T(at + .19 * (k + 1) - .004)].mean() for k in range(3)]; ck(f"{n} beeper: four beeps, softest beep over loudest gap", 20 * np.log10(min(on) / max(off)), 6, 60, "dB"); near(f"{n} beeper: held note", peak(x[T(at + .06):T(at + .15)], 940, 1015), 985, 8)
near("757 beeper: note of the second unit", peak(rd("beeper_757")[T(.14):T(.23)], 1025, 1100), 1047, 8); near("757 beeper: chime", peak(rd("beeper_757")[:T(.3)], 500, 700), 581, 4)
x = rd("alt_alert_737"); [near(f"737 altitude alert: {f} Hz", peak(x, f - 25, f + 25), f, 1.5) for f in (512.7, 638.2, 783.9)]; near("737 altitude alert: length", len(x) / SR, 1.0, .08, "s")
x = rd("alt_alert_727"); [near(f"727 altitude alert: {f} Hz", peak(x, f - 25, f + 25), f, 1.5) for f in (552, 665)]
print("trim wheel"); near("737 trim wheel: turns a second", rate(rd("trim_737"), 1, 3), 1.94, .05)
print("seams: step from the last sample to the first against the largest steps inside; level around the seam")
sys.path.insert(0, R + "/tools/audio"); import build_boeing as bb
for n, (kind, _) in bb.TONES.items():
    x = rd(n)
    if kind != "loop": ck(f"{n}: ends in silence", 20 * np.log10(np.abs(x[-48:]).max() / np.abs(x).max() + 1e-9), -200, -36, "dB"); continue
    d = np.abs(np.diff(np.concatenate([x, x[:2]]), axis=0)).max(1); d2 = np.abs(np.diff(np.concatenate([x, x[:4]]), 3, axis=0)).max(1); i = len(x) - 1; ck(f"{n}: third difference at the seam / its 99.9 % value", d2[i - 2:i + 1].max() / np.quantile(d2, .999), 0, 1.3)
print("loudness as played, against the Airbus warnings (continuous chime, stall, disconnect tone, voice: about -8 to -14 LUFS)")
strip = lambda t: re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*', lambda m: m.group(1) or "", t); seen = {}
for t in sorted(os.listdir(R + "/aircraft")):
    p = f"{R}/aircraft/{t}/sounds/sounds.json"
    if not t.startswith("b7") or not os.path.exists(p): continue
    j = json.loads(strip(open(p).read()))
    for g in j["gates"] + [dict(name=e["name"], file=f, db=e["in"]["db"], ev=1) for e in j["events"] if e.get("warn") for f in e["files"]]:
        f = os.path.normpath(os.path.join(os.path.dirname(p), g["file"])); f = f if os.path.exists(f) else os.path.join(R, "aircraft/a350-900/sounds", g["file"])
        if (g["file"], g["db"]) in seen: continue
        _, x = load(f); y = np.tile(x / np.abs(x).max(), (int(4 * SR / len(x)) + 1, 1)); l = lufs(y) + g["db"]; seen[(g["file"], g["db"])] = l; ck(f"{t}: {g['name']} ({os.path.basename(g['file'])}, {g['db']:+} dB)", l, -15.5 if g.get("ev") or "shaker" in f else -13, -7.5, "LUFS")
O = sys.argv[2] if len(sys.argv) > 2 else None
def same(w, x):
    """highest correlation of a stretch of sound with a tone file, 0..1"""
    a = lowpass(highpass(w.mean(1), 250), 6000)[::4]; b = lowpass(highpass(x[:T(.4)].mean(1), 250), 6000)[::4]; c = np.abs(signal.fftconvolve(a, b[::-1], "valid")); e = np.sqrt(np.maximum(signal.fftconvolve(a * a, np.ones(len(b)), "valid"), 1e-12) * (b * b).sum()); return (c / e).max()
for t in sorted(os.listdir(O)) if O else []:
    if not os.path.exists(f"{O}/{t}/boeing.wav"): continue
    print(t + ": which tone sounds when"); _, w = load(f"{O}/{t}/boeing.wav"); fam = t[1:4]; old = fam in ("727", "737"); pre = fam in ("757", "767"); lib = {n: rd(n) for n, (_, _) in bb.TONES.items() if n != "trim_737"}; lib["airspeed_low"] = rd("voice/airspeed_low"); lib["chime_hilo"] = load(R + "/aircraft/a350-900/sounds/chime_hilo.wav")[1]
    s = "siren_757" if pre else "siren_787" if fam == "787" else "siren_eicas"; bl = "bell_" + ("757" if pre else fam if fam in ("727", "737", "747") else "eicas"); alt = "alt_alert_" + fam if old else "beeper_757" if pre else "beeper_eicas"
    plan = [(2, 5, "stick shaker", "shaker_737" if old else "shaker_wide"), (6, 9, "overspeed", "clacker_" + fam if old else s), (10, 13, "take-off configuration", "horn_to_" + fam if old else s), (14, 17, "gear not down", "horn_gear_" + fam if old else s), (18, 21, "fire", bl), (22, 25, "autopilot disconnected", None if fam == "727" else "wailer_737" if fam == "737" else s if pre else "wailer_787" if fam == "787" else "wailer_eicas"), (26, 28, "caution", None if old else alt),
            (34, 36, "AIRSPEED LOW", "airspeed_low" if fam == "737" else None), (37, 39, "call", "chime_hilo"), (40, 43, "gear not down under PULL UP", "horn_gear_" + fam if old else None), (44, 47, "altitude deviation", alt), (48, 51, "take-off horn and gear horn at once", "horn_to_" + fam if old else s), (52, 55, "fire again", bl)]
    q = lambda a, b: 20 * np.log10(np.sqrt((highpass(w[T(a):T(b)].mean(1), 250) ** 2).mean()) + 1e-9); calm = q(.5, 1.9)
    for a, b, what, want in plan:
        y = w[T(a):T(b)]; lv = max(q(a + .25 * k, a + .25 * k + .25) for k in range(int((b - a) / .25))) - calm
        if want is None: ck(f"{what}: silent (above the background)", lv, -9, 3, "dB"); continue
        c = {n: same(y, x) for n, x in lib.items()}; best = max(c, key=c.get); ck(f"{what}: {want}, heard {best}", c[want] if best == want else 0, .6, 1.001); ck(f"{what}: above the background", lv, 8, 60, "dB")
    for a, b in ((5.3, 5.9), (9.3, 9.9), (13.3, 13.9), (17.3, 17.9), (25.3, 25.9), (47.3, 47.9), (51.3, 51.9)): ck(f"quiet again at {b:.0f} s", q(a, b) - calm, -9, 2, "dB")
    ck("trim wheels: above the background", q(30, 32) - calm, 4, 40, "dB") if old else ck("trim wheels: none", q(30, 32) - calm, -9, 2, "dB")
print(f"{bad} failed"); sys.exit(bad > 0)
