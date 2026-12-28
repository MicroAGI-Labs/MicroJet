#pragma once
// Flight-control-law family. New families register themselves by name (fdm.json "control_laws").
#include <functional>
#include <map>
#include <memory>
#include "State.h"
namespace fdm {
struct LawIn { const State& s; const Surfaces& surf; const Inputs& in; const Guidance& g; const Speeds& spd; int degrade = 0; bool hydOk = true; int leverConf = 0; double thrustAsym = 0; double ailTrim = 0, rudTrim = 0; bool yd = true, trimHelp = false, stabCut = false, stabCutAp = false, stallOff = false, tacOn = true; double stabRate = 1, ydGain = 1; bool cutOvrd = false /* 737: STAB TRIM OVERRIDE */; };      // last ones: Boeing only (trims -1..1, yaw damper on, the second pilot trims, stabiliser trim cut out); on the A330 and A340 rudTrim is the rudder trim in degrees and trimHelp the feet of the second pilot after an engine failure
class ControlLaw {
public:
    virtual ~ControlLaw() = default;
    virtual std::unique_ptr<ControlLaw> clone() const = 0;                                    // with its whole state (rewinding a flight)
    virtual void reset(const State&, const Surfaces&) = 0;
    virtual void step(double dt, const LawIn&, SurfaceCmd&, LawInfo&) = 0;
    using Factory = std::function<std::unique_ptr<ControlLaw>(const json& fdmCfg)>;
    static std::map<std::string, Factory>& registry();
    static std::unique_ptr<ControlLaw> make(const std::string& name, const json& fdmCfg);     // falls back to "direct"
};
struct LawPtr { std::unique_ptr<ControlLaw> p; LawPtr(std::unique_ptr<ControlLaw> q) : p(std::move(q)) {} LawPtr(const LawPtr& o) : p(o.p ? o.p->clone() : nullptr) {} ControlLaw* operator->() const { return p.get(); } };   // copies what it points to
}  // namespace fdm
