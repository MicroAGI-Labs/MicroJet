#pragma once
// Aircraft systems at crew level: fuel, hydraulics, electrics, APU, bleed/start air, pressurisation, flight phases, warnings (FWC/ECAM), GPWS and callouts.
#include <deque>
#include "../core/PropertyBus.h"
#include "Fuel.h"
#include "Gear.h"
#include "Performance.h"
namespace fdm {
struct SysIn { const State& s; const Surfaces& surf; const Inputs& in; const Speeds& spd; const Gear& gear; const EngineOut* eng; const LawInfo& law; const json& cfg; int leverConf; bool apOn, athrOn; double targetAltFt; bool landMode; int lawDegrade; double isaDev; Faults& f; bool athrIdle = false; const class Icing* ice = nullptr; double shearF = 0; };
class Systems {
public:
    explicit Systems(const json& cfg);
    void reset(double fuelKg, bool running, const State&, PropertyBus&);
    void step(double dt, const SysIn&, PropertyBus&, EngineCmd* ec);
    void setFuel(double kg);
    FuelNet net;                                                                       // the tanks one by one; empty for an aircraft with one tank per wing
    double tank[kTanks] = {0, 0, 0, 0};                                                // left, right, centre, trim (kg)
    double cap[kTanks] = {};
    SystemsOut out;
    int phase = 1;                                                                     // 1 parked .. 2 engines started 3 TO power 4 >80 kt 5 airborne <400 ft 6 climb/cruise 7 below 800 ft 8 touchdown 9 below 80 kt 10 shutdown
    double abDecel = -1; bool abLand = false;                                             // Boeing autobrake selector: deceleration of the landing setting (m/s2), setting is one for landing
    double btvDecel = -1; bool ropMax = false;                                         // Rops.cpp: deceleration asked for by brake to vacate (-1: none), full braking because the runway end is too near
    double rat = 0, leaked = 0, backupSpeed = 0; bool emer = false, unreliable = false, frls = false; int adrSel = 0;                       // ram air turbine 0..1, fuel lost, emergency electrical power, air data not trustworthy, flap load relief active, air data unit in use
    double totalFuel() const { return tank[0] + tank[1] + tank[2] + tank[3]; }
    bool brakePower() const { return out.hyd.any(); } double accu() const { return accu_; } int boFamily() const { return lay_.boeing ? boFam_ : 0; } double tatTest() const { return bs_.tat; } double pneuBrake() const { return boFam_ == 727 ? fe_.brake : 0; } bool lgDoor() const { return lgDoor_; }
private:
    Layout lay_; int trimX_ = 0; double cgAim_ = 0.40, trimGnd_ = 0, trimFrom_ = 1e9, lowFuel_ = 3300; bool trimHi_ = false; double split_[2] = {-1, -1};             // trim tank: -1 pumping forward, 1 aft; centre of gravity it aims at; has been above FL255
    bool anyE(const EngineOut* e) const { for (int k = 0; k < lay_.ne; k++) if (e[k].running) return true; return false; } bool allE(const EngineOut* e) const { for (int k = 0; k < lay_.ne; k++) if (!e[k].running) return false; return true; } bool anyStart(const EngineOut* e) const { for (int k = 0; k < lay_.ne; k++) if (e[k].starting) return true; return false; }
    int hydLow() const { int n = 0; for (int h = 0; h < lay_.nh; h++) n += out.hyd.psi(h) < lay_.hydLow; return n; } bool hydBad() const { return hydLow() >= 2; }      // two systems without pressure: a red warning
    bool genLost(const Faults& f, int k, bool all) const { bool any = false, every = true, one = false; for (int g = 0; g < 4; g++) if (lay_.gen[g] == k) { one = true; any |= !f.gen[g]; every &= !f.gen[g]; } return one && (all ? every : any); }
    struct Msg { std::string color, text; int prio; };
    // Overhead.cpp
    void overheadReset(bool run, const State&, PropertyBus&); void apuStep(double dt, const SysIn&, PropertyBus&); void electrics(double dt, const SysIn&, PropertyBus&); void bleedAir(double dt, const SysIn&, PropertyBus&, EngineCmd* ec); void hydraulics(double dt, const SysIn&, PropertyBus&);
    void fuelStep(double dt, const SysIn&, PropertyBus&, EngineCmd* ec); double cabinAir(double dt, const SysIn&, PropertyBus&); void computers(double dt, const SysIn&, PropertyBus&); void publishOverhead(double diff, const SysIn&, PropertyBus&);
    void airData(double dt, const SysIn&, PropertyBus&);
    void warnings(double dt, const SysIn&, PropertyBus&);
    void ropsStep(double dt, const SysIn&, PropertyBus&); double airT_ = 0, tdX_ = 0, rowT_ = 0, ropSay_ = 0; bool rop_ = false, btvOn_ = false, btvMiss_ = false;
    void gpws(double dt, const SysIn&, PropertyBus&);
    // BoeingSystems.cpp
    void boeingLoad(const json&); void boeingReset(bool run, PropertyBus&); void boeingPanel(double dt, const SysIn&, PropertyBus&); void boeingWarnings(double dt, const SysIn&, PropertyBus&);
    struct BoCfg { std::string fam; bool eicas = false, airspeedLow = true; std::vector<std::string> hyd, abName; std::vector<double> ab; std::vector<int> toDet; int rto = 0, off = 1, ldgDet = 6; double trimLo = -99, trimHi = 99, cutN = 56, gearRa = 800, slatFull = 0; } bc_; int boFam_ = 0;
    struct BoState { bool first = true, altCap = false, altNear = false; double altTgt = -1; int abKnob = 1, abGen = 0, beep = 0; bool byCrew[kEng] = {}, cfg = false, gearCut = false, bellCut = false, cabCut = false, slowSaid = false, rec = false, offs = false, sys[12] = {}; unsigned now[12] = {}, old[12] = {}; double sb = 0, stab = -99, wheel = 0, moving = 0, gearT = 0, slowT = 0, sbT = 0, gpT = 0, tat = 0 /* warming of the temperature probe by its heater during the test, K */, ovT = 0 /* s the overheat test has been held */, hot[4] = {} /* electric hydraulic pumps running dry: 1 = too hot */, vOld[12] = {}, vT[12] = {} /* valves of the overhead panel on their way: last switch position, s left */; double line = 1850 /* oxygen line of the masks, psi */, oxyT = 0; bool apuTr = false; bool vInit = false; std::vector<std::string> seen, gone; } bs_;
    bool igniter(int k, const PropertyBus&) const, fuelByHand(int k, const PropertyBus&) const, backupGen(const EngineOut*, const PropertyBus&) const; int equipAir(const SysIn&, const PropertyBus&) const; double recircFans(const PropertyBus&) const; void boeingSmall(double dt, const SysIn&, PropertyBus&);      // BoeingPanel.cpp
    struct EngineerPanel { bool first = true, wasOk = true, ess = true, ran = false; int sel = 4; double lost = 0, hold = 0, drive[3] = {40, 40, 40}, qty[3] = {-1, -1, -1}, aft = 0.5, fuelC = -999, ice[3] = {0, 0, 0}, heat[3] = {0, 0, 0}, fltSet = -9999, ldgSet = -9999, air = 3000, airV = 0, brake = 0, used0[3] = {0, 0, 0}; } fe_; bool essential727(double dt, const bool* good, bool apu, bool ext, bool bat, bool gnd, PropertyBus&); void engineer727(double dt, const SysIn&, PropertyBus&);      // 727: the panel of the flight engineer
    void say(const std::string&, bool urgent = false);
    std::deque<std::string> q_; double sayT_ = 0; int seq_ = 0; std::vector<std::string> active_;
    static const char* const kIr[3]; double gen_[4] = {0, 0, 0, 0}, ovl_[4] = {0, 0, 0, 0}, load_[6] = {0, 0, 0, 0, 0, 0}, need_[4] = {0, 0, 0, 0}, batQ_[4] = {1, 1, 1, 1}, batV_[4] = {28, 28, 28, 28}, apuFlap_ = 0, xv_ = 0, accu_ = 5000, brkLp_ = 0, shedT_ = 0, ctrDry_ = 0, pmpT_ = 0, gsT_ = 0;      // network, valves, accumulators
    double ofv_[2] = {1, 1}; double manR_ = 0; bool emerGen_ = false, manP_ = false;
    double tz_[4] = {24, 24, 18, 17}, td_[2] = {21, 21}, set_[2] = {24, 24}, packT_ = 15, flow_ = 1, tAv_ = 32, fog_ = 0, bay_ = 0, cabTgt_ = 0, vsTgt_ = 0, outflow_ = 1, ldgElev_ = 0, irBat_ = 0, irT_[3] = {0, 0, 0}, rstT_[2][R_N] = {}, fuel0_ = 0, evacT_ = 0;                                            // cockpit, cabin, forward and bulk hold (C)
    double crewO2_ = 1850, ctrFlap_ = 0; bool pack3_ = false; bool alW_ = false, alAp_ = false, drive_[4] = {true, true, true, true}, trip_[4] = {false, false, false, false}, genOk_[4] = {false, false, false, false}, apuGo_ = false, apuGen_ = false, ext_ = false, engPump_[kHyd][kEng] = {}, elecRun_[kHyd] = {}, ctrRun_[4] = {}, pumpRun_[6] = {false, false, false, false, false, false}, xfr_[2] = {false, false}, packOn_[2] = {false, false}, cargoOpen_[2] = {true, true}, accuEmpty_ = false, lgDoor_ = false; int src_[4] = {0, 0, 0, 0}, shed_ = 0, packs_ = 0, ir_[3] = {2, 2, 2}, irNav_ = 3, irAtt_ = 3;
    double minH_ = 1e9, cabin_ = 0, cabinRate_ = 0, bat_ = 28, slow_ = 0, lastRa_ = 1e4, phaseT_ = 0, apuOff_ = 0, rep_[11] = {0}, pitT_ = 0, mtcA_ = 0, mtc_ = 0, shT_ = 0, shOn_ = 0, fieldElev_ = 0, stallT_ = 0, ovT_ = 0, caut_ = 0; double raOld_ = 0, closure_ = 0, m2T_ = 0, tadC_ = 0, tadW_ = 0, raSay_[11] = {0}, altMx_ = 0, gsSay_ = 0, tcfT_ = 0; bool m2W_ = false, low_ = false, ga_ = false, gsHard_ = false; float shH_[100] = {0}; int shN_ = 1000000; int prevRed_ = 0, prevAmb_ = 0; bool v1_ = false, vr_ = false, v2500_ = false, retard_ = false, warned_[16] = {false}, mw_ = false, mc_ = false; double lastRaCall_ = 1e9;
    std::vector<double> calls_; bool bankCall_ = false;      /* "BANK ANGLE" is an option of the ground proximity computer that Airbus does not use: autopilot off, flight director gone, attitude protection instead */ Table1 cabSched_; double maxDiff_, apuRate_, imb_, volume_ = 830, packFlow_ = 2.0; std::vector<std::string> cleared_, canc_; double pc_ = 101325, pCov_[3] = {0, 0, 0}, unrT_ = 0, mask_ = 0, hyp_ = 0, noise_ = 0, wind_[3] = {0, 0, 0}, leakT_ = 0; bool holeP_ = false, paxMask_ = false; int clr0_ = 0; Rng rng_;
};
}  // namespace fdm
