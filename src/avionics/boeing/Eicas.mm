// EICAS of the 747-400, 777, 787 family: primary engine instruments, crew messages, gear, flaps, fuel; and the page with the secondary engine instruments.
// Messages come from the flight model as "LEVEL|TEXT" (ecam/line/<k>), already in the order of their importance.
#include "Syn.h"
namespace av::boeing {
std::string degC(double t) { const double q = std::fabs(t) < .5 ? 0 : t; return fmt("%+.0f", q); }
void unitC(Canvas& v, double x, double y, double t, double sz, Col k) { const std::string s = degC(t); v.text(x, y, s, sz, k); v.text(x + v.textWidth(s, sz) + 5, y + sz * .1, "c", sz * .8, k); }
// ---- crew messages: warnings red, cautions amber, advisories amber and set in, memos white
void messages(Frame& f, double x, double y, double w, int rows) {
    Canvas& v = f.v; Props& p = f.p; const double dy = 34, sz = 21.5; int r = 0;
    for (int i = 0; i < 20 && r < rows; i++) { const std::string s = p.s("ecam/line/" + std::to_string(i)); const size_t b = s.find('|'); if (b == std::string::npos) continue; const std::string l = s.substr(0, b); std::string t = s.substr(b + 1); if (t.empty()) continue; if (t == "AUTOBRAKE") t += " " + autobrakeName(p); const Col c = l[0] == 'R' ? kRed : l == "WHITE" ? kWhite : kAmber; const double in = l == "ADVISORY" ? 16 : 0; double q = sz; while (v.textWidth(t, q) > w - in) q -= .5; v.text(x + in, y + r * dy, t, q, c); r++; }
}
void gearBox(Frame& f, double x, double y) {
    Canvas& v = f.v; Props& p = f.p; const bool body = f.st.type == 747; const double g[5] = {p.g("gear/left/pos"), p.g("gear/nose/pos"), p.g("gear/right/pos"), body ? p.g("gear/body-left/pos") : 0, body ? p.g("gear/body-right/pos") : 0}; bool dn = true, up = true; for (int i = 0; i < (body ? 5 : 3); i++) dn &= g[i] > .99, up &= g[i] < .01; const bool lever = p.g("controls/gear", 1) > .5; const double since = f.st.since("gear", dn ? "d" : up ? "u" : "t", f.t); const double t0 = f.st.since("gearlever", lever ? "d" : "u", f.t);
    const bool odd = !dn && !up && t0 > 30; if (up && !lever && since > 10) return; v.text(x, y - 62, "GEAR", 22, kCyan, C);
    auto box = [&](double bx, double by, double w, double h, double q) { const bool d = q > .99, u = q < .01; const Col c = d ? kGreen : odd && !u ? kAmber : u && lever && t0 > 30 ? kAmber : kWhite; if (!d && !u) { v.push(); v.clip(bx, by, w, h); for (double z = -h; z < w; z += 15) v.line(bx + z, by + h, bx + z + h, by, c, 3); v.pop(); } v.rect(bx, by, w, h, c, 3.6); if (d || u) v.text(bx + w / 2, by + h / 2, d ? "DOWN" : "UP", w > 90 ? 25 : 17, c, C); };
    if (!odd && !(up && lever)) box(x - 60, y - 30, 120, 60, dn ? 1 : up ? 0 : .5); else if (body) { const double X[5] = {-90, -30, 30, -58, -2}, Y[5] = {0, -42, 0, 44, 44}; for (int i = 0; i < 5; i++) box(x + X[i], y + Y[i], 60, 38, g[i]); } else { box(x - 35, y - 40, 70, 42, g[1]); box(x - 84, y + 14, 70, 42, g[0]); box(x + 14, y + 14, 70, 42, g[2]); }
}
void flaps(Frame& f, double x, double y, double h) {      // one tape; slats and flaps apart when a drive has failed
    Canvas& v = f.v; Props& p = f.p; const double fd = p.g("surf/flap-deg"), sd = p.g("surf/slat-deg"), want = p.g("surf/flap-want-deg"); const int det = (int)std::lround(p.g("controls/flaps")); std::vector<std::string> nm; { std::string t; for (char c : p.s("cfg/flap-names") + "|") if (c == '|') { nm.push_back(t); t.clear(); } else t += c; }
    const int n = std::max(2, (int)p.g("cfg/flap-detents", 7)); const double top = p.g("cfg/flap-max-deg", 30); const double gap = std::max(std::fabs(p.g("surf/flap-want-deg") - p.g("surf/flap-deg")), std::fabs(p.g("surf/slat-want-deg") - p.g("surf/slat-deg"))); const bool stuck = f.st.since("flapmove", fmt("%.1f %.1f %d", p.g("surf/flap-deg"), p.g("surf/slat-deg"), det), f.t) > 8;      // asked for another position, but nothing moves
    const bool fail = gap > .8 && stuck, up = det == 0 && fd < .1 && sd < .1; const double since = f.st.since("flaps", up ? "u" : "o", f.t); if (up && since > 10 && !fail) return;
    const double flapPos = p.g("surf/flap-pos", fd / top * (n - 1)), slat = p.g("surf/slat-pos"); (void)flapPos;
    // scale: slats take the first part (UP to 1), then the flap angle
    auto Y = [&](double d) { return y + h * clampd(.12 + .88 * d / top, 0, 1); }; const double now = fd > .05 ? Y(fd) : y + h * .12 * (n > 1 && slat > 0 ? clampd(slat, 0, 1) : sd > .1 ? 1 : 0), goal = det == 0 ? y : Y(want > 0 ? want : fd); const bool moving = std::fabs(now - goal) > 4; const Col c = fail ? kAmber : moving ? kMag : kGreen;
    const char* w = "FLAPS"; for (int i = 0; w[i]; i++) v.text(x - 78, y + h / 2 + (i - 2) * 29, std::string(1, w[i]), 22, kCyan, C); v.fillRect(x - 21, y, 42, std::max(0.0, now - y), kWhite.dim(.86)); v.rect(x - 24, y - 3, 48, h + 6, kWhite, 3.4); v.line(x - 34, goal, x + 34, goal, c, 6); v.text(x + 42, goal, det < (int)nm.size() ? nm[(size_t)det] : fmt("%d", det), 28, c); if (p.on("surf/load-relief")) v.text(x - 10, y + h + 30, "LOAD RELIEF", 17, kWhite, C);
}
double fuelTemp(Frame& f) { Props& p = f.p; auto& T = f.st.num["fuel-c"]; auto& w = f.st.num["fuel-t"]; const double tat = p.g("air/tat-c", 15); if (w == 0 || f.t < w || f.t - w > 60) T = std::max(tat, p.g("air/sat-c", 15)) * .5 + 7; else T += (tat - T) * (f.t - w) / 5400; w = f.t; return clampd(T, -45, 49); }
// ---- vertical gauge of the secondary page: scale, pointer, reading beside it
void column(Canvas& v, double x, double y, double h, double val, double lo, double hi, double redLo, double amLo, double amHi, double redHi, int dec, bool left, double boxW) {
    auto Y = [&](double q) { return y + h - clampd((q - lo) / (hi - lo), 0, 1) * h; }; const Col c = (redLo > lo && val <= redLo) || (redHi > 0 && val >= redHi) ? kRed : (amLo > lo && val <= amLo) || (amHi > 0 && val >= amHi) ? kAmber : kWhite; const double s = left ? -1 : 1; v.line(x, y, x, y + h, kWhite, 3.6); if (amLo > lo) v.line(x, Y(redLo), x, Y(amLo), kAmber, 7); if (amHi > 0) v.line(x, Y(amHi), x, Y(redHi > 0 ? redHi : hi), kAmber, 7); if (redLo > lo) v.line(x - 12, Y(redLo), x + 12, Y(redLo), kRed, 6); if (redHi > 0) v.line(x - 12, Y(redHi), x + 12, Y(redHi), kRed, 6);
    const double q = Y(val); v.fill({{x + s * 3, q}, {x + s * 26, q - 12}, {x + s * 26, q + 12}}, c); const double bx = left ? x - 36 - boxW : x + 36; v.fillRect(bx, y + h / 2 - 22, boxW, 44, kBack); v.rect(bx, y + h / 2 - 22, boxW, 44, c, 3); v.num(bx + boxW - 7, y + h / 2, val, dec, 27, c, RT);
}

EngLim engLim(Props& p) {
    switch ((int)p.g("cfg/family", 777)) { case 737: return {104, 950, 925, 105, 13, 140, 155, 725, 9.1, 66361}; case 787: return {108, 1060, 1030, 117.5, 10, 166, 177, 750, 9.4, 192776}; case 747: return {117.5, 960, 925, 112.5, 9.5, 160, 175, 750, 9.4, 285763}; case 767: return {117.5, 960, 925, 112.5, 9.5, 160, 175, 750, 9.1, 145149}; case 757: return {108.8, 850, 795, 100.3, 18, 150, 170, 570, 8.6, 95254}; default: return {110.5, 1090, 1050, 121, 10, 132, 143, 750, 8.6, 251290}; }
}
void thrustMode(Frame& f) {
    Canvas& v = f.v; Props& p = f.p;
    v.text(24, 40, "TAT", 22, kCyan); unitC(v, 88, 38, p.g("air/tat-c"), 27, kWhite);
    { static const char* const nm[4] = {"TO", "CLB", "G/A", "CON"}; std::string m = p.s("b/n1/mode"); if (m.empty()) m = nm[(int)clampd(std::lround(p.g("ap/thr-limit")), 0, 3)]; const double fx = p.g("b/n1/assumed-c"); const bool dto = (m == "TO" || m == "D-TO") && fx > 0; if (dto) m = "D-TO"; v.text(dto ? 340 : 372, 39, m, 30, kGreen, C); if (dto) unitC(v, 398, 39, fx, 27, kGreen); if (p.on("ap/athr-inhibit") || p.on("sys/fctl/at-lim")) v.text(520, 42, "A/T LIM", 18, kWhite, C); }
}
static void thrust(Frame& f) {      // temperature, thrust limit, N1 and exhaust temperature of two engines
    Canvas& v = f.v; Props& p = f.p; const double X[2] = {152, 430};
    thrustMode(f);
    const EngLim q = engLim(p); const double lim = p.g("b/n1/lim"), red = q.n1, eg = q.egt, egA = q.egtC;
    for (int e = 1; e <= 2; e++) {
        const double x = X[e - 1]; const bool st = eng(p, e, "starting") > .5; Dial d; d.size = .93; d.v = eng(p, e, "n1"); d.top = 118; d.red = red; d.ok = p.on("sys/elec/dc", 1); d.bug = lim; if (const double t = p.gs(e == 1 ? "controls/tla-1" : "controls/tla-2"), to = p.g("b/n1/to", 100); eng(p, e, "running") > .5 && t > .02) d.cmd = to * std::pow(clampd(t, .02, 1), .39); const double rv = eng(p, e, "rev-pos"); if (rv > .03) d.over = "REV", d.overCol = rv > .9 ? kGreen : kAmber; else if (lim > 0) d.over = fmt("%.1f", lim); dial(v, d, x, 226, 130, 11, 10, true);
        Dial t; t.size = .93; t.v = eng(p, e, "egt-c"); t.top = eg * 1.08; t.red = st ? q.start : eg; t.amber = st ? 0 : egA; t.dec = 0; t.ok = d.ok; dial(v, t, x, 518, 118, 0, 100, false); if (failed(p, e) && p.g("pos/ra-ft") > 50) { v.fillRect(x - 84, 542, 84, 60, kBack); v.text(x - 42, 556, "ENG", 21, kAmber, C); v.text(x - 42, 586, "FAIL", 21, kAmber, C); }
    }
    v.text(291, 330, "N1", 26, kCyan, C); v.text(291, 614, "EGT", 26, kCyan, C);
}
static void second(Frame& f, double y0) {      // the secondary instruments as digits
    struct R { const char* n; const char* key; double s; int d; }; const R q[6] = {{"N2", "n2", 1, 1}, {"FF", "ff-kgph", lb(f.p) / 1000, 1}, {"OIL PRESS", "oil-press-psi", 1, 0}, {"OIL TEMP", "oil-temp-c", 1, 0}, {"OIL QTY", "oil-qty", 1, 0}, {"VIB", "vib", 1, 1}}; for (int i = 0; i < 6; i++) { const double y = y0 + i * 54; f.v.text(291, y, q[i].n, 20, kCyan, C); for (int e = 1; e <= 2; e++) { const double z = eng(f.p, e, q[i].key), oil = engLim(f.p).oilP; const bool run = eng(f.p, e, "n2") > 50; const Col c = i == 2 && run && z < oil ? kRed : (i == 2 && run && z < oil + 9) || (i == 3 && z > engLim(f.p).oilT) || (i == 4 && z < 4) || (i == 5 && z > 4) ? kAmber : kWhite; f.v.num(e == 1 ? 170 : 520, y, z * q[i].s, q[i].d, 28, c, RT); } }
}
void cabin(Frame& f, double y0) {      // pressure cabin and landing altitude
    Canvas& v = f.v; Props& p = f.p; auto num = [&](double x, double y, double n, Col c = kWhite) { v.num(x, y, n, 0, 27, c, RT); }; const double ca = p.g("sys/press/cabin-alt-ft"), dp = p.g("sys/press/diff-psi"), mx = engLim(p).diff, la = p.g("sys/press/ldg-elev-ft"); const bool man = p.on("sys/press/ldg-man");
    const Col cc = ca > 10000 ? kRed : ca > 8500 ? kAmber : kWhite; v.text(24, y0 + 2, "CAB ALT", 20, kCyan); num(330, y0, std::round(ca / 100) * 100 + 0.0, cc); v.text(362, y0 + 2, "RATE", 20, kCyan); num(560, y0, std::round(p.g("sys/press/cabin-vs-fpm") / 50) * 50 + 0.0); v.text(24, y0 + 72, "\u0394P", 23, kCyan); v.num(330, y0 + 70, dp, 1, 27, dp > mx + .4 ? kRed : dp > mx ? kAmber : kWhite, RT); v.text(24, y0 + 142, "LDG ALT", 20, kCyan); num(330, y0 + 140, std::round(la / 10) * 10 + 0.0); v.text(362, y0 + 142, man ? "MAN" : "AUTO", 20, man ? kWhite : kGreen);
}
static void iceMemo(Frame& f, double y) { Props& p = f.p; bool e = false; for (int i = 1; i <= nEng(p); i++) e |= iceOn(p, i); const bool w = iceOn(p, 0); if (e || w) f.v.text(24, y, std::string("ANTI-ICE") + (e ? " EAI" : "") + (w ? " WAI" : ""), 20, kGreen); }
static void fuel(Frame& f, double y);
void eicas(Frame& f, bool compact) {
    Canvas& v = f.v; Props& p = f.p; thrust(f); messages(f, 606, 40, 412, 11);
    if (const int hid = (int)p.g("ecam/hidden"); hid > 0 && f.st.since("hid", fmt("%d", hid), f.t) < 8) v.text(1012, 420, "RECALL", 17, kWhite, RT); if (p.on("b/status-cue")) v.text(606, 420, "STATUS", 22, kCyan);
    v.line(24, 656, 566, 656, kGrey.dim(.5), 2); 
    if (compact) second(f, 692);      // the lower unit is not available and the values are needed
    else {      // bleed duct pressure and cabin
        for (int e = 1; e <= 2; e++) { const double d = p.g(e == 1 ? "sys/bleed/duct-l-psi" : "sys/bleed/duct-r-psi"); v.num(e == 1 ? 330 : 450, 704, d, 0, 27, d < 11 && (eng(p, e, "running") > .5 || !ground(p)) ? kAmber : kWhite, RT); } v.text(24, 706, "DUCT PRESS", 20, kCyan); v.text(462, 708, "PSI", 16, kCyan); cabin(f, 774); iceMemo(f, 986);
    }
    v.line(600, 448, 1000, 448, kGrey.dim(.5), 2); gearBox(f, 700, 580); flaps(f, 900, 492, 232);
    // fuel: total, or each tank when something is wrong or fuel is being dumped
    fuel(f, 806);
}
static void fuel(Frame& f, double y) {
    Canvas& v = f.v; Props& p = f.p; const double k = lb(p);
    { const double l = p.g("fuel/left-kg") * k / 1000, r = p.g("fuel/right-kg") * k / 1000, c = p.g("fuel/centre-kg") * k / 1000, jet = p.g("sys/fuel/jett-kgps"); const bool each = p.on("sys/fuel/low") || p.on("b/lt/fuel-imbal") || p.on("b/lt/fuel-low") || jet > 0; v.line(600, y - 30, 1000, y - 30, kGrey.dim(.5), 2);
      if (each) { const Col a = p.on("sys/fuel/low") || p.on("b/lt/fuel-low") ? kAmber : kWhite; v.text(800, y, "FUEL QTY", 20, kCyan, C); v.num(700, y + 44, l, 1, 27, a, RT); v.num(850, y + 44, c, 1, 27, kWhite, RT); v.num(1000, y + 44, r, 1, 27, a, RT); if (jet > 0) { v.text(606, y + 92, "TO REMAIN", 19, kMag); v.num(1000, y + 90, p.g("b/fuel/remain-kg", engLim(p).mlw - p.g("mass/gross-kg") + p.g("fuel/total-kg")) * k / 1000, 1, 27, kMag, RT); } }
      v.text(606, y + 140, "TOTAL FUEL", 20, kCyan); v.num(1000, y + 138, p.g("fuel/total-kg") * k / 1000, 1, 30, kWhite, RT); v.text(1000, y + 172, p.on("cfg/lbs") ? "LBS X 1000" : "KGS X 1000", 14, kCyan, RT); v.text(606, y + 194, "TEMP", 18, kCyan); unitC(v, 690, y + 192, fuelTemp(f), 23, kWhite); }
}

// 787: half of a wide display, 1024 x 1280. Everything on one page; the secondary instruments come and go with the ENG key or by themselves
void eicas787(Frame& f, bool second_) {
    Canvas& v = f.v; Props& p = f.p; thrust(f); messages(f, 606, 40, 412, 18); if (const int hid = (int)p.g("ecam/hidden"); hid > 0 && f.st.since("hid", fmt("%d", hid), f.t) < 8) v.text(1012, 662, "RECALL", 17, kWhite, RT); if (p.on("b/status-cue")) v.text(606, 662, "STATUS", 22, kCyan);
    v.line(24, 656, 566, 656, kGrey.dim(.5), 2); if (second_) second(f, 696); v.line(24, 1010, 566, 1010, kGrey.dim(.5), 2); cabin(f, 1060); iceMemo(f, 988); v.line(600, 690, 1000, 690, kGrey.dim(.5), 2); gearBox(f, 700, 824); flaps(f, 900, 738, 236); fuel(f, 1056);
}

void engines2(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const double k = lb(p) / 1000, X[2] = {252, 772}; const EngLim q = engLim(p); const double lo = q.oilP; for (int e = 1; e <= 2; e++) {
        const double x = X[e - 1], n2 = eng(p, e, "n2"); const bool left = e == 1, run = n2 > 50; Dial d; d.v = n2; d.top = 125; d.red = q.n2; dial(v, d, x, 176, 128, 12, 10, true); if (const double fo = (eng(p, e, "starting") > .5 ? 15.0 : 0.0); fo > 0 && eng(p, e, "starting") > .5) { const Pt a = polar(x, 176, 124, 90 + fo / 125 * 210), b = polar(x, 176, 150, 90 + fo / 125 * 210); v.line(a.x, a.y, b.x, b.y, kMag, 6); }
        const double ff = eng(p, e, "ff-kgph") * k; v.rect(x - 64, 330, 130, 50, kWhite, 3); v.num(x + 56, 355, ff, 1, 29, kWhite, RT); const double cx = left ? 372 : 652; const double op = eng(p, e, "oil-press-psi"), ot = std::max(0.0, eng(p, e, "oil-temp-c")), oq = eng(p, e, "oil-qty"), vb = eng(p, e, "vib"); column(v, cx, 428, 118, op, 0, 100, run ? lo : 0, run ? lo + 9 : 0, 0, 0, 0, left, 88); column(v, cx, 584, 118, ot, 0, 160, 0, 0, q.oilT, q.oilTr, 0, left, 88); { const Col c = oq < 4 ? kAmber : kWhite; v.rect(cx + (left ? -124 : 36), 738, 88, 46, c, 3); v.num(cx + (left ? -43 : 117), 761, oq, 0, 27, c, RT); } column(v, cx, 830, 118, vb, 0, 5, 0, 0, 4, 0, 1, left, 88);
        if (p.gs("sys/bleed/start-valve-" + std::to_string(e)) > .5) v.text(x, 24, "START", 18, kGreen, C); }
    v.text(512, 262, "N2", 25, kCyan, C); v.text(512, 356, "FF", 25, kCyan, C); v.text(512, 388, p.on("cfg/lbs") ? "LBS X 1000" : "KGS X 1000", 13, kCyan, C); v.text(512, 474, "OIL", 22, kCyan, C); v.text(512, 504, "PRESS", 22, kCyan, C); v.text(512, 630, "OIL", 22, kCyan, C); v.text(512, 660, "TEMP", 22, kCyan, C); v.text(512, 762, "OIL QTY", 22, kCyan, C); v.text(512, 878, "VIB", 22, kCyan, C); v.text(512, 906, "FAN", 15, kCyan, C);
}
} // namespace av::boeing
