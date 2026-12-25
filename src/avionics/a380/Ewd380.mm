#include "A380.h"
// Engine/warning display and system display.  The A380 shows thrust, N1 and EGT as three rows of four dials, warnings and memos below; the system page has the permanent data and the ATC mailbox under it.
namespace av::a380 {
namespace {
constexpr double X4[4] = {84, 212, 428, 556}, R = 47, YT = 82, YN = 170, YE = 262;     // dial centres: thrust, N1, EGT
bool gnd(Frame& f) { return f.p.on("gear/left/wow") || f.p.on("gear/right/wow"); }
double E(Frame& f, int e, const char* k, double d = 0) { return f.p.gs("eng/" + std::to_string(e) + "/" + k, d); }
double tla(Frame& f, int e) { return f.p.gs("controls/tla-" + std::to_string(e)); }
struct Rating { std::string mode; double lim, clb, mid; };
Rating rating(Frame& f) {     // same rules as the A350's thrust rating line
    Props& p = f.p; const bool g = gnd(f), flx = p.on("fms/flex"); double t = -2; for (int e = 1; e <= 4; e++) t = std::max(t, tla(f, e));
    Rating r; r.clb = p.g("eng/thr-clb", 87.1); r.mid = flx && (g || f.st.phase == LIFTOFF) ? p.g("eng/thr-flx", 95) : p.g("eng/thr-mct", 95.2); r.mid = std::max(r.mid, r.clb);
    r.mode = t < -.05 ? "MREV" : t > .87 ? "TOGA" : t > .72 ? (flx ? "FLX" : g ? "TOGA" : "MCT") : g && p.g("vel/ias-kt") < 60 ? (flx ? "FLX" : "TOGA") : "CLB"; if (f.st.phase == LIFTOFF && t > .72) r.mode = "TOGA"; if (engOut(p) && !g && t < .87) r.mode = "MCT";
    r.lim = p.g("eng/thr-limit", r.mode == "TOGA" ? 100 : r.mode == "MREV" ? 60 : r.mode == "CLB" ? r.clb : r.mode == "FLX" ? p.g("eng/thr-flx", 95) : p.g("eng/thr-mct", 95.2)); return r;
}
void box(Canvas& v, double cx, double cy, double w = 58) { v.fillRect(cx - 2, cy + 8, w, 24, kBack); v.rect(cx - 2, cy + 8, w, 24, kGrey, 2); }
void thr(Frame& f, int e, double cx, double cy, const Rating& r) {
    Canvas& v = f.v; const double a0 = -117, a1 = 90; auto A = [&](double x) { return a0 + clampd(x, 0, 104) / 100 * (a1 - a0); };
    if (E(f, e, "fadec", 1) < .5) { v.arc(cx, cy, R, -52, 52, kAmber, 2.4); v.text(cx, cy - 16, "THR XX", 15, kAmber, C); return; }
    const double t = clampd(E(f, e, "thr"), 0, 110), rev = E(f, e, "rev-pos"), lv = tla(f, e); const bool fail = !E(f, e, "running", 1) && !gnd(f);
    auto lev = [&](double q) { return interp(q, {{-1, 60}, {-.3, 5}, {0, 3}, {.7, r.clb}, {.85, r.mid}, {1, 100}}); };
    if (rev < .05) v.sector(cx, cy, R - 1, A(3), A(lev(1)), rgb(0x6A727A));
    v.arc(cx, cy, R, a0, a1 + 8, fail ? kAmber : kWhite, 2.6); for (int i = 0; i <= 10; i++) { const Pt p = polar(cx, cy, R, A(i * 10)), q = polar(cx, cy, R - (i % 5 ? 6 : 10), A(i * 10)); v.line(p.x, p.y, q.x, q.y, kWhite, i % 5 ? 1.8 : 2.4); }
    for (int i : {0, 5, 10}) { const Pt q = polar(cx, cy, R - 18, A(i * 10) + (i == 0 ? 3 : i == 10 ? -7 : 0)); v.textHalo(q.x, q.y, fmt("%d", i), 11, kWhite, C, 3); }
    { const Pt p = polar(cx, cy, R, A(100)), q = polar(cx, cy, R + 10, A(100)); v.line(p.x, p.y, q.x, q.y, kAmber, 3.6); }
    { const double at = A(lv >= 0 ? lev(lv) : -lv * 60); const Pt p = polar(cx, cy, R + 6, at); v.disc(p.x, p.y, 6.4, kBack); v.circle(p.x, p.y, 5, kCyan, 2.8); }
    const double cmd = E(f, e, "thr-cmd", lev(lv)); if (std::fabs(cmd - t) > 3 && rev < .05 && f.p.on("ap/athr-active")) for (int k = 0; k < 4; k++) { const double q = A(t + (cmd - t) * (k + 1) / 4); v.arc(cx, cy, 17 + k * 6.5, std::min(A(t), q), std::max(A(t), q), kGreen, 1.7); }
    const double an = A(t); const Pt p0 = polar(cx, cy, 4, an), p1 = polar(cx, cy, R + 7, an); v.line(p0.x, p0.y, p1.x, p1.y, fail ? kAmber : kGreen, 4);
    box(v, cx, cy); if (fail) v.text(cx + 27, cy + 20, "XX", 14.5, kAmber, C); else v.num(cx + 53, cy + 20, t, 1, 15.5, kGreen, RT);
    if (rev > .05) { v.fillRect(cx - 27, cy - 27, 44, 21, kBack); v.rect(cx - 27, cy - 27, 44, 21, kGrey, 1.8); v.text(cx - 5, cy - 16.5, "REV", 13.5, rev > .97 ? kGreen : kAmber, C); }
}
void n1(Frame& f, int e, double cx, double cy) {
    Canvas& v = f.v; auto A = [](double x) { return -117 + clampd(x, 0, 110) / 100 * 207; }; const double n = E(f, e, "n1");
    v.arc(cx, cy, R, A(0), A(104), kWhite, 2.6); if (E(f, e, "fadec", 1) < .5) { v.text(cx + 26, cy + 20, "XX", 15, kAmber, C); return; }
    v.arc(cx, cy, R + 2, A(104), A(109), kRed, 5.5); for (int i = 0; i <= 10; i += 5) { const Pt p = polar(cx, cy, R, A(i * 10)), q = polar(cx, cy, R - 10, A(i * 10)); v.line(p.x, p.y, q.x, q.y, kWhite, 2.4); if (i) { const Pt s = polar(cx, cy, R - 19, A(i * 10) - (i == 10 ? 7 : 0)); v.textHalo(s.x, s.y, fmt("%d", i), 11, kWhite, C, 3); } }
    const Col k = n > 104 ? kRed : !E(f, e, "running", 1) && !gnd(f) ? kAmber : kGreen; const Pt p0 = polar(cx, cy, 4, A(n)), p1 = polar(cx, cy, R + 7, A(n)); v.line(p0.x, p0.y, p1.x, p1.y, k, 4); box(v, cx, cy); v.num(cx + 53, cy + 20, n, 1, 15.5, k, RT);
}
void egt(Frame& f, int e, double cx, double cy) {
    Canvas& v = f.v; const double g = E(f, e, "egt-c"), mx = 1200; auto A = [&](double x) { return -90 + clampd(x, 0, mx) / mx * 180; };
    v.arc(cx, cy, R, -90, 90, kWhite, 2.6); v.line(cx - R, cy, cx - R + 10, cy, kWhite, 2.2); v.line(cx, cy - R, cx, cy - R + 10, kWhite, 2.2); if (E(f, e, "fadec", 1) < .5) { v.text(cx, cy - 6, "XX", 15, kAmber, C); return; }
    v.arc(cx, cy, R + 2.5, A(1050), 90, kRed, 5.5); const double lim = gnd(f) && E(f, e, "starting") ? 850 : 1000; { const Pt p = polar(cx, cy, R - 1, A(lim)), q = polar(cx, cy, R + 12, A(lim)); v.line(p.x, p.y, q.x, q.y, kAmber, 4); }
    const Col k = g > 1050 ? kRed : g > 1000 ? kAmber : kGreen; const Pt p0 = polar(cx, cy, 16, A(g)), p1 = polar(cx, cy, R + 7, A(g)); v.line(p0.x, p0.y, p1.x, p1.y, k, 4); v.fillRect(cx - 27, cy - 15, 54, 22, kBack); v.text(cx, cy - 4, fmt("%.0f", std::round(g / 5) * 5), 15.5, k, C);
}
} // namespace

void ewdStatic(Canvas& v) {
    v.line(0, ENGH, 634, ENGH, kGrey, 2.6); const double x = 320; v.text(x, YT - 2, "THR", 14, kWhite, C); v.text(x, YT + 17, "%", 12.5, kCyan, C); v.text(x, YN - 2, "N1", 14, kWhite, C); v.text(x, YN + 17, "%", 12.5, kCyan, C); v.text(x, YE - 22, "EGT", 14, kWhite, C); v.text(x, YE - 3, "°C", 12.5, kCyan, C);
    for (double y : {YT + 32, YN + 32}) v.line(x, y, x, y + 14, kWhite, 1.8);
}
void ewdEngines(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const Rating r = rating(f); bool pwr = false; double t = -2, th = 0; for (int e = 1; e <= 4; e++) { pwr |= E(f, e, "fadec", 1) > .5; t = std::max(t, tla(f, e)); th = std::max(th, E(f, e, "thr")); const double x = X4[e - 1]; thr(f, e, x, YT, r); n1(f, e, x, YN); egt(f, e, x, YE); }
    const bool g = gnd(f); if (pwr) { v.text(306, 17, r.mode, 16.5, kCyan, RT); v.num(376, 17, r.lim, 1, 16.5, kGreen, RT); v.text(380, 18, "%", 13.5, kCyan); if (r.mode == "FLX") { v.text(404, 17, fmt("%.0f", p.g("fms/flex-temp", 52)), 15.5, kGreen); v.text(430, 18, "°C", 12, kCyan); } } else v.text(320, 17, "XX", 16.5, kAmber, C);
    if (pwr && !g && ((t < .05 && th < 12) || (p.on("ap/athr-active") && th < 10))) v.text(320, 44, "IDLE", 16, kGreen, C); if (p.on("warn/alpha-floor")) v.text(320, 44, "A.FLOOR", 15.5, kGreen, C);
    std::string s = p.on("sys/packs", 1) ? "PACKS" : ""; if (p.on("controls/anti-ice-eng") || p.on("controls/anti-ice-eng2") || p.on("controls/anti-ice-eng3") || p.on("controls/anti-ice-eng4")) s += s.empty() ? "NAI" : "/NAI"; if (p.on("controls/anti-ice-wing")) s += s.empty() ? "WAI" : "/WAI"; v.text(630, 14, s, 12.5, kGreen, RT);
}
Source source(Props& p, int side) {
    auto pick = [&](const char* sw) { return (int)std::lround(p.g(sw, 1)) == (side ? 2 : 0) ? 3 : side + 1; }; Source s; s.adr = pick("controls/air-data-sw"); s.ir = pick("controls/att-hdg-sw"); auto I = [&](int k) { return (int)p.gs("sys/ir-" + std::to_string(k), 2); }; const std::string a = std::to_string(s.adr), i = std::to_string(s.ir); const int st = I(s.ir); const double al = p.gs("sys/ir-" + i + "-align-s"); const bool g = p.on("gear/left/wow") || p.on("gear/right/wow");
    s.air = p.gs("sys/adr-" + a + "-fault") < .5 && p.gs("controls/ovhd/adr-" + a + "-off") < .5 && p.gs("controls/ovhd/rst-adr-" + a) < .5 && I(s.adr) != 0 && p.on("sys/adr-data", 1); s.att = (st == 2 || st == 3 || (st == 1 && al < (g ? 270 : 570))) && p.on("sys/adirs", 1); s.hdg = (st == 2 || st == 3) && p.on("sys/adirs-hdg", 1); return s;
}
// What only the displays of this type know: the selectors ATT HDG and AIR DATA.  A unit that failed is replaced by number 3 by hand, so the line goes under the alert; a selector out of NORM is recalled by a memo.
static void switching(Frame& f, Hold& h) {
    Props& p = f.p; std::vector<std::string> L_; for (int i = 0; i < 20; i++) { const std::string s = p.s("ecam/line/" + std::to_string(i)); if (!s.empty()) L_.push_back(s); } const size_t n0 = L_.size(); bool any = false;
    for (int sd = 0; sd < 2; sd++) { const Source s = source(p, sd); const char* who = sd ? "F/O" : "CAPT"; for (int k = 0; k < 2; k++) { if (k ? s.att && s.hdg : s.air) continue; if ((k ? s.ir : s.adr) == 3) continue; const std::string n = std::to_string(sd + 1), t = k ? "NAV IR " + n : "NAV ADR " + n; for (size_t i = 0; i < L_.size(); i++) if (L_[i].rfind("AMBER|" + t, 0) == 0) { L_.insert(L_.begin() + (long)i + 1, "CYAN|" + std::string(k ? " -ATT HDG SWTG......" : " -AIR DATA SWTG.....") + who + " ON 3"); any = true; break; } } }
    if (std::lround(p.g("controls/air-data-sw", 1)) != 1 || std::lround(p.g("controls/att-hdg-sw", 1)) != 1) L_.push_back("GREEN|SWITCHG PNL"), any = true; if (p.on("controls/ovhd/gnd-hf")) L_.push_back("GREEN|GND HF DATALINK OVRD"), any = true; if (p.on("controls/ovhd/remote-cb")) L_.push_back("GREEN|REMOTE C/B CTL ON"), any = true; if (!any) return;
    for (size_t i = 0; i < std::min<size_t>(20, std::max(n0, L_.size())); i++) h.str("ecam/line/" + std::to_string(i), i < L_.size() ? L_[i] : "");
}
void ewdWarnings(Frame& f) {     // the A350 painter: line at 187, text 187-717, status reminders at 772-796
    Hold h(f.p.bus); switching(f, h); Canvas& v = f.v; const double d = ENGH - 187; v.push(); v.clip(0, ENGH + 2, LW, 717 - 187); v.move(0, d); wd(f); v.pop(); v.push(); v.clip(0, LH - 32, LW, 32); v.move(0, LH - 800); v.clip(200, 768, 300, 32); wd(f); v.pop();
}
void sdStatic(Canvas& v) {
    v.push(); v.clip(0, 540, 633, 73); v.move(0, -187); ecamStatic(v); v.pop(); v.line(0, 613, 634, 613, kGrey, 2.6);
    for (double x : {104., 526.}) v.line(x, 613, x, LH - 34, kGrey, 2.4); v.line(0, LH - 34, 634, LH - 34, kGrey, 2.4); v.line(104, LH - 34, 104, LH, kGrey, 2.4); v.text(52, LH - 16, "RECALL", 13, kWhite, C);
}
void sdUnit(Frame& f) {
    Canvas& v = f.v; int pg = (int)std::lround(f.p.g("controls/sd-page")); if (pg == 0) pg = (int)std::lround(f.p.g("ecam/sd-call")); v.push(); v.clip(0, 0, LW, 540);
    if (pg == 7) fuelPage(f); else { v.push(); v.move(0, -187); v.clip(0, 188, LW, 538); sd(f); v.pop(); if (pg == 4) acEss(f); if (pg == 16) videoDim(f, 8, 45, 624, 390); } v.pop(); v.push(); v.clip(0, 541, LW, 71); v.move(0, -187); ewd(f); v.pop();
    if (!f.p.s("atc/mailbox").empty()) { v.push(); v.clip(108, 616, 414, 202); v.move(24, 628); v.clip(87, 4, 404, 164); wd(f); v.pop(); }     // text, frame and answer of the mailbox
}
} // namespace av::a380
