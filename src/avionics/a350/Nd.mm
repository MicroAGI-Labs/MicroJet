#include "A350.h"
#include "../Fmplan.h"
namespace av::a350 {
namespace {
const Col kMagenta = rgb(0xE05CF0);
enum Mode { LS = 0, VOR = 1, NAV = 2, ARC = 3, PLAN = 4 };
struct Wpt { double lat, lon, alt; std::string id; double x, y, d; };       // x,y nm relative to aircraft, screen axes; d = along-route nm
struct Geo { double lat, lon, up, k; Pt o; };                              // up = true bearing at top of display, k = px / nm
Pt nm(const Geo& g, double lat, double lon) {
    double e = wrap180(lon - g.lon) * 60 * std::cos(g.lat * kD2R), n = (lat - g.lat) * 60, a = g.up * kD2R; return {e * std::cos(a) - n * std::sin(a), -(e * std::sin(a) + n * std::cos(a))};
}
Pt scr(const Geo& g, double lat, double lon) { Pt q = nm(g, lat, lon); return {g.o.x + q.x * g.k, g.o.y + q.y * g.k}; }

// Airbus TERR density picture, recomputed at ~2 Hz into a small image.
void terrain(Frame& f, const Geo& g, double rNm, Pt c, double R, int side) {
    Persist& st = f.st; if (!st.terrain || !f.p.on("controls/efis-terr", 1) || f.p.on("controls/surv-terr-off") || f.p.on("controls/ovhd/terr-off")) return; const int N = 220; Canvas::Big& K = st.terrPic[side != 0]; const long key = std::lround(rNm * 10) * 1000 + std::lround(R); st.terrLat = K.hi; st.terrLon = K.lo; if (CGRectIsEmpty(CGContextGetClipBoundingBox(f.v.c))) return;      // the A380 draws its display in two parts, the lower one has no map
    if (std::fabs(f.t - K.t) > 0.6 || !f.v.fits(K, key)) {
        K.t = f.t; std::vector<uint8_t> px((size_t)N * N * 4, 0); double alt = f.p.g("pos/alt-msl-ft"), a = g.up * kD2R, lo = 1e9, hi = -1e9; bool gd = f.p.g("gear/left/pos") > .9; double cl = std::cos(g.lat * kD2R), cut = -1e9; if (f.p.g("nav/ils/dist-nm", 99) < 15 && f.p.on("nav/ils/tuned")) cut = f.st.terrain(f.p.g("nav/ils/lat"), f.p.g("nav/ils/lon")) * 3.28084 + 400; if (gd && f.p.on("gear/left/wow")) cut = alt + 400; if (std::isnan(cut)) cut = -1e9;
        for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { double sx = (i - N / 2 + .5) / (N / 2) * rNm, sy = -(j - N / 2 + .5) / (N / 2) * rNm; if (sx * sx + sy * sy > rNm * rNm) continue;
            double e = sx * std::cos(a) + sy * std::sin(a), n = -sx * std::sin(a) + sy * std::cos(a); double z = st.terrain(g.lat + n / 60, g.lon + e / 60 / cl) * 3.28084; uint8_t* q = &px[(size_t)(j * N + i) * 4];
            if (std::isnan(z)) { if ((i + j) % 2 == 0) { q[2] = 0xB0; q[1] = 0x38; q[0] = 0xC8; q[3] = 255; } continue; } lo = std::min(lo, z); hi = std::max(hi, z); double d = z - alt; int den = 0; if (z < cut) continue; Col k = kGreen;
            if (d > 2000) { k = kRed; den = 2; } else if (d > 1000) { k = rgb(0xF5E13A); den = 2; } else if (d > (gd ? -250 : -500)) { k = rgb(0xF5E13A); den = 1; } else if (d > -1000) { k = rgb(0x20C030); den = 2; } else if (d > -2000) { k = rgb(0x20C030); den = 1; } else if (z < 6 && z > -20) { k = rgb(0x2FD6E6); den = 1; }
            bool on = den == 2 ? ((i % 3) != 2 || (j % 3) != 2) : den == 1 ? ((i % 3 == 0 && j % 3 == 0) || (i % 3 == 1 && j % 3 == 1)) : false; if (on) { q[2] = (uint8_t)(k.r * 230); q[1] = (uint8_t)(k.g * 230); q[0] = (uint8_t)(k.b * 230); q[3] = 255; } }
        CGColorSpaceRef cs = CGColorSpaceCreateWithName(kCGColorSpaceSRGB); CGContextRef b = CGBitmapContextCreate(px.data(), N, N, 8, N * 4, cs, kCGImageAlphaPremultipliedFirst | kCGBitmapByteOrder32Little);
        CGImageRef im = CGBitmapContextCreateImage(b); f.v.enlarge(im, CGRectMake(c.x - R, c.y - R, 2 * R, 2 * R), K, key); CGImageRelease(im); CGContextRelease(b); CGColorSpaceRelease(cs); K.hi = hi; K.lo = lo;
    }
    st.terrLat = K.hi; st.terrLon = K.lo; f.v.put(K);
}

// weather radar: echoes from green (light rain) over amber to red (heavy rain, hail), turbulence magenta; only ahead of the wings
void weather(Frame& f, const Geo& g, double rNm, Pt c, double R, int side) {
    Persist& st = f.st; const int N = 200; Canvas::Big& K = st.wxPic[side != 0]; const long key = std::lround(rNm * 10) * 1000 + std::lround(R); if (CGRectIsEmpty(CGContextGetClipBoundingBox(f.v.c))) return;
    if (std::fabs(f.t - K.t) > 1.5 || !f.v.fits(K, key)) {
        K.t = f.t; std::vector<uint8_t> px((size_t)N * N * 4, 0); const double a = g.up * kD2R, cl = std::cos(g.lat * kD2R), h = f.p.g("att/hdg-true-deg"), tilt = f.p.g("controls/wxr-tilt") * 15, gain = f.p.g("controls/wxr-gain") * 16, altM = f.p.g("pos/alt-msl-ft") * .3048, topM = f.p.g("wx/storm-top-m", 11000), grM = f.p.g("pos/ground-elev-m"); const bool autoTilt = !f.p.on("controls/surv-wxr-auto");
        for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { const double sx = (i - N / 2 + .5) / (N / 2) * rNm, sy = -(j - N / 2 + .5) / (N / 2) * rNm, r = std::hypot(sx, sy); if (r > rNm || r < .3) continue; const double e = sx * std::cos(a) + sy * std::sin(a), n = -sx * std::sin(a) + sy * std::cos(a), b = std::remainder(std::atan2(e, n) / kD2R - h, 360); if (std::fabs(b) > 90) continue;
            double z = st.radar(g.lat + n / 60, g.lon + e / 60 / cl); if (z < 20) continue;
            if (!autoTilt) { const double hb = altM + r * 1852 * (std::tan((tilt - .5) * kD2R)), hw = r * 1852 * std::tan(1.7 * kD2R); z -= hb - hw > topM ? 60 : hb + hw > topM ? 60 * (hb + hw - topM) / (2 * hw) * .4 : 0; if (hb - hw < grM && z < 34) z = std::max(z, 30 - std::fabs(hb - grM) / 200); } z += gain; if (z < 20) continue; const Col k = z > 48 && r < 40 ? rgb(0xE040E0) : z > 40 ? kRed : z > 30 ? rgb(0xF5D020) : rgb(0x18B428); uint8_t* q = &px[(size_t)(j * N + i) * 4]; q[2] = (uint8_t)(k.r * 225); q[1] = (uint8_t)(k.g * 225); q[0] = (uint8_t)(k.b * 225); q[3] = 255; }
        CGColorSpaceRef cs = CGColorSpaceCreateWithName(kCGColorSpaceSRGB); CGContextRef b = CGBitmapContextCreate(px.data(), N, N, 8, N * 4, cs, kCGImageAlphaPremultipliedFirst | kCGBitmapByteOrder32Little); CGImageRef im = CGBitmapContextCreateImage(b); f.v.enlarge(im, CGRectMake(c.x - R, c.y - R, 2 * R, 2 * R), K, key); CGImageRelease(im); CGContextRelease(b); CGColorSpaceRelease(cs);
    }
    f.v.put(K);
}
// windshear ahead: red and black arcs across the flight path with yellow lines to the edge of the display; shown by itself, also with the weather picture off
void shear(Frame& f, const Geo& g, double rNm, Pt c, double R) {
    if (f.p.g("wx/shear-ahead") < 1.5) return; const double t = (f.p.g("att/track-true-deg") - g.up) * 90 / 90 - 90, d = std::max(34.0, f.p.g("wx/shear-ahead-nm") / rNm * R), w = std::clamp(1500.0 / std::max(d, 60.0), 7.0, 16.0); auto P = [&](double a, double r) { return Pt{c.x + std::cos(a * kD2R) * r, c.y + std::sin(a * kD2R) * r}; };
    for (int s : {-1, 1}) { const Pt a = P(t + s * (w + 3), d), b = P(t + s * (w + 3), R); f.v.line(a.x, a.y, b.x, b.y, kYellow, 2.6); }
    for (int k = 0; k < 5; k++) { std::vector<Pt> q; for (int i = -6; i <= 6; i++) q.push_back(P(t + i * w / 6, d + k * 7)); for (size_t i = 1; i < q.size(); i++) f.v.line(q[i - 1].x, q[i - 1].y, q[i].x, q[i].y, k & 1 ? kBack : kRed, 7.5); }
}
void aircraft(Canvas& v, double x, double y) { v.line(x - 25, y, x + 25, y, kYellow, 5); v.line(x, y - 22, x, y + 36, kYellow, 5); v.line(x - 11, y + 27, x + 11, y + 27, kYellow, 5); }

std::vector<Wpt> route(Frame& f, const Geo& g) {
    std::vector<Wpt> r; int n = std::min(120, (int)f.p.g("nav/route/count")); double d = 0; Pt prev{};
    for (int i = 0; i < n; i++) { std::string b = "nav/route/" + std::to_string(i) + "/"; Wpt w; w.lat = f.p.gs(b + "lat"); w.lon = f.p.gs(b + "lon"); w.alt = f.p.gs(b + "alt-ft"); w.id = f.p.s(b + "ident"); Pt q = nm(g, w.lat, w.lon); w.x = q.x; w.y = q.y; if (i) d += std::hypot(q.x - prev.x, q.y - prev.y); prev = q; w.d = d; r.push_back(w); }
    return r;
}

void topData(Frame& f, Mode m) {
    Canvas& v = f.v; Props& p = f.p; bool fast = p.g("vel/tas-kt") > 60;
    v.text(14, 20, "GS", 12.5, kWhite); v.text(94, 19, fmt("%.0f", p.g("vel/gs-kt")), 16.5, kGreen, RT); v.text(102, 20, "TAS", 12.5, kWhite); v.text(190, 19, fast ? fmt("%.0f", p.g("vel/tas-kt")) : "---", 16.5, kGreen, RT);
    double wk = p.g("air/wind-kt"), wd = p.g("air/wind-dir-deg"); double var = wrap180(p.g("att/hdg-true-deg") - p.g("att/hdg-mag-deg"));
    if (fast) { v.text(14, 45, fmt("%03.0f/%02.0f", wrap360(wd - var), wk), 16, kGreen);
        if (wk >= 2) { double up = m == PLAN ? 0 : p.g("att/hdg-true-deg"); v.push(); v.move(32, 78); v.rot(wd + 180 - up); v.line(0, 14, 0, -14, kGreen, 3); v.poly({{-6, -5}, {0, -15}, {6, -5}}, kGreen, 3); v.pop(); } }
    else v.text(14, 45, "---/---", 16, kGreen);
    if (p.g("nav/rwy/exit-m") > 1 && p.g("rops/btv") > .5) { v.text(14, 510, "BTV", 14, p.g("rops/btv") > 1.5 ? kGreen : kCyan); v.text(56, 510, p.s("nav/rwy/id") + " / " + p.s("nav/rwy/exit"), 14, kGreen); v.text(14, 529, fmt("%.0f M", p.g("nav/rwy/exit-m")), 14, kGreen); if (p.g("rops/btv") < 1.5) v.text(14, 548, fmt("ROT %.0f\"", p.g("rops/rot-s")), 14, kGreen); }
    if (p.on("nav/rwy/valid") && p.g("rops/dry-m") > 1 && p.g("nav/rwy/to-thr-m") < 9000 && p.g("vel/gs-kt") > 30) { const double L = p.g("nav/rwy/len-m"); auto q = [&](double y, const char* n, double d) { v.text(14, y, n, 13, kMagenta); v.text(60, y, fmt("%.0f M", d), 13, d > L ? (n[0] == 'D' ? kRed : kAmber) : kMagenta); }; q(567, "DRY", p.g("rops/dry-m")); q(586, "WET", p.g("rops/wet-m")); }
    std::string id = p.s("nav/active/ident"); double dist = p.g("nav/active/dist-nm");
    if (!id.empty()) { v.text(538, 19, id, 16, kWhite, RT); v.text(617, 19, fmt("%03.0f", wrap360(p.g("nav/active/brg-deg"))), 16.5, kGreen, RT); v.text(620, 19, "°", 16, kCyan);
        double xe = 600; std::string s = dist < 20 ? fmt("%.1f", dist) : fmt("%.0f", dist); if (dist < 20) v.num(xe, 45, dist, 1, 16, kGreen, RT); else v.text(xe, 45, s, 16, kGreen, RT); v.text(xe + 4, 46, "NM", 12.5, kCyan);
        double e = p.g("nav/active/eta-s"); if (e > 0) { double u = std::fmod(p.g("sim/time-utc-s") + e, 86400); v.text(630, 71, fmt("%02d:%02d", (int)(u / 3600), (int)(u / 60) % 60), 16, kGreen, RT); } }
    std::string ap = p.s("nav/ils/ident").empty() || !p.on("nav/ils/tuned") ? p.s("fms/procedure") : ""; if (ap.empty() && p.on("nav/ils/tuned")) { ap = p.s("nav/ils/runway"); ap = ap.empty() ? "ILS " + p.s("nav/ils/ident") : (p.on("nav/ils/rnav") ? "RNV" : "ILS") + ap; } if (!ap.empty()) v.text(330, 19, ap, 16.5, kGreen, C);
    double xtk = p.g("nav/active/xtk-nm"); if (m == ARC || m == NAV) if (std::fabs(xtk) >= .05 && !id.empty()) v.textHalo(m == ARC ? 372 : 366, m == ARC ? 508 : 338, fmt("%.1f%s", std::fabs(xtk), xtk > 0 ? "R" : "L"), 13.5, kGreen, L);
}

bool opt(Frame& f, int side, const char* l, const char* r) { return f.p.on(side ? r : l); }
void drawTmpy(Frame& f, const Geo& g) {        // the temporary flight plan: dashed yellow line until it is inserted
    Props& p = f.p; if (!p.on("fms/tmpy")) return; Canvas& v = f.v; const int n = std::min(120, (int)p.g("nav/tmpy/count")), act = std::max(0, (int)p.g("nav/tmpy/active") - 1); Pt a{}; bool have = false;
    for (int i = act; i < n; i++) { const std::string b = "nav/tmpy/" + std::to_string(i) + "/"; const Pt q = scr(g, p.gs(b + "lat"), p.gs(b + "lon")); if (have && std::hypot(q.x - a.x, q.y - a.y) < 6000) v.dash(a.x, a.y, q.x, q.y, kYellow, 3, 14, 8); if (i > act && std::fabs(q.x - 320) < 700 && std::fabs(q.y - 400) < 800) { v.poly({{q.x, q.y - 8}, {q.x + 8, q.y}, {q.x, q.y + 8}, {q.x - 8, q.y}}, kYellow, 2.4, true); v.textHalo(q.x + 13, q.y + 16, p.s(b + "ident"), 13, kYellow); } if (const int h = (int)p.gs(b + "hold"); h && i >= (int)p.g("nav/tmpy/active") && !(p.on("nav/hold/state") && i == (int)p.g("nav/tmpy/active"))) { double r, l; const double al = p.gs(b + "alt-ft") > 0 ? p.gs(b + "alt-ft") : p.g("pos/alt-ind-ft"); fm::holdSize(std::max(p.g("spd/green-dot"), p.g("spd/vls")), al, p.g("air/wind-kt"), fm::legMin(p.gs(b + "hold-min"), al), r, l); fm::drawHold(v, q, g.k, p.gs(b + "hold-crs") - g.up, h, r, l, kYellow, true); } a = q; have = true; }
}
void drawRoute(Frame& f, const Geo& g, const std::vector<Wpt>& w, double maxPx) {
    Canvas& v = f.v; if (w.empty()) return; int act = (int)f.p.g("nav/route/active"); bool nav = f.p.on("ap/hdg-managed", 1);
    std::vector<Pt> q; for (auto& a : w) q.push_back({g.o.x + a.x * g.k, g.o.y + a.y * g.k});
    // legs with smooth fly-by turns
    CGContextRef c = v.c; auto path = [&](int from, bool dash) { if (from >= (int)q.size()) return; CGContextBeginPath(c); Pt s = act > 0 && from == act ? g.o : q[(size_t)from]; if (from == act && act > 0) s = q[(size_t)act - 1]; CGContextMoveToPoint(c, s.x, s.y);
        for (int i = from; i < (int)q.size(); i++) { if (i == from && !(act > 0 && from == act)) continue; if (i + 1 < (int)q.size()) CGContextAddArcToPoint(c, q[(size_t)i].x, q[(size_t)i].y, q[(size_t)i + 1].x, q[(size_t)i + 1].y, std::min(26.0, .25 * std::hypot(q[(size_t)i + 1].x - q[(size_t)i].x, q[(size_t)i + 1].y - q[(size_t)i].y) + .1)); else CGContextAddLineToPoint(c, q[(size_t)i].x, q[(size_t)i].y); }
        CGFloat d[2] = {14, 9}; if (dash) CGContextSetLineDash(c, 0, d, 2); CGContextSetRGBStrokeColor(c, kGreen.r, kGreen.g, kGreen.b, 1); CGContextSetLineWidth(c, 2.8); CGContextStrokePath(c); CGContextSetLineDash(c, 0, nullptr, 0); };
    path(std::max(0, act), !nav);
    for (int i = std::max(0, act); i < (int)w.size(); i++) { const std::string b = "nav/route/" + std::to_string(i) + "/"; const int h = (int)f.p.gs(b + "hold"); if (!h) continue; double r = f.p.g("nav/hold/r-nm"), l = f.p.g("nav/hold/l-nm"); const bool next = (int)f.p.g("nav/hold/idx") == i + 1 && r > 0; if (!next) { const double al = w[(size_t)i].alt > 0 ? w[(size_t)i].alt : f.p.g("pos/alt-ind-ft"); fm::holdSize(std::max(f.p.g("spd/green-dot"), f.p.g("spd/vls")), al, f.p.g("air/wind-kt"), fm::legMin(f.p.gs(b + "hold-min"), al), r, l); } fm::drawHold(v, q[(size_t)i], g.k, f.p.gs(b + "hold-crs") - g.up, h, r, l, i == act && f.p.on("nav/hold/exit") ? kWhite : kGreen, !nav || (i == act && f.p.on("nav/hold/exit"))); }
    bool cst = f.p.on("controls/efis-cstr"); (void)maxPx;
    for (int i = std::max(0, act - 1); i < (int)q.size(); i++) { Pt a = q[(size_t)i]; if (std::hypot(a.x - g.o.x, a.y - g.o.y) > maxPx + 20) continue; Col k = i == act ? kWhite : kGreen; const std::string& id = w[(size_t)i].id;
        bool rwy = id.size() > 5 && isdigit(id[id.size() - 1]) ; (void)rwy; v.fill({{a.x, a.y - 9}, {a.x + 7, a.y}, {a.x, a.y + 9}, {a.x - 7, a.y}}, kBack); v.poly({{a.x, a.y - 9}, {a.x + 7, a.y}, {a.x, a.y + 9}, {a.x - 7, a.y}}, k, 2.6, true);
        v.textHalo(a.x + 13, a.y + 9, id, 13.5, k); if (cst && w[(size_t)i].alt > 0 && i + 1 < (int)w.size()) { v.circle(a.x, a.y, 14, kMag, 2.4); v.textHalo(a.x + 13, a.y + 27, w[(size_t)i].alt >= 7000 ? fmt("FL%.0f", w[(size_t)i].alt / 100) : fmt("%.0f", w[(size_t)i].alt), 12.5, kMag); } }
}

void navaids(Frame& f, const Geo& g, double maxPx, int side) {
    Canvas& v = f.v; Props& p = f.p; auto each = [&](const char* cat, auto fn) { if (!std::strcmp(cat, "vor") && !p.bus.has("nav/vor/count")) cat = "aid"; int n = std::min(60, (int)p.gs(std::string("nav/") + cat + "/count")); for (int i = 0; i < n; i++) { std::string b = std::string("nav/") + cat + "/" + std::to_string(i) + "/"; Pt q = scr(g, p.gs(b + "lat"), p.gs(b + "lon")); if (std::hypot(q.x - g.o.x, q.y - g.o.y) < maxPx) fn(q, p.s(b + "ident"), b); } };
    if (opt(f, side, "controls/efis-l-arpt", "controls/efis-r-arpt")) each("apt", [&](Pt q, const std::string& id, const std::string&) { for (int k = 0; k < 4; k++) { double a = k * 45; Pt u = polar(0, 0, 9, a); v.line(q.x - u.x, q.y - u.y, q.x + u.x, q.y + u.y, kMag, 2.2); } v.textHalo(q.x + 13, q.y + 7, id, 12.5, kMag); });
    if (opt(f, side, "controls/efis-l-ndb", "controls/efis-r-ndb")) each("ndb", [&](Pt q, const std::string& id, const std::string&) { v.poly({{q.x, q.y - 9}, {q.x + 9, q.y + 7}, {q.x - 9, q.y + 7}}, kMag, 2.4, true); v.textHalo(q.x + 13, q.y + 7, id, 12.5, kMag); });
    if (opt(f, side, "controls/efis-l-wpt", "controls/efis-r-wpt")) each("wpt", [&](Pt q, const std::string& id, const std::string&) { v.poly({{q.x, q.y - 7}, {q.x + 6, q.y}, {q.x, q.y + 7}, {q.x - 6, q.y}}, kMag, 2.2, true); v.textHalo(q.x + 11, q.y + 9, id, 11.5, kMag); });
    if (opt(f, side, "controls/efis-l-vord", "controls/efis-r-vord")) each("vor", [&](Pt q, const std::string& id, const std::string&) { v.line(q.x - 10, q.y, q.x + 10, q.y, kMag, 2.4); v.line(q.x, q.y - 10, q.x, q.y + 10, kMag, 2.4); v.circle(q.x, q.y, 6, kMag, 2.2); v.textHalo(q.x + 13, q.y + 7, id, 12.5, kMag); });
    each("rwy", [&](Pt q, const std::string& id, const std::string& b) { double h = p.gs(b + "hdg-deg") - g.up, len = p.gs(b + "len-m", 3000) / 1852 * g.k; Pt e = polar(q.x, q.y, len, h), n = polar(0, 0, std::max(3.0, 60 / 1852.0 * g.k / 2), h + 90);
        v.line(q.x + n.x, q.y + n.y, e.x + n.x, e.y + n.y, kWhite, 2.4); v.line(q.x - n.x, q.y - n.y, e.x - n.x, e.y - n.y, kWhite, 2.4); if (g.k > 4 && !(f.p.on("nav/ils/tuned") && f.p.g("nav/route/count") > 0)) v.textHalo(q.x + 14, q.y + 2, id, 12.5, kWhite); });
    each("traf", [&](Pt q, const std::string&, const std::string& b) { double d = p.gs(b + "rel-alt-ft") / 100, vs = p.gs(b + "vs-fpm"); v.poly({{q.x, q.y - 10}, {q.x + 7, q.y}, {q.x, q.y + 10}, {q.x - 7, q.y}}, kWhite, 2.4, true); v.textHalo(q.x, d >= 0 ? q.y - 20 : q.y + 20, fmt("%+03.0f", d), 12, kWhite, C); if (std::fabs(vs) > 500) v.text(q.x + 14, q.y, vs > 0 ? "↑" : "↓", 13, kWhite, C); });
    // tuned ILS beam
    if (p.on("nav/ils/tuned") && p.g("nav/ils/dist-nm") > 0 && p.has("nav/ils/lat")) { double var = wrap180(p.g("att/hdg-true-deg") - p.g("att/hdg-mag-deg")); Pt q = scr(g, p.g("nav/ils/lat"), p.g("nav/ils/lon")); double a = p.g("nav/ils/course-deg") + var + 180 - g.up; Pt e = polar(q.x, q.y, 12 * g.k, a); v.line(q.x, q.y, e.x, e.y, kMag, 2); }
}

void vertical(Frame& f, const Geo& g, const std::vector<Wpt>& w, double range) {
    Canvas& v = f.v; Props& p = f.p; double x0 = 131, x1 = 546, y0 = 624, y1 = 772, alt = p.g("pos/alt-ind-ft");
    std::vector<Pt> plan; int act = (int)p.g("nav/route/active"); double d = 0, along = p.g("nav/active/dist-nm");
    std::vector<std::pair<Pt, std::string>> pts; for (int i = std::max(0, act); i < (int)w.size(); i++) { if (i == std::max(0, act)) d = act > 0 || along > 0 ? along : std::hypot(w[(size_t)i].x, w[(size_t)i].y); else d += w[(size_t)i].d - w[(size_t)i - 1].d; if (w[(size_t)i].alt > 0) pts.push_back({{d, w[(size_t)i].alt}, w[(size_t)i].id}); if (d > range * 1.3) break; }
    double hi = alt, lo = alt; double vs = p.g("vel/vs-fpm"), gs = std::max(60.0, p.g("vel/gs-kt")), slope = vs / (gs / 60); hi = std::max(hi, alt + slope * range * .6); lo = std::min(lo, std::max(p.g("pos/ground-elev-m") * 3.28084, alt + slope * range * .6));
    for (auto& a : pts) if (a.first.x < range) { hi = std::max(hi, a.first.y); lo = std::min(lo, a.first.y); } std::vector<double> ter; if (f.st.terrain) { double trk = (p.on("controls/surv-vd-azim") ? wrap360(p.g("ap/target-hdg-deg") + p.g("env/magvar-deg")) : p.g("att/track-true-deg")) * kD2R, cl = std::cos(g.lat * kD2R); if (gs < 65 && !p.on("controls/surv-vd-azim")) trk = p.g("att/hdg-true-deg") * kD2R; for (int i = 0; i <= 80; i++) { double q = range * i / 80; double z = f.st.terrain(g.lat + q * std::cos(trk) / 60, g.lon + q * std::sin(trk) / 60 / cl) * 3.28084; ter.push_back(std::isnan(z) ? 0 : z); if (!std::isnan(z)) { lo = std::min(lo, z); hi = std::max(hi, z + 600); } } } else lo = std::min(lo, p.g("pos/ground-elev-m") * 3.28084);
    double span = std::max(3000.0, (hi - lo) * 1.35), steps[] = {500, 1000, 2000, 5000, 10000, 20000}, step = 20000; for (double s : steps) if (span / s <= 4.2) { step = s; break; }
    double a0 = std::floor((lo - span * .08) / step) * step; if (lo > 0) a0 = std::max(a0, 0.0); double a1 = a0 + std::max(span * 1.15, step * 3.2); auto Y = [&](double a) { return y1 - (a - a0) / (a1 - a0) * (y1 - y0); }; auto X = [&](double q) { return x0 + q / range * (x1 - x0); };
    v.fillRect(x0, y0, x1 - x0, y1 - y0, rgb(0x15181C)); double hd = std::fabs(wrap180(p.g("att/track-mag-deg") - p.g("nav/active/brg-deg"))); if (!w.empty() && hd > 3 && p.g("vel/gs-kt") > 30 && along > 0) v.fillRect(X(std::min(range, along)), y0, x1 - X(std::min(range, along)), y1 - y0, rgb(0x5B6065));
    v.push(); v.clip(x0, y0, x1 - x0, y1 - y0);
    if (!ter.empty()) { std::vector<Pt> q = {{x0, y1 + 2}}; for (size_t i = 0; i < ter.size(); i++) q.push_back({X(range * i / 80), Y(ter[i])}); q.push_back({x1, y1 + 2}); v.fill(q, rgb(0x8E3E14)); } else { double z = Y(p.g("pos/ground-elev-m") * 3.28084); v.fillRect(x0, z, x1 - x0, y1 - z + 2, rgb(0x8E3E14)); }
    for (int i = 1; i < 4; i++) v.dash(X(range * i / 4), y0, X(range * i / 4), y1, kWhite, 1.8, 6, 5);
    if (!pts.empty() && p.on("ap/hdg-managed", 1)) { std::vector<Pt> q = {{X(0), Y(alt)}}; for (auto& a : pts) q.push_back({X(a.first.x), Y(a.first.y)}); v.poly(q, kGreen, 2.8); for (auto& a : pts) { double X_ = X(a.first.x), Y_ = Y(a.first.y); v.fill({{X_, Y_ - 7}, {X_ + 6, Y_}, {X_, Y_ + 7}, {X_ - 6, Y_}}, kBack); v.poly({{X_, Y_ - 7}, {X_ + 6, Y_}, {X_, Y_ + 7}, {X_ - 6, Y_}}, kGreen, 2.4, true); v.textHalo(X_ + 10, Y_ + 13, a.second, 12.5, kGreen); } }
    else v.line(X(0), Y(alt), X(range), Y(alt + slope * range), kGreen, 2.8);
    v.pop(); v.poly({{x0, y1}, {x0, y0}, {x1, y0}, {x1, y1}}, kGrey, 2.2);
    for (int i = 0; i <= 4; i++) { double q = range * i / 4; v.text(X(q), y0 - 12, std::fabs(q - std::round(q)) < .01 ? fmt("%.0f", q) : fmt("%.1f", q), 12.5, kCyan, C); }
    v.line(96, y0 + 2, 96, y1, kWhite, 2.2); bool fl = a1 > 20000; for (double a = a0; a <= a1; a += step / 2) { double y = Y(a); if (y < y0) break; bool mj = std::fabs(std::fmod(a, step)) < 1; v.line(mj ? 86 : 90, y, 96, y, kWhite, 2.2); if (mj) v.text(82, y, fl ? fmt("%.0f", a / 100) : fmt("%.0f", a), 12.5, kWhite, RT); }
    if (fl) v.text(4, (y0 + y1) / 2, "FL", 13, kWhite);
    double tg = p.g("ap/target-alt-ft"); if (tg >= a0 && tg <= a1) { double y = Y(tg); v.poly({{103, y - 12}, {90, y - 12}, {90, y - 3}, {94, y}, {90, y + 3}, {90, y + 12}, {103, y + 12}, {103, y - 12}}, kCyan, 2.4); } else if (p.has("ap/target-alt-ft")) v.text(82, y0 - 13, tg >= 10000 ? fmt("FL%.0f", tg / 100) : fmt("%.0f", tg), 12.5, kCyan, RT);
    double y = clampd(Y(alt), y0 - 6, y1); v.fill({{110, y - 7}, {120, y - 2.5}, {140, y}, {140, y + 2.5}, {110, y + 2.5}}, kYellow);
}

void compass(Frame& f, Pt o, double R, double h, bool arc) {
    Canvas& v = f.v; double span = arc ? 54 : 180;
    if (arc) v.arc(o.x, o.y, R, -span, span, kWhite, 2.6); else v.circle(o.x, o.y, R, kWhite, 2.6);
    for (int k = (int)std::ceil((h - span) / 5) * 5; k <= h + span - (arc ? 0 : 4); k += 5) { double a = k - h; int kk = ((k % 360) + 360) % 360; Pt p0 = polar(o.x, o.y, R, a), p1 = polar(o.x, o.y, R + (kk % 10 ? 7 : 14), a); v.line(p0.x, p0.y, p1.x, p1.y, kWhite, 2.4);
        bool lab = arc ? kk % 10 == 0 : kk % 30 == 0; if (lab && std::fabs(a) < (arc ? 52 : 181)) { bool big = kk % 30 == 0; Pt q = polar(o.x, o.y, R + (arc ? 29 : 29), a); v.push(); v.move(q.x, q.y); v.rot(a); v.text(0, 0, fmt("%d", kk / 10), big ? (arc ? 20 : 17) : 14.5, kWhite, C); v.pop(); } }
    if (!arc) for (int a = 45; a < 360; a += 45) if (a % 90) { Pt p0 = polar(o.x, o.y, R + 4, a), q = polar(0, 0, 8, a + 90), e = polar(o.x, o.y, R + 16, a); v.fill({{p0.x, p0.y}, {e.x + q.x, e.y + q.y}, {e.x - q.x, e.y - q.y}}, kWhite); }
}
// TCAS picture: hollow diamond = other traffic, filled = within 6 nm and 1200 ft, amber disc = traffic advisory; height difference in hundreds of feet, arrow above 500 ft/min
void traffic(Frame& f, Pt o, double scale, double ht, double R, double range, bool arc, int side) {
    Canvas& v = f.v; Props& p = f.p; if (range > 40.5) return; int n = (int)p.g("tcas/count"), sel = (int)(p.g("controls/tcas-range") + .5); bool ta = p.on("tcas/ta"), all = p.on(side ? "controls/efis-r-traf" : "controls/efis-l-traf", 1); if (n > 16) n = 16;
    for (int i = n - 1; i >= 0; i--) { std::string k = "tcas/" + std::to_string(i) + "/"; double x = p.gs(k + "x-nm"), y = p.gs(k + "y-nm"), dz = p.gs(k + "rel-ft"), vs = p.gs(k + "vs-fpm"); int lev = (int)p.gs(k + "level");
        if (lev < 2) { double up = sel == 1 ? 9900 : 2700, dn = sel == 2 ? -9900 : -2700; if (dz > up || dz < dn || ((sel == 3 || !all) && !ta)) continue; }
        double brg = std::atan2(x, y) * 57.29578 - ht, d = std::hypot(x, y) * scale; if (d > R - 6 || (arc && std::fabs(wrap180(brg)) > 84)) continue; Pt q = polar(o.x, o.y, d, brg); if (q.y > 575) continue;
        Col c = lev == 2 ? kAmber : kWhite; if (lev == 2) v.disc(q.x, q.y, 8, c); else { std::vector<Pt> s = {{q.x, q.y - 9}, {q.x + 8, q.y}, {q.x, q.y + 9}, {q.x - 8, q.y}}; if (lev == 1) v.fill(s, c); else v.poly(s, c, 2.2, true); }
        int h = (int)std::lround(std::fabs(dz) / 100); if (h > 99) h = 99; v.textHalo(q.x, q.y + (dz >= 0 ? -20 : 21), (dz >= 0 ? "+" : "-") + fmt("%02.0f", (double)h), 14, c, C);
        if (std::fabs(vs) > 500) { double s = vs > 0 ? 1 : -1; v.line(q.x + 16, q.y + 8 * s, q.x + 16, q.y - 8 * s, c, 2.2); v.poly({{q.x + 12, q.y - 3 * s}, {q.x + 16, q.y - 9 * s}, {q.x + 20, q.y - 3 * s}}, c, 2.2); } }
}
} // namespace

void nd(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; int m = (int)p.g(side ? "controls/efis-r-mode" : "controls/efis-l-mode", ARC); double range = p.g(side ? "controls/efis-r-range" : "controls/efis-l-range", 0);
    if (range <= 0) { double a = p.g("pos/ra-ft", 9999), gs = p.g("vel/gs-kt"); range = gs < 60 ? 10 : a < 3500 ? 10 : a < 9000 ? 20 : a < 18000 ? 40 : 160; }
    const bool tru = p.on("controls/true-mag") || std::fabs(p.g("pos/lat-deg")) > 82; double ht = p.g("att/hdg-true-deg"), hm = tru ? ht : p.g("att/hdg-mag-deg"), dv = tru ? wrap180(ht - p.g("att/hdg-mag-deg")) : 0; bool vd = m == ARC || m == NAV; bool arc = m == ARC; Pt o = arc ? Pt{322, 491} : Pt{322, m == NAV ? 326.0 : 372.0}; double R = arc ? 380 : m == NAV ? 214 : 244;
    Geo g{p.g("pos/lat-deg"), p.g("pos/lon-deg"), m == PLAN ? 0 : ht, (arc ? R / range : R / (range / 1)), o};
    if (!p.on("sys/adirs-hdg", 1)) { v.arc(o.x, o.y, R, arc ? -54 : -180, arc ? 54 : 180, kRed, 2.6); v.text(o.x, o.y - R + 50, "HDG", 22, kRed, C); v.text(o.x, 300, "MAP NOT AVAIL", 18, kRed, C); const double al0 = std::max({p.g("sys/ir-1-align-s"), p.g("sys/ir-2-align-s"), p.g("sys/ir-3-align-s")}); if (al0 > 0) v.text(o.x, 332, fmt("IR ALIGNING, %.0f MIN", std::ceil(al0 / 60)), 15, kWhite, C); return; }
    if (!p.on("sys/adirs-nav", 1) || !fmsOk(p, side)) { compass(f, o, R, hm, arc); v.line(o.x, o.y - R - 14, o.x, o.y - R + 18, kYellow, 5.5); v.text(o.x, 300, "MAP NOT AVAIL", 18, kRed, C); const double al = std::max({p.g("sys/ir-1-align-s"), p.g("sys/ir-2-align-s"), p.g("sys/ir-3-align-s")}); if (!fmsOk(p, side)) v.text(o.x, 332, fmsOf(p, side) == 2 ? "FMS 2 FAIL" : "FMS 1 FAIL", 15, kAmber, C); else if (al > 0) v.text(o.x, 332, fmt("IR ALIGNING, %.0f MIN", std::ceil(al / 60)), 15, kWhite, C); aircraft(v, o.x, o.y); return; }
    std::vector<Wpt> w = route(f, g); v.push(); v.clip(4, 0, 634, vd ? 582 : 796);
    const bool wxOn = !p.on("controls/surv-wxr-off") && p.g("dmg/radar", 1) > .5, wx = vd && f.st.radar && wxOn && p.on(side ? "controls/efis-r-wx" : "controls/efis-l-wx");
    if (vd) { v.push(); if (arc) { std::vector<Pt> c; for (double a = -54; a <= 54.1; a += 3) c.push_back(polar(o.x, o.y, R, a)); c.push_back({634, 560}); c.push_back({8, 560}); v.clipPoly(c); } if (wx) weather(f, g, range, o, R, side); else terrain(f, g, range, o, R, side); if (m != PLAN) shear(f, g, range, o, R); v.pop(); }
    if (arc) { for (int i = 1; i < 4; i++) { double r = R * i / 4; v.arcDash(o.x, o.y, r, -78, 78, kWhite, 2.2, i == 1 ? 9 : 8, i == 1 ? 8 : 7); if (i > 1) for (int s : {-1, 1}) { Pt q = polar(o.x, o.y, r - 24, s * 72); std::string l = std::fmod(range * i / 4, 1) ? fmt("%.1f", range * i / 4) : fmt("%.0f", range * i / 4); v.textHalo(q.x, q.y, l, 14, kCyan, C); } } }
    else if (m != PLAN) { if (m == NAV) { v.arcDash(o.x, o.y, R / 2, 0, 359.9, kWhite, 2.2, 8, 7); for (int k : {0, 1}) { Pt q = polar(o.x, o.y, k ? R - 20 : R / 2 - 18, 225); double r = k ? range : range / 2; v.textHalo(q.x, q.y, std::fmod(r, 1) ? fmt("%.1f", r) : fmt("%.0f", r), 14, kCyan, C); } } }
    else { v.circle(o.x, o.y, R, kWhite, 2.6); v.arcDash(o.x, o.y, R / 2, 0, 359.9, kWhite, 2.2, 8, 7); const char* n[4] = {"N", "E", "S", "W"}; for (int i = 0; i < 4; i++) { Pt q = polar(o.x, o.y, R - 20, i * 90); v.text(q.x, q.y, n[i], 18, kWhite, C); } }
    if (m >= NAV) { navaids(f, g, arc ? R : R * 1.2, side); drawRoute(f, g, w, arc ? R - 4 : R * 1.25); drawTmpy(f, g); }
    if (m != PLAN) {
        compass(f, o, R, hm, arc);
        if (tru) { v.fillRect(o.x - 34, o.y - R - (arc ? 62 : 58), 68, 22, kBack); v.rect(o.x - 34, o.y - R - (arc ? 62 : 58), 68, 22, kCyan, 2); v.text(o.x, o.y - R - (arc ? 51 : 47), "TRUE", 14, kCyan, C); } double tr = wrap180(p.g("att/track-mag-deg") + dv - hm); Pt q = polar(o.x, o.y, R - 10, tr); v.push(); v.move(q.x, q.y); v.rot(tr); v.poly({{0, -9}, {6, 0}, {0, 9}, {-6, 0}}, kGreen, 2.6, true); v.pop();
        if (!p.on("ap/hdg-managed", 1) && p.g("vel/gs-kt") > 30) { Pt a = polar(o.x, o.y, 40, tr), b = polar(o.x, o.y, R - 20, tr); if (w.empty() || p.has("ap/target-hdg-deg")) v.line(a.x, a.y, b.x, b.y, kGreen, 2.4); }
        if (p.has("ap/target-hdg-deg") && !p.on("ap/hdg-managed", 0)) { double d = wrap180(p.g("ap/target-hdg-deg") + dv - hm); if (!arc || std::fabs(d) < 54) { v.push(); v.move(o.x, o.y); v.rot(d); v.poly({{0, -R}, {-10, -R - 17}, {10, -R - 17}}, kCyan, 2.8, true); v.pop(); } else v.text(d > 0 ? 618 : 26, 262, fmt("%03.0f", wrap360(p.g("ap/target-hdg-deg"))), 15, kCyan, d > 0 ? RT : L); }
        if (p.on("nav/ils/tuned")) { double d = wrap180(p.g("nav/ils/course-deg") + dv - hm); if (!arc || std::fabs(d) < 54) { v.push(); v.move(o.x, o.y); v.rot(d); v.line(0, -R + 4, 0, -R - 20, kMag, 3); v.line(-8, -R - 8, 8, -R - 8, kMag, 3); v.pop(); } }
        v.line(o.x, o.y - R - 14, o.x, o.y - R + 18, kYellow, 5.5);
        if (m == LS || m == VOR) { double d = wrap180(p.g("nav/ils/course-deg") + dv - hm), dev = p.g("nav/ils/loc-dev"); v.push(); v.move(o.x, o.y); v.rot(d); v.line(0, -R + 12, 0, -96, kMag, 4); v.line(-14, -R + 48, 14, -R + 48, kMag, 4); v.line(0, 96, 0, R - 12, kMag, 4); for (int k : {-2, -1, 1, 2}) v.circle(k * 46, 0, 5, kWhite, 2.4); if (p.on("nav/ils/loc-valid")) v.line(dev * 92, -88, dev * 92, 88, kMag, 4); v.pop();
            if (m == LS) for (int k : {-2, -1, 1, 2}) v.circle(612, o.y + k * 56, 5, kWhite, 2.4); if (m == LS && p.on("nav/ils/gs-valid")) { double y = o.y - clampd(p.g("nav/ils/gs-dev"), -1, 1) * 112; v.line(602, o.y, 622, o.y, kYellow, 4); v.poly({{612, y - 13}, {620, y}, {612, y + 13}, {604, y}}, kMag, 3, true); } }
        aircraft(v, o.x, o.y);
    } else { Pt q = o; v.push(); v.move(q.x, q.y); v.rot(ht); aircraft(v, 0, 0); v.pop(); }
    if (m != PLAN) traffic(f, o, R / range, ht, arc ? R : R * 1.05, range, arc, side);
    v.pop();
    topData(f, (Mode)m);
    // message window
    { double x = 168, y = 538, w2 = 306, h2 = 23; bool gnd = p.on("gear/left/wow"); std::vector<std::pair<std::string, Col>> ms; if (gnd || p.g("pos/ra-ft", 9999) < 1000) ms.push_back({"TA ONLY", kWhite}); if (p.on("nav/gps-primary", 1) && f.st.lastT >= 0 && f.t < 20) ms.push_back({"NAV PRIMARY", kWhite});
      if (vd && !ms.empty()) { auto& s = ms[(size_t)((int)(f.t / 4) % (int)ms.size())]; v.fillRect(x, y, w2, h2, kBack); v.rect(x, y, w2, h2, kGrey, 2.2); v.text(x + w2 / 2, y + h2 / 2, s.first, 14, s.second, C); } }
    if (wx) { const double gn = p.g("controls/wxr-gain"); v.text(630, 480, std::fabs(gn) > .03 ? fmt("WX %+.0f DB", gn * 16) : "WX", 14, kCyan, RT); v.text(630, 498, p.on("controls/surv-wxr-auto") ? fmt("%+.1f\u00b0 MAN", p.g("controls/wxr-tilt") * 15) : "ELEVN AUTO", 12, kCyan, RT); if (p.on("controls/surv-vd-azim")) v.text(630, 516, "VD AZIM MAN", 11.5, kCyan, RT); }
    else if (vd && p.on("controls/surv-wxr-off") && p.on(side ? "controls/efis-r-wx" : "controls/efis-l-wx")) v.text(630, 480, "WXR OFF", 14, kAmber, RT);
    if (const int sh = (int)p.g("warn/ws-ahead"); sh && m != PLAN) { v.fillRect(o.x - 58, 458, 116, 24, kBack); v.text(o.x, 470, "W/S AHEAD", 17, sh > 1 ? kRed : kAmber, C); }
    if (vd && !wx && (p.on("controls/surv-terr-off") || p.on("controls/ovhd/terr-off"))) v.text(630, 498, "TERR OFF", 14, kAmber, RT); else if (vd && !wx && f.st.terrain && p.on("controls/efis-terr", 1)) { v.text(630, 498, "TERR", 14, kCyan, RT); v.fillRect(584, 508, 47, 38, kBack); v.rect(584, 508, 47, 19, kAmber, 2); v.rect(584, 527, 47, 19, kAmber, 2); v.text(628, 518, fmt("%03.0f", std::max(0.0, f.st.terrLat / 100)), 13, kAmber, RT); v.text(628, 537, fmt("%03.0f", std::max(0.0, f.st.terrLon / 100)), 13, kGreen, RT); }
    if (!vd && p.on("nav/ils/tuned")) { v.text(630, 45 + 60, p.on("nav/ils/rnav") ? "FLS1" : "ILS1 " + fmt("%.2f", p.g("nav/ils/freq") > 1000 ? p.g("nav/ils/freq") / 1000 : p.g("nav/ils/freq")), 15, kMag, RT); v.text(630, 130, fmt("CRS %03.0f°", p.g("nav/ils/course-deg")), 15, kMag, RT); v.text(630, 155, p.s("nav/ils/ident"), 15, kMag, RT); }
    if (const int cs = (int)p.g(side ? "nd/chrono-r-st" : "nd/chrono-l-st")) { const double c = p.g(side ? "nd/chrono-r" : "nd/chrono-l"); const double y = vd ? 548 : 770; const std::string t = c >= 3600 ? fmt("%02d H %02d", (int)(c / 3600), (int)(c / 60) % 60) : fmt("%02d'%02d\"", (int)(c / 60), (int)c % 60); v.fillRect(6, y - 15, 104, 30, kBack); v.rect(6, y - 15, 104, 30, kGrey, 2.2); v.text(58, y, t, 17, cs == 2 ? kWhite : kGreen, C); }
    if (p.on("controls/ovhd/tcas-off") || p.g("controls/tcas-mode", 3) < .5) v.text(12, vd ? 516 : 740, "TCAS OFF", 13, kAmber);
    if (vd) vertical(f, g, w, range);
}
} // namespace av::a350
