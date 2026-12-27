// Values of the mechanical instruments of each pilot (compass systems, static ports, self tests), the standby horizon with its gyro, the keyboard of the inertial display unit, engine figures stored for the mechanics (757, 767).
// Everything that lasts longer than one step is kept on the bus, so that going back in time brings it back as well.
#include "Suite.h"
#include "Syn.h"
namespace av::boeing {
// alternate static port: it feels a little less pressure than the free air (1.2 % of the dynamic pressure, E), so altitude and speed read high, more so the faster the aircraft flies
StaticErr staticError(Props& p, int side) {
    if (!p.on(side ? "b/x/static-r" : "b/x/static-l")) return {}; const double v = p.g("vel/ias-kt"); if (v < 30) return {}; const double q = .6125 * v * .51444 * v * .51444, h = clampd(p.g("pos/alt-press-ft"), -1000, 45000), rho = 1.225 * std::pow(1 - 6.8756e-6 * h, 4.2559); return {.012 * q / (rho * 9.81) * 3.28084, .006 * v};
}
void SuiteBase::instruments(PropertyBus& b, double dt) {
    auto on = [&](const char* n) { return b.get(n) > .5; }; auto ease = [&](const std::string& n, double to, double rate) { const double q = b.has(n) && !fresh_ ? b.get(n) : to; b.set(n, q + clampd(to - q, -rate * dt, rate * dt)); };
    // standby horizon: pulling the knob holds the gyro level with the aircraft; let go in a bank or a climb it keeps that error and rights itself by 3 degrees a minute
    { const bool cage = on("b/x/stby-cage"); const double at[2] = {b.get("att/pitch-deg"), b.get("att/roll-deg")}; static const char* const off[2] = {"b/ins/stby/off-p", "b/ins/stby/off-r"}; static const char* const n[2] = {"b/ins/stby/pitch", "b/ins/stby/roll"};
      for (int i = 0; i < 2; i++) { double q = fresh_ ? 0 : b.get(off[i]); if (cage) q = -at[i]; else q -= clampd(q, -.05 * dt, .05 * dt); b.set(off[i], q); b.set(n[i], i ? wrap180(at[i] + q) : clampd(at[i] + q, -90, 90)); } }
    if (st_.type != 727) return;
    // compass systems: SLAVED follows the magnetic sensor; FREE is a gyro that the rotation of the earth carries away (11 degrees an hour at 47 north) and that SET HDG turns
    const double mag = b.get("att/hdg-mag-deg"), drift = 15.04 * std::sin(b.get("pos/lat-deg") * kD2R) / 3600; double off[2];
    for (int k = 0; k < 2; k++) { const std::string n = std::to_string(k + 1), o = "b/ins/compass-off-" + n; double q = fresh_ ? 0 : b.get(o); const int t = turned(b, "b/x/compass-set-" + n); if (b.get("b/x/compass-free-" + n) > .5) q = wrap180(q + t - drift * dt); else q -= clampd(q, -2 * dt, 2 * dt); b.set(o, off[k] = q); b.set("b/ins/sync-" + n, clampd(q, -10, 10)); }
    const int cs = (int)std::lround(b.get("b/sw/compass"));
    for (int s = 0; s < 2; s++) {
        const std::string P = s ? "b/ins/r/" : "b/ins/l/"; const StaticErr e = staticError(live(b), s); b.set(P + "hdg", wrap360(mag + off[cs == 0 ? 0 : cs == 2 ? 1 : s])); b.set(P + "alt", b.get("pos/alt-ind-ft") + e.alt); b.set(P + "alt-press", b.get("pos/alt-press-ft") + e.alt); b.set(P + "ias", b.get("vel/ias-kt") + e.ias);
        const double kt = std::max(40.0, b.get("vel/ias-kt")); b.set(P + "mach", b.get("vel/mach") * (1 + e.ias / kt));
        // self tests: the radio altimeter goes to 100 ft, the command bars to a climb with a bank to the right (E)
        ease(P + "ra", on(s ? "b/x/ra-test-r" : "b/x/ra-test-l") ? 100 : std::min(2700.0, b.get("pos/ra-ft")), 1600); const bool t = on(s ? "b/x/fd-test-2" : "b/x/fd-test-1"); ease(P + "fd-roll", t ? 15 : b.get("ap/fd-roll-deg"), 90); ease(P + "fd-pitch", t ? 8 : b.get("ap/fd-pitch-deg"), 60); b.set(P + "fd-on", t || b.get(s ? "ap/fd2" : "ap/fd1") > .5);
    }
}
// keyboard of the inertial display unit: position typed as N4727.5 E00833.5 (only needed while aligning; the FMC does the same on POS INIT)
void SuiteBase::irsKeys(PropertyBus& b) {
    if (!hit(b, "b/irs/key")) return; const int k = (int)std::lround(b.get("b/irs/key")); static const char letter[10] = {0, 0, 'N', 0, 'W', 'H', 'E', 0, 'S', 0}; std::string t = b.str("b/irs/typed");
    if (k == 11) t.clear(); else if (k == 10) { if (t.size() == 6 && (t[0] == 'N' || t[0] == 'S')) b.setStr("b/irs/lat", t), t.clear(); else if (t.size() == 7 && (t[0] == 'E' || t[0] == 'W')) { b.setStr("b/irs/lon", t); t.clear(); if (!b.str("b/irs/lat").empty()) b.set("fms/pos-init", 1); } else if (!t.empty()) t = "ERROR"; }
    else if (t.size() < 7) { if (t == "ERROR") t.clear(); if (t.empty() && k < 10 && letter[k]) t += letter[k]; else if (!t.empty()) t += (char)('0' + k); } b.setStr("b/irs/typed", t);
}
// ---------------------------------------------------------------- 757, 767: figures kept for the mechanics
const std::vector<std::string>& eventNames() { static const std::vector<std::string> v = [] { std::vector<std::string> r; for (int e = 1; e <= 2; e++) for (const char* k : {"epr-ind", "n1", "egt-c", "n2", "n3", "ff-kgph", "oil-press-psi", "oil-temp-c", "oil-qty", "vib"}) r.push_back("eng/" + std::to_string(e) + "/" + k); for (const char* k : {"mass/gross-kg", "pos/alt-press-ft", "vel/ias-kt", "vel/mach", "air/tat-c", "air/sat-c", "sys/apu/n", "sys/apu/egt", "sys/elec/load-apu", "sim/flight-time-s"}) r.push_back(k); return r; }(); return v; }
void SuiteBase::recorder(PropertyBus& b, double dt) {
    auto store = [&](const std::string& to) { for (auto& n : eventNames()) b.set(to + n, b.get(n)); b.set(to + "have", 1); }; auto wipe = [&](const std::string& x, const char* what) { for (int e = 1; e <= 2; e++) for (const char* k : {"n1", "egt-c", "n2", "n3", "oil-temp-c"}) b.set(x + std::to_string(e) + "/" + k, 0), b.set("b/excd-s/" + std::to_string(e) + "/" + k, *what ? 0 : b.get("b/excd-s/" + std::to_string(e) + "/" + k)); };
    if (fresh_) b.set("b/evt/man/have", 0), b.set("b/evt/auto/have", 0), wipe("b/excd/", "all"), wipe("b/max/", "");
    if (push(b, "b/x/event-record")) store("b/evt/man/"); if (push(b, "b/x/eicas-rec")) store("b/evt/man/"); if (push(b, "b/x/eicas-erase")) b.set("b/evt/man/have", 0), b.set("b/evt/auto/have", 0), wipe("b/excd/", "all"), wipe("b/max/", ""); if (push(b, "b/x/max-ind")) wipe("b/max/", "");
    // limits passed: the highest value and for how long; the first one of a kind stores a picture of all figures by itself
    const EngLim q = engLim(live(b)); const bool three = usesEpr(live(b)); for (int e = 1; e <= 2; e++) { const std::string E = std::to_string(e) + "/"; const bool st = b.get("eng/" + E + "starting") > .5; const std::pair<const char*, double> L[5] = {{"n1", q.n1}, {"egt-c", st ? q.start : q.egt}, {"n2", q.n2}, {"n3", three ? 99. : 0.}, {"oil-temp-c", q.oilTr}};
        for (auto& [k, lim] : L) { const double v = b.get("eng/" + E + k); if (lim <= 0 || v <= lim) continue; if (b.get("b/excd/" + E + k) <= 0) store("b/evt/auto/"); for (const char* x : {"b/excd/", "b/max/"}) b.set(x + E + k, std::max(v, b.get(x + E + k))); b.set("b/excd-s/" + E + k, b.get("b/excd-s/" + E + k) + dt); } }
}
} // namespace av::boeing
