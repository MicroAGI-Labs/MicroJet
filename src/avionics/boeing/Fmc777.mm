// Control display units of the 777 and 747-400 (three) and 787 (two, on the glass of the wide displays): VNAV on one page of three, thrust limits, navigation radios, alternates and data link on keys of their own.
#include "FmcPages.h"
namespace av::boeing {
namespace {
struct Fmc777 final : FmcPages {
    explicit Fmc777(const std::string& dir) : FmcPages(dir) { units_ = 3; appDet[0] = 4; appDet[1] = 5; appDet[2] = 6; maxMach = .88; derateN1[0] = .0513; derateN1[1] = .0995; vnav3 = true; limName = "THRUST LIM>"; if (dir.find("787") != std::string::npos) { units_ = 2; appDet[0] = 7; appDet[1] = 8; appDet[2] = 9; maxMach = .89; } if (dir.find("747") != std::string::npos) maxMach = .91, trimAdd = 3; }
    double vr(int det, double k) const override { return det == appDet[0] ? vref(appDet[2], k) * 1.065 : vref(det, k); }      // flaps 20: landing on one engine (estimate: 6.5 % above flaps 30)
    static const char* vnavPage(int phase) { return phase < 2 ? "CLB" : phase == 2 ? "CRZ" : "DES"; }
    void press(Unit& u, const std::string& k) override {
        static const char* const V[3] = {"CLB", "CRZ", "DES"}; if (k == "NEXT" || k == "PREV") for (int i = 0; i < 3; i++) if (u.page == V[i]) { u.page = V[(i + (k == "NEXT" ? 1 : 2)) % 3]; return; }
        const char* to = k == "VNAV" ? vnavPage(phase_) : k == "NAVRAD" ? "NAVRAD" : k == "ALTN" ? "ALTN" : k == "FMCCOMM" || k == "ATC" ? "COMM" : k == "THRLIM" ? "N1" : nullptr; if (to) { u.err.clear(); go(u, to); return; } if (k == "CLB" || k == "CRZ" || k == "DES" || k == "N1LIMIT") return; FmcPages::press(u, k);
    }
    void line(Unit& u, bool Lk, int l) override {
        const std::string t = trimmed(u.sp); const bool ty = !t.empty() && !u.del; const std::string& p = u.page; if (Lk && l == 6 && pending() && p == "PERF") { FmcPages::line(u, Lk, l); return; }
        if (p == "INDEX") { static const char* const a[6] = {"IDENT", "POSINIT", "PERF", "N1", "TAKEOFF", "APPREF"}; static const char* const b[6] = {"NAVDATA", "ALTN", "COMM", "NAVRAD", nullptr, nullptr}; if (const char* q = Lk ? a[l - 1] : b[l - 1]) go(u, q); return; }
        if (p == "PERF") { if (!Lk && l == 2) perfKey(u, true, 5, t, ty); else if (Lk && (l == 2 || l == 5)) return; else if (!Lk && l == 3) { if (ty || u.del) value(u, "b/fmc/min-fuel-c", -99, -1); } else if (Lk || l == 1 || l == 6) perfKey(u, Lk, l, t, ty); return; }
        if (p == "N1" && Lk && l == 6) { go(u, "INDEX"); return; }
        if (p == "NAVRAD") { if (l <= 2) navTune(u, Lk ? 0 : 1, l == 2, t, ty); else if (Lk && l == 4 && ty) { double f = 0; if (!number(t, f) || f < 108.1 || f > 111.95 || ask(fmt("ILS %.2f", f)).rfind("NOT", 0) == 0) bad(u, "NOT IN DATA BASE"); else used(u); } return; }
        if (p == "COMM") { if (Lk && l == 6) go(u, "INDEX"); else if (!Lk && l == 6 && on("atc/msg-pending")) set("count/atc/ack", g("count/atc/ack") + 1); return; }
        FmcPages::line(u, Lk, l);
    }
    void build(Unit& u, Page& P) override {
        const std::string p = u.page; if (p == "INDEX") index7(P); else if (p == "IDENT") ident7(P); else if (p == "PERF") perf7(P); else if (p == "N1") limit(P); else if (p == "TAKEOFF" && !u.sub) takeoff7(P); else if (p == "NAVRAD") navRad(P); else if (p == "COMM") comm(P); else FmcPages::build(u, P);
    }
    void ident7(Page& P) const {
        title(P, "IDENT"); const Cycle cy = cycle((int)g("sim/date-year", 2026), (int)g("sim/date-month", 1), (int)g("sim/date-day", 1)); static const char* const M[12] = {"JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"}; const int m = (int)clampd(g("sim/date-month", 1), 1, 12), y = (int)g("sim/date-year", 2026) % 100; P.lab(1, "MODEL"); P.L(1, ac.model.substr(0, 13)); P.labR(1, "ENGINES"); P.R(1, ac.engine); P.lab(2, "NAV DATA"); P.L(2, fmt("MJ%s", cy.no)); P.labR(2, "ACTIVE"); P.R(2, cy.dates); P.lab(4, "OP PROGRAM"); P.L(4, "MICROJET FMC"); P.labR(4, "DATE"); P.R(4, fmt("%s%02d/%02d", M[m - 1], (int)g("sim/date-day", 1), y)); P.lab(5, "DRAG/FF"); P.L(5, "+0.0/+0.0"); P.line(11); P.L(6, "<INDEX"); P.R(6, "POS INIT>");
    }
    void index7(Page& P) const { title(P, "INIT/REF INDEX"); static const char* const a[6] = {"<IDENT", "<POS", "<PERF", "<THRUST LIM", "<TAKEOFF", "<APPROACH"}; static const char* const b[4] = {"NAV DATA>", "ALTN>", "FMC COMM>", "NAV RAD>"}; for (int i = 0; i < 6; i++) P.L(i + 1, a[i]); for (int i = 0; i < 4; i++) P.R(i + 1, b[i]); }
    void perf7(Page& P) const {
        title(P, "PERF INIT"); const double z = zfw(), f = g("fuel/total-kg"); P.lab(1, "GR WT"); P.L(1, z > 0 ? t1(z + f) : "###.#"); P.lab(2, "FUEL"); P.L(2, t1(f)); P.put(4, 6, "CALC", 'w', false); P.lab(3, "ZFW"); P.L(3, z > 0 ? t1(z) : "###.#"); P.lab(4, "RESERVES"); P.L(4, g("fms/rsv-kg") > 0 ? t1(g("fms/rsv-kg")) : vAuto_ ? t1(2000 * ac.mtow / 79016) : "###.#");
        P.labR(1, "CRZ ALT"); P.R(1, fmt("FL%03.0f", (crzMod_ > 0 ? crzMod_ : crz()) / 100)); P.labR(2, "COST INDEX"); P.R(2, bus->has("fms/cost-index") && g("fms/cost-index") > 0 ? fmt("%.0f", g("fms/cost-index")) : vAuto_ ? "30" : "####"); P.labR(3, "MIN FUEL TEMP"); P.R(3, fmt("%.0f`C", g("b/fmc/min-fuel-c") < -1 ? g("b/fmc/min-fuel-c") : -37), 'w', g("b/fmc/min-fuel-c") < -1); P.labR(4, "CRZ CG"); P.R(4, fmt("%.1f%%", g("mass/cg-pct-mac")), 'w', false); P.labR(5, "OPT/MAX ALT"); P.R(5, fmt("FL%03.0f/FL%03.0f", std::floor(optAlt() / 100), std::floor(maxAlt() / 100)), 'w', false); P.line(11); last(P, "<INDEX", limName);
    }
    static std::string pc(double n) { return fmt("%.1f%%", n); }
    void limit(Page& P) const {
        title(P, "THRUST LIM"); if (!ground()) { static const char* const N[5] = {"<AUTO", "<GA", "<CON", "<CLB", "<CRZ"}; const Rate R[5] = {rateNow(), Rate::GA, Rate::CON, Rate::CLB, Rate::CRZ}; for (int i = 0; i < 5; i++) { P.L(i + 1, N[i]); P.put(2 * i + 2, 6, fmt("%5.1f", rating(R[i])), rateNow() == R[i] && i ? 'g' : 'w'); if ((i == 0 && rateSel_ < 0) || (i && rateSel_ == (int)R[i])) P.put(2 * i + 2, 12, "<ACT>", 'g', false); } climbs(P); P.lab(1, rateName(rateNow()) + " N1"); P.line(11); P.L(6, "<INDEX"); P.R(6, "VNAV>"); return; }
        const double fx = flex(); const int d = fx > 0 ? derate_ : 0; P.lab(1, "SEL/OAT"); P.L(1, (fx > 0 && !d ? fmt("%2.0f`", fx) : std::string("--")) + fmt("/%+.0f`C", stillTemp())); P.labR(1, (fx > 0 && !d ? "D-" : "") + rateName(Rate::TO) + " N1"); P.R(1, pc(rating(Rate::TO, fx))); static const char* const N[3] = {"<TO", "<TO 1", "<TO 2"}; for (int i = 0; i < 3; i++) { P.L(i + 2, N[i]); if (i) P.lab(i + 2, i == 1 ? "-10 PCT" : "-20 PCT"); if (i == d) P.put(2 * i + 4, 7, "<SEL>", 'g', false); } climbs(P); P.labR(5, "CLB N1"); P.R(5, pc(rating(Rate::CLB)), 'w', false); P.line(11); P.L(6, "<INDEX"); P.R(6, "TAKEOFF>");
    }
    void takeoff7(Page& P) const {
        title(P, "TAKEOFF REF", 1, 2); const double fx = flex(), z = zfw(), cg = g("mass/cg-pct-mac"); const int fl = toFlap(), d = fx > 0 ? derate_ : 0; double tr = 0; for (size_t i = 0; i < ac.trim.size(); i++) if (i + 1 == ac.trim.size() || cg <= ac.trim[i + 1].x) { tr = i + 1 < ac.trim.size() ? ac.trim[i].y + (ac.trim[i + 1].y - ac.trim[i].y) * clampd((cg - ac.trim[i].x) / (ac.trim[i + 1].x - ac.trim[i].x), 0, 1) : ac.trim[i].y; break; }
        P.lab(1, "FLAPS"); P.L(1, flapName(fl) + "`", 'w', toDet_ > 0 || vDone()); P.lab(2, "THRUST"); P.L(2, (fx > 0 && !d ? "D-TO" : rateName(Rate::TO)) + (fx > 0 && !d ? fmt(" %.0f`C", fx) : std::string()) + " " + pc(rating(Rate::TO, fx))); P.lab(3, "CG    TRIM"); P.L(3, fmt("%.0f%%", cg)); P.put(6, 7, fmt("%.2f", tr + trimAdd)); P.lab(4, "RWY"); P.L(4, act_.dep.empty() ? "-----" : act_.dep + (act_.depRwy.empty() ? "" : " RW" + act_.depRwy)); P.labR(4, "TOGW"); P.R(4, z > 0 ? t1(z + g("fuel/total-kg")) : "###.#", 'w', false);
        static const char* const N[3] = {"V1", "VR", "V2"}; static const char* const K[3] = {"fms/v1-man", "fms/vr-man", "fms/v2-man"}; const bool ok = perfDone(); P.put(1, 14, "REF", 'w', false); for (int i = 0; i < 3; i++) { P.labR(i + 1, N[i]); const double q = vTo(i, fl), m = g(K[i]); if (ok && q > 60) P.put(2 * i + 2, 14, fmt("%3.0f", q), 'w', false); P.R(i + 1, m > 0 ? fmt("%.0fKT", m) : vAuto_ ? fmt("%.0fKT", g(i == 0 ? "spd/v1" : i == 1 ? "spd/vr" : "spd/v2")) : ok ? "---KT" : "NO V"); }
        P.put(9, 0, "-----PREFLIGHT----------", 'w', false); if (act_.w.size() < 2) P.L(5, "<ROUTE"); else if (!perfDone()) P.L(5, "<PERF INIT"); else P.L(5, vDone() ? "PREFLIGHT COMPLETE" : "SELECT V SPEEDS", vDone() ? 'g' : 'w'); P.L(6, "<INDEX"); P.R(6, limName);
    }
    void navRad(Page& P) const {
        title(P, "NAV RADIO"); for (int n = 0; n < 2; n++) { const std::string b = n ? "b/nav/r/" : "b/nav/l/", id = bus->str(b + "ident"), t = fmt("%.2f", gs(b + "act")) + (gs(b + "manual") > .5 ? "M" : "A"); if (n) P.labR(1, "VOR R"), P.R(1, (id.empty() ? "" : id + " ") + t), P.labR(2, "CRS"), P.R(2, degs(g("nav/crs-2"))); else P.lab(1, "VOR L"), P.L(1, t + (id.empty() ? "" : " " + id)), P.lab(2, "CRS"), P.L(2, degs(g("nav/crs-1"))); const std::string a = n ? "nav/adf2/" : "nav/adf1/", i = bus->str(a + "ident"), z = i.empty() ? "-----" : fmt("%.0f ", gs(a + "freq")) + i; if (n) P.labR(3, "ADF R"), P.R(3, z, 'w', false); else P.lab(3, "ADF L"), P.L(3, z, 'w', false); }
        P.lab(4, "ILS"); double f = g("nav/ils/freq"); if (f > 1000) f /= 1000; if (on("nav/ils/tuned")) { P.L(4, (f > 100 ? fmt("%.2f", f) : std::string("GLS")) + "/" + degs(g("nav/ils/course-deg")) + " " + s("nav/ils/ident"), 'g'); P.labR(4, "RUNWAY"); P.R(4, s("nav/ils/airport") + " " + s("nav/ils/runway"), 'w', false); } else P.L(4, "PARK"); P.line(11);
    }
    void comm(Page& P) const {
        title(P, "FMC COMM"); P.lab(1, "DATA LINK"); P.L(1, "READY", 'g'); const std::string fn = s("fms/flight-number"); P.labR(1, "FLT NO"); P.R(1, fn.empty() ? "--------" : fn.substr(0, 8)); const bool m = on("atc/msg-pending"); P.lab(2, m ? "ATC UPLINK" : "LAST UPLINK"); std::string t = s("atc/mailbox"), l; int r = 4; for (char c : t + "\n") { if (c != '\n') { l += c; continue; } for (size_t i = 0; i < l.size() && r < 11; i += W) P.put(r++, 0, l.substr(i, W), 'w', false); l.clear(); } if (t.empty()) P.L(2, "NO MESSAGE", 'w', false); P.line(11); P.L(6, "<INDEX"); if (m) P.R(6, "ACCEPT>");
    }
};
} // namespace
FmcLogic* newFmc777(const std::string& dir) { return new Fmc777(dir); }
} // namespace av::boeing
