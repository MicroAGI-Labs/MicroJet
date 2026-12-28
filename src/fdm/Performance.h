#pragma once
// Characteristic speeds from weight / configuration / altitude (stall-speed based, data in fdm.json "speeds") and the turbulence + wing-bending models.
#include "Engine.h"
#include "State.h"
namespace fdm {
class SpeedModel {
public:
    explicit SpeedModel(const json& cfg);
    double vs1g(double mass, int conf, double pAlt) const;                             // m/s CAS
    void step(double dt, const State&, const Surfaces&, int leverConf, bool gearDown, bool takeoffPhase, double windHead, Speeds&) const;
    void takeoff(double mass, int conf, double pAlt, double rwySlope, bool wet, Speeds&) const;
    double greenDot(double mass, double pAlt) const;
    double spoilerLift(const State&, const Surfaces&, int conf) const;                 // lift coefficient lost to the speedbrakes at a small angle of attack
    // Boeing: speeds hang on VREF of one landing flap position
    bool bo = false; int det = 0, ldgDet = 0, refDet = 0, manF = 3; double vrefK = 1.23; std::vector<double> levConf, vfeLev, manAdd, manHeavyM, manHeavyV; /* what the manoeuvring speeds of flaps up to the last take-off position gain with the weight (kg, m/s) */ std::vector<int> toDet, ldDet; double vs1gAt(double mass, double conf, double pAlt) const { const int k = std::min(4, (int)conf); return lerp(vs1g(mass, k, pAlt), vs1g(mass, k + 1, pAlt), clamp(conf - k, 0, 1)); } std::vector<double> clRef; /* lift the published speeds are built on, where the wing can do more (long fuselage: speeds are raised for tail clearance) */ double vsRef(double mass, double conf, double pAlt) const { if (clRef.size() < 6) return vs1gAt(mass, conf, pAlt); const int k = std::min(4, (int)conf); auto v = [&](int i) { return vs1g(mass, i, pAlt) * std::sqrt(clmax[(size_t)i] / clRef[(size_t)i]); }; return lerp(v(k), v(k + 1), clamp(conf - k, 0, 1)); } void stepBoeing(double dt, const State&, const Surfaces&, bool gearDown, double windHead, Speeds&) const;
    std::vector<double> lc0, lcS, lcX, lcR; Table1 lcM[4], warnM; double wingLift(double al, double conf, double M) const;      // Boeing: lift of the wing as in the flight model file (lift at zero angle, slope, highest lift, rounding of the peak; clean against Mach number)
    std::vector<double> clmax, vfe, alphaProt, alphaFloor, alphaMax, alphaStall; Table1 v2W, dVrW /* V2 / VS1g and V2 - VR (kt) against weight (t) over available thrust; empty: one number for all weights */, clmaxM, protM, maxM, v1R[3] /* V1/VR of the balanced field for each take-off flap setting against weight (t) over available thrust */; std::vector<double> clSp, spW; Table1 spAl; double spMx = 1, cla = 5.05; double S, vmo, mmo, vle, mle, fVls, fVlsTo, fVlsClean, kSb = 0.0022, fF, fS, gdCl, gdAlt = 0 /* m/s per m above FL200 */, vmca, vmcg, vmcl, kV2, v2Min, dVr, dVrL, vappAdd, vmcF = 1, fF2 = 0, fF3 = 0, fSa = 0, warnDeg = 0; bool ldg3 = false; /* landing with CONF 3 selected on the approach page */ bool dep = false; /* taking off or going around, until the flaps are in: F and S of the climb, else those of the approach */    /* warnDeg: angle of attack of the stall warning in alternate and direct law, 0 in normal law */   // vmcF: minimum control speeds follow the square root of the take-off thrust (thin or hot air: less asymmetry to hold)
};
class Turbulence {
public:
    void reset(uint64_t seed) { r_.seed(seed); u_ = v_ = w_ = p_ = wF_ = vF_ = uS = vS = wS = 0; pG = qG = rG = 0; }
    void step(double dt, double sev, double agl, double tas);
    double u() const { return uS; } double v() const { return vS; } double w() const { return wS; }
    double pG = 0, qG = 0, rG = 0, span = 64.75;                                                     // rad/s gust angular rates
private:
    Rng r_; double u_ = 0, v_ = 0, w_ = 0, p_ = 0, wF_ = 0, vF_ = 0, uS = 0, vS = 0, wS = 0;
};
class WingFlex {                                                                       // first two bending modes per wing, tip deflection in metres (+ up)
public:
    explicit WingFlex(const json& c) : k_(c["lift_gain"]), f_(c["fuel_relief"]), o_(c["offset"]), w1_(c["omega1"]), z1_(c["zeta1"]), w2_(c["omega2"]), z2_(c["zeta2"]), a2_(c["mode2_gain"]) {}
    void damping(double k) { zk_ = k; }                                                    // turbulence damping of the flight controls: 1 on, less when it is off
    void init(double liftG, double fuelFracL, double fuelFracR, double nz) { for (int i = 0; i < 2; i++) { x_[i] = stat(liftG, i ? fuelFracR : fuelFracL, nz); v_[i] = y_[i] = yv_[i] = 0; } }
    void step(double dt, double liftL, double liftR, double fuelL, double fuelR, double nz);
    double tip(int i) const { return x_[i] + y_[i]; }
private:
    double stat(double L, double f, double nz) const { return o_ + k_ * L - f_ * f * nz; }
    double k_, f_, o_, w1_, z1_, w2_, z2_, a2_, zk_ = 1, x_[2] = {0, 0}, v_[2] = {0, 0}, y_[2] = {0, 0}, yv_[2] = {0, 0};
};
}  // namespace fdm
