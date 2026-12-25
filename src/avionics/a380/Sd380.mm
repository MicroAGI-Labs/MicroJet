#include "A380.h"
// System display: page FUEL with the eleven tanks of the A380, and the feed of the essential bus on ELEC AC.  Tanks, pumps and transfers are those of src/fdm/Fuel.cpp.
namespace av::a380 {
namespace {
const Col LN = rgb(0xA9B2BA);
struct Tank { const char* id; const char* name; double x; int eng; };     // eng: feed tank of this engine
const Tank TK[10] = {{"lo", "OUTR", 34, 0}, {"f1", "FEED 1", 98, 1}, {"lm", "MID", 160, 0}, {"li", "INR", 222, 0}, {"f2", "FEED 2", 283, 2}, {"f3", "FEED 3", 357, 3}, {"ri", "INR", 418, 0}, {"rm", "MID", 480, 0}, {"f4", "FEED 4", 542, 4}, {"ro", "OUTR", 606, 0}};
constexpr double YG = 414;                                                  // transfer gallery behind the wing
double top(double x) { return 236 + (320 - std::fabs(x - 320) > 0 ? std::max(0.0, std::fabs(x - 320) - 8) / 308 * 44 : 0); }
double bot(double x) { return 386 - std::max(0.0, std::fabs(x - 320) - 8) / 308 * 44; }
void valve(Canvas& v, double x, double y, bool open, bool vert, Col k, double r = 10) { v.disc(x, y, r, kBack); v.circle(x, y, r, k, 2.4); if (open == vert) v.line(x, y - r, x, y + r, k, 2.4); else v.line(x - r, y, x + r, y, k, 2.4); }
void pump(Frame& f, double x, double y, const char* key, double r, int def) {     // 0 switched off, 1 runs, 2 waits; amber when it gives no pressure
    Canvas& v = f.v; const std::string n = std::string("sys/fuel/") + key; const int st = (int)f.p.gs(n, def); const bool flt = f.p.gs(n + "-fault") > .5; const Col k = st == 0 || flt ? kAmber : st == 1 ? kGreen : kWhite; v.fillRect(x - r, y - r, 2 * r, 2 * r, kBack); v.rect(x - r, y - r, 2 * r, 2 * r, k, 2.2);
    if (st == 0) v.text(x, y, "OFF", r * .95, kAmber, C); else if (st == 1) v.line(x, y - r, x, y + r, k, 2.4); else v.line(x - r + 3, y, x + r - 3, y, k, 2.4);
}
void arrow(Canvas& v, double x, double y, bool up, Col k) { const double s = up ? 1 : -1; v.fill({{x - 5, y + 4 * s}, {x, y - 5 * s}, {x + 5, y + 4 * s}}, k); }
void nacelle(Canvas& v, double x, double y, double w, double h) { v.poly({{x - w / 2 + 5, y + h}, {x - w / 2, y + 12}, {x - w / 2 + 8, y}, {x + w / 2 - 8, y}, {x + w / 2, y + 12}, {x + w / 2 - 5, y + h}}, LN, 2.2); }
std::string kg(double k) { return fmt("%.0f", std::round(k / 20) * 20); }
} // namespace
void fuelPage(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; v.text(10, 19, "FUEL", 17, kWhite); v.line(10, 32, 10 + v.textWidth("FUEL", 17), 32, kWhite, 2.4); const bool lost = p.on("fuel/qty-lost"); auto E = [&](int e, const char* k, double d = 0) { return p.gs("eng/" + std::to_string(e) + "/" + k, d); }; auto Q = [&](const char* id) { return p.gs(std::string("fuel/cell-") + id + "-kg"); };
    static const char* const XF[4] = {"controls/fuel-xfeed", "controls/ovhd/xfeed-2", "controls/ovhd/xfeed-3", "controls/ovhd/xfeed-b"}; static const char* const MN[4] = {"l-main", "l-main2", "r-main2", "r-main"}; static const char* const SB[4] = {"l-stby", "l-stby2", "r-stby2", "r-stby"}; const double X[4] = {TK[1].x, TK[4].x, TK[5].x, TK[8].x};
    // which feed tanks are being filled: the quantity rises
    static double last[4] = {}, t0 = -1, up[4] = {}; if (t0 < 0 || f.t < t0 || f.t - t0 > 1) { for (int e = 0; e < 4; e++) { const double q = Q(TK[(const int[]){1, 4, 5, 8}[e]].id); up[e] = t0 >= 0 && f.t - t0 < 5 && q > last[e] + .2; last[e] = q; } t0 = f.t; }
    int nx = 0; for (auto* n : XF) nx += p.gs(n) > .5; const Col kx = nx > 1 ? kGreen : LN; double fu = 0, ff = 0;
    // ---- crossfeed line, crossing the lines of the inner engines without a connection
    v.line(X[0] + 42, 146, X[1] - 42, 146, kx, 2.4); v.line(X[2] + 42, 146, X[3] - 42, 146, kx, 2.4); v.line(190, 146, 190, 170, kx, 2.4); v.line(190, 170, 450, 170, kx, 2.4); v.line(450, 170, 450, 146, kx, 2.4); v.text(320, 158, "X FEED", 11.5, nx > 1 ? kGreen : kWhite, C);
    for (int e = 0; e < 4; e++) {
        const double x = X[e], u = E(e + 1, "fuel-used-kg"), d = e == 0 || e == 2 ? 1 : -1; fu += u; ff += E(e + 1, "ff-kgph") / 60; const std::string n = std::to_string(e + 1); const bool run = E(e + 1, "running", 1) > .5, m = p.gs("controls/engine-master-" + n, 1) > .5 && p.gs("sys/fire-valve-" + n) < .5, pr = p.gs("sys/fuel/press-" + n, 1) > .5, xo = p.gs(XF[e]) > .5; const Col k = pr ? kGreen : run ? kAmber : LN;
        nacelle(v, x, 40, 66, 48); v.text(x, 53, n, 15.5, run ? kWhite : kAmber, C); v.text(x, 74, kg(u), 14.5, kGreen, C); v.fillRect(x - 5, 164, 10, 12, kBack); v.line(x, 88, x, 196, k, 2.6); valve(v, x, 112, m, true, m ? kGreen : kAmber); if (run && !pr) v.text(x - d * 14, 132, "LO PR", 11.5, kAmber, d > 0 ? RT : L);
        const Col kv = xo ? kGreen : LN; v.line(x, 146, x + d * 22, 146, kv, 2.4); valve(v, x + d * 32, 146, xo, false, xo ? kGreen : kWhite); v.line(x - 13, 196, x + 13, 196, k, 2.6);
        for (int s = 0; s < 2; s++) { const char* q = s ? SB[e] : MN[e]; const double px = x + (s ? 13 : -13) * d * -1; v.line(px, 196, px, top(x), p.gs(std::string("sys/fuel/") + q, s ? 2 : 1) == 1 ? kGreen : LN, 2.4); pump(f, px, 216, q, 9.5, s ? 2 : 1); }
    }
    v.text(190, 48, "FU TOTAL", 12.5, kWhite, C); v.text(206, 68, kg(fu), 15.5, kGreen, RT); v.text(211, 69, "KG", 11.5, kCyan); v.text(446, 48, "FF", 12.5, kWhite, C); v.text(442, 68, fmt("%.0f", ff), 15.5, kGreen, RT); v.text(447, 69, "KG/MIN", 11, kCyan);
    { const bool a = p.g("sys/apu/n") > 5; const Col k = a ? kGreen : LN; v.line(X[3] + 13, 196, 606, 196, k, 2.4); v.line(606, 196, 606, 180, k, 2.4); arrow(v, 606, 176, true, k); v.text(606, 160, "APU", 12.5, a ? kGreen : kWhite, C); }
    // ---- wing with its tanks
    { std::vector<Pt> o; for (double x : {4., 312., 328., 636.}) o.push_back({x, top(x)}); for (double x : {636., 328., 312., 4.}) o.push_back({x, bot(x)}); v.poly(o, LN, 2.4, true); for (double x : {65., 129., 191., 252., 320., 388., 449., 511., 575.}) v.line(x, top(x), x, bot(x), LN, x == 320 ? 2.4 : 1.8); }
    static const char* const ON[4] = {"sys/fuel/xfr-inner", "sys/fuel/xfr-mid", "sys/fuel/xfr-outer", "sys/fuel/xfr-trim"}; bool xf[4]; for (int i = 0; i < 4; i++) xf[i] = p.on(ON[i]); const double jt = p.g("sys/fuel/jett-kgps"); const bool any = xf[0] || xf[1] || xf[2] || xf[3];
    double lo = 640, hi = 0; auto span = [&](double x) { lo = std::min(lo, x); hi = std::max(hi, x); }; for (auto& t : TK) { const int g = t.id[1] == 'i' ? 0 : t.id[1] == 'm' ? 1 : t.id[1] == 'o' ? 2 : -1; if (t.eng ? any && up[t.eng - 1] : (xf[g] || (jt > .1 && Q(t.id) > 1))) span(t.x); } if (jt > .1) { span(66); span(574); } if (xf[3]) span(320);
    v.line(34, YG, 606, YG, LN, 2.2); if (hi > lo) v.line(lo, YG, hi, YG, kGreen, 2.6);
    for (auto& t : TK) {
        const double q = Q(t.id), yb = bot(t.x), ym = (top(t.x) + yb) / 2; v.text(t.x, top(t.x) + 13, t.name, 10.5, kWhite, C); v.text(t.x, ym - (t.eng ? 2 : 7), lost ? "XX" : kg(q), 12.8, lost || (t.eng && q < 1375) ? kAmber : kGreen, C);
        if (t.eng) { const bool in = any && up[t.eng - 1]; v.line(t.x, yb, t.x, YG, in ? kGreen : LN, in ? 2.6 : 2.); if (in) arrow(v, t.x, (yb + YG) / 2, true, kGreen); if (t.eng == 1 || t.eng == 4) { const double c = p.g(t.eng == 4 ? "fuel/temp-r" : "fuel/temp-l", clampd(p.g("air/tat-c") + 8, -40, 30)); v.text(t.x + 6, ym + 24, fmt("%.0f", c), 12.5, kGreen, RT); v.text(t.x + 9, ym + 25, "°C", 10.5, kCyan); } continue; }
        const int g = t.id[1] == 'i' ? 0 : t.id[1] == 'm' ? 1 : 2, np = g == 2 ? 1 : 2; for (int i = 0; i < np; i++) { const double px = t.x + (np > 1 ? (i ? 11 : -11) : 0), py = yb - 18; const std::string key = std::string(t.id) + std::to_string(i + 1); const bool r = p.gs("sys/fuel/" + key, 2) == 1; v.line(px, py, px, YG, r ? kGreen : LN, r ? 2.6 : 2.); if (r) arrow(v, px, (yb + YG) / 2, false, kGreen); pump(f, px, py, key.c_str(), 8, 2); }
    }
    // ---- trim tank, transfers by hand, jettison
    v.poly({{272, 456}, {368, 456}, {390, 490}, {250, 490}}, LN, 2.4, true); v.text(320, 474, lost ? "XX" : kg(Q("trim")), 14.5, lost ? kAmber : kGreen, C); v.text(240, 474, "TRIM", 12, kWhite, RT); for (int i = 0; i < 2; i++) { const char* k = i ? "tr2" : "tr1"; const double x = i ? 333 : 307; const bool r = p.gs(std::string("sys/fuel/") + k, 2) == 1; v.line(x, 456, x, YG, r ? kGreen : LN, r ? 2.6 : 2.); pump(f, x, 438, k, 8, 2); if (r) arrow(v, x, 422, true, kGreen); }
    { const double t = p.g("controls/ovhd/trim-feed"); if (t < -.5) v.text(400, 474, "ISOL", 12, kAmber); else if (t > .5) v.text(400, 474, "FWD", 12, xf[3] ? kGreen : kWhite); static const char* const MM[4] = {"controls/ovhd/fuel-xo-man", "controls/ovhd/fuel-xm-man", "controls/ovhd/fuel-xi-man", "controls/ovhd/fuel-xt-man"}; static const char* const MT[4] = {"OUTR", "MID", "INR", "TRIM"}; std::string s; for (int i = 0; i < 4; i++) if (p.gs(MM[i]) > .5) s += std::string(s.empty() ? "" : "/") + MT[i]; if (!s.empty()) v.text(628, 504, s + " XFR MAN", 11.5, kWhite, RT); }
    if (jt > .1 || p.on("controls/ovhd/jett-arm")) { for (double x : {66., 574.}) { v.line(x, YG, x, 436, jt > .1 ? kGreen : LN, 2.6); arrow(v, x, 441, false, jt > .1 ? kGreen : LN); } v.text(66, 460, jt > .1 ? "JETTISON" : "JETT ARM", 12, jt > .1 ? kGreen : kWhite, C); if (jt > .1) { v.text(66, 478, fmt("%.0f", jt * 60), 13.5, kGreen, C); v.text(66, 494, "KG/MIN", 10.5, kCyan, C); } }
    if (p.on("sys/fuel/refuelling")) v.text(574, 474, "REFUELG", 12.5, kGreen, C); else if (p.on("controls/ovhd/auto-gnd-xfr") && (p.on("gear/left/wow") || p.on("gear/right/wow"))) v.text(574, 474, "GND XFR", 12.5, kGreen, C); if (p.g("fuel/leaked-kg") > 1200) v.text(12, 516, "FU/FOB DISAGREE", 12, kAmber);
    v.rect(204, 502, 232, 28, LN, 2.2); v.text(214, 516, "FOB", 14.5, kWhite); v.text(390, 516, lost ? "XX" : kg(p.g("fuel/total-kg")), 17, lost || p.on("sys/fuel/low") ? kAmber : kGreen, RT); v.text(396, 517, "KG", 12, kCyan);
}
void acEss(Frame& f) {     // over the page of the common painter, which knows only the line from AC 1
    Canvas& v = f.v; Props& p = f.p; if (!p.has("sys/elec/ac-ess-src")) return; const int s = (int)p.g("sys/elec/ac-ess-src"); if (p.on("controls/ovhd/ac-ess-feed")) v.text(334, 116, "ALTN", 12, kWhite); if (s == 1) return;
    v.fillRect(81, 128, 237, 19, kBack); v.line(320, 99, 320, 131, s == 2 ? kGreen : LN, 2.4); v.line(84, 131, 320, 131, LN, 2.4); v.line(84, 131, 84, 149, LN, 2.4); if (s == 2) { v.fillRect(81, 128, 237, 20, kBack); v.line(320, 131, 556, 131, kGreen, 2.4); v.line(556, 131, 556, 149, kGreen, 2.4); }
    if (s == 0) { v.fillRect(267, 74, 106, 22, kBack); v.text(320, 85, "AC ESS", 14, kAmber, C); }
}
} // namespace av::a380
