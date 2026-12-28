#include "Engine.h"
namespace fdm {
EngineDeck::EngineDeck(const json& j)
    : eprT(j.contains("epr") ? j["epr"] : j["fan_pr"]), wc(j["fan_flow_kgps"]), fpr(j["fan_pr"]), ffPj(j["ff_vs_jet_power"]), n2c(j["n2c"]), n3c(j["n3c"]), egt(j["egt_ratio"]), toga(j["toga_n1c"]), mct(j["mct_n1c"]), clb(j["clb_n1c"]),
      idleFlt(j["idle_flight_n1c"]), idleApp(j["idle_approach_n1c"]), accel(j["accel"]), decel(j["decel"]) {
    n1Ref = j["n1_ref_rpm"]; ffMach = j["ff_mach"]; cdaWm = j["windmill_cda"]; revGross = j["reverse_gross"]; idleGnd = j["idle_ground_n1c"]; maxRevN1c = j.value("max_reverse_n1c", 0.72); flat = j["flat_rating_isa_dev"]; togaMach = j.value("toga_mach_n1c", 0.0); jetHeat = j.value("jet_heat", 1.0);      // jet_heat: temperature of the jet against that of air which was only compressed: 1 for high bypass ratios (nearly all of the jet is cold), 1.65 for the JT8D: such an engine keeps its thrust much better at speed and height
    tempSlope = j["temp_slope"]; idleRam = j.value("idle_ram_loss", 0.0); if (j.contains("n1_droop")) n1Droop = j["n1_droop"].get<std::vector<double>>();
    revTime = j["reverser_time"]; cv = j["cv"]; etaFan = j["eta_fan"]; staticToga = j["static_toga_n"]; auto& s = j["start"]; n3Idle = s["n3_idle"]; n3Light = s["n3_light"]; n3Starter = s["n3_starter"];
    starterRate = s["starter_rate"]; lightRate = s["light_rate"]; n1Scale = j.value("n1_scale", 1.0); spools = j.value("spools", 3); param = j.value("thrust_parameter", std::string("thr")); limits = j.value("limits", json::object()); n1Red = limits.value("n1", 0.0);
}
EngineDeck::Perf EngineDeck::perf(double n, const EngineAmb& a) const {
    double m2 = a.mach * a.mach, Tt = a.T * (1 + 0.2 * m2), pt = a.p * std::pow(1 + 0.2 * m2, 3.5) * 0.995, th = std::sqrt(Tt / 288.15), dl = pt / 101325;
    double W = wc(n) * dl / th, fp = fpr(n), tau = 1 + (std::pow(fp, 0.2857) - 1) / etaFan, pr = std::max(1.0, pt * fp / a.p);
    double Vj = std::sqrt(2 * 1005 * Tt * tau * jetHeat * std::max(0.0, 1 - std::pow(pr, -0.2857))) * cv, c = dl * th;
    double Pj = std::max(0.0, 0.5 * W * (Vj * Vj - a.tas * a.tas)) / (c * 1e6);
    if (idleRam > 0) Vj = std::max(0.0, Vj - idleRam * a.tas * std::max(0.0, 1 - n / 0.45));      // low bypass ratio: near idle the ram pressure is lost in the engine, the thrust fades quickly with speed (the fuel stays)
    return {W * (Vj - a.tas), W * Vj, W, Vj, c * ffPj(Pj) * (1 - ffMach * a.mach), c};
}
double EngineDeck::n1cForThrust(double F, const EngineAmb& a) const {
    double lo = 0.15, hi = 1.04;
    for (int i = 0; i < 22; i++) { double m = 0.5 * (lo + hi); (netThrust(m, a) < F ? lo : hi) = m; }
    return 0.5 * (lo + hi);
}
double EngineDeck::rating(Rating r, const EngineAmb& a) const {
    double h = a.pAlt / kFt, n = r == TOGA ? toga(h) : r == MCT ? mct(h) : clb(h);
    if (r == TOGA) n += togaMach * clamp(a.mach, 0, 0.3);                                       // the take-off rating lets the fan run a little faster as speed builds up
    n -= tempSlope * std::max(0.0, a.isaDev - flat) + a.antiIce; return n1Red > 0 ? std::min(n, (n1Red - 0.8) / (100 * gauge(n, a.mach) * std::sqrt(a.T * (1 + 0.2 * a.mach * a.mach) / 288.15))) : n;      // the engine computer keeps the fan just below its red line (hot days at height)
}
double EngineDeck::idle(const EngineAmb& a, bool flight, bool approach) const {
    double h = a.pAlt / kFt; return !flight ? idleGnd : (approach ? std::max(idleApp(h), idleFlt(h)) : idleFlt(h)) + 3 * a.antiIce;
}
void Engine::init(bool running, const EngineAmb& a, bool flight) {
    out = EngineOut{}; ph_ = running ? Run : Off; failed = false; fault = Fault{}; oilQ = 22; dry_ = pop_ = 0; popAge_ = 9; rng_.seed(91); egt_ = a.T - 273.15; oilT_ = running ? 85 : a.T - 273.15; tLight_ = wet_ = hot_ = 0;
    x_ = n1c_ = running ? d_->idle(a, flight, false) : 0; n3_ = running ? 100 * d_->n3c(x_) : 0; n2_ = n1_ = 0;
    if (running) { out.running = true; seedPower(x_, a); }
}
void Engine::seedPower(double n, const EngineAmb& a) {
    x_ = n1c_ = n; double th = std::sqrt(a.T * (1 + 0.2 * a.mach * a.mach) / 288.15); n1_ = 100 * n * th; n2_ = 100 * d_->n2c(n) * th; n3_ = 100 * d_->n3c(n) * th;
    egt_ = a.T * (1 + 0.2 * a.mach * a.mach) * d_->egt(n) - 273.15;
}
void Engine::step(double dt, const EngineCmd& c, const EngineAmb& a) {
    const double Tt = a.T * (1 + 0.2 * a.mach * a.mach), th = std::sqrt(Tt / 288.15), oat = a.T - 273.15;
    out.rev = seek(out.rev, c.rev, 1.0 / d_->revTime, dt);
    if (fault.off) { const double u = out.used; out = EngineOut{}; out.used = u; out.oilT = oat; ph_ = Off; x_ = n1_ = n2_ = n3_ = n1c_ = 0; return; }
    const double turn = fault.seize ? 0 : 1, wm1 = turn * 100 * clamp(0.36 * a.mach, 0, 0.32), wm3 = 100 * clamp(0.30 * a.mach, 0, 0.26) * turn;      // windmilling speeds
    // oil: with the tank empty the pressure is gone; bearings last a minute or two at power, then the rotor seizes
    oilQ = std::max(0.0, oilQ - fault.oilLeak * dt / 60 * smooth(n3_, 5, 60)); if (oilQ < 3 && n3_ > 20) { dry_ += dt * sq(n3_ / 90); if (dry_ > 45) fault.vib = std::max(fault.vib, (dry_ - 45) * 0.10); if (dry_ > 110) fault.seize = true; }
    if (fault.seize) failed = true;
    const bool fuel = c.master && c.fuelAvail && !failed;
    if (ph_ == Run && !fuel) ph_ = Off;
    if (ph_ == Off && c.master && !failed && (c.starter || n3_ > 12)) ph_ = Crank;
    double ff = 0, egtT = oat, egtTau = 45;
    // without fuel the fan brakes itself: it keeps pumping air until its energy is used up (power ~ N^3)
    auto coast = [&](double to) { if (n1_ > to) n1_ = std::max(to, n1_ - ((sq(n1_) - sq(to)) / d_->fanRunDown * a.p / 101325 * std::sqrt(288.15 / a.T) + (n1_ - to) / 45) * dt); else n1_ = lag(n1_, to, 4, dt); };
    if (ph_ == Crank) {
        if (!c.master || failed) ph_ = Off;
        double target = c.starter ? d_->n3Starter : wm3;
        n3_ = std::max(n3_, 0.0) + (target > n3_ ? d_->starterRate * std::max(0.12, 1 - std::pow(n3_ / (d_->n3Starter * 1.03), 3)) : -1.5) * dt;
        if (fuel && !c.ignite && n3_ >= d_->n3Light) { ff = 0.055; tLight_ = 0; wet_ = std::min(25.0, wet_ + dt); }                                                                        // fuel without a spark collects in the turbine
        else if (fuel && (n3_ >= d_->n3Light || (c.early && n3_ > 5))) { tLight_ += dt; ff = 0.055; if (tLight_ > 2.5) { hot_ = 12 * wet_ + 30 * std::max(0.0, 0.85 * d_->n3Light - n3_); wet_ = 0; ph_ = Light; tLight_ = 0; } }       // lit with too little air or too much fuel: a hot start
        if (!c.starter && n3_ < 10) ph_ = Off;
        coast(std::max(wm1, 0.10 * n3_)); n1c_ = n1_ / 100 / th; n2_ = lag(n2_, std::max(0.8 * wm3, 0.38 * n3_), 3, dt);
    } else if (ph_ == Light) {
        tLight_ += dt; if (!fuel) ph_ = Off;
        if (fault.block > 0.5 && n3_ > d_->n3Light + 6) { popAge_ = 0; out.bangs++; egt_ += 60; ph_ = Off; tLight_ = 0; }                                                    // turbine nozzles still narrowed: it stalls while it speeds up
        double z = clamp((n3_ - d_->n3Light) / (d_->n3Idle - d_->n3Light), 0, 1);
        n3_ += d_->lightRate * (0.55 + 0.9 * z) * (c.starter || n3_ > 45 ? 1.0 : 0.55) * dt;
        hot_ = lag(hot_, 0, 14, dt); if (hot_ > 100) fault.loss = std::min(0.9, fault.loss + 2e-5 * (hot_ - 100) * dt); ff = lerp(0.075, 0.26, z); egtT = oat + lerp(520, 400, smooth(z, 0.35, 1.0)) + hot_; egtTau = 4.5;
        n1_ = lag(n1_, std::max(wm1, 100 * d_->idleGnd * std::pow(z, 1.5)), 2.5, dt); n2_ = lag(n2_, lerp(0.38 * n3_, 100 * d_->n2c(d_->idleGnd), z), 2, dt);
        if (ph_ == Light && n3_ >= d_->n3Idle) { ph_ = Run; x_ = d_->idleGnd; n1c_ = std::max(0.12, n1_ / 100 / th); }
    } else if (ph_ == Off) {
        tLight_ = 0; wet_ = std::max(0.0, wet_ - (c.starter ? 1 : 0.02) * dt); if (c.starter && !fault.seize && n3_ < d_->n3Starter) { n3_ += d_->starterRate * std::max(0.12, 1 - std::pow(n3_ / (d_->n3Starter * 1.03), 3)) * dt; n2_ = lag(n2_, std::max(0.8 * wm3, 0.38 * n3_), 3, dt); coast(std::max(wm1, 0.10 * n3_)); }     // dry crank: the starter turns the core, no fuel
        else { n3_ = lag(n3_, wm3, n3_ > 30 ? 9 : 16, dt); n2_ = lag(n2_, 0.8 * wm3, 14, dt); coast(wm1); }
        n1c_ = n1_ / 100 / th; x_ = 0;
    }
    EngineDeck::Perf pf{};
    double net = 0;
    if (ph_ == Run) {
        double lo = d_->idle(a, c.flightIdle, c.approachIdle), cmd = clamp(c.n1c, lo, 1.04 - 0.55 * fault.loss);
        // compressor surge: the damaged core stalls above a power that depends on the damage; loud bangs, thrust and temperature jump each time, further harm if the lever stays there
        popAge_ += dt; const double sg = std::max(fault.surge, clamp((fault.block - 0.6) / 0.4, 0, 1)); out.surging = sg > 0 && x_ > 0.98 - 0.50 * sg; if (out.surging) { if ((pop_ -= dt) <= 0) { pop_ = 0.35 + 0.9 * rng_.uni(); popAge_ = 0; out.bangs++; egt_ += 55 + 60 * sg; fault.loss = std::min(0.9, fault.loss + 0.006 * fault.surge); if (sg > fault.surge && rng_.uni() < 0.05 + 0.25 * sg) flameOut(); if (fault.surge > 0 && out.bangs > 25 && rng_.uni() < 0.06) { failed = true; } } }
        double e = (cmd - x_) * 3.0, xOld = x_;
        x_ += clamp(e, -d_->decel(x_), d_->accel(x_) * clamp(a.p / 101325 * std::pow(1 + 0.2 * a.mach * a.mach, 3.5), 0.3, 1.05)) * dt;   // thin air: less power to speed up the same rotors
        n1c_ = lag(n1c_, x_, 0.30 + 0.45 * (1 - x_), dt);
        n1_ = 100 * n1c_ * th; n2_ = lag(n2_, 100 * d_->n2c(0.5 * (x_ + n1c_)) * th, 0.15, dt); n3_ = 100 * d_->n3c(x_) * th;
        pf = d_->perf(n1c_, a); double dx = (x_ - xOld) / dt;
        ff = pf.ff + std::max(-0.12, 0.9 * dx) * pf.ptc * 0.5;                          // over/under-fuelling while the core accelerates
        egtT = Tt * d_->egt(x_) - 273.15 + clamp(dx * 260, -40, 70); egtTau = 1.6;
        if (popAge_ < 0.25) { const double k = 1 - 0.6 * (1 - popAge_ / 0.25); pf.gross *= k; n1c_ -= 0.10 * dt / 0.25; }
        pf.gross = lerp(pf.gross, pf.W * a.tas, std::min(0.95, 0.8 * fault.loss + fault.iceLoss)); ff *= 1 + 0.25 * fault.loss; egtT += (260 * fault.loss + 170 * std::min(fault.block, 1.2)) * x_;
        double fwd = 1 - out.rev;
        net = pf.gross * (fwd - out.rev * d_->revGross) - pf.W * a.tas;
    } else {
        pf = d_->perf(std::max(0.0, n1c_), a);
        const double fan = smooth(n1_, wm1 + 6, wm1 + 34);                              // thrust fades with the fan; the hot core jet (about 14 %) is gone at once
        net = lerp(-a.qbar * d_->cdaWm * (fault.seize ? 1.9 : 1), 0.86 * pf.net, fan) + (ph_ == Light ? pf.gross * 0.6 : 0);
        ff = std::max(0.0, ff);
    }
    if (fault.seize) { n1_ = lag(n1_, 0, 0.7, dt); n2_ = lag(n2_, 0, 0.5, dt); n3_ = lag(n3_, 0, 0.4, dt); n1c_ = n1_ / 100 / th; }
    egt_ = lag(egt_, egtT, egtTau, dt);
    oilT_ = lag(oilT_, ph_ == Run ? 78 + 42 * x_ + 90 * (1 - smooth(oilQ, 2, 8)) : oat, ph_ == Run ? 140 : 900, dt);
    out.n1 = std::max(0.0, n1_) * d_->gauge(n1_ / 100 / th, a.mach); out.n3 = std::max(0.0, n3_); out.n2 = d_->spools == 2 ? out.n3 : std::max(0.0, n2_);          /* two spools: n3 is the core for the systems, the gauge calls it N2 */ out.egt = egt_; out.ff = std::max(ff, 0.0); out.thrust = net;
    out.maxThrust = d_->netThrust(d_->rating(EngineDeck::TOGA, a), a); out.idleThrust = d_->netThrust(d_->idle(a, c.flightIdle, c.approachIdle), a);
    double ref = std::max(out.maxThrust, 1.0);
    out.thr = ph_ == Run ? clamp(100 * (pf.gross - pf.W * a.tas) / ref, 0, 110) : 0;
    out.epr = ph_ == Run ? d_->fpr(n1c_) : 1; out.eprInd = ph_ == Run ? d_->eprT(n1c_) : 1; out.oilP = clamp(out.n3 * 0.95 - 8 + (90 - oilT_) * 0.12, 0, 130); if (out.n3 < 8) out.oilP = 0; out.oilP *= smooth(oilQ, 0.8, 4.5);
    out.oilT = oilT_; out.oilQ = std::max(0.0, oilQ - 3.0 * clamp(out.n3 / 60, 0, 1)); out.vib = 0.1 + 0.5 * smooth(out.n1, 20, 95) + 0.25 * std::exp(-std::pow((out.n1 - 62) / 6, 2)); out.vib += (fault.vib + fault.ice) * std::pow(out.n1 / 95, 1.6) + (popAge_ < 0.5 ? 2.5 : 0); if (out.n1 < 2) out.vib = 0; out.seized = fault.seize;
    out.running = ph_ == Run; out.starting = ph_ == Light || (ph_ == Crank && c.starter);      // only windmilling is not a start: the crew must see that the engine failed
    out.fanAngle = std::fmod(out.fanAngle + n1_ / 100 * d_->n1Scale * d_->n1Ref * 6.0 * dt, 360.0); out.used += out.ff * dt;
}
}  // namespace fdm
