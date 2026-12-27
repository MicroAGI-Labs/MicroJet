// Airbus-type fly-by-wire: C* load-factor demand with autotrim, roll-rate demand with bank hold, sideslip demand; flight-envelope protections as limits on the rate demand.
// Inner loops are incremental (sensor-based) inversions: surface increment = (wanted - measured angular acceleration) / control power, so no gain schedule per configuration is needed.
#include "ControlLaws.h"
namespace fdm {
double g_elevTest = 99;      // only for tests: a recorded elevator, added to the position at the start, moves the airframe without the control laws
bool g_aoaLaw2000 = false;   // only for the test that flies AAIB 6/2001 again: the software of that time kept the angle with the stick neutral until it was pushed
class AirbusFbw final : public ControlLaw {
public:
    explicit AirbusFbw(const json& c) : direct_(ControlLaw::make("direct", c)) {
        auto& a = c["aero"]; S_ = a["s"]; b_ = a["b"]; mac_ = a["mac"]; cmE_ = a["cm_elevator"]; cmS_ = a["cm_stab"]; flexT_ = a["flex_tail_per_kpa"]; cnR_ = a["cn_rudder"]; clA_ = a["cl_aileron_per_deg"]; ailIn_ = Table1(a["ail_in_eff"]); ailOut_ = Table1(a["ail_out_eff"]); clSp_ = a["cl_roll_spoiler"].get<std::vector<double>>(); cla_ = a["cla"]; clmax_ = a["clmax_1g"].get<std::vector<double>>();
        if (a.contains("cl_spoiler")) { sbLf_ = a["cl_spoiler"].get<std::vector<double>>(); spAl_ = Table1(a["spoiler_alpha"]); const json& u = c["surfaces"]; spMx_ = std::sin((double)u["spoiler_ground"] * kRad); spW_ = u.value("spoiler_weight", std::vector<double>{1.2, 1.2, 1, 1, 0.95, 0.9, 0.75, 0.7}); }
        if (a.contains("cl_zero")) cl0_ = a["cl_zero"].get<std::vector<double>>();
        ap_ = a["alpha_prot"].get<std::vector<double>>(); af_ = a["alpha_floor"].get<std::vector<double>>(); am_ = a["alpha_max"].get<std::vector<double>>(); as_ = a["alpha_stall"].get<std::vector<double>>(); aw_ = a["alpha_warn"].get<std::vector<double>>(); auto m = a["mach"].get<std::vector<double>>(); apM_ = Table1(m, a["alpha_prot_mach"].get<std::vector<double>>()); amM_ = Table1(m, a["alpha_max_mach"].get<std::vector<double>>()); awM_ = Table1(m, a["alpha_warn_mach"].get<std::vector<double>>());
        auto& s = c["surfaces"]; ail_ = s["aileron_max"]; up_ = s["elevator"][0]; dn_ = s["elevator"][1]; rud_ = s["rudder_max"]; rudLim_ = Table1(s["rudder_limit"]); spRoll_ = s["spoiler_roll_max"]; spN_ = Layout(c).spl; spA_ = s.value("spoiler_roll_from", 2); spG_ = s.value("spoiler_gust_from", 3); if (s.contains("spoiler_arm")) { const double w[7] = {1.2, 1.2, 1, 1, 0.95, 0.9, 0.75}; spGang_ = 0; for (int k = spA_; k < spN_; k++) spGang_ += (s.contains("spoiler_weight") ? (double)s["spoiler_weight"][(size_t)k] : w[std::min(k, 6)]) / spN_ * (double)s["spoiler_arm"][(size_t)k]; } lk_ = s.value("outboard_lock_kt", 250.0); laI_ = s.value("alleviation_inboard", 1.0); spOn_ = s["spoiler_roll_onset"]; spK_ = spRoll_ / (0.92 * ail_ - spOn_); spBrk_ = s["speedbrake_max"].get<std::vector<double>>(); gsp_ = std::sin((double)s["spoiler_ground"] * kRad); stabLo_ = s["stab"][0]; stabHi_ = s["stab"][1];
        auto& g = c["gains"]; Kq_ = g["q_bandwidth"]; nzT_ = g["nz_gust_time_constant"]; tNz_ = g["nz_time_constant"]; vCo_ = g["cstar_crossover_mps"]; Ka_ = g["alpha_bandwidth"]; Kp_ = g["p_bandwidth"]; Kphi_ = g["bank_hold"]; Kr_ = g["r_bandwidth"]; Kb_ = g["beta_bandwidth"]; wf_ = g["inversion_filter"]; trimK_ = g["autotrim"]; flS_ = g.value("flare_stick", 18.9); flQ_ = g.value("flare_damping", 1.25); if (g.contains("rotation_rate")) rotT_ = Table1(g["rotation_rate"]); else rotT_ = Table1(std::vector<double>{0, 2.0 / 3, 1}, std::vector<double>{0, 3.4, 3.4}); rotW_ = g.value("rotation_bandwidth", 2.2); rotDir_ = g.value("rotation_direct", false); rotG_ = g.value("rotation_gain", 1.0); rotQ_ = g.value("rotation_damping", 1.0); rotLim_ = g.value("rotation_rate_limit", 4.0); rotTail_ = g.value("tail_protection", true); tBl_ = g.value("blend_time", 2.0); spB_ = c["surfaces"].value("speedbrake_rate", 5.0); bR_ = c["surfaces"].value("sideslip_rate", 2.0);
        auto& l = c["limits"]; nzC_[0] = l["nz_clean"][0]; nzC_[1] = l["nz_clean"][1]; nzF_[0] = l["nz_flaps"][0]; nzF_[1] = l["nz_flaps"][1]; pMax_ = (double)l["roll_rate_dps"] * kRad; phN_ = (double)l["bank_hold_deg"] * kRad; phX_ = (double)l["bank_max_deg"] * kRad; thHi_ = (double)l["pitch_deg"][1] * kRad; thLo_ = (double)l["pitch_deg"][0] * kRad; vmo_ = (double)l["vmo_kt"] * kKt; mmo_ = l["mmo"]; bMax_ = Table1(s["sideslip_limit"]);
        flareFt_ = l["flare_ft"]; flDn_ = l.value("flare_down_deg", 0.0); thTail_ = (double)l["tailstrike_deg"] * kRad; toTrim_ = Table1(s["takeoff_trim"]);
    }
    std::unique_ptr<ControlLaw> clone() const override { return std::make_unique<AirbusFbw>(*this); }
    void reset(const State& s, const Surfaces& f) override {
        qdF_ = pdF_ = rdF_ = gamT_ = 0; gamR_ = s.gamA; eF_ = f.elevL; rF_ = f.rudder; clF_ = 0; nzF1_ = s.nzS; nzD_ = s.nzS - clamp(cla_ * s.qbar * S_ / (s.mass * kG), 1.2, 25) * std::atan2(s.uvwA.z, std::max(s.uvwA.x, 30.0)); phiH_ = s.phi; sx_ = sy_ = 0; stab_ = f.stab; el_ = f.elevL; ground_ = s.wow; blend_ = s.wow ? 0 : 1; flare_ = land_ = false; aProt_ = false; aNeutral_ = 0; bF_ = 0; elLp_ = 0; armFlare_ = false; direct_->reset(s, f); nzCmd_ = 1; hsp_ = false; laf_ = 0; pRef_ = 0; sbF_ = bD_ = 0; sbCl_ = sbQ_ = abT_ = osT_ = sbOk_ = 0; sbIn_ = false;
    }
    void step(double dt, const LawIn& i, SurfaceCmd& c, LawInfo& f) override;

private:
    double rollCl(double a, double q, int cf, double lock, double* sp) const {                                 // rolling-moment coefficient of the aileron/spoiler gang at aileron angle a (deg, >= 0)
        *sp = clamp((a - spOn_) * spK_, 0, spRoll_); double d = std::pow(std::sin(*sp * kRad) / gsp_, 0.9) * spGang_; return clA_ * a * (ailIn_(q) + ailOut_(q) * lock) + clSp_[(size_t)cf] * d;
    }
    double S_, b_, mac_, cmE_, cmS_, flexT_, cnR_, clA_, cla_; double rotW_ = 2.2, rotG_ = 1, rotQ_ = 1, rotLim_ = 4, tBl_ = 2; bool rotDir_ = false, rotTail_ = true; Table1 rotT_, ailIn_, ailOut_, apM_, amM_, awM_, rudLim_, bMax_, toTrim_; std::vector<double> clSp_, clmax_, ap_, af_, am_, as_, aw_, spBrk_;
    double ail_, up_, dn_, rud_, spRoll_, spOn_, spK_, gsp_, stabLo_, stabHi_, Kq_, tNz_, vCo_, Ka_, Kp_, Kphi_, Kr_, Kb_, wf_, trimK_, nzC_[2], nzF_[2], pMax_, phN_, phX_, thHi_, thLo_, vmo_, mmo_, flareFt_, thTail_;
    std::vector<double> cl0_; double flLift(double conf) const { if (cl0_.size() < 6) return 0; const double x = clamp(conf, 0, 5); const size_t n = std::min<size_t>(4, (size_t)x); return lerp(cl0_[n], cl0_[n + 1], x - (double)n) - cl0_[0]; }
    double eT0_ = 99, flS_, flQ_, fl0_ = 0, flDn_ = 0, flB_ = 0, sbF_ = 0, bD_ = 0, spB_, bR_; double qdF_ = 0, pdF_ = 0, rdF_ = 0, eF_ = 0, rF_ = 0, clF_ = 0, nzF1_ = 1, phiH_ = 0, sx_ = 0, sy_ = 0, stab_ = 0, el_ = 0, blend_ = 1, bF_ = 0, elLp_ = 0, aNeutral_ = 0, thM_ = 0, nzCmd_ = 1, laf_ = 0, alF_ = 0, pRef_ = 0; double spGang_ = 0.743, nzD_ = 0, nzT_ = 1.0, gamT_ = 0, gamR_ = 0; bool ground_ = true, flare_ = false, land_ = false, aProt_ = false, armFlare_ = false, hsp_ = false, osb_ = false, trimMan_ = false, sbIn_ = false; double abT_ = 0, osT_ = 0, sbOk_ = 0, sbCl_ = 0, sbQ_ = 0, spMx_ = 1; std::vector<double> sbLf_, spW_; Table1 spAl_;
    LawPtr direct_; int spN_ = 7, spA_ = 2, spG_ = 3; double lk_ = 250, laI_ = 1;      // spoilers per side, first one used for roll, first one used to relieve the wing; the outer ailerons are held at neutral above lk_ kt
};
void AirbusFbw::step(double dt, const LawIn& i, SurfaceCmd& c, LawInfo& f) {
    const State& s = i.s; const Surfaces& u = i.surf; const int cf = (int)std::lround(clamp(u.conf, 0, 5)); const double V = std::max(s.tas, 45.0), q = std::max(s.qbar, 700.0), kt = s.cas / kKt, ra = s.ra / kFt; const bool normal = i.degrade == 0, clean = u.conf < 0.99;
    // ---- protection angles for this configuration / Mach
    auto at = [&](const std::vector<double>& v) { int k = std::min(4, (int)u.conf); return lerp(v[(size_t)k], v[(size_t)k + 1], clamp(u.conf - k, 0, 1)); }; double wC = clamp(1 - u.conf, 0, 1);
    double aP = lerp(at(ap_), apM_(s.mach), wC), aM = lerp(at(am_), amM_(s.mach), wC), aF = lerp(at(af_), lerp(apM_(s.mach), amM_(s.mach), 0.45), wC); f.alphaProtDeg = aP; f.alphaMaxDeg = aM; f.alphaFloorDeg = aF; f.alphaStallDeg = lerp(at(as_), amM_(s.mach) + 0.6, wC); f.alphaWarnDeg = i.degrade == 0 ? f.alphaStallDeg + 0.5 : lerp(at(aw_), awM_(s.mach), wC); double al = s.alpha * kDeg;
    // synchronous filters of measured angular accelerations and of the control moments that produced them
    double lp = 1 - std::exp(-wf_ * dt); qdF_ += (s.qdot - qdF_) * lp; pdF_ += (s.pdot - pdF_) * lp; rdF_ += (s.rdot - rdF_) * lp; eF_ += (u.elevL - eF_) * lp; rF_ += (u.rudder - rF_) * lp;
    double lock = 1 - smooth(kt, lk_ - 15, lk_ + 15); { double a = 0.5 * (u.ailLI - u.ailRI), o = 0.5 * (u.ailLO - u.ailRO), sp = 0; for (size_t k = (size_t)spA_; k < (size_t)spN_; k++) sp += (std::pow(std::max(0.0, std::sin(u.spR[k] * kRad)) / gsp_, 0.9) - std::pow(std::max(0.0, std::sin(u.spL[k] * kRad)) / gsp_, 0.9)) * 1.0402 / spN_; double cl = clA_ * (a * ailIn_(q) + o * ailOut_(q)) + clSp_[(size_t)cf] * sp; clF_ += (cl - clF_) * lp; }
    // load factor: fast part from the inertial angle of attack, slow part from the accelerometer, so that gusts do not drive the pitch law
    { const double nzM = clamp(cla_ * s.qbar * S_ / (s.mass * kG), 1.2, 25) * (std::atan2(s.uvwA.z, std::max(s.uvwA.x, 30.0)) + (sbCl_ + flLift(u.conf)) / cla_)      /* with the lift that speedbrakes take and flaps give; else their movement looks like a change of load factor */; nzD_ = ground_ ? s.nzS - nzM : lag(nzD_, s.nzS - nzM, nzT_, dt); nzF1_ = lag(nzF1_, nzM + nzD_, 0.06, dt); } bF_ = lag(bF_, s.beta, 0.12, dt); sx_ = lag(sx_, i.in.pitch, 0.09, dt); sy_ = lag(sy_, i.in.roll, 0.07, dt);
    if (i.degrade >= 2) { direct_->step(dt, i, c, f); el_ = c.elev; stab_ = c.stab; return; }
    // ---- mode logic
    const bool gWas = ground_; bool wow = s.wowL || s.wowR; if (wow) ground_ = true; else if (s.airTime > 0.15) ground_ = false; if (ground_) blend_ = std::max(0.0, blend_ - dt / 0.6); else blend_ = std::min(1.0, blend_ + dt / tBl_); if (ra > 100) armFlare_ = true;
    if (!flare_ && armFlare_ && !i.g.ap && !ground_ && ra < flareFt_ && s.vs < 1.0 && i.in.tla[0] < 0.9 && i.leverConf >= 2) flare_ = true; if (flare_ && (ra > flareFt_ * 2 || i.g.ap || ground_ || i.in.tla[0] > 0.9)) { flare_ = false; if (ground_) armFlare_ = false; }
    // landing by hand: the direct law of the flare stays through the touchdown and a bounce; the law for the take-off rotation comes only with take-off thrust (flight recorder data of G-XWBC, 9 to 17 s, see SOURCES.md)
    if (!gWas && ground_ && !i.g.ap && i.in.tla[0] < 0.8) land_ = true; if (land_ && (i.in.tla[0] > 0.8 || i.g.ap || ra > flareFt_ * 2 || (ground_ && s.wowNose && s.gs < 30))) land_ = false;
    f.law = normal ? "NORMAL" : "ALTN"; f.phase = ground_ ? "GROUND" : flare_ || land_ ? "FLARE" : "FLIGHT";
    // ---- pitch demand -> q_ref
    const double cph = std::cos(s.phi), cth = std::cos(s.theta), cg = s.gEff * (cth * cph * std::cos(s.alpha) + std::sin(s.theta) * std::sin(s.alpha)), sp = sgn(sx_) * (0.45 * std::fabs(sx_) + 0.55 * sx_ * sx_); double nzHi = clean ? nzC_[1] : nzF_[1], nzLo = clean ? nzC_[0] : nzF_[0];
    double phC = std::min(std::fabs(s.phi + 0.45 * s.p), phN_), base = s.gEff * std::cos(s.gamA) / std::cos(phC);
    double nzc = i.g.ap ? i.g.nzCmd : base + (sp > 0 ? (nzHi - base) * sp : (base - nzLo) * sp);
    if (i.g.ap || std::fabs(sx_) > 0.015 || ground_ || flare_ || aProt_ || hsp_ || std::fabs(s.phi) > phN_ + 2 * kRad) gamT_ = 0; else { gamT_ += dt; if (gamT_ < 0.8 || (gamT_ < 4 && std::fabs(nzF1_ - base) > 0.04)) gamR_ = s.gamA; else nzc += clamp(0.10 * V / kG * (gamR_ - s.gamA), -0.04, 0.04); }   // stick neutral: flight path captured and held
    double over = std::max((s.cas - vmo_) / kKt - 4, (s.mach - mmo_ - 0.007) * 550); osT_ = over > 0 ? osT_ + dt : 0; hsp_ = normal && !ground_ && over > 0 && (!i.g.ap || osT_ > 0.8 || over > 5);   /* a gust of less than a second does not throw the autopilot off (E) */ if (hsp_) nzc = std::max(nzc, base + clamp(0.055 * (over - 8), -0.6, 0.75)); f.highSpeedProt = hsp_; nzc = clamp(nzc, nzLo, nzHi); nzCmd_ = lag(nzCmd_, nzc, i.g.ap ? 0.12 : 0.18, dt);
    double nzAl = clamp(cla_ * s.qbar * S_ / (s.mass * kG), 1.2, 25), Kn = i.g.ap ? clamp(V / (kG * nzAl * tNz_) - 1, 0.2, 3.0) : clamp(V / vCo_, 0.4, 1.0), gV = kG / V; double qr = gV * (nzCmd_ - cg) + Kn * gV * (nzCmd_ - nzF1_) + clamp(-2 * nzF1_ / nzAl * s.vdot / V, -0.03, 0.03) + (ground_ ? 0 : sbQ_);   // last term: angle-of-attack rate needed to keep nz while the speed changes
    double aRate = s.q - gV * (nzF1_ - cg); alF_ = lag(alF_, aRate, 0.2, dt);
    if (normal && !ground_) {
        double qa = gV * (nzF1_ - cg); bool above = al > aP + (i.g.ap ? 1.0 : -0.2 * (1 - smooth(s.mach, 0.5, 0.7))) && kt > 40;   /* slow: a little early, so that it is caught without overshoot; at cruise Mach, where 0.2 deg are 4 % of the lift, when the angle is reached (AAIB 6/2001, TC-JDN) */   /* with the autopilot on the protection takes over a degree later and after half a second: a gust alone does not throw it off (E) */ abT_ = above ? abT_ + dt : 0; if (i.g.ap && abT_ < 0.5) above = false;
        if (!aProt_ && above && (alF_ > -0.02) && ra > 50) aProt_ = true; if (aProt_) { if (sx_ < -0.5 || (sx_ < 0.02 && al < aP - 1.0 && !g_aoaLaw2000)) aNeutral_ += dt; else aNeutral_ = 0; if (aNeutral_ > (sx_ < -0.5 ? 0.1 : 0.6) || ra < 20) aProt_ = false; } else aNeutral_ = 0;
        double aT = (aP + clamp(sx_, 0, 1) * (aM - aP)) * kRad, aLead = s.alpha + 0.18 * alF_, lim = qa + Ka_ * (aT - aLead); if (aProt_) qr = g_aoaLaw2000 && sx_ > -0.02 ? lim : std::min(qr, lim); else qr = std::min(qr, qa + Ka_ * 1.3 * (aM * kRad - aLead));
        double hi = (clean || i.leverConf < 4 ? thHi_ : thHi_ - 5 * kRad), lo = thLo_; qr = clamp(qr, 1.0 * (lo - s.theta) / std::max(cph, 0.4), std::max(1.0 * (hi - s.theta) / std::max(cph, 0.4), -0.1)); f.alphaFloor = al > aF && ra > 100 && s.mach < 0.60;
    } else { aProt_ = false; f.alphaFloor = false; }
    f.alphaProt = aProt_;
    if (i.g.ap && i.g.flare) qr = std::min(qr, 1.2 * (thTail_ - 0.8 * kRad - s.theta));                       // autoland: a firmer touchdown rather than a tail strike
    const double ft = clamp(1 + flexT_ * s.qbar / 1000, 0.4, 1), Me = q * S_ * mac_ * cmE_ * ft / s.Iyy * kRad;            // rad/s^2 per degree of elevator
    double e, qd;
    if (land_ && !(ground_ && s.wowNose)) {
        const double k = ground_ ? clamp((s.wowTime - 5) / 5, 0, 1) : 0;                                              // from 5 s after the touchdown the ground law with its full elevator travel comes in (A330 Taipei 2016: 12 degrees for full stick at first, 30 after 10 s)
        double x = (1 - k) * (fl0_ + flB_) - lerp(flS_, std::max(flS_, up_ * (rotDir_ ? rotG_ : 1.0)), k) * sx_ + flQ_ * s.q * kDeg;
        if (!ground_ && normal) x = std::max(x, eF_ - (Kq_ * (gV * (nzF1_ - cg) + Ka_ * (aM * kRad - s.alpha) - s.q) - qdF_) / Me);
        el_ = clamp(clamp(x, -up_, dn_), u.elevL - 0.35 * 30, u.elevL + 0.35 * 30); e = el_;
    } else if (blend_ < 1 && (ground_ || ra < 60)) {                                                                    // rotation / derotation law
        double qg; bool noseUp = !s.wowNose; if (ground_ && !noseUp) {
            double tgt = -(sx_ > 0 ? up_ * (rotDir_ ? rotG_ : 1.0) : dn_) * sx_ * (sx_ > 0 ? 1.0 : 0.6); if (i.g.rollout) tgt = 2; el_ = seek(el_, tgt, sx_ > 0.05 && kt > 90 ? 16 : 30, dt); e = el_; qdF_ = s.qdot; eF_ = u.elevL;
        } else {
            double tl = thTail_ + clamp(ra + 1.7, 0, 60) * 0.8 * kRad, stk = i.g.ap ? 0 : sx_;
            if (ground_) { qg = stk > 0.03 ? rotT_(stk) * kRad : stk < -0.03 ? 3.0 * kRad * stk - 0.5 * kRad : s.gs > 20 ? -clamp(0.45 * (s.theta + 0.5 * kRad), 0.5 * kRad, 1.7 * kRad) : -1.5 * kRad; if (i.g.rollout) qg = -clamp(0.4 * (s.theta + 0.5 * kRad), 0.4 * kRad, 1.4 * kRad); qg = std::min(qg, 1.4 * (tl - s.theta)); }
            else { double qrot = stk > 0.03 ? rotT_(stk) * kRad * 0.88 : qr; qg = lerp(qrot, qr, blend_); qg = std::min(qg, 1.4 * (tl - s.theta)); }
            qd = rotW_ * (qg - s.q); el_ = clamp(eF_ - (qd - qdF_) / Me, -up_, dn_);
            if (rotDir_ && !i.g.ap && (stk > 0.03 || (!ground_ && !i.g.flare))) {                                  // A330ceo, A340-200/-300: the stick moves the elevator directly; the pitch rate is only damped and limited, the A340-300 also keeps the tail off the ground up to 3/4 stick (Airbus Safety First, "A focus on the takeoff rotation")
                double x = -(stk > 0 ? up_ : dn_) * rotG_ * stk + rotQ_ * s.q * kDeg + 6 * std::max(0.0, s.q * kDeg - rotLim_); if (rotTail_ && stk < 0.75) x = std::max(x, eF_ - (rotW_ * (std::min(1.4 * (tl - s.theta), 0.2) - s.q) - qdF_) / Me);
                const double y = clamp(eF_ - (Kq_ * (clamp(qr, -0.25, 0.25) - s.q) - qdF_) / Me, -up_, dn_); el_ = clamp(lerp(x, y, ground_ ? 0.0 : blend_), -up_, dn_);
            } el_ = clamp(el_, u.elevL - 0.35 * 30, u.elevL + 0.35 * 30); e = el_;
        }
    } else if (flare_) {                                                                                          // flare: stick to elevator almost directly, damped by the pitch rate (identified from the flight recorder data of G-XWBC, see SOURCES.md)
        flB_ = seek(flB_, ra < 50 && normal ? flDn_ : 0, flDn_ / 4, dt);                                            // A330, A340, A380: a slight nose-down order from 50 ft; small, because the recorder of the A330 (Taipei 2016) shows no more than 0.3 degrees of it
        double x = fl0_ + flB_ - flS_ * sx_ + flQ_ * s.q * kDeg; if (normal) { double lim = eF_ - (Kq_ * (gV * (nzF1_ - cg) + Ka_ * (aM * kRad - s.alpha) - s.q) - qdF_) / Me; x = std::max(x, lim); }   // not beyond the maximum angle of attack
        el_ = clamp(x, -up_, dn_); e = el_;
    } else { qd = Kq_ * (clamp(qr, -0.25, 0.25) - s.q); el_ = clamp(eF_ - (qd - qdF_) / Me, -up_, dn_); e = el_; }
    if (!flare_ && !land_) flB_ = 0, fl0_ = lag(fl0_, u.elevL + flS_ * sx_, 1.0, dt);                                                 // elevator that belongs to a centred stick
    // ---- autotrim (stabiliser follows the elevator), frozen in flare, protections, high load factor and on the ground
    elLp_ = lag(elLp_, u.elevL, 0.8, dt); bool frz = ground_ || flare_ || land_ || (i.g.ap && i.g.flare) || (ra < 50 && s.airTime > 20) || s.nzS > 1.25 || s.nzS < 0.5 || blend_ < 1;
    if (!frz) { double r = clamp(-trimK_ * elLp_ * cmE_ / cmS_, -0.35, 0.35); if (aProt_) r = std::min(r, 0.0); if (hsp_) r = std::max(r, 0.0); stab_ = clamp(stab_ + r * dt, stabLo_, stabHi_); } else if (ground_ && s.gs < 30 && s.wowTime > 5 && i.in.pitchTrim != 0) { stab_ = clamp(stab_ + i.in.pitchTrim * 0.45 * dt, stabLo_, stabHi_); trimMan_ = true; } else if (ground_ && s.gs < 30 && s.wowTime > 5 && !trimMan_) stab_ = seek(stab_, toTrim_(s.cgPct), 0.4, dt);
    if (!ground_) trimMan_ = false; if (g_elevTest < 90) { if (eT0_ > 90) eT0_ = u.elevL; e = el_ = clamp(eT0_ + g_elevTest, -up_, dn_); } c.elev = e; c.stab = stab_;
    // ---- roll
    double phi = s.phi, pr; const double hold = phN_, mx = !normal ? 180 * kRad : aProt_ ? 45 * kRad : hsp_ ? 40 * kRad : phX_; double st = sgn(sy_) * (0.5 * std::fabs(sy_) + 0.5 * sy_ * sy_);
    if (i.g.ap) { pr = clamp(0.95 * (i.g.phiCmd - phi), -7 * kRad, 7 * kRad); phiH_ = phi; }
    else if (std::fabs(sy_) > 0.02) { pr = st * pMax_; phiH_ = phi + s.p * 0.6; if (normal) { const double ld = phi + 0.4 * s.p; pr = clamp(pr, -mx - ld, mx - ld); } }
    else { if (normal) phiH_ = clamp(phiH_, -(hsp_ || aProt_ ? 0.0 : hold), hsp_ || aProt_ ? 0.0 : hold); pr = clamp(Kphi_ * (phiH_ - phi), -7.5 * kRad, 7.5 * kRad); }
    f.bankProt = normal && std::fabs(phi) > hold + 1 * kRad; if (hsp_ && std::fabs(sy_) <= 0.02) phiH_ = lag(phiH_, 0, 4, dt);
    pRef_ = lag(pRef_, pr, 0.15, dt); double ac;
    if (ground_) { ac = i.g.ap ? 0 : sy_ * ail_; if (i.g.ap || !s.wowL || !s.wowR) { double cl = clF_ + s.Ixx * (1.8 * ((i.g.ap ? 0.8 * (0 - phi) : pRef_) - s.p) - pdF_) / (q * S_ * b_); double lo = 0, hi = ail_, sp2; for (int k = 0; k < 14; k++) { double m = 0.5 * (lo + hi); (rollCl(m, q, cf, lock, &sp2) < std::fabs(cl) ? lo : hi) = m; } ac = sgn(cl) * 0.5 * (lo + hi); } phiH_ = phi; }
    else { double cl = clF_ + s.Ixx * (Kp_ * (pRef_ - s.p) - pdF_) / (q * S_ * b_), lo = 0, hi = ail_, sp2; for (int k = 0; k < 14; k++) { double m = 0.5 * (lo + hi); (rollCl(m, q, cf, lock, &sp2) < std::fabs(cl) ? lo : hi) = m; } ac = sgn(cl) * 0.5 * (lo + hi); }
    double spR = clamp((std::fabs(ac) - spOn_) * spK_, 0, spRoll_); laf_ = lag(laf_, clean && !ground_ ? clamp((s.nz - 1.7) * 14, 0, 12) : 0, 0.1, dt); double dr = u.ailDroop - laf_, di = u.ailDroop - laf_ * laI_;
    c.ailLI = di + ac; c.ailRI = di - ac; c.ailLO = dr + ac * lock; c.ailRO = dr - ac * lock;
    if (!clean || ground_ || !normal || s.cas < vmo_) osb_ = false; else if (s.cas > vmo_ + 5 * kKt && i.in.pitch > -0.5) osb_ = true;      // the speedbrakes come out by themselves at VMO + 5 (Airbus Safety First), not with the stick well forward; back in below VMO
    double lever = osb_ ? 1.0 : i.in.speedbrake, sb = 0; { const bool inh = !ground_ && (aProt_ || f.alphaFloor || (i.g.ap && normal && al + 30 * std::max(0.0, alF_) > aP + 0.4 && kt > 40) || (i.in.tlaMin() > 0.9 && !osb_)); if (inh && lever > 0.02) { sbIn_ = true; } if (ground_) sbIn_ = false; sbOk_ = sbIn_ && !inh && i.in.speedbrake < 0.02 && !osb_ ? sbOk_ + dt : 0; if (sbOk_ > 5) sbIn_ = false; f.sbInhibit = sbIn_; }      // they go in by themselves near the angle-of-attack protection or with full thrust and stay in until the lever has been put back (E: for 5 s)
    sb = ground_ ? lever * spBrk_[0] : sbIn_ ? 0 : lever * spBrk_[(size_t)cf] * (1 - 0.35 * smooth(kt, 260, 330));
    { double r = ground_ ? 60 : sbIn_ ? 20 : spB_; sbF_ = clamp(sb, sbF_ - r * dt, sbF_ + r * dt); sb = sbF_; }
    if (!sbLf_.empty()) { double k = 0; for (int n = 0; n < spN_; n++) k += (n < (int)spW_.size() ? spW_[(size_t)n] : 0.7) / spN_; const double L = sbLf_[(size_t)cf] * k * std::pow(std::max(0.0, std::sin(sb * kRad)) / spMx_, 0.85) * spAl_(al); sbQ_ = ground_ || !normal ? 0 : lag(sbQ_, clamp(-(L - sbCl_) / dt / cla_, -0.05, 0.05), 0.15, dt); sbCl_ = L; }      // the lift the moving speedbrakes give or take is met with the angle of attack at once, not only when the height has changed                       // the lever moves the panels slowly in flight, about 5 deg/s (flight recorder of F-HTYO)
    for (int n = 0; n < spN_; n++) { const size_t k = (size_t)n; double o = n < spA_ ? 0 : 1, l = sb + (ac < 0 ? o * spR : 0), r = sb + (ac > 0 ? o * spR : 0); double ex = std::max(0.0, std::max(l, r) - 45); c.spL[k] = std::max(0.0, l - ex) + (laf_ > 6 && n >= spG_ ? laf_ - 6 : 0); c.spR[k] = std::max(0.0, r - ex) + (laf_ > 6 && n >= spG_ ? laf_ - 6 : 0); }
    // ---- yaw: sideslip demand, turn coordination, damping
    double rl = std::min(rud_, rudLim_(kt)), yw = i.in.yaw;
    if (i.g.rollout && ground_) c.rudder = clamp(i.g.rudderCmd * rl, -rl, rl);
    else if (ground_ && s.wowNose) c.rudder = clamp(yw * rl - clamp(0.8 * s.r * kDeg, -4, 4) * smooth(kt, 60, 100), -rl, rl);
    else {
        { double w = -yw * bMax_(kt) * kRad; bD_ = ground_ ? bF_ : clamp(w, bD_ - bR_ * kRad * dt, bD_ + bR_ * kRad * dt); } double bc = i.g.ap ? i.g.betaCmd : bD_, rr = gV * std::sin(phi) * cth + clamp(s.p * s.alpha, -0.05, 0.05) + Kb_ * (bF_ - bc); if (ground_) rr = yw * 5 * kRad;   // main wheels only: heading hold
        rr = clamp(rr, -0.16, 0.16); double Nr = q * S_ * b_ * cnR_ * ft / s.Izz * kRad; c.rudder = clamp(rF_ + (Kr_ * (rr - s.r) - rdF_) / Nr, -rl, rl);
    }
}
std::unique_ptr<ControlLaw> makeAirbusFbw(const json& j) { return std::make_unique<AirbusFbw>(j); }
}  // namespace fdm
