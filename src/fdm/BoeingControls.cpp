// Flight controls of the Boeing family. Two kinds, chosen in fdm.json "boeing" / "kind":
//   cable (727, 737, 747-400, 757, 767): the yoke moves the surfaces through cables, power units and a feel unit. Nothing holds an attitude, nothing keeps the pilot from stalling or from flying too fast;
//     the aircraft flies at the speed the stabiliser is trimmed for. Helpers that exist: yaw damper, Mach trim, speed trim (737), stick shaker, rudder ratio.
//   cstar (777, 787): C*U: the yoke asks for load factor, and the aircraft comes back to the speed selected with the trim switches ("trim reference speed"). Envelope protection by force, so the pilot can always overrule it:
//     in a simulator without force feedback the forces become an offset that the yoke has to overcome.
// The autopilot path (load factor and bank demands of the guidance) is common to both. Inner loops are incremental inversions as in AirbusFbw.cpp.
#include "ControlLaws.h"
namespace fdm {
class BoeingLaw final : public ControlLaw {
public:
    explicit BoeingLaw(const json& c) {
        auto& a = c["aero"]; S_ = a["s"]; b_ = a["b"]; mac_ = a["mac"]; cmE_ = a["cm_elevator"]; cmS_ = a["cm_stab"]; flexT_ = a["flex_tail_per_kpa"]; cnR_ = a["cn_rudder"]; clA_ = a["cl_aileron_per_deg"]; ailIn_ = Table1(a["ail_in_eff"]); ailOut_ = Table1(a["ail_out_eff"]); clSp_ = a["cl_roll_spoiler"].get<std::vector<double>>(); cla_ = a["cla"];
        if (a.contains("cl_spoiler")) { sbLf_ = a["cl_spoiler"].get<std::vector<double>>(); spAl_ = Table1(a["spoiler_alpha"]); const json& u = c["surfaces"]; spMx_ = std::sin((double)u["spoiler_ground"] * kRad); spW_ = u.value("spoiler_weight", std::vector<double>{1.2, 1.2, 1, 1, 0.95, 0.9, 0.75, 0.7}); }
        if (a.contains("cl_zero")) cl0_ = a["cl_zero"].get<std::vector<double>>();
        am_ = a["alpha_max"].get<std::vector<double>>(); as_ = a["alpha_stall"].get<std::vector<double>>(); aw_ = a["alpha_warn"].get<std::vector<double>>(); const auto m = a["mach"].get<std::vector<double>>(); amM_ = Table1(m, a["alpha_max_mach"].get<std::vector<double>>()); awM_ = Table1(m, a["alpha_warn_mach"].get<std::vector<double>>());
        auto& s = c["surfaces"]; ail_ = s["aileron_max"]; up_ = s["elevator"][0]; dn_ = s["elevator"][1]; rud_ = s["rudder_max"]; rudLim_ = Table1(s["rudder_limit"]); spRoll_ = s["spoiler_roll_max"]; spN_ = Layout(c).spl; spA_ = s.value("spoiler_roll_from", 2); spOn_ = s["spoiler_roll_onset"]; spK_ = spRoll_ / std::max(1.0, 0.95 * ail_ - spOn_); gsp_ = std::sin((double)s["spoiler_ground"] * kRad); stabLo_ = s["stab"][0]; stabHi_ = s["stab"][1]; spBrk_ = s["speedbrake_max"].get<std::vector<double>>(); spB_ = s.value("speedbrake_rate", 12.0);
        for (int k = 0; k < kSpl; k++) rollSp_[k] = k >= spA_ && k < spN_, brkSp_[k] = k < spN_; if (s.contains("spoiler_roll")) for (int k = 0; k < spN_; k++) rollSp_[k] = (int)s["spoiler_roll"][(size_t)k] != 0; if (s.contains("spoiler_flight")) for (int k = 0; k < spN_; k++) brkSp_[k] = (int)s["spoiler_flight"][(size_t)k] != 0;
        spGang_ = 0; if (s.contains("spoiler_arm")) for (int k = 0; k < spN_; k++) if (rollSp_[k]) spGang_ += (s.contains("spoiler_weight") ? (double)s["spoiler_weight"][(size_t)k] : 1.0) / spN_ * (double)s["spoiler_arm"][(size_t)k]; lk_ = s.value("outboard_lock_kt", 0.0); lkF_ = s.value("outboard_lock_flaps", true); lkM_ = s.value("outboard_lock_mach", std::vector<double>{});
        if (s.contains("spoiler_lock")) for (int k = 0; k < spN_; k++) if ((int)s["spoiler_lock"][(size_t)k] && rollSp_[k]) lkSp_[k] = true, lkGang_ += (s.contains("spoiler_weight") ? (double)s["spoiler_weight"][(size_t)k] : 1.0) / spN_ * (s.contains("spoiler_arm") ? (double)s["spoiler_arm"][(size_t)k] : 1.0);
        spMl_ = s.value("spoiler_mach_loss", 0.0); spBlow_ = s.value("spoiler_blowdown_kt", 999.0); spGnd_ = s["spoiler_ground"]; if (s.contains("pedal_sideslip")) pedB_ = Table1(s["pedal_sideslip"]);
        auto& g = c["gains"]; Kq_ = g["q_bandwidth"]; nzT_ = g["nz_gust_time_constant"]; tNz_ = g["nz_time_constant"]; vCo_ = g["cstar_crossover_mps"]; Kp_ = g["p_bandwidth"]; Kr_ = g["r_bandwidth"]; Kb_ = g["beta_bandwidth"]; wf_ = g["inversion_filter"]; trimK_ = g["autotrim"]; for (int k = 0; k < kSpl; k++) spMax_[k] = c["surfaces"]["spoiler_ground"]; if (c["surfaces"].contains("spoiler_max")) for (int k = 0; k < spN_; k++) spMax_[k] = c["surfaces"]["spoiler_max"][(size_t)k];
        auto& l = c["limits"]; nzC_[0] = l["nz_clean"][0]; nzC_[1] = l["nz_clean"][1]; nzF_[0] = l["nz_flaps"][0]; nzF_[1] = l["nz_flaps"][1]; vmo_ = (double)l["vmo_kt"] * kKt; mmo_ = l["mmo"]; thTail_ = (double)l["tailstrike_deg"] * kRad; toTrim_ = Table1(s["takeoff_trim"]); pMax_ = l.value("roll_rate_dps", 15.0) * kRad;
        const json j = c.value("boeing", json::object()); auto n = [&](const char* k, double d) { return j.value(k, d); }; cstar_ = j.value("kind", std::string("cable")) == "cstar"; qFeel_ = n("feel_q_pa", 3600); feelMin_ = n("feel_min", 0.06); ydMax_ = n("yaw_damper_deg", 3); ydK_ = n("yaw_damper_gain", 1.6); trimR_[0] = n("trim_rate_clean", 0.2); trimR_[1] = n("trim_rate_flaps", 0.4); apTrimR_[0] = n("ap_trim_rate_clean", 0.09); apTrimR_[1] = n("ap_trim_rate_flaps", 0.27);
        sts_ = n("speed_trim_deg_per_kt", 0); mach_ = n("mach_trim_deg", 0); machOn_ = n("mach_trim_from", 0.615); apRud_ = j.value("ap_rudder", false); rollRate_ = j.value("roll_rate_command", false); tac_ = n("tac", 0); ailTrim_ = n("aileron_trim_deg", 5); rudTrim_ = n("rudder_trim_deg", 8); tailProt_ = j.value("tail_protection", false); vSpd_ = n("speed_stability_g_per_kt", 0.0055); reach_ = n("wheel_ground_spoiler", 1); revert_ = n("manual_reversion", 0); lafDeg_ = n("load_relief_deg", 0); ndgDeg_ = n("nudger_deg", 0);
    }
    std::unique_ptr<ControlLaw> clone() const override { return std::make_unique<BoeingLaw>(*this); }
    void reset(const State& s, const Surfaces& f) override {
        qdF_ = pdF_ = rdF_ = 0; eF_ = f.elevL; rF_ = f.rudder; clF_ = 0; nzF1_ = s.nzS; nzD_ = s.nzS - clamp(cla_ * s.qbar * S_ / (s.mass * kG), 1.2, 25) * std::atan2(s.uvwA.z, std::max(s.uvwA.x, 30.0)); sx_ = sy_ = 0; stab_ = f.stab; el_ = f.elevL; ground_ = s.wow; blend_ = s.wow ? 0 : 1; bF_ = 0; elLp_ = 0; nzCmd_ = 1; pRef_ = 0; sbF_ = sbCl_ = sbLA_ = sbQ_ = 0; yd_ = 0; ydW_ = s.r; vRef_ = s.cas; helpT_ = 0; trimRun_ = 0; stsV_ = s.cas; stsT_ = 0; tacF_ = 0; apW_ = false; apB_ = 1; eBias_ = 0; laf_ = 0; vdF_ = 0; flr_ = 0; trimMan_ = false; bankT_ = ndg_ = 0;
    }
    void step(double dt, const LawIn& i, SurfaceCmd& c, LawInfo& f) override;

private:
    double rollCl(double a, double q, int cf, double lock, double* sp) const { *sp = clamp((a - spOn_) * spK_, 0, spRoll_) * spM_; const double d = std::pow(std::sin(*sp * kRad) / gsp_, 0.9) * (spGang_ - lkGang_ * (1 - lock)); return clA_ * a * (ailIn_(q) + ailOut_(q) * lock) + clSp_[(size_t)cf] * d; }
    double flLift(double conf) const { if (cl0_.size() < 6) return 0; const double x = clamp(conf, 0, 5); const size_t n = std::min<size_t>(4, (size_t)x); return lerp(cl0_[n], cl0_[n + 1], x - (double)n) - cl0_[0]; }
    static double shape(double x) { return sgn(x) * (0.45 * std::fabs(x) + 0.55 * x * x); }
    double spMax_[kSpl] = {}; double spMax(int n) const { return spMax_[n]; } bool cstar_ = false, apRud_ = false, rollRate_ = false, tailProt_ = false, lkF_ = true, rollSp_[kSpl] = {}, brkSp_[kSpl] = {}, lkSp_[kSpl] = {}; int spN_ = 6, spA_ = 1;
    double S_, b_, mac_, cmE_, cmS_, flexT_, cnR_, clA_, cla_; Table1 ailIn_, ailOut_, amM_, awM_, rudLim_, toTrim_, spAl_; std::vector<double> clSp_, am_, as_, aw_, spBrk_, sbLf_, spW_, cl0_, lkM_;
    double ail_, up_, dn_, rud_, spRoll_, spOn_, spK_, gsp_, spMx_ = 1, spGang_ = 0.7, spB_ = 12, lk_ = 0, stabLo_, stabHi_, Kq_, nzT_, tNz_, vCo_, Kp_, Kr_, Kb_, wf_, trimK_, nzC_[2], nzF_[2], vmo_, mmo_, thTail_, pMax_;
    double qFeel_, feelMin_, ydMax_, ydK_, trimR_[2], apTrimR_[2], sts_, mach_, machOn_, tac_, ailTrim_, rudTrim_, vSpd_, reach_, revert_, lafDeg_, spMl_ = 0, spBlow_ = 999, spGnd_ = 45, spM_ = 1, lkGang_ = 0, ndgDeg_; Table1 pedB_;      // roll spoilers: loss with Mach number, what is left of them now, share of the panels that lock with the outboard ailerons; sideslip of full pedal against speed (787)
    double qdF_ = 0, pdF_ = 0, rdF_ = 0, eF_ = 0, rF_ = 0, clF_ = 0, nzF1_ = 1, nzD_ = 0, sx_ = 0, sy_ = 0, stab_ = 0, el_ = 0, blend_ = 1, bF_ = 0, elLp_ = 0, nzCmd_ = 1, pRef_ = 0, sbF_ = 0, sbCl_ = 0, sbLA_ = 0, sbQ_ = 0, yd_ = 0, ydW_ = 0, vRef_ = 0, helpT_ = 0, trimRun_ = 0, stsV_ = 0, stsT_ = 0, tacF_ = 0, apB_ = 1, eBias_ = 0, laf_ = 0, vdF_ = 0, flr_ = 0, bankT_ = 0, ndg_ = 0; bool ground_ = true, apW_ = false, trimMan_ = false;
};
void BoeingLaw::step(double dt, const LawIn& i, SurfaceCmd& c, LawInfo& f) {
    const State& s = i.s; const Surfaces& u = i.surf; const int cf = (int)std::lround(clamp(u.conf, 0, 5)); const double V = std::max(s.tas, 45.0), q = std::max(s.qbar, 700.0), kt = s.cas / kKt, ra = s.ra / kFt, al = s.alpha * kDeg, thT = thTail_ + clamp(ra + 2.5, 0, 60) * 0.8 * kRad;                 // the tail comes free as the legs extend and with every foot of height
    const bool clean = u.conf < 0.3, ap = i.g.ap;
    const double wC = clamp(1 - u.conf, 0, 1); auto at = [&](const std::vector<double>& v) { const int k = std::min(4, (int)u.conf); return lerp(v[(size_t)k], v[(size_t)k + 1], clamp(u.conf - k, 0, 1)); };
    // stick shaker: angle of attack for the flap position and the Mach number; a little earlier while the angle grows quickly
    f.alphaWarnDeg = lerp(at(aw_), awM_(s.mach), wC); f.alphaMaxDeg = lerp(at(am_), amM_(s.mach), wC); f.alphaStallDeg = lerp(at(as_), amM_(s.mach) + 0.6, wC); f.alphaProtDeg = f.alphaFloorDeg = f.alphaWarnDeg; f.alphaProt = f.alphaFloor = f.highSpeedProt = f.bankProt = f.sbInhibit = false;
    const int deg = cstar_ ? i.degrade : 0; const bool cs = cstar_ && deg == 0; f.law = !cstar_ ? "NORMAL" : deg == 0 ? "NORMAL" : deg == 1 ? "SECONDARY" : "DIRECT"; f.phase = s.wow ? "GROUND" : "FLIGHT";
    // measured angular accelerations and the control moments that belong to them
    const double lp = 1 - std::exp(-wf_ * dt); qdF_ += (s.qdot - qdF_) * lp; pdF_ += (s.pdot - pdF_) * lp; rdF_ += (s.rdot - rdF_) * lp; eF_ += (u.elevL - eF_) * lp; rF_ += (u.rudder - rF_) * lp;
    double lock = lk_ <= 0 ? 1 : lkF_ ? clamp(u.conf / 0.8, 0, 1) : 1 - smooth(kt, lk_ - 8, lk_ + 8);      // outboard ailerons: locked with the flaps up (747, 727) or above a speed (767, 777, 787)
    if (lkM_.size() == 3) lock *= 1 - std::max(smooth(s.mach, lkM_[0] - 0.015, lkM_[0] + 0.015), smooth(s.mach, lkM_[1] - 0.015, lkM_[1] + 0.015) * smooth(kt, lkM_[2] - 8, lkM_[2] + 8));                 // 767: also from a Mach number on, or from a lower one with enough speed
    spM_ = 1 - spMl_ * smooth(s.mach, 0.55, 0.8);
    { double a = 0.5 * (u.ailLI - u.ailRI), o = 0.5 * (u.ailLO - u.ailRO), sp = 0; for (int k = 0; k < spN_; k++) if (rollSp_[k]) sp += (std::pow(std::max(0.0, std::sin(u.spR[(size_t)k] * kRad)) / gsp_, 0.9) - std::pow(std::max(0.0, std::sin(u.spL[(size_t)k] * kRad)) / gsp_, 0.9)) * 1.0402 / spN_; const double cl = clA_ * (a * ailIn_(q) + o * ailOut_(q)) + clSp_[(size_t)cf] * sp; clF_ += (cl - clF_) * lp; }
    { const double nzM = clamp(cla_ * s.qbar * S_ / (s.mass * kG), 1.2, 25) * (std::atan2(s.uvwA.z, std::max(s.uvwA.x, 30.0)) + (sbCl_ + flLift(u.conf)) / cla_); nzD_ = ground_ ? s.nzS - nzM : lag(nzD_, s.nzS - nzM, nzT_, dt); nzF1_ = lag(nzF1_, nzM + nzD_, 0.06, dt); }
    bF_ = lag(bF_, s.beta, 0.12, dt); sx_ = lag(sx_, i.in.pitch, 0.07, dt); sy_ = lag(sy_, i.in.roll, 0.06, dt); vdF_ = lag(vdF_, s.vdot, 0.5, dt);
    const bool wow = s.wowL || s.wowR; if (wow) ground_ = true; else if (s.airTime > 0.15) ground_ = false; blend_ = ground_ ? std::max(0.0, blend_ - dt / 0.6) : std::min(1.0, blend_ + dt / 3.0);
    const double ft = clamp(1 + flexT_ * s.qbar / 1000, 0.4, 1), Me = q * S_ * mac_ * cmE_ * ft / s.Iyy * kRad;            // rad/s2 per degree of elevator
    // ---- pitch
    const double cph = std::cos(s.phi), cth = std::cos(s.theta), cg = s.gEff * (cth * cph * std::cos(s.alpha) + std::sin(s.theta) * std::sin(s.alpha)), gV = kG / V, nzAl = clamp(cla_ * s.qbar * S_ / (s.mass * kG), 1.2, 25);
    auto rateFor = [&](double nzc, double tc) { nzCmd_ = lag(nzCmd_, nzc, tc, dt); const double Kn = ap ? clamp(V / (kG * nzAl * tNz_) - 1, 0.2, 3.0) : clamp(V / vCo_, 0.4, 1.0); return gV * (nzCmd_ - cg) + Kn * gV * (nzCmd_ - nzF1_) + clamp(-2 * nzF1_ / nzAl * s.vdot / V, -0.03, 0.03) + (ground_ ? 0 : sbQ_); };
    auto invert = [&](double qr) { return clamp(eF_ - (Kq_ * (clamp(qr, -0.25, 0.25) - s.q) - qdF_) / Me, -up_, dn_); };
    const double feel = clamp(qFeel_ / std::max(q, 1.0), feelMin_, 1), man = -(sx_ > 0 ? up_ : dn_) * shape(sx_) * feel;                                  // what the pilot's arms do against the feel unit: the same pull moves the elevator less the faster it flies
    const double mt = mach_ > 0 ? -mach_ * smooth(s.mach, machOn_, mmo_ + 0.02) : 0;                                                                  // Mach trim: elevator up as the centre of lift moves back near the speed of sound (keeps the speed stability)
    const bool flying = !ground_, handTrim = std::fabs(i.in.pitchTrim) > 0.05 && !i.stabCut; double rate = 0;                                              // stabiliser, deg/s, + = nose up
    if (ap && (flying || i.g.rollout)) {                                                                                                               // autopilot
        double e; if (ground_) { e = s.wowNose ? 2 : invert(-clamp(0.4 * (s.theta + 0.5 * kRad), 0.4 * kRad, 1.4 * kRad)); if (s.wowNose) e = seek(el_, 2, 20, dt); }
        else { double qr = rateFor(clamp(i.g.nzCmd, clean ? nzC_[0] : nzF_[0], clean ? nzC_[1] : nzF_[1]), 0.12); const double qa = gV * (nzF1_ - cg); qr = std::min(qr, qa + 1.1 * ((cstar_ ? f.alphaWarnDeg - 0.8 + 1.6 * clamp(sbF_ / 15, 0, 1) * std::max(clamp(-s.vs / 5 - 1, 0, 1), smooth(s.mach, 0.6, 0.75)) /* speedbrakes out fast and high: the wing needs about 2 deg more for the same lift; rather a rattling shaker than a height that is not held or a dive that takes the Mach number up and the limit further down (judgement) */ : f.alphaStallDeg + 1.0) * kRad - s.alpha));      /* the older autopilots follow their path into the stall (Turkish 1951) */ if (i.g.flare) qr = std::min(qr, 1.2 * (thT - 0.8 * kRad - s.theta)); e = invert(qr); }
        el_ = e; ndg_ = 0; elLp_ = lag(elLp_, u.elevL - eBias_, 0.8, dt); vRef_ = s.cas; stsV_ = s.cas; stsT_ = 0; helpT_ = 0; apW_ = true; apB_ = 0;
        if (flying && !i.g.flare && ra > 50 && s.nzS < 1.3 && s.nzS > 0.6 && !i.stabCut && !i.stabCutAp) { const double lim = lerp(apTrimR_[0], apTrimR_[1], clamp(u.conf, 0, 1)); trimRun_ = std::fabs(elLp_) > 0.6 ? 1 : std::fabs(elLp_) < 0.1 ? 0 : trimRun_; if (cstar_) trimRun_ = 1; rate = trimRun_ * clamp(-(cstar_ ? trimK_ : 0.35) * elLp_ * cmE_ / cmS_, -lim, lim); }
    } else {
        if (apW_) { apW_ = false; apB_ = 1; eBias_ = u.elevL - (cs ? 0 : mt); } eBias_ = seek(eBias_, 0, 1.2, dt);                                                // autopilot off: what it still held on the elevator comes to the pilot's hands within a second or two
        if (cs && flying) {
            // C*U: load factor of level or turning flight (turns up to 30 deg of bank need no pull) + yoke + speed stability around the trim reference speed
            const double phC = std::min(std::fabs(s.phi + 0.45 * s.p), 30 * kRad), base = s.gEff * std::cos(s.gamA) / std::cos(phC), hi = clean ? nzC_[1] : nzF_[1] + 0.2, lo = clean ? nzC_[0] : nzF_[0]; double sp = shape(sx_);
            const double vMin = std::max(i.spd.vls, 60.0), vTop = std::min(vmo_, casFromMach(mmo_, s.press)); if (handTrim) { vRef_ -= i.in.pitchTrim * (clean ? 4.5 : 3.0) * kKt * dt; helpT_ = 0; }      // trim switches in the air change the reference speed (rates E)
            if (blend_ < 1) vRef_ = s.cas; else if (i.trimHelp && std::fabs(sx_) < 0.6 && !handTrim) vRef_ += clamp(s.cas - vRef_, -2.5, 2.5) * dt * (std::fabs(sx_) < 0.03 && std::fabs(s.vdot) < 1.5 ? 1.0 : 0.6);
            vRef_ = clamp(vRef_, vMin, vTop);                                                                                                         // no trimming below the lowest manoeuvring speed or beyond VMO/MMO
            double dn = clamp(vSpd_ / kKt * (s.cas - vRef_) + 0.10 * vdF_, -0.35, 0.45);
            // stall protection: from the amber band on the yoke gets heavier: full pull still reaches the stick shaker and the stall
            const double aA = f.alphaWarnDeg - 2.6, over = clamp((al + 9 * std::max(0.0, s.q) - aA) / 2.6, 0, 1.6); dn -= 0.55 * over; if (over > 0) f.alphaProt = al > f.alphaWarnDeg - 0.4;
            // overspeed: the same the other way
            { const double e = std::max((s.cas - vTop) / kKt, 0.0); if (e > 0) dn += clamp(0.012 * e, 0, 0.35); f.highSpeedProt = e > 3; }
            // below 100 ft the nose gets a little heavier, so that a pull is needed in the flare as in any other aircraft
            flr_ = seek(flr_, ra < 100 && s.vs < 0.5 && i.in.tlaMax() < 0.8 && s.airTime > 20 ? 1 : 0, 0.25, dt); if (flr_ > 0) dn = lerp(dn, std::min(dn, 0.0) * 0.3 - 0.035 * (1 - smooth(ra, 20, 100)), flr_);
            double nzc = base + dn + (sp > 0 ? (hi - base) * sp : (base - lo) * sp); double qr = rateFor(clamp(nzc, lo - 0.2, hi + 0.1), 0.18), e = invert(qr);
            if (blend_ < 1) { const double g = clamp(man * 0.9 + 0.8 * s.q * kDeg, -up_, dn_); e = lerp(g, e, smooth(blend_, 0, 1)); }                               // just after lift-off the yoke still moves the elevator
            if (tailProt_ && ra < 12 && s.theta > thT - 1.5 * kRad) e = std::max(e, eF_ - (2.2 * (1.4 * (thT - 0.6 * kRad - s.theta) - s.q) - qdF_) / Me);
            el_ = clamp(e, -up_, dn_); elLp_ = lag(elLp_, u.elevL, 0.8, dt); if (flying && blend_ >= 1 && ra > 100 && s.nzS < 1.3 && s.nzS > 0.6 && !i.stabCut) rate = clamp(-trimK_ * elLp_ * cmE_ / cmS_, -trimR_[0], trimR_[0]);
        } else {                                                                                                                                     // yoke and elevator are one piece
            if (ndgDeg_ > 0) ndg_ = seek(ndg_, clean && flying && s.airTime > 5 && !i.stallOff && al > f.alphaWarnDeg + (ndg_ > 0 ? 0 : 1) ? ndgDeg_ : 0, 10, dt);                      // column nudger (767): flaps up and still slower after the stick shaker: a steady push that a pull overcomes
            double e = man + mt + eBias_ + ndg_; if (cstar_) e += (flying ? 1.1 : 0.5) * s.q * kDeg * clamp(3000 / q, 0.3, 1);                                      // 777/787 in secondary and direct mode, and on the ground: the elevator follows the yoke, pitch rate damped
            if (tailProt_ && ground_ && !s.wowNose && s.theta > thT - 2.0 * kRad) e = std::max(e, std::min(eF_ - (2.2 * (1.4 * (thT - 0.6 * kRad - s.theta) - s.q) - qdF_) / Me, el_ + 10.0));
            el_ = clamp(e, -up_, dn_); elLp_ = lag(elLp_, u.elevL - mt, 0.6, dt);
            const double r = lerp(trimR_[0], trimR_[1], clamp(u.conf, 0, 1));
            if (handTrim) { const bool against = !i.cutOvrd && ((i.in.pitchTrim > 0 && sx_ < -0.35) || (i.in.pitchTrim < 0 && sx_ > 0.35)); if (!against) rate = i.in.pitchTrim * r; stsT_ = -5; stsV_ = s.cas; helpT_ = 0; }         // column cut-out: trim against a firm push or pull stops
            else if (flying && i.trimHelp && s.airTime > 4 && ra > 40 && s.nzS < 1.4 && s.nzS > 0.6) {                                                      // easy flying: the second pilot trims away what the pilot holds for longer than a moment, with the same switches
                helpT_ = std::fabs(elLp_) > 0.35 ? helpT_ + dt : std::max(0.0, helpT_ - 3 * dt); if (helpT_ > 0.5) rate = clamp(-0.5 * elLp_ * cmE_ / cmS_, -r, r);
            } else if (sts_ > 0 && flying && !i.stabCut && s.airTime > 10 && kt > 100 && s.mach < 0.68 && i.in.tlaMax() > 0.55) {                                  // speed trim of the 737: with high thrust and low speed the stabiliser moves against changes of speed
                stsT_ += dt; if (stsT_ < 0) stsV_ = s.cas; else { const double w = sts_ * (s.cas - stsV_) / kKt; if (std::fabs(w) > 0.05) { rate = clamp(w / 0.6, -0.5 * r, 0.5 * r); stsV_ += rate * dt / sts_ * kKt; } }
            } else { stsV_ = s.cas; stsT_ = 0; }
            if (cstar_) vRef_ = s.cas;
        }
    }
    if (ground_ && s.gs < 30 && s.wowTime > 5 && !handTrim && !trimMan_ && !ap) stab_ = seek(stab_, toTrim_(s.cgPct), 0.4, dt); else if (ground_ && handTrim) { trimMan_ = true; rate = i.in.pitchTrim * 0.4; }      // set for take-off by the crew's checklist until the pilot trims
    if (!ground_) trimMan_ = false; rate *= i.stabRate; if (i.stabCut) rate = 0; stab_ = clamp(stab_ + rate * dt, stabLo_, stabHi_); f.trimRate = rate; f.trimRefKt = vRef_ / kKt; c.elev = el_; c.stab = stab_;
    // ---- roll
    const double phi = s.phi; double ac;
    auto solve = [&](double cl) { double lo = 0, hi = ail_, sp; for (int k = 0; k < 14; k++) { const double m = 0.5 * (lo + hi); (rollCl(m, q, cf, lock, &sp) < std::fabs(cl) ? lo : hi) = m; } return sgn(cl) * 0.5 * (lo + hi); };
    if (ap && flying) { const double pr = clamp(0.95 * (i.g.phiCmd - phi), -7 * kRad, 7 * kRad); pRef_ = lag(pRef_, pr, 0.15, dt); ac = solve(clF_ + s.Ixx * (Kp_ * (pRef_ - s.p) - pdF_) / (q * S_ * b_)); }
    else if (ap) ac = 0;
    else if (cs && rollRate_ && flying) {                                                                                                             // 787: the wheel asks for a roll rate
        double pr = shape(sy_) * pMax_ * 1.15; bankT_ = std::fabs(phi) > 35 * kRad && std::fabs(sy_) < 0.05 ? bankT_ + dt : 0; if (bankT_ > 0.3) pr = clamp(0.6 * (sgn(phi) * 30 * kRad - phi), -5 * kRad, 5 * kRad); f.bankProt = std::fabs(phi) > 35 * kRad;
        pRef_ = lag(pRef_, pr, 0.15, dt); ac = solve(clF_ + s.Ixx * (Kp_ * (pRef_ - s.p) - pdF_) / (q * S_ * b_));
    } else {
        ac = (0.75 * sy_ + 0.25 * sy_ * std::fabs(sy_)) * ail_ + i.ailTrim * ailTrim_;                                                                    // the wheel moves ailerons and spoilers directly
        if (cs && flying) { f.bankProt = std::fabs(phi) > 35 * kRad; bankT_ = f.bankProt && std::fabs(sy_) < 0.05 ? bankT_ + dt : f.bankProt ? 0 : std::max(0.0, bankT_ - dt); if (f.bankProt) ac += -sgn(phi) * clamp((std::fabs(phi) * kDeg - 33) * 1.2, 0, 0.45 * ail_) * (std::fabs(sy_) > 0.95 ? 0.2 : 1); }      // 777: beyond 35 deg the wheel pushes back towards 30
        pRef_ = s.p;
    }
    ac = clamp(ac, -ail_, ail_); const double spR = clamp((std::fabs(ac) - spOn_) * spK_, 0, spRoll_) * spM_;
    laf_ = lafDeg_ > 0 ? lag(laf_, clean && !ground_ ? clamp((s.nz - 1.5) * 14, 0, lafDeg_) : 0, 0.1, dt) : 0; const double dr = u.ailDroop - laf_; c.ailLI = dr + ac; c.ailRI = dr - ac; c.ailLO = dr + ac * lock; c.ailRO = dr - ac * lock;
    // ---- speedbrakes: the lever moves all flight panels in the air, on the ground all of them
    { double sb = i.in.speedbrake * spBrk_[ground_ ? 0 : (size_t)cf]; const double r = ground_ ? 60 : spB_; sbF_ = clamp(sb, sbF_ - r * dt, sbF_ + r * dt); sb = sbF_;
      if (!sbLf_.empty()) { const double blow = kt > spBlow_ ? spBlow_ * spBlow_ / (kt * kt) * spGnd_ : 90;
          auto lift = [&](double d) { double x = 0; for (int n = 0; n < spN_; n++) if (brkSp_[n] || ground_) x += (n < (int)spW_.size() ? spW_[(size_t)n] : 0.7) / spN_ * std::pow(std::max(0.0, std::sin(std::min(std::min(d, spMax(n)), blow) * kRad)) / spMx_, 0.85); return sbLf_[(size_t)cf] * spAl_(al) * x; };      // what the panels really do: the inner ones of the 747 stop at 20 degrees, those of the 727 are blown down above 300 kt
          // the angle of attack for the lift that they take or give back is commanded 0.3 s ahead of the panels, the time that elevator and pitch inertia need (1 / q_bandwidth, less the actuator): the position of the lever is known (E)
          const double to = i.in.speedbrake * spBrk_[ground_ ? 0 : (size_t)cf], st = clamp(lift(clamp(to, sb - 0.3 * r, sb + 0.3 * r)) - sbLA_, -0.12 * cla_ * dt, 0.12 * cla_ * dt); sbQ_ = ground_ || !(ap || cs) ? 0 : lag(sbQ_, -st / dt / cla_, 0.07, dt); sbLA_ += st; sbCl_ = lift(sb); }
      for (int n = 0; n < spN_; n++) { const size_t k = (size_t)n; const double b0 = brkSp_[n] || (ground_ && i.in.speedbrake > 0.75) ? sb : 0, o = lkSp_[n] ? lock : rollSp_[n] ? 1 : 0, l = b0 + (ac < 0 ? o * spR : 0) - (ac > 0 ? o * std::min(b0, 0.5 * spR) : 0), r2 = b0 + (ac > 0 ? o * spR : 0) - (ac < 0 ? o * std::min(b0, 0.5 * spR) : 0); c.spL[k] = clamp(l, 0, spMax(n)); c.spR[k] = clamp(r2, 0, spMax(n)); } }
    // ---- yaw: pedals through the ratio changer, yaw damper with little authority, thrust asymmetry compensation (777, 787)
    const double rl = std::min(rud_, rudLim_(kt));
    if (i.g.rollout && ground_) { c.rudder = clamp(i.g.rudderCmd * rl, -rl, rl); return; }
    if (tac_ > 0 && deg < 2 && i.tacOn) { const double Nr = q * S_ * b_ * cnR_ * ft * kRad; tacF_ = lag(tacF_, kt > 80 && !(i.in.tlaMin() < -0.02) ? clamp(-tac_ * i.thrustAsym / Nr, -0.92 * rl, 0.92 * rl) : 0, 0.5, dt); f.tacDeg = tacF_; }
    else if (tac_ <= 0 && !rollRate_ && i.trimHelp) { const double Nr = q * S_ * b_ * cnR_ * ft * kRad, tr = i.rudTrim * rudTrim_; tacF_ = lag(tacF_, clamp((ground_ || kt < 60 ? 0 : -i.thrustAsym / Nr) - tr, -0.92 * rl - tr, 0.92 * rl - tr), 0.3, dt); f.tacDeg = 0; }      // 727 to 767: the feet of the second pilot after an engine failure (co-pilot, easy flying), as on the A330 and A340; the autopilots of these types leave the rudder alone
    else { if (tac_ <= 0 && !ground_ && std::fabs(tacF_) > 0.3) f.feetTrim = tacF_ / std::max(rudTrim_, 1.0); tacF_ = f.tacDeg = 0; }                                                                                          // he hands over: trimmed, nothing jumps
    double ydc = 0; if (i.yd && flying) { const double turn = gV * std::sin(phi) * cth; ydW_ = lag(ydW_, s.r - turn, 4.0, dt); ydc = i.ydGain * clamp(-ydK_ * (s.r - turn - 0.7 * ydW_) * kDeg, -ydMax_, ydMax_); } yd_ = lag(yd_, ydc, 0.06, dt); f.yawDamper = yd_;
    if (((ap && apRud_) || (cs && rollRate_)) && flying) {                                                                                               // rudder under the autopilot (747, 757, 767, 777, 787), and the 787 by hand: sideslip demand
        const double bc = ap ? i.g.betaCmd : -i.in.yaw * (pedB_.empty() ? 7 * clamp(160 / std::max(kt, 100.0), 0.3, 1.0) : pedB_(kt)) * kRad; double rr = gV * std::sin(phi) * cth + clamp(s.p * s.alpha, -0.05, 0.05) + Kb_ * (bF_ - bc); rr = clamp(rr, -0.16, 0.16); const double Nr = q * S_ * b_ * cnR_ * ft / s.Izz * kRad; c.rudder = clamp(rF_ + (Kr_ * (rr - s.r) - rdF_) / Nr, -rl, rl); return;
    }
    c.rudder = clamp(clamp(i.in.yaw * rl + i.rudTrim * rudTrim_ + tacF_, -rl, rl) + yd_, -rud_, rud_);
}
std::unique_ptr<ControlLaw> makeBoeing(const json& j) { return std::make_unique<BoeingLaw>(j); }
}  // namespace fdm
