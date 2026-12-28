#include <algorithm>
#include "Canvas.h"
#include <cstdarg>
#include <cstring>
#include <mutex>
#include <unordered_map>
#include "font/font_data.inc"
namespace av {
thread_local bool nightPalette = false;
Col nightCol(Col k) {     // light paper -> near black, dark ink -> soft grey; coloured marks keep their hue
    double hi = std::max({k.r, k.g, k.b}), lo = std::min({k.r, k.g, k.b}), l = (hi + lo) / 2, sat = hi - lo;
    if (k.r > .95 && k.r < .96 && k.b > .97) return {.78, .80, .83, k.a};                          // white lettering on bars
    if (sat > .30) { double t = l > .6 ? .35 : l < .3 ? 1.5 : .9; return {k.r * t, k.g * t, k.b * t, k.a}; }
    if (sat > .12 && l > .2 && l < .5 && k.b > k.r) return {k.r * .55, k.g * .55, k.b * .55, k.a};  // title bars
    double nl = .035 + .74 * std::pow(1 - l, 1.25), t = nl / std::max(l, .02); if (l < .1) return {nl, nl * 1.01, nl * 1.04, k.a};
    return {std::min(1., k.r * t), std::min(1., k.g * t), std::min(1., k.b * t), k.a};
}
double interp(double x, const std::vector<Pt>& t) {
    if (t.empty()) return 0; if (x <= t.front().x) return t.front().y;
    for (size_t i = 1; i < t.size(); i++) if (x <= t[i].x) return lerp(t[i-1].y, t[i].y, (x - t[i-1].x) / (t[i].x - t[i-1].x));
    return t.back().y;
}
std::string fmt(const char* f, ...) { char b[512]; va_list a; va_start(a, f); vsnprintf(b, sizeof b, f, a); va_end(a); return b; }

namespace {
struct Face { CGFontRef font = nullptr; std::unordered_map<uint32_t, std::pair<CGGlyph, double>> map; double cap = 0.7; };
CGFontRef load(const unsigned char* d, size_t n) {
    CGDataProviderRef p = CGDataProviderCreateWithData(nullptr, d, n, nullptr); CGFontRef f = CGFontCreateWithDataProvider(p); CGDataProviderRelease(p); return f;
}
Face& face(Font f) {
    static Face faces[4]; static std::once_flag once;
    std::call_once(once, [] {
        faces[0].font = load(kMicroJetMono, sizeof kMicroJetMono); faces[1].font = load(kMicroJetPanel, sizeof kMicroJetPanel);
        faces[2].font = CGFontCreateWithFontName(CFSTR("ArialMT")); faces[3].font = CGFontCreateWithFontName(CFSTR("Arial-BoldMT"));
        if (!faces[2].font) faces[2].font = CGFontCreateWithFontName(CFSTR("Helvetica"));
        if (!faces[3].font) faces[3].font = CGFontCreateWithFontName(CFSTR("Helvetica-Bold"));
        for (auto& x : faces) if (x.font) { double cap = CGFontGetCapHeight(x.font), u = CGFontGetUnitsPerEm(x.font); if (cap > 0) x.cap = cap / u; }
    });
    return faces[(int)f];
}
std::pair<CGGlyph, double> glyph(Face& F, uint32_t cp) {
    auto it = F.map.find(cp); if (it != F.map.end()) return it->second;
    CTFontRef ct = CTFontCreateWithGraphicsFont(F.font, 1000, nullptr, nullptr); UniChar u[2]; CGGlyph g[2] = {0, 0}; int n = 1;
    if (cp > 0xFFFF) { cp -= 0x10000; u[0] = (UniChar)(0xD800 + (cp >> 10)); u[1] = (UniChar)(0xDC00 + (cp & 0x3FF)); n = 2; } else u[0] = (UniChar)cp;
    CTFontGetGlyphsForCharacters(ct, u, g, n); CGSize adv; CTFontGetAdvancesForGlyphs(ct, kCTFontOrientationHorizontal, g, &adv, 1); CFRelease(ct);
    return F.map[cp] = {g[0], adv.width / 1000};
}
uint32_t next(const std::string& s, size_t& i) {
    unsigned char c = (unsigned char)s[i++]; if (c < 0x80) return c;
    int n = c >= 0xF0 ? 3 : c >= 0xE0 ? 2 : 1; uint32_t v = c & (0x3F >> n); while (n-- && i < s.size()) v = (v << 6) | (s[i++] & 0x3F); return v;
}
inline void sk(CGContextRef c, Col k) { if (nightPalette) k = nightCol(k); CGContextSetRGBStrokeColor(c, k.r, k.g, k.b, k.a); }
// lettering on the dark night pages: never dimmer than a readable grey, blue ink turns light blue
inline void fkText(CGContextRef c, Col k) { if (nightPalette) { k = nightCol(k); double m = std::max({k.r, k.g, k.b}); if (m < .62) { double lift = .62 - m, g = m > .02 ? .62 / m : 1; k = m > .02 ? Col{k.r * g * .7 + .3 * (k.r + lift), k.g * g * .7 + .3 * (k.g + lift), k.b * g * .7 + .3 * (k.b + lift), k.a} : Col{.62, .62, .62, k.a}; } } CGContextSetRGBFillColor(c, k.r, k.g, k.b, k.a); }
inline void fk(CGContextRef c, Col k) { if (nightPalette) k = nightCol(k); CGContextSetRGBFillColor(c, k.r, k.g, k.b, k.a); }
void path(CGContextRef c, const std::vector<Pt>& p, bool close) {
    CGContextBeginPath(c); if (p.empty()) return; CGContextMoveToPoint(c, p[0].x, p[0].y);
    for (size_t i = 1; i < p.size(); i++) CGContextAddLineToPoint(c, p[i].x, p[i].y);
    if (close) CGContextClosePath(c);
}
} // namespace
CGFontRef Canvas::font(Font f) { return face(f).font; }

void Canvas::begin(int w, int h, double lw, double lh) {
    CGContextSaveGState(c); CGContextTranslateCTM(c, 0, h); CGContextScaleCTM(c, w / lw, -h / lh);
    CGContextSetShouldAntialias(c, true); CGContextSetShouldSmoothFonts(c, false);
    CGContextSetAllowsFontSubpixelPositioning(c, true); CGContextSetShouldSubpixelPositionFonts(c, true);
    CGContextSetShouldSubpixelQuantizeFonts(c, true); CGContextSetLineCap(c, kCGLineCapButt); CGContextSetLineJoin(c, kCGLineJoinMiter);
    CGContextSetInterpolationQuality(c, kCGInterpolationNone);
}
void Canvas::end() { CGContextRestoreGState(c); }
void Canvas::clipPoly(const std::vector<Pt>& p) { path(c, p, true); CGContextClip(c); }
void Canvas::line(double x0, double y0, double x1, double y1, Col k, double w) {
    sk(c, k); CGContextSetLineWidth(c, w); CGPoint p[2] = {{x0, y0}, {x1, y1}}; CGContextStrokeLineSegments(c, p, 2);
}
void Canvas::dash(double x0, double y0, double x1, double y1, Col k, double w, double on, double off, double ph) {
    CGFloat d[2] = {on, off}; CGContextSetLineDash(c, ph, d, 2); line(x0, y0, x1, y1, k, w); CGContextSetLineDash(c, 0, nullptr, 0);
}
void Canvas::poly(const std::vector<Pt>& p, Col k, double w, bool close, bool round) {
    sk(c, k); CGContextSetLineWidth(c, w); path(c, p, close);
    if (round) { CGContextSetLineJoin(c, kCGLineJoinRound); CGContextSetLineCap(c, kCGLineCapRound); }
    CGContextStrokePath(c);
    if (round) { CGContextSetLineJoin(c, kCGLineJoinMiter); CGContextSetLineCap(c, kCGLineCapButt); }
}
void Canvas::fill(const std::vector<Pt>& p, Col k) { fk(c, k); path(c, p, true); CGContextFillPath(c); }
void Canvas::rect(double x, double y, double w, double h, Col k, double lw) { sk(c, k); CGContextStrokeRectWithWidth(c, CGRectMake(x, y, w, h), lw); }
void Canvas::fillRect(double x, double y, double w, double h, Col k) { fk(c, k); CGContextFillRect(c, CGRectMake(x, y, w, h)); }
void Canvas::roundRect(double x, double y, double w, double h, double r, Col k, double lw) {
    CGPathRef p = CGPathCreateWithRoundedRect(CGRectMake(x, y, w, h), r, r, nullptr); sk(c, k); CGContextSetLineWidth(c, lw);
    CGContextAddPath(c, p); CGContextStrokePath(c); CGPathRelease(p);
}
void Canvas::fillRound(double x, double y, double w, double h, double r, Col k) {
    CGPathRef p = CGPathCreateWithRoundedRect(CGRectMake(x, y, w, h), r, r, nullptr); fk(c, k); CGContextAddPath(c, p); CGContextFillPath(c); CGPathRelease(p);
}
void Canvas::circle(double x, double y, double r, Col k, double lw) { sk(c, k); CGContextSetLineWidth(c, lw); CGContextStrokeEllipseInRect(c, CGRectMake(x - r, y - r, 2 * r, 2 * r)); }
void Canvas::disc(double x, double y, double r, Col k) { fk(c, k); CGContextFillEllipseInRect(c, CGRectMake(x - r, y - r, 2 * r, 2 * r)); }
void Canvas::arc(double x, double y, double r, double a0, double a1, Col k, double lw) {
    sk(c, k); CGContextSetLineWidth(c, lw); CGContextBeginPath(c); CGContextAddArc(c, x, y, r, (a0 - 90) * kD2R, (a1 - 90) * kD2R, 0); CGContextStrokePath(c);
}
void Canvas::arcDash(double x, double y, double r, double a0, double a1, Col k, double lw, double on, double off) {
    CGFloat d[2] = {on, off}; CGContextSetLineDash(c, 0, d, 2); arc(x, y, r, a0, a1, k, lw); CGContextSetLineDash(c, 0, nullptr, 0);
}
void Canvas::sector(double x, double y, double r, double a0, double a1, Col k) {
    fk(c, k); CGContextBeginPath(c); CGContextMoveToPoint(c, x, y); CGContextAddArc(c, x, y, r, (a0 - 90) * kD2R, (a1 - 90) * kD2R, 0); CGContextClosePath(c); CGContextFillPath(c);
}
void Canvas::gradV(double x, double y, double w, double h, Col a, Col b) {
    CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB(); CGFloat k[8] = {a.r, a.g, a.b, a.a, b.r, b.g, b.b, b.a}, l[2] = {0, 1};
    CGGradientRef g = CGGradientCreateWithColorComponents(cs, k, l, 2); push(); clip(x, y, w, h);
    CGContextDrawLinearGradient(c, g, CGPointMake(x, y), CGPointMake(x, y + h), 0); pop(); CGGradientRelease(g); CGColorSpaceRelease(cs);
}
Canvas::Run Canvas::layout(const std::string& s, double size, Font f) {
    Face& F = face(f); double em = size / F.cap; Run r; r.w = 0; r.g.reserve(s.size()); r.p.reserve(s.size());
    for (size_t i = 0; i < s.size();) { auto [g, adv] = glyph(F, next(s, i)); r.g.push_back(g); r.p.push_back(CGPointMake(r.w, 0)); r.w += adv * em; }
    return r;
}
double Canvas::textWidth(const std::string& s, double size, Font f) { return layout(s, size, f).w; }
void Canvas::text(double x, double y, const std::string& s, double size, Col k, Align a, Font f) {
    if (s.empty()) return; Run r = layout(s, size, f); double ox = a == L ? 0 : a == C ? -r.w / 2 : -r.w;
    if (textBars) { uint64_t h = 1469598103934665603ull; auto mix = [&](const void* p, size_t n) { for (size_t i = 0; i < n; i++) h = (h ^ ((const uint8_t*)p)[i]) * 1099511628211ull; }; mix(s.data(), s.size()); mix(&k, sizeof k); mix(&size, sizeof size); CGContextSetRGBFillColor(c, (h & 255) / 255., (h >> 8 & 255) / 255., (h >> 16 & 255) / 255., 1); CGContextFillRect(c, CGRectMake(x + ox, y - size / 2, std::max(r.w, size), size)); return; }
    Face& F = face(f); fkText(c, k); CGContextSetFont(c, F.font); CGContextSetFontSize(c, size / F.cap); CGContextSetTextDrawingMode(c, kCGTextFill);
    CGContextSetTextMatrix(c, CGAffineTransformMake(1, 0, 0, -1, 0, 0));
    for (auto& p : r.p) { p.x += x + ox; p.y = -(y + size / 2); }
    CGContextShowGlyphsAtPositions(c, r.g.data(), r.p.data(), r.g.size());
}
void Canvas::textHalo(double x, double y, const std::string& s, double size, Col k_, Align a, double halo) {
    if (s.empty()) return; Run r = layout(s, size, Font::Mono); double ox = a == L ? 0 : a == C ? -r.w / 2 : -r.w;
    if (textBars) { uint64_t h = 1469598103934665603ull; auto mix = [&](const void* p, size_t n) { for (size_t i = 0; i < n; i++) h = (h ^ ((const uint8_t*)p)[i]) * 1099511628211ull; }; mix(s.data(), s.size()); mix(&k_, sizeof k_); mix(&size, sizeof size); CGContextSetRGBFillColor(c, (h & 255) / 255., (h >> 8 & 255) / 255., (h >> 16 & 255) / 255., 1); CGContextFillRect(c, CGRectMake(x + ox, y - size / 2, std::max(r.w, size), size)); return; }
    Face& F = face(Font::Mono); CGContextSetFont(c, F.font); CGContextSetFontSize(c, size / F.cap); CGContextSetTextMatrix(c, CGAffineTransformMake(1, 0, 0, -1, 0, 0));
    for (auto& p : r.p) { p.x += x + ox; p.y = -(y + size / 2); }
    // black halo from cached glyph bitmaps drawn at 8 offsets (stroked glyphs are ~50x slower)
    CGContextSetTextDrawingMode(c, kCGTextFill); CGContextSetRGBFillColor(c, 0, 0, 0, 1); double d = halo * .5; std::vector<CGPoint> q(r.p.size());
    for (int k = 0; k < 8; k++) { double a8 = k * kPi / 4; for (size_t i = 0; i < q.size(); i++) q[i] = CGPointMake(r.p[i].x + d * std::cos(a8), r.p[i].y + d * std::sin(a8)); CGContextShowGlyphsAtPositions(c, r.g.data(), q.data(), r.g.size()); }
    fk(c, k_); CGContextShowGlyphsAtPositions(c, r.g.data(), r.p.data(), r.g.size());
}
void Canvas::num(double x, double y, double v, int dec, double size, Col k, Align a) {
    std::string s = fmt("%.*f", dec, v); size_t p = s.find('.'); if (p == std::string::npos) { text(x, y, s, size, k, a); return; }
    std::string A = s.substr(0, p), B = s.substr(p); double sm = size * 0.78, wa = textWidth(A, size), wb = textWidth(B, sm), w = wa + wb;
    double x0 = a == L ? x : a == C ? x - w / 2 : x - w; text(x0, y, A, size, k); text(x0 + wa, y + (size - sm) / 2, B, sm, k);
}

void Canvas::enlarge(CGImageRef im, CGRect r, Big& k, long key) {     // r: as for CGContextDrawImage, y up; to be called with the matrix that fits() was asked with
    static CGColorSpaceRef cs = CGColorSpaceCreateWithName(kCGColorSpaceSRGB); const CGAffineTransform M = CGContextGetCTM(c), F = CGAffineTransformMake(1, 0, 0, -1, 0, 2 * r.origin.y + r.size.height), A = CGAffineTransformConcat(F, M);
    const CGRect d = CGRectIntersection(CGRectIntegral(CGRectApplyAffineTransform(r, A)), CGRectMake(0, 0, CGBitmapContextGetWidth(c), CGBitmapContextGetHeight(c)));
    if (k.im) CGImageRelease(k.im); k.im = nullptr; k.at = d; k.m = M; k.key = key; if (CGRectIsEmpty(d)) return;
    CGContextRef b = CGBitmapContextCreate(nullptr, (size_t)d.size.width, (size_t)d.size.height, 8, 0, cs, (uint32_t)kCGImageAlphaPremultipliedFirst | (uint32_t)kCGBitmapByteOrder32Little); if (!b) return;
    CGContextSetInterpolationQuality(b, kCGInterpolationNone); CGContextTranslateCTM(b, -d.origin.x, -d.origin.y); CGContextConcatCTM(b, A); CGContextDrawImage(b, r, im); k.im = CGBitmapContextCreateImage(b); CGContextRelease(b);
}
void Canvas::put(const Big& k) { if (!k.im) return; CGContextSaveGState(c); CGContextConcatCTM(c, CGAffineTransformInvert(CGContextGetCTM(c))); CGContextDrawImage(c, k.at, k.im); CGContextRestoreGState(c); }

Layer::~Layer() { if (c_) CGContextRelease(c_); }
void Layer::blit(CGContextRef ctx, int w, int h, uint64_t key, const std::function<void(CGContextRef)>& fn) {
    void* dst = CGBitmapContextGetData(ctx); size_t dbpr = dst ? CGBitmapContextGetBytesPerRow(ctx) : 0;
    uint32_t info = dst ? (uint32_t)CGBitmapContextGetBitmapInfo(ctx) : 0;
    bool direct = dst && CGBitmapContextGetBitsPerPixel(ctx) == 32 && CGBitmapContextGetBitsPerComponent(ctx) == 8 && (int)CGBitmapContextGetWidth(ctx) == w && (int)CGBitmapContextGetHeight(ctx) == h;
    if (!direct) info = kCGImageAlphaPremultipliedFirst | kCGBitmapByteOrder32Little;
    if (!c_ || w != w_ || h != h_ || info != info_) {
        if (c_) CGContextRelease(c_);
        CGColorSpaceRef cs = direct ? CGColorSpaceRetain(CGBitmapContextGetColorSpace(ctx)) : CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
        c_ = CGBitmapContextCreate(nullptr, (size_t)w, (size_t)h, 8, 0, cs, info); CGColorSpaceRelease(cs);
        w_ = w; h_ = h; info_ = info; key_ = ~key;
    }
    if (key != key_) { CGContextClearRect(c_, CGRectMake(0, 0, w, h)); fn(c_); CGContextFlush(c_); key_ = key; }
    if (direct) {
        CGContextFlush(ctx); const char* s = (const char*)CGBitmapContextGetData(c_); size_t sb = CGBitmapContextGetBytesPerRow(c_); char* d = (char*)dst;
        if (sb == dbpr) memcpy(d, s, sb * (size_t)h); else for (int y = 0; y < h; y++) memcpy(d + (size_t)y * dbpr, s + (size_t)y * sb, (size_t)w * 4);
    } else {
        CGImageRef im = CGBitmapContextCreateImage(c_); CGContextSaveGState(ctx); CGContextSetBlendMode(ctx, kCGBlendModeCopy);
        CGContextDrawImage(ctx, CGRectMake(0, 0, w, h), im); CGContextRestoreGState(ctx); CGImageRelease(im);
    }
}
} // namespace av
