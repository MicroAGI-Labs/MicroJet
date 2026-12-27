// The small windows of the 737NG: standby instrument, mode control panel, clocks, radios, transponder, pressurisation, electrical meters, inertial display unit.
#include "Boeing.h"
namespace av::boeing {
namespace {
const Col kLcdOn = rgb(0xF6EDD8), kLabel = rgb(0xB9BCC0);
// one character, x = left, y = top, h = height; slightly slanted. Letters as far as seven segments (and two half strokes for N, W) allow
void glyph(Canvas& v, double x, double y, double h, char c, Col k) {
    static const std::map<char, int> S = {{'0', 0x3F}, {'1', 0x06}, {'2', 0x5B}, {'3', 0x4F}, {'4', 0x66}, {'5', 0x6D}, {'6', 0x7D}, {'7', 0x07}, {'8', 0x7F}, {'9', 0x6F}, {'-', 0x40}, {'S', 0x6D}, {'t', 0x78}, {'d', 0x5E}, {'L', 0x38}, {'r', 0x50}, {'A', 0x77}, {'C', 0x39}, {'E', 0x79}, {'F', 0x71}, {'n', 0x54}, {'U', 0x3E}, {'P', 0x73}, {'o', 0x5C}, {'u', 0x1C}, {'H', 0x76}, {'b', 0x7C}, {'O', 0x3F}, {'I', 0x06}, {'c', 0x58}, {'N', 0x36}, {'W', 0x36}};
    const auto it = S.find(c); if (it == S.end()) return; const int b = it->second; const double w = h * .54, t = h * .118, g = h * .018, m = h / 2, sl = .07; auto P = [&](double a, double q) { return Pt{x + a + (h - q) * sl, y + q}; };
    auto H = [&](double yy) { v.fill({P(g + t * .5, yy), P(g + t, yy - t / 2), P(w - g - t, yy - t / 2), P(w - g - t * .5, yy), P(w - g - t, yy + t / 2), P(g + t, yy + t / 2)}, k); }; auto V = [&](double xx, double y0, double y1) { v.fill({P(xx, y0 + g + t * .2), P(xx + t / 2, y0 + g + t * .7), P(xx + t / 2, y1 - g - t * .7), P(xx, y1 - g - t * .2), P(xx - t / 2, y1 - g - t * .7), P(xx - t / 2, y0 + g + t * .7)}, k); };
    if (b & 1) H(t / 2); if (b & 2) V(w - t / 2, t / 2, m); if (b & 4) V(w - t / 2, m, h - t / 2); if (b & 8) H(h - t / 2); if (b & 16) V(t / 2, m, h - t / 2); if (b & 32) V(t / 2, t / 2, m); if (b & 64) H(m);
    if (c == 'N') { const Pt a = P(t * 1.1, t), e = P(w - t * 1.1, h - t); v.line(a.x, a.y, e.x, e.y, k, t * .9); } if (c == 'W') { const Pt a = P(t, h - t * .8), m1 = P(w / 2, m + t), e = P(w - t, h - t * .8); v.poly({a, m1, e}, k, t * .9); }
}
double width(const std::string& s, double h, double pitch) { double w = 0; for (char c : s) w += c == '.' ? 0 : c == ':' ? h * .24 : h * pitch; return w - h * (pitch - .54); }
bool lampTest(Frame& f) { return f.p.g("b/lights-test") > .5; }
}
void segments(Canvas& v, double x, double yc, const std::string& s, double h, Col on, Align a, double pitch) {
    const double w = width(s, h, pitch); double q = a == L ? x : a == C ? x - w / 2 : x - w; const double y = yc - h / 2;
    for (char c : s) { if (c == '.') { v.disc(q - h * (pitch - .60), y + h * .95, h * .066, on); continue; } if (c == ':') { v.disc(q + h * .06, y + h * .30, h * .058, on); v.disc(q + h * .035, y + h * .70, h * .058, on); q += h * .24; continue; } if (c == '+') { const double m = q + h * .29; v.line(m - h * .2, yc, m + h * .2, yc, on, h * .1); v.line(m, yc - h * .2, m, yc + h * .2, on, h * .1); } else glyph(v, q, y, h, c, on); q += h * pitch; }
}

// ---------------------------------------------------------------- mode control panel: COURSE, IAS/MACH, HEADING, ALTITUDE, VERT SPEED, COURSE
void mcpWindows(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const bool all = lampTest(f); auto put = [&](int i, const std::string& s, double h = 78) { v.push(); v.clip(i * 256 + 2, 0, 252, 128); segments(v, i * 256 + 128 - h * .035, 64, s, h, kLcdOn, C, .74); v.pop(); };
    auto crs = [&](const char* n) { return fmt("%03.0f", wrap360(std::round(p.g(n)))); }; put(0, all ? "888" : crs("nav/crs-1")); put(5, all ? "888" : crs("nav/crs-2"));
    if (all || p.on("ap/b/spd-window", 1)) { const bool m = isMach(p); const double t = p.g("ap/target-spd-kt"), lo = p.g("spd/vls"), hi = p.g("spd/vmax"), ias = p.g("vel/ias-kt"); put(1, all ? "8.88" : m ? fmt(".%02.0f", p.g("ap/target-mach") * 100) : fmt("%3.0f", t)); if (!all && !ground(p) && f.flash(1)) { if (hi > 100 && ias > hi + 1 && !m) segments(v, 1 * 256 + 20, 64, "8", 52, kLcdOn); else if (lo > 60 && ias < lo - 2) segments(v, 1 * 256 + 20, 64, "A", 52, kLcdOn); } }
    put(2, all ? "888" : fmt("%03.0f", wrap360(std::round(p.g("ap/target-hdg-deg"))))); put(3, all ? "88888" : fmt("%.0f", std::max(0.0, p.g("ap/target-alt-ft"))), 66);
    if (all || p.on("ap/b/vs-window")) { const double q = std::round(p.g("ap/target-vs-fpm") / 50) * 50; put(4, all ? "+8888" : fmt("%c%04.0f", q < 0 ? '-' : '+', std::fabs(q)), 62); }
}

// ---------------------------------------------------------------- clock: time or date above, chronograph or elapsed time below, seconds of the chronograph around the edge
void clockNg(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; auto g = [&](const char* l, const char* r, double d = 0) { return p.gs(side ? r : l, d); }; const bool all = lampTest(f); const double u = p.g("sim/time-utc-s"), z = g("b/clock/l/zone", "b/clock/r/zone"); const int sh = (int)g("b/clock/l/show", "b/clock/r/show"); const Col k = kLcdOn;
    const double c = g("b/clock/l/chr-s", "b/clock/r/chr-s"), et = g("b/clock/l/et-s", "b/clock/r/et-s"); const int st = (int)g("b/clock/l/chr-st", "b/clock/r/chr-st");
    // 60 marks around the edge; the hand of the chronograph is a moving bar
    for (int i = 0; i < 60; i++) { const Pt a = polar(128, 128, 122, i * 6), b = polar(128, 128, i % 5 ? 116 : 109, i * 6); v.line(a.x, a.y, b.x, b.y, k.dim(.85), i % 5 ? 1.6 : 3); } if (st || all) { const double s = std::floor(std::fmod(c, 60)); v.push(); v.move(128, 128); v.rot(s * 6); v.fill({{-3.2, -108}, {3.2, -108}, {1.8, -84}, {-1.8, -84}}, k); v.pop(); }
    static const char* const nm[4] = {"UTC", "DATE", "MAN", "DATE MAN"}; v.text(128, 54, nm[clampd(sh, 0, 3) > 0 ? sh : 0], 15, kLabel, C, Font::Panel); double t = u + (sh > 1 ? z * 3600 : 0); int day = (int)p.g("sim/date-day"), mon = (int)p.g("sim/date-month"); if (t < 0) t += 86400, day--; if (t >= 86400) t -= 86400, day++; const bool date = sh & 1 && day > 0;
    segments(v, 128, 88, all ? "88:88" : date ? fmt("%02d.%02d", day, mon) : fmt("%02d:%02d", (int)(t / 3600) % 24, (int)(t / 60) % 60), 42, k, C, .76); v.line(58, 124, 198, 124, k.dim(.4), 1.6);
    const bool chr = st > 0; v.text(128, 142, chr ? "CHR" : "ET", 15, kLabel, C, Font::Panel); const double q = chr ? c : et; segments(v, 128, 174, all ? "88:88" : chr ? fmt("%02d:%02d", (int)(q / 60) % 100, (int)q % 60) : fmt("%02d:%02d", (int)(q / 3600) % 100, (int)(q / 60) % 60), 38, k, C, .76); if (!chr) { const double e = g("b/clock/l/et", "b/clock/r/et", 1); v.text(128, 208, all ? "RUN HLD" : e > .5 ? "RUN" : e > -.5 ? "HLD" : "", 13, kLabel, C, Font::Panel); }
}

// ---------------------------------------------------------------- radio panels: 1, 2 VHF COMM; 3, 4 VHF NAV
void radioWindow(Frame& f, int n) {
    Canvas& v = f.v; Props& p = f.p; const bool all = lampTest(f); std::string a, b; const Col k = kLcdOn; if (n < 3) { const std::string q = "b/com/" + std::to_string(n) + "/"; a = p.s(q + "act"); b = p.s(q + "sby"); if (a.empty()) a = "121.500"; if (b.empty()) b = "118.000"; } else { const char* q = n == 3 ? "b/nav/l/" : "b/nav/r/"; a = fmt("%.2f", p.gs(std::string(q) + "act", 110.30)); b = fmt("%.2f", p.gs(std::string(q) + "sby", 113)); }
    if (all) a = b = n < 3 ? "888.888" : "888.88"; const double h = 74; segments(v, 186, 104, a, h, k, C, .72); segments(v, 582, 104, b, h, k, C, .72); v.text(186, 30, "ACTIVE", 19, kLabel, C, Font::Panel); v.text(582, 30, "STANDBY", 19, kLabel, C, Font::Panel); v.line(384, 22, 384, 170, k.dim(.25), 2);
    if (n > 2) { const char* q = n == 3 ? "b/nav/l/ident" : "b/nav/r/ident"; const std::string id = p.s(q); if (!id.empty()) v.text(186, 172, id, 20, kLabel, C, Font::Panel); } else if (p.on(n == 1 ? "com/tx1" : "com/tx2")) v.text(186, 172, "TX", 19, kLabel, C, Font::Panel);
}
void dmeWindow(Frame& f, int side) {      // 384 x 128: miles to the tuned station, dashes without a signal
    Canvas& v = f.v; Props& p = f.p; const std::string q = side ? "b/cdi/r/" : "b/cdi/l/"; const double d = p.gs(q + "dme-nm"); const bool all = lampTest(f); segments(v, 344, 72, all ? "888.8" : !p.on((q + "dme-ok").c_str()) ? "---.-" : fmt(d < 99.95 ? "%.1f" : "%.0f", d), 78, kLcdOn, RT, .74); v.text(18, 30, side ? "DME 2" : "DME 1", 17, kLabel, L, Font::Panel); v.text(370, 112, "NM", 13, kLabel, RT, Font::Panel);
}
void xpdrWindow(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const bool all = lampTest(f); const int m = (int)std::lround(p.g("controls/tcas-mode", 3)); std::string t = p.s("com/xpdr-typed"); if (t.empty()) t = fmt("%04.0f", p.g("com/squawk", 2000)); segments(v, 214, 68, all ? "8888" : t, 78, kLcdOn, C, .76); v.text(18, 34, "ATC", 19, kLabel, L, Font::Panel); segments(v, 24, 78, p.g("controls/xpdr-sys", 1) > 1.5 ? "2" : "1", 38, kLcdOn); if (m == 0 && !all) v.text(366, 110, "STBY", 16, kLabel, RT, Font::Panel); if (p.g("com/ident-t") > 0 || all) v.text(366, 24, "ID", 18, kLcdOn, RT, Font::Panel);
}

// ---------------------------------------------------------------- 777: windows of the mode control panel, each 384 x 128 with the small words that tell what the number is
void mcpWindow777(Frame& f, int i) {
    Canvas& v = f.v; Props& p = f.p; const bool all = lampTest(f), trk = p.on("ap/trk-fpa"), mach = isMach(p); const double x = i * 384.0; auto word = [&](double dx, double y, const char* t, bool on) { if (on || all) v.text(x + dx, y, t, 19, kLcdOn, L, Font::Panel); }; auto put = [&](const std::string& s, double h) { v.push(); v.clip(x + 2, 0, 380, 128); segments(v, x + 366, 64, s, h, kLcdOn, RT, .74); v.pop(); }; if (i) v.line(x, 14, x, 114, kLcdOn.dim(.22), 2);
    if (i == 0) { const bool on = p.on("ap/b/spd-window", 1); word(18, 40, "IAS", on && !mach); word(18, 88, "MACH", on && mach); if (on || all) put(all ? "888" : mach ? fmt(".%03.0f", p.g("ap/target-mach") * 1000) : fmt("%.0f", p.g("ap/target-spd-kt")), 86); }
    else if (i == 1) { word(18, 40, "HDG", !trk); word(18, 88, "TRK", trk); const int h = (int)std::lround(wrap360(p.g("ap/target-hdg-deg"))) % 360; put(all ? "888" : fmt("%03d", h ? h : 360), 86); }
    else if (i == 2) { const bool on = p.on("ap/b/vs-window"); word(18, 40, "V/S", on && !trk); word(18, 88, "FPA", on && trk); if (all) put("+8888", 72); else if (p.on("ap/b/vs-window")) { if (trk) { const double q = std::round(p.g("ap/target-fpa-deg") * 10) / 10; put(fmt("%c%.1f", q < 0 ? '-' : '+', std::fabs(q)), 78); } else { const double q = std::round(p.g("ap/target-vs-fpm") / 100) * 100; put(q == 0 ? "0000" : fmt("%c%04.0f", q < 0 ? '-' : '+', std::fabs(q)), 72); } } }
    else put(all ? "88888" : fmt("%.0f", std::max(0.0, p.g("ap/target-alt-ft"))), 86);
}
void radioWindow777(Frame& f, int n) {
    Canvas& v = f.v; Props& p = f.p; const std::string q = "b/com/" + std::to_string(n) + "/"; const bool all = lampTest(f); std::string a = p.s(q + "act"), b = p.s(q + "sby"); if (a.empty()) a = "121.500"; if (b.empty()) b = "118.000"; if (all) a = b = "888.888"; static const char* const N[5] = {"VHF L", "VHF C", "VHF R", "HF L", "HF R"}; const int k = (int)clampd(p.gs(q + "sel"), 0, 4);
    segments(v, 186, 104, a, 74, kLcdOn, C, .72); segments(v, 582, 104, b, 74, kLcdOn, C, .72); v.text(186, 30, "ACTIVE", 19, kLabel, C, Font::Panel); v.text(582, 30, "STANDBY", 19, kLabel, C, Font::Panel); v.line(384, 22, 384, 170, kLcdOn.dim(.25), 2); v.text(582, 172, N[k], 18, kLabel, C, Font::Panel); if (p.on("com/ptt") && k < 3 && std::lround(p.g("com/rmp1/row")) == k) v.text(186, 172, "TX", 19, kLabel, C, Font::Panel);
}

// ---------------------------------------------------------------- overhead: flight altitude and landing altitude
void pressWindows(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const bool all = lampTest(f); double fa = p.g("b/press/flt-alt-ft"); if (fa < 1) fa = p.g("fms/crz-fl", 350) * 100; double la = p.g("controls/ldg-elev-ft"); if (!p.on("controls/ovhd/ldg-elev-man")) la = p.g("sys/press/ldg-elev-ft", p.g("fms/ldg-elev-ft"));
    fa = std::round(clampd(fa, -1000, 42000) / 500) * 500; la = std::round(clampd(la, -1000, 14000) / 50) * 50; auto put = [&](double y, double a) { segments(v, 468, y, all ? "88888" : a < 0 ? fmt("-%04.0f", -a) : fmt("%5.0f", a), 82, kLcdOn, RT, .78); }; put(66, fa); put(192, la); v.line(24, 128, 488, 128, kLcdOn.dim(.18), 2);
}
// ---------------------------------------------------------------- electrical meters: the two selectors choose the source
void elecMeter(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const bool all = lampTest(f); const int dc = (int)std::lround(p.g("b/elec/dc", 2)), ac = (int)std::lround(p.g("b/elec/ac", 2));
    const bool a1 = p.on("sys/elec/ac-1", 1), a2 = p.on("sys/elec/ac-2", 1), chg = a2; const double bat = p.g("sys/elec/bat-1-v", 28), ba = p.g("sys/elec/bat-1-a"), kw = 90, l1 = p.g("sys/elec/load-1") * kw / 100, l2 = p.g("sys/elec/load-2") * kw / 100; double dv = 0, da = 0, av = 0, aa = 0, hz = 0; bool hasA = true, acA = false;
    const double nom = p.g("sys/elec/ac-v", 115), vac = nom > 60 && nom < 160 ? nom : 115;
    switch (dc) { case 0: dv = a1 ? 27.4 : bat - .4; hasA = false; break; case 1: dv = a1 ? 27.8 : bat; hasA = false; break; case 2: dv = bat; da = std::fabs(ba) > .1 ? ba : chg ? 1 : -18; break; case 3: dv = a1 ? 28.1 : 0; da = a1 ? 24 + l1 * .3 : 0; break; case 4: dv = a2 ? 28.0 : 0; da = a2 ? 26 + l2 * .3 : 0; break; case 5: dv = a2 ? 28.2 : 0; da = a2 ? 9 : 0; break; default: hasA = false; }
    switch (ac) { case 0: av = p.on("sys/elec/dc-power", 1) ? 115 : 0; break; case 1: av = p.on("sys/elec/ext-avail") ? 116 : 0; break; case 2: av = p.on("sys/elec/drive-1", 1) && eng(p, 1, "running") > .5 ? vac : 0; aa = l1 * 1000 / 345; acA = true; break; case 3: av = p.on("sys/apu/running") ? 116 : 0; aa = p.g("sys/elec/load-apu") * kw * 10 / 345; acA = true; break; case 4: av = p.on("sys/elec/drive-2", 1) && eng(p, 2, "running") > .5 ? vac : 0; aa = l2 * 1000 / 345; acA = true; break; case 5: av = p.g("b/x/standby-power", 2) > .5 ? 115 : 0; break; default: break; } if (av < 60) aa = 0; hz = av > 60 ? 400 : 0;
    const double h = 62; auto lab = [&](double x, double y, const char* s) { v.text(x, y, s, 17, kLabel, C, Font::Panel); }; auto put = [&](double x, double y, const std::string& s) { segments(v, x, y, s, h, kLcdOn, RT, .74); };
    lab(104, 20, "DC AMPS"); lab(404, 20, "CPS FREQ"); lab(88, 236, "DC VOLTS"); lab(262, 236, "AC AMPS"); lab(430, 236, "AC VOLTS"); if (p.on("b/elec/maint")) { v.text(256, 66, "NO FAULT", 26, kLcdOn, C, Font::Panel); return; }
    if (all) { put(168, 74, "-888"); put(468, 74, "888"); put(148, 180, "88.8"); put(318, 180, "888"); put(490, 180, "888"); return; } if (hasA) put(168, 74, fmt("%.0f", da)); if (ac < 6) put(468, 74, fmt("%.0f", hz)); if (dc < 6) put(148, 180, fmt("%.0f", dv)); if (acA) put(318, 180, fmt("%.0f", aa)); if (ac < 6) put(490, 180, fmt("%.0f", av));
}
// ---------------------------------------------------------------- inertial display unit
void irsWindow(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const int d = (int)std::lround(p.g("b/irs/dspl", 2)), s0 = (int)clampd(std::lround(p.g("b/irs/sys")), 0, 2), s = f.st.type == 757 ? s0 == 1 ? 2 : s0 / 2 : std::min(1, s0); static const char* const ir[3] = {"sys/ir-1", "sys/ir-2", "sys/ir-3"}; static const char* const al[3] = {"sys/ir-1-align-s", "sys/ir-2-align-s", "sys/ir-3-align-s"}; const double st = p.g(ir[s], 2), left = p.g(al[s]); const Col k = kLcdOn; const double h = 86, y = 96; std::string a, b; const bool nav = st > 1.5 && st < 2.5; const std::string typed = p.s("b/irs/typed"); v.line(384, 22, 384, 170, k.dim(.25), 2);
    auto ll = [&](double q, char pos, char neg, int deg) { const double m = std::fabs(q); int di = (int)m; double mi = (m - di) * 60; if (mi > 59.95) mi = 0, di++; return fmt("%c%0*d%04.1f", q < 0 ? neg : pos, deg, di, mi); };
    if (d == 0 || lampTest(f)) a = "888888", b = "888888"; else if (!typed.empty()) (typed[0] == 'E' || typed[0] == 'W' ? b : a) = typed == "ERROR" ? "Error" : typed; else if (st < .5) {} else switch (d) {
        case 1: if (nav) { a = fmt("%03.0f", wrap360(std::round(p.g("att/track-true-deg")))); b = fmt("%.0f", p.g("vel/gs-kt")); } break;
        case 2: if (nav) a = ll(p.g("pos/lat-deg"), 'N', 'S', 2), b = ll(p.g("pos/lon-deg"), 'E', 'W', 3); break;
        case 3: if (nav && p.g("vel/tas-kt") > 100) a = fmt("%03.0f", wrap360(std::round(p.g("air/wind-dir-deg")))), b = fmt("%.0f", p.g("air/wind-kt")); break;
        default: if (st > 1.5) a = fmt("%05.1f", wrap360(p.g("att/hdg-mag-deg"))); if (st > .5 && st < 1.5) b = fmt("%.0f", std::min(15.0, std::ceil(left / 60))); break; }
    segments(v, 356, y, a, a.size() > 6 ? 62 : h, k, RT, .74); segments(v, 742, y, b, b.size() > 6 ? 62 : h, k, RT, .74);
}

// ---------------------------------------------------------------- integrated standby display: attitude, speed, altitude, setting, heading; ILS needles in the approach mode
void isfd(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const bool att = p.g("b/isfd/att-s") > .05, inch = p.on("b/isfd/in", p.g("controls/baro-inhg")), std_ = p.on("b/isfd/std"); const double q = p.g("b/isfd/baro") > 800 ? p.g("b/isfd/baro") : p.g("controls/baro-hpa", 1013), pitch = p.g("att/pitch-deg"), roll = p.g("att/roll-deg"), cx = 240, cy = 250, k = 6.2;
    v.push(); v.clip(96, 62, 288, 376); if (att) { v.fillRect(96, 62, 288, 376, kBack); v.text(cx, cy, "ATT 10 SEC", 26, kAmber, C); } else {
        v.push(); v.move(cx, cy); v.rot(-roll); const double hy = clampd(pitch * k, -210, 210); v.fillRect(-500, -500, 1000, 500 + hy, kSky); v.fillRect(-500, hy, 1000, 1000, kGround); v.line(-500, hy, 500, hy, kWhite, 2.6); v.push(); v.clip(-90, -104, 180, 230); for (int i = -90; i <= 90; i += 5) if (i && std::fabs(i - pitch) < 24) { const double y = (pitch - i) * k, w = i % 10 ? 18 : 42; v.line(-w, y, w, y, kWhite, 2.4); if (!(i % 10) && y > -95 && y < 117) { v.text(-w - 8, y, fmt("%d", std::abs(i)), 18, kWhite, RT); v.text(w + 8, y, fmt("%d", std::abs(i)), 18, kWhite); } } v.pop();
        for (int a : {10, 20, 30, 45, 60}) for (int s : {-1, 1}) { const Pt a0 = polar(0, 0, 138, s * a), a1 = polar(0, 0, a == 30 || a == 60 ? 158 : 150, s * a); v.line(a0.x, a0.y, a1.x, a1.y, kWhite, 2.6); } v.fill({{0, -138}, {-9, -154}, {9, -154}}, kWhite); v.pop(); v.poly({{cx, cy - 136}, {cx - 10, cy - 118}, {cx + 10, cy - 118}}, kWhite, 2.6, true); { const double sl = clampd(p.g("acc/ny") / .06, -1, 1) * 10; v.rect(cx - 9 + sl, cy - 116, 18, 5, kWhite, 2); }
        const Pt w[6] = {{-104, -5}, {-46, -5}, {-46, 18}, {-56, 18}, {-56, 5}, {-104, 5}}; for (int s : {-1, 1}) { std::vector<Pt> q2; for (auto& e : w) q2.push_back({cx - s * e.x, cy + e.y}); v.fill(q2, kBack); v.poly(q2, kWhite, 2.4, true); } v.fillRect(cx - 5, cy - 5, 10, 10, kBack); v.rect(cx - 5, cy - 5, 10, 10, kWhite, 2.4); }
    v.pop();
    // approach: deviation scales of the first ILS receiver
    if (p.g("b/isfd/app-on") > .5) { v.text(108, 82, p.g("b/isfd/app-on") > 1.5 ? "B/CRS" : "APP", 20, kGreen); const bool lv = p.on("nav/ils/loc-valid", p.g("nav/ils/valid")), gv = p.on("nav/ils/gs-valid", p.g("nav/ils/valid")) && p.g("b/isfd/app-on") < 1.5; for (int i : {-2, -1, 1, 2}) { v.circle(cx + i * 44, 418, 5, kWhite, 2.4); if (p.g("b/isfd/app-on") < 1.5) v.circle(366, cy + i * 44, 5, kWhite, 2.4); } v.line(cx, 408, cx, 428, kWhite, 2.4); if (lv) { const double x = cx + clampd(p.g("nav/ils/loc-dev") * (p.g("b/isfd/app-on") > 1.5 ? -1 : 1), -1.15, 1.15) * 88; v.fill({{x - 13, 418}, {x, 409}, {x + 13, 418}, {x, 427}}, kMag); } if (gv) { v.line(356, cy, 376, cy, kWhite, 2.4); const double y = cy - clampd(p.g("nav/ils/gs-dev"), -1.15, 1.15) * 88; v.fill({{366, y - 13}, {375, y}, {366, y + 13}, {357, y}}, kMag); } }
    // speed
    const double ias = std::max(30.0, p.has("vel/cas-kt") ? p.g("vel/cas-kt") : p.g("vel/ias-kt")); v.fillRect(0, 62, 96, 376, kTape); v.push(); v.clip(0, 62, 96, 376); for (int s = std::max(30, (int)(ias / 10) * 10 - 60); s < ias + 60; s += 10) { const double y = cy - (s - ias) * 3.6; v.line(82, y, 96, y, kWhite, 2.4); if (!(s % 20) && s >= 40) v.text(74, y, fmt("%d", s), 23, kWhite, RT); } v.pop(); v.fill({{4, cy - 25}, {78, cy - 25}, {78, cy - 9}, {92, cy}, {78, cy + 9}, {78, cy + 25}, {4, cy + 25}}, kBack); v.poly({{4, cy - 25}, {78, cy - 25}, {78, cy - 9}, {92, cy}, {78, cy + 9}, {78, cy + 25}, {4, cy + 25}}, kWhite, 2.4, true); v.text(74, cy, fmt("%.0f", ias), 28, kWhite, RT); if (const double m = p.g("vel/mach"); m > .4) v.text(91, 462, fmt("M%.3f", m).erase(1, 1), 21, kWhite, RT);
    // altitude with this instrument's own setting
    const double base = p.g("pos/alt-press-ft", p.g("pos/alt-ind-ft")), alt = std_ ? (p.has("pos/alt-press-ft") ? base : p.g("pos/alt-ind-ft")) : p.has("pos/alt-press-ft") ? base - baroAlt(q) : p.g("pos/alt-ind-ft") + (q - p.g("controls/baro-hpa", 1013)) * 27.3; v.fillRect(384, 62, 128, 376, kTape); v.push(); v.clip(384, 62, 128, 376); for (int a = (int)std::floor(alt / 100) * 100 - 500; a < alt + 600; a += 100) { const double y = cy - (a - alt) * .36; v.line(384, y, 398, y, kWhite, 2.4); if (!(a % 200)) v.text(504, y, fmt("%d", a), 22, kWhite, RT); } v.pop();
    { const std::vector<Pt> b = {{506, cy - 27}, {402, cy - 27}, {402, cy - 9}, {388, cy}, {402, cy + 9}, {402, cy + 27}, {506, cy + 27}}; v.fill(b, kBack); v.poly(b, kWhite, 2.4, true); const int a = (int)(std::lround(alt / 20) * 20); const std::string th = fmt("%d", std::abs(a) / 1000), hu = fmt("%03d", std::abs(a) % 1000); const bool big = std::abs(a) >= 10000; const double hs = big ? 21 : 26, ts = big ? 27 : 34; v.text(501, cy + 1, hu, hs, kWhite, RT); if (std::abs(a) >= 1000) v.text(501 - v.textWidth(hu, hs) - 1, cy, th, ts, kWhite, RT); if (a < 0) v.text(406, cy, "-", 28, kWhite); }
    v.fillRect(96, 0, 288, 62, kBack); v.text(500, 32, std_ ? "STD" : inch ? fmt("%.2f IN", q * .029530) : fmt("%.0f HPA", q), 25, kGreen, RT);
    // heading strip
    { const double h = p.g("att/hdg-mag-deg"); v.fillRect(96, 438, 288, 74, kTape); v.push(); v.clip(96, 438, 288, 74); for (int a = (int)(h / 5) * 5 - 35; a < h + 40; a += 5) { const double x = cx + (a - h) * 4.4; v.line(x, 438, x, a % 10 ? 448 : 456, kWhite, 2.4); if (!(a % 10)) { const int n = (int)wrap360(a) / 10; v.text(x, 474, n == 0 ? "N" : n == 9 ? "E" : n == 18 ? "S" : n == 27 ? "W" : fmt("%d", n), n % 3 ? 19 : 25, kWhite, C); } } v.pop(); v.fill({{cx, 440}, {cx - 10, 424}, {cx + 10, 424}}, kWhite); }
}
} // namespace av::boeing
