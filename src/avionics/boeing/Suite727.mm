// The few electronic parts of the 727-200: windows of the radios and the transponder, two DME indicators, and the head-up display of the view without a cockpit.
// Everything else on this flight deck is a needle or a drum of the cockpit model; the values they need are made in SuiteBase::needles(). A control display unit exists only for the tablet or as a unit fitted later.
#include "Suite.h"
namespace av::boeing {
class Suite727 final : public SuiteBase {
public:
    Suite727(PropertyBus& b, const std::string& dir) : SuiteBase(b, newFmc(dir), 2) { st_.type = 727; }
    std::vector<DisplayScreenInfo> screenInfo() const override { return info(); }
    void step(PropertyBus& bus, double dt, const std::function<std::string(const std::string&)>& app) override { ui_.step(bus, touch, dt, app); stepFmc(fmc_, bus, dt, app); static const int radio[2] = {0, 1}; common(bus, dt, 2, radio); needles(bus, dt); glareshield(bus); }
    void draw(const std::string& id, CGContextRef ctx, int w, int h, double t) override {
        if (noCockpit(id, ctx, w, h, t)) return;
        Canvas v(ctx); Frame f{v, p_, st_, t}; Layer& L = layers_[id]; const bool dc = p_.on("sys/elec/dc", 1), ac = p_.on("sys/elec/ac", 1), batt = p_.g("sys/elec/bat-v", 28) > 18; const int n = id.empty() ? 0 : id.back() - '0';
        if (id == "CDU_1" || id == "CDU_2") { const double br = p_.gs("mcdu/" + std::to_string(n) + "/bright", .8); if (!ac || br < .03) { flat(L, ctx, w, h, kOff, 2); return; } flat(L, ctx, w, h, kBack, 1); v.begin(w, h, 960, 768); cduScreen(f, n); dim(v, 960, 768, br); v.end(); return; }
        flat(L, ctx, w, h, kLcd, 3); if (id.rfind("RAD_", 0) == 0) { if (n % 2 ? !(batt || dc) : !dc) return; v.begin(w, h, 768, 192); radioWindow(f, n); v.end(); }      // the first radio of each kind lives on the battery
        else if (id == "XPDR") { if (!ac) return; v.begin(w, h, 384, 128); xpdrWindow(f); v.end(); }
        else if (id == "DME_L" || id == "DME_R") { if (!ac) return; v.begin(w, h, 384, 128); dmeWindow(f, id == "DME_R"); v.end(); }
    }
    static std::unique_ptr<DisplaySuite> make(PropertyBus& b, const std::string& d) { return std::make_unique<Suite727>(b, d); }
private:
    static const std::vector<DisplayScreenInfo>& info() { static const std::vector<DisplayScreenInfo> i = {{"RAD_1", 768, 192, 6, false}, {"RAD_2", 768, 192, 6, false}, {"RAD_3", 768, 192, 6, false}, {"RAD_4", 768, 192, 6, false}, {"XPDR", 384, 128, 4, false}, {"DME_L", 384, 128, 4, false}, {"DME_R", 384, 128, 4, false}, {"CDU_1", 960, 768, 8, false}, {"CDU_2", 960, 768, 8, false}}; return i; }
};
void link727() { DisplaySuite::registerSuite("b727", &Suite727::make); }
namespace { [[maybe_unused]] const bool reg = DisplaySuite::registerSuite("b727", &Suite727::make); }
} // namespace av::boeing
