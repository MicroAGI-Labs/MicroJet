#include "ControlLaws.h"
namespace fdm {
namespace {
// Direct law: stick -> surface, manual trim rate from the stick only when held (keyboard friendly), simple yaw damper. Any aircraft can fly with it.
class DirectLaw : public ControlLaw {
public:
    explicit DirectLaw(const json& c) {
        auto& e = c["surfaces"]; eu_ = e["elevator"][0]; ed_ = e["elevator"][1]; ail_ = e["aileron_max"]; rud_ = e["rudder_max"]; warn_ = c["aero"].value("alpha_warn", std::vector<double>{13}); lim_ = e.contains("rudder_limit") ? Table1(e["rudder_limit"]) : Table1({0.0}, {rud_});
        spMax_ = e.value("spoiler_roll_max", 35.0); spFrom_ = e.value("spoiler_roll_from", 2); if (c.contains("gains")) soft_ = c["gains"].value("flare_stick", soft_);
    }
    std::unique_ptr<ControlLaw> clone() const override { return std::make_unique<DirectLaw>(*this); }
    void reset(const State&, const Surfaces& s) override { stab_ = s.stab; }
    // Elevator (deg) for a stick deflection. Around the middle as many degrees as the flare law of the type needs on the approach (flight recorders of G-XWBC and of the A330 in Taipei, `flare_stick`), fewer with rising dynamic pressure, so that
    // the same movement of the hand turns the aircraft about equally hard at every speed; the full stick still gives the full travel, less a part that the actuators cannot hold against the air at high speed (E). Until 28 December the law was linear.
    double elevator(double p, double kt) const { const double full = (p > 0 ? eu_ : ed_) * clamp(1.6 - kt / 389, 0.45, 1.0), mid = std::min(soft_ * std::min(1.0, sq(140 / std::max(kt, 1.0))), full), x = std::fabs(p); return -(p > 0 ? 1 : -1) * (mid * x + (full - mid) * x * x * x); }
    void step(double dt, const LawIn& i, SurfaceCmd& c, LawInfo& f) override {
        const double kt = i.s.cas / kKt, k = clamp(1.6 - kt / 389, 0.45, 1.0);
        stab_ = clamp(stab_ + i.in.pitchTrim * 0.45 * dt, -2, 14);                          // no automatic trim here: the crew trims with the switches on the pedestal
        c.stab = stab_; c.elev = elevator(i.in.pitch, kt); double a = ail_ * i.in.roll * k; c.ailLI = c.ailLO = i.surf.ailDroop + a; c.ailRI = c.ailRO = i.surf.ailDroop - a;
        double sp = spMax_ * std::fabs(i.in.roll) * k, sb = i.in.speedbrake * 25; for (size_t n = 0; n < kSpl; n++) { bool r = (int)n >= spFrom_; c.spL[n] = sb + (r && i.in.roll < 0 ? sp : 0); c.spR[n] = sb + (r && i.in.roll > 0 ? sp : 0); }
        const double rl = std::min(rud_, lim_(kt)); c.rudder = clamp(i.in.yaw * rud_ * k - 1.2 * i.s.r * kDeg * !i.s.wow, -rl, rl);      // the travel limit is a part of the rudder, not of the law: it stays (Airbus Safety First, "Use of Rudder"; BEA report on AF 447)
        f.alphaWarnDeg = warn_[std::min(warn_.size() - 1, (size_t)std::max(0.0, i.surf.conf))]; f.law = "DIRECT"; f.phase = i.s.wow ? "GROUND" : "FLIGHT";
    }
private:
    double eu_, ed_, ail_, rud_, stab_ = 0, soft_ = 15, spMax_ = 35; int spFrom_ = 2; std::vector<double> warn_; Table1 lim_;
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
