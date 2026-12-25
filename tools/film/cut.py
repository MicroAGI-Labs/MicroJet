#!/usr/bin/env python3
"""Cuts the making-of film.  usage: build/tts/v/bin/python tools/film/cut.py out.mp4 [--small] [--from s] [--to s] [--still s out.jpg]
Needs PyAV, numpy, scipy, Pillow; clips from tests/film/*.txt (shots/film), music from music.py, fonts Inter and Instrument Serif (OFL) in build/fonts."""
import sys, os, glob, math, random, numpy as np, av
from fractions import Fraction
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.io import wavfile
A = sys.argv; opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
SMALL = '--small' in A; W, H, FPS = (960, 540, 20) if SMALL else (1920, 1080, 60); K = W / 1920
BAR = 2.5; END = 43 * BAR; F = 'shots/film/'; RED = (200, 75, 58)
font = {}
def inter(s, w=400):
    if (s, w) not in font: f = ImageFont.truetype('build/fonts/Inter.ttf', max(6, round(s * K))); f.set_variation_by_axes([min(32, max(14, s * .7)), w]); font[s, w] = f
    return font[s, w]
serif = lambda s: font.setdefault(('s', s), ImageFont.truetype('build/fonts/Serif.ttf', max(6, round(s * K))))
class Clip:
    def __init__(s, p): s.p = p; s.c = None
    def at(s, t):                                                                                # t only grows within one use
        if s.c is None or t < s.t - .5: s.c = av.open(s.p); s.v = s.c.streams.video[0]; s.v.codec_context.thread_type = 'AUTO'; s.it = s.c.decode(s.v); s.f = next(s.it); s.t = 0; s.a = None
        while s.f is not None and float(s.f.pts * s.v.time_base) < t - 1 / 120:
            n = next(s.it, None)
            if n is None: break
            s.f = n; s.a = None
        s.t = t
        if s.a is None: s.a = s.f.to_ndarray(format='rgb24', width=W, height=H) if s.fit else s.f.to_ndarray(format='rgb24')
        return s.a
    fit = True
clips = {}
def clip(n, t):
    if n not in clips: clips[n] = Clip(F + n + '.mov') if os.path.exists(F + n + '.mov') else None
    c = clips[n]
    if c is None: im = np.full((H, W, 3), 60, 'u1'); im[::8] = 90; return im
    return c.at(t)
def cover(p):
    im = Image.open(p).convert('RGB'); s = max(W / im.width, H / im.height); im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS); x, y = (im.width - W) // 2, (im.height - H) // 2
    return np.asarray(im.crop((x, y, x + W, y + H)))
layers = {}
def layer(key, draw):
    """a transparent picture that is drawn once: (box, colour, alpha)"""
    if key not in layers:
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), im); b = im.getbbox() or (0, 0, 1, 1); a = np.asarray(im.crop(b)).astype('f4'); layers[key] = (b, a[..., :3], a[..., 3:] / 255)
        if len(layers) > 60: layers.pop(next(iter(layers)))
    return layers[key]
def over(im, l, g=1.):
    if g <= 0: return
    (x0, y0, x1, y1), c, a = l; r = im[y0:y1, x0:x1].astype('f4'); a = a * g; im[y0:y1, x0:x1] = (r + (c - r) * a + .5).astype('u1')
ease = lambda x: x * x * (3 - 2 * x) if 0 < x < 1 else float(x >= 1)
def fade(t, a, b, i=.35, o=.35): return ease((t - a) / i) * ease((b - t) / o)
def shadow(im, r=9, g=.75):
    a = im.getchannel('A').filter(ImageFilter.GaussianBlur(r * K)).point(lambda v: min(255, int(v * g * 1.6))); s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(a); s.alpha_composite(im); im.paste(s)
def caption(im, t, a, b, head, sub=''):
    def d(D, I):
        y = 930 * K; D.rectangle((96 * K, y - 4 * K, 101 * K, y + (74 if sub else 40) * K), fill=RED + (255,)); D.text((124 * K, y - 8 * K), head, font=inter(38, 600), fill=(255, 255, 255, 255))
        if sub: D.text((124 * K, y + 42 * K), sub, font=inter(30, 500), fill=(255, 255, 255, 240))
        shadow(I)
    over(im, layer(('cap', head, sub), d), fade(t, a, b))
PROMPT = {0: ('21 December, 23:34', 'Can you create me a game that runs locally on this computer: the most realistic flight simulator, end to end?'),
          14: ('22 December', 'It must be insanely realistic. If you overspeed it, at real g’s, real parts come off in the real places.'),
          29: ('23 December, 22:41', 'I kind of want to bring this game to an iPad Pro. How hard is it?')}
def wrap(s, f, w):
    o, l = [], ''
    for x in s.split(' '):
        if f.getlength((l + ' ' + x).strip()) > w: o.append(l); l = x
        else: l = (l + ' ' + x).strip()
    return o + [l]
def prompt(im, t, bar):
    date, s = PROMPT[bar]; a = bar * BAR; t -= a; im[:] = 14; f = inter(66, 500); L = wrap(s, f, 1500 * K); n = int(max(0, t - .7) / 5.2 * len(s)); x0, y0 = 200 * K, (540 - 46 * len(L)) * K; k = ''
    def head(D, I): D.text((x0, y0 - 92 * K), str(1 + list(PROMPT).index(bar)), font=serif(74), fill=RED + (255,)); D.text((x0 + 52 * K, y0 - 57 * K), date, font=inter(28, 450), fill=(150, 146, 140, 255))
    out = ease((7.5 - t) / .4); over(im, layer(('h', bar), head), ease(t / .4) * out); m = min(n, len(s))
    def body(D, I):
        r = m; y = y0; cx = x0
        for l in L:
            if r <= 0 and l is not L[0]: break
            p = l[:max(0, r)]; D.text((x0, y), p, font=f, fill=(245, 243, 240, 255)); cx = x0 + f.getlength(p); cy = y; r -= len(l) + 1; y += 92 * K
        D.rectangle((cx + 8 * K, cy + 8 * K, cx + 36 * K, cy + 76 * K), fill=RED + (255 if m < len(s) or int(t * 2.2) % 2 == 0 else 0,))
    over(im, layer(('b', bar, m, m < len(s) or int(t * 2.2) % 2), body), out)
def shotlist():
    L = [l.strip() for l in open('build/film_art/shots.txt') if os.path.exists(l.strip())]; return L
SH = shotlist() if os.path.exists('build/film_art/shots.txt') else []; pics = {}
FLEET = [('a350-900', 'A350-900', 'Ink'), ('a350-1000', 'A350-1000', 'Night'), ('a330-200', 'A330-200', 'Paper'), ('a330-300', 'A330-300', 'Barcode'), ('a330-800', 'A330-800neo', 'Accent'), ('a330-900', 'A330-900neo', 'Two halves'),
         ('a340-200', 'A340-200', 'Heritage'), ('a340-300', 'A340-300', 'Stone'), ('a340-500', 'A340-500', 'Trajectory'), ('a340-600', 'A340-600', 'Signal'), ('a380-800', 'A380-800', 'Five bars'), ('a350-900-shift', 'A350-900', 'Shift')]
def slowmo(t):                                                                                   # the break at 2.3 s of the clip in slow motion
    return t if t < 2.1 else 2.1 + (t - 2.1) * .35 if t < 5.1 else 3.15 + (t - 5.1) * .9
SOUND = []                                                                                       # clip, start in the film, start in the clip, length, gain, speed map
def scene(t):
    b = t / BAR; im = None
    def seg(n, a, z, off=0., f=None): return clip(n, off + (f(t - a * BAR) if f else t - a * BAR)).copy()
    if b < 3: im = np.zeros((H, W, 3), 'u1'); prompt(im, t, 0)
    elif b < 6:
        if b < 4: i = 0
        else: i = 1 + int((b - 4) * 16)
        i = min(i, len(SH) - 1)
        if i not in pics: pics.clear(); pics[i] = cover(SH[i])
        im = pics[i].copy(); g = ease((t - 7.5) / .5) * (1 if b < 5.7 else 1); im = (im * g).astype('u1') if g < 1 else im
        if b < 4: caption(im, t, 7.7, 9.9, '68 minutes later', 'The first pictures')
        else: caption(im, t, 10.0, 14.9, '558 test pictures', 'Claude looks, finds what is wrong and tries again')
    elif b < 9: im = seg('takeoff', 6, 9, 11.4); caption(im, t, 15.6, 22.2, 'Geneva, sunrise', 'Real terrain and aerial photos, own renderer in Metal')
    elif b < 12: im = seg('matterhorn', 9, 12, 2.); caption(im, t, 22.9, 29.7, 'Valais Alps', 'Snow, clouds and light are calculated while you fly')
    elif b < 14: im = seg('cockpit', 12, 14, 5.); caption(im, t, 30.3, 34.7, 'A cockpit that works', '586 automatic checks of the flight model alone')
    elif b < 17: im = np.zeros((H, W, 3), 'u1'); prompt(im, t, 14)
    elif b < 21:
        im = seg('breakup', 17, 21, 0., slowmo); u = t - 42.5
        if u < 2.4: caption(im, t, 42.7, 44.7, '465 knots, stick fully back', 'Flight computers off')
        else: caption(im, t, 45.0, 52.2, '3.9 g: the left wing fails first', 'Not an animation. Each part has the strength certification asks for')
    elif b < 27: i = min(11, int((t - 52.5) / 1.25)); n = FLEET[i]; im = clip('fleet_' + n[0], .25 + (t - 52.5 - i * 1.25)).copy(); a = 52.5 + i * 1.25; caption(im, a + .7, a, a + 1.4, n[1], n[2])
    elif b < 29: im = seg('storm', 27, 29, 6.); caption(im, t, 67.8, 72.2, 'Zurich, runway 14, thunderstorm', 'Gusts, rain and wake turbulence act on the flight physics')
    elif b < 32: im = np.zeros((H, W, 3), 'u1'); prompt(im, t, 29)
    elif b < 36:
        im = pad(t - 80)
        if t < 85: sidecap(im, t, 80.3, 84.9, 'The same game on an iPad Pro', 'Same physics, same cockpit, same aircraft')
        else: sidecap(im, t, 85.1, 89.8, 'Stick and thrust lever for your fingers', 'Filmed on the iPad itself' if REAL else 'The iPad app, filmed on the Mac')
    elif b < 39:
        im = seg('touchdown', 36, 39, 5.5)
        for i, (h, s) in enumerate((('3 messages set the direction', ''), ('About 45 in all', 'Many of them just “continue”'), ('4 days, 6,500 steps by Claude', 'One MacBook'))): caption(im, t, 90 + i * 2.5 + .05, 92.5 + i * 2.5 - .02, h, s)
    else: im = endcard(t - 97.5)
    x = min(t, END - t); g = ease((END - t) / 1.6)
    for c in (6, 17, 21, 32, 39):                                                                 # a short flash of light on the big beats
        d = t - c * BAR
        if 0 <= d < .28 and c != 39: im = np.clip(im + (1 - d / .28) ** 2 * 70, 0, 255).astype('u1')
    return (im * g).astype('u1') if g < 1 else im
def sidecap(im, t, a, b, head, sub):
    def d(D, I):
        f, g = inter(46, 600), inter(29, 450); L, M = wrap(head, f, 400 * K), wrap(sub, g, 400 * K); h = (56 * len(L) + 18 + 40 * len(M)) * K; y = (H - h) / 2; D.rectangle((72 * K, y + 6 * K, 77 * K, y + h), fill=RED + (255,))
        for l in L: D.text((102 * K, y), l, font=f, fill=(245, 243, 240, 255)); y += 56 * K
        y += 18 * K
        for l in M: D.text((102 * K, y), l, font=g, fill=(190, 186, 180, 255)); y += 40 * K
    over(im, layer(('side', head, sub), d), fade(t, a, b))
HAVE = os.path.exists(F + 'ipad.mov'); REAL = os.path.exists(F + 'ipad.real')   # ipad.real: an empty file, made when the clip comes from the device
def pad(t):
    im = np.empty((H, W, 3), 'u1'); im[:] = 17
    if 'ipad' not in clips and HAVE: clips['ipad'] = Clip(F + 'ipad.mov'); clips['ipad'].fit = False
    a = clips['ipad'].at(float(opt('--ipad', 0)) + t) if HAVE else np.full((1032, 1376, 3), 70, 'u1'); h = round(960 * K); w = round(h * a.shape[1] / a.shape[0]); s = np.asarray(Image.fromarray(a).resize((w, h), Image.BILINEAR)); x, y = W - w - round(60 * K), (H - h) // 2
    def body(D, I): m = 26 * K; D.rounded_rectangle((x - m, y - m, x + w + m, y + h + m), 52 * K, fill=(4, 4, 4, 255), outline=(96, 95, 93, 255), width=max(1, round(3 * K)))
    over(im, layer('device', body))
    if 'mask' not in pics: q = Image.new('L', (w, h), 0); ImageDraw.Draw(q).rounded_rectangle((0, 0, w - 1, h - 1), 28 * K, fill=255); pics['mask'] = np.asarray(q).astype('f4')[..., None] / 255
    m = pics['mask']; im[y:y + h, x:x + w] = (im[y:y + h, x:x + w] * (1 - m) + s * m).astype('u1'); return im
def endcard(t):
    im = np.empty((H, W, 3), 'u1'); im[:] = 14
    def logo(D, I): l = Image.open('build/film_art/microjet-logo-white.png').convert('RGBA'); w = round(900 * K); h = round(w * l.height / l.width); l = l.resize((w, h), Image.LANCZOS); I.alpha_composite(l, ((W - w) // 2, round(300 * K)))
    def mid(D, I): D.text((W / 2, 640 * K), 'Open source, for Mac and iPad', font=inter(46, 500), fill=(245, 243, 240, 255), anchor='mm'); D.text((W / 2, 716 * K), 'github.com/MicroAGI-Labs/MicroJet', font=inter(38, 450), fill=(224, 110, 92, 255), anchor='mm')
    def low(D, I):
        for i, s in enumerate(('Code, aircraft, cockpits, music and this film were made by Claude. Messages are shortened, spelling tidied.', 'Scenery © swisstopo, © OpenStreetMap contributors, IGN France, Copernicus, EOX (CC BY 4.0). Not connected with Airbus or Apple.')): D.text((W / 2, (944 + 40 * i) * K), s, font=inter(24, 400), fill=(140, 136, 130, 255), anchor='mm')
    over(im, layer('logo', logo), ease((t - .1) / .9)); over(im, layer('mid', mid), ease((t - 1.2) / .8)); over(im, layer('low', low), ease((t - 2.2) / .8)); return im
def sound():
    SR, m = wavfile.read(F + 'music.wav'); x = m.astype('f4') / 32768; x = np.concatenate([x, np.zeros((max(0, int(END * SR) - len(x)), 2), 'f4')])[:int(END * SR)]
    def add(n, film, off, d, g, f=None):
        p = F + n + '.wav'
        if not os.path.exists(p): return
        _, s = wavfile.read(p); s = s.astype('f4') / 32768; k = np.arange(int(d * SR)) / SR; q = (off + (np.array([f(v) for v in k[::480]]).repeat(480)[:len(k)] if f else k)); q = off + np.interp(k, k[::480], [f(v) for v in k[::480]]) if f else off + k
        j = np.clip(q * SR, 0, len(s) - 2); i = j.astype(int); u = (j - i)[:, None]; y = s[i] * (1 - u) + s[i + 1] * u; e = np.minimum(1, np.minimum(k, d - k) / .25)[:, None]; a = int(film * SR); y = y[:len(x) - a]; x[a:a + len(y)] += y * e[:len(y)] * g
    add('takeoff', 15, 11.4, 7.5, 3.); add('matterhorn', 22.5, 2, 7.5, 1.6); add('cockpit', 30, 5, 5, 3.); add('breakup', 42.5, 0, 10, 3.2, slowmo); add('storm', 67.5, 6, 5, 4.); add('ipad', 80, float(opt('--ipad', 0)), 10, 2.); add('touchdown', 90, 5.5, 7.5, 3.)
    rng = np.random.default_rng(3)
    for b, (_, s) in PROMPT.items():                                                               # keys
        for i, c in enumerate(s):
            t = b * BAR + .7 + 5.2 * (i + 1) / len(s) + rng.uniform(-.012, .012); n = int(.035 * SR); k = np.arange(n) / SR; y = rng.normal(size=n) * np.exp(-k * 220) * (.030 if c != ' ' else .042) * rng.uniform(.7, 1.2) + .018 * np.sin(2 * np.pi * rng.uniform(170, 210) * k) * np.exp(-k * 120); a = int(t * SR); x[a:a + n] += y[:, None].astype('f4')
    p = np.abs(x).max(); return SR, (np.tanh(x / max(1, p) * 1.05) if p > 1 else x)
if '--still' in A:
    i = A.index('--still'); L = [float(v) for v in A[i + 1].split(',')]; T = [Image.fromarray(scene(t)) for t in L]; c = 4; s = Image.new('RGB', (c * 480, (len(T) + c - 1) // c * 270))
    for k, im in enumerate(T): s.paste(im.resize((480, 270)), (k % c * 480, k // c * 270))
    s.save(A[i + 2], quality=88); sys.exit()
t0, t1 = float(opt('--from', 0)), float(opt('--to', END)); o = av.open(A[1], 'w', options={'movflags': '+faststart'}); v = o.add_stream('libx264', rate=FPS); v.width, v.height, v.pix_fmt = W, H, 'yuv420p'; v.options = {'crf': '19' if not SMALL else '26', 'preset': 'medium' if not SMALL else 'veryfast', 'profile': 'high'}
v.codec_context.color_primaries = v.codec_context.color_trc = v.codec_context.colorspace = 1; v.codec_context.color_range = 1
SR, x = sound(); s = o.add_stream('aac', rate=SR); s.bit_rate = 192000; s.layout = 'stereo'
from av.video.reformatter import Colorspace, ColorRange
for i in range(int((t1 - t0) * FPS)):
    f = av.VideoFrame.from_ndarray(scene(t0 + i / FPS), format='rgb24').reformat(format='yuv420p', dst_colorspace=Colorspace.ITU709, dst_color_range=ColorRange.MPEG); f.pts = i; f.time_base = Fraction(1, FPS); o.mux(v.encode(f))
    if i % (FPS * 10) == 0: print(f'{i / FPS:.0f} s', flush=True)
o.mux(v.encode()); x = x[int(t0 * SR):int(t1 * SR)]
for i in range(0, len(x), 1024):
    f = av.AudioFrame.from_ndarray(np.ascontiguousarray(x[i:i + 1024].T.astype('f4')), format='fltp', layout='stereo'); f.sample_rate = SR; f.pts = i; f.time_base = Fraction(1, SR); o.mux(s.encode(f))
o.mux(s.encode()); o.close(); print('done', os.path.getsize(A[1]) / 1e6, 'MB')
