// Screens of the 787: five wide units (the inboard ones and the lower one show two halves side by side), two head-up displays, three tuning panels, two flight bags, windows of the mode control panel, standby instrument.
#include "Suite.h"
#include "../a350/A350.h"
namespace av::a350 { int oisPage(Frame& f, int side); }
namespace av::boeing {
namespace {
const char* const kHalf[6] = {"b/mfd/1", "b/mfd/2", "b/mfd/3", "b/mfd/4", "b/mfd/5", "b/mfd/6"};      // left inboard outer and inner, lower left and right, right inboard inner and outer
const char* const kDu[3] = {"DU_IL", "DU_LO", "DU_IR"};
// a part of a screen with a picture of its own: drawn again at its own rate, copied into every frame
struct Pane {
    CGContextRef c = nullptr; int w = 0, h = 0; double last = -1e9; uint64_t sig = ~0ull; std::vector<ClickSpot> spots; Pane() = default; Pane(const Pane&) = delete; ~Pane() { if (c) CGContextRelease(c); }
    void draw(CGContextRef ctx, int x, int y, int W, int H, double t, double period, uint64_t key, const std::function<void(CGContextRef)>& fn) {
        constexpr uint32_t info = (uint32_t)kCGImageAlphaPremultipliedFirst | (uint32_t)kCGBitmapByteOrder32Little; if (!c || W != w || H != h) { if (c) CGContextRelease(c); CGColorSpaceRef cs = CGColorSpaceCreateWithName(kCGColorSpaceSRGB); c = CGBitmapContextCreate(nullptr, (size_t)W, (size_t)H, 8, 0, cs, info); CGColorSpaceRelease(cs); w = W; h = H; sig = ~key; }
        if (key != sig || t < last || t - last >= period - .004) { CGContextSetRGBFillColor(c, 0, 0, 0, 1); CGContextFillRect(c, CGRectMake(0, 0, W, H)); fn(c); CGContextFlush(c); last = t; sig = key; }
        char* dst = (char*)CGBitmapContextGetData(ctx); if (dst && CGBitmapContextGetBitsPerPixel(ctx) == 32 && ((uint32_t)CGBitmapContextGetBitmapInfo(ctx) & (kCGBitmapByteOrderMask | kCGBitmapAlphaInfoMask)) == info) { CGContextFlush(ctx); const char* src = (const char*)CGBitmapContextGetData(c); const size_t db = CGBitmapContextGetBytesPerRow(ctx), sb = CGBitmapContextGetBytesPerRow(c); for (int r = 0; r < H; r++) memcpy(dst + (size_t)(y + r) * db + (size_t)x * 4, src + (size_t)r * sb, (size_t)W * 4); }
        else { CGImageRef im = CGBitmapContextCreateImage(c); CGContextDrawImage(ctx, CGRectMake(x, (CGFloat)CGBitmapContextGetHeight(ctx) - y - H, W, H), im); CGImageRelease(im); }
    }
};
bool sysPage(int p) { return p >= P_STAT && p <= P_FCTL; }
}
class Suite787 final : public SuiteBase {
public:
    Suite787(PropertyBus& b, const std::string& dir) : SuiteBase(b, newFmc(dir), 0) { st_.type = 787; }
    std::vector<DisplayScreenInfo> screenInfo() const override { return info(); }
    void setGroundChart(std::function<std::shared_ptr<const GroundChart>(const std::string&)> c, std::function<std::vector<CGPoint>()> r) override { bag_.chart = c; bag_.taxiRoute = r; SuiteBase::setGroundChart(std::move(c), std::move(r)); }
    void setTerrain(TerrainFn fn) override { bag_.terrain = fn; SuiteBase::setTerrain(std::move(fn)); }
    void step(PropertyBus& bus, double dt, const std::function<std::string(const std::string&)>& app) override { ui_.step(bus, touch, dt, app); stepFmc(fmc_, bus, dt, app); panels(bus, dt); }

    int page(const PropertyBus& b, int h) const { return (int)std::lround(b.get(kHalf[h])); }
    bool full(const PropertyBus& b, int du) const { return page(b, du * 2) == P_NAV && page(b, du * 2 + 1) == P_NAV; }      // two map halves are one wide map
    bool power(const PropertyBus& b, const std::string& id) const { auto on = [&](const char* n, double d) { return (b.has(n) ? b.get(n) : d) > .5; }; const bool a1 = on("sys/elec/ac-1", 1), a2 = on("sys/elec/ac-2", 1), sb = on("sys/elec/emer", 0) || on("sys/elec/emer-gen", 0); if (id == "DU_OL" || id == "DU_IL" || id == "TCP_1") return a1 || a2 || sb; if (id == "DU_LO" || id == "TCP_3" || id == "HUD_L" || id == "EFB_1") return a1 || a2; return a2; }
    static double hz(int p) { return p == P_NAV ? 20 : p == P_EICAS ? 15 : p == P_FCTL ? 12 : p == P_CHKL ? 12 : p == P_CDU ? 8 : p == P_INFO ? 10 : p ? 5 : 2; }
    double rate(const PropertyBus& b, const std::string& id, double base) const override { for (int d = 0; d < 3; d++) if (id == kDu[d]) return std::max(hz(page(b, d * 2)), hz(page(b, d * 2 + 1))); return base; }
    void draw(const std::string& id, CGContextRef ctx, int w, int h, double t) override {
        if (noCockpit(id, ctx, w, h, t)) return;
        Canvas v(ctx); Frame f{v, p_, st_, t}; Layer& L = layers_[id]; const PropertyBus& b = p_.bus; auto flat = [&](Col k, uint64_t key) { SuiteBase::flat(L, ctx, w, h, k, key); }; const bool dc = p_.on("sys/elec/dc", 1), batt = p_.g("sys/elec/bat-v", 28) > 18;
        if (id == "DU_OL" || id == "DU_OR") { const int side = id == "DU_OR"; if (!power(b, id)) { flat(kOff, 2); return; } const double br = p_.g(side ? "controls/pfd-brightness-r" : "controls/pfd-brightness-l", .85); const uint64_t key = (uint64_t)std::lround(br * 200) + 7; flat(kBack, 1); const int x0 = side ? 0 : 640; constexpr double k = 1200.0 / 1024;
            v.begin(w, h, 1920, 1200); v.move(x0, 0); v.push(); v.scale(k, k); v.move(34, 0); pfd(f, side); corners787(f, side); v.pop(); v.push(); v.move(side ? 1280 : 0, 0); v.line(0, 14, 0, 1186, kGrey.dim(.5), 3); v.pop(); dim(v, 1280, 1200, br); v.end();
            pane_[id + "m"].draw(ctx, x0 + 284, 796, 616, 398, t, 1 / 15., key, [&](CGContextRef c) { Canvas q(c); Frame g{q, p_, st_, t}; q.begin(616, 398, 616, 398); q.move(-284, -796); q.scale(k, k); q.move(34, 0); miniMap(g, side, 470, 742, 236, 246, 1018); dim(q, 1200, 1200, br); q.end(); });
            pane_[id + "a"].draw(ctx, side ? 1284 : 0, 0, 636, 1200, t, .25, key, [&](CGContextRef c) { Canvas q(c); Frame g{q, p_, st_, t}; q.begin(636, 1200, 640, 1200); aux787(g, side); dim(q, 640, 1200, br); q.end(); }); return; }
        for (int d = 0; d < 3; d++) if (id == kDu[d]) {
            if (!power(b, id)) { flat(kOff, 2); touch.put(id, {}); return; } const double br = p_.g(d == 0 ? "controls/nd-brightness-l" : d == 1 ? "controls/sd-brightness" : "controls/nd-brightness-r", .85); const bool second = p_.on("b/eicas/second"); const int at = p_.g("b/ccd/show-s") > 0 ? (int)std::lround(p_.g("b/ccd/at", -1)) : -1; bool fresh = false;
            const bool wide = full(b, d); if (wide) for (int i = 0; i < 2; i++) pane_[id + std::to_string(i)].spots.clear();
            for (int i = 0; i < (wide ? 1 : 2); i++) { const int n = d * 2 + i, q = page(b, n), side = d == 0 ? 0 : d == 2 ? 1 : wide ? 0 : i; Pane& P = pane_[id + (wide ? "w" : std::to_string(i))]; const uint64_t key = (uint64_t)q * 4096 + (uint64_t)std::lround(br * 200) * 8 + (uint64_t)second * 2 + (at == n);
                P.draw(ctx, i * 960, 0, wide ? 1920 : 960, 1200, t, 1 / hz(q), key, [&](CGContextRef c) { Canvas cv(c); st_.mapL = wide ? -512 : 0; st_.mapR = wide ? 1536 : 1024; Frame g{cv, p_, st_, t}; const double W = wide ? 2048 : 1024; std::vector<ClickSpot> s; cv.begin(P.w, P.h, W, 1280); cv.push(); if (wide) cv.move(512, 0); half787(g, q, n + 1, side, second, &s); cv.pop(); if (at == n) for (double x : {4.0, W - 4}) { cv.line(x, 4, x < 100 ? 48 : W - 48, 4, kMag, 5); cv.line(x, 4, x, 48, kMag, 5); } dim(cv, W, 1280, br); cv.end(); st_.mapL = 0; st_.mapR = 1024; P.spots = std::move(s); fresh = true; }); }
            if (!wide) { CGContextSetRGBFillColor(ctx, kGrey.r * .5, kGrey.g * .5, kGrey.b * .5, 1); CGContextFillRect(ctx, CGRectMake(958, 14, 3, 1172)); }
            if (fresh) { std::string sig; std::vector<Spot> r; if (!wide) for (int i = 0; i < 2; i++) for (auto& q : pane_[id + std::to_string(i)].spots) { if (q.act.empty()) continue; sig += q.act + fmt("@%.0f,%.0f;", q.x + i * 1024, q.y); r.push_back({(float)((q.x + i * 1024) / 2048), (float)(q.y / 1280), (float)((q.x + q.w + i * 1024) / 2048), (float)((q.y + q.h) / 1280), q.act}); } if (sig != spots_[id]) { spots_[id] = sig; touch.put(id, r); } } return; }
        if (id == "HUD_L" || id == "HUD_R") { const int side = id.back() == 'R'; CGContextClearRect(ctx, CGRectMake(0, 0, w, h)); if (!power(b, id) || p_.g("controls/hud-brightness", 1) < .02 || p_.on(side ? "controls/hud-stow-r" : "controls/hud-stow-l")) return; v.begin(w, h, 1280, 960); headUp(f, side); v.end(); return; }
        if (id.rfind("TCP_", 0) == 0) { const int n = id.back() - '0'; if (!power(b, id) || p_.gs("b/com/" + std::to_string(n) + "/off") > .5) { flat(kOff, 2); return; } flat(kBack, 1); std::vector<ClickSpot> s; v.begin(w, h, 640, 480); tuning787(f, n, &s); dim(v, 640, 480, p_.gs("b/tcp/" + std::to_string(n) + "/bright", .85)); v.end(); if (spots_[id].empty()) { spots_[id] = "x"; std::vector<Spot> r; for (auto& q : s) r.push_back({(float)(q.x / 640), (float)(q.y / 480), (float)((q.x + q.w) / 640), (float)((q.y + q.h) / 480), q.act}); touch.put(id, r); } return; }
        if (id == "EFB_1" || id == "EFB_2") { bag(id, ctx, w, h, t); return; }
        if (id == "ISFD") { if (!batt) { flat(kOff, 2); return; } flat(kBack, 1); v.begin(w, h, 512, 512); isfd(f); dim(v, 512, 512, .35 + .65 * p_.g("b/isfd/bright", .85)); v.end(); return; }
        flat(kLcd, 3); if (id == "MCP" && dc) { v.begin(w, h, 1536, 128); for (int i = 0; i < 4; i++) mcpWindow777(f, i); dim(v, 1536, 128, p_.g("controls/light-fcu", .8)); v.end(); }
    }
    static std::unique_ptr<DisplaySuite> make(PropertyBus& b, const std::string& d) { return std::make_unique<Suite787>(b, d); }
private:
    static const std::vector<DisplayScreenInfo>& info() {
        static const std::vector<DisplayScreenInfo> i = {{"DU_OL", 1920, 1200, 60, false}, {"DU_IL", 1920, 1200, 20, false}, {"DU_LO", 1920, 1200, 10, false}, {"DU_IR", 1920, 1200, 20, false}, {"DU_OR", 1920, 1200, 60, false}, {"HUD_L", 1600, 1200, 60, true}, {"HUD_R", 1600, 1200, 60, true}, {"ISFD", 512, 512, 30, false}, {"MCP", 1536, 128, 20, false},
            {"TCP_1", 640, 480, 5, false}, {"TCP_2", 640, 480, 5, false}, {"TCP_3", 640, 480, 5, false}, {"EFB_1", 1280, 960, 2, false}, {"EFB_2", 1280, 960, 2, false}};
        return i;
    }
    // flight bag: the pages of the tablet (charts, planning, take-off figures, logbook) with a row of keys and a summary of the flight below
    void bag(const std::string& id, CGContextRef ctx, int w, int h, double t) {
        const bool right = id == "EFB_2"; Canvas v(ctx); Layer& L = layers_[id]; if (!power(p_.bus, id) || p_.on(right ? "b/efb/off-r" : "b/efb/off-l")) { SuiteBase::flat(L, ctx, w, h, kOff, 2); touch.put(id, {}); return; } SuiteBase::flat(L, ctx, w, h, kBack, 1); std::vector<Spot> s; v.begin(w, h, 1280, 960); int pg = 1; { v.push(); v.clip(0, 0, 1280, 800); a350::Frame f{v, p_, bag_, t, &s, (double)w, (double)h}; a350::ois(f, right); pg = a350::oisPage(f, right); v.pop(); }
        static const char* const N[7] = {"FOLDER", "AIRPORT", "APPROACH", "PLANNING", "TAKEOFF", "LOGBOOK", "MENU"}; v.fillRect(0, 800, 1280, 160, rgb(0x1B2A3B)); for (int i = 0; i < 7; i++) { const double x = 14 + i * 179.5; const bool on = pg == i + 1; v.fillRound(x, 816, 170, 58, 6, on ? rgb(0x5F8DBB) : rgb(0x415570)); v.text(x + 85, 845, N[i], 16, kWhite, C, Font::SansBold); s.push_back({(float)(x / 1280), 816 / 960.f, (float)((x + 170) / 1280), 874 / 960.f, fmt("ois %c %d", right ? 'r' : 'l', i + 1)}); }
        const double u = p_.g("sim/time-utc-s"), d = p_.g("nav/dist-to-dest-nm"), gs = p_.g("vel/gs-kt"); const std::string fn = p_.s("fms/flight-number"); v.text(20, 920, (fn.empty() ? "--------" : fn) + "  " + p_.s("fms/dep") + "-" + p_.s("fms/dest"), 20, kWhite, av::L, Font::SansBold); if (d > 0) v.text(560, 920, fmt("%.0f NM", d), 20, kWhite, av::L, Font::Sans); if (gs > 80 && d > 0) { const double e = std::fmod(u / 60 + d / gs * 60, 1440); v.text(730, 920, fmt("ETA %02d:%02d", (int)(e / 60), (int)std::fmod(e, 60)), 20, kWhite, av::L, Font::Sans); } v.text(1260, 920, fmt("%02d:%02dZ", (int)(u / 3600) % 24, (int)(u / 60) % 60), 20, kWhite, RT, Font::SansBold); v.end(); touch.put(id, s);
    }
    void panels(PropertyBus& b, double dt); void tuning(PropertyBus& b); void show(PropertyBus& b, int h, int p) { const int was = page(b, h); if (was != p) before_[h] = was; b.set(kHalf[h], p); if (p == P_CHKL && b.get("ecam/cl/mode") < .5) keys_ = {"cl-menu", "tick"}; }
    std::map<std::string, Pane> pane_; std::map<std::string, std::string> spots_; a350::Persist bag_; bool wasAuto_ = false, wasRun_ = false; int before_[6] = {P_NAV, P_NAV, P_CDU, P_CDU, P_NAV, P_NAV}, own_[2][2] = {{0, 2}, {5, 3}}, area_[2] = {0, 0}; std::string sp_[3], hint_[3]; double hintT_[3] = {};
};

// ---------------------------------------------------------------- display select panels on both sides of the glareshield
void Suite787::panels(PropertyBus& b, double dt) {
    static const double kStart[6] = {P_NAV, P_EICAS, P_CDU, P_CDU, P_NAV, P_NAV}; common(b, dt, 3, nullptr); for (int i = 0; i < 6; i++) if (!b.has(kHalf[i])) b.set(kHalf[i], kStart[i]); defaults(b, {{"b/info/zoom", 2}, {"b/tcp/1/bright", .85}, {"b/tcp/2/bright", .85}, {"b/tcp/3/bright", .85}, {"controls/hud-brightness", 1}});
    if (fresh_) { for (int i = 0; i < 6; i++) b.set(kHalf[i], kStart[i]); known_.clear(); own_[0][0] = 0; own_[0][1] = 2; own_[1][0] = 5; own_[1][1] = 3; area_[0] = area_[1] = 0; for (auto& s : sp_) s.clear(); }
    for (int s = 0; s < 2; s++) {
        const std::string q = s ? "b/dsp/r/" : "b/dsp/l/"; auto other = [](int h) { return h ^ 1; };      // the two halves of a unit are 0 1, 2 3, 4 5
        for (int a = 0; a < 2; a++) if (push(b, q + (a ? "lwr" : "inbd"))) { if (area_[s] == a) own_[s][a] = other(own_[s][a]); area_[s] = a; } int& h = own_[s][area_[s]]; if (page(b, h) == P_EICAS && page(b, other(h)) != P_EICAS) h = other(h);
        const int p = page(b, h); if (push(b, q + "sys")) show(b, h, sysPage(p) ? (p == P_FCTL ? P_STAT : p + 1) : P_STAT); if (push(b, q + "cdu")) show(b, h, P_CDU); if (push(b, q + "info")) show(b, h, P_INFO); if (push(b, q + "chkl")) show(b, h, P_CHKL); if (push(b, q + "comm")) show(b, h, P_COMM);
        if (push(b, q + "nd")) { const int o = other(h); if (p != P_NAV) show(b, h, P_NAV); else if (page(b, o) == P_NAV) show(b, o, before_[o] == P_NAV || before_[o] == P_EICAS ? (o / 2 == 1 ? P_CDU : P_STAT) : before_[o]); else if (page(b, o) != P_EICAS) show(b, o, P_NAV); }
        if (push(b, q + "eng")) b.set("b/eicas/second", b.get("b/eicas/second") < .5); if (push(b, q + "eicas")) { const int to = s ? 4 : 1; for (int i = 0; i < 6; i++) if (page(b, i) == P_EICAS && i != to) { b.set(kHalf[i], page(b, to) == P_EICAS ? P_NAV : page(b, to)); b.set(kHalf[to], P_EICAS); break; } }
        // cursor pad: its three keys point to the left inboard, the lower and the right inboard unit; the same key again to the other half
        const std::string c = s ? "b/ccd/r/" : "b/ccd/l/"; static const char* const K[3] = {"loc-l", "loc-c", "loc-r"}; for (int i = 0; i < 3; i++) if (push(b, c + K[i])) { const int at = (int)std::lround(b.get("b/ccd/at")), sh = b.get("b/ccd/show-s") > 0; int n = at / 2 == i && sh ? at ^ 1 : i == 0 ? 0 : i == 2 ? 5 : s ? 3 : 2; if (page(b, n) == P_EICAS) n ^= 1; b.set("b/ccd/at", n); b.set("b/ccd/show-s", 6); }
        b.set(s ? "b/dsp/r/half" : "b/dsp/l/half", own_[s][area_[s]] + 1); b.set(s ? "b/lt/dsp-r-inbd" : "b/lt/dsp-l-inbd", !area_[s]); b.set(s ? "b/lt/dsp-r-lwr" : "b/lt/dsp-l-lwr", area_[s]);
    }
    // there is always one EICAS on a unit that has power
    { int at = -1; for (int i = 0; i < 6; i++) if (page(b, i) == P_EICAS) { if (at >= 0) b.set(kHalf[i], P_NAV); else at = i; } if (at < 0 || !power(b, kDu[at / 2])) { static const int order[6] = {1, 4, 2, 3, 0, 5}; for (int i : order) if (power(b, kDu[i / 2])) { if (at >= 0) b.set(kHalf[at], P_NAV); before_[i] = page(b, i); b.set(kHalf[i], P_EICAS); break; } } }
    cancelRecall(b); { bool all = true; const bool want = engineWanted(b, all); if (want && !wasAuto_) b.set("b/eicas/second", 1); if (!wasRun_ && all && !want && wasAuto_ && flight_ > 5) b.set("b/eicas/second", 0); wasAuto_ = want; wasRun_ = all; } { bool open = false; for (int i = 0; i < 6; i++) open |= page(b, i) == P_STAT; statusCue(b, open); }
    glareshield(b); lists(b, kHalf, 6, false); tuning(b); b.set("b/ccd/show-s", std::max(0.0, b.get("b/ccd/show-s") - dt)); for (double& t : hintT_) t -= dt;
}
// ---------------------------------------------------------------- tuning panels
void Suite787::tuning(PropertyBus& b) {
    static const char* const P[6] = {"VHF", "HF", "XPDR", "WXR", "NAV", "MENU"}; static const char* const S[8] = {"L1", "L2", "L3", "L4", "R1", "R2", "R3", "R4"}; auto text = [&](const std::string& n, const std::string& v) { if (b.str(n) != v) b.setStr(n, v); };
    for (int k = 0; k < 5; k++) text("b/tcp/act/" + std::to_string(k), k < 3 ? act_[k] > 100 ? fmt("%.3f", act_[k]) : "DATA" : fmt("%.0f", act_[k]));
    for (int n = 0; n < 3; n++) {
        const std::string q = "b/tcp/" + std::to_string(n + 1) + "/", com = "b/com/" + std::to_string(n + 1) + "/"; std::string& sp = sp_[n]; const bool dark = b.get(com + "off") > .5; auto key = [&](const std::string& k) { return push(b, q + "key/" + k) && !dark; }; auto say = [&](const char* s) { hint_[n] = s; hintT_[n] = 3; };
        for (int k = 0; k < 5; k++) text(q + "sby/" + std::to_string(k), k < 3 ? fmt("%.3f", sby_[n][k] > 100 ? sby_[n][k] : 118.0) : fmt("%.0f", sby_[n][k] > 0 ? sby_[n][k] : 5000)); int pg = (int)clampd(b.get(q + "page"), 0, 5); for (int i = 0; i < 6; i++) if (key(P[i])) { b.set(q + "page", i); sp.clear(); }
        for (int d = 0; d < 10; d++) if (key(std::to_string(d)) && sp.size() < 8) sp += (char)('0' + d); if (key("DOT") && sp.size() < 8) sp += '.'; if (key("CLR")) { if (hintT_[n] > 0) hintT_[n] = 0; else if (!sp.empty()) sp.pop_back(); }
        for (int i = 0; i < 8; i++) if (key(S[i])) {
            const bool R = i > 3; const int l = i % 4; const double x = atof(sp.c_str()); const bool ty = !sp.empty(); auto step = [&](const char* p, double d) { b.set(p, clampd(std::round((b.get(p) + d) * 100) / 100, -1, 1)); };
            if (pg < 2) { const int k = pg ? 3 + l : l; if (!pg && l == 3 && !R) { sby_[n][(int)clampd(b.get(com + "sel"), 0, 2)] = 121.5; continue; } if (l > (pg ? 1 : 2)) continue; if (!R) { b.set(com + "sel", k); transfer(b, n, k); } else if (!ty) b.set(com + "sel", k), say("ENTER FREQUENCY"); else { double f = x; if (!pg && sp.find('.') == std::string::npos && f > 1000) while (f >= 1000) f /= 10; if (pg ? f < 2000 || f > 29999 : f < 118 || f >= 137) { say("INVALID ENTRY"); continue; } sby_[n][k] = pg ? std::round(f) : std::round(f / .005) * .005; b.set(com + "sel", k); sp.clear(); } }
            else if (pg == 2) { if (l == 0 && !R) { const double m = b.has("controls/tcas-mode") ? b.get("controls/tcas-mode") : 3; b.set("controls/tcas-mode", (int)(std::lround(m) + 1) % 4); } else if (l == 0) { if (!ty) say("ENTER CODE"); else if (sp.size() != 4 || sp.find_first_of("89.") != std::string::npos) say("INVALID ENTRY"); else { b.set("com/squawk", x); sp.clear(); } } else if (l == 1 && !R) b.set("controls/xpdr-sys", b.get("controls/xpdr-sys") > 1.5 ? 1 : 2); else if (l == 1) b.set("count/controls/surv-ident", b.get("count/controls/surv-ident") + 1), b.set("controls/surv-ident", b.get("controls/surv-ident") < .5); else if (l == 2) { const char* t = R ? "controls/efis-r-traf" : "controls/efis-l-traf"; b.set(t, b.get(t) < .5); } }
            else if (pg == 3) { const char *T = "controls/wxr-tilt", *G = "controls/wxr-gain"; if (l == 0 && !R) b.set("controls/wxr-mode", (int)(std::lround(b.has("controls/wxr-mode") ? b.get("controls/wxr-mode") : 1) + 1) % 3); else if (l == 0) { const char* o = n == 1 ? "controls/efis-r-wx" : "controls/efis-l-wx"; b.set(o, b.get(o) < .5); } else if (l == 3) b.set(R ? G : T, 0); else step(R ? G : T, l == 1 ? .1 : -.1); }
            else if (pg == 4) { if (l < 2) { const std::string k = l ? "b/nav/r/" : "b/nav/l/"; if (R || !ty) b.set(k + "manual", 0); else if (x < 108 || x > 117.95) say("INVALID ENTRY"); else { b.set(k + "act", std::round(x * 20) / 20); b.set(k + "manual", 1); sp.clear(); } } else if (l == 2 && !R) { if (!ty) say("ENTER FREQUENCY"); else if (x < 108.1 || x > 111.95) say("INVALID ENTRY"); else { b.set("b/nav/ils-ask", x); sp.clear(); } } }
            else if (!R || l == 0) { b.set(q + "page", R ? 4 : l); sp.clear(); }
        }
        text(q + "sp", sp); text(q + "hint", hintT_[n] > 0 ? hint_[n] : "");
    }
}
void link787() { DisplaySuite::registerSuite("b787", &Suite787::make); }
namespace { [[maybe_unused]] const bool reg = DisplaySuite::registerSuite("b787", &Suite787::make); }
} // namespace av::boeing
