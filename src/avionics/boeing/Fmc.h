#pragma once
// Flight management computer of the Boeing types: route (the one the simulator flies), modification waiting for EXEC, predictions, take-off and landing speeds, thrust limits, receivers, messages.
// Runs on the simulation thread. The pages of a type are written by a class derived from Fmc (737NG: Fmc737.mm); they reach the display thread as lines "mcdu/<n>/line/<0..13>".
#include "Boeing.h"
#include "../Fmplan.h"
namespace av::boeing {
using namespace av::fm;
constexpr int W = 24;
// 14 lines of 24 characters with a colour letter each: w white g green c cyan a amber m magenta, r = shaded (modified); capital = large. '#' = box to be filled in, '`' = degrees
struct Page { std::string a[14], c[14]; Page() { for (auto& s : a) s.assign(W, 'w'); for (auto& s : c) s.assign(W, ' '); }
    void put(int row, int col, const std::string& s, char k = 'w', bool big = true) { for (size_t i = 0; i < s.size(); i++) { const int q = col + (int)i; if (q < 0 || q >= W || row < 0 || row > 13) continue; c[row][(size_t)q] = s[i]; a[row][(size_t)q] = big ? (char)toupper(k) : (char)tolower(k); } }
    void right(int row, const std::string& s, char k = 'w', bool big = true, int end = W) { put(row, end - (int)s.size(), s, k, big); }
    void mid(int row, const std::string& s, char k = 'w', bool big = true, int at = W / 2) { put(row, at - (int)s.size() / 2, s, k, big); }
    void lab(int l, const std::string& s, char k = 'w') { put(2 * l - 1, 0, " " + s, k, false); } void labR(int l, const std::string& s, char k = 'w') { right(2 * l - 1, s + " ", k, false); }
    void L(int l, const std::string& s, char k = 'w', bool big = true) { put(2 * l, 0, s, k, big); } void R(int l, const std::string& s, char k = 'w', bool big = true) { right(2 * l, s, k, big); }
    void line(int row) { put(row, 0, std::string(W, '-'), 'w', false); }
};
struct Pred { double x = 0, leg = 0, trk = 0, t = 0, fob = 0, alt = 0, spd = 0, mach = 0; };      // of a waypoint: distance along the route from the aircraft NM, length and magnetic course of the leg, seconds, fuel kg, height ft, speed
struct TypeData {      // numbers of the type out of its own data files
    std::string model = "737-800", engine = "CFM56-7B26", thrust = "26K"; std::vector<Pt> toga, mct, clb, fan; bool epr = false, jt8d = false; double togaMach = 0, slope = .0045, flat = 15, n1 = 1, n1Droop[6] = {0, 0, 1, 0, 0, 1} /* as EngineDeck::gauge */, wing = 124.6, clbCas = 280, clbMach = .78, crzMach = .785, desCas = 280, desMach = .78, oew = 41412, mzfw = 62732, mtow = 79016, mlw = 66361, ceiling = 41000, ff = .037, trimLo = -1.6, trimHi = 2.2, stabGrad[2] = {0, 0};
    std::vector<std::string> flap; std::vector<int> toDet, ldDet; std::vector<double> levConf, clmax; std::vector<Pt> trim;
    static TypeData load(const std::string& dir);
};
enum class Rate { TO, GA, CON, CLB, CRZ };

struct FmcLogic {
    using App = std::function<std::string(const std::string&)>;
    explicit FmcLogic(const std::string& dir) : ac(TypeData::load(dir)) {}
    virtual ~FmcLogic() = default;
    void step(PropertyBus& b, double dt, const App& app);
protected:
    struct Key { std::string name; int id, cnt; double last; };
    struct Unit { std::string page, sp, err, look, icao, back; int sub = 0, sel = -1; bool del = false; std::string out[14]; double clrT = -9; int clrN = 0; };
    virtual void press(Unit& u, const std::string& key) = 0;      // every key but EXEC, letters, digits, CLR, DEL
    virtual void build(Unit& u, Page& p) = 0;
    virtual std::string first() = 0;                                // page after switching on
    // ---- bus
    double g(const char* n, double d = 0) const { return bus->has(n) ? bus->get(n) : d; } double gs(const std::string& n, double d = 0) const { return bus->has(n) ? bus->get(n) : d; } bool on(const char* n, double d = 0) const { return g(n, d) > .5; } std::string s(const char* n) const { return bus->str(n); }
    void set(const char* n, double v) { bus->set(n, v); } std::string ask(const std::string& q) const { return app_ && *app_ ? (*app_)(q) : "NOT ALLOWED"; } void text(const std::string& n, const std::string& v) { if (bus->str(n) != v) bus->setStr(n, v); }
    bool ground() const { return on("gear/left/wow", 1) || on("gear/right/wow", 1); } double alt() const { return g("pos/alt-ind-ft", g("pos/alt-msl-ft")); } double var() const { return g("env/magvar-deg"); } double crz() const { return std::max(1000.0, g("fms/crz-fl", 350) * 100); } double gw() const { return g("mass/gross-kg", 60000); } double utc() const { return g("sim/time-utc-s"); }
    int nEng() const { return (int)g("cfg/engines", 2); } bool engines() const { for (int e = 1; e <= nEng(); e++) if (gs("eng/" + std::to_string(e) + "/running") > .5) return true; return false; } double ff() const { double q = 0; for (int e = 1; e <= nEng(); e++) q += gs("eng/" + std::to_string(e) + "/ff-kgph"); return q; }
    bool lbs() const { return on("cfg/lbs"); } double wt(double kg) const { return kg * (lbs() ? 2.20462 : 1) / 1000; } double kg(double shown) const { return shown * 1000 / (lbs() ? 2.20462 : 1); }
    double transAlt() const { return g("fms/trans-alt-ft") > 0 ? g("fms/trans-alt-ft") : 7000; }
    // ---- route
    void sync(); void fresh(); Plan& shown() { return mod_ ? tm_ : act_; } const Plan& shown() const { return mod_ ? tm_ : act_; } Plan& edit() { if (!mod_) { tm_ = act_; mod_ = true; direct_ = false; } return tm_; } void erase() { mod_ = direct_ = needAct_ = false; spMod_ = spAct_; crzMod_ = 0; exitMod_ = descNow_ = perfMod_ = false; }
    bool pending() const { return (mod_ && !needAct_) || !(spMod_ == spAct_) || crzMod_ > 0 || exitMod_ || descNow_ || perfMod_; } bool exec(Unit& u);
    std::vector<Pred> predict(const Plan& P, double* tc = nullptr, double* td = nullptr) const; double pathAlt(const Plan& P, const std::vector<double>& x, double nm, double top) const; void pathStep(double dt);      // height of the descent path nm ahead of the aircraft (x: distance of every waypoint from here)
    bool place(Unit& u, const std::string& id, Wp& w); bool insert(Unit& u, Plan& P, int i, const Wp& w); bool arrival(Unit& u, Plan& P, int keep, const std::string& icao, const std::string& rwy); bool fromTo(Unit& u, const std::string& dep, const std::string& rwy, const std::string& dest); void directTo(const Wp& w, int next, double inbound = -1); bool newHold(Unit& u, int i); bool cruise(Unit& u, std::string t); std::string apply(const Plan& P);
    static std::string rwyName(const std::string& id) { bool r = id.size() > 5; for (size_t i = 0; r && i < 6; i++) r = i < 4 ? isalpha((unsigned char)id[i]) : isdigit((unsigned char)id[i]); return r ? "RW" + id.substr(4) : id; }
    // ---- numbers
    int clbDerate() const { return (int)clampd(std::lround(g("ap/clb-derate")), 0, 2); } std::string clbName(int d) const { return d ? fmt(ac.wing > 300 || digi_ ? "CLB %d" : "CLB-%d", d) : "CLB"; }      // climb with less thrust, full again from 15,000 ft
    double isaT(double ft) const { return std::max(-56.5, 15 - .0019812 * ft); } double rating(Rate r, double flexC = 0, double ft = -9999, double tatC = -999, double mach = -1) const;      // N1 in per cent
    double flex() const { const double q = g("fms/flex-man-c"); return q > 0 ? q : q < 0 ? 0 : g("ap/flex-temp-c"); }
    double eprOf(double n1) const; void thrustPanel();      // pressure ratio that belongs to an N1 now; thrust mode select panel of the 757 and 767
    double stillTemp() const { return g("air/sat-c", 15); } Rate rateNow() const; std::string rateName(Rate r) const; double optAlt() const { return std::min(level(.545), maxAlt() - 1500); } double maxAlt() const { return std::min(level(.605), ac.ceiling); } double level(double cl) const;
    double vref(int det, double kgW = 0) const { const std::string n = "spd/man-" + std::to_string(det); return gs(n, g("spd/vref", 140)) * (kgW > 0 ? std::sqrt(kgW / std::max(20000.0, gw())) : 1); } int toFlap() const; double vTo(int i, int det) const;      // V1, VR, V2 as the flight model computes them for this flap position
    double landingKg() const; double ldgElev() const { return g("fms/ldg-elev-ft"); }
    struct Speeds { double clbCas = 0, clbMach = 0, crzMach = 0, desCas = 0, desMach = 0; int clb = 0, crz = 0; bool operator==(const Speeds&) const = default; };      // 0 = economy; clb 1 MAX RATE, 2 MAX ANGLE, 3 ENG OUT; crz 1 LRC, 2 ENG OUT
    double clbCas(const Speeds& q) const, clbMach(const Speeds& q) const, crzMach(const Speeds& q) const, desCas(const Speeds& q) const, desMach(const Speeds& q) const; double ci() const { return g("fms/cost-index", 30); }
    // ---- scratchpad, messages
    void bad(Unit& u, const char* m = "INVALID ENTRY") { u.err = m; } void used(Unit& u) { u.sp.clear(); u.del = false; } void tell(const char* m, bool alert) { for (auto& q : msgs_) if (q.first == m) return; msgs_.push_back({m, alert}); } void untell(const char* m) { std::erase_if(msgs_, [&](auto& q) { return q.first == m; }); }
    bool value(Unit& u, const char* prop, double lo, double hi, double k = 1); void go(Unit& u, const char* p) { u.page = p; u.sub = 0; u.sel = -1; }
    void alerts(); void speedsOut(); void routeOut(); void receivers(double dt); void navPanels(double dt); void common(Unit& u, const std::string& k); void publish(int n); bool powered(int n) const;
    TypeData ac; PropertyBus* bus = nullptr; const App* app_ = nullptr; Unit u_[3]; std::vector<Key> key_[3]; int units_ = 2; double t_ = 0, drawn_ = -10, seq_ = -1, la0_ = 0, lo0_ = 0, dt_ = 0; int count_ = -1; bool digi_ = false; double tempWas_ = -999; Plan act_, tm_; bool mod_ = false, direct_ = false, needAct_ = false, exitMod_ = false, descNow_ = false, perfMod_ = false; Speeds spAct_, spMod_; double crzMod_ = 0;
    std::vector<std::pair<std::string, bool>> msgs_; std::map<std::string, bool> said_; std::vector<Wp> user_; int phase_ = 0; double altIntv_ = -1, vBase_[3] = {0, 0, 0}; bool wasAir_ = false, gnd_ = false; bool vAuto_ = false; int toDet_ = 0, ldDet_ = 0, derate_ = 0; double vrefSel_ = 0; std::string from_; double fromT_ = 0, fromAlt_ = 0, fromFuel_ = 0; int actWas_ = -1; std::map<std::string, double> last_; std::string vorTyped_[2], ilsId_; Rate rate_ = Rate::TO; int rateSel_ = -1, dWas_ = 0; double fxWas_ = 0, derateN1[2] = {.031, .063};
    struct Descent { std::string id; double d = 0, h = 0, alt = 0; } des_;      // path in the descent: a straight line from here (d NM before the next constraint, height h) down to it, as the flight model flies it
    struct Fix { std::string id; double la = 0, lo = 0, brg[3] = {}, dist[3] = {}; } fix_[2];
};
FmcLogic *newFmc737(const std::string& dir), *newFmc777(const std::string& dir), *newFmc757(const std::string& dir), *newFmc727(const std::string& dir);
std::string hhmm(double s, bool tenth = false), latlon(double la, double lo); double tasOf(double cas, double mach, double ft, double isa); void destPoint(double a, double b, double az, double nm, double& c, double& d);
} // namespace av::boeing
