// Small liquid crystal windows of the A330/A340 flight deck: flight control unit, pressure setting, radio management panels, clock, rudder trim, battery volts, transponder.
#include "A330.h"
namespace av::a330 {
namespace {
const Col kLcd = rgb(0xF4EBD2), kLab = rgb(0xD9D2BE), kGrn = rgb(0xB9F2C4);
// one character of a seven segment (letters: a few) window; x, y = top left, h = height; slightly slanted like the real ones
void seg(Canvas& v, double x, double y, double h, char c, Col k) {
    static const std::map<char, int> S = {{'0', 0x3F}, {'1', 0x06}, {'2', 0x5B}, {'3', 0x4F}, {'4', 0x66}, {'5', 0x6D}, {'6', 0x7D}, {'7', 0x07}, {'8', 0x7F}, {'9', 0x6F}, {'-', 0x40}, {'S', 0x6D}, {'t', 0x78}, {'d', 0x5E}, {'L', 0x38}, {'r', 0x50}, {'A', 0x77}, {'C', 0x39}, {'E', 0x79}, {'F', 0x71}, {'n', 0x54}, {'U', 0x3E}, {'P', 0x73}, {'o', 0x5C}, {'u', 0x1C}, {'H', 0x76}, {'b', 0x7C}, {'O', 0x3F}, {'I', 0x06}, {'c', 0x58}};
    const auto it = S.find(c); if (it == S.end()) return; const int b = it->second; const double w = h * .53, t = h * .118, g = h * .018, m = h / 2, sl = .08; auto P = [&](double a, double q) { return Pt{x + a + (h - q) * sl, y + q}; };
    auto H = [&](double yy) { v.fill({P(g + t * .5, yy), P(g + t, yy - t / 2), P(w - g - t, yy - t / 2), P(w - g - t * .5, yy), P(w - g - t, yy + t / 2), P(g + t, yy + t / 2)}, k); }; auto V = [&](double xx, double y0, double y1) { v.fill({P(xx, y0 + g + t * .2), P(xx + t / 2, y0 + g + t * .7), P(xx + t / 2, y1 - g - t * .7), P(xx, y1 - g - t * .2), P(xx - t / 2, y1 - g - t * .7), P(xx - t / 2, y0 + g + t * .7)}, k); };
    if (b & 1) H(t / 2); if (b & 2) V(w - t / 2, t / 2, m); if (b & 4) V(w - t / 2, m, h - t / 2); if (b & 8) H(h - t / 2); if (b & 16) V(t / 2, m, h - t / 2); if (b & 32) V(t / 2, t / 2, m); if (b & 64) H(m);
}
double segs(Canvas& v, double x, double y, double h, const std::string& s, Col k = kLcd) { for (char c : s) { if (c == '.') { v.disc(x - h * .07, y + h - h * .055, h * .062, k); continue; } if (c == ':') { v.disc(x + h * .04, y + h * .32, h * .05, k); v.disc(x + h * .02, y + h * .68, h * .05, k); x += h * .2; continue; } if (c == '+') { const double a = x + h * .3, b = y + h / 2; v.line(a - h * .19, b, a + h * .19, b, k, h * .1); v.line(a, b - h * .19, a, b + h * .19, k, h * .1); } else seg(v, x, y, h, c, k); x += h * .72; } return x; }
double wide(const std::string& s, double h) { double w = 0; for (char c : s) w += c == '.' ? 0 : c == ':' ? h * .2 : h * .72; return w - h * .19; }
void lab(Canvas& v, double x, double y, const char* s, bool on, double z = 13.5, Align a = L) { if (on) v.text(x, y, s, z, kLab, a, Font::Panel); }
bool lamp(Frame& f) { return f.p.on("cockpit/lamp-test"); }
} // namespace
// speed, heading and the word between them: 512 x 160
void fcuLeft(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const bool all = lamp(f), m = p.on("ap/spd-managed", 1), mach = p.on("ap/spd-is-mach"), trk = p.on("ap/trk-fpa"), hm = p.on("ap/hdg-managed"); const double y = 54, h = 74;
    lab(v, 18, 22, "SPD", all || !mach); lab(v, 76, 22, "MACH", all || mach); lab(v, 216, 22, "HDG", all || !trk); lab(v, 268, 22, "TRK", all || trk); lab(v, 320, 22, "LAT", true); if (p.on("controls/true-mag")) lab(v, 368, 22, "TRUE", true, 11);
    if (all) { segs(v, 20, y, h, "888"); segs(v, 218, y, h, "888"); v.disc(190, y + h / 2, 10, kLcd); v.disc(386, y + h / 2, 10, kLcd); } else {
        if (m) v.disc(190, y + h / 2, 10, kLcd); if (m && !p.on("ap/spd-preset")) segs(v, 20, y, h, "---"); else segs(v, 20, y, h, mach ? fmt("0.%02.0f", p.g("ap/target-mach") * 100) : fmt("%03.0f", p.g("ap/target-spd-kt")));
        if (hm) v.disc(386, y + h / 2, 10, kLcd); if (hm && !p.on("ap/hdg-preset-on")) segs(v, 218, y, h, "---"); else segs(v, 218, y, h, fmt("%03.0f", wrap360(std::round(p.g("ap/target-hdg-deg"))))); }
    lab(v, 426, 60, "HDG", all || !trk, 14); lab(v, 470, 60, "V/S", all || !trk, 14); lab(v, 426, 96, "TRK", all || trk, 14); lab(v, 470, 96, "FPA", all || trk, 14);
}
// altitude and vertical speed or flight path angle: 512 x 160
void fcuRight(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const bool all = lamp(f), trk = p.on("ap/trk-fpa"); const double y = 54, h = 74; lab(v, 18, 22, "ALT", true); lab(v, 342, 22, "V/S", all || !trk); lab(v, 398, 22, "FPA", all || trk);
    v.line(176, 22, 196, 22, kLab, 2); v.line(176, 22, 176, 34, kLab, 2); v.text(236, 22, "LVL/CH", 12.5, kLab, C, Font::Panel); v.line(276, 22, 296, 22, kLab, 2); v.line(296, 22, 296, 34, kLab, 2);
    if (all) { segs(v, 16, y, h, "88888"); v.disc(284, y + h / 2, 10, kLcd); segs(v, 316, y + h * .15, h * .7, "+8888"); return; }
    segs(v, 16, y, h, fmt("%05.0f", std::max(0.0, p.g("ap/target-alt-ft")))); if (p.on("ap/alt-managed")) v.disc(292, y + h / 2, 10, kLcd); const double x = 316, hh = h * .7, yy = y + (h - hh) / 2;
    const std::string ve = p.s("ap/fma/vert"); const bool act = p.has("ap/vs-active") ? p.on("ap/vs-active") : ve.rfind("V/S", 0) == 0 || ve.rfind("FPA", 0) == 0; if (!act && !p.on("ap/vs-preset")) { segs(v, x, yy, hh, "-----"); return; }
    if (trk) segs(v, x, yy, hh, fmt("%+.1f", p.g("ap/target-fpa-deg"))); else { const double q = p.g("ap/target-vs-fpm"); const double e = segs(v, x, yy, hh, fmt("%c%02.0f", q < 0 ? '-' : '+', std::floor(std::fabs(q) / 100 + .5))); segs(v, e, yy + hh * .42, hh * .58, "00"); }      // the two small zeros
}
void baroWindow(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; if (lamp(f)) { segs(v, 22, 40, 70, "8.8.8.8."); return; } if (std_(f, side)) { segs(v, 46, 38, 72, "Std"); return; } v.text(128, 16, "QNH", 14, kLab, C, Font::Panel); const double q = qnh(f); segs(v, 24, 40, 70, p.on("controls/baro-inhg") ? fmt("%.2f", q * .02953) : fmt("%04.0f", q));
}
// two windows: what is in use and what the transfer key brings
void rmpWindow(Frame& f, int n) {
    Canvas& v = f.v; Props& p = f.p; if (lamp(f)) { segs(v, 26, 62, 84, "888.888"); segs(v, 410, 62, 84, "888.888"); return; } const std::string P = "com/rmp" + std::to_string(n) + "/"; const int row = (int)p.gs(P + "row"), page = (int)p.gs(P + "page"); const std::string q = P + "r" + std::to_string(clampd(row, 0, 2) > 1 ? 2 : row < 0 ? 0 : row) + "/", typed = p.s(P + "typed"), a = p.s(q + "act"), b = !typed.empty() ? typed : page == 1 && p.on(n == 1 ? "controls/rmp1-am" : "controls/rmp2-am") ? std::string("AM") : p.s(q + "sby");
    auto win = [&](double x, const std::string& s) { bool num = !s.empty(); for (char c : s) num &= (c >= '0' && c <= '9') || c == '.' || c == '-'; if (num) { const double h = 84; segs(v, x + (336 - wide(s, h)) / 2, 62, h, s); } else { std::string t = s.substr(0, 10); v.text(x + 168, 106, t, t.size() > 7 ? 30 : 42, kLcd, C, Font::Panel); } };
    win(24, a.empty() ? "------" : a); if (page == 5 && row == 0 && typed.empty() && p.g("nav/vor1/crs") > 0) win(408, "C" + fmt("-%03.0f", p.g("nav/vor1/crs"))); else win(408, b);
}
void clockFace(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const bool all = lamp(f); auto name = [&](double y, const char* s) { v.text(256, y, s, 19, kLab, C, Font::Panel); }; const double u = p.g("sim/time-utc-s");
    name(34, "CHR"); { const double c = p.g("nd/chrono-l"); const bool on = p.g("nd/chrono-l-st") > .5; const std::string s = all ? "88:88" : on ? fmt("%02d:%02d", (int)(c / 60) % 100, (int)c % 60) : ""; if (!s.empty()) segs(v, 256 - wide(s, 78) / 2, 56, 78, s); } v.line(40, 158, 472, 158, kLab.dim(.35), 2);
    const bool date = p.on("clock/date") && p.g("sim/date-day") > 0; name(188, date ? "DATE" : "UTC"); { const std::string s = all ? "88:88" : date ? fmt("%02.0f.%02.0f", p.g("sim/date-day"), p.g("sim/date-month")) : fmt("%02d:%02d", (int)(u / 3600) % 24, (int)(u / 60) % 60); const double w = wide(s, 104) + 14 + wide("88", 58), x = 256 - w / 2; segs(v, x, 212, 104, s); segs(v, x + wide(s, 104) + 26, 212 + 46, 58, all ? "88" : fmt("%02d", date ? (int)p.g("sim/date-year") % 100 : (int)u % 60)); } v.line(40, 346, 472, 346, kLab.dim(.35), 2);
    name(376, "ET"); { const double e = p.g("clock/et-s"); const std::string s = all ? "88:88" : fmt("%02d:%02d", (int)(e / 3600) % 100, (int)(e / 60) % 60); segs(v, 256 - wide(s, 78) / 2, 398, 78, s); }
}
void rudTrim(Frame& f) { const double t = f.p.g("controls/rudder-trim-deg"); const std::string s = lamp(f) ? "88.8" : fmt("%.1f", std::fabs(t)); if (lamp(f) || std::fabs(t) >= .05) f.v.text(48, 64, t < 0 ? "L" : "R", 44, kLcd, C, Font::Panel); segs(f.v, 232 - wide(s, 76), 26, 76, s); }
void batVolts(Frame& f) {
    static const char* K[3] = {"sys/elec/bat-1-v", "sys/elec/bat-2-v", "sys/elec/bat-e1-v"}; Canvas& v = f.v; for (int i = 0; i < 3; i++) { const std::string s = lamp(f) ? "88.8" : fmt("%.1f", f.p.g(K[i], 28)); const double h = 62, x = 86 + 170 * i; segs(v, x - 14 - wide(s, h) / 2, 34, h, s, kGrn); v.text(x + wide(s, h) / 2 - 4, 82, "V", 17, kGrn, L, Font::Panel); if (i) v.line(170 * i + 1, 18, 170 * i + 1, 110, kGrn.dim(.3), 2); }
}
void xpdr(Frame& f) { const Props& p = f.p; (void)p; const std::string s = lamp(f) ? "8888" : fmt("%04.0f", f.p.g("com/squawk", 2000)); segs(f.v, 200 - wide(s, 84) / 2, 26, 84, s, kGrn); if (f.p.g("com/ident-t") > 0) f.v.text(16, 24, "ID", 15, kGrn, L, Font::Panel); if (f.p.on("com/xpdr-stby")) f.v.text(16, 104, "SB", 15, kGrn, L, Font::Panel); }
// standby instrument: its own LS key, and RST that sets the attitude up again (10 s without a horizon)
void isis330(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; double pitch = p.g("att/pitch-deg"), roll = p.g("att/roll-deg"), ias = std::max(30.0, p.g("vel/ias-kt")), alt = p.g("pos/alt-ind-ft"); const double cx = 226, cy = 232, k = 5.4; v.fillRect(0, 0, 480, 480, kBack);
    if (const double rs = p.g("isis/att-reset-s"); rs > 0) { v.text(cx, cy - 12, "ATT", 30, kAmber, C); v.text(cx, cy + 24, fmt("%.0fS", std::ceil(rs)), 24, kAmber, C); } else {
    v.push(); v.clip(86, 62, 280, 356); v.move(cx, cy); v.rot(-roll); double hy = clampd(pitch * k, -150, 150); v.fillRect(-400, -400, 800, 400 + hy, rgb(0x2A78E6)); v.fillRect(-400, hy, 800, 800, rgb(0x8A4A1C)); v.line(-400, hy, 400, hy, kWhite, 2.6);
    for (int d = -36; d <= 36; d++) { double q = d * 2.5; if (!d || std::fabs(q - pitch) > 24) continue; double y = (pitch - q) * k, w = d % 4 == 0 ? 40 : d % 2 == 0 ? 22 : 11; v.line(-w, y, w, y, kWhite, 2.2); if (d % 4 == 0) { v.text(-58, y, fmt("%.0f", std::fabs(q)), 13, kWhite, C); v.text(58, y, fmt("%.0f", std::fabs(q)), 13, kWhite, C); } }
    v.push(); v.fill({{0, -146}, {-10, -130}, {10, -130}}, kYellow); double sl = clampd(-p.g("air/beta-deg") * 3, -24, 24); v.poly({{-13 + sl, -126}, {13 + sl, -126}, {17 + sl, -118}, {-17 + sl, -118}}, kYellow, 2.4, true); v.pop(); v.pop();
    for (int s : {-1, 1}) for (int d : {10, 20, 30, 45, 60}) { v.push(); v.move(cx, cy); v.rot(s * d); v.line(0, -148, 0, d % 30 == 0 ? -164 : -157, kWhite, 2.4); v.pop(); } v.arc(cx, cy, 148, -60, 60, kWhite, 2.2); v.fill({{cx, cy - 148}, {cx - 8, cy - 163}, {cx + 8, cy - 163}}, kYellow);
    for (int s : {-1, 1}) { std::vector<Pt> q = {{cx + s * 84, cy - 5}, {cx + s * 36, cy - 5}, {cx + s * 36, cy + 16}, {cx + s * 46, cy + 16}, {cx + s * 46, cy + 5}, {cx + s * 84, cy + 5}}; v.fill(q, rgb(0)); v.poly(q, kYellow, 2.4, true); } v.fillRect(cx - 5, cy - 5, 10, 10, rgb(0)); v.rect(cx - 5, cy - 5, 10, 10, kYellow, 2.4);
    }
    // speed
    v.fillRect(0, 62, 86, 356, rgb(0x59636C)); v.push(); v.clip(0, 62, 100, 356); for (int s = std::max(30, (int)((ias - 60) / 10) * 10); s < ias + 60; s += 10) { double y = cy - (s - ias) * 3.6; if (s >= 30) { v.line(72, y, 86, y, kWhite, 2.4); if (s % 20 == 0) v.text(64, y, fmt("%d", s), 16, kWhite, RT); } } v.pop(); v.fill({{84, cy}, {100, cy - 9}, {100, cy + 9}}, kYellow); v.line(66, cy, 90, cy, kYellow, 3);
    // altitude
    v.fillRect(366, 62, 114, 356, rgb(0x59636C)); v.push(); v.clip(366, 62, 114, 356); for (int a = (int)std::floor((alt - 800) / 100) * 100; a < alt + 800; a += 100) { double y = cy - (a - alt) * .26; v.line(366, y, a % 500 ? 374 : 380, y, kWhite, 2.4); if (a % 500 == 0) v.text(386, y, fmt("%03d", std::abs(a) / 100), 16, kWhite); } v.pop(); v.fillRect(368, cy - 24, 112, 48, kBack); v.poly({{480, cy - 24}, {376, cy - 24}, {376, cy + 24}, {480, cy + 24}}, kYellow, 2.6); double aa = std::fabs(alt); int h = (int)(aa / 100), t = (int)std::fmod(aa, 100) / 20 * 20; v.text(438, cy, fmt("%d", h), 20, kGreen, RT); v.text(442, cy, fmt("%02d", t), 16, kGreen); if (alt < -20) v.text(380, cy, "-", 18, kGreen);
    v.line(86, 62, 86, 418, kBack, 3); double m = p.g("vel/mach"); if (m > .4) v.text(44, 446, fmt(".%02.0f", m * 100), 18, kGreen, C); bool st = std_(f, 0); if (st) v.text(cx, 446, "STD", 18, kCyan, C); else { v.text(cx + 14, 446, fmt("%.0f", qnh(f)), 18, kCyan, RT); v.text(cx + 22, 447, "HPA", 13, kCyan); } v.text(422, 446, fmt("%.0f", std::round(p.g("pos/alt-ind-ft") * .3048 / 10) * 10), 15, kGreen, C); v.text(462, 447, "M", 12, kCyan, C);
    if (p.on("controls/isis-ls")) { for (int i : {-2, -1, 1, 2}) { v.circle(cx + i * 38, 404, 4, kWhite, 2.2); v.circle(350, cy + i * 38, 4, kWhite, 2.2); } v.line(cx, 394, cx, 414, kYellow, 4); v.line(340, cy, 360, cy, kYellow, 4); double lx = cx + clampd(p.g("nav/ils/loc-dev"), -1, 1) * 76, gy = cy - clampd(p.g("nav/ils/gs-dev"), -1, 1) * 76; if (p.on("nav/ils/loc-valid")) v.poly({{lx - 10, 404}, {lx, 397}, {lx + 10, 404}, {lx, 411}}, kMag, 2.6, true); if (p.on("nav/ils/gs-valid")) v.poly({{343, gy}, {350, gy - 10}, {357, gy}, {350, gy + 10}}, kMag, 2.6, true); }
}
} // namespace av::a330
