#pragma once
// Volcanic ash. Engines: ash softens in the combustor, sticks to the nozzles of the high-pressure turbine and narrows them, blades of the compressor wear off; both take surge margin until the engine surges and flames out.
// Without combustion the turbine cools, the glass cracks off and the engine can be lit again (British Airways 9 in 1982, KLM 867 in 1989). Also: blocked pitot tubes, sandblasted windshield and landing lights.
// Sources: Rolls-Royce WW11365 (2017): 14.4 g s/m3 costs no significant margin; R. Clarkson, ICAO workshop 2024: softening at 900-1300 C, both accidents at 0.1-1.3 g/m3 for about 1-4 minutes, "probable" loss of thrust near 45-324 g s/m3.
// Estimates (E): how the dose is shared between deposit and wear, how fast the glass falls off, the doses that block a tube or make the glass opaque.
#include "Engine.h"
#include "State.h"
namespace fdm {
struct AshCloud {                                                  // a slab of ash, world metres; same shape in shaders/ash.h
    bool on = false; double x = 0, y = 0, hx = 0, hy = 1, L = 22000, W = 15000, z0 = 0, z1 = 0, peak = 0.45;     // centre, long axis, half length, half width, bottom, top (m MSL), g/m3
    double at(double px, double py, double alt) const;             // g/m3
    double depth(double px, double py, double alt) const;          // m inside the nearest side (< 0: outside)
};
class Ash {
public:
    double conc = 0, dose = 0, scour = 0;                          // g/m3 now; g s/m3 of this flight; wear of the glass (1 - exp(-scour) = share of the light scattered)
    double dep[kEng] = {}, wear[kEng] = {}, pit[3] = {0, 0, 0};  // turbine nozzles: 1 = the margin of a healthy engine at climb power is gone; dose that wore the compressor; pitot tubes: >= 1 blocked
    void reset(Rng&);
    void step(double dt, double c, double tas, int ne, const bool* bleed, const EngineOut* eo, Engine* eng);
    double veil() const { return 1 - std::exp(-scour); }
    static double t4(const EngineOut&);                            // gas temperature at the turbine inlet, K (E: from the exhaust temperature)
    static double stick(double t4K);                               // share of the ash that is soft enough to stick
private:
    double var_[kEng] = {1, 1, 1, 1}, pv_[3] = {1, 1, 1}, cool_[kEng] = {}, top_[kEng] = {};
};
}  // namespace fdm
