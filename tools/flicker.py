#!/usr/bin/env python3
"""What flashes: reads consecutive pictures made with the script command "seq <file> <n> <settle> 60" and marks points that jump there and back.
usage: tools/flicker.py <file prefix> <n> [out.png]     prints the share of flashing points for the whole picture and for bands from top to bottom; out.png: first picture with the flashes in red, and a close-up of the worst spots"""
import sys
import numpy as np
from PIL import Image
p, n = sys.argv[1], int(sys.argv[2]); F = [np.asarray(Image.open(f'{p}{i}.png').convert('L'), np.float32) for i in range(n)]
def blur(a):  # mean of 3x3: single grains are not seen as a flash
    b = np.pad(a, 1, 'edge'); return sum(b[y:y + a.shape[0], x:x + a.shape[1]] for y in range(3) for x in range(3)) / 9
F = [blur(f) for f in F]; h, w = F[0].shape; heat = np.zeros((h, w), np.float32); cnt = np.zeros((h, w), np.int16)
for i in range(2, n):
    a, b, c = F[i - 2], F[i - 1], F[i]; j = np.minimum(np.abs(b - a), np.abs(b - c)) * (np.sign(b - a) == np.sign(b - c)); rel = j / (12 + .5 * (a + c)); cnt += (j > 5) & (rel > .06); heat = np.maximum(heat, j)
bad = cnt >= 2; share = bad.mean() * 100
print(f'{p}: flashing {share:.3f} % of the picture, strongest jump {heat.max():.0f} of 255; top to bottom', ' '.join(f'{b.mean() * 100:.2f}' for b in np.array_split(bad, 8)))
if len(sys.argv) > 3:
    im = np.asarray(Image.open(f'{p}{n - 1}.png').convert('RGB')).copy(); im[bad] = [255, 0, 0]; o = Image.fromarray(im); o.thumbnail((1500, 1500)); o.save(sys.argv[3])
    k = 64; g = bad[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k).sum((1, 3)); t = []
    for q in np.argsort(-g.ravel())[:4]:
        y, x = divmod(int(q), g.shape[1]); y0, x0 = max(0, min(h - 192, y * k - 64)), max(0, min(w - 192, x * k - 64)); row = [Image.open(f'{p}{i}.png').convert('RGB').crop((x0, y0, x0 + 192, y0 + 192)).resize((384, 384), 0) for i in range(n - 4, n)]; s = Image.new('RGB', (4 * 388, 384)); [s.paste(r, (i * 388, 0)) for i, r in enumerate(row)]; t.append(s); print(f'   spot at {x0 + 96},{y0 + 96}: {g[y, x]} points')
    s = Image.new('RGB', (4 * 388, 388 * len(t))); [s.paste(r, (0, i * 388)) for i, r in enumerate(t)]; s.save(sys.argv[3].replace('.png', '_spots.png'))
