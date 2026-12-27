#include "Autoflight.h"
namespace fdm {
double Autoflight::leverN1c(double t, const EngineDeck& d, const EngineAmb& a, bool fi, bool ai, double flex, bool ground) {
    double idle = d.idle(a, fi, ai);
    if (t <= 0) return t < -0.05 ? idle : idle;
    double clb = d.rating(EngineDeck::CLB, a), mct = ground ? flex : d.rating(EngineDeck::MCT, a), toga = d.rating(EngineDeck::TOGA, a);
    if (t >= 0.995) return toga;
    if (t >= 0.85) return lerp(mct, toga, (t - 0.85) / 0.15);
    if (t >= 0.70) return lerp(clb, mct, (t - 0.70) / 0.15);
    double f0 = d.netThrust(idle, a), f1 = d.netThrust(clb, a);
    return std::max(idle, d.n1cForThrust(lerp(f0, f1, t / 0.70), a));
}
double Autoflight::leverThrustN1(double t, const EngineDeck& d, const EngineAmb& a, bool fi, bool ai, double over) {
    const double idle = d.idle(a, fi, ai), top = d.rating(EngineDeck::TOGA, a); if (t <= 0) return idle; const double f0 = d.netThrust(idle, a), f1 = d.netThrust(top, a); return std::max(idle, d.n1cForThrust(lerp(f0, f1 * (1 + over), std::min(t, 1.0)), a));
}
double Autoflight::leverForN1(double n, const EngineDeck& d, const EngineAmb& a, bool fi, bool ai, double over) {
    const double idle = d.idle(a, fi, ai), top = d.rating(EngineDeck::TOGA, a), f0 = d.netThrust(idle, a), f1 = d.netThrust(top, a) * (1 + over); return clamp((d.netThrust(n, a) - f0) / std::max(1.0, f1 - f0), 0, 1);
}
namespace {
class NoAutoflight : public Autoflight {
    std::unique_ptr<Autoflight> clone() const override { return std::make_unique<NoAutoflight>(*this); }
    void reset(const State&, PropertyBus& b, bool) override { for (auto n : {"ap/ap1", "ap/ap2", "ap/fd", "ap/athr", "ap/athr-active"}) b.set(n, 0); }
    void step(double, const AfIn& i, PropertyBus& b, Guidance& g, AfOut& o) override {
        g = Guidance{}; bool gnd = i.s.wow;
        for (int e = 0; e < i.s.lay.ne; e++) o.n1c[e] = leverN1c(i.in.tla[e], i.deck, i.amb, !gnd, false, i.flexN1c, gnd);
        for (auto n : {"thrust", "vert", "vert-armed", "lat", "lat-armed", "land", "app-cat", "appr", "msg"}) b.setStr(std::string("ap/fma/") + n, "");
    }
};
}  // namespace
std::unique_ptr<Autoflight> makeAirbusAutoflight(const json&); std::unique_ptr<Autoflight> makeBoeingAutoflight(const json&);
std::map<std::string, Autoflight::Factory>& Autoflight::registry() {
    static std::map<std::string, Factory> r{{"none", [](const json&) { return std::make_unique<NoAutoflight>(); }}, {"airbus", [](const json& j) { return makeAirbusAutoflight(j); }}, {"boeing", [](const json& j) { return makeBoeingAutoflight(j); }}};
    return r;
}
std::unique_ptr<Autoflight> Autoflight::make(const std::string& n, const json& j) { auto& r = registry(); auto it = r.find(n); return (it == r.end() ? r.at("none") : it->second)(j); }
}  // namespace fdm
