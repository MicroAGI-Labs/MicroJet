#pragma once
// Fuel tanks of the aircraft with more than a tank per wing (A330, A340, A380): every tank by itself, the pumps and crossfeed valve of every engine, automatic and manual transfers, jettison.
// Tank volumes: type certificates; order of refuelling and transfers after public descriptions (aircraft/common/airbus/DATA.md, "Fuel system"). Pump flows are estimates (E).
#include <string>
#include <vector>
#include "../core/PropertyBus.h"
#include "Engine.h"
#include "State.h"
namespace fdm {
struct FuelIn { const EngineOut* eng; Faults& f; const Inputs& in; double pAlt, cg, apuFlow; bool wow, need, acL, acR, emer, fqms = true; };
class FuelNet {
public:
    struct Cell { std::string id, name; int side = 0, group = 0; double cap = 0, kg = 0, x = 0, y = 0; double fill() const { return cap > 0 ? kg / cap : 0; } };
    struct Pump { std::string sw, key; int cell = 0, eng = -1; bool stby = false, run = false, dry = false; };                      // eng: the engine it feeds (its index), or -1 for a transfer pump
    void load(const json& fuel, const Layout&);
    bool on() const { return !cell.empty(); } int kind() const { return kind_; } const Cell& feed(int eng) const { return cell[(size_t)feed_[(size_t)eng]]; }
    void fill(double kg);                                                                                              // as the automatic refuelling distributes it
    void approach(double total, double kg, bool add);                                                                  // moves kg towards the distribution of the automatic refuelling: new fuel (add), or from tank to tank
    void sums(double* tank, double* cap) const;
    void sync(const double* tank);                                                                                     // fuel lost through damage: gone from the outermost tanks first
    void spread(const double* tank);                                                                                   // after a transfer that was worked out per wing: into or out of the inner tanks
    void step(double dt, const FuelIn&, PropertyBus&, EngineCmd*, double& leaked);
    void publish(PropertyBus&, bool powered);
    void centroid(int side, double& x, double& y) const;                                                               // of the fuel in the left (0), right (1), centre (2) or trim (3) tanks, as a shift from the full tanks
    double group(int side, int g, double* cap = nullptr) const;                                                        // fuel in the g-th tank group of a wing, counted from the fuselage
    int groups = 1; std::vector<Cell> cell; std::vector<Pump> pump; bool press[kEng] = {}; double jettKgps = 0;
private:
    struct Stage { std::vector<int> c; std::vector<double> to; };
    int find(const std::string& id) const; bool any(const char* pre) const;
    double take(const std::vector<int>& from, double kg, bool all);
    int kind_ = 0, ne_ = 2, apu_ = 0; std::vector<int> feed_; std::vector<Stage> stage_; Table1 trimBy_; bool hasTrim_ = false, top_[8] = {}, trimTop_[8] = {}, outTop_[8] = {}, ctrTop_[2] = {}, outer_ = false; int state_[6] = {};
    double jettStop_ = 0, jettRate_ = 0; std::vector<int> jettFrom_;
};
}  // namespace fdm
