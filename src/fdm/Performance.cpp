#include "Performance.h"
namespace fdm {
SpeedModel::SpeedModel(const json& c) {
    auto& j = c["speeds"]; auto& a = c["aero"]; auto& l = c["limits"];
    clmax = a["clmax_1g"].get<std::vector<double>>(); vfe = l["vfe_kt"].get<std::vector<double>>(); for (auto& v : vfe) v *= kKt;
    alphaProt = a["alpha_prot"].get<std::vector<double>>(); alphaFloor = a["alpha_floor"].get<std::vector<double>>(); alphaMax = a["alpha_max"].get<std::vector<double>>(); alphaStall = a["alpha_stall"].get<std::vector<double>>();
    auto mach = a["mach"].get<std::vector<double>>(); clmaxM = Table1(mach, a["clmax_mach"].get<std::vector<double>>()); protM = Table1(mach, a["alpha_prot_mach"].get<std::vector<double>>()); maxM = Table1(mach, a["alpha_max_mach"].get<std::vector<double>>());
    if (a.contains("cl_spoiler")) { clSp = a["cl_spoiler"].get<std::vector<double>>(); std::vector<double> x, y; for (auto& r : a["spoiler_alpha"]) { x.push_back(r[0]); y.push_back(r[1]); } spAl = Table1(x, y); const json& u = c["surfaces"]; spMx = std::sin((double)u["spoiler_ground"] * kRad); spW = u.value("spoiler_weight", std::vector<double>{1.2, 1.2, 1, 1, 0.95, 0.9, 0.75, 0.7}); }
    if (j.contains("boeing")) { const json& q = j["boeing"]; bo = true; levConf = c["surfaces"]["lever_conf"].get<std::vector<double>>(); vfeLev = l["vfe_lever_kt"].get<std::vector<double>>(); for (auto& v : vfeLev) v *= kKt; manAdd = q["man_add_kt"].get<std::vector<double>>(); for (auto& v : manAdd) v *= kKt; if (q.contains("man_heavy")) for (auto& r : q["man_heavy"]) manHeavyM.push_back(r[0].get<double>() * 1000), manHeavyV.push_back(r[1].get<double>() * kKt); toDet = q["takeoff"].get<std::vector<int>>(); ldDet = q["landing"].get<std::vector<int>>(); refDet = q["ref"]; ldgDet = q.value("landing_default", refDet); vrefK = q.value("vref", 1.23); manF = q.value("f", 3); if (q.contains("cl_ref")) clRef = q["cl_ref"].get<std::vector<double>>(); }
    if (bo) { warnM = Table1(mach, a["alpha_warn_mach"].get<std::vector<double>>()); if (a.contains("lift_curve")) { const json& q = a["lift_curve"]; auto v = [&](const char* n) { return q[n].get<std::vector<double>>(); }; lc0 = v("cl0"); lcS = v("slope"); lcX = v("clmax"); lcR = v("round"); lcM[0] = Table1(mach, v("cl0_mach")); lcM[1] = Table1(mach, v("slope_mach")); lcM[2] = Table1(mach, v("clmax_mach")); lcM[3] = Table1(mach, v("round_mach")); } }
    cla = a["cla"]; S = a["s"]; kSb = j.value("vls_speedbrake", 0.0022); vmo = (double)l["vmo_kt"] * kKt; mmo = l["mmo"]; vle = (double)l["vle_kt"] * kKt; mle = l["mle"];
    fVls = j["vls"]; fVlsTo = j["vls_to"]; fVlsClean = j["vls_clean"]; fF = j["f"]; fS = j["s"]; fF2 = j.value("f_app2", 0.0); fF3 = j.value("f_app3", 0.0); fSa = j.value("s_app", fS); gdCl = j["green_dot_cl"]; gdAlt = j.value("green_dot_alt", 0.0) * kKt / (1000 * kFt); vmca = (double)j["vmca_kt"] * kKt; vmcg = (double)j["vmcg_kt"] * kKt; vmcl = (double)j["vmcl_kt"] * kKt;
    kV2 = j["v2"]; v2Min = j["v2_vmca"]; dVr = (double)j["v2_minus_vr_kt"] * kKt; dVrL = std::max(dVr, j.value("v2_minus_vr_light_kt", 0.0) * kKt); { std::vector<double> x, y[3]; if (j.contains("v1_ratio")) for (auto& r : j["v1_ratio"]) { x.push_back((double)r[0] * 1000); for (int k = 0; k < 3; k++) y[k].push_back(r[k + 1]); } else { const double a = j["v1_vr"][0], b = j["v1_vr"][1]; x = {120000, 200000, 280000}; for (auto& v : y) v = {a - b, a, a + b}; } for (int k = 0; k < 3; k++) v1R[k] = Table1(x, y[k]); } if (j.contains("v2_by_weight")) v2W = Table1(j["v2_by_weight"]); if (j.contains("v2_vr_by_weight")) dVrW = Table1(j["v2_vr_by_weight"]); vappAdd = (double)j["vapp_add_kt"] * kKt;
}
double SpeedModel::vs1g(double m, int conf, double pAlt) const {
    double W = m * kG;
    if (conf > 0) return std::sqrt(2 * W / (1.225 * S * clmax[(size_t)conf]));
    double p = isaPressure(pAlt), M = 0.2;
    for (int i = 0; i < 12; i++) M = lerp(M, std::sqrt(W / (0.7 * p * S * std::max(0.3, clmaxM(M)))), 0.7);
    return casFromMach(std::min(M, 0.95), p);
}
double SpeedModel::spoilerLift(const State& s, const Surfaces& f, int c) const {
    double k = 0; const size_t n = std::min((size_t)s.lay.spl, spW.size()); for (size_t i = 0; i < n; i++) k += spW[i] / (double)s.lay.spl * std::pow(std::max(0.0, std::sin(std::min(f.spL[i], f.spR[i]) * kRad)) / spMx, 0.85); return -clSp[(size_t)c] * k;      // both sides alike; roll spoilers do not count
}
double SpeedModel::greenDot(double m, double pAlt) const {                                              // one lift coefficient at all heights; A330, A340 (green_dot_alt): with 1 kt per 1000 ft above FL200, because the best one falls with the Mach number
    auto cas = [&](double p) { return casFromMach(std::min(std::sqrt(m * kG / (0.7 * p * S * gdCl)), mmo - 0.05), p); }; const double p = isaPressure(pAlt), v = cas(p); if (gdAlt <= 0 || pAlt <= 20000 * kFt) return v;
    return std::max(v, std::min(cas(101325) + gdAlt * (pAlt - 20000 * kFt), casFromMach(mmo - 0.05, p)));
}
void SpeedModel::takeoff(double m, int conf, double pAlt, double slope, bool wet, Speeds& o) const {
    if (bo) { size_t k = 0; for (size_t n = 0; n < toDet.size(); n++) if (toDet[n] <= det && (toDet[k] > det || toDet[n] > toDet[k])) k = n;      // the list begins with the usual setting, it is not in order
        const double vs = vsRef(m, levConf[(size_t)toDet[k]], pAlt), t = m / 1000 / sq(vmcF);      // light for its thrust an aircraft gains more speed between VR and 35 ft: V2 is set higher and VR lower
        o.v2 = std::max((v2W.empty() ? kV2 : v2W(t)) * vs, v2Min * vmca * vmcF); o.vr = std::max(o.v2 - (dVrW.empty() ? dVr : dVrW(t) * kKt), 1.05 * vmca * vmcF); const double r = clamp(v1R[std::min<size_t>(k, 2)](m / sq(vmcF)) + 0.3 * slope - (wet ? 0.05 : 0), 0.80, 1.0); o.v1 = clamp(o.vr * r, std::min(vmcg * vmcF, o.vr), o.vr); return; }
    int c = (int)clamp(conf, 1, 3) + 1;   /* lever 1 on the ground is CONF 1+F (index 2), lever 2 CONF 2 (3), lever 3 CONF 3 (4) */ double vs = vs1g(m, c, pAlt);
    o.v2 = std::max(kV2 * vs, v2Min * vmca * vmcF); o.vr = std::max(o.v2 - dVr, 1.05 * vmca * vmcF); double ratio = clamp(v1R[c - 2](m / sq(vmcF)) + 0.3 * slope - (wet ? 0.05 : 0), 0.80, 1.0);
    if (const double e = o.vr - (kV2 * vs - dVr); dVrL > dVr && e > 0) o.v2 = std::max(o.v2, o.vr + std::min(dVr + e, dVrL));      // VR held up by VMCA: the lighter the aircraft, the more speed it gains between rotation and 35 ft, and V2 is not less than that (CS-25.107(c))
    o.v1 = clamp(o.vr * ratio, std::min(vmcg * vmcF, o.vr), o.vr);
}
void SpeedModel::step(double dt, const State& s, const Surfaces& f, int lc, bool gear, bool to, double head, Speeds& o) const {
    if (bo) { stepBoeing(dt, s, f, gear, head, o); return; }
    const int ci = (int)std::lround(clamp(f.conf, 0, 5)); double vs[6]; for (int i = 0; i < 6; i++) { vs[i] = vs1g(s.mass, i, s.pAlt); o.vsConf[(size_t)i] = vs[i]; }
    double k = f.conf, a = vs[(int)k], b = vs[std::min(5, (int)k + 1)], vsN = lerp(a, b, k - (int)k); o.vs1g = vsN;
    double fac = to && ci > 0 ? fVlsTo : ci == 0 ? fVlsClean : fVls;
    double vls = std::max(fac * vsN, to ? 0.0 : ci > 0 ? vmcl : 0.0);
    // angles of attack of the protection and of the highest lift, as in the flight control law
    const double cl0 = clamp(1 - f.conf, 0, 1); auto at = [&](const std::vector<double>& v) { const int i = std::min(4, (int)f.conf); return lerp(v[(size_t)i], v[(size_t)i + 1], clamp(f.conf - i, 0, 1)); };
    auto aProt = [&](double M) { return lerp(at(alphaProt), protM(M), cl0); }; auto aMax = [&](double M) { return lerp(at(alphaMax), maxM(M), cl0); };
    // high up the Mach number takes lift away: VLS keeps 0.2 g to the angle-of-attack protection (buffet), at most up to M 0.78
    if (const double up = smooth(s.pAlt / kFt, 15000, 20000) * cl0; up > 0 && !s.wow) { const double R = 1.2 * s.mass * kG / (0.7 * s.press * S); double M = 0.3; for (int i = 0; i < 24; i++) M = lerp(M, clamp(std::sqrt(R / std::max(0.1, clmaxM(M) / lerp(1.266, 1.17, clamp((M - 0.6) / 0.1, 0, 1)))), 0.2, 0.78), 0.5); vls = std::max(vls, lerp(vls, casFromMach(M, s.press), up)); } const double base = vls;
    // speedbrakes: the stall speed rises with the lift they take away, and VLS keeps its margin
    double sb = 1; if (!s.wow) { if (clSp.empty()) { double d = 0; for (int i = 0; i < s.lay.spl; i++) d = std::max(d, std::min(f.spL[(size_t)i], f.spR[(size_t)i])); sb = 1 + kSb * std::max(0.0, d); } else if (const double d = spoilerLift(s, f, ci); d > 0.002) {      // Mach number at which the protection is reached in level flight, without and with them: faster means a higher Mach number, where the wing gives less lift
        const double W = s.mass * kG / (0.7 * s.press * S); double M[2] = {0.3, 0.3}; for (int k = 0; k < 2; k++) for (int i = 0; i < 14; i++) { const double m = M[k], cp = lerp(at(clmax), clmaxM(m), cl0) / lerp(1.266, 1.17, cl0 * clamp((m - 0.6) / 0.1, 0, 1)) - (k ? d * spAl(aProt(m)) : 0); M[k] = lerp(m, std::min(0.95, std::sqrt(W / std::max(cp, 0.1))), 0.6); }
        sb = clamp(casFromMach(M[1], s.press) / std::max(1.0, casFromMach(M[0], s.press)), 1, 1.6);
            vls = lerp(vls * sb, std::max(base, 1.05 * casFromMach(M[1], s.press)), smooth(s.pAlt / kFt, 15000, 25000) * cl0); }      /* high up, where the wing loses far more lift: 5 % above the protection; closer to it the speedbrakes go in by themselves */ if (clSp.empty()) vls *= sb; }
    o.vls = o.vls > 0 ? lag(o.vls, vls, 1.0, dt) : vls;
    double p = s.press, vm = std::min(vmo, casFromMach(mmo, p)); if (ci > 0 || lc > 0) vm = std::min(vm, vfe[(size_t)std::max(ci, 1)]); if (gear) vm = std::min(vm, std::min(vle, casFromMach(mle, p)));
    o.vmax = vm; int next = lc == 0 ? 1 : lc == 1 ? 3 : lc + 1; o.vfeNext = lc < 4 ? vfe[(size_t)std::min(next, 5)] : 0;
    o.gd = greenDot(s.mass, s.pAlt); o.s = std::min((dep ? fS : fSa) * vs[0], 0.97 * vfe[1]); o.f = std::max(fF * vs[2], 1.1 * vmcl); if (!dep && fF2 > 0) o.f = lc < 3 ? std::min(std::max(fF2 * vs[3], vmcl + 10 * kKt), vfe[4] - 2 * kKt) : std::min(std::max(fF3 * vs[4], vmcl + 5 * kKt), vfe[5] - 2 * kKt);      // F on the approach belongs to the flaps that are out: with CONF 2 it leaves room to CONF 1 (Airbus Safety First 24), never above the placard of the next setting
    o.vref = std::max(fVls * vs[5], vmcl); double vlsL = std::max(fVls * vs[lc == 3 || (ldg3 && lc < 4) ? 4 : 5], vmcl);      /* VAPP of the landing setting chosen by the crew, from the beginning of the flight on; VREF stays that of CONF FULL */ o.vapp = vlsL + clamp(std::max(vappAdd, head / 3), vappAdd, 15 * kKt);
    // speeds of the angle-of-attack protection and of the highest lift (stall warning outside normal law): from the measured angle of attack and lift, as the flight control computers do,
    // so they rise in turns, gusts and with the speedbrakes; the Mach number falls with the speed on the way there
    double vp = 1.125 * vsN * sb, vw = 1.02 * vsN * sb; o.vfloor = 1.06 * vsN * sb;
    if (!s.wow && s.cas > 40 && s.airTime > 1) {
        const double k = 0.95 * cla * kRad, al = s.alpha * kDeg, CL = std::max(s.cl, 0.02); auto speed = [&](bool top) { double V = s.cas; for (int i = 0; i < 8; i++) { const double M = s.mach * V / s.cas, p = aProt(M), a = !top ? p : warnDeg > 0 ? warnDeg : aMax(M), g = CL + k * (std::min(a, p) - al) + 0.75 * k * std::max(0.0, a - p); V = lerp(V, s.cas * std::sqrt(CL / std::max(g, 0.05)), 0.6); } return V; };
        vp = clamp(speed(false), 0.4 * vp, 1.8 * vp); vw = std::min(clamp(speed(true), 0.4 * vw, 1.8 * vw), vp);
    }
    o.vprot = o.vprot > 0 ? lag(o.vprot, vp, 0.5, dt) : vp; o.vsw = o.vsw > 0 ? lag(o.vsw, vw, 0.5, dt) : vw;
}
double SpeedModel::wingLift(double al, double conf, double M) const {
    if (lc0.empty()) return cla * kRad * al;
    auto curve = [&](double c0, double sl, double mx, double r) { const double am = (mx - c0) / sl + r; return al <= am - 2 * r ? c0 + sl * al : mx - sl * sq(std::min(al - am, 0.0)) / (4 * r); }; auto clean = [&](double m) { return curve(lcM[0](m), lcM[1](m), lcM[2](m), lcM[3](m)); };
    const double c0 = clean(0.2); auto at = [&](size_t k) { return k == 0 ? 0 : curve(lc0[k], lcS[k], lcX[k], lcR[k]) - c0; }; const size_t k = (size_t)clamp(conf, 0, 4); return clean(M) + lerp(at(k), at(k + 1), clamp(conf - (double)k, 0, 1));
}
// Boeing: VREF = 1.23 VS1g with landing flaps; the manoeuvring speed of every flap position is VREF of the reference position plus a fixed amount. The lowest manoeuvring speed (top of the amber band)
// keeps 1.3 g to the stick shaker (40 degrees of bank), high up 1.3 g to the buffet.
void SpeedModel::stepBoeing(double dt, const State& s, const Surfaces& f, bool gear, double head, Speeds& o) const {
    for (int i = 0; i < 6; i++) o.vsConf[(size_t)i] = vs1g(s.mass, i, s.pAlt); const double vsN = vs1gAt(s.mass, f.conf, s.pAlt), ref = vrefK * vsRef(s.mass, levConf[(size_t)refDet], s.pAlt); o.vs1g = vsN; o.det = det; o.ldgDet = ldgDet; o.landing = false; for (int d : ldDet) o.landing |= d == det;
    double more = 0; for (size_t i = 0; i + 1 < manHeavyM.size(); i++) if (s.mass > manHeavyM[i]) more = lerp(manHeavyV[i], manHeavyV[i + 1], clamp((s.mass - manHeavyM[i]) / (manHeavyM[i + 1] - manHeavyM[i]), 0, 1));
    const size_t nd = std::min(levConf.size(), o.manV.size()); for (size_t d = 0; d < nd; d++) { bool ld = false; for (int q : ldDet) ld |= (size_t)q == d; o.manV[d] = ld ? std::max(vrefK * vsRef(s.mass, levConf[d], s.pAlt), vmcl) : std::max(ref + manAdd[d] + more, vmcl); }
    o.man = o.manV[(size_t)det]; o.up = o.gd = o.manV[0]; o.s = o.manV[1]; o.f = o.manV[(size_t)manF]; const int ld = o.landing ? det : ldgDet; o.vref = o.manV[(size_t)ld]; o.vapp = o.vref + clamp(0.5 * head, 5 * kKt, 20 * kKt);
    const double cl0 = clamp(1 - f.conf, 0, 1); auto at = [&](const std::vector<double>& v) { const int i = std::min(4, (int)f.conf); return lerp(v[(size_t)i], v[(size_t)i + 1], clamp(f.conf - i, 0, 1)); };
    double sb = 1, out = 0; if (!s.wow && !clSp.empty()) { const double d = spoilerLift(s, f, (int)std::lround(clamp(f.conf, 0, 5))); out = clamp(d / 0.1, 0, 1); if (d > 0.002) sb = std::sqrt(1 / clamp(1 - d / std::max(0.4, lerp(at(clmax), clmaxM(s.mach), cl0)), 0.4, 1)); }
    double m13 = std::sqrt(1.3 / (s.wow ? 1.0 : clamp(s.nzS, 0.7, 1.6))), vw = 1.05 * vsN * sb;                                                                              // stick shaker, on the ground and right after lift-off from the weight, in flight from the measured angle of attack
    if (!s.wow && s.cas > 40 && s.airTime > 1 && warnDeg > 0) {      // the Mach number falls with the speed on the way there, and the angle of the shaker grows; .95: what the trimmed tailplane takes back
        const double CL = std::max(s.cl, 0.02), L0 = wingLift(s.alpha * kDeg, f.conf, s.mach); auto at1 = [&](double n) { double V = s.cas; for (int i = 0; i < 12; i++) { const double M = std::min(s.mach * V / s.cas, 0.95), aw = warnDeg + cl0 * (warnM(M) - warnM(s.mach)); V = lerp(V, s.cas * std::sqrt(n * CL / std::max(CL + 0.95 * (wingLift(aw, f.conf, M) - L0), 0.05)), 0.6); } return clamp(V, 0.4 * vw, 1.8 * vw); }; const double n = 1.3 / clamp(s.nzS, 0.7, 1.6), v13 = out > 0 ? at1(n) : 0; vw = at1(1);
        m13 = lerp(std::sqrt(n), v13 / vw, out);      // speedbrakes out: the 1.3 g are looked for at their own Mach number, for fast and high the wing has less left there than at the shaker speed
    }
    double low = vw * m13;      /* the margin is meant for straight flight: it does not rise again in a turn */ if (const double up = smooth(s.pAlt / kFt, 15000, 22000) * cl0; up > 0 && !s.wow) { const double R = 1.3 * s.mass * kG / (0.7 * s.press * S); double M = 0.3; for (int i = 0; i < 24; i++) M = lerp(M, clamp(std::sqrt(R / std::max(0.1, clmaxM(M))), 0.2, mmo - 0.02), 0.5); low = std::max(low, lerp(low, casFromMach(M, s.press), up)); }
    o.vsw = o.vsw > 0 ? lag(o.vsw, vw, 0.6, dt) : vw; o.vls = o.vls > 0 ? lag(o.vls, low, 1.0, dt) : low; o.vprot = o.vsw; o.vfloor = o.vsw;
    double vm = std::min(vmo, casFromMach(mmo, s.press)); if (det > 0 || f.conf > 0.5) vm = std::min(vm, vfeLev[(size_t)std::max(det, 1)]); if (gear) vm = std::min(vm, std::min(vle, casFromMach(mle, s.press))); o.vmax = vm; o.vfeNext = (size_t)det + 1 < vfeLev.size() ? vfeLev[(size_t)det + 1] : 0;
}
void Turbulence::step(double dt, double sev, double agl, double tas) {
    double V = std::max(tas, 15.0), h = clamp(agl, 6, 600), Lw = clamp(h * 0.9, 8, 530), Lu = clamp(h / std::pow(0.177 + 0.0027 * h, 1.2), 183, 530), sw = 3.4 * clamp(sev, 0, 1.5), su = sw * std::min(1.65, 1 / std::pow(clamp(0.177 + 0.0027 * h, 0.177, 1), 0.4));   // Dryden (MIL-F-8785C), near the ground with the CS-AWO 131 length scale and intensity ratio
    auto ar = [&](double& x, double L, double s) { double a = std::exp(-V / L * dt); x = a * x + s * std::sqrt(1 - a * a) * r_.gauss(); };
    ar(u_, Lu, su); ar(v_, Lu * 0.6, su); ar(w_, Lw, sw);
    const double ts = 0.22 * span / V; uS = lag(uS, u_, ts, dt); vS = lag(vS, v_, ts, dt); wS = lag(wS, w_, ts, dt);                    // finite span averages out the small eddies
    // rotary gusts: spanwise / lengthwise gradients of the same field, limited to eddies larger than the airframe
    double b = span, sp = sw * 0.8 * std::pow(kPi / (4 * b), 1.0 / 3) / std::pow(std::max(Lw, 30.0), 1.0 / 3) * 0.55; ar(p_, 4 * b / kPi, sp);
    double tq = 45.0 / V; double qn = (w_ - wF_) / tq / V, rn = (v_ - vF_) / tq / V; wF_ = lag(wF_, w_, tq, dt); vF_ = lag(vF_, v_, tq, dt);
    pG = p_; qG = lag(qG, qn, 0.12, dt); rG = lag(rG, -rn, 0.12, dt);
}
void WingFlex::step(double dt, double lL, double lR, double fL, double fR, double nz) {
    double L[2] = {lL, lR}, F[2] = {fL, fR};
    for (int i = 0; i < 2; i++) {
        double t = stat(L[i], F[i], nz), a = w1_ * w1_ * (t - x_[i]) - 2 * z1_ * zk_ * w1_ * v_[i]; v_[i] += a * dt; x_[i] += v_[i] * dt;
        double a2 = w2_ * w2_ * (a2_ * (t - x_[i]) - y_[i]) - 2 * z2_ * zk_ * w2_ * yv_[i]; yv_[i] += a2 * dt; y_[i] += yv_[i] * dt;
        x_[i] = clamp(x_[i], -4, 9); y_[i] = clamp(y_[i], -1, 1);
    }
}
}  // namespace fdm
