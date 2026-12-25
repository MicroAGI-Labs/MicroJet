#pragma once
// Flight-control-law family. New families register themselves by name (fdm.json "control_laws").
#include <functional>
#include <map>
#include <memory>
#include "State.h"
namespace fdm {
struct LawIn { const State& s; const Surfaces& surf; const Inputs& in; const Guidance& g; const Speeds& spd; int degrade = 0; bool hydOk = true; int leverConf = 0; double thrustAsym = 0; };
class ControlLaw {
public:
    virtual ~ControlLaw() = default;
    virtual void reset(const State&, const Surfaces&) = 0;
    virtual void step(double dt, const LawIn&, SurfaceCmd&, LawInfo&) = 0;
    using Factory = std::function<std::unique_ptr<ControlLaw>(const json& fdmCfg)>;
    static std::map<std::string, Factory>& registry();
    static std::unique_ptr<ControlLaw> make(const std::string& name, const json& fdmCfg);     // falls back to "direct"
};
}  // namespace fdm
