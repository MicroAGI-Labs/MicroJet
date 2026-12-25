"""Shared helpers for the offline sound generators and the analysis tools."""
import numpy as np
from scipy import signal
import warnings; from scipy.io import wavfile; warnings.filterwarnings("ignore", category=wavfile.WavFileWarning)
SR = 48000

def save(path, x, peak=None, rms=None):
    """x: (n,) or (n,2) float. 16-bit WAV with TPDF dither."""
    x = np.asarray(x, float)
    if rms: x = x * rms / np.sqrt(np.mean(x ** 2))
    if peak: x = x * peak / np.max(np.abs(x))
    m = np.max(np.abs(x))
    if m > 0.98: x = x * 0.98 / m
    r = np.random.default_rng(1); d = (r.random(x.shape) - r.random(x.shape)) * 0.5
    wavfile.write(path, SR, np.clip(np.round(x * 32767 + d), -32768, 32767).astype(np.int16))

def load(path):
    sr, x = wavfile.read(path); x = x.astype(float) / 32768 if x.dtype == np.int16 else x.astype(float)
    return sr, x

def spec_noise(n, pts, seed, corr=None):
    """Seamless looping gaussian noise with a given PSD. pts = [(Hz, dB PSD)], log-frequency interpolation. corr: [(Hz, 0..1)] interchannel coherence -> stereo."""
    r = np.random.default_rng(seed); f = np.fft.rfftfreq(n, 1 / SR); lf = np.log(np.maximum(f, 1)); p = np.array(pts, float)
    a = 10 ** (np.interp(lf, np.log(p[:, 0]), p[:, 1]) / 20); a[f < 12] = 0
    g = lambda: (r.normal(size=f.size) + 1j * r.normal(size=f.size)) * a
    if corr is None: return np.fft.irfft(g(), n) * np.sqrt(n)
    c = np.array(corr, float); k = np.sqrt(np.interp(lf, np.log(c[:, 0]), c[:, 1])); m, u, v = g(), g(), g(); q = np.sqrt(1 - k * k)
    return np.stack([np.fft.irfft(m * k + u * q, n), np.fft.irfft(m * k + v * q, n)], 1) * np.sqrt(n)

def narrow(n, f0, bw, seed):
    """Looping narrow-band noise (a slightly wandering fan tone), unit rms."""
    r = np.random.default_rng(seed); f = np.fft.rfftfreq(n, 1 / SR); a = 1 / (1 + ((f - f0) / bw) ** 2); x = np.fft.irfft(a * np.exp(2j * np.pi * r.random(f.size)), n); return x / x.std()

def modes(n, spec, seed=0, exc=0.0006):
    """Struck resonator bank. spec = [(Hz, decay s (t60), gain)]; excitation: short noise burst of length exc."""
    t = np.arange(n) / SR; r = np.random.default_rng(seed); y = np.zeros(n)
    for f, d, g in spec: y += g * np.exp(-6.9 * t / d) * np.sin(2 * np.pi * f * t + r.random() * 0.6)
    m = max(2, int(exc * SR)); e = np.hanning(m + 2)[1:-1] * (1 + 0.6 * r.normal(size=m)); return np.convolve(y, e / np.abs(e).sum())[:n]

def bandpass(x, lo, hi, order=2): return signal.sosfiltfilt(signal.butter(order, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0)
def lowpass(x, f, order=2): return signal.sosfilt(signal.butter(order, f, 'low', fs=SR, output='sos'), x, axis=0)
def highpass(x, f, order=2): return signal.sosfilt(signal.butter(order, f, 'high', fs=SR, output='sos'), x, axis=0)

def room(x, wet_db=-12, rt=0.16, seed=3, lp=5000):
    """Small furnished flight deck: a few early reflections and a short diffuse tail, stereo."""
    r = np.random.default_rng(seed); n = int(rt * 1.2 * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    for c in range(2):
        for _ in range(14): k = int(r.uniform(0.0012, 0.018) * SR); ir[k, c] += r.choice([-1, 1]) * np.exp(-k / SR / 0.009)
        ir[:, c] += r.normal(size=n) * np.exp(-6.9 * t / rt) * 0.10 * np.minimum(1, t / 0.004)
    ir = lowpass(ir, lp, 1); ir /= np.sqrt((ir ** 2).sum(0).mean()); g = 10 ** (wet_db / 20); d = np.stack([x, x], 1) if x.ndim == 1 else x; d = np.concatenate([d, np.zeros((n, 2))])
    return d + g * np.stack([signal.fftconvolve(d[:, c], ir[:, c])[:len(d)] for c in range(2)], 1)

def fade(x, a=0.001, b=0.01):
    x = np.array(x, float); na, nb = int(a * SR), int(b * SR); s = (slice(None),) + (None,) * (x.ndim - 1)
    if na: x[:na] *= np.linspace(0, 1, na)[s]
    if nb: x[-nb:] *= (np.cos(np.linspace(0, np.pi, nb)) * .5 + .5)[s]
    return x

def tail(x, db=-60):
    """Cut the inaudible end."""
    e = np.abs(x) if x.ndim == 1 else np.abs(x).max(1); k = np.nonzero(e > e.max() * 10 ** (db / 20))[0]; return x[:min(len(x), k[-1] + 200)]

_K = [([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585]), ([1, -2, 1], [1, -1.99004745483398, 0.99007225036621])]
def kweight(x):
    for b, a in _K: x = signal.lfilter(b, a, x, axis=0)
    return x
def lufs(x, gate=True):
    """Integrated loudness (ITU-R BS.1770-4) of 48 kHz mono/stereo."""
    x = x[:, None] if x.ndim == 1 else x; y = kweight(x); n, h = int(.4 * SR), int(.1 * SR)
    if len(y) < n: return -0.691 + 10 * np.log10(np.mean(y ** 2, 0).sum() + 1e-12)
    c = np.concatenate([np.zeros((1, y.shape[1])), np.cumsum(y ** 2, 0)]); i = np.arange(0, len(y) - n + 1, h); z = ((c[i + n] - c[i]) / n).sum(1); l = -0.691 + 10 * np.log10(z + 1e-12)
    if not gate: return l
    k = l > -70
    if not k.any(): return -99.
    k &= l > -0.691 + 10 * np.log10(z[k].mean()) - 10; return -0.691 + 10 * np.log10(z[k].mean())
