#pragma once
// Structural and system damage. Loads on wing, fin, fuselage, flaps, gear, tyres and engine mounts are compared with the certification limits (limit = 1, breaks near 1.5); what breaks changes the aerodynamics, mass,
// systems and controls of the running simulation. Data in fdm.json: "damage" (strengths) and "damage_aero" (vortex lattice of the aircraft without the lost part, tools/vlm_damage.py).
#include "../core/PropertyBus.h"
#include "Ash.h"
#include "Engine.h"
#include "Gear.h"
#include <unordered_map>
namespace fdm {
struct DmgIn { const State& s; const Surfaces& surf; const Inputs& in; Gear& gear; Engine* eng; const EngineOut* eo; const SystemsOut& sys; double* tank; const double* cap; double clTot, clWb, clHl, clSp, crIn, crOut, crSp; bool emerPower; double buffet, turb, gustP = 0, hail = 0, storm = 0; bool ign = false; double ash = 0; bool bleed[kEng] = {}; const class FuelNet* net = nullptr; };
struct FailureItem { const char* id; const char* group; const char* name; int eng = 0; };      // eng: only for aircraft with at least this many engines
class Damage {
public:
    explicit Damage(const json& cfg);
    void reset(PropertyBus&, Gear&);
    void step(double dt, const DmgIn&, PropertyBus&);
    void loads(const State&, double clWb, double clHl, V3& F, V3& M) const;            // extra air loads of the damaged aircraft: body axes, moment about the cg
    double lostMass(size_t part, V3* at = nullptr) const;                                                // kg gone at the point masses "lost-*": the engines, left wing, right wing, tail
    void iceIngest(int k, double mm, const DmgIn&);                                    // a sheet of ice from the intake lip goes through engine k
    double dents() const { return dent_; }                                             // hail damage of the leading edges 0..1
    static const std::vector<FailureItem>& catalog();
    bool has(const FailureItem&) const;                                                     // does this aircraft have the part that fails?
    void publish(PropertyBus&, const Gear&);
    double tailRoll(const Surfaces& u) const { double r = 0; for (int k = 0; k < 2; k++) r += (k ? -1 : 1) * 0.5 * ((f.elev[k] ? cEl_ * (k ? u.elevR : u.elevL) : 0) - (f.stab[k] ? cSt_ * u.stab : 0)); return r * kRad * yTail_ / b_; }   // rolling moment coefficient of unequal tailplane halves
    double wingLoad(int side) const { return rWing_[side]; }
    double fuselageCut() const { return fusCut_; }
    Faults f; Ash ash;
private:
    bool cable_ = false; std::vector<std::string> hydN_;                                    // Boeing with cables; names of the hydraulic systems
    void ashes(double dt, const DmgIn&); bool ashOut_[kEng] = {}, ashPit_[3] = {false, false, false};
    void wing(double dt, const DmgIn&); void fuselage(double dt, const DmgIn&); void flutter(double dt, const DmgIn&); void fin(double dt, const DmgIn&); void highLift(double dt, const DmgIn&); void gear(double dt, const DmgIn&); void tyres(double dt, const DmgIn&); void contacts(double dt, const DmgIn&);
    void engines(double dt, const DmgIn&, PropertyBus&); void fires(double dt, const DmgIn&, PropertyBus&); void commands(const DmgIn&, PropertyBus&); void random(double dt, const DmgIn&, PropertyBus&);
    void breakWing(int side, double y, const DmgIn&, const std::string& why); void breakFin(double z, const DmgIn&, const std::string& why); void breakTail(double x, const DmgIn&, const std::string& why); void collapse(int leg, const DmgIn&, const std::string& why); void separate(int k, const DmgIn&, const std::string& why); void burst(int k, const DmgIn&); void bird(int k, double kg, const DmgIn&); void weather(double dt, const DmgIn&, PropertyBus&); void lightning(const DmgIn&, PropertyBus&); double dent_ = 0; bool radar_ = true; void blowTyre(size_t w, const DmgIn&, const std::string& why); void lose(const std::string& why); void loseFlap(int side, int panel, const DmgIn&, const std::string& why);
    void ev(const std::string& e) { evs_.push_back(e); }
    void note(const std::string& s);
    // one flight or ground condition as the wing feels it, and what follows from it at every strip boundary
    struct WingCase { double q = 0, clw = 0, clf = 0, clsp = 0, crIn = 0, crOut = 0, crSp = 0, phat = 0, up = kG, pdot = 0, fuel = 0, shake = 0, dIn = 0, dOut = 0, pod[2] = {0, 0}, leg = 0; int sg = 1; double cut = 99; const double* fs = nullptr; };   // up: acceleration of the cg along the lift axis incl. gravity; shake: extra acceleration of the tip (flutter); dIn/dOut: aileron angle on this side; pod/leg: ground reactions (N)
    void stripFuel(const class FuelNet&, int side, double* fs) const; void wingLoads(const WingCase&, double* M, double* T) const; void strengths(const json& cfg);
    struct FusCase { double az = kG, qdot = 0, xcg = 31, tail = 0, side = 0, nose = 0, m = 0; const Gear* gear = nullptr; }; void fusLoads(const FusCase&, double* A, double* Fw) const;   // tail: lift of the tailplane, side: force on the fin, nose: nose-gear load
    bool chance(double perSecond, double dt) { return rng_.uni() < perSecond * dt; }
    Rng rng_; std::vector<std::string> evs_, log_; int evSeq_ = 0, logSeq_ = 0; double t_ = 0;
    static constexpr size_t NS = 20, NA = 5, NF = 4; size_t ns_ = 0; double S_, b_, mac_, rx_, rz_, vd_, md_, vf_, mf_, mw_, me_, yw_[2] = {10.5, 1e9}, egtMax_ = 900, wgShare_ = 1, finLim_, tailLim_, fusM_, mzfw_, legSide_[2], vle_, spSum_ = 1, wMode_ = 19.5;
    Layout lay_; int ne_ = 2, np_ = 1, ew_[2][2] = {{0, 0}, {1, 1}};      // engines per wing, their distance from the centre line and their numbers
    void cutGens(int e, bool on = false) { for (int g = 0; g < 4; g++) if (lay_.gen[g] == e) f.gen[g] = on; } const char* legName(int l, bool low = false) const; std::string hydName(int h, const char* what, bool cap) const; const char* legId(int l) const; int legHyd(int l) const { return l == 0 ? lay_.steerH : l > 2 && lay_.legs == 5 ? 1 : lay_.gearH; } void podGone(int k, const DmgIn&);
    double nacA_ = 45, nacS_ = 20, cSt_ = 0.628, cEl_ = 0.3, yTail_ = 4.2;
    double edge_[NS + 1], ch_[NS], zs_[NS], xs_[NS], bas_[NS], add_[NS], flp_[NS], aIn_[NS], aOut_[NS], aSp_[NS], dmp_[NS], ms_[NS], mf_kg_[NS], up_[NS], dn_[NS], tor_[NS], sc_[2][NS], fuelCap_ = 1, xA_[NA], xF_[NF], limA_[NA], limF_[NF], scF_[NA + NF], xTail_ = 60, xNose_ = 4.6, fx0_ = 3, fx1_ = 60, sFlap_[2][2], sSlat_[2], sDoor_[kLegs], sLeg_[kLegs], sPylon_[kEng], sTail_[2], sAil_[2]; std::vector<double> vfe_; std::vector<std::array<double, 9>> cut_; std::vector<std::array<double, 4>> fin_; std::array<double, 8> stab_, elev_; bool tTail_ = false; int bottles_ = 1; double alC_[2], flapS_[2], flapArm_[2], flapCm_[2]; double spY_[kSpl] = {}, tailKg_;
    double rWing_[2] = {0, 0}, rAt_[2] = {0, 0}, rW_[2][NS] = {}, rA_[NA] = {}, rFw_[NF] = {}, rTail_[2] = {0, 0}, rFus_ = 0, rPyl_[kEng] = {}, lostT_ = 0, rFin_ = 0, finUlt_ = 1.6, peak_[2] = {0, 0}, nzMax_ = 1, nzMin_ = 1, vMax_ = 0, burn_[kEng + 1] = {}, ext_[kEng + 1] = {}, extOk_[kEng + 1] = {}, vibT_[kEng] = {}, spinT_ = 0, still_ = 0, tyreT_ = 0, podE_[kEng] = {}, iceT_ = 0, fusCut_ = 99, windshield_ = 0, flapPk_ = 0, wheelFire_[2] = {0, 0}; int crackAt_[2] = {0, 0}, tdSeq_ = 0; std::string crashWhy_; bool flNote_ = false, nzNote_ = false, inNote_ = false, on_ = true, major_ = false, softJam_[kLegs] = {}, tailHit_ = false, belly_ = false, impact_ = false, water_ = false, acc_ = false; bool cg_[2] = {false, false}, cb_[2] = {false, false}; bool ag_[kEng + 1][2] = {};
    std::unordered_map<std::string, double> cmd_; double packCool_[2] = {0, 0};
};
}  // namespace fdm
