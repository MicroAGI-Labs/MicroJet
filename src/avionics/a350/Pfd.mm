#include "A350.h"
#include <cstring>
namespace av::a350 {
namespace {
constexpr double CX = 258, CY = 290, R = 160, HW = 141, BAND = 120, PPD = 6.76, HPD = 5.85;
constexpr double SX0 = 9, SX1 = 78, AX0 = 443, AX1 = 496, TY0 = 131, TY1 = 449, SPX = 3.85, APX = 0.277;

std::vector<Pt> sphere() {
    static std::vector<Pt> p; if (!p.empty()) return p;
    double a = std::asin(HW / R) / kD2R;
    for (double d = -a; d <= a + 1e-6; d += a / 40) p.push_back(polar(CX, CY, R, d));
    for (double d = 180 - a; d <= 180 + a + 1e-6; d += a / 40) p.push_back(polar(CX, CY, R, d));
    return p;
}
int clampi(int i) { return i < 0 ? 0 : i > 4 ? 4 : i; }
double vsPix(double fpm) { double a = std::fabs(fpm), s = fpm < 0 ? 1 : -1; return s * interp(a, {{0, 0}, {1000, 93}, {2000, 133}, {6000, 171}, {7000, 178}}); }

void attitude(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; (void)side;
    double pitch = p.g("att/pitch-deg"), roll = p.g("att/roll-deg"), ra = p.g("pos/ra-ft", 99999), hdg = p.g("att/hdg-mag-deg");
    bool gnd = p.on("gear/left/wow") || p.on("gear/right/wow"); bool normal = p.s("fbw/law").empty() || p.s("fbw/law") == "NORMAL";
    v.push(); v.clipPoly(sphere()); v.move(CX, CY); v.rot(-roll);
    double hy = clampd(pitch * PPD, -BAND, BAND);
    v.fillRect(-R - 5, -R - 5, 2 * R + 10, R + 5 + hy, kSky); v.fillRect(-R - 5, hy, 2 * R + 10, R + 10 - hy, kGround);
    v.push(); v.clip(-R - 5, -BAND, 2 * R + 10, 2 * BAND);
    v.move(0, pitch * PPD);
    v.line(-R, 0, R, 0, kWhite, 2.4);
    for (int k = -4; k <= 4; k++) { double h = std::floor(hdg / 10 + k) * 10, x = wrap180(h - hdg) * HPD; v.line(x, 0, x, 8, kWhite, 2.2); }
    for (int d = -90; d <= 90; d++) {
        double q = d * 2.5; if (d == 0 || std::fabs(q) > 85 || std::fabs(pitch - q) > 20) continue; double y = -q * PPD; int m = std::abs(d) % 4;
        if (std::fabs(q) > 30 && m) continue;
        double w = m == 0 ? 36 : m == 2 ? 18.5 : 9.5; v.line(-w, y, w, y, kWhite, 2.2);
        if (m == 0 && std::fabs(y + pitch * PPD) < BAND - 11) { std::string s = fmt("%d", (int)std::fabs(q)); v.text(-64, y, s, 13.5, kWhite, C); v.text(64, y, s, 13.5, kWhite, C); }
        if (std::fabs(q) >= 40 && m == 0) { double s = q > 0 ? 1 : -1; for (int k = 0; k < 2; k++) v.poly({{-30, y + s * (24 - 0)}, {0, y + s * 44}, {30, y + s * 24}}, kRed, 5); }
    }
    // pitch-attitude protection marks (green = / amber x)
    for (double q : {30.0, -15.0}) { double y = -q * PPD;
        if (normal) for (int s : {-1, 1}) for (int k : {-1, 1}) v.line(s * 22, y + k * 3, s * 37, y + k * 3, kGreen, 2.6);
        else for (int s : {-1, 1}) { v.line(s * 24, y - 5, s * 36, y + 5, kAmber, 2.6); v.line(s * 24, y + 5, s * 36, y - 5, kAmber, 2.6); } }
    v.pop();
    v.line(-R, -BAND, R, -BAND, kWhite, 2.2);
    { double yl = std::min(BAND, hy + std::max(0.0, ra) * 1.0); if (yl > hy + 1.5) v.line(-R, yl, R, yl, kWhite, 2.2); }
    v.pop();
    // rolling index + sideslip
    v.push(); v.move(CX, CY); v.rot(-roll);
    v.poly({{0, -R + 3}, {-13, -R + 21}, {13, -R + 21}}, kYellow, 2.6, true);
    const bool eo = engOut(p) && !gnd; const double slip = clampd(eo || (!gnd && std::fabs(p.g("acc/ny")) < 1e-9) ? p.g("air/beta-deg") * 3 : -p.g("acc/ny") * 90, -30, 30);      // it moves like a ball: to the side of the pedal that brings it back; as beta target it shows the sideslip itself
    v.poly({{-15 + slip, -R + 25}, {15 + slip, -R + 25}, {20 + slip, -R + 34}, {-20 + slip, -R + 34}}, eo ? kBlue.dim(1.0) : kYellow, 2.6, true);
    v.pop();
    // fixed bank scale
    for (int s : {-1, 1}) for (int d : {10, 20, 30, 45}) { v.push(); v.move(CX, CY); v.rot(s * d);
        if (d == 45) v.line(0, -R - 1, 0, -R - 15, kWhite, 2.2); else { double h = d == 30 ? 15 : 12, w = d == 30 ? 10 : 9; v.rect(-w / 2, -R - 1.5 - h, w, h, kWhite, 2.2); }
        v.pop(); }
    v.poly({{CX, CY - R - 1}, {CX - 11, CY - R - 16}, {CX + 11, CY - R - 16}}, kYellow, 2.6, true);
    for (int s : {-1, 1}) { v.push(); v.move(CX, CY); v.rot(s * 67);
        if (normal) { v.line(-4, -R - 2, -4, -R - 13, kGreen, 2.8); v.line(3, -R - 2, 3, -R - 13, kGreen, 2.8); }
        else { v.line(-5, -R - 2, 5, -R - 12, kAmber, 2.8); v.line(5, -R - 2, -5, -R - 12, kAmber, 2.8); } v.pop(); }

    // flight path vector / flight director
    bool trk = p.on("ap/trk-fpa"), vv = trk || p.on(side ? "controls/efis-r-vv" : "controls/efis-l-vv"); double fpa = p.g("att/fpa-deg"), dr = wrap180(p.g("att/track-mag-deg") - hdg);
    if (vv && p.g("vel/gs-kt") > 40 && !gnd && p.on("sys/adirs-nav", 1)) {
        double c = std::cos(roll * kD2R), s = std::sin(roll * kD2R), dx = dr * HPD, dy = (pitch - fpa) * PPD, x = dx * c + dy * s, y = -dx * s + dy * c;
        double m = std::hypot(x, y); if (m > 132) { x *= 132 / m; y *= 132 / m; }
        Col k = kGreen;
        for (int pass = 0; pass < 2; pass++) { Col q = pass ? k : rgb(0x000000); double w = pass ? 2.4 : 5.4;
            v.circle(CX + x, CY + y, 7, q, w); v.line(CX + x - 19, CY + y, CX + x - 7, CY + y, q, w); v.line(CX + x + 7, CY + y, CX + x + 19, CY + y, q, w); v.line(CX + x, CY + y - 7, CX + x, CY + y - 14, q, w); }
    }
    bool fd = p.on("ap/fd") && !p.on("ap/bank-45");
    auto wing = [&](int s) { std::vector<Pt> q = {{-139, -6.5}, {-76, -6.5}, {-76, 21}, {-87, 21}, {-87, 5.5}, {-139, 5.5}}; for (auto& a : q) { a.x = CX + (s < 0 ? a.x : -a.x); a.y += CY; }
        v.fill(q, rgb(0)); v.poly(q, kYellow, 2.6, true); };
    if (fd && !gnd) {
        double px = clampd(p.g("ap/fd-roll-deg") * 2.2, -72, 72), py = clampd(-p.g("ap/fd-pitch-deg") * PPD, -72, 72);
        for (int pass = 0; pass < 2; pass++) { Col k = pass ? kGreen : rgb(0x04210a); double w = pass ? 3.4 : 5.6;
            v.line(CX - 76, CY + py, CX + 76, CY + py, k, w); v.line(CX + px, CY - 76, CX + px, CY + 76, k, w); }
    } else if (fd && gnd && p.g("vel/ias-kt") > 5) {       // yaw bar on the runway
        double px = clampd(p.on("nav/ils/loc-valid") ? p.g("nav/ils/loc-dev") * 60 : p.g("ap/fd-roll-deg") * 2, -60, 60);
        v.rect(CX + px - 4.5, CY + 8, 9, 46, kGreen, 2.6);
    }
    wing(-1); wing(1);
    v.fillRect(CX - 5.5, CY - 5.5, 11, 11, rgb(0)); v.rect(CX - 5.5, CY - 5.5, 11, 11, kYellow, 2.6);
    // sidestick order (ground only)
    if (gnd && anyEng(p, "running") && p.g("vel/ias-kt") < 100) {
        for (int sx : {-1, 1}) for (int sy : {-1, 1}) v.poly({{CX + sx * 92, CY + sy * 85}, {CX + sx * 113, CY + sy * 85}, {CX + sx * 113, CY + sy * 64}}, kWhite, 2.4);
        double x = CX + p.g("controls/roll") * 113, y = CY + p.g("controls/pitch") * 85;
        for (int s : {-1, 1}) { v.poly({{x + s * 4, y - 17}, {x + s * 4, y - 4}, {x + s * 17, y - 4}}, kWhite, 2.2); v.poly({{x + s * 4, y + 17}, {x + s * 4, y + 4}, {x + s * 17, y + 4}}, kWhite, 2.2); }
    }
    // radio height
    if (ra < 2500) { double r = ra; if (r > 50) r = std::round(r / 10) * 10; else if (r > 5) r = std::round(r / 5) * 5; else r = std::round(std::max(-5.0, r));
        double mda = p.g("fms/radio-min-ft"); bool amb = mda > 0 ? ra < mda + 100 : ra < 400; v.text(CX, CY + 137, fmt("%.0f", r), ra < 400 ? 21 : 17, amb ? kAmber : kGreen, C); }
    // envelope / surveillance messages
    struct M { const char* p; const char* s; Col k; double y; } ms[] = {{"warn/stall", "STALL    STALL", kRed, -56}, {"warn/pull-up", "PULL UP", kRed, 62}, {"warn/terrain", "TERR AHEAD", kAmber, 62},
        {"warn/sink-rate", "SINK RATE", kAmber, 62}, {"warn/overspeed", "OVERSPEED", kRed, -56}, {"warn/windshear", "WINDSHEAR", kRed, 62}};
    auto msg = [&](double y, const char* t, Col k) { const double w = v.textWidth(t, 17) + 14; v.fillRect(CX - w / 2, CY + y - 12, w, 24, kBack); v.text(CX, CY + y, t, 17, k, C); };   // on black, readable over the brown half of the ball
    if (const int w = (int)p.g("warn/ws-ahead"); w && f.flash()) msg(62, "W/S AHEAD", w > 1 ? kRed : kAmber);
    for (auto& m : ms) if (p.on(m.p) && f.flash()) msg(m.y, m.s, m.k);
    // runway overrun warning (in the air) and protection (on the ground), brake to vacate
    if (std::string r = p.s("rops/pfd"); !r.empty() && (f.flash() || p.on("gear/left/wow"))) { const Col k = p.g("rops/level") > 1.5 ? kRed : kAmber; const size_t c = r.find('|'); msg(c == std::string::npos ? 62 : 50, r.substr(0, c).c_str(), k); if (c != std::string::npos) msg(76, r.substr(c + 1).c_str(), k); } else if (std::string e = p.s("rops/btv-msg"); !e.empty() && p.g("vel/gs-kt") > 15) msg(62, e.c_str(), kAmber);
}

void speedTape(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const bool bk = p.on(side ? "sys/spd-backup-r" : "sys/spd-backup-l"); double ias = std::max(30.0, bk ? p.g("air/ias-backup-kt") : p.g("vel/ias-kt")); if (bk) v.text(43, 114, "BKUP SPD", 13, kAmber, C); auto Y = [&](double k) { return CY - (k - ias) * SPX; };
    bool gnd = p.on("gear/left/wow"); int flaps = (int)p.g("controls/flaps");
    v.push(); v.clip(0, TY0, 128, TY1 - TY0);
    { double y = Y(30); v.fillRect(SX0, TY0, SX1 - SX0, std::min(TY1, y) - TY0, kTape); }
    for (int k = std::max(30, (int)((ias - 42) / 10) * 10); k <= ias + 45; k += 10) { double y = Y(k); if (y > TY1 + 12 || y < TY0 - 12) continue; v.line(SX1 - 14, y, SX1, y, kWhite, 2.4); if (k % 20 == 0) v.text(SX1 - 19, y, fmt("%03d", k), 16, kWhite, RT); }
    // protections on the right edge
    double vmax = p.g("spd/vmax"), vls = p.g("spd/vls"), vap = p.g("spd/valpha-prot"), vam = p.g("spd/vsw"); bool normal = p.s("fbw/law").empty() || p.s("fbw/law") == "NORMAL";
    const double x0 = SX1 + 1, w = 12;
    if (vmax > 0) { double y = Y(vmax); if (y > TY0) { v.fillRect(x0, TY0, w, y - TY0, rgb(0xF02018)); for (double q = y - 8; q > TY0 - 8; q -= 15.5) v.fillRect(x0 + 0.5, q - 7.5, w - 4.5, 7.5, rgb(0x000000)); } }
    if (!gnd) {
        if (vls > 0) { double y = Y(vls); if (y < TY1) { double yb = Y(vap > 0 ? vap : 0); v.poly({{x0, y}, {x0 + 7, y}, {x0 + 7, std::min(yb, TY1 + 3)}}, kAmber, 2.6); } }
        if (normal) {
            if (vap > 0) { double y = Y(vap), ye = std::min(TY1, Y(vam)); if (y < TY1) { v.fillRect(x0, y, w, ye - y, kAmber); for (double q = y + 4; q < ye; q += 13) v.fillRect(x0 + 0.5, q, w - 4, std::min(7.0, ye - q), rgb(0x000000)); v.rect(x0 + 0.8, y, w - 1.6, std::max(0.0, ye - y), kAmber, 1.6); } }
            if (vam > 0) { double y = Y(vam); if (y < TY1) v.fillRect(x0, y, w, TY1 - y, kRed); }
        } else if (vam > 0) { double y = Y(vam); if (y < TY1) { v.fillRect(x0, y, w, TY1 - y, kRed); for (double q = y + 4; q < TY1; q += 15.5) v.fillRect(x0 + 0.5, q, w - 4.5, 7.5, rgb(0x000000)); } }
    }
    // characteristic speeds
    auto bug = [&](double s, const char* tx, Col k) { if (s <= 0) return; double y = Y(s); v.line(SX1 - 4, y, SX1 + 13, y, k, 2.8); v.text(SX1 + 17, y, tx, 17, k); };
    if (gnd) {
        double v1 = p.g("spd/v1"), vr = p.g("spd/vr"); if (v1 > 0) bug(v1, "1", kCyan);
        if (vr > 0) { double y = Y(vr); v.circle(SX1 + 9, y, 6.5, kCyan, 2.8); }
    } else {
        if (flaps == 0) { double gd = p.g("spd/green-dot"); if (gd > 0) { v.circle(SX1, Y(gd), 6, rgb(0x03150a), 6); v.circle(SX1, Y(gd), 6, kGreen, 3); } }
        else if (flaps == 1) bug(p.g("spd/s-speed"), "S", kGreen); else if (flaps < 4) bug(p.g("spd/f-speed"), "F", kGreen);
        double vf = p.g("spd/vfe-next"); if (vf > 0 && p.g("pos/alt-msl-ft") < 20000 && flaps < 4) { double y = Y(vf); v.line(SX1 - 6, y - 3, SX1 + 10, y - 3, kAmber, 2.6); v.line(SX1 - 6, y + 3, SX1 + 10, y + 3, kAmber, 2.6); }
        if (flaps == 0 && vmax > 0) { double y = Y(vmax + 6); v.line(SX1 - 14, y - 3, SX1 - 1, y - 3, normal ? kGreen : kAmber, 2.4); v.line(SX1 - 14, y + 3, SX1 - 1, y + 3, normal ? kGreen : kAmber, 2.4); }
    }
    // trend
    double tr = p.g("vel/accel-kt-per-s") * 10; if (std::fabs(tr) > 2 && ias > 32) { double y = Y(ias + tr), yy = clampd(y, TY0 + 3, TY1 - 3), s = tr > 0 ? 1 : -1; v.line(SX1 - 24, CY, SX1 - 24, yy, kYellow, 2.6); if (yy == y) v.poly({{SX1 - 31, y + s * 11}, {SX1 - 24, y}, {SX1 - 17, y + s * 11}}, kYellow, 2.6); }
    v.pop();
    v.line(SX0, TY0, SX1 + 23, TY0, kWhite, 2.4); if (Y(30) > TY1) v.line(SX0, TY1, SX1 + 23, TY1, kWhite, 2.4);
    // target
    double tgt = p.g("spd/target-kt"); bool man = p.on("ap/spd-managed", 1); Col k = man ? kMag : kCyan; if (tgt <= 0 && gnd) { tgt = p.g("spd/v2"); k = kMag; }
    if (tgt > 0) { double y = Y(tgt);
        if (y < TY0) v.text(SX1 + 4, TY0 - 13, fmt("%.0f", tgt), 15.5, k, RT); else if (y > TY1) v.text(SX1 + 4, TY1 + 14, fmt("%.0f", tgt), 15.5, k, RT);
        else v.poly({{SX1 + 1, y}, {SX1 + 24, y - 12.5}, {SX1 + 24, y + 12.5}}, k, 2.8, true); }
    double v1 = p.g("spd/v1"); if (gnd && v1 > 0 && Y(v1) < TY0) v.text(SX1 + 38, TY0 + 4, fmt("%.0f", v1), 15.5, kCyan, C);
    // reference line
    v.line(0, CY, 11, CY, kYellow, 3.6); v.line(SX1 - 13, CY, SX1 + 8, CY, kYellow, 3.2); v.fill({{SX1 + 2, CY}, {SX1 + 20, CY - 6.5}, {SX1 + 20, CY + 6.5}}, kYellow);
    double m = p.g("vel/mach"); static bool shown = false; shown = m > (shown ? 0.45 : 0.5); if (shown) v.text(42, 495, fmt(".%03.0f", std::min(.999, m) * 1000), 21, kGreen, C);
}

void altTape(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; double alt = altInd(f, side); auto Y = [&](double a) { return CY - (a - alt) * APX; }; bool st = std_(f, side);
    double ra = p.g("pos/ra-ft", 99999), tgt = p.g("ap/target-alt-ft"); bool amann = p.on("ap/alt-managed"); double minBaro = p.g("fms/baro-min-ft");
    v.fillRect(AX0, TY0, AX1 - AX0, TY1 - TY0, kTape);
    v.push(); v.clip(AX0 - 8, TY0, 100, TY1 - TY0);
    for (int a = (int)std::floor((alt - 600) / 100) * 100; a <= alt + 600; a += 100) { double y = Y(a); v.line(AX1 - 9, y, AX1, y, kWhite, 2.2);
        if (a % 500 == 0) { v.text(AX1 - 13, y, fmt("%03d", std::abs(a) / 100), 15.5, kWhite, RT); v.poly({{AX0 - 4, y - 6}, {AX0 + 3, y}, {AX0 - 4, y + 6}}, kWhite, 2.2); } }
    if (ra < 700) { double y = Y(alt - ra); v.fillRect(AX1 - 1, y, 9.5, std::max(0.0, TY1 - y), rgb(0xF0341E)); }
    if (minBaro > 0) { double y = Y(minBaro); v.line(AX1 - 2, y, AX1 + 13, y, kAmber, 4); }
    // selected altitude bracket
    if (std::fabs(tgt - alt) < 570) { double y = Y(tgt); Col k = amann ? kMag : kCyan; v.poly({{AX0 + 22, y - 35}, {AX0 - 5, y - 35}, {AX0 - 5, y - 7}, {AX0 + 1, y}, {AX0 - 5, y + 7}, {AX0 - 5, y + 35}, {AX0 + 22, y + 35}}, k, 2.8); v.line(AX0 + 22, y - 36, AX0 + 22, y - 18, k, 2.8); v.line(AX0 + 22, y + 36, AX0 + 22, y + 18, k, 2.8); }
    v.pop();
    v.line(AX0, TY0, AX1 + 25, TY0, kWhite, 2.4); v.line(AX0, TY1, AX1 + 25, TY1, kWhite, 2.4);
    if (std::fabs(tgt - alt) >= 570 && p.has("ap/target-alt-ft")) { std::string s = st ? fmt("FL %.0f", tgt / 100) : fmt("%.0f", tgt); v.text(AX0 + 38, tgt > alt ? TY0 - 14 : TY1 + 15, s, 16, amann ? kMag : kCyan, C); }
    // read-out drum
    double a = std::fabs(alt), bx = AX1 - 1; bool neg = alt < -10;
    v.fillRect(AX0 + 1, CY - 17.5, bx - AX0, 35, rgb(0x000000)); v.fillRect(bx, CY - 26, 34, 52, rgb(0x000000));
    double hund = std::floor(a / 100), tens = a - hund * 100; double roll = tens > 80 ? (tens - 80) / 20 : 0;
    Col kd = (minBaro > 0 && alt < minBaro) ? kAmber : kGreen;
    v.push(); v.clip(AX0 + 1, CY - 16, bx - AX0 + 3, 32);
    int hd = (int)hund; double cw = 17 * kAdv, xr = bx + 1.5;
    auto drum = [&](double x, int digit, bool blank, double rr, int nxt) { if (!blank) v.text(x, CY + rr * 25, fmt("%d", digit), 17.5, kd, RT); if (rr > 0) v.text(x, CY - 25 + rr * 25, fmt("%d", nxt), 17.5, kd, RT); };
    int d0 = hd % 10, d1 = hd / 10 % 10, d2 = hd / 100 % 10;
    drum(xr, d0, false, roll, (d0 + 1) % 10); double r1 = d0 == 9 ? roll : 0, r2 = (d0 == 9 && d1 == 9) ? roll : 0;
    drum(xr - cw, d1, false, r1, (d1 + 1) % 10); drum(xr - 2 * cw, d2, d2 == 0, r2, (d2 + 1) % 10); v.pop();
    if (neg) { v.text(AX0 + 6, CY - 9, "N", 8, kWhite); v.text(AX0 + 6, CY + 1, "E", 8, kWhite); v.text(AX0 + 6, CY + 11, "G", 8, kWhite); }
    v.push(); v.clip(bx, CY - 25, 33, 50); double q = tens / 20; int qi = (int)std::floor(q); for (int k = -2; k <= 3; k++) { double y = CY + (q - (qi + k)) * 21.5; int dd = ((qi + k) % 5 + 5) % 5 * 20; v.text(bx + 17, y, fmt("%02d", dd), 14.5, kd, C); } v.pop();
    v.poly({{AX0, CY - 17.5}, {bx, CY - 17.5}, {bx, CY - 26}, {bx + 33, CY - 26}, {bx + 33, CY + 26}, {bx, CY + 26}, {bx, CY + 17.5}, {AX0, CY + 17.5}}, kYellow, 2.8);
    v.line(406, CY, 436, CY, kYellow, 4.6);
    // baro
    if (st) { v.rect(471, 480, 51, 25, kYellow, 2.6); v.text(496.5, 492.5, "STD", 16, kCyan, C); }
    else { double q2 = qnh(f); v.text(450, 493, "QNH", 14.5, kWhite); v.text(495, 493, p.on("controls/baro-inhg") ? fmt("%.2f", q2 * 0.02953) : fmt("%.0f", q2), 15.5, kCyan); }
}

void metric(Frame& f, int side) {     // altitude in metres, called with the METRIC ALT push-button on the FCU
    if (!f.p.on("controls/fcu-meter")) return; Canvas& v = f.v; const double a = altInd(f, side) * .3048, t = f.p.g("ap/target-alt-ft") * .3048; v.fillRect(436, 452, 104, 24, kBack); v.rect(436, 452, 104, 24, kYellow, 2.2); v.text(512, 464, fmt("%.0f", std::round(a / 10) * 10), 15.5, kGreen, RT); v.text(526, 465, "M", 12.5, kCyan, C); v.text(516, 114, fmt("%.0f", std::round(t / 10) * 10), 14, kCyan, RT); v.text(526, 115, "M", 12, kCyan, C);
}
void vsi(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; double x0 = 541, vs = p.g("vel/vs-fpm");
    v.fill({{x0, CY - 185}, {x0 + 21, CY - 185}, {x0 + 37, CY - 127}, {x0 + 37, CY + 127}, {x0 + 21, CY + 185}, {x0, CY + 185}}, kTape);
    for (int s : {-1, 1}) { for (double q : {500., 1500., 4000.}) { double y = CY + vsPix(s * q); v.line(x0 + 14, y, x0 + 21, y, kWhite, 2.2); }
        for (int q : {1, 2, 6}) { double y = CY + vsPix(s * q * 1000.); v.fillRect(x0 + 15, y - 3, 7, 6, kWhite); v.text(x0 + 3, y, fmt("%d", q), 14, kWhite); } }
    v.line(x0 + 1, CY, x0 + 22, CY, kYellow, 4.4);
    double y = CY + clampd(vsPix(vs), -178, 178); Col k = std::fabs(vs) > 6000 || (p.g("pos/ra-ft", 9999) < 1000 && vs < -1200) ? kAmber : kGreen;
    v.push(); v.clip(x0 + 22, CY - 190, 28, 380); v.line(x0 + 22, y, x0 + 100, CY, k, 3.8); v.pop();
    if (std::fabs(vs) >= 200) { std::string s = fmt("%02.0f", std::min(99.0, std::round(std::fabs(vs) / 100))); double ty = y + (vs > 0 ? -13 : 13); v.fillRect(x0 + 22, ty - 9.5, 28, 19, rgb(0x000000)); v.text(x0 + 36, ty, s, 13.5, k, C); }
}

void heading(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const bool tru = p.on("controls/true-mag") || std::fabs(p.g("pos/lat-deg")) > 82; const double dv = tru ? wrap180(p.g("att/hdg-true-deg") - p.g("att/hdg-mag-deg")) : 0; double h = wrap360(p.g("att/hdg-mag-deg") + dv), x0 = 114, x1 = 402, y0 = 533, y1 = 574;
    v.push(); v.fillRect(x0, y0, x1 - x0, y1 - y0, kTape); v.clip(x0, y0 - 4, x1 - x0, y1 - y0 + 6);
    for (int k = (int)std::floor((h - 28) / 5) * 5; k <= h + 28; k += 5) { double x = CX + (k - h) * HPD; int kk = ((k % 360) + 360) % 360; v.line(x, y0, x, y0 + (kk % 10 ? 8 : 14), kWhite, 2.2); if (kk % 10 == 0) v.text(x, y0 + 29, fmt("%d", kk / 10), kk % 30 ? 14 : 16.5, kWhite, C); }
    v.pop();
    if (tru) { v.fillRect(CX - 26, y1 + 1, 52, 18, kBack); v.rect(CX - 26, y1 + 1, 52, 18, kCyan, 1.8); v.text(CX, y1 + 10, "TRUE", 12, kCyan, C); } double dt = wrap180(p.g("att/track-mag-deg") + dv - h); if (p.g("vel/gs-kt") > 30) { double x = CX + clampd(dt, -24, 24) * HPD, y = y0 + 9; v.poly({{x, y - 9}, {x + 6, y}, {x, y + 9}, {x - 6, y}}, kGreen, 2.6, true); }
    v.poly({{x0, y1}, {x0, y0}, {x1, y0}, {x1, y1}}, kWhite, 2.2);
    if (p.has("ap/target-hdg-deg") && !p.on("ap/hdg-managed")) { double d = wrap180(p.g("ap/target-hdg-deg") + dv - h);
        if (std::fabs(d) < 24) { double x = CX + d * HPD; v.poly({{x, y0}, {x - 9, y0 - 15}, {x + 9, y0 - 15}}, kCyan, 2.6, true); } else v.text(d > 0 ? x1 - 2 : x0 + 2, y0 - 12, fmt("%03.0f", wrap360(p.g("ap/target-hdg-deg"))), 14.5, kCyan, d > 0 ? RT : L); }
    if (lsOn(f, side)) { double c = p.g("nav/ils/course-deg") + dv, d = wrap180(c - h);
        if (std::fabs(d) < 24) { double x = CX + d * HPD; v.line(x, y0 - 13, x, y0 + 12, kMag, 2.8); v.line(x - 7, y0 - 2, x + 7, y0 - 2, kMag, 2.8); }
        else { double x = d > 0 ? x1 - 22 : x0 - 12; v.fillRect(x, y0 + 10, 40, 23, rgb(0x000000)); v.rect(x, y0 + 10, 40, 23, kWhite, 2); v.text(x + 20, y0 + 21.5, fmt("%03.0f", c), 13, kMag, C); } }
    v.line(CX, 511, CX, 541, kYellow, 5);
}

void ils(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; if (!lsOn(f, side)) return;
    double gx = 420, ly = 477; for (int k : {-2, -1, 1, 2}) { v.circle(gx, CY + k * 56, 4.2, kWhite, 2.2); v.circle(CX + k * 56, ly, 4.2, kWhite, 2.2); }
    v.line(CX, ly - 13, CX, ly + 13, kYellow, 4.6);
    auto dia = [&](double x, double y, bool vert, double dev) { double w = vert ? 7.5 : 12, h = vert ? 12 : 7.5; double c = clampd(dev, -1, 1); bool half = std::fabs(dev) > 1.0; if (vert) y += -c * 112; else x += c * 112;
        std::vector<Pt> q = {{x, y - h}, {x + w, y}, {x, y + h}, {x - w, y}};
        if (half) { if (vert) q = dev > 0 ? std::vector<Pt>{{x - w, y}, {x, y - h}, {x + w, y}} : std::vector<Pt>{{x - w, y}, {x, y + h}, {x + w, y}}; else q = dev > 0 ? std::vector<Pt>{{x, y - h}, {x + w, y}, {x, y + h}} : std::vector<Pt>{{x, y - h}, {x - w, y}, {x, y + h}}; v.poly(q, kMag, 2.8); }
        else v.poly(q, kMag, 2.8, true); };
    if (p.on("nav/ils/loc-valid")) dia(CX, ly, false, p.g("nav/ils/loc-dev")); if (p.on("nav/ils/gs-valid")) dia(gx, CY, true, p.g("nav/ils/gs-dev"));
    v.text(376, 456, p.on("nav/ils/rnav") ? "FLS" : "ILS", 16, kMag);
    v.text(8, 531, p.s("nav/ils/ident"), 15.5, kMag); double fr = p.g("nav/ils/freq"); if (fr > 1000) fr /= 1000; if (fr > 0) v.num(8, 554, fr, 2, 15.5, kMag, L);
    if (p.g("nav/ils/dist-nm") > 0) { std::string s = p.g("nav/ils/dist-nm") < 20 ? fmt("%.1f", p.g("nav/ils/dist-nm")) : fmt("%.0f", p.g("nav/ils/dist-nm")); v.text(8, 577, s, 15.5, kMag); v.text(8 + v.textWidth(s + " ", 15.5), 578, "NM", 12.5, kCyan); }
}

void fma(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const double S = 16.5, r1 = 19, r2 = 45, r3 = 71; const double cx[5] = {64, 193, 324.5, 449, 570};
    auto cell = [&](double x, double y, const std::string& s, Col k, const char* key, double sz = 16.5, bool forceBox = false, Col bk = kWhite) {
        bool ch = f.st.changed(std::string("fma") + key, s, f.t); if (s.empty()) return; double w = v.textWidth(s, sz) + 9; v.text(x, y, s, sz, k, C);
        if (ch || forceBox) v.rect(x - w / 2, y - sz / 2 - 4.5, w, sz + 9, bk, 2.4); };
    // column 1: thrust + autobrake
    std::string th = p.s("ap/fma/thrust");
    if (th.rfind("MAN ", 0) == 0) { std::string b = th.substr(4); double w = std::max(v.textWidth(b, S), v.textWidth("MAN", S)) + 12; v.text(cx[0], r1, "MAN", S, kWhite, C);
        size_t pl = b.find('+'); if (pl == std::string::npos) pl = b.find('-'); if (b.rfind("FLX", 0) == 0 && pl != std::string::npos) { std::string A = b.substr(0, pl), B = b.substr(pl); while (!A.empty() && A.back() == ' ') A.pop_back(); double wa = v.textWidth(A, S), wt = wa + v.textWidth(B, S); v.text(cx[0] - wt / 2, r2 - 3, A, S, kWhite); v.text(cx[0] - wt / 2 + wa, r2 - 3, B, S, kCyan); w = wt + 12; }
        else v.text(cx[0], r2 - 3, b, S, kWhite, C);
        v.rect(cx[0] - w / 2, r1 - 13, w, r2 - r1 + 23, kWhite, 2.4); }
    else if (th == "A.FLOOR" || th == "TOGA LK") cell(cx[0], r1, th, kGreen, "th", S, f.flash(), kAmber); else cell(cx[0], r1, th, kGreen, "th");
    double tla = std::max(p.g("controls/tla-1"), p.g("controls/tla-2")); bool gnd = p.on("gear/left/wow"), at = p.on("ap/athr"); std::string l3 = p.s("ap/fma/thrust-3"); Col k3 = kWhite;
    if (l3.empty()) { int ab = p.on("controls/autobrake-arm", 1) ? (int)p.g("controls/autobrake") : 0; if (ab && (gnd || p.on("gear/left/pos", 1))) { const double av = p.g("controls/autobrake"); const bool a380 = p.s("cfg/type").rfind("A380", 0) == 0, btv = std::fabs(av - 1.25) < .01; l3 = btv ? "BTV" : std::string("BRK ") + (ab == 3 ? (a380 && p.on("gear/autobrake-hi") ? "HI" : "RTO") : av > 2.1 ? "3" : ab == 2 ? (a380 ? "2" : "MED") : "LO"); k3 = p.on("sys/brakes/autobrake-active") ? kGreen : kCyan; }
        if (at && !gnd && p.g("pos/ra-ft") > 1500 && (tla > .74 || tla < .6) && tla < .97) { if (f.flash()) l3 = tla > .74 ? "LVR CLB" : "LVR CLB", k3 = kWhite; else l3 = ""; } }
    if (!l3.empty()) v.text(cx[0], r3, l3, 14.5, k3, C);
    // columns 2-3
    std::string land = p.s("ap/fma/land"), msg = p.s("ap/fma/msg");
    if (!land.empty()) cell((cx[1] + cx[2]) / 2, r1, land, kGreen, "land", S);
    else { if (p.on("ap/vs-prot")) cell(cx[1], r1, p.s("ap/fma/vert"), kGreen, "ve", 16.5, f.flash(), kAmber); else cell(cx[1], r1, p.s("ap/fma/vert"), kGreen, "ve"); cell(cx[2], r1, p.s("ap/fma/lat"), kGreen, "la"); }
    cell(cx[1], r2, p.s("ap/fma/vert-armed"), kCyan, "va", 15.5); cell(cx[2], r2, p.s("ap/fma/lat-armed"), kCyan, "lA", 15.5);
    if (p.s("fbw/law") == "DIRECT") { msg = gnd ? "" : "USE MAN PITCH TRIM"; v.text((cx[1] + cx[2]) / 2, r3, msg, 14.5, kAmber, C); } else if (!msg.empty()) { size_t b = msg.find('|'); Col mk = kWhite; if (b != std::string::npos) { mk = colorByName(msg.substr(0, b)); msg = msg.substr(b + 1); } v.text((cx[1] + cx[2]) / 2, r3, msg, 14.5, mk, C); }
    // column 4: approach capability + minima
    cell(cx[3], r1, p.s("ap/fma/app-cat"), kWhite, "ac", 15.5); cell(cx[3], r2, p.s("ap/fma/appr"), kWhite, "ap", 14);
    double mb = p.g("fms/baro-min-ft"), mr = p.g("fms/radio-min-ft"); if ((mb > 0 || mr > 0) && !p.s("ap/fma/app-cat").empty()) { v.text(396, r3, mb > 0 ? "BARO" : "RADIO", 12.5, kWhite); v.text(504, r3, fmt("%.0f", mb > 0 ? mb : mr), 13.5, kCyan, RT); }
    // column 5
    bool a1 = p.on("ap/ap1"), a2 = p.on("ap/ap2"); cell(cx[4], r1, a1 && a2 ? "AP1+2" : a1 ? "AP1" : a2 ? "AP2" : "", kWhite, "c1", S); cell(cx[4], r2, p.on("ap/fd") ? "1FD2" : "", kWhite, "c2", S);
    if (at) cell(cx[4], r3, "A/THR", p.on("ap/athr-active", 1) ? kWhite : kCyan, "c3", S, !p.on("ap/athr-active", 1));
}

void lower(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; bool gnd = p.on("gear/left/wow");
    flapGraphic(f, 18, 700, 1);
    // pitch trim: shown on ground (T.O THS FOR …)
    if (gnd) {
        double cg = p.g("mass/cg-pct-mac", 28), trim = p.g("surf/stab"); double set = clampd(43 - (trim - 0) * 3.0, 15, 48); if (p.has("fms/ths-for")) set = p.g("fms/ths-for");
        double x = 447, y = 602, w = 91, h = 186;
        v.fillRound(x, y, w, h, 3, rgb(0x5E7183)); v.poly({{x + 1.5, y + h - 1}, {x + 1.5, y + 1.5}, {x + w - 1, y + 1.5}}, rgb(0xB9CBDA), 3); v.poly({{x + 1.5, y + h - 1.5}, {x + w - 1.5, y + h - 1.5}, {x + w - 1.5, y + 1.5}}, rgb(0x2C3843), 3);
        v.fillRect(x + 18, y + 18, 26, h - 36, rgb(0x000000)); v.rect(x + 18, y + 18, 26, h - 36, rgb(0x31414F), 2); v.fillRect(x + 58, y + 14, 16, h - 28, rgb(0x000000));
        double cyc = std::fmod(set * 4, 24); for (double q = -24; q < h; q += 24) { double a = std::max(y + 14, y + 14 + q + cyc), b = std::min(y + h - 14, y + 14 + q + cyc + 12); if (b > a) v.fillRect(x + 60, a, 12, b - a, rgb(0xEDF0F2)); }
        auto Yc = [&](double c) { return y + h - 24 - (c - 15) / 33 * (h - 48); }; v.rect(x + 21, Yc(42.4), 20, Yc(20) - Yc(42.4), kGreen, 3); v.rect(x + 25, Yc(cg + 2.2), 12, Yc(cg - 2.2) - Yc(cg + 2.2), kMag, 2.6);
        double yp = Yc(set); v.fill({{x + 15, yp}, {x - 1, yp - 9}, {x - 1, yp + 9}}, kGreen); v.line(x + 19, yp, x + 43, yp, kGreen, 2.6);
        v.text(261, 696, "T.O THS FOR", 12, kWhite); v.num(429, 696, set, 1, 14, kGreen, RT); v.text(431, 697, "%", 12, kCyan);
        v.rect(545, 684, 62, 25, kMag, 2.2); v.num(589, 696.5, cg, 1, 13.5, kMag, RT); v.text(592, 696.5, "%", 12, kCyan);
        v.text(200, 641, "RUD TRIM", 11.5, kWhite, C); v.rect(168, 652, 64, 9, kWhite, 2); double rt = clampd(p.g("controls/rudder-trim-deg") / 25, -1, 1) * 30; double q = 200 + rt; v.fill({{q, 650}, {q + 6, 656.5}, {q, 663}, {q - 6, 656.5}}, kCyan);
    } else {
        double sb = p.g("controls/speedbrake"); double y = 624; auto memo = [&](const std::string& s, Col k) { v.text(270, y, s, 14.5, k); y += 27; };
        if (sb > .02) memo("SPD BRK", p.g("eng/1/n1") > 50 ? kAmber : kGreen); else if (p.on("controls/spoilers-armed")) memo("GND SPLRs ARMED", kGreen);
        if (p.on("warn/gear-not-down")) memo("L/G NOT DOWN", kRed);
        std::string law = p.s("fbw/law"); if (!law.empty() && law != "NORMAL") memo(law + " LAW : PROT LOST", kAmber);
        double st = p.g("controls/flaps"); if (st >= 1 && p.g("spd/vmax") > 0) { v.text(270, y, "SPD MAX", 14.5, kWhite); v.text(374, y, fmt("%.0f", p.g("spd/vmax")), 15, kCyan); v.text(414, y, "KT", 12.5, kCyan); y += 27; }
    }
}
} // namespace

double altInd(Frame& f, int side) { double a = f.p.g("pos/alt-ind-ft"); if (f.p.has("controls/baro-std")) return a; return std_(f, side) ? a + (1013.25 - f.p.g("air/qnh-hpa", 1013.25)) * 27.3 : a; }
bool std_(Frame& f, int side) { const char* n = side ? "controls/efis-r-std" : "controls/efis-l-std"; if (f.p.has(n)) return f.p.on(n); if (f.p.has("controls/baro-std")) return f.p.on("controls/baro-std"); return f.p.g("pos/alt-msl-ft") > f.p.g("fms/trans-alt-ft", 7000) + 500; }
double qnh(Frame& f) { double q = f.p.g("controls/baro-hpa"); return q > 800 ? q : f.p.g("air/qnh-hpa", 1013.25); }
bool lsOn(Frame& f, int side) { const char* n = side ? "controls/efis-r-ls" : "controls/efis-l-ls"; if (!f.p.on("nav/ils/tuned")) return false; if (f.p.has(n)) return f.p.on(n); if (f.p.has("controls/baro-std")) return f.p.on("controls/baro-std"); return f.p.g("nav/ils/dist-nm") < 30; }

void flapGraphic(Frame& f, double x, double y, double k) {
    Canvas& v = f.v; Props& p = f.p; double sl = p.g("surf/slat-pos"), fl = p.g("surf/flap-pos"); int lev = (int)std::lround(p.g("controls/flaps")); double ias = p.g("vel/ias-kt"); (void)k;
    double tS[5] = {0, .75, .75, .75, 1}, tF[5] = {0, .43, .53, .70, 1}; double wantS = tS[clampi(lev)], wantF = lev == 1 && ias > 205 ? 0 : tF[clampi(lev)]; bool gd = p.g("gear/nose/pos", 0) > .01 || p.g("gear/left/pos", 0) > .01;
    v.push(); v.move(x, y);
    // wing cross-section
    std::vector<Pt> w = {{56, 6}, {58, -1}, {68, -7}, {86, -9}, {104, -8}, {118, -3}, {126, 5}}; v.poly(w, kWhite, 2.6); v.line(56, 6, 126, 6, kWhite, 2.6);
    bool ext = lev > 0 || sl > .01 || fl > .01; bool movS = std::fabs(sl - wantS) > .04, movF = std::fabs(fl - wantF) > .05;
    if (ext) {
        Pt s0{50, 2}, sE{4, 14}, f0{132, 3}, fE{212, 42};
        // scale dots
        for (double q : {.75, 1.0}) v.fill({{lerp(s0.x, sE.x, q) - 1, lerp(s0.y, sE.y, q) + 6}, {lerp(s0.x, sE.x, q) + 7, lerp(s0.y, sE.y, q) + 4}, {lerp(s0.x, sE.x, q) + 2, lerp(s0.y, sE.y, q) + 11}}, kWhite);
        for (double q : {.43, .53, .70, 1.0}) v.fill({{lerp(f0.x, fE.x, q) - 4, lerp(f0.y, fE.y, q) + 7}, {lerp(f0.x, fE.x, q) + 5, lerp(f0.y, fE.y, q) + 11}, {lerp(f0.x, fE.x, q) - 4, lerp(f0.y, fE.y, q) + 13}}, kWhite);
        v.text(6, -6, "S", 11.5, kWhite, C); v.text(206, 10, "F", 11.5, kWhite, C);
        Pt sp{lerp(s0.x, sE.x, sl), lerp(s0.y, sE.y, sl)}, fp{lerp(f0.x, fE.x, fl), lerp(f0.y, fE.y, fl)};
        v.line(s0.x, s0.y, sp.x, sp.y, kGreen, 2.6); v.poly({{sp.x + 6, sp.y - 5}, {sp.x - 4, sp.y - 1}, {sp.x - 6, sp.y + 7}, {sp.x + 5, sp.y + 4}}, kGreen, 2.6, true);
        v.line(f0.x, f0.y, fp.x, fp.y, kGreen, 2.6); v.poly({{fp.x - 7, fp.y - 5}, {fp.x + 7, fp.y + 5}, {fp.x - 3, fp.y + 5}}, kGreen, 2.6, true);
        if (movS && ext) { Pt q{lerp(s0.x, sE.x, wantS), lerp(s0.y, sE.y, wantS)}; v.poly({{q.x + 6, q.y - 5}, {q.x - 4, q.y - 1}, {q.x - 6, q.y + 7}, {q.x + 5, q.y + 4}}, kCyan, 2, true); }
        if (movF && ext) { Pt q{lerp(f0.x, fE.x, wantF), lerp(f0.y, fE.y, wantF)}; v.poly({{q.x - 7, q.y - 5}, {q.x + 7, q.y + 5}, {q.x - 3, q.y + 5}}, kCyan, 2, true); }
        std::string n = lev == 0 ? "0" : lev == 1 ? (wantF > 0 ? "1+F" : "1") : lev == 4 ? "FULL" : fmt("%d", lev); v.text(90, 24, n, 15.5, (movS || movF) ? kCyan : kGreen, C);
    }
    // speedbrake / ground spoilers over the wing
    double sp = 0; for (int i = 1; i <= 7; i++) sp = std::max(sp, p.gs(fmt("surf/spoiler-l%d", i))); if (p.on("controls/spoilers-armed") || sp > 1) { double a = clampd(sp / 45, 0, 1); Col c = sp > 1 ? kGreen : kCyan;
        for (int i = 0; i < 3; i++) { double X = 86 + i * 11; v.line(X, -11, X + 3 + 6 * (1 - a), -18 - 9 * a, i == 0 && sp < 1 ? c : sp > 1 ? c : kWhite, 2.4); } if (sp < 1) v.fill({{80, -27}, {90, -27}, {85, -16}}, kCyan); }
    // gear
    if (gd) { double g = std::min(p.g("gear/left/pos"), p.g("gear/right/pos")); Col c = g > .99 ? kGreen : kRed; double gy = 48; std::vector<Pt> q = {{74, gy - 8}, {106, gy - 8}, {90, gy + 13}}; v.poly(q, c, 2.6, true); if (g > .99) for (double X : {82., 90., 98.}) v.line(X, gy - 8, X, gy + 13 - std::fabs(X - 90) * 1.35, c, 2.2); }
    v.pop();
}

void pfdStatic(Canvas& v) {
    for (double x : {128., 258., 391., 507.}) v.line(x, 4, x, 82, kWhite, 2.4);
    v.line(0, 596, 632, 596, kGrey, 2.6); v.line(254, 596, 254, 790, kGrey, 2.6);
}
// TAXI key: the fin camera above and the camera under the nose below, with marks for the outer edges of the main wheels and for the nose wheels. The picture goes away by itself above 60 kt
bool taxiView(Frame& f, int side) {
    Canvas& v = f.v; if (!f.p.on(side ? "controls/efis-r-taxi" : "controls/efis-l-taxi") || f.p.g("vel/gs-kt") > 60) return false;
    struct Cam { double ex, ez, pitch, fov; }; static const Cam cam[2] = {{60.75, 9.95, -13, 58}, {7.45, -3.16, -16, 70}}; const CGRect box[2] = {CGRectMake(4, 88, 626, 352), CGRectMake(4, 446, 626, 346)};
    for (int k = 0; k < 2; k++) {
        const CGRect r = box[k]; const double h = r.size.width / 1.6, y0 = r.origin.y + (r.size.height - h) / 2; v.push(); v.clip(r.origin.x, r.origin.y, r.size.width, r.size.height); const bool ok = f.st.camera && f.st.camera(v.c, CGRectMake(r.origin.x, y0, r.size.width, h), k);
        if (!ok) v.text(CGRectGetMidX(r), CGRectGetMidY(r), "CAMERA STARTING", 17, kAmber, C);
        else {     // a point on the ground (aircraft axes: x aft, y right) in the picture
            auto P = [&](double x, double y) { const Cam& q = cam[k]; const double s = std::sin(q.pitch * M_PI / 180), c = std::cos(q.pitch * M_PI / 180), dx = x - q.ex, dz = -5.75 - q.ez, z = -c * dx + s * dz, u = s * dx + c * dz, t = std::tan(q.fov * M_PI / 360); return Pt{CGRectGetMidX(r) + y / (z * t * 1.6) * r.size.width / 2, y0 + h / 2 - u / (z * t) * h / 2}; };
            const Col mg = kMag; if (k == 0) for (int d = -1; d <= 1; d += 2) { const Pt a = P(16, d * 6.4), b = P(2, d * 6.4), e = P(2, d * 5.0); v.line(a.x, a.y, b.x, b.y, mg, 3); v.line(b.x, b.y, e.x, e.y, mg, 3); }
            else for (int d = -1; d <= 1; d += 2) { const Pt a = P(4.6, d * 0.62), b = P(1.6, d * 0.62), e = P(1.6, d * 0.3); v.line(a.x, a.y, b.x, b.y, mg, 3); v.line(b.x, b.y, e.x, e.y, mg, 3); }
        }
        v.pop(); v.rect(r.origin.x, r.origin.y, r.size.width, r.size.height, kGrey, 2.2);
    }
    v.fill({{12, 96}, {118, 96}, {118, 126}, {12, 126}}, Col(0, 0, 0, 1)); v.text(18, 112, "GS", 17, kWhite); v.text(108, 112, fmt("%.0f", f.p.g("vel/gs-kt")), 22, kGreen, RT); return true;
}
void pfd(Frame& f, int side) {     // red flags where a source is missing: attitude and heading from the inertial units, speed and height from the air data part
    if (taxiView(f, side)) { fma(f); return; }
    Canvas& v = f.v; const bool att = f.p.on("sys/adirs", 1), air = f.p.on("sys/adr-data", 1), hdg = f.p.on("sys/adirs-hdg", 1);
    if (att) { attitude(f, side); if (air) ils(f, side); } else { v.poly(sphere(), kWhite.alpha(0), 2, true); v.text(CX, CY, "ATT", 24, kRed, C); }
    if (air) { speedTape(f, side); altTape(f, side); vsi(f); metric(f, side); }
    else { v.text(43, CY, "SPD", 20, kRed, C); v.text(490, CY, "ALT", 20, kRed, C); v.text(570, CY - 22, "V", 17, kRed, C); v.text(570, CY, "/", 17, kRed, C); v.text(570, CY + 22, "S", 17, kRed, C); v.line(SX0, TY0, SX1 + 23, TY0, kRed, 2.4); v.line(SX0, TY1, SX1 + 23, TY1, kRed, 2.4); v.line(AX0, TY0, AX1 + 25, TY0, kRed, 2.4); v.line(AX0, TY1, AX1 + 25, TY1, kRed, 2.4); }
    if (hdg) heading(f, side); else v.text(CX, 551, "HDG", 20, kRed, C);
    fma(f); lower(f);
}
} // namespace av::a350
