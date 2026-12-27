// Screens of the 757-200 and 767-300ER: attitude display and horizontal situation display of each pilot, two EICAS screens, two control display units with green letters, windows of the glareshield, radios, transponder, overhead panel.
// Both types share the cockpit; the flight model tells them apart (cfg/family). What the real aircraft shows with needles belongs to the cockpit model.
#include "Suite.h"
namespace av::boeing {
namespace { struct Key { const char* n; int page; }; const Key kLower[9] = {{"b/dsp/eng", P_ENG}, {"b/dsp/stat", P_STAT}, {"b/dsp/elec", P_ELEC}, {"b/dsp/air", P_AIR}, {"b/dsp/perf", P_FCTL}, {"b/x/eicas-conf", P_DOOR}, {"b/x/eicas-excd", P_GEAR}, {"b/x/event-man", P_FUEL}, {"b/x/event-auto", P_HYD}}; }
class Suite757 final : public SuiteBase {
public:
    Suite757(PropertyBus& b, const std::string& dir) : SuiteBase(b, newFmc(dir), 2) { st_.type = 757; st_.mapR = 720; }
    std::vector<DisplayScreenInfo> screenInfo() const override { return info(); }
    void step(PropertyBus& bus, double dt, const std::function<std::string(const std::string&)>& app) override { ui_.step(bus, touch, dt, app); stepFmc(fmc_, bus, dt, app); panels(bus, dt); }

    // left side and upper EICAS also live on the generator driven by the hydraulics or the ram air turbine; the rest needs its own main bus
    bool power(const PropertyBus& b, const std::string& id) const { auto on = [&](const char* n, double d) { return (b.has(n) ? b.get(n) : d) > .5; }; const bool a1 = on("sys/elec/ac-1", 1), a2 = on("sys/elec/ac-2", 1), sb = on("sys/elec/emer-gen", 0); if (id == "ADI_L" || id == "HSI_L" || id == "DU_UP") return a1 || (id == "DU_UP" && a2) || sb; if (id == "DU_LO") return a1 && a2; return a2; }
    double rate(const PropertyBus& b, const std::string& id, double base) const override { if (id != "DU_LO") return base; const int p = (int)std::lround(b.get("b/mfd/c")); return p == P_ENG ? 15 : p == P_STAT ? 12 : p ? 4 : 2; }
    void draw(const std::string& id, CGContextRef ctx, int w, int h, double t) override {
        if (noCockpit(id, ctx, w, h, t)) return;
        Canvas v(ctx); Frame f{v, p_, st_, t}; Layer& L = layers_[id]; auto flat = [&](Col k, uint64_t key) { SuiteBase::flat(L, ctx, w, h, k, key); }; const PropertyBus& b = p_.bus; const bool dc = p_.on("sys/elec/dc", 1), batt = p_.g("sys/elec/bat-v", 28) > 18; const bool right = id.back() == 'R';
        if (id.rfind("ADI_", 0) == 0 || id.rfind("HSI_", 0) == 0 || id.rfind("DU_", 0) == 0) {
            if (!power(b, id)) { flat(kOff, 2); return; } flat(kBack, 1); double W_ = 1024, H_ = 768, br;
            if (id[0] == 'A') { W_ = 800; H_ = 640; v.begin(w, h, W_, H_); adi757(f, right); br = p_.g(right ? "controls/pfd-brightness-r" : "controls/pfd-brightness-l", .85); }
            else if (id[0] == 'H') { W_ = H_ = 720; v.begin(w, h, W_, H_); navDisplay(f, right); br = p_.g(right ? "controls/nd-brightness-r" : "controls/nd-brightness-l", .85); }
            else { v.begin(w, h, W_, H_); if (id == "DU_UP") eicas757(f, p_.on("b/eicas/compact")); else lower757(f, (int)std::lround(p_.g("b/mfd/c"))); br = id == "DU_UP" ? p_.g("controls/ewd-brightness", .85) : p_.g("controls/sd-brightness", .85); }
            dim(v, W_, H_, br); v.end(); return;
        }
        if (id.rfind("CDU_", 0) == 0) { const int n = id.back() - '0'; const double br = p_.gs("mcdu/" + std::to_string(n) + "/bright", .8); if (!(n == 1 ? power(b, "ADI_L") : p_.on("sys/elec/ac-2", 1)) || br < .03) { flat(kOff, 2); return; } flat(kBack, 1); v.begin(w, h, 960, 768); cduScreen(f, n); dim(v, 960, 768, br); v.end(); return; }
        if (id == "ISFD") { if (!batt) { flat(kOff, 2); return; } flat(kBack, 1); v.begin(w, h, 512, 512); isfd(f); dim(v, 512, 512, .35 + .65 * p_.g("b/isfd/bright", .85)); v.end(); return; }
        flat(kLcd, 3); if (id == "MCP") { if (!dc) return; v.begin(w, h, 1536, 128); for (int i = 0; i < 4; i++) mcpWindow777(f, i); dim(v, 1536, 128, p_.g("controls/light-fcu", .8)); v.end(); }
        else if (id == "SEI") { if (!batt || !(p_.on("b/sei/on") || !power(b, "DU_UP"))) return; v.begin(w, h, 256, 384); standbyEngine(f); v.end(); }
        else if (id == "CLOCK_L" || id == "CLOCK_R") { if (!batt) return; v.begin(w, h, 256, 256); clockNg(f, right); v.end(); }
        else if (id.rfind("RAD_", 0) == 0) { const int n = id.back() - '0'; if (!(n == 1 ? batt : dc) || p_.gs("b/com/" + std::to_string(n) + "/off") > .5) return; v.begin(w, h, 768, 192); n < 4 ? radioWindow777(f, n) : radioWindow(f, n - 1); v.end(); }
        else if (id == "XPDR") { if (!dc) return; v.begin(w, h, 384, 128); xpdrWindow(f); v.end(); }
        else if (id == "OVH_FUEL") { if (!dc) return; v.begin(w, h, 512, 256); fuelWindow(f); v.end(); }
        else if (id == "IRS") { if (!dc) return; v.begin(w, h, 768, 192); irsWindow(f); v.end(); }
        else if (id == "OVH_PRESS") { if (!dc) return; v.begin(w, h, 512, 128); ldgAltWindow(f); v.end(); }
    }
    static std::unique_ptr<DisplaySuite> make(PropertyBus& b, const std::string& d) { return std::make_unique<Suite757>(b, d); }
private:
    static const std::vector<DisplayScreenInfo>& info() {      // pixels: more than the small tubes had, so that every letter is sharp from the seat
        static const std::vector<DisplayScreenInfo> i = {{"ADI_L", 960, 768, 60, false}, {"HSI_L", 960, 960, 30, false}, {"ADI_R", 960, 768, 60, false}, {"HSI_R", 960, 960, 30, false}, {"DU_UP", 1024, 768, 20, false}, {"DU_LO", 1024, 768, 10, false}, {"CDU_1", 960, 768, 8, false}, {"CDU_2", 960, 768, 8, false}, {"MCP", 1536, 128, 20, false}, {"SEI", 256, 384, 5, false}, {"ISFD", 512, 512, 30, false},
            {"CLOCK_L", 256, 256, 5, false}, {"CLOCK_R", 256, 256, 5, false}, {"RAD_1", 768, 192, 6, false}, {"RAD_2", 768, 192, 6, false}, {"RAD_3", 768, 192, 6, false}, {"RAD_4", 768, 192, 6, false}, {"RAD_5", 768, 192, 6, false}, {"XPDR", 384, 128, 4, false}, {"OVH_FUEL", 512, 256, 2, false}, {"OVH_PRESS", 512, 128, 4, false}, {"IRS", 768, 192, 5, false}};
        return i;
    }
    void panels(PropertyBus& b, double dt) {
        static const int radio[3] = {0, 2, 1}; common(b, dt, 3, radio); needles(b, dt); irsKeys(b); recorder(b, dt); defaults(b, {{"b/irs/dspl", 1}, {"b/irs/bright", .85}, {"b/mfd/c", 0}, {"b/hsi/l", 4}, {"b/hsi/r", 4}, {"b/tmsp/temp-c", 0}}); if (fresh_) b.set("b/mfd/c", 0), known_.clear();
        // selector of the situation display: 0 FULL VOR, 1 EXP VOR, 2 FULL ILS, 3 EXP ILS, 4 MAP, 5 PLAN
        for (int s = 0; s < 2; s++) if (moved(b, s ? "b/hsi/r" : "b/hsi/l")) { const int k = std::clamp((int)std::lround(b.get(s ? "b/hsi/r" : "b/hsi/l")), 0, 5); b.set(s ? "controls/efis-r-mode" : "controls/efis-l-mode", k < 2 ? 1 : k < 4 ? 0 : k - 1); b.set(s ? "b/efis/r/ctr" : "b/efis/l/ctr", k == 0 || k == 2); }
        for (auto& k : kLower) if (push(b, k.n)) b.set("b/mfd/c", std::lround(b.get("b/mfd/c")) == k.page ? 0 : k.page);
        if (push(b, "b/dsp/canc")) b.set("eicas/cancel", 1); if (push(b, "b/dsp/rcl")) b.set("eicas/recall", 1); cancelRecall(b);
        bool all = true; const bool want = engineWanted(b, all), dark = !power(b, "DU_LO"); if (want && !wasAuto_ && !dark) b.set("b/mfd/c", P_ENG); if (!wasRun_ && all && std::lround(b.get("b/mfd/c")) == P_ENG && !want && flight_ > 5 && wasAuto_) b.set("b/mfd/c", 0); wasAuto_ = want; wasRun_ = all; b.set("b/eicas/compact", dark && (want || !all));
        statusCue(b, !dark && std::lround(b.get("b/mfd/c")) == P_STAT); glareshield(b);
    }
    bool wasAuto_ = false, wasRun_ = false;
};
void link757() { DisplaySuite::registerSuite("b757", &Suite757::make); }
namespace { [[maybe_unused]] const bool reg = DisplaySuite::registerSuite("b757", &Suite757::make); }
} // namespace av::boeing
