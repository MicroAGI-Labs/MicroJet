// Screens of the 737NG: which picture stands on which display unit, power, brightness, refresh rates, and the small logic behind the panels (clocks, radios, windows).
#include "Suite.h"
namespace av::boeing {
namespace {
enum Pic { NONE, PFD, ND, ENGPRI, MFD };
}
class Suite737 final : public SuiteBase {
public:
    Suite737(PropertyBus& b, const std::string& dir) : SuiteBase(b, newFmc(dir), 2) {}
    std::vector<DisplayScreenInfo> screenInfo() const override { return info(); }
    void step(PropertyBus& bus, double dt, const std::function<std::string(const std::string&)>& app) override { ui_.step(bus, touch, dt, app); stepFmc(fmc_, bus, dt, app); panels(bus, dt); }

    // what a display unit shows: the selectors of both pilots, the MFD buttons and the automatic changes when a unit has no power
    Pic shows(const std::string& id) {
        const int l = (int)std::lround(p_.g("b/du/main-l", 1)), r = (int)std::lround(p_.g("b/du/main-r", 3)), lo = (int)std::lround(p_.g("b/du/lower", 1)); const bool mfd = p_.g("b/mfd/page") > .5;
        if (id == "DU_OL") return l == 0 || l == 1 || l == 2 || l == 4 ? PFD : NONE; if (id == "DU_OR") return r == 4 || r == 3 || r == 2 || r == 0 ? PFD : NONE;
        if (id == "DU_IL") return l == 2 ? ENGPRI : l == 3 ? PFD : l == 4 ? MFD : l == 0 ? MFD : ND; if (id == "DU_IR") return r == 2 ? ENGPRI : r == 1 ? PFD : r == 0 ? MFD : r == 4 ? MFD : ND;
        if (id == "DU_UP") return lo == 0 ? (mfd ? MFD : NONE) : ENGPRI; if (id == "DU_LO") return lo == 0 ? ENGPRI : lo == 2 ? ND : mfd ? MFD : NONE; return NONE;
    }
    bool power(const std::string& id) { const bool e = p_.on("sys/elec/emer") || p_.on("sys/elec/dc-power", 1), a1 = p_.on("sys/elec/ac-1", 1), a2 = p_.on("sys/elec/ac-2", 1); if (id == "DU_OL" || id == "DU_IL" || id == "DU_UP") return a1 || p_.on("sys/elec/ac-ess", 0) || (e && standby()); if (id == "DU_LO") return a2; return a2; }      // the standby bus keeps the captain's units and the upper centre one
    bool standby() { return p_.g("b/x/standby-power", 2) > .5 && (p_.on("sys/elec/dc-power", 1) || p_.on("sys/elec/emer")); }
    double rate(const PropertyBus& b, const std::string& id, double base) const override {
        auto g = [&](const char* n, double d) { return b.has(n) ? b.get(n) : d; }; const int l = (int)std::lround(g("b/du/main-l", 1)), r = (int)std::lround(g("b/du/main-r", 3)), lo = (int)std::lround(g("b/du/lower", 1));
        if (id == "DU_IL" && l == 3) return 60; if (id == "DU_IR" && r == 1) return 60; if (id == "DU_LO" && lo == 2) return 30; if (id == "DU_LO" && lo == 0) return 20; return base;
    }
    void draw(const std::string& id, CGContextRef ctx, int w, int h, double t) override {
        if (noCockpit(id, ctx, w, h, t)) return;
        Canvas v(ctx); Frame f{v, p_, st_, t}; Layer& L = layers_[id]; auto flat = [&](Col k, uint64_t key) { SuiteBase::flat(L, ctx, w, h, k, key); };
        auto dim = [&](double lw, double lh, double b) { SuiteBase::dim(v, lw, lh, b); }; const bool dc = p_.on("sys/elec/dc-power", 1), stby = standby(), batt = p_.g("sys/elec/bat-v", 28) > 18;
        if (id.rfind("DU_", 0) == 0) {
            const Pic q = shows(id); if (!power(id)) { flat(kOff, 2); return; } flat(kBack, 1); v.begin(w, h, 1024, 1024); const int side = id == "DU_IR" || id == "DU_OR" || (id == "DU_LO" && p_.g("b/du/lower-side") > .5);
            if (q == PFD) pfdNg(f, side); else if (q == ND) navDisplay(f, side); else if (q == ENGPRI) enginePrimaryNg(f, side); else if (q == MFD) p_.g("b/mfd/page") > 1.5 ? systemsNg(f) : p_.g("b/mfd/page") > .5 ? engineSecondaryNg(f) : void();
            dim(1024, 1024, id == "DU_OL" ? p_.g("controls/pfd-brightness-l", .85) : id == "DU_IL" ? p_.g("controls/nd-brightness-l", .85) : id == "DU_IR" ? p_.g("controls/nd-brightness-r", .85) : id == "DU_OR" ? p_.g("controls/pfd-brightness-r", .85) : id == "DU_UP" ? p_.g("controls/ewd-brightness", .85) : p_.g("controls/sd-brightness", .85)); v.end(); return;
        }
        if (id == "CDU_1" || id == "CDU_2") { const int n = id.back() - '0'; const double b = p_.g(n == 1 ? "mcdu/1/bright" : "mcdu/2/bright", .8); if (!(n == 1 ? stby || p_.on("sys/elec/ac-1", 1) : p_.on("sys/elec/ac-2", 1)) || b < .03) { flat(kOff, 2); return; } flat(kBack, 1); v.begin(w, h, 960, 768); cduScreen(f, n); dim(960, 768, b); v.end(); return; }
        if (id == "ISFD") { if (!batt || !(dc || stby)) { flat(kOff, 2); return; } flat(kBack, 1); v.begin(w, h, 512, 512); isfd(f); dim(512, 512, .35 + .65 * p_.g("b/isfd/bright", .85)); v.end(); return; }
        flat(kLcd, 3); const double fcu = p_.g("controls/light-fcu", .8);
        if (id == "MCP") { if (!dc) return; v.begin(w, h, 1536, 128); mcpWindows(f); dim(1536, 128, fcu); v.end(); }
        else if (id == "CLOCK_L" || id == "CLOCK_R") { if (!batt) return; v.begin(w, h, 256, 256); clockNg(f, id.back() == 'R'); v.end(); }
        else if (id.rfind("RAD_", 0) == 0) { const int n = id.back() - '0'; if (!(n % 2 ? stby || dc : p_.on("sys/elec/dc-2", 1) || p_.on("sys/elec/ac-2", 1))) return; v.begin(w, h, 768, 192); radioWindow(f, n); v.end(); }
        else if (id == "XPDR") { if (!dc) return; v.begin(w, h, 384, 128); xpdrWindow(f); v.end(); }
        else if (id == "OVH_PRESS") { if (!dc) return; v.begin(w, h, 512, 256); pressWindows(f); v.end(); }
        else if (id == "OVH_ELEC") { if (!batt) return; v.begin(w, h, 512, 256); elecMeter(f); v.end(); }
        else if (id == "IRS") { if (!dc) return; v.begin(w, h, 768, 192); irsWindow(f); dim(768, 192, p_.g("b/irs/bright", .8)); v.end(); }
    }
    static std::unique_ptr<DisplaySuite> make(PropertyBus& b, const std::string& d) { return std::make_unique<Suite737>(b, d); }
private:
    static const std::vector<DisplayScreenInfo>& info() {
        static const std::vector<DisplayScreenInfo> i = {{"DU_OL", 1024, 1024, 60, false}, {"DU_IL", 1024, 1024, 30, false}, {"DU_UP", 1024, 1024, 20, false}, {"DU_LO", 1024, 1024, 10, false}, {"DU_IR", 1024, 1024, 30, false}, {"DU_OR", 1024, 1024, 60, false}, {"ISFD", 512, 512, 30, false},
            {"CDU_1", 960, 768, 8, false}, {"CDU_2", 960, 768, 8, false}, {"MCP", 1536, 128, 20, false}, {"CLOCK_L", 256, 256, 5, false}, {"CLOCK_R", 256, 256, 5, false}, {"RAD_1", 768, 192, 6, false}, {"RAD_2", 768, 192, 6, false}, {"RAD_3", 768, 192, 6, false}, {"RAD_4", 768, 192, 6, false}, {"XPDR", 384, 128, 4, false}, {"OVH_PRESS", 512, 256, 4, false}, {"OVH_ELEC", 512, 256, 2, false}, {"IRS", 768, 192, 2, false}};
        return i;
    }
    void panels(PropertyBus& b, double dt);
    int page_ = 0; bool wasStart_ = false;
};

// ---------------------------------------------------------------- logic of the panels (simulation thread: works on the bus of the simulator)
void Suite737::panels(PropertyBus& b, double dt) {
    auto def = [&](const char* n, double v) { if (!b.has(n)) b.set(n, v); }; static const int radio[2] = {0, 1}; common(b, dt, 2, radio);
    for (auto& [n, v] : {std::pair<const char*, double>{"b/du/main-l", 1}, {"b/du/main-r", 3}, {"b/du/lower-l", 1}, {"b/du/lower-r", 1}, {"b/du/lower", 1}, {"b/sw/vhf-nav", 1}, {"b/sw/irs", 1}, {"b/sw/fmc", 1}, {"b/sw/dspl-source", 1}, {"b/sw/dspl-ctl", 1}, {"b/eng/n1-set", 2}, {"b/clock/l/et", 1}, {"b/clock/r/et", 1}, {"b/irs/dspl", 2}, {"b/elec/dc", 2}, {"b/elec/ac", 2}, {"b/irs/bright", .8}, {"b/isfd/bright", .85}, {"controls/efis-l-range", 20}, {"controls/efis-r-range", 40}, {"controls/efis-l-mode", 3}, {"controls/efis-r-mode", 3}, {"controls/efis-l-traf", 1}, {"controls/efis-r-traf", 1}, {"controls/tcas-mode", 3}, {"controls/xpdr-sys", 1}}) def(n, v);
    // lower display unit: the selector that was moved last counts
    if (moved(b, "b/du/lower-l")) b.set("b/du/lower", b.get("b/du/lower-l")), b.set("b/du/lower-side", 0); if (moved(b, "b/du/lower-r")) b.set("b/du/lower", b.get("b/du/lower-r")), b.set("b/du/lower-side", 1);
    // MFD: ENG and SYS call a page, a second press blanks the unit; the engine page comes by itself for a start and when a limit is passed
    { page_ = (int)std::lround(b.get("b/mfd/page")); if (hit(b, "b/mfd/eng")) page_ = page_ == 1 ? 0 : 1; if (hit(b, "b/mfd/sys")) page_ = page_ == 2 ? 0 : 2; bool st = false; const int n = std::max(2, (int)b.get("cfg/engines")); for (int e = 1; e <= n; e++) { const std::string q = "eng/" + std::to_string(e) + "/"; st |= b.get(q + "starting") > .5 || (b.get("b/start-" + std::to_string(e)) < .5 && b.has("b/start-" + std::to_string(e))); const bool run = b.get(q + "running") > .5; const bool lim = run && (b.get(q + "oil-press-psi") < 13 || b.get(q + "oil-temp-c") > 155 || b.get(q + "oil-qty") < 3 || b.get(q + "n2") > 105); st |= lim; } if (st && !wasStart_) page_ = 1; wasStart_ = st; b.set("b/mfd/page", page_); for (const char* k : {"b/mfd/eng", "b/mfd/sys"}) if (b.get(k) > .5) { b.set(k, 0); last_[k].first = 0; } }
    // keyboard of the IRS display unit: position typed as N4727.5 E00833.5 (only needed while aligning; the FMC does the same on POS INIT)
    if (hit(b, "b/irs/key")) { const int k = (int)std::lround(b.get("b/irs/key")); static const char letter[10] = {0, 0, 'N', 0, 'W', 'H', 'E', 0, 'S', 0}; std::string t = b.str("b/irs/typed"); if (k == 11) t.clear(); else if (k == 10) { if (t.size() == 6 && (t[0] == 'N' || t[0] == 'S')) b.setStr("b/irs/lat", t), t.clear(); else if (t.size() == 7 && (t[0] == 'E' || t[0] == 'W')) { b.setStr("b/irs/lon", t); t.clear(); if (!b.str("b/irs/lat").empty()) b.set("fms/pos-init", 1); } else if (!t.empty()) t = "ERROR"; } else if (t.size() < 7) { if (t == "ERROR") t.clear(); if (t.empty() && k < 10 && letter[k]) t += letter[k]; else if (!t.empty()) t += (char)('0' + k); } b.setStr("b/irs/typed", t); }
    // fuel flow switch: USED shows the fuel burnt since RESET for 10 s
    if (b.get("b/eng/ff") < -.5) for (int e = 1; e <= 4; e++) b.set("b/eng/used0-" + std::to_string(e), b.get("eng/" + std::to_string(e) + "/fuel-used-kg")); if (b.get("b/eng/ff") > .5) b.set("b/eng/used-s", 10); b.set("b/eng/used-s", std::max(0.0, b.get("b/eng/used-s") - dt));
    // speed reference knob: bugs set by hand
    { const int r = (int)std::lround(b.get("b/eng/spd-ref")), d = turned(b, "b/eng/spd-ref-val"); static const char* const to[7] = {nullptr, "fms/v1-man", "fms/vr-man", nullptr, "b/fmc/vref-man", "b/spd/bug", nullptr}; static const char* const from[7] = {nullptr, "spd/v1", "spd/vr", nullptr, "spd/vref", "vel/ias-kt", nullptr}; if (d && r > 0 && r < 7 && to[r]) { double v = b.get(to[r]); if (v < 60) v = std::round(b.get(from[r])); b.set(to[r], clampd(v + d, 60, 340)); } }
}
void link777(), link787(), link747(), link757(), link727(); void linkSuite() { DisplaySuite::registerSuite("b737ng", &Suite737::make); link777(); link787(); link747(); link757(); link727(); }
namespace { [[maybe_unused]] const bool reg = DisplaySuite::registerSuite("b737ng", &Suite737::make); }
} // namespace av::boeing
