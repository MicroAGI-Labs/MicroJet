#include "A350.h"
#include "../FmsUi.h"
#include <algorithm>
namespace av::a350 {
bool Persist::changed(const std::string& key, const std::string& v, double t, double hold) {
    auto it = seen.find(key); if (it == seen.end()) { seen[key] = {v, t - 1000}; return false; }      // first sighting is not a change
    if (it->second.first != v) it->second = {v, t};
    return !v.empty() && t - it->second.second < hold;
}
class Suite final : public DisplaySuite {
public:
    Suite(PropertyBus& b, const std::string&) : p_(b) {}
    std::vector<std::string> screens() const override { std::vector<std::string> r; for (auto& s : info()) r.push_back(s.id); return r; }
    std::vector<DisplayScreenInfo> screenInfo() const override { return info(); }
    void draw(const std::string& screen, CGContextRef ctx, int w, int h, double t) override {
        g_engines = nEng(p_); phase(t); const std::string id = shows(p_.bus, screen); Canvas v(ctx); std::vector<Spot> sp; Frame f{v, p_, st_, t, &sp, (double)w, (double)h}; struct Put { Touch& t; const std::string& s; std::vector<Spot>& v; ~Put() { t.put(s, std::move(v)); } } put{touch, screen, sp}; Layer& L = layers_[screen + (id == screen ? "" : ">" + id)];
        auto off = [&](bool pwr) { if (pwr) return false; L.blit(ctx, w, h, 2, [&](CGContextRef c) { CGContextSetRGBFillColor(c, .004, .005, .007, 1); CGContextFillRect(c, CGRectMake(0, 0, w, h)); }); return true; };
        const bool ac = p_.on("sys/elec/ac-power", 1), dc = p_.on("sys/elec/dc-power", 1), ac1 = p_.on("sys/elec/ac-1", 1), ac2 = p_.on("sys/elec/ac-2", 1), e1 = p_.on("sys/elec/dc-e1", 1), e2 = p_.on("sys/elec/dc-e2", 1), dc2 = p_.on("sys/elec/dc-2", 1);
        // supply of each screen: Captain, warning and standby screens stay alive on emergency power
        const bool pw = screen == "EFIS_L" || screen == "RMP_1" ? e1 : screen == "ECAM" ? e1 || e2 : screen == "EFIS_R" || screen == "OIS_R" || screen == "RMP_2" || screen == "HUD_R" ? ac2 : screen == "OIS_L" || screen == "RMP_3" || screen == "HUD" ? ac1 : screen == "MFD" ? ac : screen == "EFISCP_R" ? dc2 || e2 : dc;
        const bool reset = p_.on(screen.back() == 'R' ? "cds/reset-r" : screen.back() == 'L' ? "cds/reset-l" : "cds/reset-c"); auto dim = [&](double x, double y, double w2, double h2, double b) { const double g = std::min(1.0, 0.06 + 1.18 * b); if (g < .995) v.fillRect(x, y, w2, h2, rgb(0, 1 - g)); };
        auto du = [&](void (*stat)(Canvas&), const std::function<void()>& dyn, Col bg = kBack) { L.blit(ctx, w, h, 1 + 16 * (uint64_t)g_engines, [&](CGContextRef c) { Canvas s(c); s.begin(w, h, 1280, 800); s.fillRect(0, 0, 1280, 800, bg); if (stat) stat(s); s.end(); }); v.begin(w, h, 1280, 800); dyn(); v.end(); };
        if (id == "EFIS_L") { if (off(pw && !reset)) return; du(&efisL, [&] { v.push(); v.clip(0, 0, 634, 800); pfd(f, 0); v.pop(); v.push(); v.move(644, 0); v.clip(-4, 0, 640, 800); nd(f, 0); v.pop(); }); }
        else if (id == "EFIS_R") { if (off(pw && !reset)) return; du(&efisR, [&] { v.push(); v.clip(0, 0, 636, 800); nd(f, 1); v.pop(); v.push(); v.move(648, 0); v.clip(0, 0, 632, 800); pfd(f, 1); v.pop(); }); }
        else if (id == "ECAM") { if (off(pw && !reset)) return; du(&ecamStatic, [&] { ewd(f); sd(f); v.push(); v.move(644, 0); wd(f); v.pop(); const double be = p_.g("controls/ewd-brightness", .8), bs = p_.g("controls/sd-brightness", .8); dim(0, 0, 640, 200, be); dim(0, 200, 640, 600, bs); dim(640, 0, 640, 800, be); }); }
        else if (id == "MFD") { if (off(pw && !reset)) return; du(&mfdStatic, [&] { v.push(); v.clip(0, 0, 634, 800); mfd(f, 0); v.pop(); v.push(); v.move(646, 0); v.clip(0, 0, 634, 800); mfd(f, 1); v.pop(); }); }
        else if (id == "OIS_L" || id == "OIS_R") { if (off(pw && !reset && !p_.on(id == "OIS_R" ? "ois/off-r" : "ois/off-l"))) return; du(nullptr, [&] { if (p_.on(id == "OIS_R" ? "controls/ois-ots-r" : "controls/ois-ots-l", 1)) { const double lp = p_.g(id == "OIS_R" ? "ois/laptop-r" : "ois/laptop-l", 1); if (lp >= 1) ois(f, id == "OIS_R"); else if (lp > 0) { v.text(640, 380, "FLIGHT BAG STARTING", 22, kWhite, C); v.rect(440, 420, 400, 14, kGrey, 2); v.fillRect(442, 422, 396 * lp, 10, kGreen); } else v.text(640, 400, "NO SIGNAL FROM THE LAPTOP", 20, kGrey, C); } else oisAvionics(f, id == "OIS_R"); }); }
        else if (id == "ISIS" || id == "ISND") { if (off(dc)) return; v.begin(w, h, 480, 480); id == "ISIS" ? isis(f) : isnd(f); v.end(); }
        else if (id == "FCU_SPDHDG" || id == "FCU_ALTVS") { if (off(dc)) return; v.begin(w, h, 512, 160); id == "FCU_SPDHDG" ? fcuSpdHdg(f) : fcuAltVs(f); dim(0, 0, 512, 160, p_.g("controls/light-fcu", .8)); v.end(); }
        else if (id == "EFISCP_L" || id == "EFISCP_R") { if (off(pw)) return; v.begin(w, h, 256, 128); efisWindow(f, id == "EFISCP_R"); dim(0, 0, 256, 128, p_.g("controls/light-fcu", .8)); v.end(); }
        else if (id == "RMP_1" || id == "RMP_2" || id == "RMP_3") { if (off(pw && !p_.on(id == "RMP_1" ? "com/rmp1/reset" : "com/rmp2/reset"))) return; v.begin(w, h, 640, 320); rmp(f, id.back() - '0'); v.end(); }
        else if (id == "HUD_V") { CGContextClearRect(ctx, CGRectMake(0, 0, w, h)); v.begin(w, h, 1280, 960); hud(f, 2); v.end(); }      // the view without a cockpit: always there
        else if (id == "HUD" || id == "HUD_R") { CGContextClearRect(ctx, CGRectMake(0, 0, w, h)); if (!pw || p_.g("controls/hud-brightness", 1) < .02 || p_.on(id == "HUD_R" ? "controls/hud-stow-r" : "controls/hud-stow-l")) return; v.begin(w, h, 1280, 960); hud(f, id == "HUD_R"); v.end(); }
    }
    static std::unique_ptr<DisplaySuite> make(PropertyBus& b, const std::string& d) { return std::make_unique<Suite>(b, d); }
    void setTerrain(TerrainFn fn) override { st_.terrain = std::move(fn); }
    void setRadar(TerrainFn fn) override { st_.radar = std::move(fn); }
    void setGroundChart(std::function<std::shared_ptr<const GroundChart>(const std::string&)> c, std::function<std::vector<CGPoint>()> r) override { st_.chart = std::move(c); st_.taxiRoute = std::move(r); }
    void setCamera(std::function<bool(CGContextRef, CGRect, int)> c) override { st_.camera = std::move(c); }
    double rate(const PropertyBus& b, const std::string& screen, double base) const override { const std::string s = shows(b, screen); if (s != screen) for (auto& i : info()) if (i.id == s) base = i.maxFps; return (s == "MFD" || s[0] == 'O') && (b.get("ui/touch-t") > 0 || touch.typing()) ? std::max(base, 12.0) : base; }      // quick answers to the fingers
    void step(PropertyBus& b, double dt, const std::function<std::string(const std::string&)>& app) override { ui_.step(b, touch, dt, app); }
private:
    // DISPLAY CYCLE exchanges the outer screen with the flight displays of the same side (a failed screen can be worked around); OIS ON CENTER puts the flight bag on the lower centre screen
    static std::string shows(const PropertyBus& b, const std::string& s) { auto on = [&](const char* n) { return b.has(n) && b.get(n) > .5; }; if (s == "EFIS_L" || s == "OIS_L") return on("cds/cycle-l") ? (s == "EFIS_L" ? "OIS_L" : "EFIS_L") : s; if (s == "EFIS_R" || s == "OIS_R") return on("cds/cycle-r") ? (s == "EFIS_R" ? "OIS_R" : "EFIS_R") : s; if (s == "MFD") return on("controls/ois-on-center-l") ? "OIS_L" : on("controls/ois-on-center-r") ? "OIS_R" : s; return s; }
    static const std::vector<DisplayScreenInfo>& info() {
        static const std::vector<DisplayScreenInfo> i = {{"EFIS_L", 2048, 1280, 60, false}, {"EFIS_R", 2048, 1280, 60, false}, {"ECAM", 2048, 1280, 20, false}, {"MFD", 2048, 1280, 4, false}, {"OIS_L", 2048, 1280, 2, false}, {"OIS_R", 2048, 1280, 4, false},
            {"ISIS", 768, 768, 30, false}, {"ISND", 768, 768, 20, false}, {"FCU_SPDHDG", 1024, 320, 20, false}, {"FCU_ALTVS", 1024, 320, 20, false}, {"EFISCP_L", 512, 256, 10, false}, {"EFISCP_R", 512, 256, 10, false}, {"RMP_1", 768, 384, 4, false}, {"RMP_2", 768, 384, 4, false}, {"RMP_3", 768, 384, 4, false}, {"HUD", 1600, 1200, 60, true}, {"HUD_R", 1600, 1200, 60, true}};
        return i;
    }
    static void efisL(Canvas& s) { pfdStatic(s); bar(s, 634); }
    static void efisR(Canvas& s) { s.push(); s.move(648, 0); pfdStatic(s); s.pop(); bar(s, 636); }
    static void mfdStatic(Canvas& s) { bar(s, 634); }
    static void bar(Canvas& s, double x) { s.fillRect(x, 0, 11, 800, rgb(0x6F7788)); s.fillRect(x, 0, 2, 800, rgb(0xA9B1C2)); s.fillRect(x + 9, 0, 2, 800, rgb(0x434A57)); }
    // flight phase, elapsed time
    void phase(double t) {
        if (t == st_.lastT) return; double dt = st_.lastT < 0 ? 0 : clampd(t - st_.lastT, 0, 1); if (t < st_.lastT - .2) st_.phase = 0;/*back in time, or a replay: found anew*/ st_.lastT = t; bool g = p_.on("gear/left/wow") || p_.on("gear/right/wow"), e = anyEng(p_, "running"); double ias = p_.g("vel/ias-kt"), ra = p_.g("pos/ra-ft"), tl = std::max(p_.g("controls/tla-1"), p_.g("controls/tla-2")); int& ph = st_.phase;
        if (ph == 0) ph = !g ? (ra < 1500 && p_.g("vel/vs-fpm") > 300 ? LIFTOFF : ra < 2000 ? FINAL : CLIMB_CRUISE) : e ? ENG_START : ELEC_PWR; if (!g) st_.elapsed += dt; if (p_.has("sim/flight-time-s")) st_.elapsed = p_.g("sim/flight-time-s");
        switch (ph) { case ELEC_PWR: if (e) ph = ENG_START; if (!g) ph = LIFTOFF; break; case ENG_START: if (!e) ph = ELEC_PWR; if (tl > .8 && g) ph = TAKEOFF; if (!g) ph = LIFTOFF; break; case TAKEOFF: if (!g) ph = LIFTOFF; else if (tl < .5 && ias < 80) ph = ENG_START; break; case LIFTOFF: if (ra > 1500) ph = CLIMB_CRUISE; if (g) ph = ROLLOUT; break; case CLIMB_CRUISE: if (ra < 1500 && !g) ph = p_.g("vel/vs-fpm") > 500 ? LIFTOFF : FINAL; if (g) ph = ROLLOUT; break; case FINAL: if (g) ph = ROLLOUT; if (ra > 2200) ph = CLIMB_CRUISE; if (tl > .95 && p_.g("vel/vs-fpm") > 500) ph = LIFTOFF; break; default: if (!e) ph = ELEC_PWR; if (ias < 60) ph = ENG_START; if (!g) ph = LIFTOFF; }
    }
    FmsUi ui_; Props p_; Persist st_; std::map<std::string, Layer> layers_;
};
namespace { [[maybe_unused]] const bool reg = DisplaySuite::registerSuite("a350", &Suite::make); }
void linkSuite() { DisplaySuite::registerSuite("a350", &Suite::make); }
} // namespace av::a350

namespace { std::map<std::string, DisplaySuite::Factory>& registry() { static std::map<std::string, DisplaySuite::Factory> r; return r; } }
bool DisplaySuite::registerSuite(const std::string& n, Factory f) { registry()[n] = f; return true; }
namespace av::a330 { void linkSuite(); }
namespace av::a380 { void linkSuite(); }
namespace av::boeing { void linkSuite(); }
std::unique_ptr<DisplaySuite> DisplaySuite::create(const std::string& s, PropertyBus& b, const std::string& d) { av::a350::linkSuite();
#ifndef SKY_NO_FAMILY_SUITES
    av::a330::linkSuite(); av::a380::linkSuite(); av::boeing::linkSuite();
#endif
    auto it = registry().find(s); return it == registry().end() ? nullptr : it->second(b, d); }
