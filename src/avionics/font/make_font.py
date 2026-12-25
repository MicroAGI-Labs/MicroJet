#!/usr/bin/env python
"""Builds the original MicroJet cockpit typefaces from stroke skeletons (monoline grotesque in the manner of modern Airbus displays).
Outputs MicroJetMono.ttf / MicroJetPanel.ttf (next to this script) and font_data.inc (C++ byte arrays used by skyavionics).
   .venv/bin/python src/avionics/font/make_font.py
"""
import os, re, sys, math
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
HERE = os.path.dirname(os.path.abspath(__file__))
UPM, CAP = 2000, 1400
K = 0.61                       # corner tension (0.552 = circle, larger = squarer bowls)

# glyph: (width in 1/100 cap height, "path"); y up, 0..100 both axes, relative to centre-line box.
# M/L absolute, 'A cx cy x y' quarter bowl around corner c, 'C' cubic, Z close, 'F' prefix = filled polygon, 'O cx cy r' dot
W = 56
G = {
'A': (60, "M0 0 L50 100 L100 0 M16 32 L84 32"),
'B': (55, "M58 53 L0 53 M0 0 L0 100 L56 100 A94 100 94 77 A94 53 56 53 M56 53 A100 53 100 27 A100 0 58 0 L0 0"),
'C': (56, "M99 76 A95 100 52 100 A0 100 0 60 L0 40 A0 0 52 0 A95 0 99 24"),
'D': (56, "M0 0 L0 100 L44 100 A100 100 100 58 L100 42 A100 0 44 0 L0 0 Z"),
'E': (51, "M100 100 L0 100 L0 0 L100 0 M0 52 L88 52"),
'F': (51, "M100 100 L0 100 L0 0 M0 50 L88 50"),
'G': (57, "M98 78 A94 100 52 100 A0 100 0 60 L0 40 A0 0 52 0 C74 0 90 6 100 14 L100 47 L60 47"),
'H': (56, "M0 0 L0 100 M100 0 L100 100 M0 52 L100 52"),
'I': (38, "M0 100 L100 100 M50 100 L50 0 M0 0 L100 0"),
'J': (50, "M100 100 L100 32 A100 0 48 0 A0 0 0 26"),
'K': (57, "M0 0 L0 100 M98 100 L0 42 M30 60 L100 0"),
'L': (50, "M0 100 L0 0 L100 0"),
'M': (62, "M0 0 L0 100 L50 38 L100 100 L100 0"),
'N': (56, "M0 0 L0 100 L100 0 L100 100"),
'O': (58, "M50 100 A100 100 100 58 L100 42 A100 0 50 0 A0 0 0 42 L0 58 A0 100 50 100 Z"),
'P': (54, "M0 0 L0 100 L56 100 A100 100 100 72 A100 44 56 44 L0 44"),
'Q': (58, "M50 100 A100 100 100 58 L100 42 A100 0 50 0 A0 0 0 42 L0 58 A0 100 50 100 Z M56 26 L104 -8"),
'R': (56, "M0 0 L0 100 L54 100 A98 100 98 73 A98 47 54 47 L0 47 M52 47 L100 0"),
'S': (55, "M95 80 A90 100 50 100 A3 100 3 76 C3 60 18 56 50 52 C84 47 100 42 100 26 A100 0 50 0 A6 0 0 20"),
'T': (57, "M0 100 L100 100 M50 100 L50 0"),
'U': (56, "M0 100 L0 38 A0 0 50 0 A100 0 100 38 L100 100"),
'V': (59, "M0 100 L50 0 L100 100"),
'W': (64, "M0 100 L20 0 L50 66 L80 0 L100 100"),
'X': (57, "M0 0 L100 100 M0 100 L100 0"),
'Y': (58, "M0 100 L50 48 L100 100 M50 48 L50 0"),
'Z': (55, "M0 100 L100 100 L0 0 L100 0"),
'0': (54, "M50 100 A100 100 100 60 L100 40 A100 0 50 0 A0 0 0 40 L0 60 A0 100 50 100 Z"),
'1': (38, "M4 76 L62 100 L62 0"),
'2': (53, "M3 76 A6 100 50 100 A96 100 96 73 C96 52 70 40 0 0 L100 0"),
'3': (53, "M4 82 A12 100 50 100 A95 100 95 77 A95 54 52 54 L30 54 M52 54 A100 54 100 27 A100 0 50 0 A8 0 0 19"),
'4': (57, "M70 0 L70 100 L0 27 L100 27"),
'5': (53, "M92 100 L10 100 L5 52 C18 62 34 64 50 64 A100 64 100 32 A100 0 48 0 A10 0 0 16"),
'6': (54, "M88 94 C76 100 64 100 56 100 A0 100 0 46 L0 34 A0 0 50 0 A100 0 100 31 A100 62 52 62 A6 62 0 34"),
'7': (52, "M0 100 L100 100 L34 0"),
'8': (54, "M50 100 A95 100 95 77 A95 54 50 54 A5 54 5 77 A5 100 50 100 Z M50 54 A100 54 100 27 A100 0 50 0 A0 0 0 27 A0 54 50 54 Z"),
'9': (54, "M12 6 C24 0 36 0 44 0 A100 0 100 54 L100 66 A100 100 50 100 A0 100 0 69 A0 38 48 38 A94 38 100 66"),
'.': (12, "O50 3 7.6"), ',': (14, "O60 3 7.6 M60 4 L20 -18"),
':': (12, "O50 14 7.6 O50 66 7.6"), ';': (14, "O60 66 7.6 O60 14 7.6 M60 14 L20 -8"),
'-': (40, "M0 47 L100 47"), '_': (70, "M0 -10 L100 -10"), '/': (56, "M0 -6 L100 106"), '\\': (56, "M0 106 L100 -6"),
'+': (52, "M0 48 L100 48 M50 21 L50 75"), '=': (52, "M0 34 L100 34 M0 62 L100 62"),
'*': (42, "M50 28 L50 78 M0 38 L100 68 M100 38 L0 68"),
'%': (62, "M12 0 L88 100 M20 100 A40 100 40 81 A40 62 20 62 A0 62 0 81 A0 100 20 100 Z M80 38 A100 38 100 19 A100 0 80 0 A60 0 60 19 A60 38 80 38 Z"),
'(': (24, "M100 108 C20 88 0 70 0 50 C0 30 20 12 100 -8"), ')': (24, "M0 108 C80 88 100 70 100 50 C100 30 80 12 0 -8"),
'[': (24, "M100 106 L0 106 L0 -6 L100 -6"), ']': (24, "M0 106 L100 106 L100 -6 L0 -6"),
'<': (44, "M100 84 L0 48 L100 12"), '>': (44, "M0 84 L100 48 L0 12"),
"'": (10, "M50 104 L50 72"), '"': (30, "M0 104 L0 72 M100 104 L100 72"), '!': (12, "M50 100 L50 30 O50 3 7.6"),
'?': (50, "M0 78 A4 100 50 100 A100 100 100 74 C100 54 52 54 52 28 O52 3 7.6"), '&': (60, "M100 0 L22 70 A10 100 42 100 A76 100 76 78 C76 56 0 56 0 26 A0 0 42 0 C70 0 92 20 98 46"),
'#': (56, "M28 0 L40 100 M66 0 L78 100 M4 34 L96 34 M8 68 L100 68"), '|': (10, "M50 -10 L50 110"),
'@': (60, "M74 34 L74 68 M74 50 A74 32 50 32 A28 32 28 50 A28 68 50 68 A74 68 74 50 M74 40 C80 26 100 30 100 54 A100 100 50 100 A0 100 0 50 A0 0 50 0 L80 4"),
'\u00b0': (26, "M50 104 A100 104 100 90 A100 76 50 76 A0 76 0 90 A0 104 50 104 Z"),
'\u2191': (46, "M50 -4 L50 100 M0 62 L50 104 L100 62"), '\u2193': (46, "M50 104 L50 0 M0 38 L50 -4 L100 38"),
'\u2190': (66, "M100 48 L0 48 M36 78 L-2 48 L36 18"), '\u2192': (66, "M0 48 L100 48 M64 78 L102 48 L64 18"),
'\u25b2': (60, "F0 6 L50 92 L100 6"), '\u25bc': (60, "F0 92 L50 6 L100 92"), '\u25c4': (52, "F100 92 L0 48 L100 6"), '\u25ba': (52, "F0 92 L100 48 L0 6"),
'\u25b3': (60, "M0 6 L50 92 L100 6 Z"), '\u25bd': (60, "M0 92 L50 6 L100 92 Z"), '\u25c1': (52, "M100 92 L0 48 L100 6 Z"), '\u25b7': (52, "M0 92 L100 48 L0 6 Z"),
'\u2610': (52, "M0 100 L100 100 L100 0 L0 0 Z"), '\u2611': (52, "M0 100 L100 100 L100 0 L0 0 Z M20 50 L44 24 L84 78"),
'\u25c7': (54, "M50 102 L100 48 L50 -6 L0 48 Z"), '\u25cf': (40, "O50 48 24"), '\u25cb': (54, "M50 96 A100 96 100 48 A100 0 50 0 A0 0 0 48 A0 96 50 96 Z"),
'\u00d7': (44, "M0 18 L100 78 M0 78 L100 18"), '\u2300': (56, "M50 96 A100 96 100 48 A100 0 50 0 A0 0 0 48 A0 96 50 96 Z M0 -4 L100 100"),
'\u2713': (58, "M0 46 L36 6 L100 96"), '\u26a1': (44, "M70 104 L10 44 L90 54 L28 -6 M28 -6 L34 28 M28 -6 L62 6"),
'\u0394': (60, "M0 0 L50 100 L100 0 Z"), '\u21c5': (60, "M22 0 L22 96 M0 70 L22 98 L44 70 M78 100 L78 4 M56 30 L78 2 L100 30"),
}

def parse(s):
    """-> list of ('line', pts, closed) | ('fill', pts) | ('dot', x, y, r)"""
    toks = re.findall(r'[MLACZOF]|-?\d+\.?\d*', s); i = 0; out = []; cur = None; p = (0, 0)
    def num():
        nonlocal i; v = float(toks[i]); i += 1; return v
    def cub(p0, p1, p2, p3, n=14):
        r = []
        for k in range(1, n+1):
            t = k/n; u = 1-t
            r.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
        return r
    fill = False
    def flush(closed=False):
        nonlocal cur
        if cur and len(cur) > 1: out.append(('fill', cur) if fill else ('line', cur, closed))
        cur = None
    while i < len(toks):
        c = toks[i]
        if c in 'MF': flush(); i += 1; fill = c == 'F'; p = (num(), num()); cur = [p]
        elif c == 'L': i += 1; p = (num(), num()); cur.append(p)
        elif c == 'A':
            i += 1; q = (num(), num()); e = (num(), num())
            cur += cub(p, (p[0]+K*(q[0]-p[0]), p[1]+K*(q[1]-p[1])), (e[0]+K*(q[0]-e[0]), e[1]+K*(q[1]-e[1])), e); p = e
        elif c == 'C': i += 1; a = (num(), num()); b = (num(), num()); e = (num(), num()); cur += cub(p, a, b, e); p = e
        elif c == 'Z': i += 1; flush(True)
        elif c == 'O': flush(); i += 1; out.append(('dot', num(), num(), num()))
    flush(); return out

def outline(ch, sw, panel=False):
    w, s = G[ch]
    if panel and ch == 'I': w, s = 10, "M50 0 L50 100"
    if panel and ch == '1': w, s = 26, "M0 76 L90 100 L90 0"
    W_, H_ = w/100*CAP, CAP - sw
    X = lambda x: x/100*W_; Y = lambda y: sw/2 + y/100*H_
    parts = []
    for e in parse(s):
        if e[0] == 'dot': parts.append(Point(X(e[1]), Y(e[2])).buffer(e[3]/100*CAP*(sw/160), 12))
        elif e[0] == 'fill': parts.append(Polygon([(X(x), Y(y)) for x, y in e[1]]))
        else:
            pts = [(X(x), Y(y)) for x, y in e[1]]
            if e[2]:
                pts = pts if pts[0] != pts[-1] else pts[:-1]
                q = pts + pts[:2]
                parts.append(LineString(q).buffer(sw/2, join_style='mitre', mitre_limit=2.2, cap_style='flat'))
            else: parts.append(LineString(pts).buffer(sw/2, join_style='mitre', mitre_limit=2.2, cap_style='flat'))
    g = unary_union(parts)
    if ch.isalnum() and ch not in 'QJ': g = g.intersection(box(-9999, 0, 9999, CAP))
    r = sw*0.10; g = g.buffer(-r, 6).buffer(2*r, 6).buffer(-r, 6)      # tiny ink-rounding on every corner
    return g.simplify(1.1), W_

def build(name, sw, mono, path):
    order = ['.notdef', 'space']; cmap = {32: 'space', 160: 'space'}; glyphs = {}; metrics = {}
    adv_mono = int(0.835*CAP)
    p = TTGlyphPen(None); glyphs['.notdef'] = p.glyph(); glyphs['space'] = TTGlyphPen(None).glyph()
    metrics['.notdef'] = (adv_mono, 0); metrics['space'] = (adv_mono if mono else int(.5*CAP), 0)
    for ch in G:
        g, w = outline(ch, sw, not mono); gn = 'u%04X' % ord(ch)
        adv = adv_mono if mono else int(w + sw + 0.17*CAP)
        ox = (adv - w)/2
        pen = TTGlyphPen(None)
        for poly in (g.geoms if hasattr(g, 'geoms') else [g]):
            for k, ring in enumerate([poly.exterior] + list(poly.interiors)):
                c = list(ring.coords)[:-1]; area = sum(c[i-1][0]*c[i][1]-c[i][0]*c[i-1][1] for i in range(len(c)))
                if (area > 0) == (k == 0): c = c[::-1]            # TrueType: outer clockwise
                pen.moveTo((round(c[0][0]+ox), round(c[0][1])))
                for x, y in c[1:]: pen.lineTo((round(x+ox), round(y)))
                pen.closePath()
        order.append(gn); glyphs[gn] = pen.glyph(); cmap[ord(ch)] = gn; metrics[gn] = (adv, 0)
        if ch.isalpha() and ord(ch) < 128: cmap[ord(ch.lower())] = gn
    fb = FontBuilder(UPM, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
    gl = fb.font['glyf']; fb.setupHorizontalMetrics({k: (metrics[k][0], getattr(gl[k], 'xMin', 0) or 0) for k in order})
    fb.setupHorizontalHeader(ascent=1700, descent=-300); fb.setupNameTable(dict(familyName=name, styleName='Regular', psName=name))
    fb.setupOS2(sTypoAscender=1700, usWinAscent=1700, usWinDescent=300, sCapHeight=CAP, sxHeight=CAP); fb.setupPost(isFixedPitch=1 if mono else 0)
    fb.save(path); return path

if __name__ == '__main__':
    a = build('MicroJetMono', 186, True, HERE+'/MicroJetMono.ttf'); b = build('MicroJetPanel', 170, False, HERE+'/MicroJetPanel.ttf')
    with open(HERE+'/font_data.inc', 'w') as f:
        for n, p in (('kMicroJetMono', a), ('kMicroJetPanel', b)):
            d = open(p, 'rb').read(); f.write('static const unsigned char %s[] = {\n' % n)
            for i in range(0, len(d), 32): f.write(','.join(map(str, d[i:i+32])) + ',\n')
            f.write('};\n'); print(n, len(d))
