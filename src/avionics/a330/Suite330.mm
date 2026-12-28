#include "A330.h"
#include "../FmsUi.h"
namespace av::a330 {
class Suite final : public DisplaySuite {
public:
    Suite(PropertyBus& b, const std::string& dir) : p_(b), mcdu_(newMcdu()) {
        loadDeck(dir); setLongHull(dir.find("a340-600") != std::string::npos);
    }
    ~Suite() override { deleteMcdu(mcdu_); }
    std::vector<std::string> screens() const override { std::vector<std::string> r; for (auto& s : info()) r.push_back(s.id); return r; }
    std::vector<DisplayScreenInfo> screenInfo() const override { return info(); }
    void step(PropertyBus& bus, double dt, const std::function<std::string(const std::string&)>& app) override {
        ui_.step(bus, touch, dt, app);
        stepMcdu(mcdu_, bus, dt, app);
        // clock: the ET button runs, stops and clears the elapsed time, the other one shows the date in the UTC window. Standby instrument: RST takes 10 s
        auto hit = [&](const char* k, double& last) { const double c = bus.get(k); const bool h = last >= 0 && c > last + .5; last = c; return h; }; const double ft = bus.get("sim/flight-time-s"); if (ft < flight_ - 1) et_ = 0, etMode_ = 0, rst_ = 0; flight_ = ft;
        if (hit("count/controls/clock-et", nEt_)) etMode_ = (etMode_ + 1) % 3; { const double t = bus.get("sim/time-s"); if (etMode_ == 0) et_ += tWas_ < 0 ? 0 : std::max(0.0, std::min(60.0, t - tWas_)); tWas_ = t; }   /* counts the time of the flight: also in fast forward, not in a pause */ et_ = etMode_ < 2 ? et_ : 0; bus.set("clock/et-s", et_); if (hit("count/controls/clock-set", nDate_)) bus.set("clock/date", bus.get("clock/date") < .5);
        rst_ = hit("count/controls/isis-rst", nRst_) ? 10 : std::max(0.0, rst_ - dt); bus.set("isis/att-reset-s", rst_);
    }
    void draw(const std::string& id, CGContextRef ctx, int w, int h, double t) override {
        g_engines = nEng(p_); phase(t); Canvas v(ctx); std::vector<Spot> sp; Frame f{v, p_, st_, t, &sp, (double)w, (double)h}; struct Put { Touch& t; const std::string& s; std::vector<Spot>& v; ~Put() { t.put(s, std::move(v)); } } put{touch, id, sp}; Layer& L = layers_[id];
        const bool ac1 = p_.on("sys/elec/ac-1", 1), ac2 = p_.on("sys/elec/ac-2", 1), emer = p_.on("sys/elec/emer"), ess = ac1 || ac2 || emer, dc = p_.on("sys/elec/dc-power", 1), de = p_.on("sys/elec/dc-e1", 1);
        auto dark = [&](Col k) { L.blit(ctx, w, h, 2, [&](CGContextRef c) { CGContextSetRGBFillColor(c, k.r, k.g, k.b, 1); CGContextFillRect(c, CGRectMake(0, 0, w, h)); }); };
        auto black = [&] { L.blit(ctx, w, h, 1, [&](CGContextRef c) { CGContextSetRGBFillColor(c, 0, 0, 0, 1); CGContextFillRect(c, CGRectMake(0, 0, w, h)); }); };
        auto dim = [&](double lw, double lh, double b) { const double g = b < .03 ? 0 : std::min(1.0, .06 + 1.18 * b); if (g < .995) v.fillRect(0, 0, lw, lh, rgb(0, 1 - g)); };
        const Col offLcd{.004, .005, .007};
        // display units: captain's side and the upper centre screen stay on the emergency generator
        const bool du = id.size() > 3 && (id[0] == 'P' || id[0] == 'N') && id[id.size() - 2] == '_';
        if (du || id == "EWD" || id == "SD") {
            const char side = id.back(); const bool pw = du ? (side == 'R' ? ac2 : id[0] == 'P' ? ess : ac1) : id == "EWD" ? ess : ac2, lost = dmcLost(du ? (side == 'R') : 2, t); if (!pw || lost) { dark(offLcd); return; }
            black(); v.begin(w, h, 640, 640); const int s = side == 'R';
            // the PFD/ND XFR push-button swaps the two screens of a side; ECAM/ND (-1 captain, 1 first officer) puts the system page on that ND; with the upper centre screen turned off its picture moves to the lower one
            const bool xfr = du && p_.on(s ? "controls/pfd-nd-xfr-r" : "controls/pfd-nd-xfr-l");
            if (du) { (id[0] == 'P') != xfr ? pfd330(f, s) : std::lround(p_.g("controls/ecam-nd-xfr")) == (s ? 1 : -1) ? sd330(f) : nd330(f, s); dim(640, 640, p_.g(id[0] == 'P' ? (s ? "controls/pfd-brightness-r" : "controls/pfd-brightness-l") : (s ? "controls/nd-brightness-r" : "controls/nd-brightness-l"), .85)); }
            else if (id == "EWD") { ewd330(f); dim(640, 640, p_.g("controls/ewd-brightness", .85)); } else { p_.g("controls/ewd-brightness", .85) < .03 ? ewd330(f) : sd330(f); dim(640, 640, p_.g("controls/sd-brightness", .85)); }
            v.end(); return;
        }
        if (id.rfind("MCDU_", 0) == 0) { const int n = id.back() - '0'; if (!(n == 1 ? ess : n == 2 ? ac2 : ac1) || p_.g(n == 1 ? "mcdu/1/bright" : n == 2 ? "mcdu/2/bright" : "mcdu/3/bright", .8) < .03) { dark(offLcd); return; } black(); v.begin(w, h, 960, 768); mcdu(f, n); dim(960, 768, p_.g(n == 1 ? "mcdu/1/bright" : n == 2 ? "mcdu/2/bright" : "mcdu/3/bright", .8)); v.end(); return; }
        if (id == "ISIS") { if (!dc) { dark(offLcd); return; } black(); v.begin(w, h, 480, 480); isis330(f); v.end(); return; }
        const double fcu = p_.g("controls/light-fcu", .8); const Col lcd{.012, .012, .011};
        if (id == "FCU_SPDHDG" || id == "FCU_ALTVS") { dark(lcd); if (!de) return; v.begin(w, h, 512, 160); id == "FCU_SPDHDG" ? fcuLeft(f) : fcuRight(f); dim(512, 160, fcu); v.end(); }
        else if (id == "EFISCP_L" || id == "EFISCP_R") { dark(lcd); const int s = id.back() == 'R'; if (!(s ? p_.on("sys/elec/dc-2", 1) || de : de)) return; v.begin(w, h, 256, 128); baroWindow(f, s); dim(256, 128, fcu); v.end(); }
        else if (id == "RMP_1" || id == "RMP_2") { dark(lcd); const int n = id.back() - '0'; if (!(n == 1 ? de : ac2 || dc) || p_.on(n == 1 ? "com/rmp1/reset" : "com/rmp2/reset") || p_.on(n == 1 ? "controls/rmp1-off" : "controls/rmp2-off")) return; v.begin(w, h, 768, 192); rmpWindow(f, n); v.end(); }
        else if (id == "CLOCK") { dark(lcd); if (!de) return; v.begin(w, h, 512, 512); clockFace(f); v.end(); }
        else if (id == "RUDTRIM") { dark(lcd); if (!de && !dc) return; v.begin(w, h, 256, 128); rudTrim(f); v.end(); }
        else if (id == "BATV") { dark(lcd); v.begin(w, h, 512, 128); batVolts(f); v.end(); }
        else if (id == "XPDR") { dark(lcd); if (!de) return; v.begin(w, h, 384, 128); xpdr(f); v.end(); }
    }
    static std::unique_ptr<DisplaySuite> make(PropertyBus& b, const std::string& d) { return std::make_unique<Suite>(b, d); }
    void setTerrain(TerrainFn fn) override { st_.terrain = std::move(fn); }
    void setRadar(TerrainFn fn) override { st_.radar = std::move(fn); }
    void setGroundChart(std::function<std::shared_ptr<const GroundChart>(const std::string&)> c, std::function<std::vector<CGPoint>()> r) override { st_.chart = std::move(c); st_.taxiRoute = std::move(r); }
private:
    static const std::vector<DisplayScreenInfo>& info() {
        static const std::vector<DisplayScreenInfo> i = {{"PFD_L", 1024, 1024, 60, false}, {"ND_L", 1024, 1024, 30, false}, {"EWD", 1024, 1024, 20, false}, {"SD", 1024, 1024, 10, false}, {"ND_R", 1024, 1024, 30, false}, {"PFD_R", 1024, 1024, 60, false}, {"ISIS", 768, 768, 30, false},
            {"MCDU_1", 960, 768, 8, false}, {"MCDU_2", 960, 768, 8, false}, {"MCDU_3", 960, 768, 8, false}, {"FCU_SPDHDG", 1024, 320, 20, false}, {"FCU_ALTVS", 1024, 320, 20, false}, {"EFISCP_L", 512, 256, 10, false}, {"EFISCP_R", 512, 256, 10, false}, {"RMP_1", 768, 192, 6, false}, {"RMP_2", 768, 192, 6, false}, {"CLOCK", 512, 512, 4, false}, {"RUDTRIM", 256, 128, 8, false}, {"BATV", 512, 128, 2, false}, {"XPDR", 384, 128, 4, false}};
        return i;
    }
    // display management computers: 1 drives the captain's screens, 2 the first officer's, 3 the ECAM (AUTO); the switches give a group another one. Its screens go blank while its computer is off and for a moment after a change
    bool dmcLost(int g, double t) {
        const int s = (int)std::lround(p_.g(g == 0 ? "controls/dmc-l" : g == 1 ? "controls/dmc-r" : "controls/dmc-ecam")), k = s >= 1 && s <= 3 ? s : g + 1; if (k != dmc_[g]) { if (dmc_[g]) dmcT_[g] = t; dmc_[g] = k; } if (t < dmcT_[g]) dmcT_[g] = -9;
        return t - dmcT_[g] < 1.2 || (k == 1 && p_.on("cds/reset-l")) || (k == 2 && p_.on("cds/reset-r"));
    }
    int dmc_[3] = {0, 0, 0}, etMode_ = 0; double dmcT_[3] = {-9, -9, -9}, flight_ = 0, et_ = 0, nEt_ = -1, nDate_ = -1, nRst_ = -1, rst_ = 0, tWas_ = -1;
    // flight phase and elapsed time, as in the A350 suite (all thrust levers count)
    void phase(double t) {
        if (t == st_.lastT) return; const double dt = st_.lastT < 0 ? 0 : clampd(t - st_.lastT, 0, 1); if (t < st_.lastT - .2) st_.phase = 0;/*back in time, or a replay*/ st_.lastT = t; const bool g = onGround(p_), e = anyEng(p_, "running"); const double ias = p_.g("vel/ias-kt"), ra = p_.g("pos/ra-ft"), vs = p_.g("vel/vs-fpm"); double tl = -1; for (int k = 1; k <= nEng(p_); k++) tl = std::max(tl, tla(p_, k)); int& ph = st_.phase;
        if (ph == 0) ph = !g ? (ra < 1500 && vs > 300 ? LIFTOFF : ra < 2000 ? FINAL : CLIMB_CRUISE) : e ? (tl > .8 ? TAKEOFF : ENG_START) : ELEC_PWR; if (!g) st_.elapsed += dt; if (p_.has("sim/flight-time-s")) st_.elapsed = p_.g("sim/flight-time-s");
        switch (ph) {
            case ELEC_PWR: if (e) ph = ENG_START; if (!g) ph = LIFTOFF; break;
            case ENG_START: if (!e) ph = ELEC_PWR; if (tl > .8 && g) ph = TAKEOFF; if (!g) ph = LIFTOFF; break;
            case TAKEOFF: if (!g) ph = LIFTOFF; else if (tl < .5 && ias < 80) ph = ENG_START; break;
            case LIFTOFF: if (ra > 1500) ph = CLIMB_CRUISE; if (g) ph = ROLLOUT; break;
            case CLIMB_CRUISE: if (ra < 1500 && !g) ph = vs > 500 ? LIFTOFF : FINAL; if (g) ph = ROLLOUT; break;
            case FINAL: if (g) ph = ROLLOUT; if (ra > 2200) ph = CLIMB_CRUISE; if (tl > .95 && vs > 500) ph = LIFTOFF; break;
            default: if (!e) ph = ELEC_PWR; if (ias < 60) ph = ENG_START; if (!g) ph = LIFTOFF;
        }
    }
    FmsUi ui_; Props p_; Persist st_; std::map<std::string, Layer> layers_; McduLogic* mcdu_;
};
namespace { [[maybe_unused]] const bool reg = DisplaySuite::registerSuite("a330", &Suite::make); }
void linkSuite() { DisplaySuite::registerSuite("a330", &Suite::make); }
} // namespace av::a330
