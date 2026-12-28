#pragma once
// Three-spool turbofan: corrected fan map (flow, pressure ratio) + nozzle/ram momentum gives thrust at any Mach/altitude/power, including idle,
// windmilling and reverse; core acceleration schedule gives the transient; fuel flow comes from jet power and a Mach-corrected thermal efficiency line.
#include "State.h"
namespace fdm {
struct EngineAmb { double p, T, mach, tas, qbar, pAlt, isaDev, antiIce = 0; };       // antiIce: corrected N1 that the air taken for the anti-ice costs
struct EngineCmd { bool master = false, starter = false, fuelAvail = true; double n1c = 0.23; double rev = 0; bool flightIdle = false, approachIdle = false, ignite = true /* a spark is there */, early = false /* fuel as soon as the lever moves, also below light-off speed */; };
class EngineDeck {
public:
    explicit EngineDeck(const json&);
    struct Perf { double net, gross, W, Vj, ff, ptc; };
    Perf perf(double n1c, const EngineAmb&) const;
    double netThrust(double n1c, const EngineAmb& a) const { return perf(n1c, a).net; }
    double n1cForThrust(double F, const EngineAmb&) const;
    enum Rating { TOGA, MCT, CLB };
    double rating(Rating, const EngineAmb&) const;                                    // corrected N1 limit
    double idle(const EngineAmb&, bool flight, bool approach) const;
    Table1 eprT;                                                                      // pressure ratio on the gauge against corrected fan speed ("epr"); without one the pressure ratio of the fan
    Table1 wc, fpr, ffPj, n2c, n3c, egt, toga, mct, clb, idleFlt, idleApp, accel, decel;
    double togaMach = 0, jetHeat = 1, n1Red = 0, fanRunDown = 125;   /* %N1 s: LP rotor 800 kg m2 (E) at 2400 rpm holds 25 MJ, the fan takes 37 MW */
    double n1Ref, ffMach, cdaWm, revGross, idleGnd, flat, tempSlope, revTime, cv, etaFan, staticToga = 374500, maxRevN1c = 0.72, n1Scale = 1;            // n1Scale: N1 in per cent of the manual for 1 % of this map
    double idleRam = 0; std::vector<double> n1Droop; double gauge(double n, double M) const { return n1Droop.size() < 6 ? n1Scale : n1Scale * (1 - n1Droop[0] * clamp((M - n1Droop[1]) / (n1Droop[2] - n1Droop[1]), 0, 1) - n1Droop[3] * smooth(n, n1Droop[4], n1Droop[5])); }      // n1Droop: in flight and at high power the fan of the manual turns slower for the same thrust: share, from and to Mach number, share, from and to corrected speed
    int spools = 3; std::string param = "thr"; json limits; double inletFlow = 1;                                      // what the display shows (thr, tpr, epr, n1), limits of the type certificate
    double n3Idle, n3Light, n3Starter, starterRate, lightRate;
};
class Engine {
public:
    Engine() = default; Engine(const EngineDeck& d) : d_(&d) {}
    void init(bool running, const EngineAmb&, bool flight);
    void step(double dt, const EngineCmd&, const EngineAmb&);
    void seedPower(double n1c, const EngineAmb&);
    EngineOut out;
    double n1c() const { return n1c_; }
    double core() const { return x_; }
    bool failed = false;
    struct Fault { double loss = 0, vib = 0, oilLeak = 0, surge = 0; bool seize = false, off = false; double ice = 0, iceLoss = 0, block = 0; } fault;   // thrust loss 0..1, unbalance (units of the VIB gauge at full speed), oil leak (quarts/min), surge tendency 0..1, locked rotor, torn off
    double oilQ = 22;
    void flameOut() { if (ph_ == Run) ph_ = Off; }                                     // the fuel stays on: the igniters light it again by themselves
    int phase() const { return ph_; }
private:
    enum { Off, Crank, Light, Run };
    const EngineDeck* d_ = nullptr;
    int ph_ = Off; double x_ = 0, n1c_ = 0, n3_ = 0, n2_ = 0, n1_ = 0, egt_ = 15, tLight_ = 0, wet_ = 0 /* s of unburnt fuel */, hot_ = 0 /* K too much at light-up */, oilT_ = 15, dry_ = 0, pop_ = 0, popAge_ = 9; Rng rng_;
};
}  // namespace fdm
