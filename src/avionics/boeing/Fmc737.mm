// Control display units of the 737NG: the shared pages as they are. 757 and 767: the same pages with thrust limits of their own, and a key DIR/INTC. 727: a unit fitted later, as many of them got; it plans the route, tunes the radios and gives the speeds.
#include "FmcPages.h"
namespace av::boeing {
namespace {
struct Fmc737 final : FmcPages { using FmcPages::FmcPages; };
struct Fmc757 final : FmcPages {
    explicit Fmc757(const std::string& dir) : FmcPages(dir) { digi_ = true; appDet[0] = 4; appDet[1] = 5; appDet[2] = 6; maxMach = .86; trimAdd = 2; derateN1[0] = .0513; derateN1[1] = .0995; limName = "THRUST LIM>"; }
    bool ask_[2] = {false, false};      // DIR/INTC: the lowest line of the LEGS page asks for the waypoint to fly to
    double vr(int det, double k) const override { return det == appDet[0] ? vref(appDet[2], k) * 1.065 : vref(det, k); }      // flaps 20: landing on one engine (estimate: 6.5 % above flaps 30)
    void press(Unit& u, const std::string& k) override {
        bool& a = ask_[side(u)]; if (k == "DIRINTC") { u.err.clear(); go(u, "LEGS"); a = !ground(); return; } if (k == "THRLIM") { u.err.clear(); go(u, "N1"); return; } if (!(k.size() == 2 && isdigit((unsigned char)k[1]))) a = false; FmcPages::press(u, k);
    }
    void line(Unit& u, bool Lk, int l) override {
        bool& a = ask_[side(u)]; if (a && u.page == "LEGS" && Lk && l == 6 && !pending()) { const std::string t = trimmed(u.sp); if (t.empty() || u.del) return; const Plan& S = shown(); int j = -1; for (int k = std::max(0, S.act); k < (int)S.w.size(); k++) if (S.w[(size_t)k].id == t || rwyName(S.w[(size_t)k].id) == t) { j = k; break; } Wp w; if (j >= 0) w = S.w[(size_t)j]; else if (!place(u, t, w)) return; directTo(w, j >= 0 ? j + 1 : std::max(0, S.act)); used(u); a = false; return; }
        FmcPages::line(u, Lk, l);
    }
    void build(Unit& u, Page& P) override { FmcPages::build(u, P); if (ask_[side(u)] && u.page == "LEGS" && !pending()) { P.put(11, 0, " DIRECT TO ", 'w', false); P.put(12, 0, "#####     "); } }
};
struct Fmc727 final : FmcPages {
    explicit Fmc727(const std::string& dir) : FmcPages(dir) { digi_ = true; appDet[0] = 5; appDet[1] = 6; appDet[2] = 7; maxMach = .84; trimAdd = 0; limName = "THRUST LIM>"; }
    double vr(int det, double k) const override { return det == 5 ? vref(6, k) * 1.03 : vref(det, k); }      // flaps 25 (estimate: 3 % above flaps 30)
    void press(Unit& u, const std::string& k) override { if (k == "THRLIM") { u.err.clear(); go(u, "N1"); return; } FmcPages::press(u, k); }
};
}
FmcLogic* newFmc727(const std::string& dir) { return new Fmc727(dir); }
FmcLogic* newFmc737(const std::string& dir) { return new Fmc737(dir); }
FmcLogic* newFmc757(const std::string& dir) { return new Fmc757(dir); }
} // namespace av::boeing
