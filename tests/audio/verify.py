#!/usr/bin/env python3
"""Numerical checks on the WAVs rendered by audiotest.   usage: verify.py <repo root> <out dir>"""
import sys, os, glob
import numpy as np
R, O = sys.argv[1], sys.argv[2]; sys.path.insert(0, R + '/tools/audio')
from dsp import *
bad = 0
def ck(n, v, lo, hi, u=''):
    global bad; ok = lo <= v <= hi; bad += not ok; print(f"  {'ok    ' if ok else 'FAILED'} {n:62s} {v:9.2f} {u:5s} [{lo:g} .. {hi:g}]")
W = {n: load(f'{O}/{n}.wav')[1] for n in ('start', 'takeoff', 'climb', 'cruise', 'approach', 'flyby', 'flyover', 'walkaround', 'landing', 'views', 'alerts', 'clicks', 'cockpit', 'outside')}
import json, re                                                                     # the engine of the aircraft that audiotest played (AC_TYPE)
_j = json.loads(re.sub(r'^\s*//.*$', '', open(f"{R}/aircraft/{os.environ.get('AC_TYPE', 'a350-900')}/sounds/sounds.json").read(), flags=re.M)); H1 = next(s for s in _j['shafts'] if s['name'].startswith('n1'))['hz']['factor']; Z = int(re.search(r'"blades":\s*(\d+)', json.dumps(_j)).group(1))
cut = lambda n, a, b: W[n][int(a * SR):int(b * SR)]
def peak(x, lo, hi, nfft=1 << 17):
    m = x.mean(1) if x.ndim == 2 else x; m = m * np.hanning(len(m)); F = np.abs(np.fft.rfft(m, max(nfft, len(m)))); f = np.fft.rfftfreq(max(nfft, len(m)), 1 / SR); q = (f > lo) & (f < hi); return f[q][np.argmax(F[q])]
print('tones')
F = Z * H1 * 90; ck(f'climb, N1 90 %: fan blade passing = {Z} x {H1 * 100:.1f} Hz x 0.90', peak(cut('climb', 5, 15), F * .965, F * 1.032), F * .9955, F * 1.0055, 'Hz')
ck('cruise, N1 83 %: fan blade passing', peak(cut('cruise', 5, 35), F * 83 / 90 * .962, F * 83 / 90 * 1.034), F * 83 / 90 * .9955, F * 83 / 90 * 1.0065, 'Hz')
x = cut('climb', 2, 18).mean(1); f, P = signal.welch(x, SR, nperseg=1 << 17); lines = [90 * H1 * k for k in range(4, 20)]; pr = [10 * np.log10(P[np.abs(f - l).argmin() - 6:np.abs(f - l).argmin() + 9].max() / np.median(P[(f > l - 18) & (f < l + 18)])) for l in lines]; ck('climb: buzz-saw orders 4..19 standing > 6 dB above the noise', sum(p > 6 for p in pr), 6 if Z == 22 else 2, 16)
c = 331.3 * np.sqrt(288.15 / 273.15); M = 165 * .5144 / c; f0 = Z * H1 * 88
ck('fly-by approaching: blade passing raised by Doppler', peak(cut('flyby', 6, 7.5), f0 / (1 - M) * .94, f0 / (1 - M) * 1.08) / (f0 / (1 - M)), .99, 1.01); ck('fly-by receding: blade passing lowered by Doppler (2nd harm.)', peak(cut('flyby', 20.5, 22.5), 2 * f0 / (1 + M) * .945, 2 * f0 / (1 + M) * 1.037) / (2 * f0 / (1 + M)), .985, 1.015)
print('levels')
ck('cruise, flight deck', lufs(W['cruise']), -21.5, -18.5, 'LUFS'); ck('climb, flight deck', lufs(W['climb']), -20, -15.5, 'LUFS'); ck('parked, packs on', lufs(cut('start', 0, 4)), -32, -25, 'LUFS'); ck('final approach', lufs(cut('approach', 55, 61)), -28, -21, 'LUFS'); ck('take-off roll 100-140 kt', lufs(cut('takeoff', 34, 44)), -23, -15, 'LUFS'); ck('reverse, flight deck', lufs(cut('approach', 108, 114)), -20, -13, 'LUFS')
ck('take-off fly-by at 130 m, max momentary', lufs(W['flyby'], False).max(), -17, -11, 'LUFS'); ck('approach fly-over at 90 m, max momentary', lufs(W['flyover'], False).max(), -22, -14, 'LUFS'); ck('chase view, climb thrust', lufs(cut('views', 4, 11)), -19, -13, 'LUFS'); ck('wing view next to an engine, climb thrust', lufs(cut('views', 19, 20.8)), -15 if Z == 22 else -17, -8.5, 'LUFS'); ck('ground idle ahead at 30 m', lufs(cut('walkaround', 0, 4)), -30, -20, 'LUFS')
for n, w in W.items(): ck(f'{n}: sample peak', 20 * np.log10(np.abs(w).max()), -60, -1.4, 'dBFS')
print('alerts above the ambient noise (max momentary - ambient)')
bg = lufs(cut('alerts', 6.8, 7.9)); mx = lambda n, a, b: lufs(cut(n, a, b), False).max()
for n, a, b, k in (('continuous repetitive chime', 2, 6, 5), ('single chime', 7.9, 9.4, 4), ('AP disconnect', 11, 13, 5), ('stall', 16, 21, 6), ('altitude C-chord', 23, 26, 3), ('SINK RATE', 28, 30, 6), ('PULL UP', 30.2, 31.4, 6), ('MINIMUM', 54.4, 55.6, 6)): ck(n, mx('alerts', a, b) - bg, k, 14, 'LU')
for n, a, b, bg_, k in (('from outside, climb: AP disconnect', 4, 6, (2, 3.8), 2), ('from outside, climb: SINK RATE', 8, 10, (2, 3.8), 2), ('from outside, approach: 50', 14, 15, (12.8, 13.9), 3), ('from outside, approach: RETARD (woman)', 16, 17.2, (12.8, 13.9), 3), ('from outside, approach: ROTATE (man)', 22, 23.2, (12.8, 13.9), 3)): ck(n, mx('outside', a, b) - lufs(cut('outside', *bg_)), k, 22, 'LU')
a = cut('alerts', 11, 13).mean(1); a = highpass(a, 500, 4); e = np.sqrt(np.convolve(a * a, np.ones(S5 := int(.01 * SR)) / S5, 'same')); on = e > .35 * e.max(); k = np.flatnonzero(on)[0]; ck('AP disconnect: high note', peak(a[k:k + int(.036 * SR)], 1300, 2000), 1645, 1675, 'Hz'); ck('AP disconnect: low note, 40 ms later', peak(a[k + int(.044 * SR):k + int(.078 * SR)], 600, 1100), 815, 845, 'Hz')
ups = np.flatnonzero(on[1:] & ~on[:-1]) / SR; ups = [u for i, u in enumerate(ups) if i == 0 or u - ups[i - 1] > .15]; ck('AP disconnect: bursts', len(ups), 3, 3); ck('AP disconnect: one burst every', np.diff(ups).mean() if len(ups) > 1 else 0, .39, .41, 's')
ck('AP disconnect silenced by a second press: falls by', mx('alerts', 63, 63.4) - lufs(cut('alerts', 63.9, 64.9)), 4, 40, 'LU')
c = highpass(cut('alerts', 3, 5).mean(1), 700, 4); e = np.sqrt(np.convolve(c * c, np.ones(S5) / S5, 'same')); q = np.abs(np.fft.rfft(e - e.mean(), 1 << 18)); f = np.fft.rfftfreq(1 << 18, 1 / SR); s_ = (f > 1) & (f < 8); ck('continuous repetitive chime: strokes per second', f[s_][q[s_].argmax()], 3.9, 4.1)
print('cockpit controls (level above the parked flight deck)')
bg = lufs(cut('cockpit', .5, 2.8)); mx = lambda a, b: lufs(cut('cockpit', a, b), False).max()
for n, a, b, k, h in (('cabin call chime', 3, 5, 3, 22), ('emergency call chime', 6, 10, 3, 22), ('sign chime', 11, 13, 3, 22), ('datalink ring', 14, 16, 8, 30), ('printer', 17, 20, 3, 24), ('door opens and closes', 21, 23.6, 3, 28), ('ground crew horn, heard inside', 24, 26, 2, 20), ('evacuation signal', 27, 29.5, 6, 28), ('recorder test tone', 31, 33, 3, 22), ('navaid ident', 34, 37, 2, 22), ('distress beacon', 38, 40, 3, 24), ('wipers', 41, 46, 2, 22), ('rain repellent', 47, 48, 1, 20), ('controller', 49, 54, 6, 28), ('ground crew', 55, 59, 6, 28), ('co-pilot', 60, 63, 6, 28)): ck(n, mx(a, b) - bg, k, h, 'LU')
ck('ident tone', peak(cut('cockpit', 34, 37), 600, 2000), 1012, 1028, 'Hz'); ck('recorder tone', peak(cut('cockpit', 31, 33), 400, 1500), 596, 604, 'Hz')
f, P = signal.welch(cut('cockpit', 49.2, 53).mean(1), SR, nperseg=4096); ck('controller: share of energy inside 300-3400 Hz', P[(f > 280) & (f < 3500)].sum() / P[f > 200].sum(), .85, 1)
print('voices'); worst = 1; n = 0
for p in sorted(glob.glob(R + '/aircraft/a350-900/sounds/voice/*.wav')):
    _, v = load(p); f, P = signal.welch(v.mean(1), SR, nperseg=2048); s = P[(f > 170) & (f < 6000)].sum() / P.sum(); worst = min(worst, s); n += 1
    base = os.path.basename(p)[:-4]
    if base in ('50', '40', '30', '20', '10', '5', 'retard'): ck(f'{base}: length', len(v) / SR, .25, .66, 's')
ck('voice files', n, 45, 99); ck('smallest share of energy inside 170-6000 Hz (a woman speaks at 190 Hz)', worst, .75, 1)
print('all passed' if not bad else f'{bad} FAILED'); sys.exit(bad > 0)
