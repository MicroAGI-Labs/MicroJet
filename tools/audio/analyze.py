#!/usr/bin/env python3
"""Spectrogram PNG + level statistics of rendered WAVs.   usage: analyze.py out.png a.wav [b.wav ...] [--fmax 12000] [--lin] [--t0 s --t1 s]"""
import sys, os, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
def cmap(v):
    p = np.array([[0, 0, 4], [40, 11, 84], [101, 21, 110], [159, 42, 99], [212, 72, 66], [245, 125, 21], [250, 193, 39], [252, 255, 164]], float); x = np.clip(v, 0, 1) * (len(p) - 1); i = np.minimum(x.astype(int), len(p) - 2); f = (x - i)[..., None]; return (p[i] * (1 - f) + p[i + 1] * f).astype(np.uint8)
def spectro(x, w, h, fmin, fmax, lin, nfft=8192, lo=-105, hi=-35):
    m = x.mean(1) if x.ndim == 2 else x; hop = max(1, (len(m) - nfft) // w); win = np.hanning(nfft); idx = np.arange(0, len(m) - nfft, hop)[:w]; S = np.empty((nfft // 2 + 1, len(idx)))
    for k, i in enumerate(idx): S[:, k] = np.abs(np.fft.rfft(m[i:i + nfft] * win)) / win.sum() * 2
    f = np.linspace(fmin, fmax, h) if lin else np.geomspace(fmin, fmax, h); b = f * nfft / SR; i = np.minimum(b.astype(int), nfft // 2 - 1); t = (b - i)[:, None]; D = 20 * np.log10(S[i] * (1 - t) + S[i + 1] * t + 1e-9)
    if not lin: D += 0
    return Image.fromarray(cmap((D[::-1] - lo) / (hi - lo))).resize((w, h)), f
def stats(n, x):
    y = x if x.ndim == 2 else np.stack([x, x], 1); m = lufs(y, False); d = np.abs(np.diff(y, axis=0)).max(); return f'{n:14s} {len(x)/SR:6.1f}s  LUFS-I {lufs(y):6.1f}  momentary {np.percentile(m,5):6.1f} .. {m.max():6.1f}  peak {20*np.log10(np.abs(y).max()+1e-9):6.1f} dBFS  rms {10*np.log10((y**2).mean()+1e-12):6.1f}  max step {d:.3f}  L/R corr {np.corrcoef(y.T)[0,1]:.2f}  clipped {(np.abs(y)>=.9999).sum()}'
def bands(x):
    """1/3-octave levels, dB re full scale."""
    m = x.mean(1) if x.ndim == 2 else x; f, P = signal.welch(m, SR, nperseg=16384); o = {}
    for k in range(-15, 13): c = 1000 * 2 ** (k / 3); q = (f >= c * 2 ** (-1 / 6)) & (f < c * 2 ** (1 / 6)); o[c] = 10 * np.log10(P[q].sum() * (f[1] - f[0]) + 1e-14)
    return o
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('png'); ap.add_argument('wav', nargs='+'); ap.add_argument('--fmin', type=float, default=25); ap.add_argument('--fmax', type=float, default=12000); ap.add_argument('--lin', action='store_true'); ap.add_argument('--t0', type=float, default=0); ap.add_argument('--t1', type=float, default=1e9); ap.add_argument('--nfft', type=int, default=8192); ap.add_argument('--height', type=int, default=300); ap.add_argument('--lo', type=float, default=-105); ap.add_argument('--hi', type=float, default=-35); ap.add_argument('--bands', action='store_true'); a = ap.parse_args()
    W, H, ML, MB, MT = 1100, a.height, 52, 18, 16; L = 46; im = Image.new('RGB', (ML + W + 8, (MT + H + L + MB) * len(a.wav)), 'white'); d = ImageDraw.Draw(im)
    try: ft = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 10)
    except OSError: ft = ImageFont.load_default()
    for k, p in enumerate(a.wav):
        sr, x = load(p); assert sr == SR; x = x[int(a.t0 * SR):int(min(len(x) / SR, a.t1) * SR)]; n = os.path.splitext(os.path.basename(p))[0]; s = stats(n, x); print(s); a.bands and print('   1/3 oct:', ' '.join(f'{c:.0f}:{v:.0f}' for c, v in bands(x).items())); y = (MT + H + L + MB) * k; sp, f = spectro(x, W, H, a.fmin, a.fmax, a.lin, a.nfft, a.lo, a.hi); im.paste(sp, (ML, y + MT)); d.text((ML, y + 2), s, fill='black', font=ft)
        for q in ([25, 50, 100, 200, 400, 800, 1600, 3200, 6400, 12000] if not a.lin else np.linspace(a.fmin, a.fmax, 9)):
            if a.fmin <= q <= a.fmax: v = (q - a.fmin) / (a.fmax - a.fmin) if a.lin else np.log(q / a.fmin) / np.log(a.fmax / a.fmin); yy = y + MT + H - v * H; d.text((4, yy - 6), f'{q:6.0f}', fill='black', font=ft); d.line([(ML - 5, yy), (ML, yy)], fill='black')
        T = len(x) / SR; m = lufs(x if x.ndim == 2 else np.stack([x, x], 1), False); y0 = y + MT + H; g = lambda v: y0 + L - (np.clip(v, -50, 0) + 50) / 50 * L; d.rectangle([ML, y0, ML + W, y0 + L], outline='#888'); [d.line([(ML, g(v)), (ML + W, g(v))], fill='#ddd') for v in (-40, -30, -20, -10)]; d.text((2, g(-20) - 6), '-20LUFS', fill='black', font=ft)
        pts = [(ML + (i * .1 + .2) / T * W, g(v)) for i, v in enumerate(m)]; len(pts) > 1 and d.line(pts, fill='#c03010', width=1); st = 5 if T > 25 else 1 if T > 4 else .2
        for q in np.arange(0, T, st): d.text((ML + q / T * W - 4, y0 + L + 3), f'{a.t0+q:g}', fill='black', font=ft); d.line([(ML + q / T * W, y0 + L), (ML + q / T * W, y0 + L + 3)], fill='black')
    im.save(a.png)
if __name__ == '__main__': main()
