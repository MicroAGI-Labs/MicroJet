// Screens of the 777: six equal display units, three control display units, windows of the mode control panel, radio tuning panels; display select panel, electronic checklist, source selectors.
#include "Suite.h"
namespace av::boeing {
namespace {
enum Pic { NONE, PFD, ND, EICAS, MFD };
const char* const kPage[14] = {"", "eng", "stat", "elec", "hyd", "fuel", "air", "door", "gear", "fctl", "cam", "chkl", "comm", "nav"};
const char* const kWin[3] = {"b/mfd/l", "b/mfd/c", "b/mfd/r"};
}
class Suite777 final : public SuiteBase {
public:
    Suite777(PropertyBus& b, const std::string& dir) : SuiteBase(b, newFmc(dir), 3) { st_.type = 777; }
    std::vector<DisplayScreenInfo> screenInfo() const override { return info(); }
    void step(PropertyBus& bus, double dt, const std::function<std::string(const std::string&)>& app) override { ui_.step(bus, touch, dt, app); stepFmc(fmc_, bus, dt, app); panels(bus, dt); }

    int inboard(const PropertyBus& b, int r) const { const char* n = r ? "b/du/inbd-r" : "b/du/inbd-l"; return b.has(n) ? (int)std::lround(b.get(n)) : 1; }
    bool power(const PropertyBus& b, const std::string& id) const { auto on = [&](const char* n, double d) { return (b.has(n) ? b.get(n) : d) > .5; }; const bool a1 = on("sys/elec/ac-1", 1), a2 = on("sys/elec/ac-2", 1), sb = on("sys/elec/emer", 0) || on("sys/elec/emer-gen", 0); if (id == "DU_OL" || id == "DU_IL" || id == "DU_UP") return a1 || a2 || sb; if (id == "DU_LO") return a1 || a2; return a2; }      // the standby bus keeps the captain's units and the upper centre one
    // what a display unit shows. The EICAS moves to the lower or an inboard unit when the upper one is dark
    Pic shows(const PropertyBus& b, const std::string& id) const {
        if (id == "DU_OL" || id == "DU_OR") return PFD; if (id == "DU_UP") return EICAS; if (id == "DU_LO") return std::lround(b.get("b/mfd/c")) == P_NAV ? ND : MFD;
        const int k = inboard(b, id == "DU_IR"); if (k == 2 && std::lround(b.get(kWin[id == "DU_IR" ? 2 : 0])) == P_NAV) return ND; return k == 0 ? EICAS : k == 1 ? ND : k == 2 ? MFD : PFD;
    }
    double rate(const PropertyBus& b, const std::string& id, double base) const override { if (id != "DU_IL" && id != "DU_IR" && id != "DU_LO") return base; switch (shows(b, id)) { case PFD: return 60; case ND: return 30; case EICAS: return 20; default: { const int p = (int)std::lround(b.get(id == "DU_LO" ? kWin[1] : id == "DU_IR" ? kWin[2] : kWin[0])); return p == P_FCTL || p == P_ENG ? 15 : p == P_CHKL ? 12 : p ? 6 : 3; } } }
    void draw(const std::string& id, CGContextRef ctx, int w, int h, double t) override {
        if (noCockpit(id, ctx, w, h, t)) return;
        Canvas v(ctx); Frame f{v, p_, st_, t}; Layer& L = layers_[id]; auto flat = [&](Col k, uint64_t key) { SuiteBase::flat(L, ctx, w, h, k, key); }; const PropertyBus& b = p_.bus; const bool dc = p_.on("sys/elec/dc", 1), batt = p_.g("sys/elec/bat-v", 28) > 18;
        if (id.rfind("DU_", 0) == 0) {
            std::vector<ClickSpot> spots; const Pic q = shows(b, id); const int k = id == "DU_IL" ? 0 : id == "DU_LO" ? 1 : 2; if (!power(b, id)) { flat(kOff, 2); touchable(id, spots); return; } flat(kBack, 1); v.begin(w, h, 1024, 1024); const int side = id == "DU_IR" || id == "DU_OR";
            if (q == PFD) pfd(f, side); else if (q == ND) navDisplay(f, side); else if (q == EICAS) eicas(f, p_.on("b/eicas/compact")); else if (q == MFD) { const int p = (int)std::lround(p_.gs(kWin[k])); if (p == P_CHKL) checklist(f, id, &spots); else if (p == P_COMM) commPage(f, &spots); else if (p) synoptic(f, p); if (p) cursor(f, k); }
            dim(v, 1024, 1024, id == "DU_OL" ? p_.g("controls/pfd-brightness-l", .85) : id == "DU_IL" ? p_.g("controls/nd-brightness-l", .85) : id == "DU_IR" ? p_.g("controls/nd-brightness-r", .85) : id == "DU_OR" ? p_.g("controls/pfd-brightness-r", .85) : id == "DU_UP" ? p_.g("controls/ewd-brightness", .85) : p_.g("controls/sd-brightness", .85)); v.end(); touchable(id, spots); return;
        }
        if (id.rfind("CDU_", 0) == 0) { const int n = id.back() - '0'; const double br = p_.gs("mcdu/" + std::to_string(n) + "/bright", .8); const bool on = n == 1 ? power(b, "DU_OL") : n == 2 ? p_.on("sys/elec/ac-2", 1) : p_.on("sys/elec/ac-1", 1) || p_.on("sys/elec/ac-2", 1); if (!on || br < .03) { flat(kOff, 2); return; } flat(kBack, 1); v.begin(w, h, 960, 768); cduScreen(f, n); dim(v, 960, 768, br); v.end(); return; }
        if (id == "ISFD") { if (!batt) { flat(kOff, 2); return; } flat(kBack, 1); v.begin(w, h, 512, 512); isfd(f); dim(v, 512, 512, .35 + .65 * p_.g("b/isfd/bright", .85)); v.end(); return; }
        flat(kLcd, 3); if (id == "MCP") { if (!dc) return; v.begin(w, h, 1536, 128); for (int i = 0; i < 4; i++) mcpWindow777(f, i); dim(v, 1536, 128, p_.g("controls/light-fcu", .8)); v.end(); }
        else if (id == "CLOCK_L" || id == "CLOCK_R") { if (!batt) return; v.begin(w, h, 256, 256); clockNg(f, id.back() == 'R'); v.end(); }
        else if (id.rfind("RAD_", 0) == 0) { const int n = id.back() - '0'; if (!(n == 1 ? batt : dc) || p_.gs("b/com/" + std::to_string(n) + "/off") > .5) return; v.begin(w, h, 768, 192); radioWindow777(f, n); v.end(); }
        else if (id == "XPDR") { if (!dc) return; v.begin(w, h, 384, 128); xpdrWindow(f); v.end(); }
    }
    static std::unique_ptr<DisplaySuite> make(PropertyBus& b, const std::string& d) { return std::make_unique<Suite777>(b, d); }
private:
    static const std::vector<DisplayScreenInfo>& info() {
        static const std::vector<DisplayScreenInfo> i = {{"DU_OL", 1024, 1024, 60, false}, {"DU_IL", 1024, 1024, 30, false}, {"DU_UP", 1024, 1024, 20, false}, {"DU_LO", 1024, 1024, 10, false}, {"DU_IR", 1024, 1024, 30, false}, {"DU_OR", 1024, 1024, 60, false}, {"ISFD", 512, 512, 30, false},
            {"CDU_1", 960, 768, 8, false}, {"CDU_2", 960, 768, 8, false}, {"CDU_3", 960, 768, 8, false}, {"MCP", 1536, 128, 20, false}, {"CLOCK_L", 256, 256, 5, false}, {"CLOCK_R", 256, 256, 5, false}, {"RAD_1", 768, 192, 6, false}, {"RAD_2", 768, 192, 6, false}, {"RAD_3", 768, 192, 6, false}, {"XPDR", 384, 128, 4, false}};
        return i;
    }
    // frame of the unit that the cursor control pad points to
    void cursor(Frame& f, int k) { const int who = (int)std::lround(p_.gs("b/ccd/at", -1)); if (who == k && p_.g("b/ccd/show-s") > 0) { f.v.line(4, 4, 44, 4, kMag, 5); f.v.line(4, 4, 4, 44, kMag, 5); f.v.line(1020, 4, 980, 4, kMag, 5); f.v.line(1020, 4, 1020, 44, kMag, 5); } }
    // lines and keys on the glass that can be pressed; handed over only when they have changed
    void touchable(const std::string& id, const std::vector<ClickSpot>& s) { if (id == "DU_OL" || id == "DU_OR" || id == "DU_UP") return; std::string sig; for (auto& q : s) sig += q.act + fmt("@%.0f,%.0f;", q.x, q.y); if (sig == spots_[id]) return; spots_[id] = sig; std::vector<Spot> r; for (auto& q : s) r.push_back({(float)(q.x / 1024), (float)(q.y / 1024), (float)((q.x + q.w) / 1024), (float)((q.y + q.h) / 1024), q.act}); touch.put(id, r); }
    void panels(PropertyBus& b, double dt);
    std::map<std::string, std::string> spots_; bool wasAuto_ = false, wasRun_ = false; int sel_ = 1;
};

// ---------------------------------------------------------------- logic of the panels
void Suite777::panels(PropertyBus& b, double dt) {
    static const char* const S[3] = {"b/dsp/sel-l", "b/dsp/sel-c", "b/dsp/sel-r"}; common(b, dt, 3, nullptr); defaults(b, {{"b/du/inbd-l", 1}, {"b/du/inbd-r", 1}, {"b/mfd/l", 0}, {"b/mfd/c", 0}, {"b/mfd/r", 0}, {"b/dsp/target", 1}, {"mcdu/3/bright", .8}});
    if (fresh_) { sel_ = 1; for (auto* w : kWin) b.set(w, 0); known_.clear(); }
    // display select panel: first where to, then what; the same key again blanks the unit
    for (int i = 0; i < 3; i++) if (push(b, S[i])) sel_ = i; b.set("b/dsp/target", sel_); b.set("b/lt/dsp-sel-l", sel_ == 0); b.set("b/lt/dsp-sel-c", sel_ == 1); b.set("b/lt/dsp-sel-r", sel_ == 2);
    for (int p = P_ENG; p <= P_NAV; p++) if (push(b, std::string("b/dsp/") + kPage[p])) { const bool off = std::lround(b.get(kWin[sel_])) == p; b.set(kWin[sel_], off ? 0 : p); if (p == P_CHKL && !off && b.get("ecam/cl/mode") < .5) keys_ = {"cl-menu", "tick"}; }
    cancelRecall(b);
    // the engine page comes by itself with power, for a start, when an engine stops in flight or a limit of the secondary instruments is passed; without a lower unit its figures stand on the EICAS
    { bool all = true; const bool want = engineWanted(b, all); const bool dark = !power(b, "DU_LO"); if (want && !wasAuto_ && !dark) b.set(kWin[1], P_ENG); if (!wasRun_ && all && std::lround(b.get(kWin[1])) == P_ENG && !want && flight_ > 5 && wasAuto_) b.set(kWin[1], 0); wasAuto_ = want; wasRun_ = all; bool shown = false; for (int i = 0; i < 3; i++) shown |= std::lround(b.get(kWin[i])) == P_ENG && (i == 1 ? !dark : inboard(b, i == 2) == 2); b.set("b/eicas/compact", want && !shown); }
    // cue for a new status message until somebody has looked at the page
    { bool open = false; for (int i = 0; i < 3; i++) open |= std::lround(b.get(kWin[i])) == P_STAT; statusCue(b, open); }
    glareshield(b);
    { bool cam = false; for (auto* w : kWin) cam |= std::lround(b.get(w)) == P_CAM; if (b.has("controls/efis-l-taxi") || cam) b.set("controls/efis-l-taxi", cam); }      // the game makes the pictures of the cameras only while somebody looks at them
    lists(b, kWin, 3, true); b.set("b/ccd/show-s", std::max(0.0, b.get("b/ccd/show-s") - dt));
}
void link777() { DisplaySuite::registerSuite("b777", &Suite777::make); }
namespace { [[maybe_unused]] const bool reg = DisplaySuite::registerSuite("b777", &Suite777::make); }
} // namespace av::boeing
