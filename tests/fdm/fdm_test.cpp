#include <random>
#include <array>
// Headless flight tests: flies automated scenarios and compares with published A350-900 numbers (sources: aircraft/a350-900/fdm/SOURCES.md).
//   fdm_test [filter] [-v]     filter = substring of the scenario name, -v prints traces.   exit code = number of failed checks
#include <chrono>
#include <complex>
#include <cstdarg>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <functional>
#include <fstream>
#include <map>
#include "FlightModel.h"
#include "Fuel.h"
#include "Geo.h"
#include "Util.h"
using namespace fdm;

struct Check { std::string scen, name; double v, lo, hi; std::string unit, ref; };
static std::vector<Check> g_checks;
static std::string g_scen; static bool g_verbose = false; static std::string g_dir = "aircraft/a350-900";
static void check(const std::string& n, double v, double lo, double hi, const char* unit, const char* ref) { g_checks.push_back({g_scen, n, v, lo, hi, unit, ref}); if (g_verbose) std::printf("   -> %-46s %10.3f  [%g .. %g] %s\n", n.c_str(), v, lo, hi, unit); }
static void tol(const std::string& n, double v, double ref, double pct, const char* unit, const char* src) { check(n, v, ref - std::fabs(ref) * pct / 100, ref + std::fabs(ref) * pct / 100, unit, src); }

// The aircraft under test. The scenarios were written with the weights and speeds of the A350-900; for another type (--dir=...) they are translated to the same place between its empty, maximum landing and maximum take-off weight.
static struct Ty { bool a350 = true, raw = false, bo = false; int dets[5] = {0, 1, 2, 3, 4}; int ne = 2; double oew = 142000, mlw = 207000, mtow = 283000, pay = 53700, fuel = 108330, vref = 140; json fdm, pub, engine;
    double w(double g) const { return a350 || raw ? g : g <= 142000 ? g * oew / 142000 : g <= 207000 ? oew + (g - 142000) * (mlw - oew) / 65000 : mlw + (g - 207000) * (mtow - mlw) / 76000; }
    double v(double kt, double g, int flaps) const { return a350 || raw || (!flaps && kt >= 245) ? kt : kt * (vref * std::sqrt(w(g) / mlw)) / (140 * std::sqrt(g / 207000)); }
    double ref(double g) const { return a350 ? 140 * std::sqrt(g / 207000) : raw ? vref * std::sqrt(g / mlw) : vref * std::sqrt(w(g) / mlw); }
    // the tests speak of the Airbus lever: 1 to 3 for take-off, 4 for landing. On a Boeing these stand for flaps 1 (or the smallest take-off setting), 5, 15 and the usual landing setting; detents are given as 100 + n
    int det(int f) const { return f >= 100 ? f - 100 : bo ? dets[std::clamp(f, 0, 4)] : f; }
    void load(const std::string& d) { std::ifstream(d + "/fdm/fdm.json") >> fdm; bo = fdm.contains("boeing"); if (bo) { auto& q = fdm["speeds"]["boeing"]; auto& t = q["takeoff"]; for (int k = 0; k < 3; k++) dets[k + 1] = t[std::min((size_t)k, t.size() - 1)]; dets[4] = q["landing_default"]; } a350 = d.find("a350-900") != std::string::npos; if (a350) return; auto& m = fdm["mass"]; oew = m["oew_kg"]; mlw = m["mlw_kg"]; mtow = m["mtow_kg"]; pay = m["max_payload_kg"]; auto& f = fdm["fuel"]; fuel = 2 * (double)f["wing_kg"] + (double)f["centre_kg"] + f.value("trim_kg", 0.0); std::ifstream(d + "/fdm/published.json") >> pub; std::ifstream(d + "/" + fdm["engine"].get<std::string>()) >> engine; vref = pub["vapp_kt"]; ne = pub["n_engines"]; }
} g_ty;
struct Runway { double lat, lon, elev, course, len, slope, gs = 3; bool app = false; };                                        // threshold, m MSL, true deg, m, rise per metre
static const Runway GVA22{46.24875, 6.12821, 416.0, 225.6, 3900, 0.0036}, GVA04{46.22362, 6.09236, 430.0, 45.6, 3900, -0.0036}, SEA{45.0, 6.0, 0.0, 90.0, 5000, 0};
// data/world/nav.json thresholds with the ILS as the game computes it (Sim::updateNav: beam flown by pos/alt-msl-m, i.e. the CG)
static const Runway APP22{46.250312, 6.127024, 415.55, 225.384, 3900, 0.0036, 3, true}, ZRH14{47.482111, 8.536081, 427.34, 137.331, 3151, 0, 3, true}, SIR25{46.221849, 7.338767, 482.38, 252.894, 1953, -0.0011, 6, true};
static int g_unexpected = 0; static bool g_expect = false;                                       // damage in scenarios that fly normally
struct Sim {
    ~Sim() { if (!g_expect && b.get("dmg/any") > .5) { g_unexpected++; std::printf("UNEXPECTED DAMAGE in %s:\n%s", g_scen.c_str(), b.str("dmg/report").c_str()); } }
    PropertyBus b; EnvCallbacks env; std::unique_ptr<FlightModel> m; double t = 0, wE = 0, wN = 0, wU = 0, turb = 0; Runway rw = SEA; bool useRw = true, ils = false; double locErr = 0;
    explicit Sim(double elev = 0, double isa = 0) {
        rw = SEA; rw.elev = elev; env.isa_dev_C = isa; env.ground = [this](double la, double lo) { GroundSample g; double n, e; geo::offset(rw.lat, rw.lon, la, lo, n, e); double c = rw.course * kRad, a = n * std::cos(c) + e * std::sin(c); g.elevation_m = rw.elev + rw.slope * clamp(a, 0, rw.len); double sl = a > 0 && a < rw.len ? rw.slope : 0; g.nx = -sl * std::sin(c); g.ny = -sl * std::cos(c); g.nz = 1; return g; };
        env.wind = [this](double, double, double) { WindSample w; w.e = wE; w.n = wN; w.u = wU; w.turb = turb; return w; }; env.rough = std::getenv("FDMT_ROUGH") ? std::atof(std::getenv("FDMT_ROUGH")) : 0; m = FlightModel::create(g_dir, b, env); if (g_ty.bo) { b.set("ap/assist", 1); b.set("fbw/trim-help", 1); } if (!m) { std::printf("cannot create model\n"); std::exit(99); }
    }
    double g(const char* n) const { return b.get(n); }
    void set(const char* n, double v) { b.set(n, v); }
    void wind(double fromDeg, double kt) { wE = -std::sin(fromDeg * kRad) * kt * kKt; wN = -std::cos(fromDeg * kRad) * kt * kKt; }
    void along(double& a, double& y) const { double n, e; geo::offset(rw.lat, rw.lon, g("pos/lat-deg"), g("pos/lon-deg"), n, e); double c = rw.course * kRad; a = n * std::cos(c) + e * std::sin(c); y = -n * std::sin(c) + e * std::cos(c); }
    void ilsUpdate() {
        if (!ils) return; double a, y; along(a, y);
        if (rw.app) {
            double ant = rw.len + 300, to = ant - a, ang = std::atan2(y, std::max(1.0, to)) * kDeg, fs = clamp(std::atan2(105.0, ant) * kDeg, 1.4, 3.0), dg = 300 - a, ea = std::atan2(g("pos/alt-msl-m") - rw.elev, std::max(1.0, std::hypot(dg, y))) * kDeg, gfs = 0.24 * rw.gs, d = std::hypot(a, y); bool lv = to > 0 && std::fabs(ang) < 35 && d < 25 * kNm;
            set("nav/ils/tuned", 1); set("nav/ils/loc-fs-deg", fs); set("nav/ils/loc-dev", clamp(-ang / fs, -1.2, 1.2)); set("nav/ils/loc-valid", lv); set("nav/ils/gs-fs-deg", gfs); set("nav/ils/gs-angle-deg", rw.gs); set("nav/ils/gs-dev", clamp((rw.gs - ea) / gfs, -1.2, 1.2)); set("nav/ils/gs-valid", lv && std::fabs(ang) < 10 && dg > 0 && d < 18 * kNm); set("nav/ils/loc-antenna-m", ant); set("nav/ils/course-true-deg", rw.course); set("nav/ils/course-deg", wrap360(rw.course - g("att/magvar-deg"))); set("nav/ils/dist-nm", d / kNm); return;
        } double dl = rw.len + 300 - a, ang = std::atan2(-y, std::max(dl, 1.0)) * kDeg; set("nav/ils/tuned", 1); set("nav/ils/loc-valid", std::fabs(ang) < 35 && dl > 0); set("nav/ils/loc-dev", clamp(ang / 2.5, -1, 1)); double dg = 300 - a, h = g("pos/origin-z") - 5.5 - (rw.elev + rw.slope * 300);
        set("nav/ils/gs-valid", dg > 30); set("nav/ils/gs-dev", dg > 30 ? clamp((3.0 - std::atan2(h, std::hypot(dg, 120.0)) * kDeg) / 0.7, -1, 1) : 0); set("nav/ils/course-deg", wrap360(rw.course - g("att/magvar-deg") + locErr)); set("nav/ils/dist-nm", std::hypot(std::max(-a, 0.0), y) / kNm); if (a > 0) set("nav/ils/dist-nm", a / kNm);
    }
    void tick() { ilsUpdate(); m->step(1.0 / 120); t += 1.0 / 120; }
    template <class F> bool until(double maxT, F f) { double t0 = t; while (t - t0 < maxT) { tick(); if (f()) return true; } return false; }
    void run(double s) { until(s, [] { return false; }); }
    void ground(double tow, int flaps, double fuel = -1, bool eng = true) { tow = g_ty.w(tow); InitState s; s.latDeg = rw.lat; s.lonDeg = rw.lon; geo::move(rw.lat, rw.lon, 60 * std::cos(rw.course * kRad), 60 * std::sin(rw.course * kRad), s.latDeg, s.lonDeg); s.hdgTrueDeg = rw.course; s.onGround = true; s.enginesRunning = eng; s.flaps = g_ty.det(flaps); load(s, tow, fuel); m->reset(s); t = 0; }
    static void load(InitState& s, double gw, double fuel = -1) { double u = gw - g_ty.oew; if (fuel < 0) fuel = clamp(u - std::min(g_ty.a350 ? 40000.0 : .745 * g_ty.pay, u * 0.45), 6000, g_ty.fuel); s.fuelKg = fuel; s.payloadKg = clamp(u - fuel, 0, g_ty.pay); }
    void air(double gw, double altFt, double kt, double hdg, int flaps = 0, bool gear = false, double fuel = -1) { kt = g_ty.v(kt, gw, flaps); gw = g_ty.w(gw); InitState s; s.latDeg = rw.lat; s.lonDeg = rw.lon; s.altM = altFt * kFt; s.hdgTrueDeg = hdg; s.iasKt = kt; s.onGround = false; s.enginesRunning = true; s.flaps = g_ty.det(flaps); s.gearDown = gear; load(s, gw, fuel); m->reset(s); t = 0; if (g_ty.bo && g_ty.ne == 3) { b.set("ap/assist", 1); b.set("ap/cmd/athr", 1); } }
    void airAt(double lat, double lon, double gw, double altFt, double kt, double hdg, int flaps, bool gear, double fuel = -1) { kt = g_ty.v(kt, gw, flaps); gw = g_ty.w(gw); InitState s; s.latDeg = lat; s.lonDeg = lon; s.altM = altFt * kFt; s.hdgTrueDeg = hdg; s.iasKt = kt; s.onGround = false; s.enginesRunning = true; s.flaps = g_ty.det(flaps); s.gearDown = gear; load(s, gw, fuel); m->reset(s); t = 0; if (g_ty.bo && g_ty.ne == 3) { b.set("ap/assist", 1); b.set("ap/cmd/athr", 1); } }
    void tla(double v) { if (g_ty.bo && v > .6 && g("eng/lever-to") < .3) tick(); if (g_ty.bo && v >= .99) v = std::max(g("eng/lever-to"), .6); else if (g_ty.bo && std::fabs(v - .70) < 1e-6) { if (g("ap/athr") > .5) return; if (g("eng/lever-clb") > .3) v = g("eng/lever-clb"); } set("controls/tla-1", v); set("controls/tla-2", v); if (g_ty.ne > 2) { set("controls/tla-3", v); set("controls/tla-4", v); } }
    double ff() const { double f = 0; for (int e = 0; e < g_ty.ne; e++) f += g(e == 0 ? "eng/1/ff-kgph" : e == 1 ? "eng/2/ff-kgph" : e == 2 ? "eng/3/ff-kgph" : "eng/4/ff-kgph"); return f; }
    void press(const char* n) { if (g_ty.bo && g_ty.ne == 3 && !std::strcmp(n, "athr")) { b.set("ap/assist", 1); tick(); }       /* 727: no autothrottle, the second pilot moves the levers */ b.set(std::string("ap/cmd/") + n, 1); }
    void hands() { set("controls/pitch", 0); set("controls/roll", 0); set("controls/yaw", 0); }
    void trace(const char* tag) { if (!g_verbose) return; double a, y; along(a, y); std::printf("%6.1f %-5s %6.0f/%5.0f %5.1fkt M%.2f vs%6.0f th%5.1f al%5.1f ph%5.1f hd%5.1f nz%5.2f q%5.2f p%5.1f be%5.1f el%5.1f st%4.1f ail%5.1f rd%5.1f N1 %4.1f/%4.1f a%7.0f y%6.1f|%s|%s/%s|%s/%s|%s|%s %.0f\n", t, tag, g("pos/alt-ind-ft"), g("pos/ra-ft"), g("vel/cas-kt"), g("vel/mach"), g("vel/vs-fpm"), g("att/pitch-deg"), g("air/alpha-deg"), g("att/roll-deg"), g("att/hdg-true-deg"), g("acc/nz"), g("att/q-dps"), g("att/p-dps"), g("air/beta-deg"), g("surf/elevator-l"), g("surf/stab"), g("surf/aileron-l-in"), g("surf/rudder"), g("eng/1/n1"), g("eng/2/n1"), a, y, b.str("ap/fma/thrust").c_str(), b.str("ap/fma/vert").c_str(), b.str("ap/fma/vert-armed").c_str(), b.str("ap/fma/lat").c_str(), b.str("ap/fma/lat-armed").c_str(), b.str("ap/fma/land").c_str(), b.str("fbw/phase").c_str(), g("spd/target-kt")); }
};
struct Every { double dt, next = 0; bool operator()(double t) { if (t + 1e-9 < next) return false; next = t + dt; return true; } };

#include "damage.inc"
#include "weather.inc"
#include "replay.inc"
#include "rewind.inc"
#include "scenarios.inc"
#include "fueltest.inc"
#include "types.inc"
#include "boeing.inc"
#include "flare.inc"
#include "fuzz.inc"
#include "sweep.inc"
#include "boeing_limits.inc"
#include "figures.inc"

int main(int argc, char** argv) {
    std::string filt; for (int i = 1; i < argc; i++) { if (!std::strcmp(argv[i], "-v")) g_verbose = true; else if (!std::strncmp(argv[i], "--dir=", 6)) g_dir = argv[i] + 6; else filt = argv[i]; } g_ty.load(g_dir);
    if (filt.rfind("type", 0) == 0) { static const std::pair<const char*, void (*)()> one[] = {{"type-break", boBreak}, {"type-share", boShare}, {"type-stance", tyStance}, {"type-rewind", scRewind}, {"type-margin", tyMargin}, {"type-high", tyHigh}, {"type-jdn", tyJdn}, {"type-turn", tyTurn}, {"type-fuel", typeFuel}, {"type-engine", tyEngine}, {"type-speeds", tySpeeds}, {"type-order", tyOrder}, {"type-pedals", tyPedals}, {"type-engineout", tyEngineOut}, {"type-direct", tyDirect}, {"type-alpha", tyAlpha}, {"type-vspeeds", tyVspeeds}, {"type-climbout", tyClimbOut}, {"type-landing", tyLanding}, {"type-climb", tyClimb}, {"type-autoland", tyLand}, {"type-hand", tyHand}, {"type-flare", tyFlare}, {"type-rops", tyRops}, {"type-range", tyRange}, {"type-sar", tySar}, {"type-mach", tyMach}, {"type-ceil", tyCeil}, {"type-tofl", tyTofl}, {"type-surface", tySurface}, {"type-stall", boStall}, {"type-trim", boTrim}, {"type-modes", boModes}, {"type-extra", boExtra}, {"type-switches", boSwitches}, {"type-small", boSmall}, {"type-auto", boAuto}, {"type-run", boRun}, {"type-rotate", boRotate}, {"type-refs", boRefs}}; g_scen = filt; bool any = false; for (auto& [n, f] : one) if (filt == n) { f(); any = true; } if (!any) { scType(); tyBoeing(); } }
    for (int i = 1; i < argc; i++) if (!std::strcmp(argv[i], "--sweep")) return sweep::run(i + 1 < argc && argv[i + 1][0] != '-' ? argv[i + 1] : "");       // measurements for the audit of the flight dynamics: group|quantity|condition|value|unit
    for (int i = 1; i + 1 < argc; i++) if (!std::strcmp(argv[i], "--fuzz")) return fuzz(std::atoi(argv[i + 1]), i + 2 < argc && argv[i + 2][0] != '-' ? std::atoi(argv[i + 2]) : 1);
    for (int i = 1; i + 1 < argc; i++) if (!std::strcmp(argv[i], "--replay")) return replay(argv[i + 1], i + 2 < argc ? std::atof(argv[i + 2]) : 0);
    for (int i = 1; i < argc; i++) if (!std::strcmp(argv[i], "--seg") || !std::strcmp(argv[i], "--vmcg") || !std::strcmp(argv[i], "--aeo") || !std::strcmp(argv[i], "--pitch-n1") || !std::strncmp(argv[i], "--tofl", 6)) g_ty.raw = true;
    for (int i = 1; i < argc; i++) if (!std::strcmp(argv[i], "--pitch-n1")) return i + 2 < argc && argv[i + 1][0] != '-' ? pitchN1(std::atof(argv[i + 1]), std::atof(argv[i + 2])) : pitchN1();
    for (int i = 1; i + 5 < argc; i++) if (!std::strcmp(argv[i], "--seg")) { std::printf("gradient %.2f %%\n", secondSegment(std::atof(argv[i + 1]) * 1000, std::atof(argv[i + 2]), std::atoi(argv[i + 3]), std::atof(argv[i + 4]), std::atof(argv[i + 5]))); return 0; }
    for (int i = 1; i + 2 < argc; i++) if (!std::strcmp(argv[i], "--vmcg")) { std::printf("deviation %.2f m\n", vmcgSwing(std::atof(argv[i + 1]) * 1000, std::atof(argv[i + 2]))); return 0; }
    for (int i = 1; i < argc; i++) if (!std::strcmp(argv[i], "--flaps")) return flapSteps();
    for (int i = 1; i < argc; i++) if (!std::strcmp(argv[i], "--brakes")) return brakeTable();
    for (int i = 1; i < argc; i++) if (!std::strcmp(argv[i], "--flare-moments")) return flareMoments();
    for (int i = 1; i + 4 < argc; i++) if (!std::strcmp(argv[i], "--rot")) return rotRun(std::atof(argv[i + 1]), std::atof(argv[i + 2]), std::atoi(argv[i + 3]), std::atof(argv[i + 4]), i + 5 < argc ? std::atof(argv[i + 5]) : -100, i + 6 < argc ? std::atof(argv[i + 6]) : 1);
    for (int i = 1; i + 1 < argc; i++) if (!std::strcmp(argv[i], "--bus")) return busDump(argv[i + 1]);
    for (int i = 1; i + 6 < argc; i++) if (!std::strcmp(argv[i], "--aeo")) { aeoRun(std::atof(argv[i + 1]), std::atof(argv[i + 2]), std::atof(argv[i + 3]), std::atoi(argv[i + 4]), std::atof(argv[i + 5]), std::atof(argv[i + 6]), i + 7 < argc && argv[i + 7][0] != '-' ? std::atof(argv[i + 7]) : 1); return 0; }
    for (int i = 1; i + 5 < argc; i++) if (!std::strcmp(argv[i], "--tofl") || !std::strcmp(argv[i], "--tofl-raw") || !std::strcmp(argv[i], "--tofl-v1")) { g_rawTofl = !std::strcmp(argv[i], "--tofl-raw"); g_balance = !std::strcmp(argv[i], "--tofl-v1"); toflTable(std::atof(argv[i + 1]), std::atof(argv[i + 2]), std::atof(argv[i + 3]), std::atof(argv[i + 4]), std::atof(argv[i + 5])); return 0; }
    for (auto& [n, f] : kScenarios) if (filt.empty() || n.find(filt) != std::string::npos) { g_scen = n; g_expect = n == "rewind" || n == "recorded flights" || n == "damage" || n == "weather" || n == "robustness" || n == "restart"; if (g_verbose) std::printf("== %s\n", n.c_str()); auto t0 = std::chrono::steady_clock::now(); f(); if (g_verbose) std::printf("   (%.2f s)\n", std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count()); }
    if (filt.empty() && g_ty.a350) check("scenarios with unexpected damage", g_unexpected, 0, 0, "-", "normal flying never exceeds a limit load");
    int bad = 0; std::string last; std::printf("\n%-6s %-52s %11s   %-23s %-8s %s\n", "", "check", "measured", "accepted", "unit", "reference");
    for (auto& c : g_checks) { bool ok = std::isfinite(c.v) && c.v >= c.lo && c.v <= c.hi; bad += !ok; if (c.scen != last) { std::printf("-- %s\n", c.scen.c_str()); last = c.scen; } char r[64]; std::snprintf(r, sizeof r, "%.4g .. %.4g", c.lo, c.hi); std::printf("%-6s %-52s %11.3f   %-23s %-8s %s\n", ok ? "PASS" : "FAIL", c.name.c_str(), c.v, r, c.unit.c_str(), c.ref.c_str()); }
    std::printf("\n%zu checks, %d failed\n", g_checks.size(), bad); return bad;
}
