#!/usr/bin/env python3
"""Synthesises every non-voice sample: loops with fixed spectra, mechanical one-shots, clicks, warning tones. Deterministic, no recordings involved.
usage: build_sounds.py <repo root>"""
import sys, os
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
R = sys.argv[1] if len(sys.argv) > 1 else '.'; A = R + '/aircraft/a350-900/sounds/'; C = R + '/aircraft/common/sounds/'
os.makedirs(A, exist_ok=True); os.makedirs(C, exist_ok=True)
S = lambda s: int(s * SR)
def add(y, x, t, g=1.): k = S(t); n = min(len(x), len(y) - k); y[k:k + n] += g * x[:n]; return y

# ------------------------------------------------------------------ steady flight-deck loops
def loops():
    co = [(40, .9), (150, .7), (500, .3), (1500, .08), (8000, .03)]
    # equipment cooling: extract/blower fans under the floor and behind the displays -> smooth hump, weak blade tones that wander slightly
    n = S(14); x = spec_noise(n, [(20, -14), (60, -4), (120, 0), (250, 1), (420, 0), (900, -6), (1800, -13), (3500, -20), (6500, -29), (12000, -44), (20000, -60)], 11, co); x /= x.std()
    for i, (f, bw, g) in enumerate([(116, .5, .10), (232.6, .5, .13), (348, .9, .05), (587, 1.2, .060), (783, 1.4, .035), (1174, 2., .022), (1566, 3, .012), (2349, 4, .006)]):
        for c in range(2): x[:, c] += g * narrow(n, f, bw, 100 + 7 * i + c) * [1, .8][c ^ (i & 1)]
    save(A + 'avionics.wav', x, rms=.1)
    # air-conditioning outlets: turbulent duct flow, broad and airy, faint duct resonances
    n = S(17); x = spec_noise(n, [(20, -10), (50, -3), (90, 0), (180, -1), (260, 1.5), (330, -2), (520, -2.5), (640, -1), (800, -5), (1300, -8), (2000, -11), (3000, -14), (4500, -19), (7000, -26), (11000, -36), (20000, -55)], 12, co); x /= x.std(); save(A + 'packs.wav', x, rms=.1)
    # structure-borne rumble of the ground roll (asphalt macro texture through struts and tyres)
    n = S(13); x = spec_noise(n, [(14, -8), (22, 0), (32, 2), (48, 0), (70, -5), (95, -3), (140, -9), (220, -14), (380, -19), (700, -27), (1500, -38), (4000, -55), (20000, -80)], 13, [(40, .95), (120, .8), (400, .4), (2000, .1)]); t = np.arange(n) / SR
    m = 1 + .22 * lowpass(np.tile(np.random.default_rng(5).normal(size=n), 2), 5, 2)[n:] / .0145; x *= np.clip(m, .3, 2)[:, None]; k = S(.05); w = np.linspace(0, 1, k)[:, None]; y = x[:n - k].copy(); y[:k] = y[:k] * np.sqrt(w) + x[n - k:] * np.sqrt(1 - w); save(C + 'roll_asphalt.wav', y, rms=.1)
    # tyre tread hiss heard outside
    n = S(9); x = spec_noise(n, [(60, -20), (300, -6), (700, 0), (1100, 0), (2000, -6), (4000, -14), (9000, -26), (20000, -50)], 14); save(C + 'tyre_hiss.wav', x, rms=.1)
    # rain on glass and skin when parked: thousands of drops
    r = np.random.default_rng(21); n = S(12); x = np.zeros((n, 2)); t = np.arange(S(.02)) / SR
    for i in range(5200):
        f = np.exp(r.normal(np.log(1500), .55)); d = r.uniform(.002, .010); g = np.exp(r.normal(0, .8)); y = g * np.exp(-t / d) * np.sin(2 * np.pi * f * t * (1 + r.uniform(-.1, .1))) ; y[:12] *= np.linspace(0, 1, 12); k = r.integers(0, n); p = r.uniform(.15, .85); j = (k + np.arange(len(t))) % n; x[j, 0] += y * p; x[j, 1] += y * (1 - p)
    x /= x.std(); x += .55 * spec_noise(n, [(100, -18), (400, -5), (1200, 0), (3000, -2), (6000, -8), (12000, -18), (20000, -34)], 22, [(100, .5), (1000, .1)]) / .55 * .35; save(C + 'rain_static.wav', x, rms=.1)
    # light wind outdoors
    n = S(19); x = spec_noise(n, [(20, -2), (60, 0), (150, -4), (300, -9), (600, -14), (1200, -19), (2500, -26), (6000, -38), (20000, -60)], 15, [(30, .6), (200, .2), (1000, .05)]); q = np.fft.rfftfreq(n, 1 / SR); rr = np.random.default_rng(8)
    g = np.fft.irfft((q < .35) * (q > 0) * (rr.normal(size=q.size) + 1j * rr.normal(size=q.size)), n); x *= np.exp(.20 * g / g.std())[:, None]; save(C + 'wind_ambient.wav', x, rms=.08)

# ------------------------------------------------------------------ mechanical one-shots
def clicks():
    def tick(seed, body, tone, dur=.05, exc=.0004): return modes(S(dur), [(f * np.random.default_rng(seed + i).uniform(.94, 1.06), d, g) for i, (f, d, g) in enumerate(body + tone)], seed, exc)
    plastic = [(1350, .010, .8), (2450, .008, .9), (3900, .006, .7), (5700, .004, .45), (7600, .003, .2)]; panel = [(190, .030, .8), (420, .020, .55), (780, .014, .4)]
    for v in range(3):
        s = 50 * v; r = np.random.default_rng(900 + v)
        y = np.zeros(S(.12)); add(y, tick(1 + s, panel, plastic), 0); add(y, tick(2 + s, [], plastic, .03, .0003), r.uniform(.006, .010), .45); add(y, tick(3 + s, [], [(1800, .006, .8), (3300, .005, .8), (5200, .003, .4)], .03, .0003), r.uniform(.055, .075), .35); save(C + f'click_button_{v+1}.wav', tail(room(y, -13, .12, 5 + v)), peak=.8)
        y = np.zeros(S(.05)); add(y, tick(11 + s, [(310, .012, .35), (640, .009, .35)], [(2100, .005, .8), (3600, .0045, 1), (5400, .003, .6), (8200, .002, .25)], .03, .0002), 0); save(C + f'click_knob_{v+1}.wav', tail(room(y, -15, .10, 8 + v)), peak=.7)
        y = np.zeros(S(.12)); add(y, tick(21 + s, [(230, .035, 1.), (520, .022, .7)], [(1100, .014, .9), (2300, .010, 1), (4100, .006, .6)], .08, .0005), 0, .55); add(y, tick(22 + s, [(210, .04, 1.), (560, .025, .8)], [(1250, .014, .9), (2700, .010, 1), (4600, .006, .7)], .08, .0005), r.uniform(.011, .017), 1); save(C + f'click_toggle_{v+1}.wav', tail(room(y, -12, .13, 12 + v)), peak=.9)
        n = S(.22); y = np.zeros(n); sc = bandpass(r.normal(size=n), 500, 3200) * np.interp(np.arange(n) / SR, [0, .02, .06, .075, 1], [0, .06, .11, 0, 0]); y += sc; add(y, tick(31 + s, [(95, .09, 1.1), (160, .07, 1.), (330, .04, .7), (610, .028, .5)], [(1150, .018, .45), (2100, .012, .35), (3500, .007, .2)], .16, .0011), .072, 1); add(y, tick(32 + s, [(140, .05, .6), (450, .03, .5)], [(1700, .010, .3)], .08, .0008), .092, .4); save(C + f'click_lever_{v+1}.wav', tail(room(y, -12, .15, 17 + v)), peak=.95)
        y = np.zeros(S(.30)); [add(y, tick(41 + s + i, [(260, .025, .5), (690, .02, .6)], [(1500, .012, 1), (2900, .009, .9), (4800, .005, .5)], .07, .0004), tt, g) for i, (tt, g) in enumerate([(0, .5), (r.uniform(.06, .08), 1), (r.uniform(.10, .115), .4), (r.uniform(.128, .14), .18)])]; save(C + f'click_guard_{v+1}.wav', tail(room(y, -12, .13, 22 + v)), peak=.85)
    y = np.zeros(S(.12)); add(y, tick(61, [(160, .05, 1), (370, .03, .8)], [(1450, .012, .7), (2600, .008, .5)], .1, .0007), 0); add(y, tick(62, [(180, .04, .7)], [(1700, .010, .4)], .06, .0006), .009, .4); save(A + 'relay.wav', tail(room(lowpass(y, 2600), -10, .18, 31)), peak=.8)   # contactors behind the flight deck

def heavy():
    def clunk(seed, k=1., bright=1., dur=.9): r = np.random.default_rng(seed); return modes(S(dur), [(f * k * r.uniform(.96, 1.04), d, g) for f, d, g in [(34, .45, 1.1), (52, .42, 1.2), (81, .34, 1.), (118, .28, .8), (174, .22, .6), (262, .17, .45), (395, .13, .34 * bright), (610, .10, .24 * bright), (930, .075, .15 * bright), (1430, .05, .09 * bright), (2250, .03, .05 * bright)]], seed, .004)
    def rattle(seed, dur, dens, f0=900, sp=.6): r = np.random.default_rng(seed); y = np.zeros(S(dur)); [add(y, modes(S(.05), [(np.exp(r.normal(np.log(f0), sp)), r.uniform(.008, .03), 1)], int(r.integers(1e6)), .0008), dur * r.beta(1, 2.5) * .9, np.exp(r.normal(-1, .7))) for _ in range(int(dens * dur))]; return y / np.abs(y).max()
    y = np.zeros(S(1.3)); add(y, clunk(1, 1.1, 1.3), 0); add(y, clunk(2, 1.5, 1.4, .5), .085, .5); add(y, rattle(3, .5, 60), .01, .10); save(A + 'gear_uplock.wav', tail(room(y, -14, .2, 41)), peak=.95)
    y = np.zeros(S(1.4)); add(y, clunk(4, .92, 1.1), 0); add(y, clunk(5, 1.25, 1.2, .6), .13, .65); add(y, rattle(6, .4, 50, 700), .02, .08); save(A + 'gear_downlock.wav', tail(room(y, -14, .2, 42)), peak=.95)
    y = np.zeros(S(1.2)); add(y, clunk(7, 1.45, .9, .7), 0); add(y, rattle(8, .5, 40, 600), 0, .07); save(A + 'gear_door.wav', tail(room(y, -14, .2, 43)), peak=.95)
    # touchdown: bogie rear then forward axle, strut compression, cabin furnishings
    r = np.random.default_rng(9); n = S(1.8); t = np.arange(n) / SR
    def thud(f0, f1, d): return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .05)) / SR) * np.exp(-6.9 * t / d) * np.minimum(1, t / .006)
    y = thud(46, 22, .7); y = y + add(np.zeros(n), thud(58, 27, .45), .11, .7) + .28 * lowpass(r.normal(size=n), 160, 2) / .075 * np.exp(-t / .16) * .5; add(y, clunk(12, 1.2, .5), .02, .35); add(y, rattle(13, 1.0, 90, 1300, .7), .03, .12); save(A + 'touchdown_main.wav', tail(room(y, -14, .2, 44)), peak=.95)
    y = thud(62, 31, .5) + .25 * lowpass(r.normal(size=n), 260, 2) / .1 * np.exp(-t / .09) * .5; add(y, clunk(14, 1.35, 1.), .01, .6); add(y, rattle(15, .7, 110, 1700, .7), .015, .18); save(A + 'touchdown_nose.wav', tail(room(y, -13, .2, 45)), peak=.95)
    # single joint / centre-line light hit felt through the nose gear
    for v in range(3):
        y = np.zeros(S(.4)); tt = np.arange(len(y)) / SR; y += np.sin(2 * np.pi * (44 + 5 * v) * tt) * np.exp(-tt / .035) + .5 * np.sin(2 * np.pi * (83 + 7 * v) * tt) * np.exp(-tt / .022); y += .22 * lowpass(np.random.default_rng(70 + v).normal(size=len(y)), 420, 2) / .13 * np.exp(-tt / .012); add(y, rattle(16 + v, .12, 60, 1500), .004, .05); save(C + f'joint_{v+1}.wav', tail(room(fade(y, .002, .05), -14, .15, 46 + v)), peak=.9)
        save(C + f'rattle_{v+1}.wav', tail(room(rattle(80 + v, .10, 70, 2100, .55), -9, .14, 50 + v)), peak=.7)
    # tyres spinning up: rubber stick-slip chirp + smoke-hiss
    for v in range(3):
        r = np.random.default_rng(300 + v); n = S(.62); t = np.arange(n) / SR; dur = r.uniform(.20, .30); f = (r.uniform(980, 1150) * (1 - .30 * np.clip(t / dur, 0, 1.4))) * (1 + .035 * lowpass(r.normal(size=n), 90, 2) / .06); ph = 2 * np.pi * np.cumsum(f) / SR; sq = sum(np.sin(k * ph + r.random() * 6) * g for k, g in [(1, 1), (2, .65), (3, .5), (4, .28), (5, .2), (6, .1)])
        env = np.minimum(1, t / .012) * np.exp(-np.clip(t - dur, 0, None) / .045) * (1 + .5 * lowpass(r.normal(size=n), 45, 1) / .05).clip(.1); hs = bandpass(r.normal(size=n), 500, 4200); hs /= hs.std(); y = env * (.5 * sq + .75 * hs * np.exp(-t / .25)); y += .8 * np.sin(2 * np.pi * 70 * t) * np.exp(-t / .04); save(C + f'tyre_chirp_{v+1}.wav', fade(tail(y), .001, .05), peak=.9)
    # windmilling blades: loose wide-chord blades rocking in their dovetails
    for v in range(4): y = modes(S(.12), [(f * np.random.default_rng(400 + v).uniform(.9, 1.1), d, g) for f, d, g in [(420, .05, .5), (980, .04, .9), (1650, .035, 1), (2700, .025, .7), (4300, .015, .35)]], 400 + v, .0009); save(A + f'blade_clack_{v+1}.wav', tail(y), peak=.7)
    # reverser sleeve / spoiler actuators seating
    y = np.zeros(S(.8)); add(y, clunk(20, 1.7, .8, .6), 0, 1); save(A + 'thud_soft.wav', tail(room(lowpass(y, 500), -12, .2, 47)), peak=.9)

def crash():
    r = np.random.default_rng(77); n = S(4.5); t = np.arange(n) / SR; x = np.zeros(n)
    x += 1.2 * lowpass(r.normal(size=n), 120, 2) / .06 * np.exp(-t / .45) * np.minimum(1, t / .004) * .5 + .8 * bandpass(r.normal(size=n), 180, 1800) / .25 * np.exp(-t / .35) * np.clip(1 + .8 * lowpass(r.normal(size=n), 30, 1) / .035, .1, 3) * .35
    g = bandpass(r.normal(size=n), 350, 3800); x += .22 * g / g.std() * np.exp(-np.abs(t - .9) / .8) * np.clip(lowpass(r.normal(size=n), 14, 1) / .022 + .6, 0, 3)          # sheet metal scraping along the ground
    for _ in range(150): add(x, modes(S(.25), [(np.exp(r.normal(np.log(900), .7)), r.uniform(.03, .22), 1) for _ in range(3)], int(r.integers(1e6)), .001), 3.6 * r.beta(1, 2.6), .25 * np.exp(r.normal(-.4, .8)))
    save(A + 'crash.wav', tail(room(np.tanh(1.3 * fade(x, .001, 1.2) / np.abs(x).max() * 1.6), -12, .3, 71)), peak=.95)

# ------------------------------------------------------------------ damage: what crews describe as "a loud bang", a gun shot, gravel, a roar
def damage():
    def boom(seed, f0, f1, d, n): r = np.random.default_rng(seed); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / .03)) / SR) * np.exp(-6.9 * t / d) * np.minimum(1, t / .0015)
    def blast(seed, n, d, lo, hi): r = np.random.default_rng(seed); t = np.arange(n) / SR; x = bandpass(r.normal(size=n), lo, hi); return x / x.std() * np.exp(-t / d) * np.minimum(1, t / .0008)
    def snap(seed, dur=.22, f0=1500, sp=.7, m=6): r = np.random.default_rng(seed); return modes(S(dur), [(np.exp(r.normal(np.log(f0), sp)), r.uniform(.008, .05), r.uniform(.4, 1)) for _ in range(m)], seed, .0005)
    def cracks(seed, n, count, spread, f0=1400, late=2.2): r = np.random.default_rng(seed); y = np.zeros(n); [add(y, snap(int(r.integers(1e6)), .18, f0), spread * r.beta(1, late), np.exp(r.normal(-.6, .8))) for _ in range(count)]; return y / np.abs(y).max()
    hot = lambda x, k: np.tanh(k * x / np.abs(x).max())
    # compressor surge: the pressure wave leaves through the intake, like a shotgun at close range, with a low body
    for v in range(3):
        n = S(1.1); y = 1.0 * boom(500 + v, 92 + 9 * v, 38, .34, n) + .42 * blast(510 + v, n, .035, 90, 2600) + .16 * blast(520 + v, n, .16, 60, 420); save(A + f'surge_bang_{v+1}.wav', tail(room(fade(hot(y, 2.2), .0005, .2), -15, .25, 80 + v)), peak=.95)
    n = S(1.6); t = np.arange(n) / SR; r = np.random.default_rng(530); y = 1.1 * blast(531, n, .018, 120, 9000) + .9 * boom(532, 130, 45, .3, n); fl = np.zeros(n); [add(fl, blast(int(r.integers(1e6)), S(.05), .010, 200, 3000), .12 + k * .062 * (1 + .08 * r.normal()), np.exp(-k * .16)) for k in range(20)]; save(C + 'tyre_burst.wav', tail(room(fade(hot(y + .22 * fl, 2.6), .0004, .25), -15, .22, 84)), peak=.95)
    # carbon laminate cracking: dense, bright, without the ring of metal
    for v in range(3): n = S(1.0); y = cracks(540 + v, n, 46 + 18 * v, .55, 1900, 3) + .35 * boom(550 + v, 150, 70, .16, n) + .20 * blast(560 + v, n, .03, 400, 5200); save(A + f'crack_{v+1}.wav', tail(room(fade(hot(y, 1.8), .0006, .2), -13, .2, 86 + v)), peak=.95)
    # primary structure failing: one enormous crack, tearing, a groan of the remaining structure
    n = S(3.2); t = np.arange(n) / SR; r = np.random.default_rng(570); g = sum(np.sin(2 * np.pi * np.cumsum(f * (1 + .10 * np.exp(-t / .5) + .02 * lowpass(r.normal(size=n), 8, 1) / .013)) / SR) * a for f, a in [(47, 1), (71, .7), (113, .45), (166, .25)]) * np.exp(-t / .8) * np.minimum(1, t / .05)
    y = 1.5 * boom(571, 95, 27, .8, n) + .7 * blast(572, n, .06, 70, 5200) + .75 * cracks(573, n, 190, 1.9, 1300, 2.6) + .28 * g + .10 * blast(574, n, .55, 220, 2400); save(A + 'structure_break.wav', tail(room(fade(hot(y, 2.4), .0005, .6), -12, .3, 90)), peak=.97)
    # a panel or a flap leaving, and what it hits
    n = S(1.4); y = .9 * boom(580, 105, 48, .3, n) + .6 * cracks(581, n, 30, .5, 1100, 3) + .25 * blast(582, n, .05, 150, 3000); add(y, .5 * boom(583, 140, 62, .2, S(.6)), .21); save(A + 'panel_off.wav', tail(room(fade(hot(y, 1.8), .001, .2), -13, .2, 91)), peak=.95)
    # explosive decompression: a clap, then the air rushing out
    n = S(5.0); t = np.arange(n) / SR; r = np.random.default_rng(590); w = lowpass(r.normal(size=n), 900, 1); w = highpass(w, 90, 2); w /= w.std(); y = 1.2 * blast(591, n, .03, 40, 6000) + 1.2 * boom(592, 70, 24, .5, n) + .42 * w * np.exp(-t / 1.3) * np.minimum(1, t / .05); save(A + 'decompression.wav', tail(room(fade(hot(y, 1.8), .0005, 1.2), -13, .3, 92)), peak=.97)
    n = S(.7); y = 1.0 * boom(600, 160, 62, .12, n) + .55 * blast(601, n, .012, 150, 2600); save(A + 'bird_hit.wav', tail(room(fade(hot(y, 1.6), .0008, .1), -13, .2, 93)), peak=.95)
    n = S(1.0); y = add(np.zeros(n), snap(605, .3, 3200, .5, 10), 0) + .6 * cracks(606, n, 26, .3, 4200, 4); save(A + 'glass_crack.wav', tail(room(fade(y, .0004, .1), -12, .2, 94)), peak=.95)
    n = S(6.0); t = np.arange(n) / SR; r = np.random.default_rng(610); w = lowpass(r.normal(size=n), 380, 1); w = highpass(w, 26, 2); w /= w.std(); y = 1.4 * boom(611, 60, 18, 1.1, n) + .8 * w * (np.exp(-t / 1.1) * np.minimum(1, t / .06)) * (1 + .5 * lowpass(r.normal(size=n), 6, 1) / .011).clip(.2); save(A + 'fireball.wav', tail(room(fade(hot(y, 1.7), .001, 1.5), -14, .3, 95)), peak=.97)
    n = S(4.0); t = np.arange(n) / SR; r = np.random.default_rng(620); w = bandpass(r.normal(size=n), 140, 5200); w /= w.std(); y = 1.4 * boom(621, 80, 24, .7, n) + .55 * w * np.exp(-t / .8) * np.minimum(1, t / .03); save(A + 'splash.wav', tail(room(fade(hot(y, 1.9), .001, 1.0), -14, .3, 96)), peak=.97)
    # extinguisher bottle, oxygen mask with its regulator (one breath in 4.2 s, loops)
    n = S(1.8); t = np.arange(n) / SR; r = np.random.default_rng(630); w = highpass(r.normal(size=n), 900, 2); save(A + 'agent.wav', tail(room(fade(w / w.std() * np.exp(-t / .4) * np.minimum(1, t / .01) + .6 * boom(631, 240, 120, .08, n), .001, .3), -14, .2, 97)), peak=.8)
    n = S(4.2); t = np.arange(n) / SR; r = np.random.default_rng(640); a = np.sin(np.pi * np.clip(t / 1.35, 0, 1)) ** .7; b = np.sin(np.pi * np.clip((t - 1.75) / 1.7, 0, 1)) ** 1.1; i = bandpass(r.normal(size=n), 700, 3600); o = bandpass(r.normal(size=n), 180, 1100); i /= i.std(); o /= o.std(); y = .55 * i * a * (1 + .25 * np.sin(2 * np.pi * 31 * t)) + .8 * o * b; [add(y, 3 * snap(641 + k, .05, 2600, .3, 4), x) for k, x in enumerate((.01, 1.38, 1.76))]; save(A + 'mask_breath.wav', np.stack([y, y], 1), peak=.5)

# ------------------------------------------------------------------ warning tones: notes, rhythm and harmonics as measured in recordings of real Airbus cockpits and alarm collections (see SOURCES.md), drawn from scratch here
def warnings():
    spk = lambda x, wet=-24: room(highpass(lowpass(x, 7500, 2), 260, 2), wet, .10, 61)
    def odd(ph, f, soft=1.): return sum(np.where(k * f < 9000, np.sin(k * ph) / k, 0) * (soft if k > 1 else 1) for k in (1, 3, 5, 7, 9))        # square wave as a small loudspeaker gives it: 3rd harmonic -10 dB, 5th -15 dB
    def steps(seq, soft=1.): f = np.concatenate([np.full(S(d), float(q)) for q, d in seq]); return fade(odd(2 * np.pi * np.cumsum(f) / SR, f, soft), .0015, .0015)       # notes that follow each other without a break
    # autopilot off: 1660 and 830 Hz in turns, high-low-high-low-high, 40 ms each; three such bursts, one every 0.4 s
    y = np.zeros(S(1.02)); [add(y, steps([(1660, .04), (830, .04), (1660, .04), (830, .04), (1660, .04)], .85), .4 * k) for k in range(3)]; save(A + 'cavalry_charge.wav', tail(spk(y)), peak=.8)
    # continuous repetitive chime: 1000 Hz struck four times a second; one second, so that the loop is seamless. Single chime: the same note once
    t = np.arange(S(1)) / SR; q = t % .25; y = odd(2 * np.pi * 1000 * t, 1000., .8) * np.exp(-q / .40) * np.minimum(1, q / .003) * np.minimum(1, (.25 - q) / .003); save(A + 'crc.wav', spk(np.tile(y, 3))[S(1):S(2)], peak=.8)
    t = np.arange(S(.5)) / SR; y = odd(2 * np.pi * 1000 * t, 1000., .8) * np.exp(-t / .60) * np.minimum(1, t / .002) * np.where(t < .36, 1, .5 + .5 * np.cos(np.pi * np.clip((t - .36) / .14, 0, 1))); save(A + 'single_chime.wav', tail(spk(y)), peak=.8)
    # approach capability lost: three short ticks of 1627 Hz
    y = np.zeros(S(.6)); [add(y, steps([(1627, .013)]), .01 + .255 * k) for k in range(3)]; save(A + 'triple_click.wav', tail(spk(y)), peak=.8)
    # altitude alert: C chord 512, 640, 768 Hz (4:5:6)
    def chord(d): t = np.arange(S(d)) / SR; return sum(np.sin(2 * np.pi * f * t + i) + .10 * np.sin(4 * np.pi * f * t + 2 * i) for i, f in enumerate((512, 640, 768)))
    save(A + 'c_chord.wav', tail(spk(fade(chord(1.25), .006, .03))), peak=.7); save(A + 'c_chord_loop.wav', spk(chord(4))[S(1):S(3)], peak=.7)
    # cricket of the stall warning: a trill between 1660 and 950 Hz, 60 ms a note, for one second; then the voice twice
    cr = spk(steps([(1660, .06), (950, .06)] * 8, .6))[:S(1.06)]; save(A + 'cricket.wav', cr, peak=.7)
    for v, o in ((A + 'voice/stall.wav', 'stall_loop'), (A + 'voice_male/stall.wav', 'stall_loop_male')):
      if os.path.exists(v): _, s = load(v); c = cr / np.abs(cr).max() * .42; s = s / np.abs(s).max() * .95; g = np.zeros((S(.05), 2)); save(A + o + '.wav', np.concatenate([c, s, g, s, g]))
    # call buzzer: 300 Hz square wave, two pulls
    y = np.zeros(S(1.5)); [add(y, steps([(300, d)]), at) for at, d in ((0, .65), (.75, .70))]; save(A + 'buzzer.wav', tail(spk(y)), peak=.6)

# ------------------------------------------------------------------ cabin signals, radio, door, wipers, printer
def cabin():
    spk = lambda x, wet=-18, hi=5200: room(highpass(lowpass(x, hi, 2), 260, 2), wet, .16, 62)
    def bell(f, hold, rel, n): t = np.arange(S(n)) / SR; return sum(g * np.sin(2 * np.pi * f * k * t) for k, g in [(1, 1), (2, .06), (3, .04)]) * np.exp(-np.maximum(0, t - hold) / rel) * np.minimum(1, t / .004)
    # calls: high-low chime, 588 and 496 Hz (once for a station, three times for an emergency); signs: the low note alone, short, as recorded in an A350 cabin
    def hilo(y, at): add(y, bell(588, .12, .06, .6), at); add(y, bell(496, .42, .08, 1.1), at + .34)
    y = np.zeros(S(1.7)); hilo(y, 0); save(A + 'chime_hilo.wav', tail(spk(y)), peak=.8)
    y = np.zeros(S(4.2)); [hilo(y, k * 1.25) for k in range(3)]; save(A + 'chime_emer.wav', tail(spk(y)), peak=.8)
    save(A + 'chime_low.wav', tail(spk(bell(496, .05, .067, .8))), peak=.8)
    # ground crew horn in the nose gear bay; evacuation signal: both loop
    n = S(2); t = np.arange(n) / SR; y = sum(k ** -.55 * np.sin(2 * np.pi * 410 * k * t + k) for k in range(1, 14)) + .8 * sum(k ** -.6 * np.sin(2 * np.pi * 492 * k * t + 2 * k) for k in range(1, 11)); save(A + 'ground_horn.wav', y * (1 + .1 * np.sin(2 * np.pi * 7 * t)), rms=.2)
    n = S(1.2); t = np.arange(n) / SR; g = np.clip(np.minimum(t / .008, (.62 - t) / .02), 0, 1); y = g * (np.sin(2 * np.pi * 950 * t) + .55 * np.sin(2 * np.pi * 2850 * t) + .30 * np.sin(2 * np.pi * 4750 * t)); save(A + 'evac_horn.wav', y, peak=.7)
    # datalink message waiting: rings like a telephone; distress beacon: falling sweep three times a second (1600 -> 300 Hz)
    n = S(1.35); t = np.arange(n) / SR; g = np.clip(np.minimum(t / .01, (1.1 - t) / .12), 0, 1) * (.35 + .65 * (np.sin(2 * np.pi * 20 * t) > 0)); y = lowpass(g, 220, 1) * (np.sin(2 * np.pi * 1400 * t) + .7 * np.sin(2 * np.pi * 1750 * t) + .2 * np.sin(2 * np.pi * 3500 * t)); save(A + 'atc_ring.wav', tail(spk(y)), peak=.7)
    n = S(1); t = (np.arange(n) / SR * 3) % 1; f = 1600 * (300 / 1600) ** t; y = lowpass(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 2700, 2); save(A + 'elt.wav', y, rms=.2)
    # small thermal printer: stepper motor and paper, then the tear bar
    r = np.random.default_rng(700); n = S(2.9); t = np.arange(n) / SR; on = np.clip(np.minimum(t / .02, (2.3 - t) / .03), 0, 1) * (.55 + .45 * (np.sin(2 * np.pi * 7.5 * t) > -.3)); y = on * (.6 * lowpass(signal.square(2 * np.pi * 312 * t, .3), 2600) + .35 * bandpass(r.normal(size=n), 1500, 5200) / .3 * .5 + .25 * np.sin(2 * np.pi * 936 * t))
    q = bandpass(r.normal(size=S(.22)), 1800, 9000) * np.hanning(S(.22)) ** .5; add(y, q / np.abs(q).max(), 2.5, .8); save(A + 'printer.wav', tail(room(y, -14, .2, 101)), peak=.7)
    # flight deck door: latch, swing, seal / slam with the electric strikes
    def tk(seed, sp, d=.2): return modes(S(d), sp, seed, .0008)
    y = np.zeros(S(1.2)); add(y, tk(710, [(240, .05, 1), (900, .03, .7), (2100, .02, .6)]), 0, .7); add(y, tk(711, [(330, .04, .8), (1500, .02, .6)]), .11, .5); q = bandpass(r.normal(size=S(.7)), 120, 900) * np.hanning(S(.7)); add(y, q / np.abs(q).max(), .16, .16); save(A + 'door_open.wav', tail(room(y, -13, .22, 102)), peak=.8)
    y = np.zeros(S(1.2)); q = bandpass(r.normal(size=S(.35)), 120, 800) * np.linspace(0, 1, S(.35)) ** 2; add(y, q / np.abs(q).max(), 0, .14); add(y, tk(712, [(74, .20, 1.3), (118, .16, 1), (260, .07, .8), (900, .03, .4), (2300, .02, .3)], .5), .34, 1); add(y, tk(713, [(700, .03, .8), (1900, .02, .8), (3300, .012, .5)]), .45, .45); save(A + 'door_close.wav', tail(room(y, -13, .22, 103)), peak=.9)
    y = np.zeros(S(.3)); add(y, tk(714, [(420, .03, 1), (1300, .02, .8), (2900, .012, .6)], .12), 0); add(y, tk(715, [(380, .03, .7), (1700, .015, .5)], .1), .028, .6); save(A + 'door_strike.wav', tail(room(y, -14, .18, 104)), peak=.8)
    # wiper arm reversing at the end of its stroke; repellent spray
    y = np.zeros(S(.35)); add(y, tk(716, [(96, .09, 1), (190, .06, .7), (520, .03, .35)], .25), 0); save(A + 'wiper_end.wav', tail(room(y, -14, .18, 105)), peak=.8)
    n = S(.75); t = np.arange(n) / SR; w = bandpass(r.normal(size=n), 1200, 7000); save(A + 'repellent.wav', tail(room(fade(w / w.std() * np.clip(np.minimum(t / .02, (.45 - t) / .1), 0, 1), .001, .1), -16, .15, 106)), peak=.7)

if __name__ == '__main__':
    only = sys.argv[2:] or ['loops', 'clicks', 'heavy', 'crash', 'damage', 'warnings', 'cabin']
    for k in only: globals()[k](); print(k, 'done')
