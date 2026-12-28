#pragma once
// Thin immediate-mode vector canvas over CoreGraphics: logical units, y DOWN, origin top-left, original cockpit typeface.
#include <CoreGraphics/CoreGraphics.h>
#include <CoreText/CoreText.h>
#include <cmath>
#include <functional>
#include <map>
#include <string>
#include <vector>
namespace av {
struct Col { double r, g, b, a = 1; Col alpha(double k) const { return {r, g, b, a * k}; } Col dim(double k) const { return {r * k, g * k, b * k, a}; } };
extern thread_local bool nightPalette;   // paper-like pages turn dark (tablet at night)
Col nightCol(Col);
constexpr Col rgb(int h, double a = 1) { return {((h >> 16) & 255) / 255.0, ((h >> 8) & 255) / 255.0, (h & 255) / 255.0, a}; }
struct Pt { double x, y; };
enum Align { L = 0, C = 1, R = 2 };
inline constexpr Align RT = R;
enum class Font { Mono, Panel, Sans, SansBold };
constexpr double kPi = 3.14159265358979323846, kD2R = kPi / 180;
constexpr double kAdv = 0.835;      // mono advance / cap height
inline double clampd(double v, double a, double b) { return v < a ? a : v > b ? b : v; }
inline double lerp(double a, double b, double t) { return a + (b - a) * t; }
inline double wrap360(double d) { d = std::fmod(d, 360.0); return d < 0 ? d + 360 : d; }
inline double wrap180(double d) { d = wrap360(d); return d > 180 ? d - 360 : d; }
double interp(double x, const std::vector<Pt>& tab);
std::string fmt(const char* f, ...) __attribute__((format(printf, 1, 2)));

class Canvas {
public:
    CGContextRef c;
    explicit Canvas(CGContextRef ctx) : c(ctx) {}
    void begin(int w, int h, double lw, double lh);         // set logical space lw x lh
    void end();
    // state
    void push() { CGContextSaveGState(c); }
    void pop() { CGContextRestoreGState(c); }
    void move(double x, double y) { CGContextTranslateCTM(c, x, y); }
    void rot(double deg) { CGContextRotateCTM(c, deg * kD2R); }     // + = clockwise on screen
    void scale(double x, double y) { CGContextScaleCTM(c, x, y); }
    void clip(double x, double y, double w, double h) { CGContextClipToRect(c, CGRectMake(x, y, w, h)); }
    void clipPoly(const std::vector<Pt>& p);
    // primitives
    void line(double x0, double y0, double x1, double y1, Col k, double w = 2);
    void dash(double x0, double y0, double x1, double y1, Col k, double w, double on, double off, double phase = 0);
    void poly(const std::vector<Pt>& p, Col k, double w = 2, bool close = false, bool round = false);
    void fill(const std::vector<Pt>& p, Col k);
    void rect(double x, double y, double w, double h, Col k, double lw = 2);
    void fillRect(double x, double y, double w, double h, Col k);
    void roundRect(double x, double y, double w, double h, double r, Col k, double lw);
    void fillRound(double x, double y, double w, double h, double r, Col k);
    void circle(double x, double y, double r, Col k, double lw = 2);
    void disc(double x, double y, double r, Col k);
    // arc: angles in degrees, 0 = up, clockwise positive (compass style)
    void arc(double x, double y, double r, double a0, double a1, Col k, double lw = 2);
    void arcDash(double x, double y, double r, double a0, double a1, Col k, double lw, double on, double off);
    void sector(double x, double y, double r, double a0, double a1, Col k);
    void gradV(double x, double y, double w, double h, Col top, Col bot);
    // text. size = CAP HEIGHT in logical units; y = vertical CENTRE of the capitals.
    void text(double x, double y, const std::string& s, double size, Col k, Align a = L, Font f = Font::Mono);
    static inline bool textBars = false;      // cockpit test: a bar whose colour depends on the wording instead of letters (drawing letters uses several processor cores, which ends a copied process)
    // text with a black halo (labels over graphics)
    void textHalo(double x, double y, const std::string& s, double size, Col k, Align a = L, double halo = 4);
    // number with smaller decimals, Airbus style ("27.2" -> big 27, small .2)
    void num(double x, double y, double v, int dec, double size, Col k, Align a = R);
    double textWidth(const std::string& s, double size, Font f = Font::Mono);
    static CGFontRef font(Font f);
    // a small picture enlarged once to the pixels of the screen (only the part on it); copying that is far quicker than enlarging the small one for every drawing. fits: made for this key and this place on this screen
    struct Big { CGImageRef im = nullptr; CGRect at{}; CGAffineTransform m{}; double t = -99, hi = 0, lo = 0; long key = 0; Big() = default; Big(const Big&) = delete; Big& operator=(const Big&) = delete; ~Big() { if (im) CGImageRelease(im); } };
    bool fits(const Big& k, long key) const { return k.im && k.key == key && CGAffineTransformEqualToTransform(k.m, CGContextGetCTM(c)); }
    void enlarge(CGImageRef small, CGRect r, Big& k, long key); void put(const Big& k);
private:
    struct Run { std::vector<CGGlyph> g; std::vector<CGPoint> p; double w; };
    Run layout(const std::string& s, double size, Font f);
};
inline Pt polar(double x, double y, double r, double deg) { return {x + r * std::sin(deg * kD2R), y - r * std::cos(deg * kD2R)}; }

// Cached static background (own pixel buffer, blitted by memcpy when formats match).
class Layer {
public:
    ~Layer();
    // Renders via fn when size/key changed, then copies into ctx (full frame).
    void blit(CGContextRef ctx, int w, int h, uint64_t key, const std::function<void(CGContextRef)>& fn);
private:
    CGContextRef c_ = nullptr; int w_ = 0, h_ = 0; uint64_t key_ = ~0ull; uint32_t info_ = 0;
};
} // namespace av
