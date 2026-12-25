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
    std::vector<double> clmax, vfe, alphaProt, alphaFloor, alphaMax, alphaStall; Table1 clmaxM, protM, maxM, v1R[3] /* V1/VR of the balanced field for each take-off flap setting against weight (t) over available thrust */; std::vector<double> clSp, spW; Table1 spAl; double spMx = 1, cla = 5.05; double S, vmo, mmo, vle, mle, fVls, fVlsTo, fVlsClean, kSb = 0.0022, fF, fS, gdCl, vmca, vmcg, vmcl, kV2, v2Min, dVr, vappAdd, vmcF = 1, warnDeg = 0;   /* warnDeg: angle of attack of the stall warning in alternate and direct law, 0 in normal law */   // vmcF: minimum control speeds follow the square root of the take-off thrust (thin or hot air: less asymmetry to hold)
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
