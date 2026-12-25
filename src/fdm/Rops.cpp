// Runway overrun warning and protection (ROW, ROP) and brake to vacate (BTV) of the A350 and A380.
// Texts, heights and order of the calls: https://skybrary.aero/articles/runway-overrun-prevention-system-rops. BTV ends at 10 kt about 60 m before the exit (pilots' reports).
#include "Systems.h"
namespace fdm {
void Systems::ropsStep(double dt, const SysIn& i, PropertyBus& b) {
    btvDecel = -1; ropMax = false; if (!lay_.rops) return;
    const State& s = i.s; const bool gnd = s.wow, comp = !(i.f.rst[0][R_BRK] && i.f.rst[1][R_BRK]) && b.get("nav/gps-primary") > 0.5, valid = comp && b.get("nav/rwy/valid") > 0.5; const double v = std::max(s.gs, 0.0), len = b.get("nav/rwy/len-m"), x = -b.get("nav/rwy/to-thr-m"), h = b.get("nav/rwy/height-m");   // x: metres behind the threshold
    const double aDry = lay_.ropsDry, aWet = lay_.ropsWet; std::string pfd, voice; int lvl = 0; const bool sel = std::fabs(i.in.autobrakeSel - 1.25) < 0.01, landed = gnd && airT_ > 30; if (!gnd) airT_ += dt; else if (v < 5) airT_ = 0;
    // stopping points: 7 s from 50 ft to the touchdown, 1 s until the brakes work, then the friction of the runway
    double dry = 0, wet = 0; const double ra = s.ra / kFt;
    if (valid && !gnd) { const double g = clamp(std::atan2(-s.vs, std::max(v, 30.0)), 1.5 * kRad, 5 * kRad), x50 = std::max(x + (h - 50 * kFt) / std::tan(g), x), vt = v * 0.97, xt = h > 50 * kFt ? x50 + 7 * vt : x + 7 * vt * clamp(h / (50 * kFt), 0, 1); dry = xt + vt + vt * vt / (2 * aDry); wet = xt + vt + vt * vt / (2 * aWet); tdX_ = xt; }
    else if (valid) { dry = x + v * v / (2 * aDry); wet = x + v * v / (2 * aWet); }
    // in the air, below 500 ft
    const bool row = valid && !gnd && ra < 500 && i.leverConf >= 3 && i.gear.downLocked() && s.vs < 1; if (row) { rowT_ = dry > len || wet > len ? rowT_ + dt : 0; if (rowT_ > 0.5) { const bool cond = lay_.ropsOne; if (cond) { if ((b.get("env/runway-wet") > 0.3 ? wet : dry) > len) pfd = "RWY TOO SHORT", lvl = 2; } else if (dry > len) pfd = "RWY TOO SHORT", lvl = 2; else pfd = "IF WET: RWY TOO SHORT", lvl = 1; if (lvl == 2 && ra < 200) voice = "RUNWAY TOO SHORT"; } } else if (!gnd) rowT_ = 0;
    // on the ground: can the aircraft still stop with full braking and full reverse?
    if (valid && landed && v > 5 && b.get("nav/rwy/to-thr-m") < 0) {
        const double a = aDry + (aWet - aDry) * clamp(b.get("env/runway-wet"), 0, 1) , need = v * v / (2 * a) + v * 0.6, left = len - x; rop_ = need > left - (rop_ ? 40 : 0);
        if (rop_) { double rv = 1; for (int k = 0; k < lay_.ne; k++) if (lay_.rev[k]) rv = std::min(rv, -i.in.tla[k]); const bool full = std::max(i.in.brakeL, i.in.brakeR) > 0.9; pfd = rv < 0.95 ? "MAX BRAKING|MAX REVERSE" : "MAX BRAKING"; lvl = 2; ropMax = true; if (!full && !(i.gear.autobrakeActive > 0)) voice = "BRAKE MAX BRAKING"; else if (rv < 0.95) voice = "SET MAX REVERSE"; else if (v < 70 * kKt) voice = "KEEP MAX REVERSE"; }
    } else rop_ = false;
    if (ropSay_ > 0) ropSay_ -= dt; if (!voice.empty() && ropSay_ <= 0) { say(voice, true); ropSay_ = voice == "RUNWAY TOO SHORT" ? 2.2 : 2.0; }
    b.setStr("rops/pfd", pfd); b.set("rops/level", lvl); b.set("rops/dry-m", valid && (ra < 2500 || gnd) ? dry : 0); b.set("rops/wet-m", valid && (ra < 2500 || gnd) ? wet : 0);
    // brake to vacate
    const double ex = b.get("nav/rwy/exit-m"), stop = ex - 60, vE = 10 * kKt; const bool armed = sel && valid && ex > 0 && b.get("controls/autobrake-arm") > 0.5; const bool noseDn = i.gear.leg[0].wow; int st = armed ? 1 : 0;
    if (armed && landed && i.surf.gndSpoilers) {
        const double d = stop - x; const double need = d > 1 ? (v * v - vE * vE) / (2 * d) : 9; if (!btvOn_ && noseDn && need > 0.9 * lay_.btvRef) btvOn_ = true;      // rolls freely first, then one steady application of the brakes
        st = 2; if (v < vE + 0.3) { b.set("controls/autobrake-arm", 0); btvOn_ = false; st = 0; } else if (d < -20) { btvDecel = lay_.btvRef; if (!btvMiss_) { btvMiss_ = true; b.setStr("rops/btv-msg", "BTV EXIT MISSED"); } } else btvDecel = btvOn_ ? clamp(need, 0, 3.2) : 0;
    } else { btvOn_ = false; if (!gnd) { btvMiss_ = false; if (!b.str("rops/btv-msg").empty()) b.setStr("rops/btv-msg", ""); } }
    if (sel && !armed && btvDecel < 0) btvDecel = landed ? lay_.btvRef : -1;                                      // no data for this runway: an ordinary steady deceleration
    b.set("rops/btv", st); if (st == 1 && ex > 0) { const double vt = v * 0.97, xr = std::max(tdX_, 300.0), t1 = std::max(0.0, stop - xr - (vt * vt - vE * vE) / (2 * lay_.btvRef)) / vt + (vt - vE) / lay_.btvRef + 7; b.set("rops/rot-s", t1 + 12); }
}
}  // namespace fdm
