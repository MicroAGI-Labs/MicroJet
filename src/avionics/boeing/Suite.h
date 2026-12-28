#pragma once
// What the suites of all Boeing types have in common: the knobs and keys of the EFIS panels, clocks, standby instrument, transponder and radios, power, brightness, touch.
// Runs on the simulation thread (step) and writes its results on the bus; draw() of the display thread only reads.
#include "Boeing.h"
#include "../FmsUi.h"
#include <deque>
namespace av::boeing {
constexpr Col kOff{.004, .005, .007}, kLcd{.012, .012, .011};
class SuiteBase : public DisplaySuite {
public:
    SuiteBase(PropertyBus& b, FmcLogic* fmc, int cdus);
    ~SuiteBase() override { deleteFmc(fmc_); }
    void setTerrain(TerrainFn fn) override { st_.terrain = std::move(fn); }
    void setRadar(TerrainFn fn) override { st_.radar = std::move(fn); }
    void setCamera(std::function<bool(CGContextRef, CGRect, int)> c) override { st_.camera = std::move(c); }
    void setGroundChart(std::function<std::shared_ptr<const GroundChart>(const std::string&)> c, std::function<std::vector<CGPoint>()> r) override { st_.chart = std::move(c); st_.taxiRoute = std::move(r); }
    std::vector<std::string> screens() const override { std::vector<std::string> r; for (auto& s : screenInfo()) r.push_back(s.id); return r; }
protected:
    void common(PropertyBus& b, double dt, int panels, const int* fixed);      // panels: number of radio tuning panels; fixed: the radio of each (737), or null: chosen with the keys of the panel
    void radios(PropertyBus& b, int panels, const int* fixed); void transfer(PropertyBus& b, int panel, int radio);
    void defaults(PropertyBus& b, std::initializer_list<std::pair<const char*, double>> l) { for (auto& [n, v] : l) if (!b.has(n)) b.set(n, v); }
    // a key was pressed (value up, or its counter); a knob was turned by so many steps; a value changed. Each name may be asked once per step
    bool hit(PropertyBus& b, const std::string& n) { const double v = b.get(n), c = b.get("count/" + n); auto i = last_.find(n); if (i == last_.end()) { last_[n] = {v, c}; return false; } const bool h = c > i->second.second + .5 || v > i->second.first + .5; i->second = {v, c}; return h; }
    bool push(PropertyBus& b, const std::string& n) { const bool h = hit(b, n); if (b.get(n) > .5) { b.set(n, 0); last_[n].first = 0; } return h; }      // a key that springs back
    int turned(PropertyBus& b, const std::string& n) { const double v = b.get(n); auto i = last_.find(n); const double d = i == last_.end() ? 0 : v - i->second.first; last_[n] = {v, 0}; return std::fabs(d) < 300 ? (int)std::lround(d) : 0; }
    bool moved(PropertyBus& b, const std::string& n) { const double v = b.get(n); auto i = last_.find(n); const bool m = i != last_.end() && std::fabs(i->second.first - v) > 1e-6; last_[n] = {v, 0}; return m; }
    void flat(Layer& L, CGContextRef ctx, int w, int h, Col k, uint64_t key) { L.blit(ctx, w, h, key, [&](CGContextRef c) { CGContextSetRGBFillColor(c, k.r, k.g, k.b, 1); CGContextFillRect(c, CGRectMake(0, 0, w, h)); }); }
    double master_ = 0;      // MASTER BRIGHT of the 777 and 787: added to every brightness knob while it is on
    void dim(Canvas& v, double lw, double lh, double b) { if (master_ != 0 && b >= .03) b = clampd(b + master_, .08, 1); const double g = b < .03 ? 0 : std::min(1.0, .06 + 1.18 * b); if (g < .995) v.fillRect(0, 0, lw, lh, rgb(0, 1 - g)); }
    bool noCockpit(const std::string& id, CGContextRef ctx, int w, int h, double t);      // screen HUD_V: head-up display of the view without a cockpit, for every type; false: another screen
    void cancelRecall(PropertyBus& b); bool engineWanted(PropertyBus& b, bool& allRun); void statusCue(PropertyBus& b, bool open); void needles(PropertyBus& b, double dt), glareshield(PropertyBus& b), instruments(PropertyBus& b, double dt), irsKeys(PropertyBus& b), recorder(PropertyBus& b, double dt);      // CANC/RCL; status cue on the EICAS; altitude knob by thousands, answers to the controller
    void lists(PropertyBus& b, const char* const* windows, int n, bool keys);      // checklist and COMM page in any of n windows (properties with the page shown); keys: the pad has a key for each window
    std::map<std::string, double> ease_; std::vector<std::string> known_; std::deque<std::string> keys_; int rest_ = 0; double alt_ = -1;
    // step() works on the simulation's own bus, p_ belongs to the display thread and its copy of it
    std::unique_ptr<Props> live_; Props& live(PropertyBus& b) { if (!live_ || &live_->bus != &b) live_ = std::make_unique<Props>(b); return *live_; }
    FmsUi ui_; Props p_; State st_; std::map<std::string, Layer> layers_; FmcLogic* fmc_; std::map<std::string, std::pair<double, double>> last_;
    bool fresh_ = false; double flight_ = 0, tWas_ = -1, squawk_ = -1; std::deque<std::function<void(PropertyBus&)>> seq_; double sby_[3][5] = {}, seen_[2][3] = {}, act_[5] = {0, 0, 0, 8891, 5598}; int wait_ = 0;
};
} // namespace av::boeing
