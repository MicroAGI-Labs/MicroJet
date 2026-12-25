// Navigation display of the A330/A340 (EIS2): ROSE LS / VOR / NAV, ARC and PLAN, 10 to 320 NM.
#include "A330.h"
#include "../Fmplan.h"
namespace av::a330 {
namespace {
enum Mode { LS = 0, VOR = 1, NAV = 2, ARC = 3, PLAN = 4 };
// station the n-th VOR receiver is tuned to: by the MCDU (Mcdu330.mm), or by the radio panel
std::string tunedVor(Props& p, int n) { const std::string a = p.s(n ? "nav/vor2/ident" : "nav/vor1/ident"); return a.empty() && !p.bus.has("nav/vor1/freq") ? p.s("com/vor-ident") : a; }
struct Wpt { double lat, lon, alt; std::string id; double x, y, d; };
struct Geo { double lat, lon, up, k; Pt o; };                              // up = true bearing at the top, k = px per nm
Pt nm(const Geo& g, double lat, double lon) { const double e = wrap180(lon - g.lon) * 60 * std::cos(g.lat * kD2R), n = (lat - g.lat) * 60, a = g.up * kD2R; return {e * std::cos(a) - n * std::sin(a), -(e * std::sin(a) + n * std::cos(a))}; }
Pt scr(const Geo& g, double lat, double lon) { const Pt q = nm(g, lat, lon); return {g.o.x + q.x * g.k, g.o.y + q.y * g.k}; }
// a round picture of N x N cells, enlarged once to the pixels of the screen (only the part that is on it): copying that is far quicker than letting every frame enlarge the small one
struct Pic { double t = -99, hi = 0, lo = 0; CGImageRef im = nullptr; CGRect at{}; };
void enlarge(Frame& f, Pic& K, const std::vector<uint8_t>& px, int N, Pt c, double R) {
    static CGColorSpaceRef cs = CGColorSpaceCreateWithName(kCGColorSpaceSRGB); const double k = std::fabs(CGContextGetCTM(f.v.c).a), x0 = std::floor(std::max(0.0, c.x - R) * k), x1 = std::ceil(std::min(640.0, c.x + R) * k), y0 = std::floor(std::max(0.0, c.y - R) * k), y1 = std::ceil(std::min(560.0, c.y + R) * k); const int w = (int)(x1 - x0), h = (int)(y1 - y0); std::vector<uint32_t> o((size_t)w * h, 0); std::vector<int> col((size_t)w);
    auto cell = [&](double q, double m) { const int i = (int)std::floor(((q + .5) / k - (m - R)) / (2 * R) * N); return i >= 0 && i < N ? i : -1; }; for (int x = 0; x < w; x++) col[(size_t)x] = cell(x0 + x, c.x); const uint32_t* q = (const uint32_t*)px.data();
    for (int y = 0; y < h; y++) { const int j = cell(y0 + y, c.y); if (j < 0) continue; uint32_t* r = &o[(size_t)y * w]; for (int x = 0; x < w; x++) if (col[(size_t)x] >= 0) r[x] = q[j * N + col[(size_t)x]]; }
    CGContextRef b = CGBitmapContextCreate(o.data(), (size_t)w, (size_t)h, 8, (size_t)w * 4, cs, (uint32_t)kCGImageAlphaPremultipliedFirst | (uint32_t)kCGBitmapByteOrder32Little); if (K.im) CGImageRelease(K.im); K.im = CGBitmapContextCreateImage(b); CGContextRelease(b); K.at = CGRectMake(x0 / k, y0 / k, w / k, h / k);
}
void put(Frame& f, const Pic& K) { if (!K.im) return; f.v.push(); f.v.move(K.at.origin.x, K.at.origin.y + K.at.size.height); f.v.scale(1, -1); CGContextDrawImage(f.v.c, CGRectMake(0, 0, K.at.size.width, K.at.size.height), K.im); f.v.pop(); }

// pictures kept by range and mode: two pilots with different ranges must not throw away each other's, with the same range they share it
Pic& kept(std::map<int, Pic>& m, double rNm, bool arc) { return m[(int)std::lround(rNm * 10) * 2 + arc]; }
// terrain below and ahead, dot patterns by the height relative to the aircraft; a new picture every 1.2 s. behind: how far the picture reaches aft, in parts of the range
void terrain(Frame& f, const Geo& g, double rNm, Pt c, double R, double behind) {
    static std::map<int, Pic> pics; Persist& st = f.st; const int N = 200; Pic& K = kept(pics, rNm, behind < 1);
    if (std::fabs(f.t - K.t) > 1.2 || !K.im) {
        K.t = f.t; std::vector<uint8_t> px((size_t)N * N * 4, 0); const double alt = f.p.g("pos/alt-msl-ft"), a = g.up * kD2R, cl = std::cos(g.lat * kD2R), sa = std::sin(a), ca = std::cos(a); double lo = 1e9, hi = -1e9, cut = -1e9; const bool gd = f.p.g("gear/left/pos") > .9;
        if (f.p.g("nav/ils/dist-nm", 99) < 15 && f.p.on("nav/ils/tuned")) cut = st.terrain(f.p.g("nav/ils/lat"), f.p.g("nav/ils/lon")) * 3.28084 + 400; if (onGround(f.p)) cut = alt + 400; if (std::isnan(cut)) cut = -1e9;
        for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) {
            const double sx = (i - N / 2 + .5) / (N / 2) * rNm, sy = -(j - N / 2 + .5) / (N / 2) * rNm; if (sx * sx + sy * sy > rNm * rNm || sy < -behind * rNm) continue; const double z = st.terrain(g.lat + (-sx * sa + sy * ca) / 60, g.lon + (sx * ca + sy * sa) / 60 / cl) * 3.28084; if (std::isnan(z)) continue; lo = std::min(lo, z); hi = std::max(hi, z);
            const double d = z - alt; Col k = kBack; int den = 0; if (z < cut) den = 0; else if (d > 2000) k = kRed, den = 2; else if (d > 1000) k = rgb(0xF5E13A), den = 2; else if (d > (gd ? -250 : -500)) k = rgb(0xF5E13A), den = 1; else if (d > -1000) k = rgb(0x20C030), den = 2; else if (d > -2000) k = rgb(0x20C030), den = 1; else if (z < 6 && z > -20) k = rgb(0x2FD6E6), den = 1;
            if (den == 2 ? (i % 3) != 2 || (j % 3) != 2 : den == 1 && ((i % 3 == 0 && j % 3 == 0) || (i % 3 == 1 && j % 3 == 1))) { uint8_t* q = &px[(size_t)(j * N + i) * 4]; q[2] = (uint8_t)(k.r * 230); q[1] = (uint8_t)(k.g * 230); q[0] = (uint8_t)(k.b * 230); q[3] = 255; }
        }
        enlarge(f, K, px, N, c, R); K.hi = hi; K.lo = lo;
    }
    st.terrLat = K.hi; st.terrLon = K.lo;
    put(f, K);
}
void weather(Frame& f, const Geo& g, double rNm, Pt c, double R, bool arc) {      // echoes ahead of the wings: green, yellow, red, turbulence magenta
    static std::map<int, Pic> pics; Persist& st = f.st; const int N = 200; Pic& K = kept(pics, rNm, arc);
    if (std::fabs(f.t - K.t) > 1.5 || !K.im) {
        K.t = f.t; std::vector<uint8_t> px((size_t)N * N * 4, 0); Props& p = f.p; const double a = g.up * kD2R, sa = std::sin(a), ca = std::cos(a), cl = std::cos(g.lat * kD2R), h = p.g("att/hdg-true-deg"), tilt = p.g("controls/wxr-tilt") * 15, gain = p.g("controls/wxr-gain") * 16, altM = p.g("pos/alt-msl-ft") * .3048, topM = p.g("wx/storm-top-m", 11000), grM = p.g("pos/ground-elev-m"); const bool automatic = !p.on("controls/surv-wxr-auto"); const int mode = (int)std::lround(p.g("controls/wxr-mode", 1)); const bool map = mode == 2 && st.terrain;
        for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) {
            const double sx = (i - N / 2 + .5) / (N / 2) * rNm, sy = -(j - N / 2 + .5) / (N / 2) * rNm, r = std::hypot(sx, sy); if (r > rNm || r < .3) continue; const double e = sx * ca + sy * sa, n = -sx * sa + sy * ca; if (std::fabs(std::remainder(std::atan2(e, n) / kD2R - h, 360)) > 90) continue; const double la = g.lat + n / 60, lo = g.lon + e / 60 / cl; double z;
            if (map) { const double z0 = st.terrain(la, lo), z1 = st.terrain(la + n / r / 60, lo + e / r / 60 / cl); if (std::isnan(z0) || std::isnan(z1) || z0 < 1) continue; z = 24 + clampd((z1 - z0) / 18, -6, 14); }      // ground map: slopes that face the aircraft send more back, water nothing
            else z = st.radar(la, lo);
            if (z < 20) continue;
            if (!automatic && !map) { const double hb = altM + r * 1852 * std::tan((tilt - .5) * kD2R), hw = r * 1852 * std::tan(1.7 * kD2R); z -= hb - hw > topM ? 60 : hb + hw > topM ? 60 * (hb + hw - topM) / (2 * hw) * .4 : 0; if (hb - hw < grM && z < 34) z = std::max(z, 30 - std::fabs(hb - grM) / 200); } z += gain; if (z < 20) continue;
            const Col k = z > 48 && r < 40 && mode == 1 ? rgb(0xE040E0) : z > 40 ? kRed : z > 30 ? rgb(0xF5D020) : rgb(0x18B428); uint8_t* q = &px[(size_t)(j * N + i) * 4]; q[2] = (uint8_t)(k.r * 225); q[1] = (uint8_t)(k.g * 225); q[0] = (uint8_t)(k.b * 225); q[3] = 255;
        }
        enlarge(f, K, px, N, c, R);
    }
    put(f, K);
}
void shear(Frame& f, const Geo& g, double rNm, Pt c, double R) {        // windshear ahead: red and black arcs, yellow lines to the edge
    if (f.p.g("wx/shear-ahead") < 1.5 || f.p.on("controls/wxr-pws-off")) return; const double t = f.p.g("att/track-true-deg") - g.up, d = std::max(34.0, f.p.g("wx/shear-ahead-nm") / rNm * R), w = clampd(1500 / std::max(d, 60.0), 7, 16);
    for (int s : {-1, 1}) { const Pt a = polar(c.x, c.y, d, t + s * (w + 3)), b = polar(c.x, c.y, R, t + s * (w + 3)); f.v.line(a.x, a.y, b.x, b.y, kYellow, 2.6); } for (int k = 0; k < 5; k++) f.v.arc(c.x, c.y, d + k * 7, t - w, t + w, k & 1 ? kBack : kRed, 7.5);
}
void aircraft(Canvas& v, double x, double y) { v.line(x - 25, y, x + 25, y, kYellow, 5); v.line(x, y - 22, x, y + 34, kYellow, 5); v.line(x - 11, y + 25, x + 11, y + 25, kYellow, 5); }
std::vector<Wpt> route(Frame& f, const Geo& g) {
    std::vector<Wpt> r; const int n = std::min(120, (int)f.p.g("nav/route/count")); double d = 0; Pt prev{};
    for (int i = 0; i < n; i++) { const std::string b = "nav/route/" + std::to_string(i) + "/"; Wpt w; w.lat = f.p.gs(b + "lat"); w.lon = f.p.gs(b + "lon"); w.alt = f.p.gs(b + "alt-ft"); w.id = f.p.s(b + "ident"); const Pt q = nm(g, w.lat, w.lon); w.x = q.x; w.y = q.y; if (i) d += std::hypot(q.x - prev.x, q.y - prev.y); prev = q; w.d = d; r.push_back(w); } return r;
}
void drawRoute(Frame& f, const Geo& g, const std::vector<Wpt>& w, double maxPx, int side) {
    Canvas& v = f.v; if (w.empty()) return; const int act = (int)f.p.g("nav/route/active"), n = (int)w.size(); const bool nav = f.p.on("ap/hdg-managed", 1), cst = f.p.on(side ? "controls/efis-r-cstr" : "controls/efis-l-cstr") || f.p.on("controls/efis-cstr"); std::vector<Pt> q; for (auto& a : w) q.push_back({g.o.x + a.x * g.k, g.o.y + a.y * g.k});
    CGContextRef c = v.c; const int from = std::max(0, act); if (from < n) {
        CGContextBeginPath(c); const Pt s = act > 0 ? q[(size_t)act - 1] : q[0]; CGContextMoveToPoint(c, s.x, s.y);
        for (int i = from; i < n; i++) { if (i == from && act <= 0) continue; const Pt a = q[(size_t)i]; if (i + 1 < n) { const Pt b = q[(size_t)i + 1]; CGContextAddArcToPoint(c, a.x, a.y, b.x, b.y, std::min(26.0, .25 * std::hypot(b.x - a.x, b.y - a.y) + .1)); } else CGContextAddLineToPoint(c, a.x, a.y); }
        const CGFloat d[2] = {14, 9}; if (!nav) CGContextSetLineDash(c, 0, d, 2); CGContextSetRGBStrokeColor(c, kGreen.r, kGreen.g, kGreen.b, 1); CGContextSetLineWidth(c, 2.8); CGContextStrokePath(c); CGContextSetLineDash(c, 0, nullptr, 0); }
    for (int i = std::max(0, act); i < n; i++) { const std::string b = "nav/route/" + std::to_string(i) + "/"; const int h = (int)f.p.gs(b + "hold"); if (!h) continue; double r = f.p.g("nav/hold/r-nm"), l = f.p.g("nav/hold/l-nm"); if ((int)f.p.g("nav/hold/idx") != i + 1 || r <= 0) { const double al = w[(size_t)i].alt > 0 ? w[(size_t)i].alt : f.p.g("pos/alt-ind-ft"); fm::holdSize(std::max(f.p.g("spd/green-dot"), f.p.g("spd/vls")), al, f.p.g("air/wind-kt"), fm::legMin(f.p.gs(b + "hold-min"), al), r, l); } const bool ex = i == act && f.p.on("nav/hold/exit"); fm::drawHold(v, q[(size_t)i], g.k, f.p.gs(b + "hold-crs") - g.up, h, r, l, ex ? kWhite : kGreen, !nav || ex); }
    // top of descent: white arrow on the path
    if (f.p.on("nav/tod-valid") && act > 0 && act < n) if (const double s = w[(size_t)act].d - f.p.g("nav/active/dist-nm") + f.p.g("nav/tod-dist-nm"); f.p.g("nav/tod-dist-nm") > .5) for (int i = act; i < n; i++) if (s <= w[(size_t)i].d) { const double L = std::max(1e-6, w[(size_t)i].d - w[(size_t)i - 1].d), u = clampd((s - w[(size_t)i - 1].d) / L, 0, 1); const Pt a = q[(size_t)i - 1], b = q[(size_t)i], m{lerp(a.x, b.x, u), lerp(a.y, b.y, u)}; if (std::hypot(m.x - g.o.x, m.y - g.o.y) < maxPx) { v.poly({{m.x - 12, m.y}, {m.x, m.y}, {m.x + 9, m.y + 11}}, kWhite, 2.6); v.poly({{m.x + 9, m.y + 3}, {m.x + 10, m.y + 12}, {m.x + 1, m.y + 12}}, kWhite, 2.6); } break; }
    std::vector<Pt> used; for (int i = std::max(0, act - 1); i < n; i++) { const Pt a = q[(size_t)i]; if (std::hypot(a.x - g.o.x, a.y - g.o.y) > maxPx + 14) continue; const Col k = i == act ? kWhite : kGreen; const std::string& id = w[(size_t)i].id; v.fill({{a.x, a.y - 9}, {a.x + 7, a.y}, {a.x, a.y + 9}, {a.x - 7, a.y}}, kBack); v.poly({{a.x, a.y - 9}, {a.x + 7, a.y}, {a.x, a.y + 9}, {a.x - 7, a.y}}, k, 2.6, true);
        bool free = true; for (auto& u : used) if (std::fabs(u.x - a.x) < 74 && std::fabs(u.y - a.y) < 17) free = false; if (!free) continue; used.push_back(a);      // names of close points would lie on each other
        v.textHalo(a.x + 12, a.y + 10, id, 13.5, k); if (cst && w[(size_t)i].alt > 0 && i + 1 < n) { v.circle(a.x, a.y, 14, kMag, 2.4); v.textHalo(a.x + 12, a.y + 28, w[(size_t)i].alt >= 7000 ? fmt("FL%.0f", w[(size_t)i].alt / 100) : fmt("%.0f", w[(size_t)i].alt), 12.5, kMag); used.push_back({a.x, a.y + 18}); } }
}
void navaids(Frame& f, const Geo& g, double maxPx, int side) {
    Canvas& v = f.v; Props& p = f.p; auto each = [&](const char* cat, auto fn) { if (!std::strcmp(cat, "vor") && !p.bus.has("nav/vor/count")) cat = "aid"; const int n = std::min(60, (int)p.gs(std::string("nav/") + cat + "/count")); for (int i = 0; i < n; i++) { const std::string b = std::string("nav/") + cat + "/" + std::to_string(i) + "/"; const Pt q = scr(g, p.gs(b + "lat"), p.gs(b + "lon")); if (std::hypot(q.x - g.o.x, q.y - g.o.y) < maxPx) fn(q, p.s(b + "ident"), b); } }; auto opt = [&](const char* l, const char* r) { return p.on(side ? r : l); };
    if (opt("controls/efis-l-arpt", "controls/efis-r-arpt")) each("apt", [&](Pt q, const std::string& id, const std::string&) { for (int k = 0; k < 4; k++) { const Pt u = polar(0, 0, 9, k * 45); v.line(q.x - u.x, q.y - u.y, q.x + u.x, q.y + u.y, kMag, 2.2); } v.textHalo(q.x + 13, q.y + 7, id, 12.5, kMag); });
    if (opt("controls/efis-l-ndb", "controls/efis-r-ndb")) each("ndb", [&](Pt q, const std::string& id, const std::string&) { v.poly({{q.x, q.y - 9}, {q.x + 9, q.y + 7}, {q.x - 9, q.y + 7}}, kMag, 2.4, true); v.textHalo(q.x + 13, q.y + 7, id, 12.5, kMag); });
    if (opt("controls/efis-l-wpt", "controls/efis-r-wpt")) each("wpt", [&](Pt q, const std::string& id, const std::string&) { v.poly({{q.x, q.y - 7}, {q.x + 6, q.y}, {q.x, q.y + 7}, {q.x - 6, q.y}}, kMag, 2.2, true); v.textHalo(q.x + 11, q.y + 9, id, 11.5, kMag); });
    if (opt("controls/efis-l-vord", "controls/efis-r-vord")) { const std::string tuned = tunedVor(p, 0); each("vor", [&](Pt q, const std::string& id, const std::string&) { const Col k = id == tuned ? kCyan : kMag; v.line(q.x - 10, q.y, q.x + 10, q.y, k, 2.4); v.line(q.x, q.y - 10, q.x, q.y + 10, k, 2.4); v.circle(q.x, q.y, 6, k, 2.2); v.textHalo(q.x + 13, q.y + 7, id, 12.5, k); }); }
    each("rwy", [&](Pt q, const std::string&, const std::string& b) { const double h = p.gs(b + "hdg-deg") - g.up, len = p.gs(b + "len-m", 3000) / 1852 * g.k; const Pt e = polar(q.x, q.y, len, h), n = polar(0, 0, std::max(3.0, 60 / 1852.0 * g.k / 2), h + 90); v.line(q.x + n.x, q.y + n.y, e.x + n.x, e.y + n.y, kWhite, 2.4); v.line(q.x - n.x, q.y - n.y, e.x - n.x, e.y - n.y, kWhite, 2.4); });
    if (p.on("nav/ils/tuned") && p.g("nav/ils/dist-nm") > 0 && p.has("nav/ils/lat")) { const double var = wrap180(p.g("att/hdg-true-deg") - p.g("att/hdg-mag-deg")); const Pt q = scr(g, p.g("nav/ils/lat"), p.g("nav/ils/lon")), e = polar(q.x, q.y, 12 * g.k, p.g("nav/ils/course-deg") + var + 180 - g.up); v.dash(q.x, q.y, e.x, e.y, kMag, 2, 10, 6); }
}
void compass(Frame& f, Pt o, double R, double h, bool arc) {
    Canvas& v = f.v; const double span = arc ? 53 : 180; if (arc) v.arc(o.x, o.y, R, -span, span, kWhite, 2.6); else v.circle(o.x, o.y, R, kWhite, 2.6);
    for (int k = (int)std::ceil((h - span) / 5) * 5; k <= h + span - (arc ? 0 : 4); k += 5) { const double a = k - h; const int kk = ((k % 360) + 360) % 360; const Pt p0 = polar(o.x, o.y, R, a), p1 = polar(o.x, o.y, R + (kk % 10 ? 7 : 14), a); v.line(p0.x, p0.y, p1.x, p1.y, kWhite, 2.4);
        if ((arc ? kk % 10 == 0 : kk % 30 == 0) && std::fabs(a) < (arc ? 49 : 181)) { const Pt q = polar(o.x, o.y, R + 28, a); v.push(); v.move(q.x, q.y); v.rot(a); v.text(0, 0, fmt("%d", kk / 10), kk % 30 == 0 ? (arc ? 19 : 17) : 14.5, kWhite, C); v.pop(); } }
    if (!arc) for (int a = 45; a < 360; a += 45) if (a % 90) { const Pt p0 = polar(o.x, o.y, R + 4, a), q = polar(0, 0, 8, a + 90), e = polar(o.x, o.y, R + 16, a); v.fill({{p0.x, p0.y}, {e.x + q.x, e.y + q.y}, {e.x - q.x, e.y - q.y}}, kWhite); }
}
void traffic(Frame& f, Pt o, double scale, double ht, double R, double range, bool arc) {      // TCAS: hollow diamond other, filled near, amber disc advisory, red square resolution
    Canvas& v = f.v; Props& p = f.p; if (range > 40.5) return; const int n = std::min(16, (int)p.g("tcas/count")), sel = (int)(p.g("controls/tcas-range") + .5); const bool ta = p.on("tcas/ta");
    for (int i = n - 1; i >= 0; i--) { const std::string k = "tcas/" + std::to_string(i) + "/"; const double x = p.gs(k + "x-nm"), y = p.gs(k + "y-nm"), dz = p.gs(k + "rel-ft"), vs = p.gs(k + "vs-fpm"); const int lev = (int)p.gs(k + "level"); if (lev < 2 && (dz > (sel == 1 ? 9900 : 2700) || dz < (sel == 2 ? -9900 : -2700) || (sel == 3 && !ta))) continue;
        const double brg = std::atan2(x, y) * 57.29578 - ht, d = std::hypot(x, y) * scale; if (d > R - 6 || (arc && std::fabs(wrap180(brg)) > 84)) continue; const Pt q = polar(o.x, o.y, d, brg); const Col c = lev == 3 ? kRed : lev == 2 ? kAmber : lev == 1 ? kWhite : kWhite; if (lev == 3) v.fillRect(q.x - 8, q.y - 8, 16, 16, c); else if (lev == 2) v.disc(q.x, q.y, 8, c); else { const std::vector<Pt> s = {{q.x, q.y - 9}, {q.x + 8, q.y}, {q.x, q.y + 9}, {q.x - 8, q.y}}; if (lev == 1) v.fill(s, c); else v.poly(s, c, 2.2, true); }
        v.textHalo(q.x, q.y + (dz >= 0 ? -20 : 21), (dz >= 0 ? "+" : "-") + fmt("%02d", std::min(99, (int)std::lround(std::fabs(dz) / 100))), 14, c, C); if (std::fabs(vs) > 500) { const double s = vs > 0 ? 1 : -1; v.line(q.x + 16, q.y + 8 * s, q.x + 16, q.y - 8 * s, c, 2.2); v.poly({{q.x + 12, q.y - 3 * s}, {q.x + 16, q.y - 9 * s}, {q.x + 20, q.y - 3 * s}}, c, 2.2); } }
}
void topData(Frame& f, int m, double range, int side) {
    Canvas& v = f.v; Props& p = f.p; const bool fast = p.g("vel/tas-kt") > 60, nav = source(p, side).nav, air = source(p, side).air; (void)range;
    v.text(10, 19, "GS", 13, kWhite); v.text(88, 19, nav ? fmt("%.0f", p.g("vel/gs-kt")) : "---", 16.5, kGreen, RT); v.text(98, 19, "TAS", 13, kWhite); v.text(187, 19, fast && air ? fmt("%.0f", p.g("vel/tas-kt")) : "---", 16.5, kGreen, RT);
    const double wk = p.g("air/wind-kt"), wd = p.g("air/wind-dir-deg"), var = wrap180(p.g("att/hdg-true-deg") - p.g("att/hdg-mag-deg")); const bool tru = p.on("controls/true-mag") || std::fabs(p.g("pos/lat-deg")) > 82;
    if (fast && nav) { v.text(10, 45, fmt("%03.0f/%.0f", wrap360(std::round(wd - (tru ? 0 : var))), wk), 16, kGreen); if (wk >= 2) { v.push(); v.move(28, 76); v.rot(wd + 180 - (m == PLAN ? 0 : p.g("att/hdg-true-deg"))); v.line(0, 14, 0, -14, kGreen, 3); v.poly({{-6, -5}, {0, -15}, {6, -5}}, kGreen, 3); v.pop(); } } else v.text(10, 45, "---/---", 16, kGreen);
    const bool ls = p.on("nav/ils/tuned"); const double fr = p.g("nav/ils/freq") > 1000 ? p.g("nav/ils/freq") / 1000 : p.g("nav/ils/freq");
    if (m == LS) { if (ls) { v.text(630, 19, p.on("nav/ils/rnav") ? "FLS1" : "ILS1 " + fmt("%.2f", fr), 15.5, kMag, RT); v.text(556, 45, "CRS", 13, kWhite, RT); v.text(630, 45, fmt("%03.0f\u00b0", p.g("nav/ils/course-deg")), 15.5, kCyan, RT); v.text(630, 71, p.s("nav/ils/ident"), 15.5, kMag, RT); } else v.text(630, 19, "ILS1", 15.5, kRed, RT); return; }
    if (m == VOR) { const double q = p.g("nav/vor1/freq", p.g("com/vor-freq")); v.text(630, 19, "VOR1 " + (q > 0 ? fmt("%.2f", q) : std::string("---.--")), 15.5, kWhite, RT); v.text(556, 45, "CRS", 13, kWhite, RT); v.text(630, 45, fmt("%03.0f\u00b0", p.g("nav/vor1/crs")), 15.5, kCyan, RT); v.text(630, 71, tunedVor(p, 0), 15.5, kWhite, RT); return; }
    if (const std::string id = p.s("nav/active/ident"); !id.empty() && nav) {
        const double d = p.g("nav/active/dist-nm"), e = p.g("nav/active/eta-s"), now = p.g("sim/time-utc-s"); v.text(546, 19, id, 16, kWhite, RT); v.text(613, 19, fmt("%03.0f", wrap360(std::round(p.g(tru ? "nav/active/brg-true-deg" : "nav/active/brg-deg")))), 16.5, kGreen, RT); v.text(616, 19, "\u00b0", 16, kCyan);
        if (d < 20) v.num(600, 45, d, 1, 16, kGreen, RT); else v.text(600, 45, fmt("%.0f", d), 16, kGreen, RT); v.text(604, 46, "NM", 12.5, kCyan); if (e > 0 && p.g("vel/gs-kt") > 60) { const double u = std::fmod(e > now - 60 ? e : now + e, 86400); v.text(630, 71, fmt("%02d:%02d", (int)(u / 3600), (int)(u / 60) % 60), 16, kGreen, RT); } }
    std::string ap = ls ? "" : p.s("fms/procedure"); if (ls && p.g("nav/dist-to-dest-nm", 0) < 60) { const std::string r = p.s("nav/ils/runway"); ap = r.empty() ? "ILS " + p.s("nav/ils/ident") : (p.on("nav/ils/rnav") ? "RNV" : "ILS") + r; } if (!ap.empty() && (m == ARC || m == NAV)) v.text(318, 19, ap, 16, kGreen, C);
    if (const double x = p.g("nav/active/xtk-nm"); (m == ARC || m == NAV) && std::fabs(x) >= .05 && nav && !p.s("nav/active/ident").empty()) v.textHalo(318 + 34, m == ARC ? 540 : 362, fmt("%.1f%s", std::fabs(x), x > 0 ? "R" : "L"), 13.5, kGreen, L);
}
// receivers in the lower corners, chosen with the ADF/VOR selectors of the EFIS panel (controls/efis-<side>-brg1, -brg2: -1 ADF, 0 off, 1 VOR), and their needles
void receivers(Frame& f, const Geo& g, Pt o, double R, int m, int side) {
    Canvas& v = f.v; Props& p = f.p; if (m == PLAN) return; const char* key[2][2] = {{"controls/efis-l-brg1", "controls/efis-l-brg2"}, {"controls/efis-r-brg1", "controls/efis-r-brg2"}};
    for (int n = 0; n < 2; n++) {
        const int s = (int)std::lround(p.g(key[side][n])); if (!s) continue; const bool adf = s < 0; const std::string use = adf ? (p.bus.has("nav/adf1/freq") ? p.s(n ? "nav/adf2/ident" : "nav/adf1/ident") : p.s("com/adf-ident")) : tunedVor(p, n); const double x = n ? 632 : 8; const Align A = n ? RT : L;
        double la = 0, lo = 0; bool ok = false; const char* cat = adf ? "ndb" : p.bus.has("nav/vor/count") ? "vor" : "aid"; const int cnt = std::min(60, (int)p.gs(std::string("nav/") + cat + "/count")); for (int i = 0; i < cnt && !ok; i++) { const std::string b = std::string("nav/") + cat + "/" + std::to_string(i) + "/"; if (!use.empty() && p.s(b + "ident") == use) la = p.gs(b + "lat"), lo = p.gs(b + "lon"), ok = true; }
        const Col k = adf ? kGreen : kWhite; v.text(x, 566, std::string(adf ? "ADF" : "VOR") + (n ? "2" : "1"), 14, k, A); v.text(x, 588, ok ? use : "---", 14, k, A); if (!ok) continue; const Pt q = nm(Geo{g.lat, g.lon, g.up, 1, {}}, la, lo); const double d = std::hypot(q.x, q.y), a = std::atan2(q.x, -q.y) / kD2R; if (!adf) { const std::string ds = d < 20 ? fmt("%.1f", d) : fmt("%.0f", d); v.text(n ? 604 : 8, 610, ds, 14, kGreen, A); v.text(n ? 608 : 12 + v.textWidth(ds, 14), 611, "NM", 11.5, kCyan); }
        v.push(); v.move(o.x, o.y); v.rot(a); const double r0 = m == ARC ? 46 : 60; if (n == 0) { v.line(0, -r0, 0, -R + 4, k, 2.6); v.poly({{-9, -R + 34}, {0, -R + 20}, {9, -R + 34}}, k, 2.6); if (m != ARC) { v.line(0, r0, 0, R - 4, k, 2.6); } } else { for (int z : {-1, 1}) v.line(z * 4, -r0, z * 4, -R + 36, k, 2.6); v.poly({{-11, -R + 38}, {0, -R + 22}, {11, -R + 38}}, k, 2.6, true); v.line(0, -R + 22, 0, -R + 4, k, 2.6); if (m != ARC) for (int z : {-1, 1}) v.line(z * 4, r0, z * 4, R - 4, k, 2.6); } v.pop();
    }
}
} // namespace

void nd330(Frame& f, int side) {
    Canvas& v = f.v; Props& p = f.p; const int m = (int)clampd(std::round(p.g(side ? "controls/efis-r-mode" : "controls/efis-l-mode", ARC)), 0, 4); double range = p.g(side ? "controls/efis-r-range" : "controls/efis-l-range"); if (range <= 0) { const double a = p.g("pos/ra-ft", 9999), gs = p.g("vel/gs-kt"); range = gs < 60 || a < 3500 ? 10 : a < 9000 ? 20 : a < 18000 ? 40 : 160; } range = clampd(range, 10, 320);
    const bool tru = p.on("controls/true-mag") || std::fabs(p.g("pos/lat-deg")) > 82, arc = m == ARC, ls = p.on("nav/ils/tuned"); const double ht = p.g("att/hdg-true-deg"), hm = tru ? ht : p.g("att/hdg-mag-deg"), dv = tru ? wrap180(ht - p.g("att/hdg-mag-deg")) : 0; const Pt o = arc ? Pt{318, 516} : Pt{318, 336}; const double R = arc ? 398 : 224, full = arc ? range : range;
    const double align = std::max({p.g("sys/ir-1-align-s"), p.g("sys/ir-2-align-s"), p.g("sys/ir-3-align-s")}); auto noMap = [&](const char* s, Col k) { v.text(o.x, 300, s, 18, k, C); if (align > 0) v.text(o.x, 330, fmt("IR ALIGN  %.0f MIN", std::ceil(align / 60)), 15, kWhite, C); };
    if (!source(p, side).hdg) { if (arc) v.arc(o.x, o.y, R, -53, 53, kRed, 2.6); else v.circle(o.x, o.y, R, kRed, 2.6); v.text(o.x, o.y - R + 50, "HDG", 22, kRed, C); noMap("MAP NOT AVAIL", kRed); topData(f, m, range, side); return; }
    if (!p.on("sys/adirs-nav", 1) || !fmsOk(p, side)) { compass(f, o, R, hm, arc); v.line(o.x, o.y - R - 14, o.x, o.y - R + 18, kYellow, 5.5); noMap("MAP NOT AVAIL", kRed); if (!fmsOk(p, side)) v.text(o.x, 356, fmsOf(p, side) == 2 ? "FM 2 FAIL" : "FM 1 FAIL", 15, kAmber, C); aircraft(v, o.x, o.y); topData(f, m, range, side); return; }
    Geo g{p.g("pos/lat-deg"), p.g("pos/lon-deg"), m == PLAN ? 0 : ht, R / full, o}; double pla = g.lat, plo = g.lon;
    if (m == PLAN) { const int i = (int)p.g(side ? "mcdu/2/plan-wpt" : "mcdu/1/plan-wpt", -1), n = (int)p.g("nav/route/count"); const int j = i >= 0 && i < n ? i : (int)p.g("nav/route/active"); if (j < n && n > 0) { const std::string b = "nav/route/" + std::to_string(j) + "/"; g.lat = p.gs(b + "lat"); g.lon = p.gs(b + "lon"); } }
    const std::vector<Wpt> w = route(f, g); const bool map = m >= NAV, vd = m == ARC || m == NAV, wxOn = !p.on("controls/surv-wxr-off") && p.g("dmg/radar", 1) > .5, wx = m != PLAN && f.st.radar && wxOn && p.on(side ? "controls/efis-r-wx" : "controls/efis-l-wx"), terrOff = p.on("controls/surv-terr-off") || p.on("controls/ovhd/terr-off"), terr = vd && !wx && f.st.terrain && p.on(side ? "controls/efis-r-terr" : "controls/efis-l-terr", p.g("controls/efis-terr", 1)) && !terrOff;
    v.push(); if (arc) { std::vector<Pt> c; for (double a = -53; a <= 53.1; a += 3.5) c.push_back(polar(o.x, o.y, R, a)); c.push_back({640, 552}); c.push_back({0, 552}); v.clipPoly(c); }
    if (wx) weather(f, g, range, o, R, arc); else if (terr) terrain(f, g, range, o, R, arc ? (560 - o.y) / R : 1); if (m != PLAN) shear(f, g, range, o, R); v.pop();
    auto lab = [&](Pt q, double r) { v.textHalo(q.x, q.y, std::fmod(r, 1) ? fmt("%.1f", r) : fmt("%.0f", r), 14, kCyan, C); };
    if (arc) for (int i = 1; i < 4; i++) { const double r = R * i / 4; v.arcDash(o.x, o.y, r, i == 3 ? -72 : -85, i == 3 ? 72 : 85, kWhite, 2.2, 9, 8); if (i > 1) for (int s : {-1, 1}) lab(polar(o.x, o.y, r - 22, s * (i == 3 ? 62 : 72)), range * i / 4); }
    else if (m == PLAN) { v.circle(o.x, o.y, R, kWhite, 2.6); v.arcDash(o.x, o.y, R / 2, 0, 359.9, kWhite, 2.2, 8, 7); const char* n[4] = {"N", "E", "S", "W"}; for (int i = 0; i < 4; i++) { const Pt q = polar(o.x, o.y, R - 26, i * 90), a = polar(o.x, o.y, R - 2, i * 90), b1 = polar(o.x, o.y, R - 13, i * 90 - 2.2), b2 = polar(o.x, o.y, R - 13, i * 90 + 2.2); v.text(q.x, q.y, n[i], 17, kWhite, C); v.fill({a, b1, b2}, kWhite); } lab(polar(o.x, o.y, R - 20, 225), range); lab(polar(o.x, o.y, R / 2 - 18, 225), range / 2); }
    else { v.arcDash(o.x, o.y, R / 2, 0, 359.9, kWhite, 2.2, 8, 7); lab(polar(o.x, o.y, R - 20, 225), range); lab(polar(o.x, o.y, R / 2 - 18, 225), range / 2); }
    v.push(); if (arc) v.clip(0, 0, 640, 600); if (map) { navaids(f, g, arc ? R : R * 1.02, side); drawRoute(f, g, w, arc ? R - 2 : R * 1.05, side); } v.pop();
    if (m != PLAN) {
        compass(f, o, R, hm, arc); if (tru) { const double y = o.y - R - 62; v.fillRect(o.x - 30, y, 60, 21, kBack); v.rect(o.x - 30, y, 60, 21, kCyan, 2); v.text(o.x, y + 10.5, "TRUE", 13, kCyan, C); }
        const double tr = wrap180(p.g("att/track-mag-deg") + dv - hm); if (p.g("vel/gs-kt") > 5) { v.push(); v.move(o.x, o.y); v.rot(tr); v.poly({{0, -R}, {6, -R + 9}, {0, -R + 18}, {-6, -R + 9}}, kGreen, 2.6, true); if (!p.on("ap/hdg-managed", 1) && vd && p.g("vel/gs-kt") > 30) v.line(0, -40, 0, -R + 18, kGreen, 2.4); v.pop(); }
        if (p.has("ap/target-hdg-deg") && !p.on("ap/hdg-managed", 1) && (p.on("ap/fd") || p.on("ap/ap1") || p.on("ap/ap2"))) { const double d = wrap180(p.g("ap/target-hdg-deg") + dv - hm); if (!arc || std::fabs(d) < 49) { v.push(); v.move(o.x, o.y); v.rot(d); v.poly({{0, -R}, {-10, -R - 17}, {10, -R - 17}}, kCyan, 2.8, true); v.pop(); } else v.text(d > 0 ? 632 : 8, 236, fmt("%03.0f", wrap360(p.g("ap/target-hdg-deg"))), 15, kCyan, d > 0 ? RT : L); }
        if (ls && m != VOR && (vd ? lsOn(f, side) : true)) { const double d = wrap180(p.g("nav/ils/course-deg") + dv - hm); if (!arc || std::fabs(d) < 49) { v.push(); v.move(o.x, o.y); v.rot(d); v.line(0, -R, 0, -R - 22, kMag, 3); v.line(-8, -R - 10, 8, -R - 10, kMag, 3); v.pop(); } }
        v.line(o.x, o.y - R - 14, o.x, o.y - R + 18, kYellow, 5.5);
        if (m == LS || m == VOR) {
            double crs = p.g("nav/ils/course-deg"), dev = p.g("nav/ils/loc-dev"); bool ok = p.on("nav/ils/loc-valid"), have = ls, from = false; const Col k = m == LS ? kMag : kCyan;
            if (m == VOR) { crs = p.g("nav/vor1/crs"); have = ok = false; const std::string id = tunedVor(p, 0); const char* cat = p.bus.has("nav/vor/count") ? "vor" : "aid"; const int n = std::min(60, (int)p.gs(std::string("nav/") + cat + "/count")); for (int i = 0; i < n && !ok; i++) { const std::string b = std::string("nav/") + cat + "/" + std::to_string(i) + "/"; if (!id.empty() && p.s(b + "ident") == id) { const Pt q = nm(Geo{pla, plo, 0, 1, {}}, p.gs(b + "lat"), p.gs(b + "lon")); double x = wrap180(std::atan2(q.x, -q.y) / kD2R - wrap180(ht - p.g("att/hdg-mag-deg")) - crs); from = std::fabs(x) > 90; if (from) x = wrap180(180 - x); dev = clampd(x / 10, -1.1, 1.1); have = ok = true; } } }
            if (have) { v.push(); v.move(o.x, o.y); v.rot(wrap180(crs + dv - hm)); v.line(0, -R + 12, 0, -98, k, 4); v.line(-14, -R + 50, 14, -R + 50, k, 4); v.line(0, 98, 0, R - 12, k, 4); for (int q : {-2, -1, 1, 2}) v.circle(q * 46, 0, 5, kWhite, 2.4); if (ok) { v.line(dev * 92, -90, dev * 92, 90, k, 4); if (m == VOR) { const double s = from ? 1 : -1; v.poly({{dev * 92 - 11, s * 66 - s * 14}, {dev * 92, s * 66}, {dev * 92 + 11, s * 66 - s * 14}}, k, 3.4); } } v.pop(); }
            if (m == LS) { for (int q : {-2, -1, 1, 2}) v.circle(616, o.y + q * 52, 5, kWhite, 2.4); v.line(606, o.y, 626, o.y, kYellow, 4); if (p.on("nav/ils/gs-valid")) { const double y = o.y - clampd(p.g("nav/ils/gs-dev"), -1, 1) * 104; v.poly({{616, y - 13}, {624, y}, {616, y + 13}, {608, y}}, kMag, 3, true); } else if (ls) v.text(616, o.y - 128, "G/S", 14, kRed, C); }
        }
        receivers(f, g, o, R, m, side); aircraft(v, o.x, o.y); traffic(f, o, R / range, ht, R, range, arc);
    } else { const Pt q = scr(g, pla, plo); if (std::hypot(q.x - o.x, q.y - o.y) < R * 1.1) { v.push(); v.move(q.x, q.y); v.rot(ht); aircraft(v, 0, 0); v.pop(); } }
    topData(f, m, range, side);
    // one message line at the bottom
    { std::string s; Col k = kWhite; const int sh = p.on("controls/wxr-pws-off") ? 0 : (int)p.g("warn/ws-ahead"); if (p.on("controls/ovhd/tcas-off") || p.g("controls/tcas-mode", 3) < .5) s = "TCAS OFF", k = kAmber; else if (p.g("controls/tcas-mode", 3) < 1.5 || onGround(p) || p.g("pos/ra-ft", 9999) < 1000) s = "TA ONLY"; if (m != PLAN && range > 40.5 && p.on("tcas/ta")) s = "REDUCE RANGE", k = kAmber; if (!p.on("nav/gps-primary", 1)) s = "GPS PRIMARY LOST", k = kAmber; if (sh) s = "W/S AHEAD", k = sh > 1 ? kRed : kAmber;
      if (!s.empty()) { const double wd = v.textWidth(s, 14.5) + 26; v.fillRect(318 - wd / 2, 611, wd, 25, kBack); v.rect(318 - wd / 2, 611, wd, 25, kGrey, 2); v.text(318, 623.5, s, 14.5, k, C); } }
    // picture data in the lower right part (the receivers of the right side are below)
    if (m != PLAN) { const double x = 632, y = arc ? 470 : 492; const bool n2 = std::lround(p.g(side ? "controls/efis-r-brg2" : "controls/efis-l-brg2")) != 0; const double yy = n2 ? y : y + 60;
        if (vd && p.on("controls/wxr-pws-off") && p.g("pos/ra-ft") < 2300) v.text(x, yy - 40, "PRED W/S OFF", 13, kAmber, RT);
        if (wx) { const double bw = std::fabs(p.g("controls/wxr-gain")) > .03 ? 84 : 56; v.fillRect(x - bw + 6, yy - 32, bw, 84, kBack); static const char* W[3] = {"WX", "WX+T", "MAP"}; v.text(x, yy - 20, W[(int)clampd(std::round(p.g("controls/wxr-mode", 1)), 0, 2)], 13, kCyan, RT); const double gn = p.g("controls/wxr-gain"); if (std::fabs(gn) > .03) v.text(x, yy, "MAN GAIN", 13, kWhite, RT); v.text(x, yy + 20, "TILT", 12.5, kWhite, RT); v.text(x, yy + 40, p.on("controls/surv-wxr-auto") ? fmt("%+.1f\u00b0", p.g("controls/wxr-tilt") * 15) : "AUTO", 14, kCyan, RT); }
        else if (vd && p.on(side ? "controls/efis-r-wx" : "controls/efis-l-wx") && !wxOn) v.text(x, yy + 40, "WXR OFF", 13, kAmber, RT);
        else if (terr) { v.fillRect(x - 48, yy - 11, 54, 62, kBack); v.text(x, yy, "TERR", 13, kCyan, RT); v.text(x, yy + 20, fmt("%03.0f", std::max(0.0, f.st.terrLat / 100)), 14, f.st.terrLat > p.g("pos/alt-msl-ft") + 2000 ? kRed : f.st.terrLat > p.g("pos/alt-msl-ft") - 500 ? kYellow : kGreen, RT); v.text(x, yy + 40, fmt("%03.0f", std::max(0.0, f.st.terrLon / 100)), 14, kGreen, RT); } else if (vd && terrOff && !wx) v.text(x, yy + 40, "TERR OFF", 13, kAmber, RT); }
    if (p.g(side ? "nd/chrono-r-st" : "nd/chrono-l-st") > .5) { const double c = p.g(side ? "nd/chrono-r" : "nd/chrono-l"), y = 536; v.fillRect(4, y - 12, 84, 24, kBack); v.text(8, y, c >= 3600 ? fmt("%02dH%02d'", (int)(c / 3600), (int)(c / 60) % 60) : fmt("%02d'%02d\"", (int)(c / 60), (int)c % 60), 17, kWhite); }
}
} // namespace av::a330
