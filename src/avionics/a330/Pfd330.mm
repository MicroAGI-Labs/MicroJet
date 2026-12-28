// Primary flight display of the A330/A340 (EIS2): flight mode annunciator, speed tape, attitude, altitude tape, vertical speed, ILS scales, heading tape.
#include "A330.h"
namespace av::a330 {
namespace {
constexpr double CX = 279, CY = 326, R = 168, HW = 148, BAND = 126, PPD = 7.05, HPD = 6.1;
constexpr double SX0 = 20, SX1 = 92, AX0 = 470, AX1 = 525, TY0 = 160, TY1 = 492, SPX = 4.0, APX = 0.29, VX = 580;
const Col kSk = rgb(0x3A86E8), kGr = rgb(0x8A5222), kTp = rgb(0x5B6670);
std::vector<Pt> sphere() {
    static std::vector<Pt> p; if (!p.empty()) return p; const double a = std::asin(HW / R) / kD2R;
    for (double d = -a; d <= a + 1e-6; d += a / 40) p.push_back(polar(CX, CY, R, d)); for (double d = 180 - a; d <= 180 + a + 1e-6; d += a / 40) p.push_back(polar(CX, CY, R, d)); return p;
}
double vsPix(double fpm) { const double a = std::fabs(fpm), s = fpm < 0 ? 1 : -1; return s * interp(a, {{0, 0}, {500, 48}, {1000, 96}, {1500, 117}, {2000, 138}, {6000, 176}, {7000, 184}}); }
bool normalLaw(Props& p) { const std::string l = p.s("fbw/law"); return l.empty() || l == "NORMAL"; }
void box(Canvas& v, double x, double y, const std::string& s, double sz, Col k) { const double w = v.textWidth(s, sz) + 14; v.fillRect(x - w / 2, y - sz * .72, w, sz * 1.44, kBack); v.text(x, y, s, sz, k, C); }

void attitude(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const double pitch = p.g("att/pitch-deg"), roll = p.g("att/roll-deg"), ra = p.g("pos/ra-ft", 99999), hdg = p.g("att/hdg-mag-deg"); const bool gnd = onGround(p), normal = normalLaw(p), direct = p.s("fbw/law") == "DIRECT";
    v.push(); v.clipPoly(sphere()); v.move(CX, CY); v.rot(-roll); const double hy = clampd(pitch * PPD, -BAND, BAND);
    v.fillRect(-R - 5, -R - 5, 2 * R + 10, R + 5 + hy, kSk); v.fillRect(-R - 5, hy, 2 * R + 10, R + 10 - hy, kGr);
    v.push(); v.clip(-R - 5, -BAND, 2 * R + 10, 2 * BAND); v.move(0, pitch * PPD); v.line(-R, 0, R, 0, kWhite, 2.4);
    for (int k = -4; k <= 4; k++) { const double h = std::floor(hdg / 10 + k) * 10, x = wrap180(h - hdg) * HPD; v.line(x, 0, x, 8, kWhite, 2.2); }
    for (int d = -36; d <= 36; d++) {
        const double q = d * 2.5; if (d == 0 || std::fabs(q) > 85 || std::fabs(pitch - q) > 20) continue; const double y = -q * PPD; const int m = std::abs(d) % 4; if (std::fabs(q) > 30 && m) continue;
        const double w = m == 0 ? 38 : m == 2 ? 19 : 9.5; v.line(-w, y, w, y, kWhite, 2.2); if (m == 0 && std::fabs(y + pitch * PPD) < BAND - 11) { const std::string s = fmt("%d", (int)std::fabs(q)); v.text(-55, y, s, 13.5, kWhite, C); v.text(55, y, s, 13.5, kWhite, C); }
        if (std::fabs(q) >= 40 && m == 0) { const double s = q > 0 ? 1 : -1; for (int k = 0; k < 1; k++) v.poly({{-30, y + s * 24}, {0, y + s * 44}, {30, y + s * 24}}, kRed, 5); }      // return to the horizon
    }
    // limits of the pitch attitude: green = in normal law, amber x without the protections
    if (!direct) for (double q : {30.0, -15.0}) { const double y = -q * PPD; for (int s : {-1, 1}) if (normal) for (int k : {-1, 1}) v.line(s * 23, y + k * 3, s * 38, y + k * 3, kGreen, 2.6); else { v.line(s * 25, y - 5, s * 37, y + 5, kAmber, 2.6); v.line(s * 25, y + 5, s * 37, y - 5, kAmber, 2.6); } }
    v.pop(); v.line(-R, -BAND, R, -BAND, kWhite, 2.2); if (const double yl = std::min(BAND, hy + std::max(0.0, ra)); yl > hy + 1.5) v.line(-R, yl, R, yl, kWhite, 2.2); v.pop();
    // roll index with the sideslip (beta target with an engine out) under it
    v.push(); v.move(CX, CY); v.rot(-roll); v.poly({{0, -R + 3}, {-13, -R + 21}, {13, -R + 21}}, kYellow, 2.6, true);
    double tl = 0; for (int e = 1; e <= nEng(p); e++) tl = std::max(tl, tla(p, e)); const bool target = engOut(p) && !gnd && tl > .78 && p.g("controls/flaps") > 0;
    const double slip = clampd(target || (!gnd && std::fabs(p.g("acc/ny")) < 1e-9) ? p.g("air/beta-deg") * 3 : -p.g("acc/ny") * 90, -30, 30);      // it moves like a ball: to the side of the pedal that brings it back; as beta target it shows the sideslip itself
    v.poly({{-15 + slip, -R + 25}, {15 + slip, -R + 25}, {20 + slip, -R + 34}, {-20 + slip, -R + 34}}, target ? kBlue : kYellow, 2.6, true); v.pop();
    for (int s : {-1, 1}) for (int d : {10, 20, 30, 45}) { v.push(); v.move(CX, CY); v.rot(s * d); if (d == 45) v.line(0, -R - 1, 0, -R - 15, kWhite, 2.2); else { const double h = d == 30 ? 15 : 11, w = d == 30 ? 10 : 9; v.rect(-w / 2, -R - 1.5 - h, w, h, kWhite, 2.2); } v.pop(); }
    v.poly({{CX, CY - R - 1}, {CX - 11, CY - R - 16}, {CX + 11, CY - R - 16}}, kYellow, 2.6, true);
    if (!direct) for (int s : {-1, 1}) { v.push(); v.move(CX, CY); v.rot(s * 67); if (normal) { v.line(-4, -R - 2, -4, -R - 13, kGreen, 2.8); v.line(3, -R - 2, 3, -R - 13, kGreen, 2.8); } else { v.line(-5, -R - 2, 5, -R - 12, kAmber, 2.8); v.line(5, -R - 2, -5, -R - 12, kAmber, 2.8); } v.pop(); }

    const bool trk = p.on("ap/trk-fpa"), fd = p.on("ap/fd") && !p.on("ap/bank-45"), nav = source(p, side).nav; const double fpa = p.g("att/fpa-deg"), dr = wrap180(p.g("att/track-mag-deg") - hdg); double bx = 0, by = 0;
    if (trk && p.g("vel/gs-kt") > 40 && !gnd && nav) {     // the bird
        const double c = std::cos(roll * kD2R), s = std::sin(roll * kD2R), dx = dr * HPD, dy = (pitch - fpa) * PPD; bx = dx * c + dy * s; by = -dx * s + dy * c; if (const double m = std::hypot(bx, by); m > 132) { bx *= 132 / m; by *= 132 / m; }
        for (int i = 0; i < 2; i++) { const Col q = i ? kGreen : kBack; const double w = i ? 2.4 : 5.4, X = CX + bx, Y = CY + by; v.circle(X, Y, 7, q, w); v.line(X - 19, Y, X - 7, Y, q, w); v.line(X + 7, Y, X + 19, Y, q, w); v.line(X, Y - 7, X, Y - 14, q, w); }
    }
    const double fr = p.g("ap/fd-roll-deg"), fp = p.g("ap/fd-pitch-deg");
    if (fd && !gnd && trk && nav) {                          // flight path director: the ends of a line that turns with the bank order, around the bird
        const double px = CX + bx, py = CY + by + clampd(-fp * PPD, -60, 60); v.push(); v.move(px, py); v.rot(clampd(fr, -45, 45)); for (int i = 0; i < 2; i++) { const Col q = i ? kGreen : kBack; const double w = i ? 2.6 : 5.2; v.line(-52, 0, 52, 0, q, w); for (int s : {-1, 1}) v.poly({{s * 52., 0}, {s * 68., -7}, {s * 68., 7}}, q, w, true); } v.pop();
    } else if (fd && !gnd) {
        const double px = clampd(fr * 2.2, -74, 74), py = clampd(-fp * PPD, -74, 74); for (int i = 0; i < 2; i++) { const Col k = i ? kGreen : rgb(0x04210a); const double w = i ? 3.4 : 5.6; v.line(CX - 78, CY + py, CX + 78, CY + py, k, w); v.line(CX + px, CY - 78, CX + px, CY + 78, k, w); }
    } else if (fd && gnd && p.g("vel/ias-kt") > 5 && p.on("nav/ils/loc-valid")) { const double px = clampd(p.g("nav/ils/loc-dev") * 60, -60, 60); v.fillRect(CX + px - 4.5, CY + 9, 9, 48, kBack); v.rect(CX + px - 4.5, CY + 9, 9, 48, kGreen, 2.6); }
    for (int s : {-1, 1}) { std::vector<Pt> q = {{-143, -6.5}, {-78, -6.5}, {-78, 21}, {-89, 21}, {-89, 5.5}, {-143, 5.5}}; for (auto& a : q) { a.x = CX + (s < 0 ? a.x : -a.x); a.y += CY; } v.fill(q, kBack); v.poly(q, kYellow, 2.6, true); }
    v.fillRect(CX - 5.5, CY - 5.5, 11, 11, kBack); v.rect(CX - 5.5, CY - 5.5, 11, 11, kYellow, 2.6);
    if (gnd && anyEng(p, "running") && p.g("vel/ias-kt") < 100) {     // the order of the sidesticks, on the ground only
        for (int sx : {-1, 1}) for (int sy : {-1, 1}) v.poly({{CX + sx * 94, CY + sy * 87}, {CX + sx * 115, CY + sy * 87}, {CX + sx * 115, CY + sy * 66}}, kWhite, 2.4);
        const double x = CX + clampd(p.g("controls/roll"), -1, 1) * 115, y = CY + clampd(p.g("controls/pitch"), -1, 1) * 87; for (int s : {-1, 1}) { v.poly({{x + s * 4, y - 17}, {x + s * 4, y - 4}, {x + s * 17, y - 4}}, kWhite, 2.2); v.poly({{x + s * 4, y + 17}, {x + s * 4, y + 4}, {x + s * 17, y + 4}}, kWhite, 2.2); }
    }
    if (ra < 2500) { double r = ra; r = r > 50 ? std::round(r / 10) * 10 : r > 5 ? std::round(r / 5) * 5 : std::round(std::max(-5.0, r)); const double dh = p.g("fms/radio-min-ft"); v.text(CX, CY + 144, fmt("%.0f", r), ra < 400 ? 21 : 17, (dh > 0 ? ra < dh + 100 : ra < 400) ? kAmber : kGreen, C); if (dh > 0 && ra <= dh && !gnd && f.flash()) box(v, CX, CY + 112, "DH", 18, kAmber); }
    struct M { const char* p; const char* s; Col k; double y; }; static const M ms[] = {{"warn/stall", "STALL  STALL", kRed, -58}, {"warn/overspeed", "OVERSPEED", kRed, -58}};
    for (auto& m : ms) if (p.on(m.p) && f.flash()) box(v, CX, CY + m.y, m.s, 17, m.k);
    if (f.flash()) { const int w = (int)p.g("warn/ws-ahead"); if (p.on("warn/windshear")) box(v, CX, CY + 64, "WINDSHEAR", 17, kRed); else if (p.on("warn/pull-up")) box(v, CX, CY + 64, "PULL UP", 17, kRed); else if (w) box(v, CX, CY + 64, "W/S AHEAD", 17, w > 1 ? kRed : kAmber); else if (p.on("warn/terrain") || p.on("warn/sink-rate")) box(v, CX, CY + 64, "GND PROX", 17, kAmber); }
    (void)side;
}

void speedTape(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const bool bk = p.on("sys/spd-backup"), gnd = onGround(p), normal = normalLaw(p); const double ias = std::max(30.0, bk ? p.g("air/ias-backup-kt") : p.g("vel/ias-kt")); const int fl = (int)std::lround(p.g("controls/flaps"));
    auto Y = [&](double k) { return CY - (k - ias) * SPX; }; if (bk) v.text(56, TY0 - 34, "BKUP SPD", 12.5, kAmber, C);
    v.push(); v.clip(0, TY0, 140, TY1 - TY0); v.fillRect(SX0, TY0, SX1 - SX0, std::min(TY1, Y(30)) - TY0, kTp);
    for (int k = std::max(30, (int)((ias - 45) / 10) * 10); k <= ias + 45; k += 10) { const double y = Y(k); if (y > TY1 + 12 || y < TY0 - 12) continue; v.line(SX1 - 14, y, SX1, y, kWhite, 2.4); if (k % 20 == 0) v.text(SX1 - 18, y, fmt("%03d", k), 16.5, kWhite, RT); }
    const double vmax = p.g("spd/vmax"), vls = p.g("spd/vls"), vap = p.g("spd/valpha-prot"), vam = p.g("spd/vsw"), x0 = SX1 + 1, w = 12;
    if (vmax > 0) if (const double y = Y(vmax); y > TY0) { v.fillRect(x0, TY0, w, y - TY0, kRed); for (double q = y - 8; q > TY0 - 8; q -= 15.5) v.fillRect(x0 + .5, q - 7.5, w - 4.5, 7.5, kBack); }
    if (!gnd) {
        const double low = normal ? (vap > 0 ? vap : 0) : vam;      // lower end of the VLS strip
        if (vls > 0) if (const double y = Y(vls); y < TY1) v.poly({{x0, y}, {x0 + 7, y}, {x0 + 7, std::min(Y(low), TY1 + 3)}}, kAmber, 2.6);
        if (normal) {
            if (vap > 0) if (const double y = Y(vap), ye = std::min(TY1, Y(vam)); y < TY1) { v.fillRect(x0, y, w, ye - y, kAmber); for (double q = y + 4; q < ye; q += 13) v.fillRect(x0 + .5, q, w - 4, std::min(7.0, ye - q), kBack); v.rect(x0 + .8, y, w - 1.6, std::max(0.0, ye - y), kAmber, 1.6); }
            if (vam > 0) if (const double y = Y(vam); y < TY1) v.fillRect(x0, y, w, TY1 - y, kRed);
        } else if (vam > 0) if (const double y = Y(vam); y < TY1) { v.fillRect(x0, y, w, TY1 - y, kRed); for (double q = y + 4; q < TY1; q += 15.5) v.fillRect(x0 + .5, q, w - 4.5, 7.5, kBack); }      // VSW in alternate and direct law
    }
    auto bug = [&](double s, const char* tx, Col k) { if (s <= 0) return; const double y = Y(s); v.line(SX1 - 4, y, SX1 + 13, y, k, 2.8); v.text(SX1 + 17, y, tx, 17, k); };
    if (gnd) { bug(vSpeed(p, "fms/v1-man", "spd/v1"), "1", kCyan); if (const double vr = vSpeed(p, "fms/vr-man", "spd/vr"); vr > 0) v.circle(SX1 + 9, Y(vr), 6.5, kCyan, 2.8); }
    else {
        if (fl == 0) { if (const double gd = p.g("spd/green-dot"); gd > 0) { v.circle(SX1, Y(gd), 6, kBack, 6); v.circle(SX1, Y(gd), 6, kGreen, 3); } } else if (fl == 1) bug(p.g("spd/s-speed"), "S", kGreen); else if (fl < 4) bug(p.g("spd/f-speed"), "F", kGreen);
        if (const double vf = p.g("spd/vfe-next"); vf > 0 && p.g("pos/alt-msl-ft") < 20000 && fl < 4) for (int k : {-3, 3}) v.line(SX1 - 6, Y(vf) + k, SX1 + 10, Y(vf) + k, kAmber, 2.6);
        if (fl == 0 && vmax > 0 && normal) for (int k : {-3, 3}) v.line(SX1 - 14, Y(vmax + 4) + k, SX1 - 1, Y(vmax + 4) + k, kGreen, 2.4);     // where the high speed protection starts
    }
    if (const double tr = p.g("vel/accel-kt-per-s") * 10; std::fabs(tr) > 2 && ias > 32) { const double y = Y(ias + tr), yy = clampd(y, TY0 + 3, TY1 - 3), s = tr > 0 ? 1 : -1, x = SX1 - 7; v.line(x, CY, x, yy, kYellow, 2.6); if (yy == y) v.poly({{x - 6, y + s * 10}, {x, y}, {x + 6, y + s * 10}}, kYellow, 2.6); }
    v.pop(); v.line(SX0, TY0, SX1 + 23, TY0, kWhite, 2.4); if (Y(30) > TY1) v.line(SX0, TY1, SX1 + 23, TY1, kWhite, 2.4);
    double tgt = p.g("spd/target-kt"); Col k = p.on("ap/spd-managed", 1) ? kMag : kCyan; if (tgt <= 0 && gnd) tgt = vSpeed(p, "fms/v2-man", "spd/v2"), k = kMag;
    if (tgt > 0) { const double y = Y(tgt); if (y < TY0) v.text(SX1 + 4, TY0 - 13, fmt("%.0f", tgt), 15.5, k, RT); else if (y > TY1) v.text(SX1 + 4, TY1 + 14, fmt("%.0f", tgt), 15.5, k, RT); else v.poly({{SX1 + 1, y}, {SX1 + 24, y - 12.5}, {SX1 + 24, y + 12.5}}, k, 2.8, true); }
    if (const double v1 = vSpeed(p, "fms/v1-man", "spd/v1"); gnd && v1 > 0 && Y(v1) < TY0) v.text(SX1 + 13, TY0 - 13, fmt("%.0f", v1), 15.5, kCyan, L);
    v.line(8, CY, SX0 + 3, CY, kYellow, 3.6); v.line(SX1 - 13, CY, SX1 + 6, CY, kYellow, 3.2); v.fill({{SX1 + 2, CY}, {SX1 + 19, CY - 6.5}, {SX1 + 19, CY + 6.5}}, kYellow);
    const double m = p.g("vel/mach"); bool& shown = f.st.ticked[side ? "mach-r" : "mach-l"]; shown = m > (shown ? .45 : .5); if (shown) v.text(SX0 + 4, TY1 + 38, fmt(".%03.0f", std::min(.999, m) * 1000), 19, kGreen);
}

void altTape(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const double alt = altInd(f, side), ra = p.g("pos/ra-ft", 99999), tgt = p.g("ap/target-alt-ft"), mda = p.g("fms/baro-min-ft"); auto Y = [&](double a) { return CY - (a - alt) * APX; }; const bool st = std_(f, side), man = p.on("ap/alt-managed");
    v.fillRect(AX0, TY0, AX1 - AX0, TY1 - TY0, kTp); v.push(); v.clip(AX0 - 8, TY0, 100, TY1 - TY0);
    for (int a = (int)std::floor((alt - 600) / 100) * 100; a <= alt + 600; a += 100) { const double y = Y(a); v.line(AX1 - 9, y, AX1, y, kWhite, 2.2); if (a % 500 == 0) { v.text(AX1 - 12, y, fmt("%03d", std::abs(a) / 100), 15.5, kWhite, RT); v.poly({{AX0 - 4, y - 6}, {AX0 + 3, y}, {AX0 - 4, y + 6}}, kWhite, 2.2); } }
    if (ra < 570) { const double y = Y(alt - ra); v.fillRect(AX1 - 1, y, 9.5, std::max(0.0, TY1 - y), kRed); }
    if (const double el = p.g("fms/ldg-elev-ft", -9999); el > -9999 && f.st.phase >= CLIMB_CRUISE && std::fabs(el - alt) < 570 && !st) { const double y = Y(el); v.line(AX0, y, AX1, y, kCyan, 3); }      // elevation of the landing runway
    if (std::fabs(tgt - alt) < 570) { const double y = Y(tgt); const Col k = man ? kMag : kCyan; for (int s : {-1, 1}) v.poly({{AX0 - 5, y + s * 7}, {AX0 - 5, y + s * 32}, {AX0 + 24, y + s * 32}, {AX0 + 24, y + s * 18}}, k, 2.8); v.poly({{AX0 - 5, y - 7}, {AX0 + 1, y}, {AX0 - 5, y + 7}}, k, 2.8); }
    v.pop(); v.line(AX0, TY0, AX1 + 25, TY0, kWhite, 2.4); v.line(AX0, TY1, AX1 + 25, TY1, kWhite, 2.4);
    if (std::fabs(tgt - alt) >= 570 && p.has("ap/target-alt-ft")) v.text(AX0 + 38, tgt > alt ? TY0 - 14 : TY1 + 15, st ? fmt("FL %.0f", tgt / 100) : fmt("%.0f", tgt), 16, man ? kMag : kCyan, C);
    // window with the turning drums; amber below the minimum, the frame flashes yellow near the selected altitude and amber when leaving it
    const double a = std::fabs(alt), bx = AX1 - 1; const Col kd = mda > 0 && alt < mda ? kAmber : kGreen; v.fillRect(AX0 + 1, CY - 17.5, bx - AX0, 35, kBack); v.fillRect(bx, CY - 26, 34, 52, kBack);
    const double hund = std::floor(a / 100), tens = a - hund * 100, roll = tens > 80 ? (tens - 80) / 20 : 0; v.push(); v.clip(AX0 + 1, CY - 16, bx - AX0 + 3, 32); const int hd = (int)hund, d0 = hd % 10, d1 = hd / 10 % 10, d2 = hd / 100 % 10; const double cw = 17 * kAdv, xr = bx + 1.5;
    auto drum = [&](double x, int digit, bool blank, double rr, int nxt) { if (!blank) v.text(x, CY + rr * 25, fmt("%d", digit), 17.5, kd, RT); if (rr > 0) v.text(x, CY - 25 + rr * 25, fmt("%d", nxt), 17.5, kd, RT); };
    drum(xr, d0, false, roll, (d0 + 1) % 10); const double r1 = d0 == 9 ? roll : 0, r2 = d0 == 9 && d1 == 9 ? roll : 0; drum(xr - cw, d1, false, r1, (d1 + 1) % 10); drum(xr - 2 * cw, d2, d2 == 0, r2, (d2 + 1) % 10); v.pop();
    if (alt < -10) for (int i = 0; i < 3; i++) v.text(AX0 + 6, CY - 9 + i * 10, std::string(1, "NEG"[i]), 8, kWhite);
    v.push(); v.clip(bx, CY - 25, 33, 50); const double q = tens / 20; const int qi = (int)std::floor(q); for (int k = -2; k <= 3; k++) v.text(bx + 17, CY + (q - (qi + k)) * 21.5, fmt("%02d", ((qi + k) % 5 + 5) % 5 * 20), 14.5, kd, C); v.pop();
    const double dA = std::fabs(tgt - alt); const bool near = !onGround(p) && dA < 750 && dA > 250 && p.s("ap/fma/vert").find("G/S") == std::string::npos && p.s("ap/fma/land").empty();
    if (!near || f.flash()) v.poly({{AX0, CY - 17.5}, {bx, CY - 17.5}, {bx, CY - 26}, {bx + 33, CY - 26}, {bx + 33, CY + 26}, {bx, CY + 26}, {bx, CY + 17.5}, {AX0, CY + 17.5}}, kYellow, 2.8);
    v.line(438, CY, AX0 - 6, CY, kYellow, 4.4);
    if (st) { v.rect(AX0 + 14, TY1 + 27, 52, 25, kYellow, 2.6); v.text(AX0 + 40, TY1 + 39.5, "STD", 16, kCyan, C); } else { v.text(AX0 - 14, TY1 + 40, "QNH", 14.5, kWhite); v.text(AX0 + 32, TY1 + 40, p.on("controls/baro-inhg") ? fmt("%.2f", qnh(f) * .02953) : fmt("%.0f", qnh(f)), 15.5, kCyan); }
}
void vsi(Frame& f) {
    Canvas& v = f.v; Props& p = f.p; const double x0 = VX, vs = p.g("vel/vs-fpm"); v.fill({{x0, CY - 192}, {x0 + 22, CY - 192}, {x0 + 42, CY - 130}, {x0 + 42, CY + 130}, {x0 + 22, CY + 192}, {x0, CY + 192}}, kTp);
    if (p.has("tcas/ra-vs-lo")) if (const double lo = p.g("tcas/ra-vs-lo"), hi = p.g("tcas/ra-vs-hi"); p.on("tcas/ra")) { v.fillRect(x0 + 1, CY - 190, 13, 380, kRed); v.fillRect(x0 + 1, CY + vsPix(hi), 13, vsPix(lo) - vsPix(hi), kGreen); }
    for (int s : {-1, 1}) { for (double q : {500., 1500., 4000.}) { const double y = CY + vsPix(s * q); v.line(x0 + 14, y, x0 + 21, y, kWhite, 2.2); } for (int q : {1, 2, 6}) { const double y = CY + vsPix(s * q * 1000.); v.fillRect(x0 + 15, y - 3, 7, 6, kWhite); v.text(x0 + 3, y, fmt("%d", q), 14, kWhite); } }
    v.line(x0 + 1, CY, x0 + 22, CY, kYellow, 4.4); const double ra = p.g("pos/ra-ft", 9999), y = CY + clampd(vsPix(vs), -184, 184); const Col k = std::fabs(vs) > 6000 || (ra < 2500 && ra > 1000 && vs < -2000) || (ra < 1000 && vs < -1200) ? kAmber : kGreen;
    v.push(); v.clip(x0 + 22, CY - 192, 36, 384); v.line(x0 + 22, y, x0 + 110, CY, k, 3.8); v.pop(); if (std::fabs(vs) >= 200) { const double ty = y + (vs > 0 ? -13 : 13); v.fillRect(x0 + 24, ty - 9.5, 30, 19, kBack); v.text(x0 + 39, ty, fmt("%02.0f", std::min(99.0, std::round(std::fabs(vs) / 100))), 14, k, C); }
}
void heading(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const bool tru = p.on("controls/true-mag") || std::fabs(p.g("pos/lat-deg")) > 82; const double dv = tru ? wrap180(p.g("att/hdg-true-deg") - p.g("att/hdg-mag-deg")) : 0, h = wrap360(p.g("att/hdg-mag-deg") + dv), x0 = CX - 150, x1 = CX + 150, y0 = 582, y1 = 622;
    v.push(); v.fillRect(x0, y0, x1 - x0, y1 - y0, kTp); v.clip(x0, y0 - 4, x1 - x0, y1 - y0 + 6);
    for (int k = (int)std::floor((h - 28) / 5) * 5; k <= h + 28; k += 5) { const double x = CX + (k - h) * HPD; const int kk = ((k % 360) + 360) % 360; v.line(x, y0, x, y0 + (kk % 10 ? 8 : 14), kWhite, 2.2); if (kk % 10 == 0) v.text(x, y0 + 28, fmt("%d", kk / 10), kk % 30 ? 14 : 16.5, kWhite, C); } v.pop();
    if (tru) { v.rect(x1 + 10, y0 + 12, 52, 19, kCyan, 1.8); v.text(x1 + 36, y0 + 21.5, "TRUE", 12, kCyan, C); }
    if (p.g("vel/gs-kt") > 30 && source(p, side).nav) { const double x = CX + clampd(wrap180(p.g("att/track-mag-deg") + dv - h), -24, 24) * HPD, y = y0 + 9; v.poly({{x, y - 9}, {x + 6, y}, {x, y + 9}, {x - 6, y}}, kGreen, 2.6, true); }
    v.poly({{x0, y1}, {x0, y0}, {x1, y0}, {x1, y1}}, kWhite, 2.2);
    if (p.has("ap/target-hdg-deg") && !p.on("ap/hdg-managed") && p.on("ap/fd")) { const double tg = p.g("ap/target-hdg-deg") + dv, d = wrap180(tg - h); if (std::fabs(d) < 24) { const double x = CX + d * HPD; v.poly({{x, y0}, {x - 9, y0 - 15}, {x + 9, y0 - 15}}, kCyan, 2.6, true); } else v.text(d > 0 ? x1 : x0, y0 - 12, fmt("%03.0f", wrap360(std::round(tg))), 14.5, kCyan, d > 0 ? RT : L); }
    if (lsOn(f, side)) { const double c = wrap360(p.g("nav/ils/course-deg") + dv), d = wrap180(c - h); if (std::fabs(d) < 24) { const double x = CX + d * HPD; v.line(x, y0 - 13, x, y0 + 12, kMag, 2.8); v.line(x - 7, y0 - 2, x + 7, y0 - 2, kMag, 2.8); } else { const double x = d > 0 ? x1 - 40 : x0; v.fillRect(x, y0 + 12, 40, 23, kBack); v.rect(x, y0 + 12, 40, 23, kWhite, 2); v.text(x + 20, y0 + 23.5, fmt("%03.0f", c), 13, kMag, C); } }
    v.line(CX, y0 - 24, CX, y0 + 9, kYellow, 5);
}
void ils(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const bool on = lsOn(f, side); if (!on) { if (p.s("ap/fma/lat").find("LOC") != std::string::npos && f.flash()) v.text(436, TY0 - 14, "V/DEV", 13, kAmber, C); return; }
    const double gx = 446, ly = 512, U = 58; for (int k : {-2, -1, 1, 2}) { v.circle(gx, CY + k * U, 4.2, kWhite, 2.2); v.circle(CX + k * U, ly, 4.2, kWhite, 2.2); } v.line(CX, ly - 13, CX, ly + 13, kYellow, 4.6);
    // full scale of the bus values: 1 = two dots
    auto dia = [&](double x, double y, bool vert, double dev) { const double w = vert ? 7.5 : 12, h = vert ? 12 : 7.5, c = clampd(dev, -1, 1); if (vert) y -= c * 2 * U; else x += c * 2 * U;
        if (std::fabs(dev) > 1) { if (vert) v.poly({{x - w, y}, {x, y + (dev > 0 ? -h : h)}, {x + w, y}}, kMag, 2.8); else v.poly({{x, y - h}, {x + (dev > 0 ? w : -w), y}, {x, y + h}}, kMag, 2.8); } else v.poly({{x, y - h}, {x + w, y}, {x, y + h}, {x - w, y}}, kMag, 2.8, true); };
    const bool l = p.on("nav/ils/loc-valid"), g = p.on("nav/ils/gs-valid"), app = !onGround(p) && !p.s("ap/fma/land").empty(); const bool fl = app && f.flash() && (std::fabs(p.g("nav/ils/loc-dev")) > .125 || std::fabs(p.g("nav/ils/gs-dev")) > .5) && p.g("pos/ra-ft") > 100; (void)fl;
    if (l && !fl) dia(CX, ly, false, p.g("nav/ils/loc-dev")); if (g && !fl) dia(gx, CY, true, p.g("nav/ils/gs-dev"));
    if (p.on("nav/ils/rnav")) v.text(gx, TY0 - 14, "V/DEV", 12.5, kWhite, C);
    v.text(8, 562, p.s("nav/ils/ident"), 15.5, kMag); double fr = p.g("nav/ils/freq"); if (fr > 1000) fr /= 1000; if (fr > 0) v.num(8, 585, fr, 2, 15.5, kMag, L);
    if (const double d = p.g("nav/ils/dist-nm"); d > 0) { const std::string s = fmt(d < 20 ? "%.1f" : "%.0f", d); v.text(8, 608, s, 15.5, kMag); v.text(10 + v.textWidth(s, 15.5) + 5, 609, "NM", 12, kCyan); }
}

void fma(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const double S = 16, r1 = 17, r2 = 44, r3 = 71; const double cx[5] = {63, 190, 320, 449, 576}; const bool gnd = onGround(p); const std::string land = p.s("ap/fma/land");
    std::string msg = p.s("ap/fma/msg"); Col mk = kWhite; if (const size_t b = msg.find('|'); b != std::string::npos) mk = colorByName(msg.substr(0, b)), msg = msg.substr(b + 1);
    const std::string law = p.s("fbw/law"); if (p.on("fbw/mech-backup") || law == "MECH") msg = "MAN PITCH TRIM ONLY", mk = kRed; else if (law == "DIRECT" && !gnd) msg = "USE MAN PITCH TRIM", mk = kAmber;
    v.line(127, 3, 127, 84, kGrey, 2); v.line(255, 3, 255, !land.empty() ? 3 : msg.empty() ? 84 : 57, kGrey, 2); v.line(385, 3, 385, 84, kGrey, 2); v.line(513, 3, 513, 84, kGrey, 2);
    auto cell = [&](double x, double y, const std::string& s, Col k, const char* key, double sz = 16, bool force = false, Col bk = kWhite) { const bool ch = f.st.changed(std::string(side ? "R" : "L") + key, s, f.t); if (s.empty()) return; const double w = v.textWidth(s, sz) + 9; v.text(x, y, s, sz, k, C); if (ch || force) v.rect(x - w / 2, y - sz / 2 - 4.5, w, sz + 9, bk, 2.4); };
    const std::string th = p.s("ap/fma/thrust");
    if (th.rfind("MAN ", 0) == 0) { const std::string b = th.substr(4); double w = std::max(v.textWidth(b, S), v.textWidth("MAN", S)) + 12; v.text(cx[0], r1, "MAN", S, kWhite, C); const size_t pl = b.find_first_of("+-");
        if (b.rfind("FLX", 0) == 0 && pl != std::string::npos) { std::string A = b.substr(0, pl), B = b.substr(pl); while (!A.empty() && A.back() == ' ') A.pop_back(); const double wa = v.textWidth(A, S) + 5, wt = wa + v.textWidth(B, S); v.text(cx[0] - wt / 2, r2 - 3, A, S, kWhite); v.text(cx[0] - wt / 2 + wa, r2 - 3, B, S, kCyan); w = wt + 10; } else v.text(cx[0], r2 - 3, b, S, kWhite, C);
        v.rect(cx[0] - w / 2, r1 - 13, w, r2 - r1 + 23, kWhite, 2.4); }
    else if (th == "A.FLOOR" || th == "TOGA LK") cell(cx[0], r1, th, kGreen, "th", S, f.flash(), kAmber); else cell(cx[0], r1, th, kGreen, "th");
    double tl = -1; for (int e = 1; e <= nEng(p); e++) tl = std::max(tl, tla(p, e)); const bool at = p.on("ap/athr"); std::string l3 = p.s("ap/fma/thrust-3"); Col k3 = kWhite;
    if (l3.empty()) { const int ab = p.on("controls/autobrake-arm", 1) ? (int)p.g("controls/autobrake") : 0; if (ab && (gnd || p.g("gear/left/pos", 1) > .5)) { l3 = std::string("BRK ") + (ab == 3 ? "MAX" : ab == 2 ? "MED" : "LO"); k3 = p.on("sys/brakes/autobrake-active") ? kGreen : kCyan; } if (at && !gnd && p.g("pos/ra-ft") > 1500 && (tl > .74 || tl < .6) && tl < .97) l3 = f.flash() ? engOut(p) ? "LVR MCT" : "LVR CLB" : "", k3 = kWhite; }
    if (!l3.empty()) v.text(cx[0], r3, l3, 14.5, k3, C);
    if (!land.empty()) cell(cx[1] + 65, r1, land, kGreen, "land"); else { if (p.on("ap/vs-prot")) cell(cx[1], r1, p.s("ap/fma/vert"), kGreen, "ve", 16, f.flash(), kAmber); else cell(cx[1], r1, p.s("ap/fma/vert"), kGreen, "ve"); cell(cx[2], r1, p.s("ap/fma/lat"), kGreen, "la"); }
    cell(cx[1], r2, p.s("ap/fma/vert-armed"), kCyan, "va", 15.5); cell(cx[2], r2, p.s("ap/fma/lat-armed"), kCyan, "lA", 15.5); if (!msg.empty()) v.text(cx[1] + 65, r3, msg, 14.5, mk, C);
    const std::string cat = p.s("ap/fma/app-cat"); cell(cx[3], r1, cat, kWhite, "ac", 15.5); cell(cx[3], r2, p.s("ap/fma/appr"), kWhite, "ap", 15);
    const double mb = p.g("fms/baro-min-ft"), mr = p.g("fms/radio-min-ft"); if ((mb > 0 || mr > 0) && (f.st.phase >= CLIMB_CRUISE || !cat.empty())) { v.text(391, r3, mr > 0 ? "RADIO" : "BARO", 13, kWhite); v.text(508, r3, fmt("%.0f", mr > 0 ? mr : mb), 14, kCyan, RT); }
    const bool a1 = p.on("ap/ap1"), a2 = p.on("ap/ap2"); cell(cx[4], r1, a1 && a2 ? "AP1+2" : a1 ? "AP1" : a2 ? "AP2" : "", kWhite, "c1"); const bool d1 = p.g("ap/fd1", p.g("ap/fd")) > .5, d2 = p.g("ap/fd2", p.g("ap/fd")) > .5; cell(cx[4], r2, d1 || d2 ? std::string(d1 ? "1" : "-") + "FD" + (d2 ? "2" : "-") : "", kWhite, "c2"); if (at) cell(cx[4], r3, "A/THR", p.on("ap/athr-active", 1) ? kWhite : kCyan, "c3", 16, !p.on("ap/athr-active", 1));
}
} // namespace

Source source(Props& p, int side) {
    static const char* I[4] = {"", "sys/ir-1", "sys/ir-2", "sys/ir-3"}; static const char* L[4] = {"", "sys/adr-1-lamp", "sys/adr-2-lamp", "sys/adr-3-lamp"}; static const char* O[4] = {"", "controls/ovhd/adr-1-off", "controls/ovhd/adr-2-off", "controls/ovhd/adr-3-off"};
    const int i = unitOf(p, "controls/att-hdg-sw", side), a = unitOf(p, "controls/air-data-sw", side), st = (int)std::lround(p.g(I[i], 2)); const bool up = st == 2 || st == 3;      // 2 navigation, 3 attitude only
    return {p.on("sys/adirs", 1) && up, p.on("sys/adirs-hdg", 1) && up, p.on("sys/adirs-nav", 1) && st == 2, p.on("sys/adr-data", 1) && !p.on(L[a]) && !p.on(O[a])};
}
void pfd330(Frame& f, int side) {     // red flags where a source is missing: attitude and heading from the inertial units, speed and height from the air data part
    Canvas& v = f.v; const auto [att, hdg, nav, air] = source(f.p, side); (void)nav;
    if (att) attitude(f, side); else v.text(CX, CY, "ATT", 26, kRed, C); if (att && air) ils(f, side);
    if (air) { speedTape(f, side); altTape(f, side); vsi(f); }
    else { v.text((SX0 + SX1) / 2, CY, "SPD", 20, kRed, C); v.text((AX0 + AX1) / 2, CY, "ALT", 20, kRed, C); for (int i = 0; i < 3; i++) v.text(VX + 22, CY - 22 + i * 22, std::string(1, "V/S"[i]), 17, kRed, C); for (double y : {TY0, TY1}) { v.line(SX0, y, SX1 + 23, y, kRed, 2.4); v.line(AX0, y, AX1 + 25, y, kRed, 2.4); } }
    if (hdg) heading(f, side); else v.text(CX, 601, "HDG", 20, kRed, C);
    fma(f, side);
}
} // namespace av::a330
