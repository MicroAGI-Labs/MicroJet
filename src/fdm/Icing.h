#pragma once
// Ice on the airframe and the engines. Growth: cloud water caught by a cylinder of the size of the leading edge (Langmuir and Blodgett) and frozen as far as the heat balance allows (Messinger).
// Effects: less maximum lift, stall at a smaller angle, more drag, unbalanced fans, ice from the intake lips going through the engine when the anti-ice comes on late.
#include "Engine.h"
#include "State.h"
namespace fdm {
struct IceEnv { double lwc = 0, mvd = 20, iwc = 0; };                       // supercooled water (g/m3), drop size (micrometres), ice crystals (g/m3)
class Icing {
public:
    double slat = 0, wing = 0, tail = 0, fan[kEng] = {}, lip[kEng] = {};   // mm of ice: heated part of the wing, unheated part, tail, fan blades, intake lips
    double ingest[kEng] = {};                                              // mm of ice that just went into the engine (read and cleared by the caller)
    int detected = 0; double clear = 999;                                    // 0 none, 1 ice, 2 severe ice; seconds since the last ice was detected
    void reset() { *this = Icing(); }
    void step(double dt, const State&, const IceEnv&, bool wingHeat, const bool* engHeat, const EngineOut* eo, Engine* eng, Rng&);
    mutable double cd = 0;                                                  // drag coefficient of the ice, set by loads()
    double dent = 0, force = 0;                                             // roughness of dented leading edges as mm of ice; ice on order (mm/s, failure menu)
    double thick() const { return 0.55 * wing + 0.45 * slat + dent; }
    double effect() const { return 1 - std::exp(-std::pow(thick() / 14, 0.6)); }  // 0..1: thin rough ice already costs a good part of what a large horn does
    double stallLoss() const { return 6.0 * effect(); }                         // degrees by which the wing stalls earlier
    void loads(const State&, double alphaStallDeg, double clAlpha, double S, double mac, double refX, double refZ, V3& F, V3& M) const;   // adds the change of the air loads: body axes, moment about the cg
    static double growth(double lwc, double mvd, double V, double T, double rho, double radius, double* melt = nullptr);                 // mm/s on a leading edge
private:
    double probe_ = 0, heat_ = 0, shed_[kEng] = {}, thr_[kEng] = {1, 1, 1, 1}; int cyc_ = 0;
};
}  // namespace fdm
