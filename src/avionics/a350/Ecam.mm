#include "A350.h"
#include <algorithm>
namespace av::a350 {
namespace {
bool gnd(Frame& f) { return f.p.on("gear/left/wow") || f.p.on("gear/right/wow"); }
double g_clbThr = 87, g_midThr = 95;     // climb rating and FLEX / MCT rating in per cent of the take-off thrust, from the engines
double tlaThr(double tla) { return interp(tla, {{-1, 60}, {-0.3, 5}, {0, 3}, {.7, g_clbThr}, {.85, std::max(g_midThr, g_clbThr)}, {1, 100}}); }
double tla(Frame& f, int e) { return f.p.gs("controls/tla-" + std::to_string(e)); }
double E(Frame& f, int e, const char* k, double d = 0) { return f.p.gs("eng/" + std::to_string(e) + "/" + k, d); }

void thrDial(Frame& f, int e, double cx, double cy) {
    Canvas& v = f.v; const double R = 60, a0 = -117, a1 = 90; bool pwr = E(f, e, "fadec", 1) > .5; auto A = [&](double x) { return a0 + clampd(x, 0, 104) / 100 * (a1 - a0); };
    double thr = clampd(E(f, e, "thr"), 0, 110), rev = E(f, e, "rev-pos"); double t = tla(f, e); bool fail = !E(f, e, "running", 1) && !gnd(f);
    if (!pwr) { v.arc(cx, cy, R, a0, a1 + 8, kWhite, 2.6); v.textHalo(cx, cy, "XX", 21, kAmber, C); return; }
    if (rev < .05) { double idle = 3, mx = tlaThr(1.0); v.sector(cx, cy, R - 1, A(idle), A(mx), rgb(0x6A727A)); v.fillRect(cx - 1, cy, 0, 0, kBack); }
    v.arc(cx, cy, R, a0, a1 + 8, fail ? kAmber : kWhite, 2.8); for (int i = 0; i <= 10; i++) { Pt p = polar(cx, cy, R, A(i * 10)), q = polar(cx, cy, R - (i % 5 ? 7 : 12), A(i * 10)); v.line(p.x, p.y, q.x, q.y, kWhite, i % 5 ? 2 : 2.6); }
    for (int i : {0, 5, 10}) { Pt q = polar(cx, cy, R - 21, A(i * 10) + (i == 0 ? 3 : i == 10 ? -6 : 0)); v.textHalo(q.x, q.y, fmt("%d", i), 12.5, kWhite, C, 3); }
    { Pt p = polar(cx, cy, R, A(100)), q = polar(cx, cy, R + 13, A(100)); v.line(p.x, p.y, q.x, q.y, kAmber, 4); }
    // thrust lever position (cyan donut), command arc
    double cmd = E(f, e, "thr-cmd", tlaThr(t)); if (t >= 0) { double at = A(tlaThr(t)); Pt p = polar(cx, cy, R + 7, at); v.disc(p.x, p.y, 7.5, kBack); v.circle(p.x, p.y, 6, kCyan, 3.2); } else { double at = A(-t * 60); Pt p = polar(cx, cy, R + 7, at); v.circle(p.x, p.y, 6, kCyan, 3.2); }
    if (std::fabs(cmd - thr) > 3 && rev < .05 && f.p.on("ap/athr-active")) { double s = cmd > thr ? 1 : -1; for (int k = 0; k < 4; k++) { double q = A(thr + (cmd - thr) * (k + 1) / 4); v.arc(cx, cy, 22 + k * 8, std::min(A(thr), q), std::max(A(thr), q), kGreen, 1.8); } (void)s; }
    double an = A(thr); Pt p0 = polar(cx, cy, 5, an), p1 = polar(cx, cy, R + 9, an); v.line(p0.x, p0.y, p1.x, p1.y, fail ? kAmber : kGreen, 4.6);
    v.fillRect(cx + 3, cy + 12, 66, 27, kBack); v.rect(cx + 3, cy + 12, 66, 27, kGrey, 2.2); if (fail) v.text(cx + 36, cy + 26, "XX", 16, kAmber, C); else v.num(cx + 65, cy + 26, thr, 1, 17, kGreen, RT);
    if (rev > .05) { v.fillRect(cx - 30, cy - 34, 48, 24, kBack); v.rect(cx - 30, cy - 34, 48, 24, kGrey, 2); v.text(cx - 6, cy - 22, "REV", 15, rev > .97 ? kGreen : kAmber, C); }
}
void egtDial(Frame& f, int e, double cx, double cy) {
    Canvas& v = f.v; const double R = 56; double egt = E(f, e, "egt-c"), mx = 1200; auto A = [&](double x) { return -90 + clampd(x, 0, mx) / mx * 180; }; bool pwr = E(f, e, "fadec", 1) > .5;
    v.arc(cx, cy, R, -90, 90, kWhite, 2.8); v.arc(cx, cy, R + 3, A(1050), 90, kRed, 6); v.line(cx - R, cy, cx - R + 11, cy, kWhite, 2.4); v.line(cx, cy - R, cx, cy - R + 11, kWhite, 2.4);
    if (!pwr) { v.textHalo(cx, cy - 12, "XX", 19, kAmber, C); return; }
    double lim = gnd(f) && E(f, e, "starting") ? 850 : 1000; { Pt p = polar(cx, cy, R - 1, A(lim)), q = polar(cx, cy, R + 14, A(lim)); v.line(p.x, p.y, q.x, q.y, kAmber, 4.6); }
    Col k = egt > 1050 ? kRed : egt > 1000 ? kAmber : kGreen; Pt p0 = polar(cx, cy, 20, A(egt)), p1 = polar(cx, cy, R + 8, A(egt)); v.line(p0.x, p0.y, p1.x, p1.y, k, 4.6);
    v.fillRect(cx - 31, cy - 19, 62, 24, kBack); v.text(cx, cy - 7, fmt("%.0f", std::round(egt / 5) * 5), 17, k, C);
}
} // namespace

int g_engines = 2;
Col colorByName(const std::string& n) { if (n == "RED") return kRed; if (n == "AMBER") return kAmber; if (n == "GREEN") return kGreen; if (n == "CYAN") return kCyan; if (n == "MAGENTA") return kMag; if (n == "YELLOW") return kYellow; if (n == "GREY") return kGrey; return kWhite; }

void ecamStatic(Canvas& v) {
    // left half separators, permanent-data grid
    v.line(0, 187, 632, 187, kGrey, 2.6); v.line(0, 727, 632, 727, kGrey, 2.6); v.line(210, 727, 210, 797, kGrey, 2.6); v.line(412, 727, 412, 797, kGrey, 2.6);
    v.fillRect(634, 0, 6, 800, rgb(0x3B4148)); v.fillRect(636, 0, 2, 800, rgb(0x747D86));
    v.line(644, 187, 1280, 187, kGrey, 2.6);
    if (g_engines == 4) { v.text(312, 72, "THR", 13.5, kWhite, C); v.text(312, 89, "%", 12, kCyan, C); v.text(312, 116, "N1", 13.5, kWhite, C); v.text(332, 117, "%", 11.5, kCyan); v.text(312, 154, "EGT", 13.5, kWhite, C); v.text(312, 171, "°C", 11.5, kCyan, C); }
    else { v.text(312, 116, "THR", 14.5, kWhite, C); v.text(312, 136, "%", 13, kCyan, C); v.text(312, 157, "N1", 14.5, kWhite, C); v.text(312, 175, "%", 12, kCyan, C);
    v.text(86, 171, "EGT", 14, kWhite, C); v.text(113, 172, "°C", 12, kCyan); v.text(538, 171, "EGT", 14, kWhite, C); v.text(565, 172, "°C", 12, kCyan); }
    v.text(10, 745, "TAT", 14, kWhite); v.text(10, 766, "SAT", 14, kWhite); v.text(10, 787, "ISA", 14, kWhite); for (int i = 0; i < 3; i++) v.text(166, 745 + i * 21, "°C", 12.5, kCyan);
    v.text(422, 745, "GW", 14, kWhite); v.text(422, 766, "GWCG", 14, kWhite); v.text(422, 787, "FOB", 14, kWhite); v.text(594, 745, "KG", 12.5, kCyan); v.text(594, 766, "%", 12.5, kCyan); v.text(594, 787, "KG", 12.5, kCyan);
}

void ewd(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const int ne = nEng(p); bool pwr = false; double t = -2, tMin = 2, thMax = 0; for (int e = 1; e <= ne; e++) { pwr |= E(f, e, "fadec", 1) > .5; t = std::max(t, tla(f, e)); tMin = std::min(tMin, tla(f, e)); thMax = std::max(thMax, E(f, e, "thr")); }
    // thrust rating
    bool g = gnd(f); std::string mode = t < -.05 ? "MREV" : t > .87 ? "TOGA" : t > .72 ? (p.on("fms/flex") ? "FLX" : g ? "TOGA" : "MCT") : (g && p.g("vel/ias-kt") < 60) ? (p.on("fms/flex") ? "FLX" : "TOGA") : "CLB"; if (f.st.phase == LIFTOFF && t > .72) mode = "TOGA"; if (engOut(p) && !g && t < .87) mode = "MCT";
    g_clbThr = p.g("eng/thr-clb", 87.1); g_midThr = p.on("fms/flex") && (g || f.st.phase == LIFTOFF) ? p.g("eng/thr-flx", 95) : p.g("eng/thr-mct", 95.2); double lim = p.g("eng/thr-limit", mode == "TOGA" ? 100 : mode == "MREV" ? 60 : mode == "CLB" ? g_clbThr : mode == "FLX" ? p.g("eng/thr-flx", 95) : p.g("eng/thr-mct", 95.2)); if (pwr) { v.text(300, 19, mode, 17, kCyan, RT); v.num(372, 19, lim, 1, 17, kGreen, RT); v.text(376, 20, "%", 14, kCyan); if (mode == "FLX") { v.text(400, 19, fmt("%.0f", p.g("fms/flex-temp", 52)), 16, kGreen); v.text(428, 20, "°C", 12.5, kCyan); } }
    double y = 17; if (ne == 4) { std::string s = p.on("sys/packs", 1) ? "PACKS" : ""; if (p.on("controls/anti-ice-eng")) s += s.empty() ? "NAI" : "/NAI"; if (p.on("controls/anti-ice-wing")) s += s.empty() ? "WAI" : "/WAI"; v.text(630, 9, s, 11.5, kGreen, RT); } else { if (p.on("sys/packs", 1)) { v.text(628, y, "PACKS", 14, kGreen, RT); y += 20; } if (p.on("controls/anti-ice-eng")) { v.text(628, y, "NAI", 14, kGreen, RT); y += 20; } if (p.on("controls/anti-ice-wing")) v.text(628, y, "WAI", 14, kGreen, RT); }
    bool idle = pwr && !g && t < .05 && thMax < 12; if (!idle && pwr && !g && p.on("ap/athr-active") && thMax < 10) idle = true; if (idle) v.text(312, ne == 4 ? 46 : 52, "IDLE", ne == 4 ? 16 : 18, kGreen, C);
    if (ne == 4) { static const double X4[4] = {62, 188, 436, 562}; for (int e = 1; e <= 4; e++) { const double x = X4[e - 1]; auto at = [&](void (*d)(Frame&, int, double, double), double y, double k) { v.push(); v.move(x, y); v.scale(k, k); d(f, e, 0, 0); v.pop(); }; at(thrDial, 66, .72); at(egtDial, 178, .60); const double n1 = E(f, e, "n1"); if (E(f, e, "fadec", 1) > .5) v.num(x + 30, 117, n1, 1, 16.5, n1 > 104 ? kRed : (!E(f, e, "running", 1) && !g) ? kAmber : kGreen, RT); else v.text(x + 26, 117, "XX", 15.5, kAmber, RT); } }
    double cx[2] = {216, 420}; for (int e = 1; e <= 2 && ne == 2; e++) { thrDial(f, e, cx[e - 1], 92); egtDial(f, e, e == 1 ? 94 : 546, 146);
        double n1 = E(f, e, "n1"); double nx = e == 1 ? 262 : 414; if (E(f, e, "fadec", 1) > .5) v.num(nx, 163, n1, 1, 18, n1 > 104 ? kRed : (!E(f, e, "running", 1) && !g) ? kAmber : kGreen, RT); else v.text(nx, 163, "XX", 17, kAmber, RT); }
    if (ne == 2) { v.poly({{270, 160}, {288, 160}}, kWhite, 2.2); v.poly({{336, 160}, {350, 160}}, kWhite, 2.2); }
    if (f.p.on("warn/alpha-floor")) v.text(312, 20 + 32, "A.FLOOR", 17, kGreen, C);
    // permanent data
    bool ad = p.on("sys/adirs", 1); auto tmp = [&](double yy, double x, bool ok) { if (std::fabs(x) < .5) x = 0; if (ok) v.text(158, yy, fmt(x == 0 ? "%.0f" : "%+.0f", x), 15.5, kGreen, RT); else v.text(158, yy, "XX", 15, kAmber, RT); };
    tmp(745, p.g("air/tat-c"), ad); tmp(766, p.g("air/sat-c"), ad); tmp(787, p.g("air/isa-dev-c"), ad);
    double el = f.st.elapsed; v.text(222, 745, "FLT", 13.5, kWhite); v.text(300, 745, fmt("%02d:%02d", (int)(el / 3600), (int)(el / 60) % 60), 15, kGreen); double nz = p.g("acc/nz", 1); bool gl = nz > 1.4 || nz < .7; f.st.phaseT = gl ? f.t : f.st.phaseT; if (f.t - f.st.phaseT < 5 && f.t > 6 && !g) { v.text(372, 745, fmt("G%+.1f", nz), 13, kAmber); }
    double u = p.g("sim/time-utc-s"); v.text(338, 776, fmt("%02d:%02d", (int)(u / 3600) % 24, (int)(u / 60) % 60), 25, kGreen, RT); v.text(340, 779, fmt(":%02d", (int)std::fmod(u, 60)), 18, kGreen); v.text(222, 788, "", 12, kWhite);
    double gw = p.g("mass/gross-kg"), fob = p.g("fuel/total-kg"); if (gw > 0) { v.text(588, 745, fmt("%.0f", std::round(gw / 100) * 100), 15.5, kGreen, RT); v.num(588, 766, p.g("mass/cg-pct-mac"), 1, 15.5, kGreen, RT); } else { v.text(588, 745, "------", 15, kCyan, RT); v.text(588, 766, "--.-", 15, kCyan, RT); }
    v.text(588, 787, fmt("%.0f", std::round(fob / 20) * 20), 15.5, fob < 2500 ? kAmber : kGreen, RT);
}

void wd(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const double S = 15.5, LH = 25; bool g = gnd(f);
    // ATC mailbox
    v.poly({{84, 2}, {84, 170}, {494, 170}, {494, 2}}, kGrey, 2.4); v.line(84, 144, 494, 144, kGrey, 2.2); std::string mb = p.s("atc/mailbox"); if (!mb.empty()) { double y = 20; size_t i = 0; while (i <= mb.size()) { size_t e = mb.find('\n', i); if (e == std::string::npos) e = mb.size(); v.text(96, y, mb.substr(i, e - i), 14.5, kWhite); y += 23; i = e + 1; } if (p.on("atc/msg-pending")) { if (f.flash()) v.rect(88, 5, 402, 136, kCyan, 2.4); v.text(96, 157, "ATC MSG: WILCO", 13, kCyan); } else v.text(484, 157, "CLOSE", 13, kCyan, RT); } else if (f.st.phase >= 1 && p.on("sys/datalink", 1)) v.text(96, 157, "", 13, kGreen);

    std::vector<std::pair<Col, std::string>> left, memo; bool alert = false, busTo = false, busLdg = false, inBlock = false;
    for (int i = 0; i < 20; i++) { std::string s = p.s("ecam/line/" + std::to_string(i)); if (s.empty()) continue; size_t b = s.find('|'); std::string cn = b == std::string::npos ? "WHITE" : s.substr(0, b), tx = b == std::string::npos ? s : s.substr(b + 1); Col k = colorByName(cn);
        // the systems model publishes the T.O / LDG memo as a header plus indented lines: it only triggers the memo drawn below
        if (cn == "GREEN" && (tx == "T.O" || tx == "LDG")) { (tx == "LDG" ? busLdg : busTo) = true; inBlock = true; continue; }
        if (inBlock && (cn == "GREEN" || cn == "CYAN") && tx.rfind("  ", 0) == 0) continue; inBlock = false;
        if (tx == "PARK BRK") tx = "PARK BRK ON"; else if (tx == "LDG LT ON") tx = "LDG LT";
        bool mm = cn == "GREEN" || (cn == "WHITE" && tx[0] != ' ' ); if (cn == "RED" || cn == "AMBER") alert = true; if (mm && (!alert || cn == "GREEN")) memo.push_back({k, tx}); else left.push_back({k, tx}); }
    auto add = [&](bool c, const char* s, Col k = kGreen) { if (!c) return; for (auto& m : memo) if (m.second == s) return; memo.push_back({k, s}); };
    double ra = p.g("pos/ra-ft"), ias = p.g("vel/ias-kt"); bool eng = anyEng(p, "running"); int ph = f.st.phase;
    add(p.on("controls/parking-brake"), "PARK BRK ON"); add(p.on("controls/spoilers-armed") && ph != TAKEOFF && !g, "GND SPLRs ARMED"); add(p.on("sys/apu/running") || p.g("sys/apu/n") > 95, "APU AVAIL"); add(p.on("sys/signs/belts", 1), "SEAT BELTS"); add(p.on("sys/signs/mobile", 1), "NO MOBILE"); add(p.on("controls/anti-ice-eng"), "ENG A-ICE"); add(p.on("controls/anti-ice-wing"), "WING A-ICE");
    add(p.on("controls/light-landing") && !g, "LDG LT"); add(!p.on("controls/light-strobe") && !g, "STROBE LT OFF"); add(p.g("controls/speedbrake") > .02 && !g, "SPEED BRK", p.g("eng/1/thr") > 30 ? kAmber : kGreen); add(g && !p.on("sys/adirs", 1), "IR NOT ALIGNED", kAmber); add(p.on("sys/oxygen/crew-low"), "CREW OXY LOW", kAmber); add(p.on("sys/hyd/ptu"), "HYD PTU");

    // checklists called with C/L MENU or ABN PROC on the ECAM control panel
    if (const int cm = (int)p.g("ecam/cl/mode"); cm > 0) {
        const bool list = cm == 2 || cm == 4; const int n = (int)p.g("ecam/cl/n"), cur = (int)p.g("ecam/cl/cursor"); const Col th = cm > 2 ? kAmber : kGreen; double y = 208; const std::string ti = p.s("ecam/cl/title"); v.text(12, y, ti, S + .5, th); v.line(12, y + 12, 12 + v.textWidth(ti, S + .5), y + 12, th, 2.2); y += LH + 4; const int top = std::max(0, cur - 12);
        for (int i = top; i <= n && y < 590; i++) { if (i == n && !list) break; const bool act = i == cur; if (i == n) { const bool dn = p.on("ecam/cl/done"); v.text(48, y, dn ? "C/L COMPLETE" : "STOP C/L", S, act ? kCyan : dn ? kGreen : kWhite); if (act) v.rect(18, y - 13, 468, 26, kWhite, 2.2); y += LH; break; }
            const std::string q = "ecam/cl/" + std::to_string(i) + "/", tx = p.s(q + "text"), ac = p.s(q + "act"); const bool dn = p.gs(q + "done") > .5; const Col k = dn ? kGreen : list ? kCyan : kWhite; if (list) { v.rect(24, y - 7, 14, 14, k, 2.2); if (dn) v.poly({{26, y}, {30, y + 5}, {37, y - 6}}, kGreen, 2.6); const double wa = v.textWidth(tx, S), wb = v.textWidth(ac, S), cw = S * kAdv; v.text(48, y, tx, S, k); v.text(470 - wb, y, ac, S, k); std::string dots((size_t)std::max(1.0, (470 - wb - 48 - wa) / cw), '.'); v.text(48 + wa, y, dots, S, k); } else { v.text(48, y, tx, S, k); if (dn) v.poly({{26, y}, {30, y + 5}, {37, y - 6}}, kGreen, 2.6); }
            if (act) v.rect(18, y - 13, 468, 26, kWhite, 2.2); y += LH; }
        if (n - top > 15) v.fill({{306, 592}, {326, 592}, {316, 604}}, kGreen); v.line(0, 610, 634, 610, kGrey, 2.2); int i = 0; for (auto& l : left) if (l.first.r > .9 && l.second[0] != ' ' && i < 3) { v.text(12, 630 + i * LH, l.second, S, l.first); i++; } for (auto& m : memo) { if (i >= 6) break; v.text(330, 630 + (i % 6) * LH, m.second, S, m.first); i++; } return; }
    // T.O / LDG memos
    double y = 208; bool toMemo = left.empty() && !alert && (busTo || (g && eng && ias < 80 && p.g("vel/gs-kt") < 90 && ph <= TAKEOFF && ph >= ENG_START)), ldg = !toMemo && left.empty() && !alert && (busLdg || (!g && ra < 2000 && (ph == FINAL || p.on("controls/gear")) && ph != LIFTOFF));
    if (toMemo || ldg) { struct R1 { const char* t; bool ok; const char* done; const char* act; }; std::vector<R1> r; bool armed = p.on("controls/spoilers-armed"); int fl = (int)p.g("controls/flaps");
        if (toMemo) { v.text(12, y, "T.O", S, kGreen); v.line(12, y + 11, 50, y + 11, kGreen, 2); r = {{"A-BRK", p.g("controls/autobrake") >= 3 && p.on("controls/autobrake-arm", 1), "RTO", "RTO"}, {"SEAT BELTS", p.on("sys/signs/belts", 1), "ON", "ON"}, {"GND SPLRs", armed, "ARM", "ARM"}, {"FLAPS", fl >= 1 && fl <= 3, "T.O", "T.O"}, {"T.O CONFIG", p.on("ecam/to-config-ok", 0) || p.g("controls/autobrake") >= 3, "NORMAL", "TEST"}}; }
        else { v.text(12, y, "LDG", S, kGreen); v.line(12, y + 11, 50, y + 11, kGreen, 2); r = {{"SEAT BELTS", p.on("sys/signs/belts", 1), "ON", "ON"}, {"L/G", p.g("gear/left/pos") > .99, "DOWN", "DOWN"}, {"GND SPLRs", armed, "ARM", "ARM"}, {"FLAPS", fl >= 4, "FULL", "FULL"}}; }
        for (auto& a : r) { std::string nm = a.t; double x = 66; Col k = a.ok ? kGreen : kCyan; if (a.ok) v.text(x, y, nm + " " + a.done, S, kGreen); else { v.text(x, y, nm, S, kCyan); double w = v.textWidth(nm, S); double xe = 66 + 15 * S * kAdv; std::string dots; int n = std::max(0, (int)((xe - x - w) / (S * kAdv))); for (int i = 0; i < n; i++) dots += "."; v.text(x + w, y, dots + a.act, S, k); } y += LH; }
        y += 4; }
    // procedures
    if (!left.empty()) { y = 208; bool first = true; double yBox = -1; size_t shown = 0;
        // the crew ticks lines that the aircraft cannot sense; UP and DOWN move the box; MORE shows the rest of a long procedure
        std::vector<std::string> open; { std::map<std::string, bool> keep; std::string head; for (auto& l : left) { if (l.first.r > .95 && l.first.b < .2) head = l.second; else if (l.first.r < .3 && l.first.b > .9) { const std::string k = head + l.second; if (f.st.ticked.count(k)) keep[k] = true; else open.push_back(k); } } f.st.ticked = keep; } const double ts = p.g("ecam/alert-tick"), ms = p.g("ecam/alert-move"); if (f.st.tickSeq < 0 || f.st.tickSeq > ts) f.st.tickSeq = ts, f.st.moveSeq = ms; if (ms != f.st.moveSeq) { f.st.cursor += ms > f.st.moveSeq ? 1 : -1; f.st.moveSeq = ms; } f.st.cursor = std::max(0, std::min((int)open.size() - 1, f.st.cursor)); if (ts != f.st.tickSeq) { f.st.tickSeq = ts; if (!open.empty()) { f.st.ticked[open[(size_t)f.st.cursor]] = true; open.erase(open.begin() + f.st.cursor); f.st.cursor = std::max(0, std::min((int)open.size() - 1, f.st.cursor)); } }
        const std::string here = open.empty() ? "" : open[(size_t)f.st.cursor]; std::string head; size_t skip = p.on("ecam/more-on") && left.size() > 15 ? 13 : 0; for (auto& l : left) { if (l.first.r > .95 && l.first.b < .2) head = l.second; if (shown < skip) { shown++; continue; } if (y > 572) break; shown++; bool title = l.first.r > .95 && l.first.b < .2; bool cy = l.first.r < .3 && l.first.b > .9; std::string tx = l.second; if (title && l.first.g < .8) { if (!first) y += 8; size_t sp = tx.find("  "); (void)sp; v.text(12, y, tx, S + .5, l.first); v.line(12, y + 12, 12 + v.textWidth(tx, S + .5), y + 12, l.first, 2.2); }
            else if (cy) { size_t q = tx.find_first_not_of(" -"); tx = q == std::string::npos ? tx : tx.substr(q); const std::string key = head + l.second; const bool tk = f.st.ticked.count(key) > 0; const Col kc = tk ? kGreen : kCyan; v.rect(24, y - 7, 14, 14, kc, 2.2); if (tk) v.poly({{26, y}, {30, y + 5}, {37, y - 6}}, kGreen, 2.6); size_t d = tx.find(".."); size_t d2 = d == std::string::npos ? d : std::min(tx.find_first_not_of('.', d), tx.size()) - 1; double x0 = 48, xe = 470; if (d != std::string::npos && d2 > d) { std::string a = tx.substr(0, d), b = tx.substr(d2 + 1); while (!a.empty() && a.back() == ' ') a.pop_back(); while (!b.empty() && b[0] == ' ') b.erase(0, 1); double wa = v.textWidth(a, S), wb = v.textWidth(b, S), cw = S * kAdv; v.text(x0, y, a, S, kc); v.text(xe - wb, y, b, S, kc); std::string dots((size_t)std::max(1.0, (xe - wb - x0 - wa) / cw), '.'); v.text(x0 + wa, y, dots, S, kc); } else v.text(x0, y, tx, S, kc); if (key == here) yBox = y; }
            else v.text(24, y, tx, S, l.first); y += title ? LH + 4 : LH; first = false; }
        if (yBox > 0) { v.rect(18, yBox - 13, 468, 26, kWhite, 2.2); v.text(26, y + 4, "", S, kWhite); }
        y += 6; if (shown < left.size()) { v.fill({{306, 588}, {326, 588}, {316, 602}}, kGreen); y = 600; } else { v.text(486, y, "CLEAR", S, kCyan, RT); y += LH; } }
    // limitations
    std::string law = p.s("fbw/law"); std::vector<std::string> lim; if (!law.empty() && law != "NORMAL") lim.push_back("SPD MAX : " + (p.s("cfg/altn-max").empty() ? std::string("310/.82") : p.s("cfg/altn-max"))); const int asap = (int)p.g("ecam/land-asap"); if (asap) lim.push_back("LAND ASAP");
    if (!lim.empty() && y < 604 - 25.0 * (lim.size() + 2)) { y = std::max(y + 6, 420.0); v.line(0, y - 16, 634, y - 16, kGrey, 2); v.text(12, y, "LIMITATIONS", 14, kWhite); y += LH; v.text(24, y, "ALL PHASES", 13, kWhite); v.text(330, y, "APPR & LDG", 13, kWhite); y += LH; for (auto& s : lim) { v.text(24, y, s, S, s == "LAND ASAP" ? (asap > 1 ? kRed : kAmber) : kCyan); y += LH; } if (!law.empty() && law != "NORMAL") v.text(330, y - LH * (double)lim.size(), "FOR LDG : USE FLAP 3", S, kCyan); }
    // memos, right column / bottom zone
    double mx = left.empty() ? 356 : 356, my = left.empty() ? 208 : 0; if (!left.empty()) { v.line(0, 610, 634, 610, kGrey, 2.2); my = 630; int i = 0; for (auto& m : memo) { v.text(i % 2 ? 330 : 12, my + (i / 2) * LH, m.second, S, m.first); if (++i >= 8) break; } }
    else for (size_t i = 0; i < memo.size() && i < 19; i++) v.text(mx, my + (double)i * LH, memo[i].second, S, memo[i].first);
    // status reminders
    if (!lim.empty() || p.on("ecam/sts")) { v.rect(290, 772, 56, 24, kWhite, 2.2); v.text(318, 784, "STS", 14.5, kWhite, C); }
    if (p.on("ecam/adv")) { v.rect(370, 772, 56, 24, kWhite, 2.2); v.text(398, 784, "ADV", 14.5, kWhite, C); }
}
} // namespace av::a350
