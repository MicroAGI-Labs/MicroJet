// Primary flight display of the Boeing glass cockpits: parts for all types (tapes, attitude, heading arc, mode annunciator) and the picture of the 737NG made of them.
#include "Boeing.h"
namespace av::boeing {
namespace {
std::vector<Pt> rounded(double x0, double y0, double x1, double y1, double r) {
    std::vector<Pt> q; const double cx[4] = {x1 - r, x1 - r, x0 + r, x0 + r}, cy[4] = {y0 + r, y1 - r, y1 - r, y0 + r};
    for (int c = 0; c < 4; c++) for (int i = 0; i <= 8; i++) q.push_back(polar(cx[c], cy[c], r, c * 90 + i * 11.25)); return q;
}
// a digit wheel: d = 0..10 (the fraction rolls the next one in from above)
void wheel(Canvas& v, double x, double yc, double d, double size, double pitch, Col c, bool all = false) {
    const int i = (int)std::floor(d), n = 10; const double f = d - i; auto put = [&](int k, double y) { v.text(x, y, std::string(1, (char)('0' + ((k % n) + n) % n)), size, c, C); };
    put(i, yc + f * pitch); if (f > .02 || all) put(i + 1, yc + (f - 1) * pitch); if (!all) return; if (f < .3) put(i - 1, yc + (f + 1) * pitch); if (f > .7) put(i + 2, yc + (f - 2) * pitch);
}
void flag(Canvas& v, double x, double y, const std::string& s, double size) { const double w = v.textWidth(s, size) + size * .7; v.fillRect(x - w / 2, y - size * .85, w, size * 1.7, kBack); v.rect(x - w / 2, y - size * .85, w, size * 1.7, kAmber, 3); v.text(x, y, s, size, kAmber, C); }
} // namespace

// ---------------------------------------------------------------- where the values come from
int efis(Props& p, int side) { const double s = p.g("b/sw/dspl-ctl", 1); return s < .5 ? 0 : s > 1.5 ? 1 : side; }
Source source(Props& p, int side) {
    Source r; const double si = p.g("b/sw/irs", 1), sf = p.g("b/sw/fmc", 1), sd = p.g("b/sw/dspl-source", 1); r.irs = si < .5 ? 0 : si > 1.5 ? 1 : side; r.fms = sf < .5 ? 0 : sf > 1.5 ? 1 : side; r.adc = sd < .5 ? 0 : sd > 1.5 ? 1 : side;
    if (p.has(side ? "b/x/src-irs-r" : "b/x/src-irs-l")) { const int k = (int)std::lround(p.g(side ? "b/x/src-irs-r" : "b/x/src-irs-l")); if (k) r.irs = k == 1 ? 2 : 1 - side; }      // 747: own, centre or other unit; 757 and 767: ALTN is the centre unit
    static const char* const ir[3] = {"sys/ir-1", "sys/ir-2", "sys/ir-3"}; const double m = p.g(ir[r.irs], 2); const bool on = p.on("sys/adirs", 1); r.att = on && m > 1.5; r.nav = on && m > 1.5 && m < 2.5 && p.on("sys/adirs-nav", 1); r.hdg = on && m > 1.5 && p.on("sys/adirs-hdg", 1);
    r.air = p.on("sys/adr-data", 1) && !p.on(r.adc ? "sys/adr-2-lamp" : "sys/adr-1-lamp") && !p.on("sys/spd-backup"); if (p.on(side ? "b/sw/adata-r" : "b/sw/adata-l")) r.adc ^= 1; if (r.irs < 2 && !p.has("b/x/src-irs-l") && p.on(side ? "b/sw/adata-r" : "b/sw/adata-l")) r.irs ^= 1; if (std::lround(p.g(side ? "b/sw/nav-r" : "b/sw/nav-l")) == 1) r.fms ^= 1; r.fmc = !p.on(r.fms ? "fms/off-2" : "fms/off-1") && p.on("sys/adirs-nav", 1); return r;
}
bool stdBaro(Props& p, int side) { const char* n = efis(p, side) ? "controls/efis-r-std" : "controls/efis-l-std"; return p.has(n) ? p.on(n) : p.on("controls/baro-std"); }
static double altitude0(Props& p, int side);
double altitude(Props& p, int side) { return altitude0(p, side) + staticError(p, side).alt; }
static double altitude0(Props& p, int side) {
    const double a = p.g("pos/alt-ind-ft"); if (!p.has("controls/baro-std") || !p.has("pos/alt-press-ft")) return a; const bool s = stdBaro(p, side); if (s == p.on("controls/baro-std")) return a;
    const double q = p.g("controls/baro-hpa"); return s ? p.g("pos/alt-press-ft") : p.g("pos/alt-press-ft") - baroAlt(q > 800 ? q : 1013.25);
}
double minimums(Props& p, int side, bool& baro) {
    const int s = efis(p, side); baro = p.on(s ? "b/efis/r/mins-ref" : "b/efis/l/mins-ref"); const char* n = s ? "b/efis/r/mins" : "b/efis/l/mins"; if (p.has(n) && p.g(n) > 0) return p.g(n);
    if (p.g("fms/radio-min-ft") > 0) { baro = false; return p.g("fms/radio-min-ft"); } if (p.g("fms/baro-min-ft") > 0) { baro = true; return p.g("fms/baro-min-ft"); } return 0;
}
bool minsReached(Props& p, int side) { bool b; const double m = minimums(p, side, b); if (m <= 0 || ground(p)) return false; if (p.on(efis(p, side) ? "b/efis/r/mins-seen" : "b/efis/l/mins-seen")) return false; return b ? altitude(p, side) < m && p.g("pos/ra-ft") < 2500 : p.g("pos/ra-ft") < m; }

// ---------------------------------------------------------------- airspeed
void speedTape(Frame& f, const SpeedTape& s, double x, double y, double w, double h) {
    Canvas& v = f.v; const double yc = y + h / 2, xr = x + w, k = h / 120; auto Y = [&](double q) { return yc - (q - s.ias) * k; };
    if (!s.valid) { flag(v, x + w / 2, yc, "SPD", 28); return; }
    v.fillRect(x, y, w, h, kTape); v.push(); v.clip(x - 2, y, w + 80, h);
    for (int q = std::max(30, (int)((s.ias - 62) / 10) * 10); q <= s.ias + 62; q += 10) { v.line(xr - 17, Y(q), xr, Y(q), kWhite, 3.4); if (q % 20 == 0) v.text(xr - 27, Y(q), fmt("%d", q), 25, kWhite, RT); }
    // red and black: above the highest speed, below the stick shaker; amber: too slow to manoeuvre
    auto barber = [&](double a, double b) { if (b - a < 1) return; v.fillRect(xr, a, 13, b - a, kBack); v.push(); v.clip(xr, a, 13, b - a); for (double q = std::floor((a - y) / 22) * 22 + y; q < b; q += 22) v.fillRect(xr, q, 13, 11, kRed); v.pop(); };
    if (s.max > 0) barber(y, std::min(y + h, Y(s.max))); if (s.manMax > 0 && s.manMax < s.max) v.rect(xr + 1.5, std::max(y, Y(s.max)), 8, std::max(0.0, Y(s.manMax) - std::max(y, Y(s.max))), kAmber, 3);
    if (s.manMin > 0) { const double a = std::max(y - 6, Y(s.manMin)), b = std::min(y + h + 6, Y(std::max(s.shaker, 0.0))); if (b > a) { v.fillRect(xr, a, 11, b - a, kBack); v.rect(xr + 1.5, a, 8, b - a, kAmber, 3); } } if (s.shaker > 0) barber(std::max(y, Y(s.shaker)), y + h);
    double last = -1e9; for (auto& b : s.bugs) { const double yb = Y(b.v); if (yb < y - 14 || yb > y + h + 14) continue; if (b.kind == 1) { v.poly({{xr - 2, yb}, {xr + 15, yb - 11}, {xr + 15, yb + 11}}, b.c, 3.2, true); continue; } double yt = yb; if (std::fabs(yt - last) < 24) yt = last + (yt > last ? 24 : -24); last = yt; if (b.kind == 0 && yb > y && yb < y + h) v.line(xr - 12, yb, xr + 13, yb, b.c, 3.8); if (yt > y + 10 && yt < y + h - 10) v.text(s.selOn && s.sel > 0 && std::fabs(yt - clampd(Y(s.sel), y, y + h)) < 23 ? xr + 39 : xr + 18, yt, b.s, 21, b.c); }
    v.pop();
    if (std::fabs(s.trend) > 3 && s.ias > 46) { const double e = clampd(Y(s.ias + s.trend), y + 2, y + h - 2), d = s.trend > 0 ? 1 : -1, xt = xr - 9; v.line(xt, yc, xt, e + d * 8, kGreen, 4); v.fill({{xt - 9, e + d * 15}, {xt, e}, {xt + 9, e + d * 15}}, kGreen); }
    if (s.selOn && s.sel > 0) { const double q = clampd(Y(s.sel), y, y + h); v.push(); v.clip(x, y, w + 80, h); v.poly({{xr - 10, q}, {xr + 6, q - 13}, {xr + 32, q - 13}, {xr + 32, q + 13}, {xr + 6, q + 13}}, kBack, 8, true); v.poly({{xr - 10, q}, {xr + 6, q - 13}, {xr + 32, q - 13}, {xr + 32, q + 13}, {xr + 6, q + 13}}, kMag, 4, true); v.pop(); }
    // window with the rolling digits
    const std::vector<Pt> box = {{x - 12, yc - 44}, {xr - 33, yc - 44}, {xr - 33, yc - 13}, {xr - 17, yc}, {xr - 33, yc + 13}, {xr - 33, yc + 44}, {x - 12, yc + 44}}; v.fill(box, kBack); v.poly(box, s.low ? kAmber : kWhite, s.low ? 5 : 3.2, true);
    v.push(); v.clip(x - 9, yc - 41, w - 26, 82); { const double a = std::max(s.least, s.ias), o = std::fmod(a, 10), xs = xr - 48, st = 29; const double t = std::fmod(std::floor(a / 10), 10) + (o > 9 ? o - 9 : 0), u = std::fmod(std::floor(a / 100), 10) + (std::fmod(a, 100) > 99 ? o - 9 : 0); wheel(v, xs, yc, o, 34, 50, kWhite, true); wheel(v, xs - st, yc, t, 34, 50, kWhite); if (a >= 99) wheel(v, xs - 2 * st, yc, u, 34, 50, kWhite); } v.pop();
    if (s.selOn && s.sel > 0) v.text(x + w / 2 + 10, y - 30, s.mcp > 0 ? fmt("%.3f", s.mcp).substr(1) : fmt("%.0f", s.sel), 33, kMag, C);
    if (s.noV) { const char* q = "NO VSPD"; for (int i = 0; q[i]; i++) v.text(xr + 29, y + 60 + i * 27, std::string(1, q[i]), 21, kAmber, C); }
    if (h < 570 && s.foot.size() > 3 && s.footCol.r > .9) v.text(xr + 20, y + 12, s.foot.substr(0, 2), 18, kGreen), v.text(xr + 20, y + 36, s.foot.substr(3), 18, kGreen); else if (!s.foot.empty()) v.text(xr + 20, s.footCol.r > .9 ? y + 14 : y + h + 34, s.foot, 20, kGreen);
    if (s.mach > 0) v.text(x + w / 2, y + h + 34, fmt("%.3f", s.mach).substr(s.mach < 1), 31, kWhite, C);
}

// ---------------------------------------------------------------- altitude
void altTape(Frame& f, const AltTape& a, double x, double y, double w, double h) {
    Canvas& v = f.v; const double yc = y + h / 2, k = h / 820, al = a.alt; auto Y = [&](double q) { return yc - (q - al) * k; };
    if (!a.valid) { flag(v, x + w / 2, yc, "ALT", 28); return; }
    v.fillRect(x, y, w, h, kTape); v.push(); v.clip(x - 14, y, w + 14, h);
    if (a.landing > -9000) { const double e = Y(a.landing); if (e < y + h) { const double t = std::max(y, e); v.push(); v.clip(x, t, w, y + h - t); for (double q = t - w; q < y + h; q += 22) v.line(x, q + w, x + w, q, kAmber, 3); v.pop(); if (e > y) v.line(x, e, x + w, e, kAmber, 4); } const double w5 = Y(a.landing + 500), w1 = Y(a.landing + 1000); v.fillRect(x - 11, std::max(y, w1), 8, std::max(0.0, std::min(y + h, w5) - std::max(y, w1)), kWhite); v.fillRect(x - 11, std::max(y, w5), 8, std::max(0.0, std::min(y + h, e) - std::max(y, w5)), kAmber); }
    for (int q = (int)std::floor((al - 420) / 100) * 100; q <= al + 420; q += 100) {
        const double Yq = Y(q); v.line(x, Yq, x + 17, Yq, kWhite, q % 500 == 0 ? 6 : 3.4); if (q % 200) continue; const int z = std::abs(q); v.text(x + w - 8, Yq, fmt("%03d", z % 1000), 20, kWhite, RT); if (z >= 1000) v.text(x + w - 8 - 3 * 20 * kAdv, Yq, fmt("%d", z / 1000), 25, kWhite, RT); else if (q < 0) v.text(x + w - 60, Yq, "-", 20, kWhite, RT);
        if (q % 1000 == 0) { v.line(x + 24, Yq - 20, x + w - 4, Yq - 20, kWhite, 2.6); v.line(x + 24, Yq + 20, x + w - 4, Yq + 20, kWhite, 2.6); }
    }
    if (a.mins != 0 && a.minsBaro) { const double q = Y(a.mins); const Col c = a.minsHit ? kAmber : kGreen; v.line(x, q, x + w, q, c, 4); v.fill({{x - 13, q - 14}, {x + 3, q}, {x - 13, q + 14}}, c); }
    if (a.sel > -9000) { const double q = clampd(Y(a.sel), y, y + h); const std::vector<Pt> b = {{x - 11, q - 44}, {x + 13, q - 44}, {x + 13, q + 44}, {x - 11, q + 44}, {x - 11, q + 11}, {x + 2, q}, {x - 11, q - 11}}; v.poly(b, kBack, 7, true); v.poly(b, kMag, 4, true); }
    v.pop();
    // window: ten thousands (green hatched below 10,000 ft), thousands large, hundreds, rolling twenties
    const double bx = x + 30, bw = w + 6; const std::vector<Pt> box = {{bx, yc - 44}, {bx + bw, yc - 44}, {bx + bw, yc + 44}, {bx, yc + 44}, {bx, yc + 13}, {bx - 16, yc}, {bx, yc - 13}}; v.fill(box, kBack); v.poly(box, kWhite, 3.2, true);
    { v.push(); v.clip(bx + 2, yc - 41, bw - 4, 82); const double q = std::fabs(al), t = std::fmod(q, 100) / 20, xx = bx + bw - 10; static const char* const tw[10] = {"00", "20", "40", "60", "80", "00", "20", "40", "60", "80"}; const double c = t > 4 ? t - 4 : 0, hu = std::fmod(std::floor(q / 100), 10), th = std::fmod(std::floor(q / 1000), 10), tt = std::floor(q / 10000);
      v.push(); { const double sz = 23, px = 34; const int i = (int)std::floor(t); const double fr = t - i; for (int j = -1; j <= 2; j++) v.text(xx - sz * kAdv, yc + (fr - j) * px, tw[(i + j + 5) % 5], sz, kWhite, C); } v.pop();
      const double c3 = hu > 8.5 ? c : 0, c4 = th > 8.5 ? c3 : 0; wheel(v, xx - 50, yc, hu + c, 23, 44, kWhite); if (q >= 980 || true) wheel(v, xx - 76, yc, th + c3, 34, 54, kWhite); if (tt + c4 > 0) wheel(v, xx - 105, yc, tt + c4, 34, 54, kWhite); else if (al >= 0) { v.push(); v.clip(xx - 118, yc - 19, 25, 38); for (double d = -40; d < 40; d += 9) v.line(xx - 118, yc + d + 25, xx - 93, yc + d, kGreen, 3); v.pop(); } if (al < 0) v.text(xx - 105, yc, "-", 30, kWhite, C); v.pop(); }
    // selected altitude above the tape, metres when wanted
    if (a.sel > -9000) { const int z = (int)std::lround(a.sel); const double xx = x + w + 6; if (a.alert || a.alertAmber) { const Col c = a.alertAmber ? kAmber : kWhite; if (!a.alertAmber || f.flash()) v.rect(x - 4, y - 53, w + 18, 46, c, 3.4); } v.text(xx, y - 30, fmt("%03d", z % 1000), 24, kMag, RT); if (z >= 1000) v.text(xx - 3 * 24 * kAdv - 2, y - 30, fmt("%d", z / 1000), 33, kMag, RT); if (a.metres) { v.text(xx - 26, y - 76, fmt("%.0f", a.sel * .3048), 21, kMag, RT); v.text(xx - 20, y - 76, "M", 17, kCyan); } }
    if (a.metres) { v.fillRect(bx + 2, yc - 78, bw - 4, 33, kBack); v.rect(bx, yc - 79, bw, 35, kWhite, 2.6); v.text(bx + bw - 30, yc - 61, fmt("%.0f", al * .3048), 21, kWhite, RT); v.text(bx + bw - 25, yc - 61, "M", 17, kCyan); }
}

// ---------------------------------------------------------------- vertical speed
void vsScale(Frame& f, double fpm, double selFpm, bool selOn, double raLo, double raHi, bool valid, double x, double yc) {
    Canvas& v = f.v; if (!valid) { const char* q = "V/S"; for (int i = 0; q[i]; i++) v.text(x + 40, yc - 30 + i * 30, std::string(1, q[i]), 24, kAmber, C); return; }
    auto Y = [](double q) { const double a = std::fabs(q); return (q < 0 ? 1 : -1) * interp(a, {{0, 0}, {500, 52}, {1000, 104}, {2000, 158}, {6000, 204}, {7000, 206}}); };
    const std::vector<Pt> face = {{x, yc - 222}, {x + 42, yc - 222}, {x + 88, yc - 118}, {x + 88, yc + 118}, {x + 42, yc + 222}, {x, yc + 222}, {x, yc + 72}, {x + 20, yc + 54}, {x + 20, yc - 54}, {x, yc - 72}}; v.fill(face, kTape);
    for (double q : {0.0, 500.0, 1000.0, 1500.0, 2000.0, 4000.0, 6000.0}) for (int s : {-1, 1}) { const double y = yc + Y(q * s); const bool big = q == 0 || q == 1000 || q == 2000 || q == 6000; v.line(x + 26, y, x + (big ? 41 : 36), y, kWhite, big ? 4.6 : 3); if (big && q > 0) v.text(x + 11, y, fmt("%.0f", q / 1000), 20, kWhite, C); }
    if (raLo > raHi - 1e8 && raLo > -9e4) { v.fillRect(x + 42, yc + Y(raLo), 12, yc + 204 - (yc + Y(raLo)), kRed); } if (raHi < 9e4) v.fillRect(x + 42, yc - 204, 12, yc + Y(raHi) - (yc - 204), kRed);
    if (selOn) { const double y = yc + Y(selFpm); v.line(x + 24, y - 5, x + 52, y - 5, kMag, 4); v.line(x + 24, y + 5, x + 52, y + 5, kMag, 4); }
    v.push(); v.clipPoly(face); v.line(x + 170, yc, x + 42, yc + Y(fpm), kWhite, 6.5); v.pop();
    if (std::fabs(fpm) > 400) { const double q = std::round(std::fabs(fpm) / 50) * 50; v.text(x + 94, fpm > 0 ? yc - 246 : yc + 246, fmt("%.0f", std::min(9999.0, q)), 24, kWhite, RT); }
}

// ---------------------------------------------------------------- attitude
void attitude(Frame& f, const Attitude& a, double cx, double cy, double hw, double hh, double k) {
    Canvas& v = f.v; const auto frame = rounded(cx - hw, cy - hh, cx + hw, cy + hh, 44); if (!a.valid) { v.fill(frame, kBack); flag(v, cx, cy - 10, "ATT", 36); return; }
    v.push(); v.clipPoly(frame); v.push(); v.move(cx, cy); v.rot(-a.roll); const double hy = clampd(a.pitch * k, -hh * 1.25, hh * 1.25);
    v.fillRect(-700, -700, 1400, 700 + hy, kSky); v.fillRect(-700, hy, 1400, 1400, kGround); v.line(-700, hy, 700, hy, kWhite, 3.6);
    v.push(); v.clip(-150, -hh * .70, 300, hh * 1.52); v.move(0, a.pitch * k);
    for (int d = -36; d <= 36; d++) { const double q = d * 2.5, y = -q * k; if (!d || std::fabs(a.pitch - q) > hh / k + 2) continue; const int m = std::abs(d) % 4; const double w = m == 0 ? 74 : m == 2 ? 37 : 18; v.line(-w, y, w, y, kWhite, 3.2); const double yc = y + a.pitch * k; if (m == 0 && yc > -hh * .70 + 11 && yc < hh * .82 - 11) {      // no half numbers at the edge
        const std::string s = fmt("%.0f", std::fabs(q)); v.text(-w - 12, y, s, 21, kWhite, RT); v.text(w + 12, y, s, 21, kWhite); } }
    v.pop();
    // limit of the angle of attack: the wing symbol meets it when the stick shaker starts
    if (a.pli < 25) { const double y = -a.pli * k; if (y > -hh * .92) for (int s : {-1, 1}) { v.poly({{s * 62.0, y + 20}, {s * 62.0, y}, {s * 150.0, y}}, kAmber, 5.5); for (int i = 1; i < 4; i++) v.line(s * (62 + i * 26), y, s * (72 + i * 26), y - 17, kAmber, 5); } }
    // pointer of the bank scale with the slip block
    const double R = hh * .845; { const Col c = std::fabs(a.roll) > 35 ? kAmber : kWhite; const std::vector<Pt> tri = {{0, -R + 2}, {-17, -R + 28}, {17, -R + 28}}; const double sx = clampd(a.slip, -2.2, 2.2) * 17; std::fabs(a.roll) > 35 ? v.fill(tri, c) : v.poly(tri, c, 3.4, true); const bool full = std::fabs(a.slip) > 1.9; full ? v.fillRect(-17 + sx, -R + 31, 34, 9, c) : v.rect(-17 + sx, -R + 31, 34, 9, c, 3); }
    v.pop();
    for (int b : {10, 20, 30, 45, 60}) for (int s : {-1, 1}) { const Pt p0 = polar(cx, cy, R, s * b), p1 = polar(cx, cy, R + (b == 30 || b == 60 ? 27 : 15), s * b); v.line(p0.x, p0.y, p1.x, p1.y, kWhite, 3.4); } v.fill({{cx, cy - R}, {cx - 13, cy - R - 20}, {cx + 13, cy - R - 20}}, kWhite);
    // vertical guidance of a resolution advisory: keep the symbol out of the red outlines
    auto red = [&](double pitch, int s) { const double y = clampd(cy + (a.pitch - pitch) * k, cy - hh * .8, cy + hh * .8), e = cy + s * hh * .98; v.poly({{cx - 58, y}, {cx + 58, y}, {cx + 150, e}, {cx - 150, e}}, kRed, 6, true); }; if (a.raUp > 0.01) red(a.raUp, 1); if (a.raDn < -.01) red(a.raDn, -1);
    if (a.runway) { const double y = cy + clampd(a.ra, 0, 200) / 200 * (hh * .56) + 14, x = cx + clampd(a.loc, -1.2, 1.2) * 70; v.fill({{x - 34, y}, {x + 34, y}, {x + 62, y + 34}, {x - 62, y + 34}}, rgb(0x0B0F10, .55)); v.poly({{x - 34, y}, {x + 34, y}, {x + 62, y + 34}, {x - 62, y + 34}}, kGreen, 4, true); v.line(x, y + 34, x, cy + hh, kMag, 4); }
    if (a.fpv) { v.push(); v.move(cx, cy); v.rot(-a.roll); const double x = clampd(a.drift, -12, 12) * k, y = clampd((a.pitch - a.fpa) * k, -hh * .8, hh * .8); v.circle(x, y, 12, kWhite, 3.6); v.line(x - 40, y, x - 12, y, kWhite, 3.6); v.line(x + 12, y, x + 40, y, kWhite, 3.6); v.line(x, y - 12, x, y - 28, kWhite, 3.6); v.pop(); }
    // aircraft symbol
    for (int s : {-1, 1}) { const std::vector<Pt> w = {{cx + s * 88.0, cy - 7}, {cx + s * 188.0, cy - 7}, {cx + s * 188.0, cy + 7}, {cx + s * 102.0, cy + 7}, {cx + s * 102.0, cy + 34}, {cx + s * 88.0, cy + 34}}; v.fill(w, kBack); v.poly(w, kWhite, 3.2, true); } v.fillRect(cx - 7, cy - 7, 14, 14, kBack); v.rect(cx - 7, cy - 7, 14, 14, kWhite, 3.2);
    if (a.fd) { const double dy = clampd(-a.fdPitch * k, -hh * .55, hh * .55), dx = clampd(a.fdRoll * 3.6, -115, 115);
        if (a.vbar) { v.push(); v.move(cx, cy + dy); v.rot(clampd(a.fdRoll, -30, 30)); for (int s : {-1, 1}) { v.fill({{0, 0}, {s * 150.0, 44}, {s * 150.0, 58}, {s * 128.0, 62}}, kMag); v.poly({{0, 0}, {s * 150.0, 44}, {s * 150.0, 58}, {s * 128.0, 62}}, kBack, 2, true); } v.pop(); }
        else { if (a.fdRollOn) { v.fillRect(cx + dx - 5.5, cy - 128, 11, 256, kBack); v.fillRect(cx + dx - 3.5, cy - 126, 7, 252, kMag); } if (a.fdPitchOn) { v.fillRect(cx - 128, cy + dy - 5.5, 256, 11, kBack); v.fillRect(cx - 126, cy + dy - 3.5, 252, 7, kMag); } } }
    if (a.fdFail) flag(v, cx + hw - 40, cy - hh + 74, "FD", 22);
    if (a.raText && a.ra < 2500 && a.ra > -20) { const double r = std::max(0.0, a.ra), q = r < 100 ? std::round(r / 2) * 2 : r < 500 ? std::round(r / 10) * 10 : std::round(r / 20) * 20; const std::string s = fmt("%.0f", q); const double w = v.textWidth(s, 31) + 18; v.fillRect(cx - w / 2, cy + hh - 51, w, 45, rgb(0, .55)); v.text(cx, cy + hh - 28, s, 31, a.minsHit ? kAmber : kWhite, C); }
    if (!a.warn.empty()) { const double w = v.textWidth(a.warn, 34) + 22; v.fillRect(cx - w / 2, cy + hh * .52 - 27, w, 54, rgb(0, .5)); v.text(cx, cy + hh * .52, a.warn, 34, kRed, C); }
    v.pop();
}

// ---------------------------------------------------------------- heading
void headingArc(Frame& f, double hdg, double trk, double selHdg, bool trueNorth, bool valid, double cx, double top, double r, double hw, double bottom) {
    Canvas& v = f.v; const double cy = top + r; v.push(); v.clip(cx - hw, top - 30, 2 * hw, bottom - top + 30); if (!valid) { flag(v, cx, top + 70, "HDG", 28); v.pop(); return; }
    v.disc(cx, cy, r, kTape); const int h0 = (int)std::floor(hdg / 5) * 5; for (int d = -70; d <= 75; d += 5) { const int q = (int)wrap360(h0 + d); const double a = wrap180(h0 + d - hdg); const Pt p0 = polar(cx, cy, r, a), p1 = polar(cx, cy, r - (q % 10 ? 13 : 24), a); v.line(p0.x, p0.y, p1.x, p1.y, kWhite, 3.2); if (q % 10 == 0) { const bool big = q % 30 == 0; v.push(); v.move(cx, cy); v.rot(a); v.text(0, -r + (big ? 46 : 41), fmt("%d", q / 10), big ? 26 : 17, kWhite, C); v.pop(); } }
    { const double a = wrap180(trk - hdg); const Pt p0 = polar(cx, cy, r, a), t0 = polar(cx, cy, r - 78, a); v.line(p0.x, p0.y, polar(cx, cy, 40, a).x, polar(cx, cy, 40, a).y, kWhite, 3.2); v.push(); v.move(t0.x, t0.y); v.rot(a); v.line(-13, 0, 13, 0, kWhite, 3.2); v.pop(); }
    { const double a = clampd(wrap180(selHdg - hdg), -44, 44); v.push(); v.move(cx, cy); v.rot(a); const std::vector<Pt> b = {{-24, -r + 1}, {-24, -r - 17}, {-10, -r - 17}, {0, -r - 2}, {10, -r - 17}, {24, -r - 17}, {24, -r + 1}}; v.poly(b, kBack, 8, true); v.poly(b, kMag, 4, true); v.pop(); }
    v.fill({{cx, top + 1}, {cx - 15, top - 25}, {cx + 15, top - 25}}, kBack); v.poly({{cx, top + 1}, {cx - 14, top - 23}, {cx + 14, top - 23}}, kWhite, 3.6, true); v.pop();
    const double s = wrap360(selHdg); v.text(cx - 184, bottom - 28, fmt("%03d", (int)std::lround(s) % 360 ? (int)std::lround(s) % 360 : 360), 27, kMag); v.text(cx - 112, bottom - 25, f.st.type >= 747 && f.p.on("ap/trk-fpa") ? "T" : "H", 20, kMag); v.text(cx + 180, bottom - 28, trueNorth ? "TRU" : "MAG", 23, trueNorth ? kAmber : kGreen, RT);
}

// ---------------------------------------------------------------- mode annunciator
void modes(Frame& f, double x, double y, double w, double h) {
    Canvas& v = f.v; Props& p = f.p; v.fillRect(x, y, w, h, kTape.dim(.72)); const double cw = w / 3; for (int i = 1; i < 3; i++) v.line(x + i * cw, y, x + i * cw, y + h, kWhite, 3);
    struct Mode { const char *k, *t, *armed; }; static const Mode m[3] = {{"ap/ann/thrust", "ap/ann/thrust-t", ""}, {"ap/ann/lat", "ap/ann/lat-t", "ap/ann/lat-armed"}, {"ap/ann/vert", "ap/ann/vert-t", "ap/ann/vert-armed"}};
    for (int i = 0; i < 3; i++) { const std::string s = p.s(m[i].k), a = m[i].armed[0] ? p.s(m[i].armed) : ""; const double c = x + (i + .5) * cw; if (!s.empty()) { double sz = 25; while (v.textWidth(s, sz) > cw - 20) sz -= 1; if (p.gs(m[i].t, 99) < 10) v.rect(x + i * cw + 6, y + 5, cw - 12, h * .54, kGreen, 3); v.text(c, y + 5 + h * .27, s, sz, s == "ARM" && i == 0 ? kWhite : kGreen, C); } if (!a.empty()) { double sz = 18; while (v.textWidth(a, sz) > cw - 14) sz -= .5; v.text(c, y + h * .80, a, sz, kWhite, C); } }
}
void status(Frame& f, double cx, double cy) {
    Canvas& v = f.v; Props& p = f.p; std::string s = p.s("ap/ann/status"); const double land = p.g("ap/ann/land"); if (land > 2.5) s = "LAND 3"; else if (land > 1.5) s = "LAND 2"; else if (land < -1.5) s = "NO AUTOLAND"; if (s.empty()) return;
    const bool amber = s == "1 CH" || s == "SINGLE CH" || s == "NO AUTOLAND"; const double w = v.textWidth(s, 31) + 22; if (p.g("ap/ann/status-t", 99) < 10) v.rect(cx - w / 2, cy - 25, w, 50, amber ? kAmber : kGreen, 3); v.text(cx, cy, s, 31, amber ? kAmber : kGreen, C);
}

// ---------------------------------------------------------------- approach scales
void locScale(Frame& f, double cx, double y, double dev, bool dots, bool valid, bool wide) {
    Canvas& v = f.v; const double d = 56; const bool warn = dots && valid && f.p.g("pos/ra-ft", 9999) < 1500 && f.p.g("pos/ra-ft", 9999) > 15 && std::fabs(dev) > .5 && !ground(f.p); const Col c = warn ? kAmber : kWhite; if (dots && !(warn && !f.flash())) { if (wide) { for (int s : {-1, 1}) v.rect(cx + s * d * 1.6 - 9, y - 9, 18, 18, c, 3); } else for (int i : {-2, -1, 1, 2}) v.circle(cx + i * d, y, 6.5, c, 3.2); } v.line(cx, y - 17, cx, y + 17, c, 3.6);
    if (!valid) return; const double q = wide ? dev * 2 * 4 : dev * 2, x = cx + clampd(q, wide ? -2.25 : -2.25, 2.25) * d * (wide ? .8 : 1); const std::vector<Pt> r = {{x - 20, y}, {x, y - 12}, {x + 20, y}, {x, y + 12}}; std::fabs(dev) > 1.1 ? v.poly(r, kMag, 3.6, true) : v.fill(r, kMag);
}
void gsScale(Frame& f, double x, double cy, double dev, bool dots, bool valid) {
    Canvas& v = f.v; const double d = 56, ra = f.p.g("pos/ra-ft", 9999); const bool warn = dots && valid && ra < 1500 && ra > 100 && std::fabs(dev) > .5 && !ground(f.p); const Col c = warn ? kAmber : kWhite; if (dots && !(warn && !f.flash())) for (int i : {-2, -1, 1, 2}) v.circle(x, cy + i * d, 6.5, c, 3.2); v.line(x - 15, cy, x + 15, cy, c, 3.6);
    if (!valid) return; const double y = cy - clampd(dev * 2, -2.25, 2.25) * d; const std::vector<Pt> r = {{x - 12, y}, {x, y - 20}, {x + 12, y}, {x, y + 20}}; std::fabs(dev) > 1.1 ? v.poly(r, kMag, 3.6, true) : v.fill(r, kMag);
}

// ---------------------------------------------------------------- bugs and bands from the flight model
SpeedTape speeds(Props& p, int side) {
    SpeedTape s; const Source q = source(p, side); const bool gnd = ground(p); s.valid = q.air; s.ias = std::max(45.0, p.g("vel/ias-kt") + staticError(p, q.adc).ias); s.trend = p.g("vel/accel-kt-per-s") * 10; const double m = p.g("vel/mach"); s.mach = m > .4 ? m : 0;
    s.selOn = p.on("ap/b/spd-window", 1) || p.g("ap/speed-target-kt") > 40; s.sel = p.g("ap/speed-target-kt") > 40 ? p.g("ap/speed-target-kt") : p.g("ap/target-spd-kt"); if (isMach(p) && p.on("ap/b/spd-window", 1)) s.mcp = p.g("ap/target-mach"); else if (isMach(p) && p.g("vel/mach") > .3 && p.g("vel/ias-kt") > 60) s.mcp = s.sel / p.g("vel/ias-kt") * p.g("vel/mach");
    s.max = p.g("spd/vmax"); if (!gnd) { s.manMin = p.g("spd/vls"); s.shaker = p.g("spd/shaker"); s.manMax = p.g("spd/man-max"); }
    auto fmc = [&](const char* n, const char* f) { return p.has(n) ? p.g(n) : p.g(f); }; const double v1 = fmc("b/spd/v1", "spd/v1"), vr = fmc("b/spd/vr", "spd/vr"), v2 = fmc("b/spd/v2", "spd/v2"), ref = fmc("b/spd/vref", ""), bug = p.g("b/spd/bug"); const int fl = (int)std::lround(p.g("surf/flap-detent", p.g("controls/flaps"))); const double alt = p.g("pos/alt-ind-ft"), climb = p.g("b/fmc/phase");
    // the names of the flap positions; positions with the same speed as the one before get no mark of their own
    std::vector<std::string> nm; { std::string t; for (char c : p.s("cfg/flap-names") + "|") if (c == '|') { nm.push_back(t); t.clear(); } else t += c; } const int land = (int)p.g("spd/ldg-detent", 7); static const char* const man[12] = {"spd/man-0", "spd/man-1", "spd/man-2", "spd/man-3", "spd/man-4", "spd/man-5", "spd/man-6", "spd/man-7", "spd/man-8", "spd/man-9", "spd/man-10", "spd/man-11"};
    if (!gnd && alt < 20000) { double last = 0; for (int i = 0; i < std::min(12, std::min((int)nm.size(), land)); i++) { const double k = p.g(man[i]); if (k < 60 || std::fabs(k - last) < 1 || nm[(size_t)i].empty()) continue; last = k; if (fl > i + 2 && climb < 2.5) continue; s.bugs.push_back({k, nm[(size_t)i], kGreen, 0}); } }
    const bool to = v1 > 40 && climb < 1.5 && (gnd || (p.g("pos/ra-ft", 9999) < 3000 && fl > 0)) && ref <= 0; if (to) { if (gnd) { s.bugs.push_back({v1, "V1", kGreen, 0}); s.bugs.push_back({vr, vr - v1 < 4 ? "R" : "VR", kGreen, 0}); if (v1 > s.ias + 57) s.foot = "V1 " + fmt("%.0f", v1), s.footCol = kWhite; } s.bugs.push_back({v2 + 15, "", kWhite, 1}); }
    if (ref > 0) { s.bugs.push_back({ref, "REF", kGreen, 0}); s.bugs.push_back({ref + 15, "", kWhite, 1}); if (ref < s.ias - 57) s.foot = "REF " + fmt("%.0f", ref), s.footCol = kGreen; } if (bug > 40) s.bugs.push_back({bug, "", kWhite, 1});
    s.noV = gnd && v1 < 40 && ref <= 0; return s;
}
AltTape altitudes(Props& p, int side) {
    AltTape a; a.alt = altitude(p, side); a.valid = source(p, side).air; a.sel = p.g("ap/target-alt-ft"); a.mins = minimums(p, side, a.minsBaro); a.minsHit = minsReached(p, side); a.metres = p.on(efis(p, side) ? "b/efis/r/mtrs" : "b/efis/l/mtrs"); const double d = std::fabs(a.alt - a.sel); const bool g = ground(p) || p.g("ap/ann/land") > 5 || p.s("ap/ann/vert") == "G/S" || p.s("ap/ann/vert") == "FLARE";
    a.alertAmber = p.on("warn/alt-alert") && d > 300; a.alert = !g && d > 200 && d < 900 && !a.alertAmber; if (!ground(p) || true) { const double e = p.g("b/fmc/ldg-elev-ft", p.g("sys/press/ldg-elev-ft", -9999)); const double dist = p.g("nav/dist-to-dest-nm"); if (!ground(p) && dist > 0 && dist < 200) a.landing = e; } return a;
}
Attitude attitudeOf(Frame& f, int side) {
    Props& p = f.p; Attitude a; const Source q = source(p, side); const bool gnd = ground(p); const double ias = p.g("vel/ias-kt"); a.valid = q.att; a.pitch = p.g("att/pitch-deg"); a.roll = p.g("att/roll-deg"); a.slip = p.g("acc/ny") / .06; a.ra = p.g("pos/ra-ft", 9999);
    a.fd = p.on(side ? "ap/fd2" : "ap/fd1", p.g("ap/fd")) && p.on("ap/fd-valid", 1); a.fdPitch = p.g("ap/fd-pitch-deg"); a.fdRoll = p.g("ap/fd-roll-deg"); a.fdRollOn = !p.s("ap/ann/lat").empty(); a.fdPitchOn = !p.s("ap/ann/vert").empty(); a.vbar = p.on("cfg/fd-vbar"); if (!a.fdRollOn && !a.fdPitchOn) a.fd = false; if (a.vbar && !(a.fdRollOn && a.fdPitchOn)) a.fdRoll = a.fdRollOn ? a.fdRoll : 0;
    const double lim = p.g("fbw/shaker-alpha-deg"), al = p.g("air/alpha-deg"); if (!gnd && lim > 1 && ias > 60 && (p.g("surf/flap-detent") > .5 || lim - al < 5)) a.pli = std::max(-4.0, lim - al);
    a.fpv = p.on(efis(p, side) ? "b/efis/r/fpv" : "b/efis/l/fpv") && q.nav; a.fpa = p.g("att/fpa-deg"); a.drift = wrap180(p.g("att/track-true-deg") - p.g("att/hdg-true-deg")); if (p.g("vel/gs-kt") < 25) a.fpv = false;
    a.runway = p.on("nav/ils/tuned") && p.on("nav/ils/loc-valid") && a.ra < 2500 && !gnd; a.loc = p.g("nav/ils/loc-dev"); a.minsHit = minsReached(p, side) || p.g(efis(p, side) ? "b/efis/r/mins-seen" : "b/efis/l/mins-seen") > .5;
    if (p.on("tcas/ra")) { const double tas = std::max(120.0, p.g("vel/tas-kt")) * 101.27, lo = p.g("tcas/ra-vs-lo", -99999), hi = p.g("tcas/ra-vs-hi", 99999); auto pit = [&](double vs) { return std::asin(clampd(vs / tas, -.5, .5)) / kD2R + al; }; if (lo > -9000) a.raUp = std::max(.02, pit(lo) + 0.0); if (hi < 9000) a.raDn = std::min(-.02, pit(hi) - 0.0); }
    if (p.on("warn/pull-up")) a.warn = "PULL UP"; else if (p.on("warn/windshear") || p.on("warn/ws-ahead")) a.warn = "WINDSHEAR"; else if (p.on("warn/terrain")) a.warn = "TERRAIN"; if (!a.warn.empty() && !f.flash(1, .7)) a.warn.clear(); return a;
}

// ---------------------------------------------------------------- the picture of the 737NG
void pfdNg(Frame& f, int side) { pfd(f, side); }
void pfd(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const bool wideBody = f.st.type >= 747, tru = wideBody && p.on("controls/true-mag"); const double dm = p.g("att/hdg-mag-deg") - p.g("att/hdg-true-deg"); const Source q = source(p, side); const int e = efis(p, side); const bool e8 = f.st.type == 787; const double CX = 470, CY = e8 ? 393 : 460, HW = 234, HH = e8 ? 226 : 262, K = e8 ? 10.6 : 11.7, TY = e8 ? 112 : 128, TH = e8 ? 562 : 664, dy = e8 ? -13 : 0;      // 787: the attitude is a little lower in height, below it a small map takes the place of the compass
    modes(f, 236, 26 + dy, 468, 84); status(f, CX, e8 ? 134 : 158); const Attitude a = attitudeOf(f, side); attitude(f, a, CX, CY, HW, HH, K);
    // selected flight path angle, while the window shows one and the flight path vector is on
    if (wideBody && a.fpv && p.on("ap/trk-fpa") && p.on("ap/b/vs-window")) { const double y = CY + clampd((a.pitch - p.g("ap/target-fpa-deg")) * K, -HH * .8, HH * .8); v.dash(CX - 190, y, CX - 60, y, kMag, 4, 16, 9); v.dash(CX + 60, y, CX + 190, y, kMag, 4, 16, 9); }
    SpeedTape st = speeds(p, side); if (wideBody) { st.least = 30; st.ias = std::max(st.least, p.g("vel/ias-kt")); } st.low = wideBody && !ground(p) && st.shaker > 0 && st.ias < st.manMin - .3 * (st.manMin - st.shaker) && st.valid; speedTape(f, st, 30, TY, 118, TH); altTape(f, altitudes(p, side), 756, TY, 118, TH);
    { const bool ra = p.on("tcas/ra"); vsScale(f, p.g("vel/vs-fpm"), p.g("ap/target-vs-fpm"), p.on("ap/b/vs-window") && !(wideBody && p.on("ap/trk-fpa")), ra && p.g("tcas/ra-vs-lo", -99999) > -9000 ? p.g("tcas/ra-vs-lo") : -1e5, ra && p.g("tcas/ra-vs-hi", 99999) < 9000 ? p.g("tcas/ra-vs-hi") : 1e5, q.nav || q.att, 920, CY); }
    if (!e8) headingArc(f, tru ? p.g("att/hdg-true-deg") : p.g("att/hdg-mag-deg"), tru ? p.g("att/track-true-deg") : p.g("att/track-mag-deg"), wrap360(p.g("ap/target-hdg-deg") - (tru ? dm : 0)), tru, q.hdg, CX, 806, 340, 262, 1012);
    // ILS: reference block, scales, markers
    if (p.on("nav/ils/tuned")) { const bool lv = p.on("nav/ils/loc-valid"), gv = p.on("nav/ils/gs-valid"); const std::string rw = p.s("nav/ils/runway"); const bool rnv = p.on("nav/ils/rnav"); v.text(240, 126 + dy * 1.2, (lv || rnv ? p.s("nav/ils/ident") : fmt("%.2f", ilsFreq(p))) + fmt("/%03.0f", p.g("nav/ils/course-deg") < .5 ? 360 : p.g("nav/ils/course-deg")) + "\u00B0", 18, kWhite); if (const double d = p.g("nav/ils/dist-nm"); (lv || rnv) && d > 0 && d < 80) v.text(240, 151 + dy * 1.4, "DME " + fmt("%.1f", d), 18, kWhite); v.text(240, 175 + dy * 1.6, p.on("nav/ils/rnav") ? "GLS" : wideBody ? "ILS" : e ? "ILS 2" : "ILS 1", 15, kWhite);
        const bool wide = lv && std::fabs(p.g("nav/ils/loc-dev")) < .3 && (p.s("ap/ann/lat") == "VOR/LOC" || p.s("ap/ann/lat") == "LOC") && p.g("pos/ra-ft", 9999) < 2500; locScale(f, CX, e8 ? 643 : 744, p.g("nav/ils/loc-dev"), true, lv, wide); gsScale(f, 727, CY, p.g("nav/ils/gs-dev"), true, gv && lv); }
    // marker beacons
    { const char* m = p.on("nav/marker/inner") ? "IM" : p.on("nav/marker/middle") ? "MM" : p.on("nav/marker/outer") || p.on("b/lt/marker-o") ? "OM" : nullptr; if (m) { const Col c = m[0] == 'O' ? kCyan : m[0] == 'M' ? kAmber : kWhite; v.circle(676, 164 + 2 * dy, 24, c, 3.4); if (f.flash(.8)) v.text(676, 164 + 2 * dy, m, 20, c, C); } }
    // minimums, altimeter setting
    bool baro; if (const double m = minimums(p, side, baro); m > 0) { const Col c = minsReached(p, side) ? kAmber : kGreen; if (!(c.b < .2 && !f.flash())) { if (e8) v.text(764, 756, baro ? "BARO" : "RADIO", 16, c), v.text(874, 783, fmt("%.0f", m), 24, c, RT); else v.text(742, 812, baro ? "BARO" : "RADIO", 16, c, RT), v.text(742, 840, fmt("%.0f", m), 23, c, RT); } }
    { const bool in = p.on("controls/baro-inhg"), std = stdBaro(p, side); const double b = p.g("controls/baro-hpa") > 800 ? p.g("controls/baro-hpa") : p.g("air/qnh-hpa", 1013); const double by = e8 ? 708 : 826; const std::string s = in ? fmt("%.2f", b * .02953) : fmt("%.0f", b), u = in ? "IN" : "HPA";
      if (std) { v.text(826, by, "STD", 30, kGreen, C); if (std::fabs(b - 1013.25) > .8) v.text(826, by + 34, s + " " + u, 17, kWhite, C); } else { const double w = v.textWidth(s, 28); v.text(822 - 22 - w / 2 + 8, by, s, 28, kGreen); v.text(822 - 22 + w / 2 + 16, by + 3, u, 18, kGreen); } if (const double ta = p.g("fms/trans-alt-ft", 0); !std && ta > 0 && p.g("pos/alt-ind-ft") > ta + 300 && p.g("vel/vs-fpm") > 300) v.rect(752, by - 24, 150, 48, kAmber, 3); }
    if (p.g("vel/mach") <= .4 && q.nav && !e8) v.text(89, 826, fmt("GS %.0f", p.g("vel/gs-kt")), 22, kWhite, C);
}
} // namespace av::boeing
