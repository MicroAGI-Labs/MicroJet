#include "Gear.h"
namespace fdm {
static V3 v3(const json& j) { return {j[0], j[1], j[2]}; }
Gear::Gear(const json& c) {
    const char* nm[kLegs] = {"nose", "main", "main", c.contains("body") ? "body" : "centre", "body"}; n = c.contains("body") ? 5 : c.contains("centre") ? 4 : 3;
    for (int i = 0; i < n; i++) {
        const json& j = c[nm[i]]; Leg& l = leg[i]; l.pos = v3(j["axle_extended"]); if (i == 1 || (i == 3 && n == 5)) l.pos.y = -std::fabs(l.pos.y);
        trim_[i] = j.value("bogie_trim_deg", 0.0) * kRad; const int axles = j.contains("bogie_axle") ? j.value("axles", 2) : 1; bool braked = i > 0; if (i > 2) { braked = false; if (c["brakes"].contains("braked")) for (auto& b : c["brakes"]["braked"]) braked |= b == nm[i]; }
        l.C = j["gas_c"]; l.L = j["gas_l"]; l.F0 = j["breakout"]; l.c1 = j["damp_linear"]; l.c2 = j["damp_compress"]; l.c2r = j["damp_rebound"]; l.mu = j["unsprung"]; l.stroke = j["stroke"]; l.maxLoad = j["ultimate_load"]; l.burst = j.value("tyre_burst", i == 0 ? 6.5e5 : 8e5);
        l.bogie = j.contains("bogie_axle"); l.first = (int)wheel.size();
        double R = j["tyre_radius"], tw = j["twin_spacing"], ax = l.bogie ? (double)j["bogie_axle"] : 0.0;
        for (int a = 0; a < axles; a++) for (int k = 0; k < 2; k++) {
            Wheel w{}; w.dx = l.bogie ? ax * (0.5 * (axles - 1) - a) : 0; w.aft = axles == 3 && a == 2; w.dy = (k ? 0.5 : -0.5) * tw; w.R = R; w.kt = j["tyre_k"]; w.I = j["wheel_inertia"]; w.leg = i; w.ks = j.value("slip_stiffness", 8.0); w.braked = braked && (!w.aft || j.value("aft_braked", false)); w.temp = 15; w.lim = 1; w.vp = 9 * std::sqrt(j.value("tyre_psi", i == 0 ? 175.0 : 235.0)) * kKt; w.wid = 0.75 * j.value("tyre_width", i == 0 ? 0.38 : 0.52); wheel.push_back(w);   // vp: speed at which a rolling tyre rides up on standing water (NASA: 9 x root of the pressure in psi, kt)
        }
        l.count = (int)wheel.size() - l.first;
    }
    auto& b = c["brakes"]; tMaxBrake_ = b["max_torque"]; asSlip_ = b.value("antiskid_slip", 0.085); brakeMass_ = b["heat_mass"]; brakeCp_ = b["heat_cp"]; for (int i = 0; i < 4; i++) abDecel_[i] = b["autobrake"][i];
    auto& s = c["steering"]; steerMax_ = s["tiller_deg"]; pedalSteer_ = s["pedal_deg"]; steerRate_ = s["rate_dps"];
    sigma_ = c["tyre"]["relaxation"]; kLong_ = c["tyre"]["long_stiffness"]; bogieTrim = trim_[1]; bodySteer_ = s.value("body_steer_deg", 0.0); aftSteer_ = s.value("aft_axle_steer_deg", 0.0); noseX_ = 0.5 * (leg[0].pos.x + leg[1].pos.x); 
    for (auto& p : c["contacts"]) { Contact k; k.name = p["name"]; k.p = k.p0 = v3(p["pos"]); k.k = p["k"]; k.kind = p["kind"]; contacts.push_back(k); }
}
double Gear::maxBrakeTemp() const { double m = -99; for (auto& w : wheel) if (w.braked) m = std::max(m, w.temp); return m; }
double Gear::gas(const Leg& l, double s) const {
    double f = l.C / std::max(l.L - std::min(s, l.stroke), 0.02) * (l.flatStrut ? 0.25 : 1);
    if (s > l.stroke) f += 6e7 * (s - l.stroke);
    return f;
}
void Gear::init(bool down) {
    for (auto& l : leg) { l.s = l.sd = l.bpd = l.load = l.steer = 0; l.bp = l.bogie ? trim_[&l - leg] : 0; l.ext = down ? 1 : 0; l.door = 0; l.wow = l.collapsed = l.doorLost = l.jam = l.flatStrut = false; l.strength = 1; l.peak = l.side = l.sidePeak = 0; }
    for (auto& w : wheel) { w.w = w.ang = w.ux = w.uy = w.N = w.brk = w.slip = w.flat = w.skid = 0; w.lim = 1; w.rim = 15; }
    for (auto& c : contacts) { c.hit = c.gone = false; c.sink = c.d = c.v = c.Fn = c.E = c.maxSink = 0; c.touches = 0; c.p = c.p0; }
    antiskid = brakesOk = true; event.clear(); tdSink = 0; tdNz = 1; abPress_ = 0; autobrakeActive = 0; abWasGs_ = false; wasWow_ = true; airT_ = noWowT_ = 0; pedL_ = pedR_ = 0;
}
// total static strut loads for a cg height h above level ground and pitch theta; also leaves the struts at the matching compression
V3 Gear::staticLoads(double h, double th, const State& s, double& m) {
    double F = 0; m = 0;
    for (int q = 0; q < n; q++) {
        Leg& l = leg[q];
        const Wheel& w = wheel[(size_t)l.first]; double xb = -(l.pos.x - s.cgx), zb = -(l.pos.z - s.cgz);
        double kt = w.kt * l.count, lo = 0, hi = l.stroke + 0.1, W = l.mu * kG;
        auto tyre = [&](double st) { double zn = -std::sin(th) * xb + std::cos(th) * (zb - st); return std::max(0.0, kt * (zn + w.R - h)); };
        for (int i = 0; i < 50; i++) { double md = 0.5 * (lo + hi); (tyre(md) - W > gas(l, md) ? lo : hi) = md; }
        l.s = 0.5 * (lo + hi); double N = tyre(l.s); l.load = N; l.wow = N > 0; l.bp = l.bogie ? -th : 0; l.sd = l.bpd = 0; F += N; m += N * (xb * std::cos(th) + (zb - l.s) * std::sin(th));
    }
    return {0, 0, F};
}
double Gear::solveStance(State& s, const GroundPlane* g, double& theta) {
    (void)g; double h = 5.5, th = 0; const double W = s.mass * kG;
    auto height = [&](double t) { double lo = 2, hi = 10, m; for (int i = 0; i < 50; i++) { h = 0.5 * (lo + hi); (staticLoads(h, t, s, m).z > W ? lo : hi) = h; } staticLoads(h, t, s, m); return m; };
    double lo = -4 * kRad, hi = 6 * kRad; for (int i = 0; i < 50; i++) { th = 0.5 * (lo + hi); (height(th) > 0 ? lo : hi) = th; }  // net nose-up moment -> pitch up further
    for (auto& w : wheel) { w.w = 0; w.N = leg[w.leg].load / leg[w.leg].count; }
    theta = th; return h;
}
void Gear::retract(double dt, const State& s, const GearIn& in) {
    const double tDoor = 2.5; const double tMove[kLegs] = {7.5, 9.0, 9.4, 9.2, 9.6}; bool lock = s.wow && !in.gearDown;
    for (int i = 0; i < n; i++) {
        Leg& l = leg[i]; if (l.collapsed || l.jam) continue; const bool hyd = i > 2 ? in.hydBody : in.hydGear, grav = i == 1 || i == 2 ? in.gravityW : in.gravity; double tgt = in.gearDown || lock || grav ? 1 : 0; bool move = std::fabs(l.ext - tgt) > 1e-6;
        double sp = grav ? 0.55 : hyd && !in.inhibit ? 1.0 : 0.0;                                                      // gravity extension unlocks doors and legs, they fall; the doors stay open
        if (move) { l.door = std::min(1.0, l.door + dt / tDoor * sp); if (l.door >= 1) l.ext = seek(l.ext, tgt, sp / tMove[i], dt); }
        else if (in.bayDoor && i > 0 && s.wow) l.door = std::min(1.0, l.door + dt / tDoor * 0.5 * hyd); else l.door = std::max(0.0, l.door - dt / tDoor * (hyd && !grav ? 1 : 0));
    }
}
void Gear::step(double dt, State& s, const GearIn& in, const GroundPlane* g, V3& Fo, V3& Mo) {
    retract(dt, s, in); Fo = {}; Mo = {};
    // ---- steering
    double v = std::max(0.0, s.uvw.x), kt = v / kKt;
    Leg& nl = leg[0];
    double auth = lerp(1.0, 0.0, clamp((kt - 30) / 70, 0, 1)), ped = pedalSteer_ * lerp(1.0, 0.0, clamp((kt - 100) / 40, 0, 1));
    double sc = in.steerAutoOn ? in.steerAuto : sgn(in.tiller) * std::pow(std::fabs(in.tiller), 1.5) * steerMax_ * auth + in.pedal * ped;
    if (!nl.wow || nl.ext < 0.999) sc = 0;
    if (in.tug) nl.steer = seek(nl.steer, clamp(in.tugSteer, -steerMax_, steerMax_), 9, dt); else nl.steer = seek(nl.steer, clamp(sc, -steerMax_, steerMax_), in.hydSteer && in.nws ? steerRate_ : 0, dt);
    if (aftSteer_ > 0) { const double a = std::fabs(nl.steer), t = in.hydBody && in.nws && a > 13 ? -(a - 13) / (steerMax_ - 13) * sgn(nl.steer) * aftSteer_ : 0; for (int i = 1; i < 3; i++) leg[i].steer = seek(leg[i].steer, t, 4, dt); }      // 777: the rear axles of the main gear steer once the nose wheels are past 13 degrees
    if (bodySteer_ > 0) { const double t = kt < 40 && in.hydBody && in.nws && std::fabs(nl.steer) > 20 ? -clamp((std::fabs(nl.steer) - 20) / 50, 0, 1) * sgn(nl.steer) * bodySteer_ : 0; for (int i = 3; i < n; i++) leg[i].steer = seek(leg[i].steer, t, 4, dt); }      // the last axle of the body gear turns the other way once the nose wheels are past 20 degrees
    // ---- brake commands (0..1 of max torque)
    bool mainWow = (leg[1].wow || (n == 5 && leg[3].wow)) && (leg[2].wow || (n == 5 && leg[4].wow));
    if (in.autobrake > 0 && in.gndSpoilers && mainWow && v > 5) {
        bool rto = in.autobrake == 3 && !in.landHi;
        if (!autobrakeActive && (!rto || v > 72 * kKt)) { autobrakeActive = in.landHi ? 2 : in.autobrake; abPress_ = 0; abT_ = 0; }
    }
    if (autobrakeActive && (in.autobrake == 0 || !mainWow || !in.gndSpoilers || std::max(in.brakeL, in.brakeR) > 0.35 || v < 0.3)) autobrakeActive = 0;
    if (autobrakeActive) {
        abT_ += dt; double tgt = in.abDecel >= 0 ? in.abDecel : abDecel_[std::min(autobrakeActive, 3)], dec = -s.vdot; const bool wait = in.abDecel < 0 && abT_ < (autobrakeActive == 1 ? 4 : 2);                    // LO starts to brake 4 s, MED 2 s after the ground spoilers are out
        if (in.abRamp) tgt = std::min(tgt, 1.27 * std::max(0.0, abT_ - 1.6));                      // Boeing: from the landing distances of the 737 handbook for 1, 2, 3 and MAX
        if (autobrakeActive == 3 || in.abFull) abPress_ = seek(abPress_, 1, 2.0, dt); else if (wait || in.abDecel == 0) abPress_ = seek(abPress_, 0, 1.0, dt);
        else abPress_ = clamp(abPress_ + (tgt - dec) * 0.28 * dt * (v > 8 ? 1.0 : 0.4), 0, 1);
    } else abPress_ = seek(abPress_, 0, 1.5, dt);
    const double acc = clamp((in.accu - 900) / 1600, 0, 1), hyd = in.hydBrake ? 1 : 0.6 * acc;                              // without hydraulics the accumulators brake, as long as they last
    pedL_ = seek(pedL_, std::max(in.park ? acc : clamp(in.brakeL, 0, 1) * hyd, abPress_), 3.0, dt); pedR_ = seek(pedR_, std::max(in.park ? acc : clamp(in.brakeR, 0, 1) * hyd, abPress_), 3.0, dt);

    const int nsub = 8; const double h = dt / nsub; const Rot R(s.phi, s.theta, s.psi);
    V3 fSum{}, mSum{};
    double loadAvg[kLegs] = {}, sideAvg[kLegs] = {}; const bool lake = g[0].type == 2 && g[1].type == 2 && g[2].type == 2; bool anyWow = false; double sinkNow = 0, onL = 0, plan = 0;
    for (int i = 0; i < n; i++) {
        Leg& l = leg[i]; const double trim = trim_[i]; const bool pedR = sideOf(i); const V3 pb{-(l.pos.x - s.cgx), l.pos.y - s.cgy, -(l.pos.z - s.cgz)};
        const GroundPlane& gp = g[i]; const V3 up = gp.up; const V3 om0{s.p, s.q, s.r};
        if (l.ext < 0.999 || l.collapsed) { l.s = l.sd = 0; l.load = 0; l.wow = false; l.bp = lag(l.bp, l.bogie ? trim * l.ext : 0, 0.5, dt); for (int k = 0; k < l.count; k++) { Wheel& w = wheel[(size_t)(l.first + k)]; w.w = lag(w.w, 0, 1.5, dt); w.N = w.ux = w.uy = w.slip = 0; w.ang = std::fmod(w.ang + w.w * dt * kDeg, 360); w.temp = lag(w.temp, 15, 1400, dt); } continue; }
        // specific force at the leg, along "up" of the body
        V3 ang{s.pdot, s.qdot, s.rdot}; V3 aLeg = s.aBody + cross(ang, pb) + cross(om0, cross(om0, pb)); double fUp = -aLeg.z;
        const V3 upB = R.inv(up);
        const double st = l.steer * kRad * (i == 0), cs = std::cos(st), ss = std::sin(st);
        V3 fwdB{cs, ss, 0}; const V3 exL = unit(fwdB - upB * dot(fwdB, upB)), eyL = cross(exL, upB); V3 exA = exL, eyA = eyL; if (i > 0 && std::fabs(l.steer) > 0.01) { const double sa = l.steer * kRad; const V3 fa{std::cos(sa), std::sin(sa), 0}; exA = unit(fa - upB * dot(fa, upB)); eyA = cross(exA, upB); }
        const V3 legN = R.fwd({pb.x, pb.y, 0});                                                                          // plane is referenced at the leg position
        const V3 aN = R.fwd(s.aBody) + V3{0, 0, kG}, aB = R.inv(aN);                                                      // the integrator applies these loads one step later: predict the body motion by that step
        const double typeGrass = gp.type == 1 ? 1 : 0;
        double c1 = l.c1 * (0.3 + 1.7 * std::pow(clamp(l.s / l.L, 0, 1), 2));
        double rz[8] = {}, rv[8] = {}, lit[8] = {}, ls[8] = {}, lv = 0;                                                   // unevenness under each wheel and how fast it changes; wheels that run over the centre-line lights
        if (gp.amp > 0 || gp.lights) {
            const V3 vL = R.fwd(s.uvw + cross(om0, pb)); const double tm = in.tSince + 1.5 * dt; lv = vL.x * gp.cd + vL.y * gp.sd;
            for (int k = 0; k < l.count; k++) {
                const Wheel& w = wheel[(size_t)(l.first + k)]; const double wx = w.dx * std::cos(l.bp); const V3 o = R.fwd({wx * cs - w.dy * ss, wx * ss + w.dy * cs, 0}); double gn, ge;
                if (gp.amp > 0) { rz[k] = gp.amp * rough_.at(gp.pn + o.x + vL.x * tm, gp.pe + o.y + vL.y * tm, gn, ge); rv[k] = gp.amp * (gn * vL.x + ge * vL.y); }
                if (gp.lights) { const double y = gp.y - o.x * gp.sd + o.y * gp.cd; lit[k] = clamp((0.67 * w.wid + 0.10 - std::fabs(y - gp.off)) / 0.10, 0, 1); ls[k] = gp.s + o.x * gp.cd + o.y * gp.sd; if (i == 0) onL = std::max(onL, lit[k]); }
            }
        }
        for (int sub = 0; sub < nsub; sub++) {
            double tau = (sub + 0.5) * h + dt, N = 0, Mb = 0; V3 fl{}, ml{};
            const V3 uvw = s.uvw + aB * tau, om = om0 + ang * tau; const double cgH = s.alt - (s.vNed.z + 0.5 * aN.z * tau) * tau, sbp = std::sin(l.bp), cbp = std::cos(l.bp);
            for (int k = 0; k < l.count; k++) {
                Wheel& w = wheel[(size_t)(l.first + k)]; const V3 &ex = w.aft ? exA : exL, &ey = w.aft ? eyA : eyL;
                double wx = w.dx * cbp, wzUp = w.dx * sbp;
                V3 ax{pb.x + wx * cs - w.dy * ss, pb.y + wx * ss + w.dy * cs, pb.z - l.s - wzUp};                         // axle centre, body axes about cg
                V3 vAx = uvw + cross(om, ax); vAx.z -= l.sd + w.dx * cbp * l.bpd;
                V3 axN = R.fwd(ax);
                double pl = -(up.x * (axN.x - legN.x) + up.y * (axN.y - legN.y)) / up.z;                                  // NED-down offset of the terrain plane at the wheel
                double hgt = cgH - axN.z - R.fwd(cross(om, ax)).z * tau - (gp.elev - pl);
                double rvk = rv[k]; if (gp.amp > 0) hgt -= rz[k] + rv[k] * (tau - 1.5 * dt);
                if (lit[k] > 0) { const double sp = ls[k] + lv * (in.tSince + tau), ds = sp - gp.gap * std::round(sp / gp.gap); if (std::fabs(ds) < 0.3 && sp > 1 && sp < gp.len - 1) hgt -= gp.lh * lit[k] * sq(std::cos(ds / 0.3 * 0.5 * kPi)); }   /* the tyre bridges the edge of the light */
                double defl = w.R - hgt * -up.z, vn = dot(vAx, upB);
                double kt = w.kt * (1 - 0.86 * w.flat), Fn = defl > 0 ? kt * defl * (1 + 6 * std::max(0.0, defl - 0.18)) + w.flat * 1.2e7 * std::max(0.0, defl - 0.17) - 0.0085 * kt * (vn - rvk) : 0; Fn = std::max(0.0, Fn); if (lake) Fn *= 0.02;
                w.N = Fn;
                double vx = dot(vAx, ex), vy = dot(vAx, ey), re = w.R - std::min(std::max(defl, 0.0), 0.3) / 3, vsx = vx - w.w * re;
                double Fx = 0, Fy = 0;
                double spd = std::hypot(vx, vy);
                if (Fn > 1) {
                    double kx = kLong_ * Fn / sigma_, ky = w.ks * Fn / sigma_, ref = std::max(std::fabs(vx), std::fabs(w.w * re));
                    double mu = typeGrass > 0 ? lerp(0.42, 0.25, in.wet) : lerp(0.82 - 0.0022 * spd, std::max(0.14, 0.52 - 0.0048 * spd), in.wet);
                    if (gp.type == 2) mu = 0.05; mu *= 1 - 0.55 * w.flat;
                    const double film = typeGrass > 0 || gp.type == 2 ? 0 : in.water * (w.dx < -0.1 ? 0.35 : 1);          // the front wheels of a bogie clear the way for those behind
                    if (film > 1) { const double r = spd / w.vp, up1 = smooth(film, 1, 3) * smooth(r, 0.45, 1.05); mu = lerp(mu, 0.05, up1); plan = std::max(plan, up1); }                          // more water than the tread and the texture take up: the footprint floats from the front as speed rises
                    double sl = std::hypot(vsx, vy) / std::max(spd, 3.0); mu *= 1 - 0.25 * smooth(sl, 0.12, 1.0);
                    double dux = -vsx - w.ux * ref / sigma_, duy = -vy - w.uy * ref / sigma_;
                    w.ux += dux * h / (1 + ref * h / sigma_); w.uy += duy * h / (1 + ref * h / sigma_);
                    double low = 1 - smooth(spd, 1.0, 6.0);
                    Fx = kx * w.ux + low * std::min(0.06 * kx, 0.5 * w.I / (re * re * h)) * dux; /* carcass damping, limited to what the step size can follow: more makes a slowly rolling wheel chatter */ Fy = ky * w.uy + low * 0.10 * ky * duy; double cap = mu * Fn, ft = std::hypot(Fx, Fy);
                    const bool slides = ft > cap; if (typeGrass <= 0 && slides && sl > 0.2) w.skid += cap * std::hypot(vsx, vy) * h * (1 - 0.8 * in.wet); else w.skid = std::max(0.0, w.skid - 2e4 * h); /* rubber is only worn off where the tread really slides */
                    if (slides) { double q = cap / ft; Fx *= q; Fy *= q; double e = std::hypot(kx * w.ux, ky * w.uy); if (e > cap) { w.ux *= cap / e; w.uy *= cap / e; } }
                    w.slip = clamp(vsx / std::max(std::fabs(vx), 2.0), -1, 1);
                } else { w.ux = w.uy = 0; w.slip = 0; }
                // wheel spin: tyre torque, rolling resistance, brake with anti-skid
                double crr = (typeGrass > 0 ? 0.065 * (1 + 0.004 * spd) : 0.0100 * (1 + 0.016 * spd)) /* on a paved surface 1 % at walking pace, so that idle thrust keeps an airliner rolling, and as before at take-off speed */ + 0.05 * w.flat, Troll = crr * Fn * re + (Fn > 1 ? 0 : 12.0);
                double cmd = w.braked && brakesOk ? (i == 3 && n == 4 ? 0.5 * (pedL_ + pedR_) : pedR ? pedR_ : pedL_) : 0;
                if (w.braked) {
                    if (!antiskid) w.lim = 1; else if (cmd > 0.01 && vx > 4) { double es = asSlip_ - w.slip; w.lim = clamp(w.lim + clamp(es * 70, -14.0, 2.5) * h, 0.04, 1.0); if (Fn < 2e4) w.lim = 0.04; }
                    else w.lim = std::min(1.0, w.lim + 2 * h);
                }
                double Tcap = tMaxBrake_ * (1 - 0.25 * smooth(w.temp, 700, 1300) - 0.45 * smooth(w.temp, 1500, 2100)), Tb = Tcap * std::min(cmd, w.lim); w.brk = Tb / tMaxBrake_;
                w.w += -Fx * re * h / w.I;                                                                                // Fx drives the airframe, reacts on the wheel
                double d = (Tb + Troll) * h / w.I, wOld = w.w; w.w = std::fabs(w.w) <= d ? 0 : w.w - sgn(w.w) * d;
                if (Tb > 0) w.temp += Tb * std::fabs(0.5 * (wOld + w.w)) * h / (brakeMass_ * brakeCp_ * (1 + 0.0006 * std::max(0.0, w.temp - 15)));
                if (Fn > 1 && in.water > 0.5 && typeGrass <= 0 && gp.type == 0) Fx -= sgn(vx) * 0.5 * 1000 * 0.75 * w.wid * in.water * (w.dx < -0.1 ? 0.35e-3 : 1e-3) * vx * vx * (1 - 0.6 * smooth(spd / w.vp, 1.0, 1.6));   // water pushed aside (AMC 25.1591)
                V3 f = upB * Fn + ex * Fx + ey * Fy, arm = ax + upB * -(w.R - std::max(defl, 0.0));
                fl += f; ml += cross(arm, f); sideAvg[i] += Fy / nsub; N += -f.z; Mb += -f.z * w.dx * cbp;
                w.ang = std::fmod(w.ang + w.w * h * kDeg, 360);
            }
            double Fd = l.sd >= 0 ? l.c2 * l.sd * l.sd + c1 * l.sd : -(l.c2r * l.sd * l.sd) + c1 * l.sd;
            double Fg = gas(l, l.s), fr = 0.05 * Fg * std::tanh(l.sd / 0.012);
            double Fs = Fg + Fd + fr; if (l.s < 0) Fs += 2.5e7 * l.s + 3e5 * l.sd;
            double sdd = (N - Fs) / l.mu - fUp;
            l.sd += clamp(sdd, -5000, 5000) * h; l.sd = clamp(l.sd, -15, 15); l.s = clamp(l.s + l.sd * h, -0.05, l.stroke + 0.25);
            if (l.bogie) { double tq = Mb - 6.0e4 * (l.bp - trim) - 2.8e4 * l.bpd; l.bpd += tq / 2200 * h; l.bpd = clamp(l.bpd, -12, 12); const double stop = std::max(20 * kRad, std::fabs(trim) + 6 * kRad); l.bp = clamp(l.bp + l.bpd * h, -stop, stop); if (std::fabs(l.bp) >= stop) l.bpd = 0; }
            double corr = -l.mu * sdd;                                                                                   // momentum-consistent axial load on the sprung airframe
            fl.z -= corr; ml += cross(pb, V3{0, 0, -corr});
            fSum += fl * (1.0 / nsub); mSum += ml * (1.0 / nsub); loadAvg[i] += N / nsub;
        }
        l.load = loadAvg[i]; l.peak = std::max(l.peak, l.load); l.side = sideAvg[i]; l.sidePeak = std::max(l.sidePeak, std::fabs(l.side));
        if (lake) { const Wheel& w = wheel[(size_t)l.first]; double dep = clamp(gp.elev - (s.alt - R.fwd({pb.x, pb.y, pb.z - l.s}).z) + w.R, 0, 1.5), vx = dot(s.uvw, exL); V3 f = exL * -clamp(300 * dep * (i ? 1.9 : 0.8) * vx * std::fabs(vx), -4e6, 4e6), arm{pb.x, pb.y, pb.z - l.s}; fSum += f; mSum += cross(arm, f); l.sidePeak = std::max(l.sidePeak, norm(f)); }
        if (i == 0 && in.tug && l.wow) { V3 arm{pb.x, pb.y, pb.z - l.s}; double vx = dot(s.uvw + cross(om0, arm), exL), vt = -in.tugV / std::max(0.35, std::cos(st)); V3 f = exL * clamp((vt - vx) * 9e5 - (in.tugV > 0.02 ? 3e4 : 0), -2.6e5, 2.6e5); fSum += f; mSum += cross(arm, f); }
        bool w0 = l.wow; l.wow = l.load > (w0 ? 4e3 : 2.5e4); anyWow |= l.wow;
        if (i > 0 && l.wow && !w0) sinkNow = std::max(sinkNow, -dot(R.fwd(s.uvw + cross(om0, pb)), up));
        for (int k = 0; k < l.count; k++) { Wheel& w = wheel[(size_t)(l.first + k)]; w.rim = lag(w.rim, lerp(s.T - 273.15, w.temp, 0.34), 420, dt); if (w.braked) w.temp = lag(w.temp, s.T - 273.15, 2100 / (1 + 0.03 * s.tas + (in.fan && l.ext > 0.9 ? 1.6 : 0)), dt); }
    }
    onLights = lag(onLights, leg[0].wow ? onL : 0, 0.12, dt); planing = lag(planing, plan, 0.15, dt);
    s.wowNose = leg[0].wow; s.wowL = leg[1].wow; s.wowR = leg[2].wow; if (n == 5) { s.wowL |= leg[3].wow; s.wowR |= leg[4].wow; } s.wow = s.wowL || s.wowR || (s.wowNose && anyWow);
    if (s.wow) { noWowT_ = 0; } else noWowT_ += dt;
    if (sinkNow > 0 && !wasWow_ && (s.wowL || s.wowR)) { tdSink = sinkNow; tdSeq++; tdNz = s.nz; tdRoll = s.phi * kDeg; tdPitch = s.theta * kDeg; tdDrift = std::atan2(s.uvw.y, std::max(s.uvw.x, 5.0)) * kDeg; if (sinkNow > 3.05) event = "HARD LANDING"; }
    if (tdSeq && s.wowTime < 0.8 && s.wow) tdNz = std::max(tdNz, s.nz);                                                                       // peak while the struts take the load
    if (s.wowL || s.wowR) wasWow_ = true; else if (noWowT_ > 0.5) wasWow_ = false;
    // ---- structure touching the ground: spring + damping normal to the surface, friction; what breaks is decided by Damage
    tailGap = 99;
    for (auto& c : contacts) {
        c.Fn = c.d = 0; if (c.gone) { c.hit = false; continue; }
        V3 b{-(c.p.x - s.cgx), c.p.y - s.cgy, -(c.p.z - s.cgz)}, bn = R.fwd(b); GroundPlane gp = g[legUnder(c.p)]; double pl = 0;
        // the ground right below this point; the plane under the nearest leg is only good enough without a probe (it is wildly wrong next to a steep bank)
        if (!(probe && probe(bn.x, bn.y, gp))) { V3 legN; const Leg& l = leg[legUnder(c.p)]; legN = R.fwd({-(l.pos.x - s.cgx), l.pos.y - s.cgy, 0}); pl = -(gp.up.x * (bn.x - legN.x) + gp.up.y * (bn.y - legN.y)) / gp.up.z; }
        double d = (gp.elev - pl) - (s.alt - bn.z); if (c.kind == "tail") tailGap = std::min(tailGap, -d);
        if (d <= 0) { c.hit = false; continue; }
        V3 vb = s.uvw + cross({s.p, s.q, s.r}, b), vn = R.fwd(vb); V3 upN = gp.up; double sink = -dot(vn, upN); V3 vt = vn + upN * sink; double sp = norm(vt), Fn, Ft;
        if (!c.hit) { c.hit = true; c.sink = sink; c.touches++; if (c.kind == "tail") event = "TAIL STRIKE"; else if (c.kind == "pod") event = "ENGINE POD STRIKE"; else if (c.kind == "tip") event = "WINGTIP STRIKE"; }
        c.maxSink = std::max(c.maxSink, sink); c.d = d; c.v = sp; c.type = gp.type;
        if (gp.type == 2) { double q = 500 * sp * sp; Fn = clamp(0.0625 * c.k * std::min(d, 6.0) * (1 + 0.0004 * sp * sp) + 0.05 * c.k * sink, 0, 1.2e7); Ft = std::min(q * (0.05 + 0.35 * std::min(d, 2.0)), 0.9 * Fn + 4e4 * sp); }                                           // water: buoyancy, planing lift, drag of the wetted part
        else { const double Fc = 0.45 * c.k; Fn = clamp(c.k * d + 0.12 * c.k * sink, 0, Fc + 0.8 * c.k * std::max(0.0, d - 1.2)); Fn = std::min(Fn, 3e7);   // frames and skin crush at a constant load until the floor is reached
             Ft = Fn * (gp.type == 1 ? 0.55 : 0.40) * smooth(sp, 0, 1.5); }
        c.Fn = Fn; c.E += Ft * sp * dt; V3 fb = R.inv(upN * Fn - unit(vt) * Ft); fSum += fb; mSum += cross(b, fb);
    }
    Fo = fSum; Mo = mSum;
}
}  // namespace fdm
