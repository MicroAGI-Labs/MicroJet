#!/usr/bin/env python3
"""Warning tones of the Boeing types.   usage: .venv/bin/python tools/audio/build_boeing.py [repo root] [name ...]     -> aircraft/common/boeing/sounds/*.wav   (nothing is played)
Notes, rhythm and harmonics are figures measured in films of real cockpits and in labelled collections; aircraft/common/boeing/sounds/SOURCES.md says which and how sure.  tests/audio/verify_boeing.py measures the files again.
A loop is exactly periodic: its length is a whole number of samples and of periods, the room's echo of the end is already in the beginning."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
TAU = 2 * np.pi; S = lambda s: int(round(s * SR)); lin = lambda d: 10 ** (np.asarray(d, float) / 20)
spk = lambda x, wet=-24: room(x, wet, .10, 61)
def loop(y, wet=-24): n = len(y); return spk(np.tile(y, 3), wet)[n:2 * n]
def env(t, on, a=.004, b=.006): return np.clip(np.minimum(t / a, (on - t) / b), 0, 1)
def harm(ph, spec, f=None):
    """sum of harmonics {number: dB}; the phases are spread so that the peak stays low; f: momentary frequency, for the limit at 11 kHz"""
    y = np.zeros(len(ph))
    for k, d in spec.items(): y += lin(d) * np.sin(k * ph + 2.4 * k * k) * (1 if f is None else np.clip((11000 - k * f) / 1500, 0, 1))
    return y
def curve(ph, f, bands, spacing):
    """all harmonics of a gliding note, each as loud as the third-octave bands [(Hz, dB)] say at its momentary frequency"""
    b = np.array(bands, float); y = np.zeros(len(ph)); lx = np.log(b[:, 0]); ly = b[:, 1] - 10 * np.log10(np.maximum(1, .23 * b[:, 0] / spacing))
    for k in range(1, 90):
        fk = k * f
        if fk.min() > 9500: break
        y += lin(np.interp(np.log(fk), lx, ly)) * np.clip((9500 - fk) / 1200, 0, 1) * np.sin(k * ph + 2.4 * k * k)
    return y
def bands_of(x):
    """third-octave levels of a loop, dB"""
    P = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); c = 10 ** (np.arange(17, 41) / 10); return c, np.array([10 * np.log10(P[(f >= q / 2 ** (1 / 6)) & (f < q * 2 ** (1 / 6))].sum() + 1e-20) for q in c])
def shape(x, bands):
    """give a loop the measured third-octave levels (whole-loop filter, so it stays seamless)"""
    b = np.array(bands, float); f = np.fft.rfftfreq(len(x), 1 / SR); X = np.fft.rfft(x)
    for _ in range(6):
        c, have = bands_of(np.fft.irfft(X, len(x))); want = np.interp(np.log(c), np.log(b[:, 0]), b[:, 1]); want = np.where(c < b[0, 0] * .85, want - 24 * np.log2(b[0, 0] / c), want); g = want - have; g -= np.median(g); X = X * lin(np.clip(np.interp(np.log(np.maximum(f, 1)), np.log(c), g), -40, 40))
    X[f < 45] = 0; return np.fft.irfft(X, len(x))
def dense(x, bands, k):
    """a rattle as a small microphone hears it: the few highest peaks (over k times the mean level) rounded off, the measured spectrum kept; louder for the same peak"""
    x = shape(x, bands); return shape(k * np.tanh(x / x.std() / k), bands)
def put(y, x, at, g=1.):
    """add x at a time, going round the end of the loop"""
    i = (S(at) + np.arange(len(x))) % len(y); np.add.at(y, i, g * x)
def knocks(T, turns, hits, spec, seed, jit=.004, var=.12):
    """turns: whole number of turns in T seconds; hits [(part of a turn, strength)]; every knock rings with the modes spec"""
    r = np.random.default_rng(seed); y = np.zeros(S(T)); p = T / turns
    for k in range(turns):
        for q, (a, g) in enumerate(hits): put(y, modes(S(.25), spec, seed + q, .0012), (k + a + r.normal() * jit) * p, g * (1 + var * r.normal()))
    return y

# ---- stick shakers: a motor with an eccentric weight on the control column; two columns, two motors at slightly different speeds
def shaker(rate, rate2, T, hits, spec, bands, floor, seed):
    n1, n2 = round(rate * T), round(rate2 * T); T = n1 / rate; n = S(T); t = np.arange(n) / n; a = knocks(T, n1, hits, spec, seed); b = knocks(T, n2, hits, spec, seed + 50); r = np.random.default_rng(seed + 9).normal(size=n)
    y = a / a.std() + .35 * b / b.std() + floor * r * (1 + .5 * np.cos(TAU * (n1 * t - .2))); return loop(dense(y, bands, 3.5), -26)
B737 = [(80, -34), (125, -30), (160, -27), (200, -26), (250, -25), (315, -26), (397, -23.5), (500, -27), (630, -28), (794, -30.5), (1000, -29.5), (1260, -28.5), (1600, -28), (2000, -26), (2520, -31.5), (3175, -30.5), (4000, -34), (5040, -31), (6350, -27.5), (8000, -33), (10079, -40)]     # mean of two films
B777 = [(80, -22), (125, -14), (160, -21), (250, -21), (315, -22), (400, -19), (500, -18), (630, -17), (800, -21), (1000, -20), (1250, -22), (1600, -28), (2000, -26), (2500, -29), (3150, -32), (4000, -33), (5000, -37), (6300, -40), (8000, -51), (10000, -60)]
def shaker_737(): return shaker(16.36, 16.17, 5.257, [(.0, 1), (.13, .85), (.34, .55)], [(210, .05, 1), (400, .045, 1), (1250, .03, .7), (2000, .025, .8), (6300, .012, .6)], B737, .10, 100)
def shaker_wide(): return shaker(17.29, 17.49, 4.974, [(.0, 1), (.27, .9), (.55, .85)], [(130, .09, 1), (500, .06, 1), (640, .05, 1), (1050, .04, .8), (2000, .02, .5)], B777, 1.1, 200)

# ---- overspeed clackers: double strokes
def clacker(rate, gap, turns, spec, bands, second, seed): T = turns / rate; return loop(dense(knocks(T, turns, [(0, 1), (gap * rate, second)], spec, seed, .002, .06), bands, 5), -26)
def clacker_737(): return clacker(8.24, .034, 16, [(1959, .10, 1), (2016, .10, .9), (2190, .09, .9), (2303, .09, 1), (2703, .08, .8), (3137, .06, .5), (5200, .03, .3)], [(794, -48), (1260, -37), (1600, -32), (2000, -18), (2520, -19), (3175, -26), (4000, -36), (5040, -35), (6350, -39), (8000, -49), (10079, -58)], .85, 300)
def clacker_727(): return clacker(7.29, .040, 14, [(365, .20, .9), (1900, .24, 1), (2101, .24, 1), (2287, .23, .9), (3100, .12, .3)], [(250, -32), (315, -25), (400, -21), (500, -29), (800, -36), (1260, -34), (1600, -30), (2000, -24), (2520, -29), (3175, -36), (4000, -40), (6350, -50)], .85, 320)

# ---- horns: one electric horn, steady for the landing gear, broken for take-off and cabin altitude
H737 = dict(zip([*range(1, 26), 29, 31], [-42, -31, -41, -38, -31, -27, -23.5, -32, -30, -28, -26, -21, -32, -30, -34, -37, -42, -45, -28, -25, -30, -31, -31, -44, -35, -38, -42]))
H727 = {1: -5.5, 2: -13, 3: -16, 4: -4, 5: 0, 6: 0, 7: -17, 8: -34}                                        # mean of the published spectra of the two patterns
def horn(f, spec, on, period): n = S(period); t = np.arange(n) / SR; return loop(harm(TAU * f * t, spec) * env(t, on, .006, .008))
def steady(f, spec, T): n = S(T); return loop(harm(TAU * f * np.arange(n) / SR, spec))
def horn_to_737(): return horn(201.75, H737, .22, .52)
def horn_gear_737(): return steady(201.75, H737, 4.)
def horn_to_727(): return horn(620, H727, .50, .80)
def horn_gear_727(): return steady(620, H727, 2.)

# ---- autopilot disconnect
def wailer_737():
    n = S(.76); t = np.arange(n) / SR; f = 175 - 100 * np.exp(-t / .28); return loop(curve(TAU * np.cumsum(f) / SR, f, [(80, -34), (160, -31), (315, -27), (500, -25), (630, -21.5), (794, -23), (1000, -26.5), (1260, -18.5), (1600, -15.5), (2000, -21), (2520, -20.5), (3175, -19), (4000, -20), (5040, -29), (6350, -33), (8000, -44)], 140) * env(t, .62, .008, .010))
def sweep(f0, f1, T, spec): n = S(T); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / T; return loop(harm(TAU * np.cumsum(f) / SR, spec, f) * env(t, T, .003, .003))
def wailer_eicas(): return sweep(140, 333, .40, {1: 0, 2: -27, 3: -13, 5: -17, 7: -25, 9: -28})
def wailer_787(): return sweep(150, 545, .40, {1: 0, 3: -6, 5: -12, 7: -18, 9: -24})

# ---- two-tone siren of the types with a message screen
def two(lo, hi, a, b, xa=.0025): na, nb = S(a), S(b); ta, tb = np.arange(na) / SR, np.arange(nb) / SR; return loop(np.concatenate([lo(ta) * env(ta, a, xa, xa), hi(tb) * env(tb, b, xa, xa)]))
def siren_757(): return two(lambda t: harm(TAU * 220.8 * t, {1: 0, 2: -14, 4: -27, 5: -24, 6: -20, 12: -21}) + harm(TAU * 240.9 * t, {1: -2, 2: -20, 3: -10, 4: -16, 5: -11, 6: -9, 7: -17, 8: -18, 10: -15, 12: -18, 14: -17, 17: -21, 21: -23}), lambda t: harm(TAU * 898 * t, {1: 0, 2: -20, 3: -5, 4: -22, 5: -15, 7: -22}), .235, .205)
def siren_eicas(): return two(lambda t: harm(TAU * 248.7 * t, {1: 0, 3: -19, 5: -26, 7: -32, 9: -36, 11: -40}), lambda t: harm(TAU * 953.4 * t, {1: 0, 3: -17, 5: -28}), .25, .25)
def siren_787(): return two(lambda t: harm(TAU * 250 * t, {1: 0, 3: -14, 5: -9, 7: -14, 9: -12, 11: -14}), lambda t: harm(TAU * 950 * t, {1: 0, 3: -.6, 5: -15}), .24, .26)

# ---- fire bells
def bell(rate, strokes, spec, t60, seed, half=0., on=None):
    """partials that ring on, swelling with every stroke (so the measured notes stay exact).  rate: turns of the hammer a second; half: strength of a second stroke half a turn later; on: length of one ringing (else a loop)"""
    r = np.random.default_rng(seed); T = strokes / rate; n = S(T) if on is None else S(on + 1.2 * t60); t = np.arange(n) / SR; hits = [((k + a) / rate, g * (1 + .08 * r.normal())) for k in range(strokes) for a, g in ((0, 1), (.5, half)) if g and (on is None or (k + a) / rate < on)]; y = np.zeros(n)
    for i, (f, d) in enumerate(spec):
        f = round(f * T) / T if on is None else f; q = t60 * (1 if f < 3000 else .7); a = np.zeros(n)
        for at, g in hits: dt = (t - at) % T if on is None else t - at; a = np.maximum(a, np.where(dt >= 0, g * np.exp(-6.9 * np.maximum(dt, 0) / q) * np.minimum(1, np.maximum(dt, 0) / .0006), 0))
        y += lin(d) * a * np.sin(TAU * f * t + 2.4 * i * i)
    return loop(y) if on is None else tail(spk(fade(y, .0005, .02)), -50)
def bell_737(): return bell(36.7, 66, [(743, -7), (840, -1), (863, -3), (2084, 0), (2109, -5), (2566, -14), (3244, -15), (3519, -10), (3556, -5), (3578, -1), (5272, -16), (7148, -13.5), (7202, -10.5), (8794, -13)], .22, 400)
def bell_727(): return bell(36.7, 66, [(540, -19.5), (1060, -24), (1560, -17.5), (2060, -20.5), (2440, -28), (2830, -18.5), (3160, -34), (3430, -33), (3920, -11), (4110, 0)], .22, 420)
def bell_757(): return bell(14.89, 12, [(791.8, -5.7), (1847, 0), (2374, -23)], .30, 440, .75, .80)
def bell_747(): return bell(14.89, 29, [(788.5, -4), (863, -15), (1287, -15), (1607, -12), (2075, 0)], .30, 460, .75, 1.95)
def bell_eicas(): return bell(14.89, 30, [(461, -17), (796, -2), (2052, 0)], .30, 480, .75, 2.0)

# ---- caution
def beeps(T, at, one): y = np.zeros(S(T)); [put(y, one, at + .19 * k) for k in range(4)]; return y
def beeper_eicas():
    t = np.arange(S(.17)) / SR; f = np.where(t < .07, 350 * (985 / 350) ** (t / .07), 985); return tail(spk(beeps(.95, 0, harm(TAU * np.cumsum(f) / SR, {1: 0, 3: -15}) * env(t, .17, .004, .008))), -50)
def beeper_757():
    """a struck chime of 581 Hz and four beeps of two units over it"""
    t = np.arange(S(.95)) / SR; c = harm(TAU * 581 * t, {1: 0, 2: -19, 3: -16, 5: -17, 7: -15}) * np.exp(-t / .156) * np.minimum(1, t / .002); q = np.arange(S(.15)) / SR; g = 1 + (1230 / 985 - 1) * np.clip(1 - q / .03, 0, 1); ph = TAU * np.cumsum(g) / SR
    return tail(spk(c + beeps(.95, .08, .45 * (harm(985 * ph, {1: 0, 2: -20, 3: -16}) + harm(1047 * ph, {1: -1, 2: -20, 3: -16})) * env(q, .15, .004, .008))), -50)

# ---- altitude alert
def chord(notes, T): t = np.arange(S(T)) / SR; return tail(spk(fade(sum(lin(d) * (np.sin(TAU * f * t + i) + .08 * np.sin(2 * TAU * f * t + 2 * i)) for i, (f, d) in enumerate(notes)), .005, .03)), -50)
def alt_alert_737(): return chord([(512.7, 0), (638.2, -6), (783.9, -8)], 1.0)
def alt_alert_727(): return chord([(552, 0), (665, 0), (860, -14)], 1.0)

# ---- trim wheels beside the thrust levers: a rattle that comes and goes with the turn of the wheel
def trim_737():
    T = 10 / 1.94; n = S(T); t = np.arange(n) / n; r = np.random.default_rng(500); m = 1 + .24 * np.cos(TAU * 10 * t) + .22 * np.cos(TAU * 33 * t + 1) + .09 * np.cos(TAU * 90 * t) + .07 * np.cos(TAU * 100 * t + 2); y = .8 * r.normal(size=n)
    q = np.zeros(n); [put(q, modes(S(.05), [(1650, .03, 1), (2100, .025, .9), (3200, .02, .9), (5200, .012, .8), (8000, .008, .6)], 510 + k % 9, .0006), T * r.random(), r.lognormal(0, .5)) for k in range(int(T * 90))]
    y = shape(y + 1.2 * q / q.std(), [(250, -36), (500, -36), (1000, -35), (1600, -30), (2000, -29), (2520, -30), (3175, -30), (5040, -29), (6350, -28), (8000, -30), (10079, -24), (14000, -34)]); return loop(y * m, -26)

# name: (function, what it is played as, highest level in the file)
TONES = {"shaker_737": ("loop", .8), "shaker_wide": ("loop", .8), "clacker_737": ("loop", .8), "clacker_727": ("loop", .8), "horn_to_737": ("loop", .8), "horn_gear_737": ("loop", .8), "horn_to_727": ("loop", .8), "horn_gear_727": ("loop", .8), "wailer_737": ("loop", .8), "wailer_eicas": ("loop", .8), "wailer_787": ("loop", .8), "siren_757": ("loop", .8), "siren_eicas": ("loop", .8), "siren_787": ("loop", .8),
         "bell_737": ("loop", .8), "bell_727": ("loop", .8), "bell_757": ("once", .8), "bell_747": ("once", .8), "bell_eicas": ("once", .8), "beeper_757": ("once", .8), "beeper_eicas": ("once", .8), "alt_alert_737": ("once", .7), "alt_alert_727": ("once", .7), "trim_737": ("loop", .8)}
if __name__ == "__main__":
    a = sys.argv[1:]; root = a.pop(0) if a and os.path.isdir(a[0]) else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); out = os.path.join(root, "aircraft/common/boeing/sounds"); os.makedirs(out, exist_ok=True)
    for n in a or TONES:
        kind, pk = TONES[n]; x = globals()[n](); save(f"{out}/{n}.wav", x, peak=pk); print(f"{n:15} {kind} {len(x) / SR:6.3f} s, loudness at full scale {lufs(np.tile(x, (int(4 * SR / len(x)) + 1, 1)) / np.abs(x).max()):6.1f} LUFS", flush=True)
