#include "A380.h"
#include "../FmsUi.h"
#include <fstream>
#include <sstream>
// Display suite of the A380: eight identical upright display units.  The pictures are those of the A350 suite (its design comes from the A380), arranged for 3:4 screens; engine/warning display, system display and
// the additional MFD pages are in Ewd380.mm and Mfd380.mm.  Warnings, checklists and flight guidance are those of the common code, nothing is decided here.
namespace av::a380 {
class Suite final : public DisplaySuite {
public:
    Suite(PropertyBus& b, const std::string& dir) : p_(b) { cameras(dir); }
    std::vector<std::string> screens() const override { std::vector<std::string> r; for (auto& s : info()) r.push_back(s.id); return r; }
    std::vector<DisplayScreenInfo> screenInfo() const override { return info(); }
    void draw(const std::string& screen, CGContextRef ctx, int w, int h, double t) override {
        g_engines = nEng(p_); phase(t); const std::string id = shows(p_.bus, screen); const bool right = screen.back() == 'R'; Canvas v(ctx); std::vector<Spot> sp; Frame f{v, p_, st_, t, &sp, (double)w, (double)h}; struct Put { Touch& t; const std::string& s; std::vector<Spot>& v; ~Put() { t.put(s, std::move(v)); } } put{touch, screen, sp}; Layer& L = layers_[screen + (id == screen ? "" : ">" + id)];
        auto off = [&](bool pwr) { if (pwr) return false; L.blit(ctx, w, h, 2, [&](CGContextRef c) { CGContextSetRGBFillColor(c, .004, .005, .007, 1); CGContextFillRect(c, CGRectMake(0, 0, w, h)); }); return true; };
        const bool dc = p_.on("sys/elec/dc-power", 1), ac1 = p_.on("sys/elec/ac-1", 1), ac2 = p_.on("sys/elec/ac-2", 1), e1 = p_.on("sys/elec/dc-e1", 1), e2 = p_.on("sys/elec/dc-e2", 1), dc2 = p_.on("sys/elec/dc-2", 1);
        // supply: the Captain's side, the centre screens and the standby screens stay alive on emergency power
        const bool pw = screen == "PFD_L" || screen == "ND_L" || screen == "MFD_L" || screen == "RMP_1" ? e1 : screen == "EWD" || screen == "SD" ? e1 || e2 : screen == "PFD_R" || screen == "ND_R" || screen == "MFD_R" || screen == "OIS_R" || screen == "RMP_2" ? ac2 : screen == "OIS_L" || screen == "RMP_3" ? ac1 : screen == "EFISCP_R" ? dc2 || e2 : dc;
        const bool reset = p_.on(right ? "cds/reset-r" : screen.back() == 'L' ? "cds/reset-l" : "cds/reset-c");
        auto bright = [&](const char* prop, double lw, double lh) { const double g = std::min(1.0, .06 + 1.18 * p_.g(prop, .8)); if (g < .995) v.fillRect(0, 0, lw, lh, rgb(0, 1 - g)); };
        auto du = [&](void (*stat)(Canvas&), const char* knob, const std::function<void()>& dyn) { L.blit(ctx, w, h, 1, [&](CGContextRef c) { Canvas s(c); s.begin(w, h, LW, LH); s.fillRect(0, 0, LW, LH, kBack); if (stat) stat(s); s.end(); }); v.begin(w, h, LW, LH); dyn(); bright(knob, LW, LH); v.end(); };
        if (screen == "PFD_L" || screen == "PFD_R" || screen == "ND_L" || screen == "ND_R" || screen == "MFD_L" || screen == "MFD_R") {
            if (off(pw && !reset)) return; const bool pf = id[0] == 'P'; const char* k = screen[0] == 'M' ? (right ? "controls/mfd-r-brightness" : "controls/mfd-l-brightness") : screen[0] == 'P' ? (right ? "controls/pfd-r-brightness" : "controls/pfd-l-brightness") : (right ? "controls/nd-r-brightness" : "controls/nd-l-brightness");
            if (id[0] == 'M') { du(nullptr, k, [&] { mfdUnit(f, right); }); return; } const Source so = source(p_, right); Hold h(p_.bus); const double az = p_.g("controls/surv-vd-azim"); h.set("controls/surv-vd-azim", 0); h.set("sys/adirs", so.att); h.set("sys/adirs-hdg", so.hdg); h.set("sys/adirs-nav", p_.on("sys/adirs-nav", 1) && so.hdg); h.set("sys/adr-data", so.air); h.set(right ? "sys/spd-backup-r" : "sys/spd-backup-l", p_.g("sys/spd-backup"));     // each side has its own air data and inertial unit
            if (pf) du(&pfdFrame, k, [&] { if (p_.on(right ? "controls/efis-r-taxi" : "controls/efis-l-taxi") && p_.g("vel/gs-kt") <= 60) { v.fillRect(0, 90, LW, LH - 90, kBack); taxiView(f, right, cam_); v.push(); v.clip(0, 0, LW, 88); pfd(f, right); v.pop(); return; } band(v, 0, 88, 4, [&] { pfd(f, right); }); band(v, 88, 596, 28, [&] { pfd(f, right); }); band(v, 597, 800, LH - 800, [&] { pfd(f, right); }); });
            else du(nullptr, k, [&] { const int m = (int)p_.g(right ? "controls/efis-r-mode" : "controls/efis-l-mode", 3); if (m < 2 || m > 3) { v.move(0, 26); nd(f, right); bearings(f, right); return; } band(v, 0, 584, 14, [&] { nd(f, right); bearings(f, right); if (const int tr = (int)std::lround(p_.g("controls/tcas-range")); tr > 0 && tr < 4) v.textHalo(12, 372, tr == 1 ? "TCAS ABV" : tr == 2 ? "TCAS BLW" : "TCAS THRT", 13.5, kWhite); }); band(v, 584, 800, 44, [&] {
                if (std::fabs(az) > 2) { const double c = wrap360(p_.g("att/track-true-deg") - p_.g("env/magvar-deg") + az); h.set("controls/surv-vd-azim", 1); h.set("ap/target-hdg-deg", c); nd(f, right); v.fillRect(4, 588, 112, 20, kBack); v.text(8, 598, fmt("AZIM %03.0f°", c), 13, kCyan); } else nd(f, right); }); });     // arc and rose NAV have the vertical display below
        }
        else if (screen == "EWD") { if (off(pw && !reset)) return; du(&ewdStatic, "controls/ewd-brightness", [&] { ewdEngines(f); ewdWarnings(f); }); }
        else if (screen == "SD") { if (off(pw && !reset)) return; du(&sdStatic, "controls/sd-brightness", [&] { sdUnit(f); }); }
        else if (screen == "OIS_L" || screen == "OIS_R") {     // onboard information terminals: FLT OPS shows the flight bag, NSS AVNCS the avionics side
            if (off(pw && !reset && !p_.on(right ? "ois/off-r" : "ois/off-l"))) return; L.blit(ctx, w, h, 1, [&](CGContextRef c) { Canvas s(c); s.begin(w, h, 1280, 800); s.fillRect(0, 0, 1280, 800, kBack); s.end(); }); v.begin(w, h, 1280, 800);
            if (p_.on(right ? "controls/ois-ots-r" : "controls/ois-ots-l", 1)) { const double lp = p_.g(right ? "ois/laptop-r" : "ois/laptop-l", 1); if (lp >= 1) ois(f, right); else if (lp > 0) { v.text(640, 380, "FLIGHT BAG STARTING", 22, kWhite, C); v.rect(440, 420, 400, 14, kGrey, 2); v.fillRect(442, 422, 396 * lp, 10, kGreen); } else v.text(640, 400, "NO SIGNAL FROM THE LAPTOP", 20, kGrey, C); } else { oisAvionics(f, right); oitStatus(f); }
            bright(right ? "controls/ois-r-brightness" : "controls/ois-l-brightness", 1280, 800); v.end();
        }
        else if (screen == "SFD" || screen == "SND") { if (off(dc)) return; v.begin(w, h, 480, 480); screen == "SFD" ? isis(f) : isnd(f); v.end(); }
        else if (screen == "FCU_SPDHDG" || screen == "FCU_ALTVS") { if (off(dc)) return; v.begin(w, h, 512, 160); screen == "FCU_SPDHDG" ? fcuSpdHdg(f) : fcuAltVs(f); bright("controls/light-fcu", 512, 160); v.end(); }
        else if (screen == "EFISCP_L" || screen == "EFISCP_R") { if (off(pw)) return; v.begin(w, h, 256, 128); efisWindow(f, right); bright("controls/light-fcu", 256, 128); v.end(); }
        else if (screen.rfind("RMP_", 0) == 0) { if (off(pw && !p_.on(screen == "RMP_2" ? "com/rmp2/reset" : "com/rmp1/reset") && !p_.on(screen == "RMP_2" ? "controls/rmp2-off" : "controls/rmp1-off"))) return; v.begin(w, h, 640, 320); rmp(f, screen == "RMP_2" ? 2 : 1); v.end(); }     // RMP 3 repeats RMP 1: the simulation has two radio management panels
        else if (screen == "CLOCK") { if (off(dc)) return; v.begin(w, h, 192, 376); clockFace(f); v.end(); }
        else if (screen == "RUDTRIM") { if (off(ac1 || e1)) return; v.begin(w, h, 256, 128); rudderTrim(f); v.end(); }
        else if (screen == "BATV") { if (off(p_.g("controls/bat-sel") > .5)) return; v.begin(w, h, 384, 128); batteryVolts(f); v.end(); }
    }
    void step(PropertyBus& b, double dt, const App& app) override { if (!type_.empty() && b.str("cfg/type") != type_) b.setStr("cfg/type", type_); ui_.step(b, touch, dt, app); kccu_.step(b, app); clock_.step(b); }
    static std::unique_ptr<DisplaySuite> make(PropertyBus& b, const std::string& d) { return std::make_unique<Suite>(b, d); }
    void setTerrain(TerrainFn fn) override { st_.terrain = std::move(fn); }
    void setRadar(TerrainFn fn) override { st_.radar = std::move(fn); }
    void setGroundChart(std::function<std::shared_ptr<const GroundChart>(const std::string&)> c, std::function<std::vector<CGPoint>()> r) override { st_.chart = std::move(c); st_.taxiRoute = std::move(r); }
    void setCamera(std::function<bool(CGContextRef, CGRect, int)> c) override { st_.camera = std::move(c); }
    double rate(const PropertyBus& b, const std::string& screen, double base) const override { const std::string s = shows(b, screen); if (s != screen) for (auto& i : info()) if (i.id == s) base = i.maxFps; return (s[0] == 'M' || s[0] == 'O') && (b.get("ui/touch-t") > 0 || touch.typing()) ? std::max(base, 12.0) : base; }
private:
    static void band(Canvas& v, double y0, double y1, double d, const std::function<void()>& fn) { v.push(); v.clip(0, y0 + d, LW, y1 - y0); v.move(0, d); fn(); v.pop(); }     // part y0..y1 of a 640 x 800 picture, moved down by d
    static void pfdFrame(Canvas& s) { for (double x : {128., 258., 391., 507.}) s.line(x, 6, x, 88, kWhite, 2.4); const double d = LH - 800; s.line(0, 596 + d, 632, 596 + d, kGrey, 2.6); s.line(254, 596 + d, 254, LH - 6, kGrey, 2.6); }
    // PFD/ND key: the two screens in front of a pilot exchange their pictures; RECONFIG: the inner one and the MFD of that side do
    static std::string shows(const PropertyBus& b, const std::string& s) {
        const bool r = s.back() == 'R'; if (s != "PFD_L" && s != "ND_L" && s != "PFD_R" && s != "ND_R" && s != "MFD_L" && s != "MFD_R") return s; const bool cy = b.get(r ? "cds/cycle-r" : "cds/cycle-l") > .5, rc = b.get(r ? "cds/reconf-r" : "cds/reconf-l") > .5; const char d = s[0] == 'M' && rc ? 'N' : s[0] == 'N' && rc ? 'M' : s[0];     // d: the place whose picture is shown here
        const char c = cy && d == 'P' ? 'N' : cy && d == 'N' ? 'P' : d; return std::string(c == 'P' ? "PFD_" : c == 'N' ? "ND_" : "MFD_") + (r ? "R" : "L");
    }
    static const std::vector<DisplayScreenInfo>& info() {
        static const std::vector<DisplayScreenInfo> i = {{"PFD_L", 1024, 1366, 60, false}, {"ND_L", 1024, 1366, 30, false}, {"EWD", 1024, 1366, 20, false}, {"SD", 1024, 1366, 10, false}, {"ND_R", 1024, 1366, 30, false}, {"PFD_R", 1024, 1366, 60, false}, {"MFD_L", 1024, 1366, 4, false}, {"MFD_R", 1024, 1366, 4, false}, {"OIS_L", 2048, 1280, 2, false}, {"OIS_R", 2048, 1280, 4, false},
            {"SFD", 768, 768, 30, false}, {"SND", 768, 768, 20, false}, {"FCU_SPDHDG", 1024, 320, 20, false}, {"FCU_ALTVS", 1024, 320, 20, false}, {"EFISCP_L", 512, 256, 10, false}, {"EFISCP_R", 512, 256, 10, false}, {"RMP_1", 768, 384, 4, false}, {"RMP_2", 768, 384, 4, false}, {"RMP_3", 768, 384, 4, false},
            {"CLOCK", 384, 752, 4, false}, {"RUDTRIM", 256, 128, 4, false}, {"BATV", 384, 128, 2, false}};
        return i;
    }
    // positions of the two taxi cameras, from the views of the exterior model (they give the marks for the wheels their place)
    void cameras(const std::string& dir) {
        std::ifstream in(dir + "/model/exterior.json"); if (!in) return; std::stringstream ss; ss << in.rdbuf(); const std::string j = ss.str(); const char* nm[2] = {"\"Tail camera\"", "\"Belly camera\""};
        for (int k = 0; k < 2; k++) { size_t a = j.find(nm[k]); if (a == std::string::npos) continue; const size_t b = j.rfind('{', a), e = j.find('}', a); if (b == std::string::npos || e == std::string::npos) continue; const std::string o = j.substr(b, e - b); auto num = [&](const char* key, double d) { const size_t q = o.find(std::string("\"") + key + "\""); return q == std::string::npos ? d : atof(o.c_str() + o.find(':', q) + 1); };
            const size_t q = o.find("\"eye\""); if (q == std::string::npos) continue; const char* s = o.c_str() + o.find('[', q) + 1; char* n = nullptr; const double x = strtod(s, &n); n = n ? strchr(n, ',') : nullptr; if (!n) continue; strtod(n + 1, &n); n = n ? strchr(n, ',') : nullptr; if (!n) continue; cam_[k] = {x, atof(n + 1), num("pitch", cam_[k].pitch), num("fov", cam_[k].fov)}; }
    }
    // flight phase and elapsed time, as in the A350 suite, for any number of engines
    void phase(double t) {
        if (t == st_.lastT) return; double dt = st_.lastT < 0 ? 0 : clampd(t - st_.lastT, 0, 1); if (t < st_.lastT - .2) st_.phase = 0;/*back in time, or a replay*/ st_.lastT = t; bool g = p_.on("gear/left/wow") || p_.on("gear/right/wow"), e = anyEng(p_, "running"); double ias = p_.g("vel/ias-kt"), ra = p_.g("pos/ra-ft"), vs = p_.g("vel/vs-fpm"), tl = -2; for (int i = 1; i <= g_engines; i++) tl = std::max(tl, p_.gs("controls/tla-" + std::to_string(i))); int& ph = st_.phase;
        if (ph == 0) ph = !g ? (ra < 1500 && vs > 300 ? LIFTOFF : ra < 2000 ? FINAL : CLIMB_CRUISE) : e ? ENG_START : ELEC_PWR; if (!g) st_.elapsed += dt; if (p_.has("sim/flight-time-s")) st_.elapsed = p_.g("sim/flight-time-s");
        switch (ph) { case ELEC_PWR: if (e) ph = ENG_START; if (!g) ph = LIFTOFF; break; case ENG_START: if (!e) ph = ELEC_PWR; if (tl > .8 && g) ph = TAKEOFF; if (!g) ph = LIFTOFF; break; case TAKEOFF: if (!g) ph = LIFTOFF; else if (tl < .5 && ias < 80) ph = ENG_START; break; case LIFTOFF: if (ra > 1500) ph = CLIMB_CRUISE; if (g) ph = ROLLOUT; break; case CLIMB_CRUISE: if (ra < 1500 && !g) ph = vs > 500 ? LIFTOFF : FINAL; if (g) ph = ROLLOUT; break; case FINAL: if (g) ph = ROLLOUT; if (ra > 2200) ph = CLIMB_CRUISE; if (tl > .95 && vs > 500) ph = LIFTOFF; break; default: if (!e) ph = ELEC_PWR; if (ias < 60) ph = ENG_START; if (!g) ph = LIFTOFF; }
    }
    std::string type_ = "A380-800"; FmsUi ui_; Kccu kccu_; Props p_; Persist st_; Clock clock_; std::map<std::string, Layer> layers_; TaxiCam cam_[2] = {{64.5, 14.6, -13, 58}, {7.4, -3.2, -16, 70}};
};
void linkSuite() { DisplaySuite::registerSuite("a380", &Suite::make); }
} // namespace av::a380
