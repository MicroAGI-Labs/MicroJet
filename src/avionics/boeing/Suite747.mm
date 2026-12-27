// Screens of the 747-400: six equal picture tubes (flight, navigation, EICAS above, second unit below), three control display units with green letters, windows of the glareshield, radio tuning panels, landing altitude.
// The keys of the display select panel belong to the lower unit; the knobs beside the outer units move pictures when a unit fails.
#include "Suite.h"
namespace av::boeing {
namespace {
enum Pic { PFD, ND, EICAS, PAGE };
const char* const kPage[10] = {"", "eng", "stat", "elec", "hyd", "fuel", "air", "door", "gear", nullptr};
}
class Suite747 final : public SuiteBase {
public:
    Suite747(PropertyBus& b, const std::string& dir) : SuiteBase(b, newFmc(dir), 3) { st_.type = 747; }
    std::vector<DisplayScreenInfo> screenInfo() const override { return info(); }
    void step(PropertyBus& bus, double dt, const std::function<std::string(const std::string&)>& app) override { ui_.step(bus, touch, dt, app); stepFmc(fmc_, bus, dt, app); panels(bus, dt); }

    static int knob(const PropertyBus& b, const char* n) { return b.has(n) ? (int)std::lround(b.get(n)) : 1; }
    bool power(const PropertyBus& b, const std::string& id) const { auto on = [&](const char* n, double d) { return (b.has(n) ? b.get(n) : d) > .5; }; const bool a1 = on("sys/elec/ac-1", 1), a2 = on("sys/elec/ac-2", 1), sb = on("sys/elec/emer", 0) || on("sys/elec/emer-gen", 0); if (id == "DU_OL" || id == "DU_IL" || id == "DU_UP") return a1 || a2 || sb; if (id == "DU_LO") return a1 || a2; return a2; }
    // knobs: inboard units 0 EICAS, 1 normal, 2 flight display; lower unit 0 EICAS, 1 normal, 2 navigation display (of the side whose knob is turned)
    Pic shows(const PropertyBus& b, const std::string& id) const {
        if (id == "DU_OL" || id == "DU_OR") return PFD; if (id == "DU_UP") return EICAS; if (id == "DU_LO") { const int l = knob(b, "b/du/lwr-l"), r = knob(b, "b/du/lwr-r"), k = l != 1 ? l : r; return k == 0 ? EICAS : k == 2 ? ND : PAGE; }
        const int k = knob(b, id == "DU_IR" ? "b/du/inbd-r" : "b/du/inbd-l"); return k == 0 ? EICAS : k == 2 ? PFD : ND;
    }
    double rate(const PropertyBus& b, const std::string& id, double base) const override { if (id != "DU_IL" && id != "DU_IR" && id != "DU_LO") return base; switch (shows(b, id)) { case PFD: return 60; case ND: return 30; case EICAS: return 20; default: { const int p = (int)std::lround(b.get("b/mfd/c")); return p == P_ENG ? 15 : p == P_STAT ? 12 : p ? 6 : 2; } } }
    void draw(const std::string& id, CGContextRef ctx, int w, int h, double t) override {
        if (noCockpit(id, ctx, w, h, t)) return;
        Canvas v(ctx); Frame f{v, p_, st_, t}; Layer& L = layers_[id]; auto flat = [&](Col k, uint64_t key) { SuiteBase::flat(L, ctx, w, h, k, key); }; const PropertyBus& b = p_.bus; const bool dc = p_.on("sys/elec/dc", 1), batt = p_.g("sys/elec/bat-v", 28) > 18;
        if (id.rfind("DU_", 0) == 0) {
            if (!power(b, id)) { flat(kOff, 2); return; } flat(kBack, 1); v.begin(w, h, 1024, 1024); const int side = id == "DU_IR" || id == "DU_OR" || (id == "DU_LO" && knob(b, "b/du/lwr-l") == 1); switch (shows(b, id)) { case PFD: pfd(f, side); break; case ND: navDisplay(f, side); break; case EICAS: eicas747(f, p_.on("b/eicas/compact")); break; default: synoptic747(f, (int)std::lround(p_.g("b/mfd/c"))); }
            dim(v, 1024, 1024, id == "DU_OL" ? p_.g("controls/pfd-brightness-l", .85) : id == "DU_IL" ? p_.g("controls/nd-brightness-l", .85) : id == "DU_IR" ? p_.g("controls/nd-brightness-r", .85) : id == "DU_OR" ? p_.g("controls/pfd-brightness-r", .85) : id == "DU_UP" ? p_.g("controls/ewd-brightness", .85) : p_.g("controls/sd-brightness", .85)); v.end(); return;
        }
        if (id.rfind("CDU_", 0) == 0) { const int n = id.back() - '0'; const double br = p_.gs("mcdu/" + std::to_string(n) + "/bright", .8); const bool on = n == 1 ? power(b, "DU_OL") : n == 2 ? p_.on("sys/elec/ac-2", 1) : p_.on("sys/elec/ac-1", 1) || p_.on("sys/elec/ac-2", 1); if (!on || br < .03) { flat(kOff, 2); return; } flat(kBack, 1); v.begin(w, h, 960, 768); cduScreen(f, n); dim(v, 960, 768, br); v.end(); return; }
        if (id == "ISFD") { if (!batt) { flat(kOff, 2); return; } flat(kBack, 1); v.begin(w, h, 512, 512); isfd(f); dim(v, 512, 512, .35 + .65 * p_.g("b/isfd/bright", .85)); v.end(); return; }
        flat(kLcd, 3); if (id == "MCP") { if (!dc) return; v.begin(w, h, 1536, 128); for (int i = 0; i < 4; i++) mcpWindow777(f, i); dim(v, 1536, 128, p_.g("controls/light-fcu", .8)); v.end(); }
        else if (id == "CLOCK_L" || id == "CLOCK_R") { if (!batt) return; v.begin(w, h, 256, 256); clockNg(f, id.back() == 'R'); v.end(); }
        else if (id.rfind("RAD_", 0) == 0) { const int n = id.back() - '0'; if (!(n == 1 ? batt : dc) || p_.gs("b/com/" + std::to_string(n) + "/off") > .5) return; v.begin(w, h, 768, 192); radioWindow777(f, n); v.end(); }
        else if (id == "XPDR") { if (!dc) return; v.begin(w, h, 384, 128); xpdrWindow(f); v.end(); }
        else if (id == "OVH_PRESS") { if (!dc) return; v.begin(w, h, 512, 128); ldgAltWindow(f); v.end(); }
    }
    static std::unique_ptr<DisplaySuite> make(PropertyBus& b, const std::string& d) { return std::make_unique<Suite747>(b, d); }
private:
    static const std::vector<DisplayScreenInfo>& info() {
        static const std::vector<DisplayScreenInfo> i = {{"DU_OL", 1024, 1024, 60, false}, {"DU_IL", 1024, 1024, 30, false}, {"DU_UP", 1024, 1024, 20, false}, {"DU_LO", 1024, 1024, 10, false}, {"DU_IR", 1024, 1024, 30, false}, {"DU_OR", 1024, 1024, 60, false}, {"ISFD", 512, 512, 30, false},
            {"CDU_1", 960, 768, 8, false}, {"CDU_2", 960, 768, 8, false}, {"CDU_3", 960, 768, 8, false}, {"MCP", 1536, 128, 20, false}, {"CLOCK_L", 256, 256, 5, false}, {"CLOCK_R", 256, 256, 5, false}, {"RAD_1", 768, 192, 6, false}, {"RAD_2", 768, 192, 6, false}, {"RAD_3", 768, 192, 6, false}, {"XPDR", 384, 128, 4, false}, {"OVH_PRESS", 512, 128, 4, false}};
        return i;
    }
    void panels(PropertyBus& b, double dt) {
        common(b, dt, 3, nullptr); defaults(b, {{"b/du/inbd-l", 1}, {"b/du/inbd-r", 1}, {"b/du/lwr-l", 1}, {"b/du/lwr-r", 1}, {"b/mfd/c", 0}, {"mcdu/3/bright", .8}}); if (fresh_) b.set("b/mfd/c", 0), known_.clear();
        // display select panel: the same key again blanks the lower unit
        for (int p = P_ENG; kPage[p]; p++) if (push(b, std::string("b/dsp/") + kPage[p])) b.set("b/mfd/c", std::lround(b.get("b/mfd/c")) == p ? 0 : p);
        if (push(b, "b/dsp/canc")) b.set("eicas/cancel", 1); if (push(b, "b/dsp/rcl")) b.set("eicas/recall", 1); cancelRecall(b);
        // the page of the secondary instruments comes by itself; without a lower unit its figures stand on the EICAS
        bool all = true; const bool want = engineWanted(b, all), dark = !power(b, "DU_LO") || shows(b, "DU_LO") != PAGE; if (want && !wasAuto_ && !dark) b.set("b/mfd/c", P_ENG); if (!wasRun_ && all && std::lround(b.get("b/mfd/c")) == P_ENG && !want && flight_ > 5 && wasAuto_) b.set("b/mfd/c", 0); wasAuto_ = want; wasRun_ = all; b.set("b/eicas/compact", dark && (want || !all));
        statusCue(b, !dark && std::lround(b.get("b/mfd/c")) == P_STAT); glareshield(b);
    }
    bool wasAuto_ = false, wasRun_ = false;
};
void link747() { DisplaySuite::registerSuite("b747", &Suite747::make); }
namespace { [[maybe_unused]] const bool reg = DisplaySuite::registerSuite("b747", &Suite747::make); }
} // namespace av::boeing
