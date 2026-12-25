#!/usr/bin/env python3
"""The music of the making-of film, calculated from nothing: 96 beats a minute, 43 bars, D minor.  usage: music.py out.wav"""
import sys, numpy as np
from scipy import signal
from scipy.io import wavfile
SR = 48000; BPM = 96; B = 60 / BPM; BAR = 4 * B; BARS = 43; N = int((BARS * BAR + 3) * SR); rng = np.random.default_rng(7)
L = {k: np.zeros((N, 2)) for k in ('pad', 'arp', 'bass', 'drum', 'fx')}
f0 = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(k, t, x, g=1., pan=0.):
    i = int(t * SR); x = x[:max(0, N - i)]
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414
    L[k][i:i + len(x)] += g * x
def env(n, a, r): t = np.arange(n) / SR; d = n / SR; return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1) ** 1.5
def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def partials(f, n, amps, det=0.): t = np.arange(n) / SR; return sum(a * np.sin(2 * np.pi * f * (k + 1) * (1 + det) * t + k * 1.3) for k, a in enumerate(amps) if f * (k + 1) < 16000)
CH = {'Dm': (50, 57, 60, 64, 65), 'Bb': (46, 53, 57, 62, 65), 'F': (41, 53, 57, 60, 67), 'C': (48, 55, 60, 62, 64), 'Gm': (43, 55, 58, 62, 65), 'A': (45, 52, 57, 61, 64)}
SEQ = ['Dm', 'Bb', 'F', 'C']; prog = []
for b in range(BARS): prog.append(SEQ[b % 4])
for b in (14, 15, 16): prog[b] = ('Bb', 'Gm', 'A')[b - 14]
for b in (17, 18, 19, 20): prog[b] = 'Dm'
for b in (29, 30, 31): prog[b] = ('Bb', 'Gm', 'A')[b - 29]
for b in (39, 40, 41, 42): prog[b] = ('Bb', 'C', 'Dm', 'Dm')[b - 39]
def pad(b, g, bright):
    n = int((BAR + 1.2) * SR); e = env(n, .5, 1.3)
    for i, m in enumerate(CH[prog[b]]):
        for det, p in ((-.0022, -.7), (.0019, .7), (0, 0)): put('pad', b * BAR, lp(partials(f0(m), n, [1, .5, .33, .22, .15, .1, .07][:bright], det) * e, 900 + 500 * bright), g * .05, p)
def pluck(m, d=.42, br=.5): n = int(d * SR); t = np.arange(n) / SR; return partials(f0(m), n, [1, .55 * br, .4 * br, .16 * br, .1 * br]) * np.exp(-t * 9) * np.minimum(1, t / .003)
def arp(b, g, br, step=4):
    c = [m + 12 for m in CH[prog[b]][1:]]; pat = [0, 2, 1, 3, 2, 0, 3, 1, 0, 2, 3, 1, 2, 3, 1, 0]
    for i in range(0, 16, 4 // step if step < 4 else 1):
        m = c[pat[i] % len(c)] + (12 if i % 8 in (3, 6) else 0); t = b * BAR + i * B / 4
        put('arp', t, pluck(m, .5, br), g * (.10 if i % 4 else .13), .55 * np.sin(i * 1.7)); put('arp', t + .75 * B, pluck(m, .35, br * .6), g * .035, -.6 * np.sin(i * 1.7))
def bass(b, g, busy):
    r = CH[prog[b]][0] - 12; r += 12 if r < 33 else 0
    for i in ((0, 1.5, 2.5, 3.5) if busy else (0,)):
        n = int((.45 if busy else 3.6) * B * SR); t = np.arange(n) / SR; put('bass', (b * 4 + i) * B, np.tanh(1.5 * partials(f0(r), n, [1, .35, .12])) * env(n, .008, .12 if busy else 1.2), g * .26)
def kick(t, g=1): n = int(.38 * SR); x = np.arange(n) / SR; put('drum', t, np.sin(2 * np.pi * (46 * x + 95 / 28 * (1 - np.exp(-28 * x)))) * np.exp(-x * 9) + .25 * lp(rng.normal(size=n), 3500) * np.exp(-x * 260), g * .55)
def clap(t, g=1): n = int(.3 * SR); x = np.arange(n) / SR; y = hp(lp(rng.normal(size=n), 6500), 900); put('drum', t, y * (np.exp(-x * 24) + .6 * np.exp(-((x - .012) * 300) ** 2)), g * .13)
def hat(t, g=1, o=False): n = int((.22 if o else .06) * SR); x = np.arange(n) / SR; put('drum', t, hp(rng.normal(size=n), 7500) * np.exp(-x * (16 if o else 75)), g * .055, .25)
def beat(b, g=1, full=True):
    for i in range(4): kick((b * 4 + i) * B, g); [hat((b * 4 + i + .25 * k) * B, g * (.6 if k % 2 else 1), k == 2) for k in range(4)] if full else None
    if full: clap((b * 4 + 1) * B, g); clap((b * 4 + 3) * B, g)
def boom(t, g): n = int(3.2 * SR); x = np.arange(n) / SR; put('fx', t, np.sin(2 * np.pi * (31 * x + 40 / 6 * (1 - np.exp(-6 * x)))) * np.exp(-x * 1.5) + .35 * lp(rng.normal(size=n), 420) * np.exp(-x * 3), g * .75)
def rise(t0, d, g):
    n = int(d * SR); y = rng.normal(size=n); k = 24; o = np.zeros(n)
    for i in range(k):
        a, b = n * i // k, n * (i + 1) // k; f = 300 * 2 ** (5 * (i + .5) / k); z = signal.sosfilt(signal.butter(2, [f * .7, min(f * 1.5, 20000)], 'band', fs=SR, output='sos'), y[max(0, a - 2000):b + 480])[a - max(0, a - 2000):]; w = np.ones(len(z)); m = min(480, len(z)); w[:m] = np.linspace(0, 1, m) if i else 1; w[-480:] *= np.linspace(1, 0, 480); o[a:a + len(z)] += (z * w)[:n - a]
    put('fx', t0, o * np.linspace(0, 1, n) ** 2, g * .30)
for b in range(BARS):
    pad(b, 1.0 if b < 3 or 14 <= b < 17 or 29 <= b < 32 or b >= 39 else .8, 3 if b < 3 or 14 <= b < 21 or 27 <= b < 32 else 6)
    if 3 <= b < 14: arp(b, .55 + .1 * min(4, b - 3), .5 + .07 * min(6, b - 3))
    if 21 <= b < 27 or 32 <= b < 39: arp(b, 1.0, .95)
    if 27 <= b < 29: arp(b, .5, .3)
    if 39 <= b < 41: arp(b, .6 - .25 * (b - 39), .5)
    if 6 <= b < 14 or 21 <= b < 27 or 32 <= b < 39: bass(b, 1, True); beat(b, .8 if b < 8 else 1, b >= 8)
    elif 17 <= b < 21 or 27 <= b < 29 or b in (39, 41): bass(b, .8, False)
for t in (4, 12, 20, 30, 38): rise(t * BAR, 2 * BAR if t != 12 else 2 * BAR, .9) if t in (4, 30) else None
rise(20 * BAR, BAR, .8); [boom(b * BAR, g) for b, g in ((6, 1), (14, .7), (17, .6), (21, 1), (29, .7), (32, 1), (39, .9))]
duck = np.ones(N)
for b in range(BARS):
    if 6 <= b < 14 or 21 <= b < 27 or 32 <= b < 39:
        for i in range(4): a = int((b * 4 + i) * B * SR); n = int(.30 * SR); duck[a:a + n] = np.minimum(duck[a:a + n], .45 + .55 * (np.arange(n) / n) ** .8)
ir = rng.normal(size=(int(2.6 * SR), 2)) * np.exp(-np.arange(int(2.6 * SR)) / SR * 2.6)[:, None]; ir = lp(hp(ir, 250), 6500); ir /= np.sqrt((ir ** 2).sum(0))
wet = lambda x, g: x + g * np.stack([signal.fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
mix = .72 * wet(L['pad'], .35) * duck[:, None] + 1.5 * wet(L['arp'], .45) * (.4 + .6 * duck[:, None]) + L['bass'] * duck[:, None] + wet(L['drum'], .06) + wet(L['fx'], .3)
mix = hp(mix, 28); mix *= .5 / np.sqrt((mix[int(22 * BAR * SR):int(26 * BAR * SR)] ** 2).mean()) * .36; mix = np.tanh(mix * 1.15) / 1.15
fade = int(4 * SR); end = int(BARS * BAR * SR); mix[end - fade:end] *= (np.linspace(1, 0, fade) ** 1.2)[:, None]; mix = mix[:end]
wavfile.write(sys.argv[1], SR, (np.clip(mix, -1, 1) * 32767).astype('<i2'))
for b in range(0, BARS, 3): print(b, [round(float(np.sqrt((v[int(b * BAR * SR):int((b + 1) * BAR * SR)] ** 2).mean())), 3) for v in list(L.values()) + [mix]])
