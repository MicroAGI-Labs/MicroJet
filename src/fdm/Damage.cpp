#include "Damage.h"
#include "Fuel.h"
#include <array>
#include <cstdio>
#include <cctype>
#include <cstring>
#include <iterator>
namespace fdm {
namespace {
std::string fmt(const char* f, double a = 0, double b = 0, double c = 0) { char t[256]; std::snprintf(t, sizeof t, f, a, b, c); return t; }
const char* SIDE[2] = {"left", "right"};
const char* Side[2] = {"Left", "Right"};
}  // namespace
const std::vector<FailureItem>& Damage::catalog() {
    static const std::vector<FailureItem> c = {
        {"engine-1", "Engines", "Engine 1 flame-out"}, {"engine-2", "Engines", "Engine 2 flame-out"}, {"birds-1", "Engines", "Bird strike, engine 1"}, {"birds-2", "Engines", "Bird strike, engine 2"}, {"birds-both", "Engines", "Flock of geese"}, {"surge-1", "Engines", "Engine 1 compressor stall"}, {"surge-2", "Engines", "Engine 2 compressor stall"}, {"oil-1", "Engines", "Engine 1 oil leak"}, {"oil-2", "Engines", "Engine 2 oil leak"}, {"fire-1", "Engines", "Engine 1 fire"}, {"fire-2", "Engines", "Engine 2 fire"}, {"burst-1", "Engines", "Engine 1 bursts"}, {"burst-2", "Engines", "Engine 2 bursts"}, {"sep-1", "Engines", "Engine 1 tears off"}, {"sep-2", "Engines", "Engine 2 tears off"},
        {"engine-3", "Engines", "Engine 3 flame-out", 3}, {"engine-4", "Engines", "Engine 4 flame-out", 4}, {"birds-3", "Engines", "Bird strike, engine 3", 3}, {"birds-4", "Engines", "Bird strike, engine 4", 4}, {"fire-3", "Engines", "Engine 3 fire", 3}, {"fire-4", "Engines", "Engine 4 fire", 4}, {"burst-3", "Engines", "Engine 3 bursts", 3}, {"burst-4", "Engines", "Engine 4 bursts", 4}, {"sep-3", "Engines", "Engine 3 tears off", 3}, {"sep-4", "Engines", "Engine 4 tears off", 4},
        {"hyd-green", "Systems", "Green hydraulic leak"}, {"hyd-yellow", "Systems", "Yellow hydraulic leak"}, {"gen-1", "Systems", "Generators of engine 1"}, {"gen-2", "Systems", "Generators of engine 2"}, {"gen-3", "Systems", "Generator of engine 3", 3}, {"gen-4", "Systems", "Generator of engine 4", 4}, {"hyd-blue", "Systems", "Blue hydraulic leak", 9}, {"hyd-4", "Systems", "Hydraulic leak, system 4", 10}, {"apu-fire", "Systems", "APU fire"}, {"cargo-fwd", "Systems", "Fire in the forward cargo hold"}, {"cargo-aft", "Systems", "Fire in the aft cargo hold"}, {"pack-1", "Systems", "Air conditioning pack 1"}, {"pack-2", "Systems", "Air conditioning pack 2"}, {"slow-leak", "Systems", "Slow cabin pressure loss"}, {"decompression", "Systems", "Explosive decompression"}, {"windshield", "Systems", "Windshield cracks"}, {"fuel-leak-l", "Systems", "Fuel leak, left wing"}, {"fuel-leak-r", "Systems", "Fuel leak, right wing"}, {"fuel-leak-eng", "Systems", "Fuel leak at engine 1"},
        {"pitot-1", "Flight controls", "One pitot tube blocked"}, {"pitot-all", "Flight controls", "All pitot tubes iced"}, {"adr-1", "Flight controls", "Air data unit 1"}, {"prims", "Flight controls", "Control computers (direct law)"}, {"prim-1", "Flight controls", "Flight control computer 1"}, {"flaps", "Flight controls", "Flaps jam"}, {"slats", "Flight controls", "Slats jam"}, {"aileron-l", "Flight controls", "Left ailerons lost"}, {"elevator-r", "Flight controls", "Right elevator lost"}, {"rudder", "Flight controls", "Rudder lost"}, {"spoilers", "Flight controls", "Half of the spoilers"},
        {"gear-nose", "Gear", "Nose gear does not move"}, {"gear-left", "Gear", "Left main gear does not move"}, {"gear-right", "Gear", "Right main gear does not move"}, {"tyre-left", "Gear", "Tyre burst, left"}, {"tyre-right", "Gear", "Tyre burst, right"}, {"antiskid", "Gear", "Anti-skid"}, {"nws", "Gear", "Nose-wheel steering"},
        {"winglet-l", "Structure", "Left wing tip breaks off"}, {"wing-r", "Structure", "Right outer wing breaks off"}, {"fin", "Structure", "Fin breaks off"}, {"tail", "Structure", "Rear fuselage breaks off"},
        {"ice", "Weather", "Severe icing"}, {"microburst", "Weather", "Microburst ahead (low level)"}, {"wake", "Weather", "Wake of an A380"}, {"lightning", "Weather", "Lightning strike"}, {"hail", "Weather", "Hail"}, {"ash", "Weather", "Volcanic ash cloud ahead"}};
    return c;
}
bool Damage::has(const FailureItem& i) const {
    if (cable_ && !std::strncmp(i.id, "prim", 4)) return false;                             // no flight control computers between yoke and surfaces
    return i.eng == 0 || (i.eng >= 9 ? lay_.nh > i.eng - 7 : i.eng <= ne_);
}
std::string Damage::hydName(int h, const char* what, bool cap) const {                      // "green hydraulic lines", "left hydraulic lines", "hydraulic lines of system A"
    const std::string n = (size_t)h < hydN_.size() ? hydN_[(size_t)h] : "?", w = what; std::string t = n == "L" ? "left" : n == "C" ? "centre" : n == "R" ? "right" : n.size() > 2 ? n : "";
    for (char& c : t) c = (char)std::tolower(c);
    t = !t.empty() ? t + " hydraulic " + w : w == "system" ? "hydraulic system " + n : w == "leak" ? "hydraulic leak, system " + n : "hydraulic " + w + " of system " + n;
    if (cap) t[0] = (char)std::toupper(t[0]); return t;
}
const char* Damage::legName(int l, bool low) const {
    static const char* const a[4] = {"Nose gear", "Left main gear", "Right main gear", "Centre gear"}, * const b[5] = {"Nose gear", "Left wing gear", "Right wing gear", "Left body gear", "Right body gear"}, * const al[4] = {"nose wheel", "left main gear", "right main gear", "centre gear"}, * const bl[5] = {"nose wheel", "left wing gear", "right wing gear", "left body gear", "right body gear"};
    return lay_.legs == 5 ? (low ? bl : b)[l] : (low ? al : a)[std::min(l, 3)];
}
const char* Damage::legId(int l) const { static const char* const n[5] = {"gear-n", "gear-l", "gear-r", "gear-c", "gear-br"}; return l == 3 && lay_.legs == 5 ? "gear-bl" : n[l]; }
void Damage::podGone(int k, const DmgIn& i) { for (auto& c : i.gear.contacts) if (c.kind == "pod" && lay_.engineAt(c.p.y) == k) c.gone = true; }
Damage::Damage(const json& c) : lay_(c) {
    if (lay_.boeing) { const json none0 = json::object(); const json& j = c["boeing"]; cable_ = j.value("kind", std::string("cable")) == "cable"; hydN_ = (c.contains("systems") ? c["systems"].value("boeing", none0) : none0).value("hyd_names", std::vector<std::string>{"A", "B", "standby"}); } else hydN_ = {"green", "yellow", "blue"};
    ne_ = lay_.ne; np_ = ne_ / 2; for (int p = 0; p < np_; p++) { ew_[0][p] = np_ - 1 - p; ew_[1][p] = np_ + p; yw_[p] = lay_.eng[np_ + p].y; }      // from the root to the tip
    { const json& m = c["gear"]["main"]; const char* x = lay_.legs == 5 ? "body" : "centre"; if (lay_.legs > 3) { const double u = 2 * (double)m["ultimate_load"], v = (double)c["gear"][x]["ultimate_load"] * (lay_.legs - 3); wgShare_ = u / (u + v); } } egtMax_ = c["limits"].value("egt_max", 900.0);
    auto& a = c["aero"]; S_ = a["s"]; b_ = a["b"]; mac_ = a["mac"]; rx_ = (double)a["lemac"] + 0.25 * mac_; rz_ = a["ref_z"]; auto& L = c["limits"]; vfe_ = L["vfe_kt"].get<std::vector<double>>(); vle_ = L["vle_kt"];
    const json none = json::object(); const json& d = c.contains("damage") ? c["damage"] : none; const json& A = c.contains("damage_aero") ? c["damage_aero"] : none; const double mtow = c["mass"]["mtow_kg"], span = 0.5 * b_; mzfw_ = c["mass"].value("mzfw_kg", 0.7 * mtow);
    tTail_ = d.value("t_tail", false); bottles_ = d.value("bottles_shared", 1); vd_ = d.value("vd_kt", (double)L["vmo_kt"] + 35); md_ = d.value("md", (double)L["mmo"] + 0.07); vf_ = d.value("flutter_kt", 1.15 * vd_); mf_ = d.value("flutter_mach", md_ + 0.07); finLim_ = d.value("fin_limit_n", 1.0 * mtow); tailKg_ = d.value("tail_kg", 0.032 * mtow);
    const json w = d.value("wing", none); mw_ = w.value("structure_kg", 0.052 * mtow); me_ = w.value("engine_kg", 0.033 * mtow); nacA_ = w.value("nacelle_lift_m2", 45.0); nacS_ = w.value("nacelle_side_m2", 20.0); legSide_[0] = d.value("gear_side_nose", 0.45); legSide_[1] = d.value("gear_side_main", 0.62); tailLim_ = d.value("tailplane_limit_n", 1.45 * mtow); wMode_ = 2 * kPi * d.value("flutter_hz", 3.1);
    cSt_ = d.value("tail_cl_stab", 0.63); cEl_ = d.value("tail_cl_elev", 0.30); yTail_ = d.value("tail_arm_y", 0.13 * span);
    const json fu = d.value("fuselage", none); xTail_ = fu.value("x_tail", 1.95 * rx_); xNose_ = c["gear"]["nose"]["axle_extended"][0]; fx0_ = fu.value("x0", 0.1 * rx_); fx1_ = fu.value("x1", 1.95 * rx_); { const std::vector<double> xa = fu.value("aft", std::vector<double>{1.33 * rx_, 1.46 * rx_, 1.59 * rx_, 1.72 * rx_, 1.85 * rx_}), xf = fu.value("forward", std::vector<double>{.65 * rx_, .52 * rx_, .39 * rx_, .27 * rx_}); for (size_t k = 0; k < NA; k++) xA_[k] = xa[k]; for (size_t k = 0; k < NF; k++) xF_[k] = xf[k]; }
    // strips of the wing: from the lattice, or an elliptical wing for aircraft without their own data
    if (A.contains("strips")) { const json& s = A["strips"]; ns_ = std::min(NS, s["chord"].size()); auto get = [&](const char* k, double* v, size_t n) { for (size_t i = 0; i < n; i++) v[i] = s[k][i]; }; get("edge", edge_, ns_ + 1); get("chord", ch_, ns_); get("x", xs_, ns_); get("z", zs_, ns_); get("basic", bas_, ns_); get("add", add_, ns_); get("flap", flp_, ns_); get("ail_in", aIn_, ns_); get("ail_out", aOut_, ns_); get("spoiler", aSp_, ns_); get("damp", dmp_, ns_); get("structure_kg", ms_, ns_); get("fuel_kg", mf_kg_, ns_); }
    else {
        ns_ = NS; double sm = 0, sf = 0, sr[3] = {0}; const double y0 = 0.09 * span; for (size_t i = 0; i <= NS; i++) edge_[i] = lerp(y0, span, (double)i / NS);
        for (size_t i = 0; i < NS; i++) { const double y = 0.5 * (edge_[i] + edge_[i + 1]), e = y / span, dy = edge_[i + 1] - edge_[i]; ch_[i] = S_ / b_ * lerp(1.55, 0.45, e); xs_[i] = rx_ + (e - 0.42) * 0.53 * span; zs_[i] = lerp(-1.5, 1.5, e); add_[i] = S_ / b_ * 4 / kPi * std::sqrt(1 - e * e) * dy; bas_[i] = add_[i] * 0.04 * (0.8 - 2 * e); flp_[i] = add_[i] * (e < 0.65 ? 1.3 : 0.4); aIn_[i] = e > .62 && e < .76 ? dy : dy * .15; aOut_[i] = e > .76 && e < .9 ? dy : dy * .15; aSp_[i] = e > .3 && e < .62 ? dy : dy * .1; dmp_[i] = -add_[i] * e * 5; ms_[i] = std::pow(ch_[i], 1.6) * dy; mf_kg_[i] = e < 0.85 ? ch_[i] * ch_[i] * dy : 0; sm += ms_[i]; sf += mf_kg_[i]; const double z[3] = {aIn_[i], aOut_[i], aSp_[i]}; for (int k = 0; k < 3; k++) sr[k] += z[k] * y; }
        for (size_t i = 0; i < NS; i++) { ms_[i] *= mw_ / sm; mf_kg_[i] *= (double)c["fuel"]["wing_kg"] / sf; aIn_[i] *= 0.5 * S_ * b_ / sr[0]; aOut_[i] *= 0.5 * S_ * b_ / sr[1]; aSp_[i] *= 0.5 * S_ * b_ / sr[2]; }
    }
    spSum_ = fuelCap_ = 0; for (size_t i = 0; i < ns_; i++) { spSum_ += aSp_[i]; fuelCap_ += mf_kg_[i]; }
    alC_[0] = A.contains("alpha_cl") ? (double)A["alpha_cl"][0] : 0; alC_[1] = A.contains("alpha_cl") ? (double)A["alpha_cl"][1] : 0.095;
    if (A.contains("wing_cut")) for (auto& r : A["wing_cut"]) { std::array<double, 9> x; x[0] = r[0]; for (size_t k = 0; k < 8; k++) x[k + 1] = r[1][k]; cut_.push_back(x); } else for (double y : {.37, .63, .75, .9, .96}) { double k = std::pow(1 - y, 1.5) * 0.105; cut_.push_back({y * span, 0, -k, 0, -k * (.5 + .25 * y), 0, k * .9, 0, 0}); }
    if (cut_.front()[0] > 5) { std::array<double, 9> z = cut_.front(); const double k = -0.42 * alC_[1] / z[2]; for (size_t n = 1; n < 9; n++) z[n] *= k; z[3] = 0.185 * z[1]; z[4] = 0.185 * z[2]; z[5] *= 0.2; z[6] *= 0.2; z[0] = 3; cut_.insert(cut_.begin(), z); }
    if (A.contains("fin_cut")) for (auto& r : A["fin_cut"]) fin_.push_back({r[0], r[1][0], r[1][1], r[1][2]}); else fin_ = {{2, .29, .015, -.13}, {8, .11, .01, -.055}};
    auto eight = [&](const char* k, double cla, double cma) { std::array<double, 8> x{0, cla, 0, cla * .036, 0, cma, 0, 0}; if (A.contains(k)) for (size_t n = 0; n < 8; n++) x[n] = A[k][n]; return x; }; stab_ = eight("stab", -.0037, .0119); elev_ = eight("elevator", -.0004, .0014);
    const char* fn[2] = {"flap_in", "flap_out"}; for (int k = 0; k < 2; k++) { const json q = A.value(fn[k], none); flapS_[k] = q.value("share", .25); flapArm_[k] = q.value("arm", k ? .37 * span : .18 * span); flapCm_[k] = q.value("cm_cl", k ? -.5 : .2); }
    { std::vector<double> y = d.contains("spoiler_y") ? d["spoiler_y"].get<std::vector<double>>() : std::vector<double>{.15, .27, .36, .42, .48, .54, .59, .65}; for (size_t k = 0; k < kSpl && k < y.size(); k++) spY_[k] = y[k] * (d.contains("spoiler_y") ? 1 : span); }
    fusM_ = mzfw_ - 2 * mw_ - ne_ * me_ - tailKg_; strengths(c);
}
void Damage::reset(PropertyBus& b, Gear& gr) {
    ash.reset(rng_); for (bool& x : ashOut_) x = false; for (bool& x : ashPit_) x = false;
    f = Faults{}; rng_.seed((uint64_t)std::max(1.0, b.get("sim/seed"))); evs_.clear(); log_.clear(); logSeq_++; t_ = 0; for (int k = 0; k < 2; k++) { rWing_[k] = peak_[k] = vibT_[k] = podE_[k] = wheelFire_[k] = 0; rTail_[k] = 0; crackAt_[k] = 0; for (size_t j = 0; j < NS; j++) { rW_[k][j] = 0; sc_[k][j] = 1.5 * (1.01 + 0.03 * std::fabs(rng_.gauss())); } for (double& x : sFlap_[k]) x = 1.5 * (1.02 + 0.05 * std::fabs(rng_.gauss())); sSlat_[k] = 1.5 * (1.03 + 0.05 * std::fabs(rng_.gauss())); sPylon_[k] = 1.02 + 0.05 * std::fabs(rng_.gauss()); sTail_[k] = 1.5 * (1.03 + 0.05 * std::fabs(rng_.gauss())); sAil_[k] = 1 + 0.12 * rng_.gauss(); } for (int k = 0; k < kEng; k++) vibT_[k] = podE_[k] = rPyl_[k] = 0;
    // every aircraft is a little stronger than it has to be, not equally everywhere: that decides where it breaks
    for (double& x : scF_) x = 1.5 * (1.02 + 0.04 * std::fabs(rng_.gauss())); for (int k = 0; k < gr.n; k++) { sDoor_[k] = 1.5 * (1.02 + 0.08 * std::fabs(rng_.gauss())); sLeg_[k] = 1 + 0.03 * std::fabs(rng_.gauss()); } for (double& x : rA_) x = 0; for (double& x : rFw_) x = 0; fusCut_ = 99; crashWhy_.clear(); impact_ = false; finUlt_ = 1.5 * (1.02 + 0.08 * std::fabs(rng_.gauss())); rFus_ = rFin_ = vMax_ = spinT_ = still_ = tyreT_ = iceT_ = windshield_ = flapPk_ = 0; nzMax_ = nzMin_ = 1; tdSeq_ = 0;
    for (int k = 2; k < ne_; k++) sPylon_[k] = 1.02 + 0.05 * std::fabs(rng_.gauss()); for (int k = 0; k <= kEng; k++) { burn_[k] = ext_[k] = extOk_[k] = 0; for (bool& x : ag_[k]) x = false; } for (bool& x : softJam_) x = false; dent_ = 0; radar_ = true; flNote_ = nzNote_ = inNote_ = major_ = water_ = acc_ = tailHit_ = belly_ = false; lostT_ = 0; cmd_.clear(); for (auto& i : catalog()) { b.set(std::string("fail/") + i.id, 0); b.set(std::string("cfg/no-fail/") + i.id, !has(i)); } for (int h = 0; h < lay_.nh; h++) b.setStr("cfg/hyd-leak-" + std::to_string(h + 1), hydName(h, "leak", true));
    for (const char* n : {"fire-eng-1", "fire-eng-2", "fire-apu", "agent-eng-1-1", "agent-eng-1-2", "agent-eng-2-1", "agent-eng-2-2", "fire-eng-3", "fire-eng-4", "agent-eng-3-1", "agent-eng-3-2", "agent-eng-4-1", "agent-eng-4-2", "agent-apu-1", "rat-man-on", "mask-man-on", "ram-air", "ditching", "evac"}) b.set(std::string("controls/ovhd/") + n, 0); b.set("controls/gear-gravity", 0); b.set("b/x/altn-gear-wing", 0); b.set("sim/accident", 0); b.setStr("dmg/report", ""); b.set("dmg/ev-seq", evSeq_);
}
void Damage::note(const std::string& s) { if (f.lost && t_ - lostT_ > 1.5) return; if (!log_.empty() && log_.back().size() > 7 && log_.back().substr(7) == s) return; log_.push_back(fmt("%02.0f:%02.0f  ", std::floor(t_ / 60), std::floor(std::fmod(t_, 60))) + s); logSeq_++; }
void Damage::lose(const std::string& why) { if (f.lost) return; f.lost = true; lostT_ = t_; f.lostWhy = crashWhy_.empty() ? why : crashWhy_; note("Aircraft destroyed: " + f.lostWhy); }
double Damage::lostMass(size_t p, V3* at) const {
    if (p < (size_t)ne_) return f.engOn[p] ? 0 : me_; p = p - (size_t)ne_ + 2;
    if (p < 4) { double m = 0; V3 c; for (size_t i = 0; i < ns_; i++) if (edge_[i] >= f.wingCut[p - 2] - 0.05) { m += ms_[i]; c += V3{xs_[i], (p == 2 ? -0.5 : 0.5) * (edge_[i] + edge_[i + 1]), zs_[i]} * ms_[i]; } if (at && m > 0) *at = c * (1 / m); return m; }
    if (f.tail) return 0; const double x0 = std::min(fusCut_, fx1_), mf = 0.35 * (fx1_ - x0) / (fx1_ - fx0_) * fusM_; if (at) *at = V3{(tailKg_ * xTail_ + mf * 0.5 * (x0 + fx1_)) / (tailKg_ + mf), 0, 1.5}; return tailKg_ + mf;
}

// ------------------------------------------------------------------ what a lost part does to the air loads
void Damage::loads(const State& s, double clWb, double clHl, V3& F, V3& M) const {
    F = {}; M = {}; if (!f.damaged || s.tas < 5) return; const double q = s.qbar, V = std::max(s.tas, 30.0), ph = s.p * b_ / (2 * V), rh = s.r * b_ / (2 * V); double dL = 0, dD = 0, dY = 0, l = 0, m = 0, n = 0;
    for (int k = 0; k < 2; k++) {
        const double sg = k ? -1 : 1, y = f.wingCut[k]; const double roll = s.p / V * kDeg;                                    // rolling to the right: the left wing meets the air at a smaller angle
        if (y < 90) {
            size_t i = 0; while (i + 2 < cut_.size() && y > cut_[i + 1][0]) i++; const double u = clamp((y - cut_[i][0]) / (cut_[i + 1][0] - cut_[i][0]), 0, 1); double c[8]; for (size_t j = 0; j < 8; j++) c[j] = lerp(cut_[i][j + 1], cut_[i + 1][j + 1], u); if (y > cut_.back()[0]) for (double& x : c) x *= clamp((0.5 * b_ - y) / (0.5 * b_ - cut_.back()[0]), 0, 1);
            const double al = clamp(alC_[0] + clWb / std::max(alC_[1], 0.02) - sg * roll * 0.5 * (y + 0.5 * b_), -9, 14); dL += c[0] + c[1] * al; l += sg * (c[2] + c[3] * al); m += c[4] + c[5] * al; n += sg * (c[6] + c[7] * al); dD += 0.004 + 0.0004 * al * al * (1 - y / (0.5 * b_));
        }
        for (int p = 0; p < 2; p++) if (!f.flap[k][p]) { const double x = -flapS_[p] * std::max(0.0, clHl); dL += x; l += sg * x * flapArm_[p] / b_; m += x * flapCm_[p]; dD += 0.003; n -= sg * 0.001; }
        if (!f.slat[k]) { const double x = -0.30 * smooth(s.alpha * kDeg, 7, 14); dL += x; l += sg * x * 0.30; dD += 0.004; }
        if (!f.stab[k]) { const double al = clamp(s.alpha * kDeg, -12, 14); dL += stab_[0] + stab_[1] * al; l += sg * (stab_[2] + stab_[3] * al); m += stab_[4] + stab_[5] * al + 9.0 * s.q * mac_ / (2 * V); n += sg * (stab_[6] + stab_[7] * al); }
        dD += 0.0025 * std::min(1.0, f.crack[k]);
    }
    for (int k = 0; k < ne_; k++) if (!f.engOn[k]) dD -= 0.0011 * (443 / S_) * (nacA_ / 45);
    if (f.finCut < 90) { size_t i = 0; while (i + 2 < fin_.size() && f.finCut > fin_[i + 1][0]) i++; const double u = clamp((f.finCut - fin_[i][0]) / (fin_[i + 1][0] - fin_[i][0]), 0, 1), cy = lerp(fin_[i][1], fin_[i + 1][1], u), cl = lerp(fin_[i][2], fin_[i + 1][2], u), cn = lerp(fin_[i][3], fin_[i + 1][3], u), arm = -cn / std::max(cy, 0.01); const double be = clamp(s.beta, -0.5, 0.5); dY += cy * be - cy * 2 * arm * rh; l += cl * be; n += cn * be + 2 * arm * -cn * rh; (void)ph; }
    dD += std::min(0.02, 0.0012 * f.hull); const double ca = std::cos(s.alpha), sa = std::sin(s.alpha), qS = q * S_; F = {qS * (-dD * ca + dL * sa), qS * dY, qS * (-dL * ca - dD * sa)}; const V3 r{-(rx_ - s.cgx), -s.cgy, -(rz_ - s.cgz)}; M = V3{l * b_, m * mac_, n * b_} * qS + cross(r, F);
    if (f.noseCut > 0) { F.x -= 0.9 * 28 * q; M.y += fusM_ * (f.noseCut - fx0_ + 1) / (fx1_ - fx0_) * kG * std::max(s.nz, -2.0) * (rx_ - 0.5 * f.noseCut) * 0.8; }   // blunt open fuselage; without the weight of the nose the rest pitches up
}

// ------------------------------------------------------------------ structure
// ------------------------------------------------------------------ loads inside the structure
// the weight of the fuel relieves the wing where it is: the strips are counted off against the tanks from the root outwards
void Damage::stripFuel(const FuelNet& f, int side, double* fs) const {
    double at = 0, top = 0, fl = 0; int g = -1; for (size_t n = 0; n < ns_; n++) { const double mid = at + 0.5 * mf_kg_[n]; at += mf_kg_[n]; while (mid >= top && g + 1 < f.groups) { double cap; const double kg = f.group(side, ++g, &cap); top += cap; fl = cap > 0 ? kg / cap : 0; } fs[n] = fl; }
}
void Damage::wingLoads(const WingCase& c, double* M, double* T) const {
    double V = 0, m = 0, t = 0, yp = 0.5 * b_; const double fill = clamp(c.fuel / std::max(fuelCap_, 1.0), 0, 1), half = 0.5 * b_;                                         // shear, bending and torsion summed from the tip inwards
    for (size_t n = ns_; n-- > 0;) {
        const double y = 0.5 * (edge_[n] + edge_[n + 1]), dy = edge_[n + 1] - edge_[n]; double F = 0, tq = 0;
        if (edge_[n] < c.cut - 0.05) {
            const double L = c.q * (bas_[n] + (c.clw - c.clf) * add_[n] + c.clf * flp_[n] + c.clsp * aSp_[n] / spSum_ * 0.5 * S_ + c.sg * (c.crIn * aIn_[n] + c.crOut * aOut_[n] + c.crSp * aSp_[n] + c.phat * dmp_[n])), a = c.up + c.sg * c.pdot * y + c.shake * std::pow(y / half, 2.2), mass = ms_[n] + (c.fs ? c.fs[n] : fill) * mf_kg_[n];
            F = L - mass * a; const double e = y / half, dA = e > 0.625 && e < 0.755 ? c.dIn : e >= 0.755 && e < 0.90 ? c.dOut : 0; tq = c.q * ch_[n] * ch_[n] * dy * (-0.10 - 0.0095 * dA) + 0.13 * ch_[n] * L;                                    // aft-loaded section, aileron, lift ahead of the elastic axis
            for (int p = 0; p < np_; p++) if (yw_[p] >= edge_[n] && yw_[p] < edge_[n + 1]) F += c.pod[p] - me_ * (c.up + c.sg * c.pdot * yw_[p]); if (n <= 1) F += n == 1 ? c.leg : 0;
        }
        m += V * (yp - y) ; V += F; yp = y; t += tq; const double M0 = m + V * (y - edge_[n]) - F * 0; M[n] = M0; T[n] = t;
    }
}
void Damage::fusLoads(const FusCase& c, double* A, double* Fw) const {
    const int N = 24; const double dx = (fx1_ - fx0_) / N, mi = c.m / N; for (size_t j = 0; j < NA; j++) { double M = 0; for (int i = 0; i < N; i++) { const double x = fx0_ + (i + 0.5) * dx; if (x > xA_[j]) M += mi * (c.az - c.qdot * (x - c.xcg)) * (x - xA_[j]); } const double ft = f.tail ? 1 : 0; M += ft * tailKg_ * (c.az - c.qdot * (xTail_ - c.xcg)) * (xTail_ - xA_[j]) - ft * c.tail * (xTail_ - xA_[j]); if (c.gear) for (auto& k : c.gear->contacts) if (k.p.x > xA_[j] && std::fabs(k.p.y) < 1) M -= k.Fn * (k.p.x - xA_[j]); A[j] = std::hypot(M, c.side * (xTail_ - xA_[j])); }
    for (size_t j = 0; j < NF; j++) { double M = 0; for (int i = 0; i < N; i++) { const double x = fx0_ + (i + 0.5) * dx; if (x < xF_[j]) M += mi * (c.az + c.qdot * (c.xcg - x)) * (xF_[j] - x); } M -= c.nose * (xF_[j] - xNose_); if (c.gear) for (auto& k : c.gear->contacts) if (k.p.x < xF_[j] && std::fabs(k.p.y) < 1) M -= k.Fn * (xF_[j] - k.p.x); Fw[j] = std::fabs(M); }
}
// Limit loads of every section: the envelope of the conditions in CS-25 / FAR 25 (manoeuvre 2.5 g and -1 g from VA to VD, 50 ft/s gust at VC, rolling pull-out, 2 g with flaps, taxi bump, landing), so the strength follows the loads along the span as in the real design.
void Damage::strengths(const json& c) {
    const double mtow = c["mass"]["mtow_kg"], mlw = c["mass"].value("mlw_kg", 0.75 * mtow), nz = c["limits"]["nz_clean"][1], full = std::min(0.5 * (mtow - mzfw_), fuelCap_), vc = (double)c["limits"]["vmo_kt"] * kKt, vd = vd_ * kKt, qc = 0.6125 * vc * vc, qd = 0.6125 * vd * vd, cm = c["aero"]["clmax_1g"][0], clA = c["aero"]["cl_aileron_per_deg"], am = c["surfaces"]["aileron_max"];
    for (size_t n = 0; n < NS; n++) up_[n] = dn_[n] = tor_[n] = 0; double M[NS], T[NS]; auto cs = [&](const WingCase& w, double k = 1) { wingLoads(w, M, T); for (size_t n = 0; n < ns_; n++) { up_[n] = std::max(up_[n], k * M[n]); dn_[n] = std::max(dn_[n], -k * M[n]); tor_[n] = std::max(tor_[n], k * std::fabs(T[n])); } };
    struct W { double m, fuel; }; for (W w : {W{mtow, full}, W{mzfw_ * 1.02, 0.01 * mzfw_}, W{0.5 * (mtow + mzfw_), 0.7 * full}}) {
        for (double n : {nz, 1 + 0.8 * 0.6125 * vc * 5.5 * 15.24 / (w.m * kG / S_)}) for (double q : {n * w.m * kG / (S_ * 0.92 * cm), qc, n == nz ? qd : qc}) { WingCase x; x.q = q; x.clw = n * w.m * kG / (q * S_); x.up = n * kG; x.fuel = w.fuel; cs(x); }
        WingCase x; x.q = qc; x.up = -kG; x.clw = -w.m * kG / (qc * S_); x.fuel = w.fuel; cs(x); x.q = 0; x.clw = 0; x.up = 2.0 * kG; cs(x);
        const double n = 2 * nz / 3; for (int s : {1, -1}) for (bool fast : {false, true}) { WingCase r; r.q = fast ? qc : n * w.m * kG / (S_ * 0.92 * cm); r.clw = n * w.m * kG / (r.q * S_); r.up = n * kG; r.fuel = w.fuel; r.sg = s; const double a = fast ? 0.6 * am : am; r.crIn = clA * a * (fast ? 0.62 : 0.85); r.crOut = clA * a * (fast ? 0.12 : 0.6); r.crSp = fast ? 0.012 : 0.022; r.clsp = -r.crSp * spSum_ / (0.5 * S_); r.dIn = r.dOut = s * a; r.pdot = 0.2; cs(r); }
    }
    { const double vf = (double)c["limits"]["vfe_kt"].back() * kKt; WingCase x; x.q = 0.6125 * vf * vf; x.clw = 2 * mlw * kG / (x.q * S_); x.clf = 0.95; x.up = 2 * kG; x.fuel = 0.4 * full; cs(x); x.clw *= 0.5; x.up = 2.6 * kG; x.leg = 1.2 * mlw * kG / 2 * wgShare_; cs(x); }
    { WingCase x; x.q = qd; x.clw = 0; x.up = 0; cs(x); }
    for (size_t n = 0; n < ns_; n++) { const double fl = 1.5e4 * std::pow(ch_[n] / 2, 3) + 1e4; up_[n] = up_[n] * 1.0 + fl; dn_[n] = std::max(dn_[n], 0.35 * up_[n]) + fl; tor_[n] = tor_[n] + fl; }                                           // minimum gauge near the tip
    for (size_t j = 0; j < NA; j++) limA_[j] = 5e5; for (size_t j = 0; j < NF; j++) limF_[j] = 5e5; auto fs = [&](FusCase x) { double a[NA], b[NF]; x.m = fusM_; fusLoads(x, a, b); for (size_t j = 0; j < NA; j++) limA_[j] = std::max(limA_[j], a[j]); for (size_t j = 0; j < NF; j++) limF_[j] = std::max(limF_[j], b[j]); };
    FusCase x; x.az = std::max(nz, 1 + 0.8 * 0.6125 * vc * 5.5 * 15.24 / (mzfw_ * kG / S_)) * kG; x.tail = -0.35 * tailLim_ * 2; fs(x); x.az = 1.2 * kG; x.tail = -2 * tailLim_ * 0.8; fs(x); x.az = -kG; x.tail = 2 * tailLim_ * 0.6; fs(x); x = FusCase{}; x.side = finLim_; fs(x); x = FusCase{}; x.az = 2.6 * kG; x.qdot = -0.7; fs(x); x.az = 1.5 * kG; x.qdot = 0.5; x.nose = (double)c["gear"]["nose"]["ultimate_load"] / 1.5; fs(x);
}
// ------------------------------------------------------------------ structure
void Damage::breakWing(int k, double y, const DmgIn& i, const std::string& why) {
    if (y >= f.wingCut[k] - 0.05) return; const double old = f.wingCut[k], hs = 0.5 * b_, out = hs - y; bool lit = false; f.wingCut[k] = y; f.damaged = true; f.crack[k] = 0;
    if (y < 0.88 * hs) f.ailOut[k] = false; if (y < 0.74 * hs) f.ailIn[k] = false; if (y < 0.7 * hs) f.slat[k] = false; if (y < 0.60 * hs) f.flap[k][1] = false; if (y < 0.28 * hs) f.flap[k][0] = false; for (size_t p = 0; p < (size_t)lay_.spl; p++) if (spY_[p] > y) f.sp[k][p] = false;
    bool hot = false, fed = false; for (int p = 0; p < np_; p++) { const int e = ew_[k][p]; if (y < yw_[p] && f.engOn[e]) { f.engOn[e] = false; i.eng[e].fault.off = true; i.eng[e].failed = true; podGone(e, i); } hot |= f.engOn[e] && !i.eng[e].failed; fed |= i.eo[e].running; }
    if (out > 4) { major_ = true; if (y < 0.865 * hs && i.tank[k] > 500 && !i.s.wow && rng_.uni() < (hot ? 0.45 : 0.15)) { if (f.tankFire < 0.5) lit = true; f.tankFire = std::max(f.tankFire, 0.5); } f.flapJam = f.slatJam = true; for (double& h : f.hydLeak) h += 0.25; double in = 0; for (size_t n = 0; n < ns_; n++) if (edge_[n + 1] < y + 0.05) in += mf_kg_[n]; const double keep = in / fuelCap_ * i.cap[k]; if (i.tank[k] > keep) i.tank[k] = keep; f.fuelLeak[k] = std::max(f.fuelLeak[k], 35.0); f.fuelFloor[k] = 0.55 * keep; if (rng_.uni() < 0.3 && fed) f.tankFire = std::max(f.tankFire, 0.1); }
    size_t e = 0; while (e + 1 < ns_ && edge_[e + 1] < y) e++; for (auto& c : i.gear.contacts) if (c.kind == "tip" && (c.p0.y > 0) == (k == 1)) { c.p = {xs_[e], (k ? 1 : -1) * y, zs_[e] - 0.05 * ch_[e]}; c.k = 3e6; c.hit = false; c.E = c.maxSink = 0; }
    note(std::string(Side[k]) + (out > 4 ? " wing" : " wing tip") + fmt(" broke off %.1f m from the centre line (%.0f %% of the half span): ", y, y / hs * 100) + why); if (lit) note("Fuel from the torn tank caught fire"); ev(fmt(k ? "wing-r:%.1f:%.1f" : "wing-l:%.1f:%.1f", y, std::min(old, hs)));
}
void Damage::breakFin(double z, const DmgIn&, const std::string& why) { if (z >= f.finCut) return; f.finCut = z; f.rudder = false; f.damaged = major_ = true; for (double& h : f.hydLeak) h += 0.5; note("Fin broke off: " + why); ev(fmt("fin:%.1f", z));
    if (tTail_ && (f.stab[0] || f.stab[1])) { for (int k = 0; k < 2; k++) if (f.stab[k]) { f.stab[k] = f.elev[k] = false; f.hydLeak[k] += 0.4; ev(k ? "stab-r" : "stab-l"); } note("The tailplane stood on the fin and went with it"); } }
void Damage::breakTail(double x, const DmgIn& i, const std::string& why) { if (!f.tail) return; f.tail = false; fusCut_ = x; f.finCut = 2; f.rudder = false; for (int k = 0; k < 2; k++) f.stab[k] = f.elev[k] = false; f.apu = f.apuGen = false; f.hull = 9; for (double& h : f.hydLeak) h += 3; f.damaged = major_ = true; for (auto& c : i.gear.contacts) if (c.p.x > x) c.gone = true; note(fmt("Rear fuselage broke off %.0f m behind the nose: ", x) + why); ev(fmt("tail:%.1f", x));
    for (int k = 0; k < ne_; k++) if (f.engOn[k] && lay_.eng[k].x > x - 0.5) {      // engines that hang on the rear fuselage go with it (727); their lines are torn as well
        f.engOn[k] = false; i.eng[k].fault.off = true; i.eng[k].failed = true; cutGens(k); f.fire[k] = 0; f.engLeak[k] = 4; podGone(k, i); note(fmt("Engine %.0f went with the rear fuselage", k + 1.)); ev(fmt("eng-%.0f", k + 1.));
    }
}
void Damage::wing(double dt, const DmgIn& i) {
    const State& s = i.s; if (!f.lost && !((major_ || water_) && s.agl < 25)) { nzMax_ = std::max(nzMax_, s.nz); nzMin_ = std::min(nzMin_, s.nz); }   /* in flight, not in the wreck */ vMax_ = std::max(vMax_, s.cas / kKt); double M[NS], T[NS];
    for (int k = 0; k < 2; k++) {
        WingCase c; c.q = s.qbar; c.clw = i.clWb * std::cos(s.alpha) + 0.9 * s.cd * std::sin(s.alpha); c.clf = clamp(i.clHl, 0, 1.2);   // force normal to the wing, also when it is stalled
         c.clsp = i.clSp; c.crIn = i.crIn; c.crOut = i.crOut; c.crSp = i.crSp; c.phat = (s.p + i.gustP) * b_ / (2 * std::max(s.tas, 40.0)); c.up = s.nz * kG; c.pdot = s.pdot; c.fuel = i.tank[k]; c.sg = k ? -1 : 1; c.shake = wMode_ * wMode_ * f.flutter * std::sin(f.flutterPh); c.dIn = k ? i.surf.ailRI : i.surf.ailLI; c.dOut = k ? i.surf.ailRO : i.surf.ailLO; c.cut = f.wingCut[k];
        for (int p = 0; p < np_; p++) { const int e = ew_[k][p]; if (!f.engOn[e]) c.pod[p] = me_ * (c.up + c.sg * c.pdot * yw_[p]); for (auto& g : i.gear.contacts) if (g.kind == "pod" && lay_.engineAt(g.p.y) == e) c.pod[p] += g.Fn; } c.leg = i.gear.leg[k + 1].load; double fs[NS]; if (i.net) { stripFuel(*i.net, k, fs); c.fs = fs; } wingLoads(c, M, T);
        double best = 0; size_t at = 0; for (size_t n = 0; n < ns_; n++) {
            if (edge_[n] >= f.wingCut[k] - 0.05) break; const double rb = M[n] > 0 ? M[n] / up_[n] : -M[n] / dn_[n], rt = std::fabs(T[n]) / tor_[n], r = std::max(rb, 0.90 * std::hypot(rb, rt)); rW_[k][n] = lag(rW_[k][n], r, 0.02, dt); const double weak = (int)n == crackAt_[k] ? 1 - 0.45 * f.crack[k] : 1, u = rW_[k][n] / (sc_[k][n] * weak); if (u > best) { best = u; at = n; }
        }
        const double R = rW_[k][at]; rWing_[k] = 0; for (size_t n = 0; n < ns_; n++) rWing_[k] = std::max(rWing_[k], edge_[n] < f.wingCut[k] - 0.05 ? rW_[k][n] : 0); rAt_[k] = edge_[at]; peak_[k] = std::max(peak_[k], rWing_[k]);
        if (R > 1.04 && !nzNote_) { nzNote_ = true; note(fmt("Wing loaded beyond the limit (%.0f %% at %.0f m span) at %+.1f g: inspection required", R * 100, edge_[at], s.nz)); }
        if (best > 0.80) {   // fibres and joints start to fail before the section does; what is cracked stays weaker
            if (crackAt_[k] != (int)at && f.crack[k] < 0.3) crackAt_[k] = (int)at; const double was = f.crack[k]; if (crackAt_[k] == (int)at) f.crack[k] = std::min(1.0, was + 3.5 * sq(best - 0.78) * dt * 4);
            if (was < 0.15 && f.crack[k] >= 0.15) { f.damaged = true; note(std::string(Side[k]) + fmt(" wing: structure starts to fail %.0f m from the centre line at %+.1f g", edge_[at], s.nz)); ev("crack"); if (edge_[at] > 6 && edge_[at] < 0.865 * 0.5 * b_) f.fuelLeak[k] = std::max(f.fuelLeak[k], 0.8 + 2 * rng_.uni()); } if (was < 0.5 && f.crack[k] >= 0.5) ev("crack");
        }
        if (best >= 1) breakWing(k, std::max(edge_[at], 3.1), i, fmt("%+.1f g, %.0f kt, ", s.nz, s.cas / kKt) + fmt("%.0f t; %.1f MNm bending = %.0f %% of the limit load there", s.mass / 1000, std::fabs(M[at]) / 1e6, R * 100));
    }
}
void Damage::fuselage(double dt, const DmgIn& i) {
    const State& s = i.s; FusCase c; c.az = s.nz * kG; c.qdot = s.qdot; c.xcg = s.cgx; c.m = std::max(s.mass - i.tank[0] - i.tank[1] - i.tank[2] - i.tank[3] - 2 * mw_ - ne_ * me_ - tailKg_, 0.3 * fusM_); c.gear = &i.gear; c.nose = i.gear.leg[0].load;
    double Lh[2]; for (int k = 0; k < 2; k++) { const double al = clamp(s.alpha * kDeg, -14, 16); Lh[k] = f.stab[k] ? s.qbar * S_ * (-(stab_[0] + stab_[1] * al) + 0.5 * (-cSt_ * i.surf.stab + cEl_ * (f.elev[k] ? (k ? i.surf.elevR : i.surf.elevL) : 0)) * kRad) : 0; rTail_[k] = lag(rTail_[k], std::fabs(Lh[k]) / tailLim_, 0.03, dt); }
    for (int k = 0; k < 2; k++) if (f.stab[k] && rTail_[k] > sTail_[k]) { f.stab[k] = f.elev[k] = false; f.damaged = major_ = true; f.hydLeak[k] += 0.4; note(std::string(Side[k]) + fmt(" tailplane broke at its root: %.0f kN, %.0f %% of the limit load, at %.0f kt", std::fabs(Lh[k]) / 1000, rTail_[k] * 100, s.cas / kKt)); ev(k ? "stab-r" : "stab-l"); }
    c.tail = Lh[0] + Lh[1]; c.side = f.finCut < 90 ? 0 : -rFin_ * finLim_; double A[NA], F[NF]; fusLoads(c, A, F); rFus_ = 0; size_t at = 0; double best = 0; for (size_t j = 0; j < NA; j++) { if (xA_[j] >= fusCut_) A[j] = 0; rA_[j] = lag(rA_[j], A[j] / limA_[j], 0.025, dt); if (rA_[j] / scF_[j] > best) { best = rA_[j] / scF_[j]; at = j; } rFus_ = std::max(rFus_, rA_[j]); }
    if (best >= 1 && f.tail) breakTail(xA_[at], i, fmt("bending %.1f MNm = %.0f %% of the limit load at %+.1f g", A[at] / 1e6, rA_[at] * 100, s.nz));
    double bf = 0; size_t af = 0; for (size_t j = 0; j < NF; j++) { rFw_[j] = lag(rFw_[j], F[j] / limF_[j], 0.025, dt); rFus_ = std::max(rFus_, rFw_[j]); if (rFw_[j] / scF_[NA + j] > bf) { bf = rFw_[j] / scF_[NA + j]; af = j; } } if (bf >= 1) { f.damaged = true; { const bool l0 = f.lost || !crashWhy_.empty(); const std::string w = fmt("orward fuselage broke %.0f m behind the nose at %+.1f g", xF_[af], s.nz); lose("f" + w); if (l0 && f.noseCut <= 0) note("F" + w); } f.noseCut = xF_[af]; f.shake = 1; ev(fmt("break-fwd:%.1f", xF_[af])); }
    if (std::max(best, bf) > 0.86 && f.hull < 0.01) { f.hull = 0.012; f.damaged = true; note(fmt("Fuselage skin buckled and torn at %+.1f g: the cabin leaks", s.nz)); ev("crack"); }
    // engine mounts: vertical and side acceleration at the pylon, ultimate about 4.6 g and 2.4 g
    // the mount carries the weight of the engine times the local acceleration, less what the air does to the nacelle by itself: a ring wing with an intake that has to turn the air stream, important only at large angles
    for (int k = 0; k < ne_; k++) if (f.engOn[k]) {
        const V3& at = lay_.eng[k]; const double sa = std::sin(s.alpha - 2 * kRad), sb = std::sin(s.beta), ram = 7.5 * i.eo[k].n1 * s.tas, W = me_ * kG; auto air = [&](double q) { return (s.qbar * (nacA_ * q * std::sqrt(std::max(0.0, 1 - q * q)) + nacS_ * q * std::fabs(q)) + ram * q) / W; };
        const double nzE = s.nz - s.pdot * at.y / kG + s.qdot * (s.cgx - at.x) / kG - air(sa), nyE = s.ny + s.rdot * (s.cgx - at.x) / kG + air(sb); double& r = rPyl_[k]; r = lag(r, std::hypot((nzE - 0.6) / (nzE > 0.6 ? 5.0 : 3.8), nyE / 2.6), 0.03, dt);
        if (r > sPylon_[k]) separate(k, i, std::fabs(nyE) / 2.6 > std::fabs(nzE - 0.6) / 4.4 ? fmt("side load of %.0f t on the pylon, %.0f deg sideslip", std::fabs(nyE) * me_ / 1000, s.beta * kDeg) : fmt("vertical load of %+.0f t on the pylon", nzE * me_ / 1000));
    }
}
void Damage::flutter(double dt, const DmgIn& i) {
    const State& s = i.s; const double eas = std::sqrt(2 * s.qbar / 1.225) / kKt, ck = std::max(f.crack[0], f.crack[1]), loose = i.sys.hyd.any() ? 0 : 0.06; double off = 0, vib = 0; for (int e = 0; e < ne_; e++) { off += !f.engOn[e]; vib += 0.05 * std::max(i.eo[e].vib - 3, 0.0); } const double k = 1 - 0.28 * ck - loose - 0.20 / ne_ * off, x = std::max(eas / (vf_ * k), s.mach / (mf_ * (1 - 0.15 * ck)));
    // bending-torsion mode of the wing: damped below the flutter speed, taking energy from the air above it; the growing inertia loads go into the bending of the wing, which breaks where it is overloaded first
    f.flutterPh = std::fmod(f.flutterPh + wMode_ * dt, 2 * kPi); const double g = clamp(x > 1 ? 6 * (x * x - 1) : 2.6 * (x * x - 1), -1.2, 4); f.flutter = clamp(f.flutter + (g * f.flutter + 0.010 * smooth(x, 0.86, 1.0) + 0.02 * i.turb * (x > 0.95)) * dt, 0, 3.2); if (g < 0) f.flutter = std::max(0.0, f.flutter - 0.05 * dt);
    f.shake = std::min(1.0, 0.45 * f.flutter + 0.5 * smooth(x, 0.88, 1.02) + vib); if (!f.tail || f.finCut < 90 || std::min(f.wingCut[0], f.wingCut[1]) < 0.865 * 0.5 * b_) f.shake = std::max(f.shake, 0.35 * smooth(eas, 120, 260));
    if (f.flutter > 0.25 && !flNote_) { flNote_ = true; note(fmt("Wing flutter at %.0f kt / Mach %.2f", s.cas / kKt, s.mach)); ev("flutter"); } if (f.flutter < 0.05) flNote_ = false;
    // control surfaces: hinges and actuator rods hold about 40 g of oscillation
    const double ga = wMode_ * wMode_ * f.flutter / kG; for (int n = 0; n < 2; n++) { if (f.ailOut[n] && ga * 0.63 > 40 * sAil_[n]) { f.ailOut[n] = false; f.damaged = true; note(std::string(Side[n]) + " outer aileron torn off by flutter"); ev(n ? "ail-r" : "ail-l"); } if (f.ailIn[n] && ga * 0.43 > 40 * sAil_[n]) { f.ailIn[n] = false; note(std::string(Side[n]) + " inner aileron torn off by flutter"); ev(n ? "ail2-r" : "ail2-l"); } }
    if (std::min(f.wingCut[0], f.wingCut[1]) < 0.803 * 0.5 * b_ && f.flutter > 0.6) f.flutter *= 1 - 2 * dt;
}
void Damage::fin(double dt, const DmgIn& i) {   // side force of the fin; it stalls near 30 deg
    if (f.finCut < 90) { rFin_ = 0; return; } const State& s = i.s; const double V = std::max(s.tas, 30.0), Y = s.qbar * S_ * 0.16 * std::fabs(std::tanh((-fin_[0][1] * s.beta - 0.195 * (f.rudder ? i.surf.rudder : 0) * kRad + 0.33 * s.r * b_ / (2 * V)) / 0.16)); rFin_ = lag(rFin_, Y / finLim_, 0.03, dt);
    if (rFin_ > 1.2) { f.finCrack = std::min(1.0, f.finCrack + 1.2 * sq(rFin_ - 1.18) * dt); if (!inNote_) { inNote_ = true; f.damaged = true; note(fmt("Fin side load %.0f kN, %.0f %% of the limit: inspection required", Y / 1000, rFin_ * 100)); } } if (rFin_ > finUlt_ * (1 - 0.4 * f.finCrack)) breakFin(2, i, fmt("side load %.0f kN with %.0f deg sideslip and %.0f deg rudder", Y / 1000, s.beta * kDeg, i.surf.rudder));
}
void Damage::loseFlap(int k, int p, const DmgIn&, const std::string& why) { if (!f.flap[k][p]) return; f.flap[k][p] = false; f.flapJam = true; f.damaged = true; note(std::string(Side[k]) + (p ? " outer flap" : " inner flap") + " torn off: " + why); ev(std::string("flap-") + (k ? "r" : "l") + (p ? "-out" : "-in")); if (p == 0 && rng_.uni() < 0.25) { f.elev[k] = false; note(std::string("The ") + SIDE[k] + " elevator was hit by the flap"); ev(k ? "elev-r" : "elev-l"); } }
void Damage::highLift(double, const DmgIn& i) {
    const State& s = i.s; const double kt = s.cas / kKt, c = i.surf.conf; if (c < 0.5 || kt < 100) { if (kt < 100) flapPk_ = 0; return; } const size_t n = (size_t)clamp(std::ceil(c - 0.4), 1, 5); double top = 0; const double nL = clamp(s.qbar * S_ * i.clTot / (s.mass * kG), -1, 4);   // air load factor: a bump on the runway does not load the flaps
    const double gust = sq(1 + 14.8 / vfe_[n]);                                                                      // CS-25.345: at VFE the flaps must still carry a head-on gust of 25 ft/s, so their limit load lies above the load in calm air at VFE
    for (int k = 0; k < 2; k++) {   // each panel: air load at its own place (yaw and roll change the local speed and angle) against its own strength
        const double sg = k ? 1 : -1; auto load = [&](double y) { return sq((s.cas - sg * y * s.r * s.cas / std::max(s.tas, 40.0)) / kKt / vfe_[n]) * (1 + 0.3 * (nL - 1) + sg * 1.5 * s.p * y / std::max(s.tas, 40.0)); };
        for (int p = 0; p < 2; p++) if (c >= 1.5 && f.flap[k][p]) { const double r0 = load(flapArm_[p]), r = r0 / gust; top = std::max(top, r0); if (r > 0.86 * sFlap_[k][p] && !f.flapJam) { f.flapJam = f.damaged = true; note(std::string(Side[k]) + (p ? " outer" : " inner") + fmt(" flap track bent at %.0f kt: flaps locked", kt)); ev("crack"); } if (r > sFlap_[k][p]) loseFlap(k, p, i, fmt("%.0f kt, %.0f %% of its limit load", kt, r * 100)); }
        if (f.slat[k]) { const double r0 = sq(kt / std::max(vfe_[n], vfe_[1] * 0.92)) * (1 + 0.3 * (nL - 1)), r = r0 / gust; top = std::max(top, r0); if (r > 0.86 * sSlat_[k] && !f.slatJam) { f.slatJam = f.damaged = true; note(std::string(Side[k]) + fmt(" slat track bent at %.0f kt: slats locked", kt)); ev("crack"); } if (r > sSlat_[k]) { f.slat[k] = false; f.slatJam = f.damaged = true; note(std::string(Side[k]) + fmt(" slats torn off at %.0f kt", kt)); ev(k ? "slat-r" : "slat-l"); } }
    }
    if (top > 1.08 && flapPk_ < 1) { flapPk_ = 1; note(fmt("Flap speed limit exceeded: %.0f kt in a configuration limited to %.0f kt", kt, vfe_[n])); }
}
void Damage::collapse(int l, const DmgIn& i, const std::string& why) {
    Gear::Leg& g = i.gear.leg[l]; if (g.collapsed) return; g.collapsed = true; g.wow = false; f.damaged = major_ = true; note(std::string(legName(l)) + " collapsed: " + why); ev(legId(l)); f.hydLeak[legHyd(l)] += 0.4;
}
void Damage::gear(double dt, const DmgIn& i) {
    const State& s = i.s; const double kt = s.cas / kKt, eas = std::sqrt(2 * s.qbar / 1.225) / kKt; auto n = [&](int l) { return std::string(legName(l)); };
    if (i.gear.tdSeq != tdSeq_) { tdSeq_ = i.gear.tdSeq; if (i.gear.tdSink > 3.05) note(fmt("Hard touchdown: %.0f ft/min, %.1f deg pitch, %.1f deg bank", i.gear.tdSink / kFt * 60, i.gear.tdPitch, i.gear.tdRoll)); }
    for (int l = 0; l < i.gear.n; l++) {
        Gear::Leg& g = i.gear.leg[l]; if (g.collapsed) continue; const double lim = g.maxLoad / 1.5, r = g.peak / lim, sd = g.sidePeak / (legSide_[l > 0] * g.maxLoad); g.peak *= 1 - 4 * dt; g.sidePeak *= 1 - 4 * dt;
        if (r > 1.5 * g.strength * sLeg_[l]) collapse(l, i, fmt("%.0f t on the strut, %.0f %% of its limit", g.maxLoad * r / 1.5 / kG / 1000, r * 100)); else if (sd > g.strength) collapse(l, i, fmt("side load %.0f t", sd * legSide_[l > 0] * g.maxLoad / kG / 1000));
        else if (r > 1.08) { const double st = 1 - 0.45 * (r - 1); if (st < g.strength - 0.02) { if (g.strength > 0.99) note(n(l) + fmt(": %.0f %% of the limit load, inspection required", r * 100)); g.strength = st; if (r > 1.32 && !g.flatStrut) { g.flatStrut = true; f.damaged = true; note(n(l) + ": shock absorber seal blown"); ev("strut"); } } }
        const double q = sq(kt / vle_); if (g.ext > 0.02 && !g.doorLost && q * (g.door > 0.3 ? 1.12 : 1) > sDoor_[l]) { g.doorLost = true; f.damaged = true; note(n(l) + fmt(" door torn off at %.0f kt", kt)); ev("panel"); if (rng_.uni() < 0.3) { g.jam = true; f.hydLeak[0] += 0.15; note(n(l) + ": mechanism bent, it does not move any more"); } } if (g.ext < 0.01 && !g.doorLost && eas > vd_ * std::sqrt(sDoor_[l])) { g.doorLost = true; f.damaged = true; note(n(l) + fmt(" door sucked off at %.0f kt", kt)); ev("panel"); }
        if (g.ext > 0.1 && q * g.ext > 1.55 * sDoor_[l] * g.strength) collapse(l, i, fmt("bent backwards by the air at %.0f kt", kt));
    }
}
void Damage::blowTyre(size_t w, const DmgIn& i, const std::string& why) {
    auto& x = i.gear.wheel[w]; if (x.flat > 0) return; x.flat = 1; f.damaged = true; const int k = i.gear.sideOf(x.leg); note(std::string("Tyre burst, ") + legName(x.leg, true) + fmt(" (wheel %.0f): ", (double)w - i.gear.leg[x.leg].first + 1) + why); ev(x.leg == 0 ? "tyre-n" : k == 0 ? "tyre-l" : "tyre-r"); if (x.leg == 0 || i.s.gs < 30) return; const double u = rng_.uni();
    if (u < 0.12) { f.hydLeak[k] += 0.3; note("Tyre debris cut a hydraulic line"); } else if (u < 0.20) { f.antiskid = false; note("Tyre debris cut the brake wiring: anti-skid lost"); } else if (u < 0.27 && i.surf.conf > 1) { f.sp[k][0] = false; note("Tyre debris hit the inner spoiler"); } else if (u < 0.31) { f.fuelLeak[k] = std::max(f.fuelLeak[k], 1.5); note("Tyre debris punched a hole in the wing tank"); } else if (u < 0.35) bird(lay_.engineAt(k ? 1 : -1), 1.0, i);
}
void Damage::tyres(double dt, const DmgIn& i) {
    const State& s = i.s; const double gs = s.gs / kKt; if (!s.wow) { tyreT_ = 0; } else if (gs > 208) { tyreT_ += dt * (gs - 200) / 12; }
    for (size_t w = 0; w < i.gear.wheel.size(); w++) {
        auto& x = i.gear.wheel[w]; const int sd = i.gear.sideOf(x.leg); if (i.gear.leg[x.leg].collapsed) { x.flat = 1; continue; } if (x.flat > 0) { if (x.temp > 750 && gs < 40 && chance(0.02, dt) && x.leg > 0 && wheelFire_[sd] <= 0) { wheelFire_[sd] = 0.05; note("Wheel fire at the " + std::string(SIDE[sd]) + " main gear"); ev("fire"); } continue; }
        if (x.skid > 7.5e6) blowTyre(w, i, "worn through by skidding"); else if (x.rim > 188) { x.flat = 1; f.damaged = true; note(fmt("Hot brake (%.0f C): the fuse plug let the tyre go flat", x.temp)); ev("hiss"); } else if (tyreT_ > 4 && x.N > 2e4 && chance(0.25 * (tyreT_ - 3), dt)) blowTyre(w, i, fmt("%.0f kt on the ground, the tyres are rated for 204 kt", gs)); else if (x.N > i.gear.leg[x.leg].burst && chance(4, dt)) blowTyre(w, i, fmt("%.0f t on one wheel", x.N / kG / 1000));
        if (x.temp > 1750 && x.leg > 0 && wheelFire_[sd] <= 0 && chance(0.05, dt)) { wheelFire_[sd] = 0.05; note(fmt("Brake fire at %.0f C", x.temp)); ev("fire"); }
    }
    for (int k = 0; k < 2; k++) if (wheelFire_[k] > 0) wheelFire_[k] = clamp(wheelFire_[k] + 0.03 * dt, 0, 1) * (s.tas > 60 && !s.wow ? 0.99 : 1);
}
void Damage::contacts(double dt, const DmgIn& i) {
    const State& s = i.s; bool belly = false, anyWater = false; int bellyWater = 0;
    for (auto& c : i.gear.contacts) {
        if (c.gone || !c.hit) continue; const bool wet = c.type == 2, grass = c.type == 1; const double E = c.E, vn = c.maxSink; const int k = c.kind == "pod" ? lay_.engineAt(c.p.y) : c.p.y > 0; anyWater |= wet; if (!wet && c.Fn > 1e4) major_ |= c.kind != "tail" && c.kind != "tip";
        if (!on_) { if (c.kind == "body" || c.kind == "nose" ? (vn > 7 || (c.v > 60 && c.d > 1.5)) : c.d > 3) lose("hit the ground"); continue; }
        if (wet && !water_) { water_ = true; major_ = true; note(fmt("Touched the water at %.0f kt, %.0f ft/min", s.gs / kKt, vn / kFt * 60)); ev("splash"); }
        if (c.kind == "tail") {
            /*wheels up: the aircraft lies on its engines and the rear fuselage. That is a belly landing, not a tail strike*/
            if (!tailHit_ && !belly_ && !wet && E > 2e4 && major_ && i.gear.leg[1].load + i.gear.leg[2].load < 1e4) { tailHit_ = belly_ = f.damaged = true; ev("belly"); note(fmt("Rear fuselage slides on the ground, landing gear not down: %.1f deg pitch, %.0f kt", s.theta * kDeg, s.cas / kKt)); }
            if (!tailHit_ && (E > 2e4 || vn > 1)) { tailHit_ = true; note(fmt(wet ? "Rear fuselage in the water: %.1f deg pitch, %.0f kt" : "Tail strike: %.1f deg pitch, %.0f kt", s.theta * kDeg, s.cas / kKt)); ev("tail-strike"); f.damaged = true; }
            if (vn > 5.5 && f.tail) breakTail(xA_[3], i, fmt("tail hit the ground at %.0f ft/min", vn / kFt * 60)); else if ((E > 1.5e6 || vn > 1.8 || c.d > 0.45) && f.hull < 0.004) { f.hull = 0.004 + 0.002 * std::min(20.0, E / 1e6) + 0.01 * std::max(0.0, vn - 1.5); f.damaged = true; note("Rear pressure bulkhead and skin damaged: the cabin will not hold its pressure"); }
        } else if (c.kind == "pod") {
            if (!f.engOn[k]) { c.gone = true; continue; } Engine& e = i.eng[k]; if (E > 5e3 && podE_[k] == 0) { podE_[k] = 1; note(fmt(wet ? "Engine %.0f nacelle touched the water: %.1f deg bank, %.1f deg pitch" : "Engine %.0f nacelle touched the ground: %.1f deg bank, %.1f deg pitch", k + 1., s.phi * kDeg, s.theta * kDeg)); ev(c.p.y > 0 ? "pod-r" : "pod-l"); f.damaged = true; }
            if ((wet ? E > 5e6 : E > 6e5) && podE_[k] < 2) { podE_[k] = 2; cutGens(k); e.fault.oilLeak = 9; note(fmt("Engine %.0f: accessory gearbox torn open, generators lost, oil leak", k + 1.)); } if ((E > 8e6 || vn > 2.2) && podE_[k] < 3) { podE_[k] = 3; e.fault.seize = true; if (!wet && rng_.uni() < 0.35) { f.fire[k] = std::max(f.fire[k], 0.1); ev("fire"); } note(fmt(wet ? "Engine %.0f swallowed water and stopped" : "Engine %.0f destroyed by ground contact", k + 1.)); }
            if (vn > 4.5 || c.d > 1.2 || (wet && c.v > 45 && c.d > 0.7) || (grass && c.v > 35 && E > 2.5e7 && chance(0.5, dt))) separate(k, i, wet ? "dug into the water" : "torn off by the ground");
        } else if (c.kind == "tip") {
            const double y = std::fabs(c.p.y); if (E > 3e3 && c.touches < 90) { c.touches = 99; f.damaged = true; note(std::string(Side[k]) + fmt((wet ? " wing tip touched the water: %.0f deg bank, %.0f kt" : " wing tip touched the ground: %.0f deg bank, %.0f kt"), std::fabs(s.phi * kDeg), s.gs / kKt)); ev(k ? "tip-r" : "tip-l"); } const double hs = 0.5 * b_;
            if (vn > 9 || (c.d > 1.4 && c.v > 30)) breakWing(k, y > 0.9 * hs ? 0.75 * hs : 0.525 * hs, i, water_ ? "hit the water" : "hit the ground"); else if (f.wingCut[k] > 90 && (wet ? c.v > 30 && c.d > 0.6 : E > 2.5e5 || vn > 1.2 || c.d > 0.35)) breakWing(k, 0.957 * hs, i, wet ? "dug into the water" : "ground contact"); else if (y > 0.92 * hs && y < 0.96 * hs && (E > 5e6 || (grass && c.v > 25 && c.d > 0.5))) breakWing(k, 0.895 * hs, i, "ground contact");
        } else if (c.kind == "fin") { if (c.v > 3 || vn > 1) breakFin(2, i, water_ ? "hit the water" : "hit the ground"); }
        else {   // fuselage
            const bool crown = c.p.z > 2, nose = c.kind == "nose"; belly |= !crown; if (c.name == "fin") { breakFin(2, i, water_ ? "hit the water" : "hit the ground"); c.gone = true; continue; } if (wet && !crown) bellyWater++;
            const double vMax = wet ? 5.0 : nose ? 5.0 : crown ? 3.0 : 7.0; if (vn > vMax || (crown && c.v > 25) || (c.d > 2.2 && c.v > 40 && !wet)) { lose(wet ? fmt("hit the water at %.0f ft/min", vn / kFt * 60) : fmt("fuselage hit the ground at %.0f ft/min and %.0f kt", vn / kFt * 60, s.gs / kKt)); if (!impact_) { impact_ = true; const bool fire = i.tank[0] + i.tank[1] + i.tank[2] + i.tank[3] > 3000 && !wet && s.gs > 25; if (fire) f.tankFire = 1; ev(fire ? "fireball" : "impact"); } }
            else { if (!belly_ && E > 2e4) { belly_ = f.damaged = major_ = true; ev("belly"); note(nose ? "Nose of the fuselage slides on the ground" : wet ? "Fuselage in the water" : "Fuselage slides on its belly"); } const double h = 0.003 + 1e-9 * E + 0.02 * sq(vn / vMax); f.hull = std::max(f.hull, std::min(h, 0.6)); if (!wet && vn > 0.75 * vMax && rng_.uni() < 0.2 * dt && f.tankFire <= 0) { f.tankFire = 0.05; ev("fire"); } }
        }
    }
    (void)belly; if (anyWater && bellyWater && s.gs < 3 && !acc_) { }
}
// ------------------------------------------------------------------ engines, fire
void Damage::separate(int k, const DmgIn& i, const std::string& why) {
    if (!f.engOn[k]) return; f.engOn[k] = false; f.damaged = major_ = true; i.eng[k].fault.off = true; i.eng[k].failed = true; const int sd = lay_.side(k); cutGens(k); f.engLeak[k] = 4; f.hydLeak[lay_.hydOf(k)] += 0.12; if (!tTail_ && f.fire[k] > 0.2 && f.engLeak[k] > 0 && !f.lpShut[k]) f.tankFire = std::max(f.tankFire, 0.15); f.fire[k] = 0;
    if (rng_.uni() < 0.35 && !tTail_ && i.surf.conf > 0.5 && !i.s.wow) { f.slat[sd] = false; f.slatJam = true; note(std::string("The engine took the ") + SIDE[sd] + " slat lines with it"); } podGone(k, i);
    note(fmt("Engine %.0f separated: ", k + 1.) + why); ev(fmt("eng-%.0f", k + 1.));
}
void Damage::burst(int k, const DmgIn& i) {
    Engine& e = i.eng[k]; if (e.fault.seize || !f.engOn[k]) return; e.fault.seize = true; e.fault.vib = 9; e.fault.loss = 1; f.damaged = true; note(fmt("Engine %.0f burst at %.0f %% N1, fragments went through the cowling", k + 1., i.eo[k].n1)); ev(fmt("burst-%.0f", k + 1.)); const double uh = rng_.uni(); const int h = lay_.nh == 2 ? uh < 0.5 : (int)(uh * lay_.nh), sd = lay_.side(k); f.hydLeak[h] += 0.5; note("Fragments cut the " + hydName(h, "lines", false));
    if (tTail_) {       // engines at the tail (727): the wing is out of reach; the pieces go into the rear cabin or into the engine beside it
        cutGens(k); if (rng_.uni() < 0.55) f.fire[k] = 0.12; if (rng_.uni() < 0.40) { f.hull = std::max(f.hull, 0.02); note("Fragments went through the wall of the rear cabin"); }
        const int o = k == 1 ? (rng_.uni() < 0.5 ? 0 : 2) : 1; if (o < ne_ && f.engOn[o] && rng_.uni() < 0.20) { i.eng[o].fault.vib = std::max(i.eng[o].fault.vib, 3.5); i.eng[o].fault.loss = std::min(0.9, i.eng[o].fault.loss + 0.25); note(fmt("Fragments damaged engine %.0f as well", o + 1.)); }
        return;
    }
    f.fuelLeak[sd] = std::max(f.fuelLeak[sd], 1 + 3 * rng_.uni()); f.crack[sd] = std::min(1.0, f.crack[sd] + 0.08 + 0.15 * rng_.uni()); f.sp[sd][1 + (size_t)(rng_.uni() * 3)] = false; cutGens(k); if (rng_.uni() < 0.55) f.fire[k] = 0.12; if (rng_.uni() < 0.15) { f.hull = std::max(f.hull, 0.012); note("A fragment went through the cabin wall"); }
}
void Damage::bird(int k, double kg, const DmgIn& i) {
    Engine& e = i.eng[k]; if (!f.engOn[k]) return; const double v = i.s.tas, n = i.eo[k].n1 / 100, w = clamp(kg * (sq(v / 90) * 0.5 + 1.1 * n * n) / 3.6, 0, 1.6) * (0.55 + 0.9 * rng_.uni()); f.damaged = true; ev(fmt("bird-%.0f", k + 1.));
    e.fault.vib = std::max(e.fault.vib, 1.2 + 6.5 * w); e.fault.loss = std::min(0.95, e.fault.loss + 0.50 * w); if (w > 0.25) e.fault.surge = std::max(e.fault.surge, clamp(1.15 * w, 0, 1)); if (w > 0.95) { e.failed = true; if (rng_.uni() < 0.15) f.fire[k] = 0.1; }
    note(fmt("Bird strike, engine %.0f, about %.1f kg at %.0f kt: ", k + 1., kg, v / kKt) + (w > 0.95 ? "the core flamed out" : w > 0.25 ? "fan blades bent, core damaged" : "fan blades bent"));
}
void Damage::iceIngest(int k, double mm, const DmgIn& i) {
    Engine& e = i.eng[k]; if (!f.engOn[k] || !i.eo[k].running) return; const double w = clamp((mm - 9) / 22, 0, 1) * (0.6 + 0.8 * rng_.uni()) * (0.6 + 0.4 * i.eo[k].n1 / 100); ev("ice");       // engines are certified to swallow what builds up in two minutes: harmless below about 9 mm
    if (w < 0.02) return; f.damaged = true; e.fault.vib = std::max(e.fault.vib, 0.8 + 3.0 * w); e.fault.loss = std::min(0.9, e.fault.loss + 0.12 * w); if (w > 0.55) { e.fault.surge = std::max(e.fault.surge, 0.35 * w); e.flameOut(); }
    note(fmt("%.0f mm of ice broke off the intake lip and went through engine %.0f", mm, k + 1.) + (w > 0.55 ? ": fan blades bent, flame-out" : ": fan blades nicked"));
}
void Damage::lightning(const DmgIn& i, PropertyBus& b) {
    ev("lightning"); b.set("dmg/lightning-seq", b.get("dmg/lightning-seq") + 1); static const char* at[] = {"nose", "left engine", "right engine", "left wing tip", "right wing tip"}; const int p = (int)(rng_.uni() * 4.999); note(std::string("Lightning struck the ") + at[p] + " and left at the tail");   // the current runs through the copper mesh in the skin: burn marks, seldom more
    const double u = rng_.uni(); if (u < 0.10) { const int g = (int)(rng_.uni() * 3.999); f.gen[g] = false; if (lay_.gen[g] >= 0) note(std::string("Generator ") + lay_.genText[g] + " tripped off line"); } else if (u < 0.18) { radar_ = false; note("The weather radar failed"); } else if (u < 0.22) { const int k = (int)(rng_.uni() * (ne_ - 0.001)); if (i.eo[k].running && i.eo[k].n1 < 60) { i.eng[k].flameOut(); note(fmt("Engine %.0f flamed out", k + 1.)); } } else if (u < 0.25) f.adr[(size_t)(rng_.uni() * 2.999)] = false;
}
void Damage::weather(double dt, const DmgIn& i, PropertyBus& b) {
    const State& s = i.s; if (s.wow || s.tas < 40) return; if (i.storm > 0.15 && chance(i.storm / 260, dt)) lightning(i, b);
    if (i.hail > 0.02) {
        const double o = dent_; dent_ = std::min(1.0, dent_ + dt / 75 * i.hail * sq(s.tas / 150) * (s.tas / 150)); auto at = [&](double x) { return o < x && dent_ >= x; };              // energy of the stones that hit
        if (at(0.12)) { f.damaged = true; note(fmt("Hail at %.0f kt dents the nose cone and the slats", s.tas / kKt)); } if (at(0.45)) { windshield_ = std::max(windshield_, 1.0); ev("glass"); note("Hail cracked the outer panes of the windshield"); } if (at(0.7)) { radar_ = false; ev("panel"); note("The nose cone is crushed, the weather radar failed"); }
        for (int k = 0; k < ne_; k++) if (i.eo[k].running && chance(0.010 * i.hail * (i.eo[k].n1 < 45 ? 3 : 1) * (i.ign ? 0.15 : 1), dt)) { i.eng[k].flameOut(); note(fmt("Engine %.0f flamed out in hail and heavy rain", k + 1.)); }
    }
}
void Damage::ashes(double dt, const DmgIn& i) {
    const double o = ash.dose; ash.step(dt, i.ash, i.s.tas, ne_, i.bleed, i.eo, i.eng); if (ash.dose <= 0) return; auto at = [&](double x) { return o < x && ash.dose >= x; };
    if (at(0.4)) { ev("ash"); note("Volcanic ash: smell of sulphur, haze in the cabin, sparks on the windshield"); } if (at(14.4)) { f.damaged = true; note("Ash dose above 14.4 g s/m3: the engines need an inspection"); } if (at(24)) note("The windshield and the landing lights are being sandblasted");
    for (int k = 0; k < 3; k++) if (!ashPit_[k] && ash.pit[k] >= 1) { ashPit_[k] = true; note(fmt("Ash blocked pitot tube %.0f", k + 1.)); }
    for (int k = 0; k < ne_; k++) {
        if (!ashOut_[k] && !i.eo[k].running && i.eng[k].fault.block > 0.6 && i.in.master[k]) { ashOut_[k] = true; note(fmt("Engine %.0f surged and flamed out: molten ash narrowed the turbine", k + 1.)); }
        if (ashOut_[k] && i.eo[k].running) { ashOut_[k] = false; note(fmt("Engine %.0f runs again: the ash glass broke off as the turbine cooled", k + 1.)); }
    }
}
void Damage::engines(double dt, const DmgIn& i, PropertyBus& b) {
    static const char* const fp[kEng] = {"controls/ovhd/fire-eng-1", "controls/ovhd/fire-eng-2", "controls/ovhd/fire-eng-3", "controls/ovhd/fire-eng-4"}; for (int k = 0; k < ne_; k++) {
        Engine& e = i.eng[k]; const EngineOut& o = i.eo[k]; if (!f.engOn[k]) continue; if (o.running && o.egt > egtMax_ + 20) { e.fault.loss = std::min(0.9, e.fault.loss + 2.5e-5 * (o.egt - egtMax_) * dt); }
        vibT_[k] = o.vib > 8 && o.n1 > 75 ? vibT_[k] + dt : std::max(0.0, vibT_[k] - dt); if (vibT_[k] > 40 && chance(0.02, dt)) burst(k, i); f.lpShut[k] = b.get(fp[k]) > 0.5; if (o.seized && e.fault.oilLeak > 0 && f.fire[k] <= 0 && rng_.uni() < 0.002 * dt) f.fire[k] = 0.05;
        if (!on_) continue; const bool full = (i.tank[2] > 10 || i.tank[lay_.side(k)] > 50); if (f.engLeak[k] > 0 && !f.lpShut[k] && i.in.master[k] && full && o.running && f.fire[k] <= 0 && chance(0.0015, dt)) { f.fire[k] = 0.05; }
    }
}
void Damage::fires(double dt, const DmgIn& i, PropertyBus& b) {
    static const char* an[kEng + 1][2] = {{"controls/ovhd/agent-eng-1-1", "controls/ovhd/agent-eng-1-2"}, {"controls/ovhd/agent-eng-2-1", "controls/ovhd/agent-eng-2-2"}, {"controls/ovhd/agent-eng-3-1", "controls/ovhd/agent-eng-3-2"}, {"controls/ovhd/agent-eng-4-1", "controls/ovhd/agent-eng-4-2"}, {"controls/ovhd/agent-apu-1", "controls/ovhd/agent-apu-1"}}; const bool apuPb = b.get("controls/ovhd/fire-apu") > 0.5; if (apuPb) f.apu = false;
    for (int k = 0; k <= kApu; k++) {
        if (k >= ne_ && k < kApu) continue; const bool isE = k < kApu, armed = isE ? f.lpShut[k] : apuPb; for (int a = 0; a < (isE ? 2 : 1); a++) { bool p = b.get(an[k][a]) > 0.5; if (p && !ag_[k][a]) { if (!armed || !f.bottle[k][a]) { b.set(an[k][a], 0); p = false; } else { f.bottle[k][a] = false; if (isE) for (int j = k / bottles_ * bottles_, z = std::min(ne_, j + bottles_); j < z; j++) f.bottle[j][a] = false; /* Boeing: two bottles serve all engines of a twin or trijet, on the 747 the two of a wing */ ev("agent"); if (f.fire[k] > 0) { ext_[k] = 9; extOk_[k] = rng_.uni() < (burn_[k] < 90 ? 0.88 : 0.6); } note(isE ? fmt("Extinguisher %.0f discharged into engine %.0f", a + 1., k + 1.) : std::string("Extinguisher discharged into the APU")); } } ag_[k][a] = p; }
        double& I = f.fire[k]; if (I <= 0) { if (burn_[k] > 0) f.fireT[k] = 0; f.det[k] = false; continue; } const bool fed = !isE ? f.apu && i.sys.apuN > 5 : (i.in.master[k] && !f.lpShut[k] && !(tTail_ && b.get(k == 0 ? "b/fuel/shutoff-1" : k == 1 ? "b/fuel/shutoff-2" : "b/fuel/shutoff-3") > 0.5)) || f.fuelLeak[lay_.side(k)] > 0; if (burn_[k] == 0) { note(isE ? fmt("Fire in engine %.0f", k + 1.) : std::string("Fire in the APU")); ev("fire"); f.damaged = true; } f.fireT[k] += dt; burn_[k] += I * dt;
        if (ext_[k] > 0) { ext_[k] -= dt; I = std::max(extOk_[k] ? 0.0 : 0.05, I - 0.16 * dt); if (extOk_[k] && I <= 0.01) { I = 0; note(isE ? fmt("Fire in engine %.0f is out", k + 1.) : std::string("APU fire is out")); continue; } } else I = clamp(I + (fed ? 0.022 : 0.006 * (burn_[k] > 60 ? 1 : -1)) * dt, 0, 1); if (I <= 0) { I = 0; f.det[k] = false; continue; }
        if (I > 0.08 && f.fireT[k] > 2) f.det[k] = true; if (!isE) { if (i.s.wow && f.det[k] && f.fireT[k] > 5) f.apu = false; if (burn_[k] > 100 && f.pump[1]) { f.hydLeak[1] += 0.4; f.pump[1] = false; note("The APU fire burnt through the tail cone"); f.apu = false; } continue; }
        // a fire that is left alone: accessories, engine, fuel line, pylon and wing structure
        if (burn_[k] > 25 && f.bleed[k]) { cutGens(k); f.bleed[k] = false; } if (burn_[k] > 45 && !i.eng[k].failed) { i.eng[k].failed = true; note(fmt("Engine %.0f stopped, burnt out", k + 1.)); } if (burn_[k] > 80 && f.engLeak[k] <= 0) { f.engLeak[k] = 1.5; f.hydLeak[lay_.hydOf(k)] += 0.4; note("The fire burnt through the fuel and hydraulic lines in the pylon"); }
        if (burn_[k] > 120 && tTail_) { if (f.hull < 0.03) { f.hull = std::max(f.hull, 0.03); f.hydLeak[lay_.hydOf(k)] += 0.3; note("The fire burnt through the skin of the rear fuselage"); } } else if (burn_[k] > 120) { double& cr = f.crack[lay_.side(k)]; cr = std::min(1.0, cr + 0.004 * I * dt); } if (burn_[k] > 200 && (!tTail_ || k != 1) && chance(0.02, dt)) separate(k, i, "the pylon burnt through");
    }
    // cargo holds: smoke is detected within a minute, the isolation valves close by themselves; the agent knocks the fire down and the metered bottle keeps it down for the diversion. Without it the liner burns through
    static const char* cd[2] = {"controls/ovhd/smoke-fwd", "controls/ovhd/smoke-aft"}; for (int k = 0; k < 2; k++) {
        const bool p = b.get(cd[k]) > 0.5 && (!lay_.boeing || b.get("b/x/cargo-disch") > 0.5);      /* Boeing: ARM chooses the hold, DISCH fires the bottle */ if (p && !cg_[k]) { if (f.cargoBottle) { f.cargoBottle = false; f.cargoSup[k] = true; ev("agent"); note(k ? "Agent discharged into the aft cargo hold" : "Agent discharged into the forward cargo hold"); } else if (!lay_.boeing) b.set(cd[k], 0); } cg_[k] = p;
        double& I = f.cargo[k]; if (I <= 0) { f.cargoDet[k] = false; f.cargoT[k] = 0; continue; } if (f.cargoT[k] == 0) note(k ? "Fire in the aft cargo hold" : "Fire in the forward cargo hold"); f.cargoT[k] += dt; f.cargoDet[k] = f.cargoT[k] > 8;
        I = f.cargoSup[k] ? std::max(0.04, I - 0.02 * dt) : std::min(1.0, I + 0.0022 * dt); if (I > 0.6 && !f.damaged) f.damaged = true;
        if (I > 0.75 && !cb_[k]) { cb_[k] = true; if (k) { f.hydLeak[1] += 0.5; f.gen[3] = false; } else { f.adr[1] = false; f.prim[1] = false; } note("The cargo fire burnt through the liner into the wiring and pipes"); } if (I >= 1 && f.cargoT[k] > 900 && f.hull < 0.25) { f.hull = 0.25; note("The cargo fire burnt through the skin"); } if (f.cargoT[k] > 1500 && I >= 1 && !f.lost) { f.lost = true; f.lostWhy = "CARGO FIRE"; }
    }
    if (f.tankFire > 0) { const int k = f.crack[1] > f.crack[0] || f.wingCut[1] < f.wingCut[0]; f.tankFire = clamp(f.tankFire + (i.s.tas > 120 && f.tankFire < 0.3 ? -0.02 : 0.02) * dt, 0, 1); f.crack[k] = std::min(1.0, f.crack[k] + 0.006 * f.tankFire * dt); if (f.crack[k] >= 1 && f.wingCut[k] > 0.38 * 0.5 * b_ && !i.s.wow) breakWing(k, 0.371 * 0.5 * b_, i, "burnt through"); }
}
// ------------------------------------------------------------------ failures chosen by the player or by chance
void Damage::commands(const DmgIn& i, PropertyBus& b) {
    auto edge = [&](const char* id) { const std::string n = std::string("fail/") + id; const double v = b.get(n), o = cmd_[id]; cmd_[id] = v; return v > 0.5 && o <= 0.5 ? 1 : v <= 0.5 && o > 0.5 ? -1 : 0; };
    auto one = [&](const char* id, auto on, auto offF) { int e = edge(id); if (e > 0) { on(); } else if (e < 0) offF(); }; auto nop = [] {};
    for (int k = 0; k < ne_; k++) {
        const std::string n = std::to_string(k + 1); Engine& e = i.eng[k]; auto fix = [&] { e.fault = Engine::Fault{}; e.failed = false; e.oilQ = 22; f.fire[k] = 0; burn_[k] = 0; };
        one(("engine-" + n).c_str(), [&] { note("Engine " + n + " flamed out"); }, nop); one(("birds-" + n).c_str(), [&] { bird(k, 1.8 + 2 * rng_.uni(), i); }, fix); one(("surge-" + n).c_str(), [&] { e.fault.surge = std::max(e.fault.surge, 0.6); note("Engine " + n + ": compressor stalls at high power"); }, fix); one(("oil-" + n).c_str(), [&] { e.fault.oilLeak = 9; note("Engine " + n + " loses oil"); }, fix); one(("fire-" + n).c_str(), [&] { if (f.engOn[k]) f.fire[k] = std::max(f.fire[k], 0.1); }, fix); one(("burst-" + n).c_str(), [&] { burst(k, i); }, fix); one(("sep-" + n).c_str(), [&] { separate(k, i, "failure selected"); }, nop); one(("gen-" + n).c_str(), [&] { cutGens(k); }, [&] { cutGens(k, true); }); if (k < 2) one(("pack-" + n).c_str(), [&] { f.pack[k] = false; }, [&] { f.pack[k] = true; });
    }
    if (lay_.boeing) for (int k = 0; k < 2; k++) {      // a pack that shut itself down can be reset once it has cooled (TRIP RESET 727/737, PACK RESET 747, AIR COND RESET 777/787)
        if (f.pack[k]) packCool_[k] = i.s.t; else if (i.s.t - packCool_[k] > 30 && (b.get("b/x/trip-reset") > 0.5 || b.get("b/x/pack-reset") > 0.5 || b.get("b/x/air-cond-reset") > 0.5)) { f.pack[k] = true; note(std::string(k ? "Right" : "Left") + " air conditioning pack reset"); }
    }
    one("birds-both", [&] { const int skip = ne_ > 2 ? (int)(rng_.uni() * ne_) : -1; for (int k = 0; k < ne_; k++) if (k != skip) bird(k, 3.6 + 1.5 * rng_.uni(), i); if (rng_.uni() < 0.4) windshield_ = 1; }, nop); one("hyd-green", [&] { f.hydLeak[0] = 2; note(hydName(0, "system", true) + " leaks"); }, [&] { f.hydLeak[0] = 0; f.hydQty[0] = 100; }); one("hyd-yellow", [&] { f.hydLeak[1] = 2; note(hydName(1, "system", true) + " leaks"); }, [&] { f.hydLeak[1] = 0; f.hydQty[1] = 100; }); if (lay_.nh > 2) one("hyd-blue", [&] { f.hydLeak[2] = 2; note(hydName(2, "system", true) + " leaks"); }, [&] { f.hydLeak[2] = 0; f.hydQty[2] = 100; }); if (lay_.nh > 3) one("hyd-4", [&] { f.hydLeak[3] = 2; note(hydName(3, "system", true) + " leaks"); }, [&] { f.hydLeak[3] = 0; f.hydQty[3] = 100; });
    one("apu-fire", [&] { f.fire[kApu] = std::max(f.fire[kApu], 0.1); }, [&] { f.fire[kApu] = burn_[kApu] = 0; f.apu = true; }); one("slow-leak", [&] { f.hull = std::max(f.hull, 0.022); note("The cabin loses pressure slowly"); }, [&] { f.hull = 0; }); one("decompression", [&] { f.hull = std::max(f.hull, 0.9); f.cargoDoor = false; ev("decompression"); note("Cargo door blown out: explosive decompression"); }, [&] { f.hull = 0; }); one("windshield", [&] { windshield_ = 1; ev("glass"); note("Outer pane of the captain's windshield cracked"); }, [&] { windshield_ = 0; });
    one("fuel-leak-l", [&] { f.fuelLeak[0] = 3; note("Left wing tank leaks"); }, [&] { f.fuelLeak[0] = 0; }); one("fuel-leak-r", [&] { f.fuelLeak[1] = 3; note("Right wing tank leaks"); }, [&] { f.fuelLeak[1] = 0; }); one("fuel-leak-eng", [&] { f.engLeak[0] = 3; note("Fuel line of engine 1 leaks"); }, [&] { f.engLeak[0] = 0; });
    one("pitot-1", [&] { f.icePitot[0] = 0.06; note("Pitot tube 1 blocked"); }, [&] { f.icePitot[0] = 0; }); one("pitot-all", [&] { for (int k = 0; k < 3; k++) f.icePitot[k] = 0.06 + 0.1 * k; note("Ice crystals block the pitot tubes"); }, [&] { for (double& x : f.icePitot) x = 0; }); one("adr-1", [&] { f.adr[0] = false; }, [&] { f.adr[0] = true; }); one("prims", [&] { for (bool& x : f.prim) x = false; note(lay_.boeing ? "All primary flight computers lost: direct mode" : "All primary flight control computers lost"); }, [&] { for (bool& x : f.prim) x = true; }); one("cargo-fwd", [&] { f.cargo[0] = 0.1; f.cargoSup[0] = false; }, [&] { f.cargo[0] = 0; }); one("cargo-aft", [&] { f.cargo[1] = 0.1; f.cargoSup[1] = false; }, [&] { f.cargo[1] = 0; }); one("prim-1", [&] { f.prim[0] = false; }, [&] { f.prim[0] = true; });
    one("flaps", [&] { f.flapJam = true; }, [&] { f.flapJam = false; }); one("slats", [&] { f.slatJam = true; }, [&] { f.slatJam = false; }); one("aileron-l", [&] { f.ailIn[0] = f.ailOut[0] = false; f.damaged = true; ev("ail-l"); note("Left ailerons lost"); }, [&] { f.ailIn[0] = f.ailOut[0] = true; }); one("elevator-r", [&] { f.elev[1] = false; f.damaged = true; ev("elev-r"); note("Right elevator lost"); }, [&] { f.elev[1] = true; }); one("rudder", [&] { f.rudder = false; f.damaged = true; ev("rudder"); note("Rudder lost"); }, [&] { f.rudder = true; }); one("spoilers", [&] { for (auto& a : f.sp) for (size_t n = 0; n < kSpl; n += 2) a[n] = false; }, [&] { for (auto& a : f.sp) for (bool& n : a) n = true; });
    static const char* gn[3] = {"gear-nose", "gear-left", "gear-right"}; for (int l = 0; l < 3; l++) one(gn[l], [&] { i.gear.leg[l].jam = true; softJam_[l] = rng_.uni() < 0.6; }, [&] { i.gear.leg[l].jam = false; }); const bool gN = b.get("controls/gear-gravity") > 0.5, gW = i.gear.n == 5 && b.get("cfg/boeing") > 0.5 ? b.get("b/x/altn-gear-wing") > 0.5 : gN; if (gN || gW) for (int l = 0; l < i.gear.n; l++) if ((l == 1 || l == 2 ? gW : gN) && i.gear.leg[l].jam && softJam_[l] && i.in.gear > 0.5) { i.gear.leg[l].jam = softJam_[l] = false; note("Gravity extension freed the landing gear"); }
    one("tyre-left", [&] { blowTyre((size_t)i.gear.leg[1].first + 1, i, "failure selected"); }, [&] { for (auto& w : i.gear.wheel) if (w.leg == 1) w.flat = 0; }); one("tyre-right", [&] { blowTyre((size_t)i.gear.leg[2].first + 1, i, "failure selected"); }, [&] { for (auto& w : i.gear.wheel) if (w.leg == 2) w.flat = 0; }); one("antiskid", [&] { f.antiskid = false; }, [&] { f.antiskid = true; }); one("nws", [&] { f.nws = false; }, [&] { f.nws = true; });
    one("winglet-l", [&] { breakWing(0, 0.957 * 0.5 * b_, i, "failure selected"); }, nop); one("wing-r", [&] { breakWing(1, 0.63 * 0.5 * b_, i, "failure selected"); }, nop); one("fin", [&] { breakFin(2, i, "failure selected"); }, nop); one("tail", [&] { breakTail(xA_[2], i, "failure selected"); }, nop); one("lightning", [&] { lightning(i, b); }, nop);
}
void Damage::random(double dt, const DmgIn& i, PropertyBus& b) {
    const int m = (int)b.get("fail/random"); if (m <= 0 || f.lost || t_ < 20) return; const State& s = i.s; const double rate = m >= 2 ? 1 / 900.0 : 1 / 14400.0;
    if (!s.wow && s.ra < 900 && s.tas > 50 && chance(rate * 0.8, dt)) { const double u = rng_.uni(); if (u < 0.75) bird(ne_ == 2 ? rng_.uni() < 0.5 : (int)(rng_.uni() * (ne_ - 0.001)), 0.3 + 1.6 * rng_.uni() * rng_.uni(), i); else { windshield_ = 1; f.damaged = true; ev("glass"); note("Bird hit the windshield: outer pane cracked"); } }
    if (!chance(rate, dt)) return; static const char* pick[] = {"engine-1", "engine-2", "surge-1", "surge-2", "oil-1", "oil-2", "fire-1", "fire-2", "hyd-green", "hyd-yellow", "gen-1", "gen-2", "pack-1", "pack-2", "slow-leak", "windshield", "fuel-leak-l", "fuel-leak-r", "pitot-1", "adr-1", "prim-1", "flaps", "slats", "gear-nose", "gear-left", "gear-right", "tyre-left", "tyre-right", "antiskid", "nws", "burst-1", "decompression", "pitot-all", "cargo-fwd", "cargo-aft"};
    const char* p = pick[(size_t)(rng_.uni() * (double)std::size(pick))]; const bool ground = !std::strcmp(p, "tyre-left") || !std::strcmp(p, "tyre-right"); if (ground && !(s.wow && s.gs > 40)) return; if ((!std::strcmp(p, "decompression") || !std::strcmp(p, "pitot-all")) && s.pAlt < 6000) return; if (b.get(std::string("cfg/no-fail/") + p) > 0.5) return; b.set(std::string("fail/") + p, 1);
}
void Damage::step(double dt, const DmgIn& i, PropertyBus& b) {
    t_ += dt; on_ = b.get("sim/damage-off") < 0.5; const State& s = i.s; for (double& x : f.icePitot) if (x > 0.05 && x < 1) x = std::min(1.0, x + 0.04 * dt);
    if (b.get("controls/ovhd/probe-heat") > 0.5 || s.T > 278) for (int k = 0; k < 3; k++) if (f.icePitot[k] >= 1 && b.get(k ? "fail/pitot-all" : "fail/pitot-1") > 0.5 && s.T > 278) f.icePitot[k] = 0;
    commands(i, b);
    if (crashWhy_.empty()) for (auto& c : i.gear.contacts) if (!c.gone && c.hit && c.maxSink > (c.kind == "body" || c.kind == "nose" || c.kind == "fin" ? 5 : 7)) {      // a hard impact is the cause of everything that breaks from now on
        const bool wet = c.type == 2; crashWhy_ = fmt(wet ? "hit the water at %.0f kt, sinking %.0f ft/min" : "hit the ground at %.0f kt, sinking %.0f ft/min", s.gs / kKt, c.maxSink / kFt * 60); major_ = true; if (wet && !water_) { water_ = true; ev("splash"); } break; }
    if (on_) { wing(dt, i); fuselage(dt, i); flutter(dt, i); fin(dt, i); highLift(dt, i); gear(dt, i); tyres(dt, i); } contacts(dt, i); engines(dt, i, b); fires(dt, i, b); if (on_) { weather(dt, i, b); ashes(dt, i); } random(dt, i, b);
    if (windshield_ >= 1 && s.pAlt > 3000 && s.cas > 130 * 1.5 && chance(0.0004, dt) && f.hull < 0.3) { f.hull = 0.45; windshield_ = 2; ev("decompression"); note("The windshield gave way: explosive decompression"); }
    i.gear.antiskid = f.antiskid && !(f.rst[0][R_BRK] && f.rst[1][R_BRK]) && b.get("controls/anti-skid-off") < 0.5;
    // what the flight control computers can still do
    int bad = 0, sec = 0; for (int k = 0; k < 3; k++) bad += !f.primOk(k), sec += !f.secOk(k); f.law = bad >= 3 ? 2 : 0; int adr = 0; for (int k = 0; k < 3; k++) adr += !f.adrOk(k); if (f.irLost >= 2 && !s.wow) f.law = std::max(f.law, 1); b.set("sys/fctl/backup", bad >= 3 && sec >= 3); const bool noHyd = !i.sys.hyd.any(); if (adr >= 2 || (noHyd && !s.wow) || !f.rudder || f.finCut < 90 || !f.stab[0] || !f.stab[1] || (!f.elev[0] && !f.elev[1]) || f.wingCut[0] < 0.8 * 0.5 * b_ || f.wingCut[1] < 0.8 * 0.5 * b_) f.law = std::max(f.law, 1);
    still_ = s.gs < (water_ ? 2.0 : 0.6) && (s.wow || major_) ? still_ + dt : 0; if (major_ && still_ > 2.5 && !acc_ && !f.lost && s.agl < 12) { acc_ = true; note(water_ ? "The aircraft floats. Evacuate." : fmt("The aircraft came to rest. Largest load factor of the flight %+.1f g", nzMax_)); b.set("sim/accident", 1); }
}
void Damage::publish(PropertyBus& b, const Gear& g) {
    for (int k = 0; k < 2; k++) {
        const std::string s = k ? "-r" : "-l"; b.set("dmg/wing-cut" + s, f.wingCut[k]); b.set("dmg/wing-crack" + s, f.crack[k]); b.set("dmg/ail-in" + s, f.ailIn[k]); b.set("dmg/ail-out" + s, f.ailOut[k]); b.set("dmg/flap-in" + s, f.flap[k][0]); b.set("dmg/flap-out" + s, f.flap[k][1]); b.set("dmg/slat" + s, f.slat[k]); b.set("dmg/stab" + s, f.stab[k]); b.set("dmg/elev" + s, f.elev[k]); b.set("dmg/wing-load" + s, rWing_[k]); b.set("dmg/wheel-fire" + s, wheelFire_[k]); b.set("dmg/fuel-leak" + s, f.fuelLeak[k]);
        for (size_t p = 0; p < (size_t)lay_.spl; p++) b.set("dmg/spoiler" + s + std::to_string(p + 1), f.sp[k][p]);
    }
    for (int k = 0; k < ne_; k++) { const std::string n = std::to_string(k + 1), e = "dmg/eng-" + n; b.set(e + "-on", f.engOn[k]); b.set("eng/" + n + "/fire-int", f.fire[k]); b.set(e + "-leak", f.lpShut[k] ? 0 : f.engLeak[k]); b.set("dmg/ash-dep-" + n, ash.dep[k]); }
    b.set("dmg/fin-cut", f.finCut); b.set("dmg/rudder", f.rudder); b.set("dmg/tail", f.tail); b.set("dmg/fus-cut", fusCut_); b.set("dmg/nose-cut", f.noseCut); b.set("dmg/cargo-door", f.cargoDoor); b.set("dmg/hail", dent_); b.set("dmg/scour", ash.veil()); b.set("dmg/ash-dose", ash.dose); b.set("dmg/radar", radar_); b.set("dmg/tail-load", std::max(rTail_[0], rTail_[1])); b.set("dmg/fus-load", rFus_); b.set("dmg/wing-load-y", rWing_[0] > rWing_[1] ? rAt_[0] : rAt_[1]); b.set("dmg/fin-load", rFin_); b.set("dmg/flutter", f.flutter); b.set("dmg/flutter-ph", f.flutterPh); b.set("dmg/shake", f.shake); b.set("dmg/fire-apu", f.fire[kApu]); b.set("dmg/fire-tank", f.tankFire); b.set("dmg/windshield", windshield_); b.set("dmg/hull", f.hull); b.set("dmg/any", f.damaged); b.set("dmg/water", water_);
    for (int l = 0; l < g.n; l++) { const std::string L = std::string("dmg/") + legId(l); b.set(L, !g.leg[l].collapsed); b.set(L + "-door", !g.leg[l].doorLost); } for (size_t w = 0; w < g.wheel.size(); w++) b.set("dmg/tyre-" + std::to_string(w), g.wheel[w].flat);
    // where metal scrapes: force x speed, for sparks and noise
    double sc[7] = {0}; for (auto& c : g.contacts) { const int n = c.kind == "tail" ? 0 : c.kind == "pod" ? (c.p.y > 0 ? 2 : 1) : c.kind == "tip" ? (c.p.y > 0 ? 4 : 3) : c.kind == "nose" ? 6 : 5; if (c.hit && c.type != 2) sc[n] = std::max(sc[n], c.Fn * c.v * 1e-6); } static const char* S[7] = {"dmg/scrape-tail", "dmg/scrape-pod-l", "dmg/scrape-pod-r", "dmg/scrape-tip-l", "dmg/scrape-tip-r", "dmg/scrape-belly", "dmg/scrape-nose"}; for (int n = 0; n < 7; n++) b.set(S[n], sc[n]); double rim = 0; for (auto& w : g.wheel) if (w.flat > 0.5 && w.N > 1e4) rim = std::max(rim, std::fabs(w.w * w.R) * w.N * 1e-6); b.set("dmg/rim", rim);
    if (!evs_.empty()) { for (auto& e : evs_) { evSeq_++; b.setStr("dmg/ev/" + std::to_string(evSeq_ % 32), e); } evs_.clear(); b.set("dmg/ev-seq", evSeq_); }
    if ((int)b.get("dmg/log-seq") != logSeq_) { std::string t; for (auto& l : log_) t += l + "\n"; b.setStr("dmg/report", t); b.set("dmg/log-seq", logSeq_); }
    b.set("dmg/nz-max", nzMax_); b.set("dmg/nz-min", nzMin_);
}
}  // namespace fdm
