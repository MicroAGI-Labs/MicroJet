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
    int leverConf = 0, det = 0; bool engOk[kEng] = {true, true, true, true}; bool eo() const { for (int k = 0; k < s.lay.ne; k++) if (!engOk[k]) return true; return false; } bool gearDown = false; double flexN1c = 0.8, gradeLimit = 0; bool acPower = true; double altIndFt = 0; double vApproachMs = 0;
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
    static double leverThrustN1(double tla, const EngineDeck&, const EngineAmb&, bool flightIdle, bool appIdle, double over = 0);      // Boeing: no detents, thrust grows evenly from idle to the full rating (over: levers without limiter can go beyond)
    static double leverForN1(double n1c, const EngineDeck&, const EngineAmb&, bool flightIdle, bool appIdle, double over = 0);
    static double leverN1c(double tla, const EngineDeck&, const EngineAmb&, bool flightIdle, bool appIdle, double flexN1c, bool ground);
};
// Boeing: climb with less thrust, CLB 1 and CLB 2 (3 and 6 % N1); it fades out between 10 000 and 15 000 ft
inline double climbDerate(const PropertyBus& b, const State& s) { const double k = clamp(b.get("ap/clb-derate"), 0, 2); return k <= 0 ? 0 : 0.031 * k * clamp((15000 - s.alt / kFt) / 5000, 0, 1); }
}  // namespace fdm
