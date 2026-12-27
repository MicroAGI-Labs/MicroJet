// Engine and systems displays of the 737NG: upper unit (N1, exhaust temperature, fuel flow, fuel quantity, crew alert cues), lower unit (N2, oil, vibration) and the systems page.
#include "Boeing.h"
namespace av::boeing {
namespace {
double ang(double v, double top) { return 90 + clampd(v / top, 0, 1.02) * 210; }
Col level(const Dial& d) { return d.red > 0 && d.v >= d.red ? kRed : d.amber > 0 && d.v >= d.amber ? kAmber : kWhite; }
}
// round gauge: starts at 3 o'clock and runs clockwise over 210 degrees; the reading stands in the free quarter
void dial(Canvas& v, const Dial& d, double x, double y, double r, int majors, double step, bool numbers) {
    const double z0 = d.size; auto ang = [&](double q, double) { return 90 + clampd((q - d.lo) / (d.top - d.lo), 0, 1.02) * 210; }; const Col c = d.ok ? level(d) : kWhite; if (d.ok && d.v > d.lo + .002 * (d.top - d.lo)) v.sector(x, y, r, 90, ang(d.v, d.top), kTape); if (d.cmd >= 0 && d.ok) { const double a = ang(d.v, d.top), b = ang(d.cmd, d.top); if (std::fabs(a - b) > 8) v.arc(x, y, r - 14, std::min(a, b), std::max(a, b), kWhite, 5); }
    v.arc(x, y, r, 90, ang(d.red > 0 ? d.red : d.top, d.top), kWhite, 4); if (d.amber > 0 && d.red > 0) v.arc(x, y, r, ang(d.amber, d.top), ang(d.red, d.top), kAmber, 6); if (d.red > 0) { const Pt a = polar(x, y, r - 4, ang(d.red, d.top)), b = polar(x, y, r + 20, ang(d.red, d.top)); v.line(a.x, a.y, b.x, b.y, kRed, 6); }
    for (int i = 0; i <= majors; i++) { const double a = ang(d.lo + i * step, d.top); const Pt p0 = polar(x, y, r, a), p1 = polar(x, y, r - 14, a); v.line(p0.x, p0.y, p1.x, p1.y, kWhite, 3); if (numbers && !(i & 1)) { const Pt n = polar(x, y, r - 32, a); v.text(n.x, n.y, d.lo > 0 ? fmt("%.1f", d.lo + i * step) : fmt("%d", i), (d.lo > 0 ? 17 : 20) * z0, kWhite, C); } }
    if (d.bug > 0) { const double a = ang(d.bug, d.top); v.push(); v.move(x, y); v.rot(a); v.poly({{-10, -r - 20}, {0, -r - 3}, {10, -r - 20}}, kGreen, 5); v.line(0, -r - 3, 0, -r + 11, kGreen, 4); v.pop(); }
    if (d.ok) { const Pt e = polar(x, y, r - 2, ang(d.v, d.top)); v.line(x, y, e.x, e.y, c, 6.5); v.disc(x, y, 5, c); }
    const double z = d.size, bx = x + 2, bw = r + 6, bh = 52 * z, by = y - r * .60; v.fillRect(bx, by - bh / 2, bw, bh, kBack); v.rect(bx, by - bh / 2, bw, bh, d.ok ? c : kWhite, 3.4); if (d.ok) v.num(bx + bw - 9, by, d.v, d.dec, (d.dec ? 33 : 34) * z, c, RT); if (!d.over.empty()) v.text(bx + bw - 6, by - bh / 2 - 21 * z, d.over, 24 * z, d.overCol, RT);
}
double lb(Props& p) { return p.on("cfg/lbs") ? 2.20462 : 1; }
bool failed(Props& p, int e) { char n[40]; snprintf(n, sizeof n, "controls/engine-master-%d", e); return p.gs(n, 1) > .5 && eng(p, e, "n2") < 50 && eng(p, e, "starting") < .5 && eng(p, e, "running") < .5 && (!ground(p) || p.g("vel/gs-kt") > 40); }
namespace {
void cue(Frame& f, double x, double y, double w, const std::string& a, const std::string& b, bool on, Col c = kAmber) { if (!on) return; f.v.rect(x, y, w, 66, c, 3.4); f.v.text(x + w / 2, y + 21, a, 16, c, C); f.v.text(x + w / 2, y + 47, b, 16, c, C); }
// a pointer on a short vertical-free arc for oil pressure, temperature, vibration
void small(Canvas& v, double x, double y, double r, double val, double top, double redLo, double amLo, double amHi, double redHi, int dec, bool ok, bool still = false) {
    const Col c = !ok || still ? kWhite : val <= redLo && redLo > 0 ? kRed : val <= amLo && amLo > 0 ? kAmber : redHi > 0 && val >= redHi ? kRed : amHi > 0 && val >= amHi ? kAmber : kWhite; if (ok && val > 0) v.sector(x, y, r, 90, ang(val, top), kTape); v.arc(x, y, r, 90, 300, kWhite, 3.6); if (amHi > 0) v.arc(x, y, r, ang(amHi, top), ang(redHi > 0 ? redHi : top, top), kAmber, 6); if (amLo > 0) v.arc(x, y, r, ang(redLo, top), ang(amLo, top), kAmber, 6); for (double q : {redLo, redHi}) if (q > 0) { const Pt a = polar(x, y, r - 3, ang(q, top)), b = polar(x, y, r + 14, ang(q, top)); v.line(a.x, a.y, b.x, b.y, kRed, 5.5); }
    if (ok) { const Pt e = polar(x, y, r - 2, ang(std::max(0.0, val), top)); v.line(x, y, e.x, e.y, c, 5); } const double w = top > 999 ? 108 : 82; v.fillRect(x + 2, y - r - 3, w, 40, kBack); v.rect(x + 2, y - r - 3, w, 40, c, 3); if (ok) v.num(x + w - 5, y - r + 17, val, dec, 25, c, RT);
}
} // namespace

void enginePrimaryNg(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const bool gnd = ground(p); const double X[2] = {196, 508}; (void)side;
    // total air temperature, thrust limit mode
    v.text(24, 44, "TAT", 23, kCyan); { const double t = p.g("air/tat-c"); v.text(96, 42, fmt("%+.0f", std::fabs(t) < .5 ? 0.0 : t), 28, kWhite); v.text(96 + v.textWidth(fmt("%+.0f", t), 28) + 6, 45, "c", 22, kWhite); }
    { static const char* const nm[4] = {"TO", "CLB", "G/A", "CON"}; std::string m = p.s("b/n1/mode"); if (m.empty()) m = nm[(int)clampd(std::lround(p.g("ap/thr-limit")), 0, 3)]; v.text(352, 42, m, 31, kGreen, C); if (p.on("ap/athr-inhibit") || (p.on("controls/at-arm") && p.on("sys/fctl/at-lim"))) v.text(536, 44, "A/T LIM", 22, kWhite, C); }
    const double lim = p.g("b/n1/lim", p.g("eng/n1-to")), set = p.g("b/eng/n1-set", 2), man = p.g("b/eng/n1-man", 90); const double red = p.g("b/n1/red", 104);
    for (int e = 1; e <= 2; e++) {
        const double x = X[e - 1], ng = p.on("sys/elec/dc-power", 1) ? 1 : 0; Dial d; d.v = eng(p, e, "n1"); d.top = 110; d.red = red; d.ok = ng > .5; const bool manual = set > 2.5 || (set < .5 && e == 2) || (set > .5 && set < 1.5 && e == 1); d.bug = manual ? man : lim; if (const double t = p.gs(e == 1 ? "controls/tla-1" : "controls/tla-2"), to = p.g("b/n1/to", 95); eng(p, e, "running") > .5 && t > .02) d.cmd = to * std::pow(clampd(t, .02, 1), .39); const double rv = eng(p, e, "rev-pos"); if (rv > .03) d.over = "REV", d.overCol = rv > .9 ? kGreen : kAmber; else if (d.bug > 0) d.over = fmt("%.1f", d.bug); dial(v, d, x, 246, 140, 11, 10, true); if (iceOn(p, e)) v.text(x - 6, 116 + 30, "TAI", 20, p.on(("sys/ice/eng" + std::to_string(e) + "-fault").c_str()) ? kAmber : kGreen, RT);
        Dial t; t.v = eng(p, e, "egt-c"); t.top = 1050; t.red = eng(p, e, "starting") > .5 ? 725 : 950; t.amber = eng(p, e, "starting") > .5 ? 0 : 925; t.dec = 0; dial(v, t, x, 616, 126, 10, 100, false); if (failed(p, e)) { v.fillRect(x - 104, 640, 116, 64, kBack); v.text(x - 46, 656, "ENG", 25, kAmber, C); v.text(x - 46, 688, "FAIL", 25, kAmber, C); }
        // fuel flow, or the fuel used since the reset
        const double ff = eng(p, e, "ff-kgph") * lb(p); const bool used = p.g("b/eng/used-s") > 0; v.rect(x - 66, 836, 144, 56, kWhite, 3); v.num(x + 68, 864, used ? (eng(p, e, "fuel-used-kg") - p.gs("b/eng/used0-" + std::to_string(e))) * lb(p) / 1000 : ff / 1000, 2, 31, kWhite, RT);
    }
    v.text(352, 368, "N1", 27, kCyan, C); v.text(352, 726, "EGT", 27, kCyan, C); v.text(352, 858, p.g("b/eng/used-s") > 0 ? "USED" : "FF", 26, kCyan, C); v.text(352, 892, p.on("cfg/lbs") ? "LBS X 1000" : "KGS X 1000", 14, kCyan, C);
    // crew alert cues of each engine
    const double cx[2] = {692, 858}; for (int e = 1; e <= 2; e++) { const double x = cx[e - 1], op = eng(p, e, "oil-press-psi"); const bool sv = p.gs("sys/bleed/start-valve-" + std::to_string(e)) > .5, fail = p.gs("b/lt/start-valve-" + std::to_string(e)) > .5; cue(f, x, 128, 150, "START VALVE", "OPEN", (sv || fail) && (f.flash() || !fail)); cue(f, x, 206, 150, "OIL FILTER", "BYPASS", p.gs("b/lt/oil-filter-" + std::to_string(e)) > .5); cue(f, x, 284, 150, "LOW OIL", "PRESSURE", op < 13 && p.gs("controls/engine-master-" + std::to_string(e), 1) > .5 && (eng(p, e, "n2") > 8 || !gnd)); }
    // fuel: the quantities in the pattern of the tanks, total below
    const double k = lb(p), l = p.g("fuel/left-kg"), r = p.g("fuel/right-kg"), c = p.g("fuel/centre-kg"); const bool imb = p.on("sys/fuel/imbalance") || (!gnd && std::fabs(l - r) > 453), cfg = c > 726 && (eng(p, 1, "running") > .5 || eng(p, 2, "running") > .5) && p.on("controls/ovhd/fuel-ctr-l-off") && p.on("controls/ovhd/fuel-ctr-r-off");
    auto tank = [&](double x, double y, const char* nm, double kg, bool low, const char* why) { const Col q = low ? kAmber : kWhite; v.rect(x - 74, y - 28, 148, 56, q, 3.2); v.text(x + 62, y, fmt("%.0f", std::round(kg * k / 10) * 10), 29, q, RT); v.text(x, y - 48, nm, 23, kCyan, C); if (why[0]) v.text(x, y + 49, why, 20, kAmber, C); };
    v.text(850, 470, "FUEL", 25, kCyan, C); v.text(850, 500, p.on("cfg/lbs") ? "LBS" : "KGS", 18, kCyan, C); tank(850, 600, "CTR", c, false, cfg ? "CONFIG" : ""); const bool ll = l < 907 && l > -1, lr = r < 907; tank(764, 738, "1", l, ll, ll ? "LOW" : imb && l < r ? "IMBAL" : ""); tank(936, 738, "2", r, lr, lr ? "LOW" : imb && r < l ? "IMBAL" : ""); v.text(764, 864, "TOTAL", 23, kCyan, C); v.rect(844, 836, 166, 56, kWhite, 3.2); v.text(1000, 864, fmt("%.0f", std::round(p.g("fuel/total-kg") * k / 10) * 10), 29, kWhite, RT);
    // the lower unit has no power or shows something else while a limit is passed: the most important secondary values in digits
    if (upperCompact(p)) { v.line(24, 914, 1000, 914, kGrey.dim(.6), 2); struct R { const char* n; const char* k; double s; int d; }; const R q[5] = {{"N2", "n2", 1, 1}, {"OIL P", "oil-press-psi", 1, 0}, {"OIL T", "oil-temp-c", 1, 0}, {"OIL Q", "oil-qty", 5, 0}, {"VIB", "vib", 1, 1}}; for (int i = 0; i < 5; i++) { const double x = 106 + i * 200.0; v.text(x, 940, q[i].n, 19, kCyan, C); for (int e = 1; e <= 2; e++) v.text(x + (e == 1 ? -44 : 44), 984, fmt("%.*f", q[i].d, eng(p, e, q[i].k) * q[i].s), 25, kWhite, C); } }
}
bool upperCompact(Props& p) { const double lo = p.g("b/du/lower", 1); return (!p.on("sys/elec/ac-2", 1) || lo > 1.5) && p.g("b/mfd/page") > .5 && p.g("b/mfd/page") < 1.5; }

void engineSecondaryNg(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const double X[2] = {250, 700}; for (int e = 1; e <= 2; e++) {
        const double x = X[e - 1]; Dial d; d.v = eng(p, e, "n2"); d.red = 105; dial(v, d, x, 184, 126, 11, 10, true); 
        const double n2 = d.v; small(v, x - 8, 432, 74, eng(p, e, "oil-press-psi"), 100, 13, n2 > 65 ? 26 : 0, 0, 0, 0, true, n2 < 8); small(v, x - 8, 600, 74, std::max(0.0, eng(p, e, "oil-temp-c")), 180, 0, 0, 140, 155, 0, true); { const double q = eng(p, e, "oil-qty") * 5; v.rect(x - 62, 704, 128, 50, q < 15 ? kAmber : kWhite, 3); v.text(x + 54, 729, fmt("%.0f", clampd(q, 0, 100)), 30, q < 15 ? kAmber : kWhite, RT); } small(v, x - 8, 880, 74, eng(p, e, "vib"), 5.5, 0, 0, 4, 0, 1, true);
    }
    v.text(475, 292, "N2", 26, kCyan, C); v.text(475, 446, "OIL PRESS", 23, kCyan, C); v.text(475, 474, "PSI", 16, kCyan, C); v.text(475, 612, "OIL TEMP", 23, kCyan, C); v.text(475, 640, "\u00B0C", 16, kCyan, C); v.text(475, 729, "OIL QTY %", 23, kCyan, C); v.text(475, 892, "VIB", 23, kCyan, C);
}

void systemsNg(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; static const char* const psi[2] = {"sys/hyd/green-psi", "sys/hyd/yellow-psi"}; static const char* const qty[2] = {"sys/hyd/g-qty", "sys/hyd/y-qty"}; const double X[2] = {270, 700};
    v.text(485, 40, "HYDRAULIC", 25, kCyan, C); for (int i = 0; i < 2; i++) { const double x = X[i], a = p.g(psi[i]), q = p.g(qty[i], 95) * .95; v.text(x, 86, i ? "B" : "A", 28, kWhite, C); small(v, x - 8, 232, 92, a, 4200, 0, 0, 0, 0, 0, true); v.rect(x - 62, 350, 128, 50, kWhite, 3); v.text(x + 54, 375, fmt("%.0f", q), 30, kWhite, RT); if (q < 76 && ground(p)) v.text(x + 82, 375, "RF", 25, kWhite); } v.text(485, 222, "PRESS", 23, kCyan, C); v.text(485, 250, "PSI", 16, kCyan, C); v.text(485, 375, "QTY %", 23, kCyan, C);
    // brakes: 0 to 9.9, four wheels
    v.line(40, 440, 984, 440, kGrey.dim(.55), 2); v.text(485, 476, "BRAKE TEMP", 23, kCyan, C); static const char* const bt[4] = {"gear/brake-temp-1", "gear/brake-temp-2", "gear/brake-temp-3", "gear/brake-temp-4"}; const double bx[4] = {186, 306, 664, 784}; for (int i = 0; i < 4; i++) { const double t = p.g(bt[i], p.g(i < 2 ? "gear/left/brake-temp-c" : "gear/right/brake-temp-c")), u = clampd((t - 60) / 90, 0, 9.9); const Col c = u >= 5 ? kAmber : kWhite; if (u >= 3) v.fillRect(bx[i], 506, 88, 52, u >= 5 ? kAmber.dim(.5) : kTape); v.rect(bx[i], 506, 88, 52, c, 3); v.num(bx[i] + 78, 532, u, 1, 28, c, RT); }
    // flight controls
    v.line(40, 592, 984, 592, kGrey.dim(.55), 2); v.text(485, 628, "FLIGHT CONTROLS", 23, kCyan, C); auto gauge = [&](double x, double y, double h, double val, const char* nm, bool left) { v.line(x, y - h, x, y + h, kWhite, 3.6); for (double q : {-1., -.5, 0., .5, 1.}) v.line(x, y + q * h, x + (left ? -14 : 14), y + q * h, kWhite, 3); const double q = y + clampd(val, -1, 1) * h; v.fill({{x, q}, {x + (left ? 24 : -24), q - 12}, {x + (left ? 24 : -24), q + 12}}, kWhite); v.text(x, y + h + 28, nm, 18, kCyan, C); };
    gauge(110, 750, 82, p.g("surf/aileron-l-out") / 20, "AIL", true); gauge(914, 750, 82, p.g("surf/aileron-r-out") / 20, "AIL", false); gauge(388, 750, 82, p.g("surf/elevator-l") / 21, "ELEV", true); gauge(582, 750, 82, p.g("surf/elevator-r") / 21, "ELEV", false);
    { auto sp = [&](double x, double val, const char* nm) { const double y = 832, h = 150; v.rect(x - 13, y - h, 26, h, kWhite, 3); const double q = clampd(val / 38, 0, 1) * (h - 6); v.fillRect(x - 10, y - 3 - q, 20, q, kGreen); v.text(x, y + 28, nm, 18, kCyan, C); }; sp(236, std::max(p.g("surf/spoiler-l2"), p.g("surf/spoiler-l3")), "SPLR"); sp(788, std::max(p.g("surf/spoiler-r2"), p.g("surf/spoiler-r3")), "SPLR"); }
    { const double x = 485, y = 930, w = 130; v.line(x - w, y, x + w, y, kWhite, 3.6); for (double q : {-1., -.5, 0., .5, 1.}) v.line(x + q * w, y, x + q * w, y + 14, kWhite, 3); const double q = x + clampd(p.g("surf/rudder") / 27, -1, 1) * w; v.fill({{q, y}, {q - 12, y - 24}, {q + 12, y - 24}}, kWhite); v.text(x, y + 42, "RUDDER", 18, kCyan, C); }
}
} // namespace av::boeing
