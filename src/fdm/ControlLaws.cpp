#include "ControlLaws.h"
namespace fdm {
namespace {
// Mechanical-equivalent law: stick -> surface, manual trim rate from the stick only when held (keyboard friendly), simple yaw damper. Any aircraft can fly with it.
class DirectLaw : public ControlLaw {
public:
    explicit DirectLaw(const json& c) { auto& e = c["surfaces"]; eu_ = e["elevator"][0]; ed_ = e["elevator"][1]; ail_ = e["aileron_max"]; rud_ = e["rudder_max"]; warn_ = c["aero"].value("alpha_warn", std::vector<double>{13}); }
    std::unique_ptr<ControlLaw> clone() const override { return std::make_unique<DirectLaw>(*this); }
    void reset(const State&, const Surfaces& s) override { stab_ = s.stab; }
    void step(double dt, const LawIn& i, SurfaceCmd& c, LawInfo& f) override {
        double k = clamp(1.6 - i.s.cas / 200, 0.45, 1.0), p = i.in.pitch;
        stab_ = clamp(stab_ + i.in.pitchTrim * 0.45 * dt, -2, 14);                          // no automatic trim here: the crew trims with the switches on the pedestal
        c.stab = stab_; c.elev = -(p > 0 ? eu_ : ed_) * p * k; double a = ail_ * i.in.roll * k; c.ailLI = c.ailLO = i.surf.ailDroop + a; c.ailRI = c.ailRO = i.surf.ailDroop - a;
        double sp = 25 * std::fabs(i.in.roll) * k, sb = i.in.speedbrake * 25; for (size_t n = 0; n < kSpl; n++) { bool r = n >= 2; c.spL[n] = sb + (r && i.in.roll < 0 ? sp : 0); c.spR[n] = sb + (r && i.in.roll > 0 ? sp : 0); }
        c.rudder = clamp(i.in.yaw * rud_ * k - 1.2 * i.s.r * kDeg * !i.s.wow, -rud_, rud_); f.alphaWarnDeg = warn_[std::min(warn_.size() - 1, (size_t)std::max(0.0, i.surf.conf))]; f.law = "DIRECT"; f.phase = i.s.wow ? "GROUND" : "FLIGHT";
    }
private:
    double eu_, ed_, ail_, rud_, stab_ = 0; std::vector<double> warn_;
};
class NoLaw : public ControlLaw { std::unique_ptr<ControlLaw> clone() const override { return std::make_unique<NoLaw>(*this); } void reset(const State&, const Surfaces&) override {} void step(double, const LawIn& i, SurfaceCmd& c, LawInfo& f) override { c = SurfaceCmd{}; c.stab = i.surf.stab; f.law = "NONE"; } };
}  // namespace
std::unique_ptr<ControlLaw> makeAirbusFbw(const json&); std::unique_ptr<ControlLaw> makeBoeing(const json&);
std::map<std::string, ControlLaw::Factory>& ControlLaw::registry() {
    static std::map<std::string, Factory> r{{"none", [](const json&) { return std::make_unique<NoLaw>(); }}, {"direct", [](const json& j) { return std::make_unique<DirectLaw>(j); }}, {"airbus-fbw", [](const json& j) { return makeAirbusFbw(j); }}, {"boeing", [](const json& j) { return makeBoeing(j); }}};
    return r;
}
std::unique_ptr<ControlLaw> ControlLaw::make(const std::string& n, const json& j) { auto& r = registry(); auto it = r.find(n); return (it == r.end() ? r.at("direct") : it->second)(j); }
}  // namespace fdm
