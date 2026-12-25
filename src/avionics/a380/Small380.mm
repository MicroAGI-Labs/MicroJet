#include "A380.h"
// Small screens of the A380 flight deck: clock on the landing gear panel, rudder trim window, battery voltmeter in the overhead panel.
namespace av::a380 {
static const auto kSeg = kWhite;
// chronometer (CHR: start / stop, RST: back to zero), UTC, elapsed time
void Clock::step(PropertyBus& b) {     // counts simulated time: stands still in a pause
    const double t = b.get("sim/time-s"), r = b.get("controls/clock-rst"), k = b.get("controls/clock-chr"); const double u = b.get("sim/time-utc-s"); double d = u - utc_; if (d < -43200) d += 86400; utc_ = u; if (!init_ || (t < 1 && t < time_ - 1e-6)) { chr_ = k; rst_ = r; sum_ = 0; run_ = show_ = false; init_ = true; } time_ = t; if (run_ && d > 0 && d < 5) sum_ += d;
    if (k != chr_) { chr_ = k; run_ = !run_; show_ = true; } if (r != rst_) { rst_ = r; sum_ = 0; show_ = run_; } b.set("clock/chr-s", show_ ? sum_ : -1);
}
void clockFace(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const double u = p.g("sim/time-utc-s"), e = p.g("clock/chr-s", -1);
    v.fillRect(0, 0, 192, 376, kBack); auto two = [&](double y, int a, int b, double s) { v.text(96, y, fmt("%02d:%02d", a, b), s, kSeg, C); }; const double el = f.st.elapsed;
    v.text(96, 24, "CHR", 15, kCyan, C); if (e >= 0) two(64, (int)(e / 60) % 100, (int)e % 60, 40); v.line(14, 104, 178, 104, kGrey, 1.6);
    v.text(96, 128, "UTC", 15, kCyan, C); two(170, (int)(u / 3600) % 24, (int)(u / 60) % 60, 42); v.text(96, 222, fmt("%02d", (int)u % 60), 32, kSeg, C); v.line(14, 256, 178, 256, kGrey, 1.6);
    v.text(96, 280, "ET", 15, kCyan, C); two(322, (int)(el / 3600) % 100, (int)(el / 60) % 60, 40);
}
void rudderTrim(Frame& f) { const double t = f.p.g("controls/rudder-trim-deg"); f.v.fillRect(0, 0, 256, 128, kBack); if (std::fabs(t) >= .05) f.v.text(44, 66, t < 0 ? "L" : "R", 54, kSeg, C); f.v.text(238, 66, fmt("%.1f", std::fabs(t)), 66, kSeg, RT); }
void batteryVolts(Frame& f) { static const char* K[5] = {"", "sys/elec/bat-e1-v", "sys/elec/bat-e2-v", "sys/elec/bat-1-v", "sys/elec/bat-2-v"}; const int s = (int)clampd(f.p.g("controls/bat-sel"), 0, 4); f.v.fillRect(0, 0, 384, 128, kBack); if (s) { f.v.text(300, 66, fmt("%.1f", f.p.g(K[s], 28)), 78, kGreen, RT); f.v.text(318, 72, "V", 44, kGreen, L); } }

// Avionics side of the onboard information terminal: under the reports, what the maintenance, data link and cabin switches of the overhead panel have done
void oitStatus(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; v.fillRect(10, 528, 820, 226, rgb(0x10151C)); { v.fillRect(845, 283, 420, 27, rgb(0x10151C)); std::string o; for (int e = 1; e <= 4; e++) o += fmt(e > 1 ? "  %.1f" : "%.1f", p.gs("eng/" + std::to_string(e) + "/oil-qty", 20)); v.text(850, 296, "ENG OIL QT", 15, kWhite); v.text(1256, 296, o, 15, kGreen, RT); } v.text(24, 548, "DATA LINKS, SERVERS AND COCKPIT SYSTEMS", 16, kCyan); v.line(24, 564, 800, 564, kGrey, 2); const bool ac = p.on("sys/elec/ac-power", 1), dc = p.on("sys/elec/dc-power", 1), g = p.on("gear/left/wow"); auto O = [&](const char* n) { return p.gs(std::string("controls/ovhd/") + n) > .5; }; int n = 0;
    auto row = [&](const char* a, const char* b, Col k = kGreen, bool pw = true) { const double x = n % 2 ? 424 : 24, y = 588 + (n / 2) * 27; v.text(x, y, a, 14, kWhite); v.text(x + 376, y, pw ? b : "NO POWER", 14, pw ? k : kAmber, RT); n++; };
    row("GROUND HF DATA LINK", O("gnd-hf") ? "OVERRIDE" : g ? "INHIBITED ON GND" : "ACTIVE", O("gnd-hf") ? kWhite : kGreen, ac); row("GATELINK", O("gatelink") ? "OFF" : g ? "SEARCHING" : "STANDBY", O("gatelink") ? kWhite : kGreen, ac); row("CABIN DATA TO NSS", O("cab-nss") ? "OFF" : "CONNECTED", O("cab-nss") ? kWhite : kGreen, ac); row("NSS DATA TO AVIONICS", O("nss-avncs") ? "ON" : "ISOLATED", O("nss-avncs") ? kCyan : kGreen, ac);
    row("CABIN SATCOM", O("cab-satcom") ? "OFF" : "LOGGED ON", O("cab-satcom") ? kWhite : kGreen, ac); row("LANDSCAPE CAMERAS", O("landscape-cam") ? "OFF" : "TO CABIN", O("landscape-cam") ? kWhite : kGreen, ac); row("MAINT GND CONNECTION", O("maint-gnd") ? "ON" : "OFF", O("maint-gnd") ? kCyan : kGreen, dc); row("REMOTE C/B CONTROL", O("remote-cb") ? "ENABLED" : "OFF", O("remote-cb") ? kCyan : kGreen, dc);
    const bool flt = p.on("sys/doors/cockpit-fault"), off = O("door-lkg-off"); row("OVERHEAD PANEL FANS", O("ovhd-fans") ? "OFF" : "RUNNING", O("ovhd-fans") ? kAmber : kGreen, ac); row("COCKPIT DOOR LOCK", flt ? "FAULT" : off ? "OFF, UNLOCKED" : p.on("sys/doors/cockpit-locked") ? "LOCKED" : "NORMAL", flt || off ? kAmber : kGreen); row("FOOT WARMER CAPT", p.on("controls/foot-warmer-l") ? "ON" : "OFF", kGreen, ac); row("FOOT WARMER F/O", p.on("controls/foot-warmer-r") ? "ON" : "OFF", kGreen, ac);
}
// Bearing pointers over the navigation display (same centre and radius as nd() of the A350).  The station is the one identified on the radio panel, otherwise the nearest one: the FMS tunes by itself.
void bearings(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const int m = (int)p.g(side ? "controls/efis-r-mode" : "controls/efis-l-mode", 3); if (m > 3 || !p.on("sys/adirs-hdg", 1)) return;
    const bool arc = m == 3; const Pt o = arc ? Pt{322, 491} : Pt{322, m == 2 ? 326. : 372.}; const double R = arc ? 380 : m == 2 ? 214 : 244, y0 = m < 2 ? 660 : 430, la = p.g("pos/lat-deg"), lo = p.g("pos/lon-deg"), ht = p.g("att/hdg-true-deg");
    for (int n = 0; n < 2; n++) {
        if (!p.on(n ? (side ? "controls/efis-r-brg2" : "controls/efis-l-brg2") : (side ? "controls/efis-r-brg1" : "controls/efis-l-brg1"))) continue;
        const char* cat = n ? (p.bus.has("nav/vor/count") ? "vor" : "aid") : "ndb"; const std::string want = p.s(n ? "com/vor-ident" : "com/adf-ident"); double best = n ? 130 : 80, brg = 0; std::string id; bool hit = false;
        for (int i = 0, c = std::min(60, (int)p.gs(std::string("nav/") + cat + "/count")); i < c; i++) { const std::string b = std::string("nav/") + cat + "/" + std::to_string(i) + "/"; const double dn = (p.gs(b + "lat") - la) * 60, de = wrap180(p.gs(b + "lon") - lo) * 60 * std::cos(la * kD2R), d = std::hypot(dn, de); const bool w = !want.empty() && p.s(b + "ident") == want; if (d < (n ? 130 : 80) && (w || (!hit && d < best))) best = d, brg = std::atan2(de, dn) / kD2R, id = p.s(b + "ident"), hit = w; }
        const Col k = n ? kWhite : kGreen; const double x = n ? 630 : 12; const Align A = n ? RT : L; v.textHalo(x, y0, n ? "VOR2" : "ADF1", 14, k, A); v.textHalo(x, y0 + 17, id.empty() ? "---" : id, 14, k, A); if (id.empty()) continue; if (n) v.textHalo(x, y0 + 34, best < 20 ? fmt("%.1f NM", best) : fmt("%.0f NM", best), 13, kGreen, A);
        v.push(); v.clip(4, 0, 634, m < 2 ? 796 : 582); v.move(o.x, o.y); v.rot(wrap180(brg - ht)); const double r0 = arc ? 46 : 60;     // one line for number 1, a double line for number 2; the tail only on the full rose
        if (!n) { v.line(0, -r0, 0, -R + 4, k, 2.6); v.poly({{-9, -R + 34}, {0, -R + 20}, {9, -R + 34}}, k, 2.6); if (!arc) v.line(0, r0, 0, R - 4, k, 2.6); }
        else { for (int z : {-1, 1}) { v.line(z * 4, -r0, z * 4, -R + 36, k, 2.6); if (!arc) v.line(z * 4, r0, z * 4, R - 4, k, 2.6); } v.poly({{-11, -R + 38}, {0, -R + 22}, {11, -R + 38}}, k, 2.6, true); v.line(0, -R + 22, 0, -R + 4, k, 2.6); }
        v.pop();
    }
}
} // namespace av::a380
