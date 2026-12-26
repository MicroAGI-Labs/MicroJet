#pragma once
// Autoflight family (AP/FD/A-THR + FMA). Registered by name (fdm.json "autoflight"); "none" always exists.
#include <functional>
#include <map>
#include <memory>
#include "../core/PropertyBus.h"
#include "Engine.h"
#include "State.h"
namespace fdm {
struct AfIn {
    const State& s; const Surfaces& surf; const Inputs& in; const Speeds& spd; const EngineOut* eng; const EngineDeck& deck; const EngineAmb& amb; const LawInfo& law;
    int leverConf = 0; bool engOk[kEng] = {true, true, true, true}; bool eo() const { for (int k = 0; k < s.lay.ne; k++) if (!engOk[k]) return true; return false; } bool gearDown = false; double flexN1c = 0.8, gradeLimit = 0; bool acPower = true; double altIndFt = 0; double vApproachMs = 0;
};
struct AfOut { double n1c[kEng] = {0.22, 0.22, 0.22, 0.22}; bool spdManaged = true; double targetCas = 0; bool toLogic = false; };
class Autoflight {
public:
    virtual ~Autoflight() = default;
    virtual std::unique_ptr<Autoflight> clone() const = 0;
    virtual void reset(const State&, PropertyBus&, bool onGround) = 0;
    virtual void step(double dt, const AfIn&, PropertyBus&, Guidance&, AfOut&) = 0;
    using Factory = std::function<std::unique_ptr<Autoflight>(const json& fdmCfg)>;
    static std::map<std::string, Factory>& registry();
    static std::unique_ptr<Autoflight> make(const std::string& name, const json& fdmCfg);
    // lever angle -> corrected-N1 command (shared by every family)
    static double leverN1c(double tla, const EngineDeck&, const EngineAmb&, bool flightIdle, bool appIdle, double flexN1c, bool ground);
};
}  // namespace fdm
