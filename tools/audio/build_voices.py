#!/usr/bin/env python3
"""Generates the synthetic callout voices with the open speech model Kokoro-82M and gives them a cockpit-loudspeaker character. Nothing is played.
usage: build/tts/v/bin/python tools/audio/build_voices.py [--voice af_heart] <out dir>   (sounds/voice: af_heart, sounds/voice_male: --voice am_michael)
once before: uv venv build/tts/v; uv pip install --python build/tts/v/bin/python kokoro-onnx soundfile scipy; put kokoro-v1.0.onnx and voices-v1.0.bin (releases of github.com/thewh1teagle/kokoro-onnx) into build/tts"""
import sys, os, subprocess, tempfile, argparse, time
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
# file: (text for say, longest acceptable duration s, start rate wpm). Slots follow the callout queue of the flight-warning model.
V = {
 '2500': ('twenty five hundred.', 1.15, 185), '2000': ('two thousand.', .85, 185), '1000': ('one thousand.', .80, 185), '500': ('five hundred.', .78, 185), '400': ('four hundred.', .74, 185), '300': ('three hundred.', .74, 185), '200': ('two hundred.', .72, 185), '100': ('one hundred.', .72, 185),
 '60': ('sixty.', .62, 190), '50': ('fifty.', .60, 190), '40': ('forty.', .50, 190), '30': ('thirty.', .50, 190), '20': ('twenty.', .50, 190), '10': ('ten.', .42, 185), '5': ('five.', .46, 185),
 'retard': ('retard!', .66, 180), 'v1': ('vee, one.', .70, 200), 'rotate': ('rotate!', .66, 175), 'minimum': ('minimum.', .62, 175), 'hundred_above': ('hundred above.', .84, 180),
 'sink_rate': ('sink rate. sink rate.', 1.75, 185), 'pull_up': ('Pull up', .66, 165), 'terrain': ('terrain. terrain.', 1.7, 185), 'terrain_ahead': ('terrain ahead.', 1.0, 185), 'bank_angle': ('bank angle. bank angle.', 1.8, 190), 'dont_sink': ("don't sink. don't sink.", 1.75, 185),
 'too_low_gear': ('too low, gear.', 1.15, 185), 'too_low_flaps': ('too low, flaps.', 1.2, 185), 'too_low_terrain': ('too low, terrain.', 1.25, 185), 'glideslope': ('glide slope.', .85, 180), 'stall': ('stall!', .56, 165), 'speed': ('speed. speed. speed.', 1.9, 190),
 'windshear': ('wind shear. wind shear. wind shear.', 2.4, 200), 'windshear_ahead': ('wind shear ahead.', 1.2, 190), 'go_around_windshear': ('go around. wind shear ahead.', 1.9, 195), 'priority_left': ('priority left.', .95, 180), 'priority_right': ('priority right.', .95, 180), 'dual_input': ('dual input.', .85, 180), 'pitch': ('pitch. pitch', 1.05, 180),
 'runway_too_short': ('runway too short.', 1.15, 185), 'if_wet': ('if wet, runway too short.', 1.6, 190), 'max_braking': ('brake, max braking.', 1.3, 190), 'max_reverse': ('set max reverse.', 1.15, 185), 'keep_max_reverse': ('keep max reverse.', 1.15, 185),
 'traffic': ('traffic. traffic.', 1.3, 185), 'climb': ('climb. climb.', 1.2, 185), 'descend': ('descend. descend.', 1.4, 185), 'adjust_vs': ('adjust vertical speed. adjust.', 2.0, 195), 'clear_of_conflict': ('clear of conflict.', 1.15, 185),
 'approaching_minimum': ('approaching minimum.', 1.1, 185), 'plus_hundred': ('plus hundred.', .8, 185),
 'airspeed_low': ('airspeed low.', 1.1, 185), 'minimums': ('minimums.', .75, 175), 'approaching_minimums': ('approaching minimums.', 1.2, 185)}   # Boeing only: aircraft/common/boeing/sounds/voice (--voice am_michael --only airspeed_low)

KOKORO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../build/tts'); _k = None
def say(voice, text, rate):
    """Kokoro-82M (Apache 2.0, https://huggingface.co/hexgrad/Kokoro-82M). rate: words a minute as in the table; 1.0 is about 175."""
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(KOKORO + '/kokoro-v1.0.onnx', KOKORO + '/voices-v1.0.bin')
    parts = [w for w in text.split('. ') if w]                                                                     # "terrain. terrain.": one recording played twice, as the real computer does
    if len(parts) > 1 and len({w.strip('.!') for w in parts}) == 1:
        one = trim(say(voice, parts[-1], rate)); w = parts[-1].strip('.!'); one = clean_end(one, CLEAN[w]) if w in CLEAN else one; return np.concatenate([np.concatenate([one, np.zeros(int(.11 * SR))]) for _ in parts])
    x, sr = _k.create(text, voice=voice, speed=float(min(2.0, max(.5, rate / 175))), lang='en-gb' if voice[0] == 'b' else 'en-us')
    return signal.resample_poly(np.asarray(x, dtype=float), SR // 1000, sr // 1000)
def trim(x, gap=.13):
    """Cut leading/trailing silence and shorten pauses between words."""
    e = np.sqrt(signal.fftconvolve(x ** 2, np.ones(240) / 240, 'same').clip(0)); on = e > e.max() * .016; k = np.nonzero(on)[0]; a, b = max(0, k[0] - 200), min(len(x), k[-1] + 700); x, on = x[a:b], on[a:b]; o, i = [], 0; g = int(gap * SR)
    while i < len(x):
        if on[i]: j = i; i = np.argmax(~on[i:]) + i if (~on[i:]).any() else len(x); o.append(x[j:i])
        else:
            j = i; i = np.argmax(on[i:]) + i if on[i:].any() else len(x); s = x[j:i]
            if len(s) > g and i < len(x): h = g // 2; w = np.linspace(1, 0, 96); s = np.concatenate([s[:h], s[-h:]]); s[h - 96:h] *= w; s[h:h + 96] *= w[::-1]
            o.append(s)
    return np.concatenate(o)
def clean_end(x, keep):
    """The model lets a vowel follow a hard last consonant ("pitch-y"): cut the voiced rest after the last hiss or closure, keep the first seconds of it."""
    n = int(.01 * SR); m = len(x) // n; pk = max(np.sqrt((x[i * n:i * n + n] ** 2).mean()) for i in range(m)); f = np.fft.rfftfreq(n, 1 / SR); v = []
    for i in range(m):
        q = x[i * n:i * n + n]; S = np.abs(np.fft.rfft(q * np.hanning(n))) ** 2; v.append(np.sqrt((q ** 2).mean()) > .06 * pk and S[f < 1000].sum() > S[f > 2500].sum())
    j = max([k for k in range(m) if v[k]], default=0)                                                             # end of the last voiced stretch ...
    while j > 0 and any(v[max(0, j - 2):j + 1]): j -= 1                                                           # ... and what comes before it: three frames without voice
    if j < m // 3: return x
    y = x[:int((j + 1) * n + keep * SR)].copy(); h = min(len(y), int(.022 * SR)); y[-h:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, h)); return y
CLEAN = {'pitch': 0, "don't sink": .035}
def process(x):
    x = highpass(x, 270, 4); x = lowpass(x, 5600, 3)
    b, a = signal.iirpeak(2600, 1.1, SR); x = x + .75 * signal.lfilter(b, a, x)                                   # presence of a small cone loudspeaker
    b, a = signal.iirpeak(480, 1.4, SR); x = x - .25 * signal.lfilter(b, a, x)
    e = np.sqrt(signal.lfilter([1 - np.exp(-1 / (.006 * SR))], [1, -np.exp(-1 / (.006 * SR))], x ** 2)); r = np.zeros_like(e); g = np.exp(-1 / (.05 * SR)); m = 0.
    for i in range(len(e)): m = e[i] if e[i] > m else m * g; r[i] = m
    th = .12 * r.max(); x = x * np.minimum(1, (np.maximum(r, 1e-6) / th) ** (1 / 3 - 1)) if th > 0 else x           # 3:1 compression
    x /= np.abs(x).max(); return np.tanh(1.7 * x) / np.tanh(1.7)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--voice', default='af_heart'); ap.add_argument('--only', default=''); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    for name, (text, lim, rate) in V.items():
        if a.only and name not in a.only.split(','): continue
        for _ in range(8):
            x = trim(say(a.voice, text, rate)); d = len(x) / SR
            if d <= lim or rate > 330: break
            rate *= min(1.3, 1.04 * d / lim)
        y = fade(process(x), .002, .012); y = room(y, -17, .11, 11); y = tail(y, -45); y = fade(y, .001, .03); k = 10 ** ((-16 - lufs(y)) / 20); y = y * k; m = np.abs(y).max(); y = y / m * .95 if m > .95 else y
        save(f'{a.out}/{name}.wav', y); print(f'{name:22s} {d:5.2f}s limit {lim:4.2f} rate {rate:3.0f}  lufs {lufs(y):6.1f} peak {np.abs(y).max():.2f}', flush=True)
if __name__ == '__main__': main()
