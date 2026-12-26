// Airbus autoflight: FD, AP1/2, A/THR with FMA. Vertical guidance produces a flight-path-angle demand, lateral guidance a bank demand; the control law flies them.
#include <cstdio>
#include "Autoflight.h"
#include "Geo.h"
#include "Holding.h"
namespace fdm {
class AirbusAutoflight final : public Autoflight {
public:
    explicit AirbusAutoflight(const json& c) {
        const json j = c.value("autoflight_data", json::object()); auto g = [&](const char* k, double d) { return j.value(k, d); };
        accAlt_ = g("acceleration_alt_ft", 1500); redAlt_ = g("thrust_reduction_alt_ft", 1500); climbCas_ = g("climb_cas_kt", 310) * kKt; desCas_ = g("descent_cas_kt", 300) * kKt; crzMach_ = g("cruise_mach", 0.85); clbMach_ = g("climb_mach", crzMach_); desMach_ = g("descent_mach", crzMach_); limCas_ = g("speed_limit_kt", 250) * kKt; limAlt_ = g("speed_limit_alt_ft", 10000);
        bank_ = g("bank_limit_deg", 25) * kRad; flareH_ = g("flare_height_ft", 50) * kFt; tdVs_ = g("touchdown_vs_mps", 0.85); maxLandGs_ = g("autoland_max_gs_deg", 3.5); mmo_ = c["limits"]["mmo"]; vmo_ = (double)c["limits"]["vmo_kt"] * kKt; appIdle_ = 3;
    }
    std::unique_ptr<Autoflight> clone() const override { return std::make_unique<AirbusAutoflight>(*this); }
    void reset(const State&, PropertyBus&, bool onGround) override;
    void step(double dt, const AfIn&, PropertyBus&, Guidance&, AfOut&) override;

private:
    enum V { VNone, SRS, GA, CLB, OPCLB, DES, OPDES, VS, ALTs, ALT, GSs, GS, LAND, FLARE, ROLL };
    enum L { LNone, RWY, HDG, NAV, LOCs, LOC, GATRK };
    enum T { TOff, TMan, TSpeed, TClb, TIdle, TFloor, TLk, TThrLk };
    void buttons(const AfIn&, PropertyBus&);
    void ils(double dt, const AfIn&, PropertyBus&);
    void navLeg(const AfIn&, PropertyBus&);
    void vertical(double dt, const AfIn&, PropertyBus&, Guidance&);
    void lateral(double dt, const AfIn&, PropertyBus&, Guidance&);
    void speeds(double dt, const AfIn&, PropertyBus&, AfOut&);
    void thrust(double dt, const AfIn&, PropertyBus&, AfOut&);
    void fma(const AfIn&, PropertyBus&);
    void disconnect(PropertyBus&, bool byPilot);
    void hush(PropertyBus& b) { if (offW_ > 1 || (offW_ && offT_ < 1.5)) b.set("ap/disc-cut", b.get("ap/disc-cut") + 1); offW_ = 0; }      // second press, MASTER WARN or autopilot on again: the tone stops at once
    void offWarnings(double dt, const AfIn&, PropertyBus&, bool on);
    double typed(PropertyBus& b, const char* n, double d) const { const double a = b.get(n); return a > 0 ? std::max(400.0, a - field_ / kFt) : d; }   // thrust reduction and acceleration altitudes from the PERF page, as heights above the airport
    bool land() const { return v_ == LAND || v_ == FLARE || v_ == ROLL; }
    bool glide() const { return v_ == GSs || v_ == GS || land(); }
    static double altProfile(double e) { const double a = 0.42, k = 0.115, l = a / (k * k); double m = std::fabs(e); return sgn(e) * (m > l ? std::sqrt(2 * a * (m - l / 2)) : k * m); }
    double accAlt_, redAlt_, climbCas_, desCas_, crzMach_, clbMach_, desMach_, limCas_, limAlt_, bank_, flareH_, tdVs_, maxLandGs_, mmo_, vmo_; int appIdle_;
    double discT_ = 0;
    int offW_ = 0, atW_ = 0; double offT_ = 0, offSeq_ = 0, atT_ = 0, upT_ = 0; bool athrP_ = false, bank45_ = false;      // autopilot off, autothrust off: 1 = by the pilot, 2 = by itself
    double spdPre_ = 0, hdgPre_ = 0, vsPre_ = 0, spdSeen_ = -1, hdgSeen_ = -1, vsSeen_ = -1e9, fpaSeen_ = -1e9;      // selector knobs turned while the aircraft follows managed targets: seconds left in which a pull takes the new value
    V v_ = VNone; L l_ = LNone; T t_ = TOff; bool conDes_ = false, decel_ = false; bool gaPh_ = false, vProt_ = false, guided_ = true; double vpT_ = 0, vpOff_ = 9; int capP_ = 0; bool ap_[2] = {false, false}, fd_ = true, athr_ = false, armAlt_ = true, armLoc_ = false, armGs_ = false, armNav_ = false, spdMan_ = true, app_ = false, togaPrev_ = false, altMan_ = false, machSel_ = false, machMan_ = false, trk_ = false, trkP_ = false, floor_ = false, flHold_ = false, gaTrk_ = false, wasGnd_ = true, eoLatched_ = false;
    double leT_ = 0, tgt_ = 0, tgtF_ = 0, vsSel_ = 0, trkHold_ = 0, phiCmd_ = 0, gamCmd_ = 0, field_ = 0, modeT_ = 0, locT_ = 0, y_ = 0, yb_ = 0, ey_ = 0, vy_ = 0, he_ = 0, heb_ = 0, vhe_ = 0, fLp_ = 0, casLp_ = 0, n1Cmd_[kEng] = {0.25, 0.25, 0.25, 0.25}, lkN1_[kEng] = {0.5, 0.5, 0.5, 0.5}, crs_ = 0, bpF_ = 0, brF_ = 0, tlaPrev_[kEng] = {0, 0, 0, 0}, altRef_ = 0, nzF_ = 1, slopeF_ = 0, raP_ = 0, gsInt_ = 0, roInt_ = 0, flInt_ = 0, eoSpeed_ = 0, clkT_ = 0, msgT_ = 0, v2Hold_ = 0, xtk_ = 0, legCrs_ = 0, legDist_ = 0; bool locOk_ = false, gsOk_ = false, gsInit_ = false, ilsInit_ = false, navOk_ = false; int leg_ = -1, legSeen_ = -1; double seq_ = 0; double fromLat_ = 0, fromLon_ = 0; double dLoc_ = 0, dGs_ = 0, conAlt_ = 0, conDist_ = 0; HoldPath hold_; double hLat_ = 0, hLon_ = 0, conSpd_ = 0; bool holdSlow_ = false;   /* conSpd_: speed limit of the flight plan that counts now (m/s, 0 = none); holdSlow_: slow down for a hold, or in it */ std::string msg_;
};
void AirbusAutoflight::reset(const State& s, PropertyBus& b, bool gnd) {
    *this = AirbusAutoflight(*this); v_ = VNone; l_ = LNone; ap_[0] = ap_[1] = false; fd_ = true; armLoc_ = armGs_ = armNav_ = false; armAlt_ = true; spdMan_ = true; app_ = floor_ = eoLatched_ = false; modeT_ = 0; phiCmd_ = 0; gamCmd_ = s.gamma; field_ = s.groundElev; ilsInit_ = gsInit_ = false; leg_ = legSeen_ = -1; casLp_ = s.cas; fLp_ = 0; y_ = yb_ = heb_ = he_ = 0; msg_.clear(); wasGnd_ = gnd; togaPrev_ = false; msgT_ = 0; tgt_ = s.cas; altMan_ = false; v2Hold_ = 0; bpF_ = brF_ = gsInt_ = flInt_ = 0; locOk_ = gsOk_ = navOk_ = false; hold_ = HoldPath{}; conSpd_ = 0; holdSlow_ = false; for (auto n : {"nav/hold/state", "nav/hold/exit", "nav/hold/idx", "nav/hold/laps", "nav/hold/time-s", "ap/speed-limit-kt"}) b.set(n, 0);
    for (auto n : {"ap1", "ap2", "fd", "athr", "loc", "appr", "exped", "spd-push", "spd-pull", "hdg-push", "hdg-pull", "alt-push", "alt-pull", "vs-push", "vs-pull", "disconnect", "athr-disconnect", "toga"}) b.set(std::string("ap/cmd/") + n, 0); b.set("ap/cmd/ap-lost", 0); b.set("ap/off-ack", 0); b.set("ap/off-warn", 0); b.set("ap/athr-off-warn", 0); offW_ = atW_ = 0; upT_ = 0; athrP_ = bank45_ = false; b.set("ap/athr-inhibit", 0); discT_ = 0; spdPre_ = hdgPre_ = vsPre_ = 0; spdSeen_ = hdgSeen_ = -1; vsSeen_ = fpaSeen_ = -1e9;
    double kt = s.cas / kKt, hdg = wrap360(s.psi * kDeg - s.magvar); b.set("ap/target-hdg-deg", std::round(hdg)); b.set("ap/target-vs-fpm", 0);
    if (gnd) { athr_ = false; t_ = TOff; b.set("ap/target-alt-ft", std::ceil((s.groundElev / kFt + 5000) / 1000) * 1000); b.set("ap/target-spd-kt", 250); b.set("ap/target-mach", crzMach_); }
    else { double ind = pressureAlt(s.press, s.p0) / kFt; v_ = ALT; altRef_ = std::round(ind / 100) * 100; l_ = HDG; athr_ = true; t_ = TSpeed; app_ = b.get("controls/flaps") > 0.5; spdMan_ = app_; machSel_ = ind > 28000; b.set("ap/target-alt-ft", altRef_); b.set("ap/target-spd-kt", std::round(kt)); b.set("ap/target-mach", std::round(s.mach * 100) / 100); }
    b.set("ap/exped", 0);
}
void AirbusAutoflight::disconnect(PropertyBus& b, bool byPilot) { if ((ap_[0] || ap_[1]) && upT_ > 1) { offW_ = byPilot ? 1 : 2; offT_ = offSeq_ = 0; b.set("ap/disc-seq", b.get("ap/disc-seq") + 1); } ap_[0] = ap_[1] = false; }
// What the crew hears and sees after a disconnection. With the button on the stick: one cavalry charge (three bursts, 1 s; a second press silences it), MASTER WARN for 3 s, AP OFF for 9 s. Any other way (the button on the
// FCU, a firm hand on the stick, more than 45 degrees of bank, a failure): the cavalry charge goes on and MASTER WARN flashes until the button on the stick or MASTER WARN is pressed.
void AirbusAutoflight::offWarnings(double dt, const AfIn& i, PropertyBus& b, bool on) {
    const State& s = i.s; upT_ += dt; const bool ack = b.get("ap/off-ack") > 0.5; if (ack) b.set("ap/off-ack", 0);
    if (offW_) { offT_ += dt; if (on || ack || (offW_ == 1 && offT_ > 9)) hush(b); else if (offW_ == 2 && (offSeq_ += dt) >= 1.2) { offSeq_ -= 1.2; b.set("ap/disc-seq", b.get("ap/disc-seq") + 1); } }
    if (athrP_ && !athr_ && upT_ > 1 && !s.wow && s.ra > 50 * kFt) { const double inh = b.get("ap/athr-inhibit"); atW_ = (inh > 0.5 && inh < 1.5) || b.get("sys/eng/n1-mode") > 0.5 || (b.get("sys/afs/off-1") > 0.5 && b.get("sys/afs/off-2") > 0.5) ? 2 : 1; atT_ = 0; } athrP_ = athr_;   // levers to idle for the landing: nothing is said
    if (atW_) { atT_ += dt; if (ack) atT_ = std::max(atT_, 3.0); if (athr_ || (atW_ == 1 && atT_ > 9) || (s.wow && s.gs < 20)) atW_ = 0; }
    b.set("ap/off-warn", offW_); b.set("ap/off-time", offT_); b.set("ap/athr-off-warn", atW_); b.set("ap/athr-off-time", atT_);
}
void AirbusAutoflight::buttons(const AfIn& i, PropertyBus& b) {
    auto hit = [&](const char* n) { std::string k = std::string("ap/cmd/") + n; if (b.get(k) > 0.5) { b.set(k, 0); return true; } return false; }; const State& s = i.s; double alt = i.altIndFt, tgtAlt = b.get("ap/target-alt-ft"); bool gnd = s.wow, both = armGs_ || glide();
    // the window of a selector shows what is dialled for 10 s (speed) or 45 s (heading, vertical speed) although the target is managed; a pull in that time takes it, later the present value counts
    if (const double t = b.get("ap/target-spd-kt"); spdSeen_ >= 0 && spdMan_ && t != spdSeen_) spdPre_ = 10; if (const double t = b.get("ap/target-hdg-deg"); hdgSeen_ >= 0 && t != hdgSeen_ && (l_ == NAV || l_ == LOC || l_ == LOCs || armNav_)) hdgPre_ = 45;
    if (vsSeen_ > -1e8 && v_ != VS && (b.get("ap/target-vs-fpm") != vsSeen_ || b.get("ap/target-fpa-deg") != fpaSeen_)) vsPre_ = 45;
    trk_ = b.get("ap/trk-fpa") > 0.5; auto hdgNow = [&] { return std::round(wrap360((trk_ && s.gs > 20 ? s.track : s.psi) * kDeg - s.magvar)); };
    if (trk_ != trkP_) { trkP_ = trk_; if (l_ == HDG || !gnd) b.set("ap/target-hdg-deg", hdgNow()); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); b.set("ap/target-vs-fpm", std::round(s.vs / kFt * 60 / 100) * 100); }   // HDG-V/S <-> TRK-FPA: the present path is kept
    if (hit("spd-mach") && !spdMan_ && alt >= 20000) { machSel_ = !machSel_; machMan_ = true; if (machSel_) b.set("ap/target-mach", std::round(machFromCas(b.get("ap/target-spd-kt") * kKt, s.press) * 100) / 100); else b.set("ap/target-spd-kt", std::round(casFromMach(std::max(b.get("ap/target-mach"), 0.3), s.press) / kKt)); }
    if (spdMan_ || alt < 20000) machMan_ = false;
    bool canAp = !gnd && s.airTime > 5 && (s.ra > 30 || v_ == SRS) && std::fabs(s.phi) < 45 * kRad && i.law.law != "DIRECT" && !i.law.alphaProt;
    for (int k = 0; k < 2; k++) if (hit(k ? "ap2" : "ap1")) {
        if (ap_[k]) { if (ap_[k ^ 1]) ap_[k] = false; else disconnect(b, false); }
        else if (canAp && b.get(k ? "sys/afs/off-2" : "sys/afs/off-1") < 0.5) { if (!both) ap_[k ^ 1] = false; ap_[k] = true; if (v_ == VNone) { v_ = VS; vsSel_ = std::round(s.vs / kFt * 60 / 100) * 100; { b.set("ap/target-vs-fpm", vsSel_); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); } } if (l_ == LNone || l_ == RWY) { l_ = HDG; b.set("ap/target-hdg-deg", hdgNow()); } }
    }
    if (b.get("sys/afs/off-1") > 0.5 && b.get("sys/afs/off-2") > 0.5) { fd_ = false; if (athr_) { athr_ = false; t_ = TOff; floor_ = false; } }     // both guidance computers without supply
    if (hit("fd")) fd_ = !fd_; if (hit("disconnect")) { if (ap_[0] || ap_[1]) disconnect(b, true); else hush(b); } if (hit("ap-lost")) disconnect(b, false);
    bool levDown = i.in.tlaMax() <= 0.02; if (b.get("ap/athr-inhibit") > 1.5 && b.get("ap/cmd/athr") > 0.5) b.set("ap/athr-inhibit", 0);      // 2 = flown by hand until the pilot asks for it
    if (hit("athr")) { if (athr_) { athr_ = false; if (t_ == TFloor || t_ == TLk) { flHold_ = t_ == TFloor; t_ = TOff; floor_ = false; } else if (std::fabs(i.in.tla[0] - 0.70) < 0.02 && t_ != TMan) { t_ = TThrLk; for (int k = 0; k < kEng; k++) lkN1_[k] = n1Cmd_[k]; } else t_ = TOff; } else if (!levDown || !gnd) { athr_ = true; t_ = TSpeed; } }
    if (hit("athr-disconnect")) { if (t_ == TFloor) flHold_ = true; athr_ = false; floor_ = false; t_ = TOff; }
    auto sel = [&](V m) { v_ = m; modeT_ = 0; armGs_ = armGs_ && m != GS; };
    if (hit("spd-push")) spdMan_ = true;
    if (hit("spd-pull")) { const bool pre = spdMan_ && spdPre_ > 0; spdMan_ = false; spdPre_ = 0; if (!pre) b.set("ap/target-spd-kt", std::round(s.cas / kKt)); b.set("ap/target-mach", std::round((pre ? machFromCas(b.get("ap/target-spd-kt") * kKt, s.press) : s.mach) * 1000) / 1000); machSel_ = alt > 28000; }
    if (hit("hdg-pull") && !land()) { l_ = HDG; armNav_ = armLoc_ = false; if (glide()) { v_ = VS; vsSel_ = std::round(s.vs / kFt * 6) * 10; { b.set("ap/target-vs-fpm", vsSel_); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); } } armGs_ = false; if (b.get("ap/hdg-preset") < 0.5 && b.get("ap/target-hdg-deg") <= 0) b.set("ap/target-hdg-deg", hdgNow()); }
    if (hit("hdg-push") && !land()) { if (b.get("nav/route/count") > 0) { armNav_ = true; } }
    if (!land() && !gnd) {
        if (hit("alt-pull")) { altMan_ = false; sel(tgtAlt > alt ? OPCLB : OPDES); } if (hit("alt-push")) { altMan_ = true; sel(tgtAlt > alt ? CLB : DES); }
        if (hit("vs-pull")) { if (std::fabs(b.get(trk_ ? "ap/target-fpa-deg" : "ap/target-vs-fpm")) < (trk_ ? 0.05 : 1)) { b.set("ap/target-vs-fpm", std::round(s.vs / kFt * 60 / 100) * 100); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); } sel(VS); } if (hit("vs-push")) { b.set("ap/target-vs-fpm", 0); b.set("ap/target-fpa-deg", 0); sel(VS); }
        if (hit("exped")) b.set("ap/exped", b.get("ap/exped") < 0.5);
    } else for (auto n : {"alt-pull", "alt-push", "vs-pull", "vs-push", "exped"}) hit(n);
    if (hit("loc")) { if (l_ == LOC || l_ == LOCs) { if (!land()) { l_ = HDG; b.set("ap/target-hdg-deg", hdgNow()); if (glide()) { sel(VS); { b.set("ap/target-vs-fpm", std::round(s.vs / kFt * 6) * 10); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); } } } } else { armLoc_ = !armLoc_; armGs_ = false; } }
    if (hit("appr")) { if (armGs_ || v_ == GSs || v_ == GS) { armGs_ = armLoc_ = false; if (glide()) { sel(VS); { b.set("ap/target-vs-fpm", std::round(s.vs / kFt * 6) * 10); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); } } if (l_ == LOC || l_ == LOCs) { l_ = HDG; b.set("ap/target-hdg-deg", hdgNow()); } } else if (!land() && b.get("nav/ils/tuned") > 0.5) { armGs_ = true; if (l_ != LOC && l_ != LOCs) armLoc_ = true; app_ = true; } }
    // no flight director and no autopilot: no guidance modes, the autothrust holds the speed. The first one back on starts with what is flown now, in V/S and HDG
    if (const bool gd = fd_ || ap_[0] || ap_[1]; !gnd && s.airTime > 5) {
        if (!gd && guided_) { if (v_ != VNone && v_ != FLARE && v_ != ROLL) { v_ = VNone; l_ = LNone; armGs_ = armLoc_ = armNav_ = false; modeT_ = 0; } }
        else if (gd && !guided_ && v_ == VNone) { v_ = VS; modeT_ = 0; l_ = HDG; vsSel_ = std::round(s.vs / kFt * 60 / 100) * 100; b.set("ap/target-vs-fpm", vsSel_); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); b.set("ap/target-hdg-deg", hdgNow()); }
        guided_ = gd;
        // flown by hand without following the bars: too slow with the thrust at idle, or too fast with climb thrust: the bars go and the autothrust takes the speed
        if (fd_ && !ap_[0] && !ap_[1] && athr_ && ((t_ == TIdle && (v_ == OPDES || v_ == DES) && s.cas < i.spd.vls - 2 * kKt) || (t_ == TClb && (v_ == OPCLB || v_ == CLB) && s.cas > i.spd.vmax + 4 * kKt))) { fd_ = false; guided_ = false; v_ = VNone; l_ = LNone; armGs_ = armLoc_ = armNav_ = false; modeT_ = 0; b.set("ap/triple-click-seq", b.get("ap/triple-click-seq") + 1); }
    } else guided_ = gd || gnd;
    // take-off / go-around by lever or button
    bool togaBtn = hit("toga"), toga = i.in.tlaMax() >= 0.98; bool toPwr = i.in.tlaMin() >= 0.84;
    if (gnd && s.gs < 45 && (toPwr || togaBtn) && v_ != SRS && s.wowTime > 2) { v_ = SRS; gaTrk_ = false; modeT_ = 0; l_ = b.get("nav/ils/loc-valid") > 0.5 && std::fabs(b.get("nav/ils/loc-dev")) < 0.5 ? RWY : LNone; trkHold_ = s.psi; athr_ = true; t_ = TMan; spdMan_ = true; app_ = false; armAlt_ = true; armGs_ = armLoc_ = false; armNav_ = b.get("nav/route/count") > 0 && b.get("ap/hdg-preset") < 0.5; v2Hold_ = i.spd.v2; }
    if (!gnd && ((toga && !togaPrev_) || togaBtn) && i.leverConf >= 1 && v_ != SRS && s.airTime > 10) { v_ = GA; fd_ = guided_ = true; modeT_ = 0; l_ = GATRK; gaTrk_ = true; trkHold_ = s.track; armLoc_ = armGs_ = false; app_ = false; spdMan_ = true; athr_ = true; if (t_ != TFloor && t_ != TLk) t_ = TMan; ap_[1] = ap_[0] && ap_[1] ? false : ap_[1]; eoSpeed_ = std::max(i.spd.vapp, std::min(s.cas, i.spd.vls + 25 * kKt)); }
    togaPrev_ = toga;
}
// deviations -> metres, with course-bias-free rate estimates (works whether nav/ils/course-deg is magnetic or slightly off)
void AirbusAutoflight::ils(double dt, const AfIn& i, PropertyBus& b) {
    const State& s = i.s; bool tuned = b.get("nav/ils/tuned") > 0.5; locOk_ = tuned && b.get("nav/ils/loc-valid") > 0.5; gsOk_ = tuned && b.get("nav/ils/gs-valid") > 0.5; double fsL = b.get("nav/ils/loc-fs-deg"), fsG = b.get("nav/ils/gs-fs-deg"), ga = b.get("nav/ils/gs-angle-deg"); if (fsL <= 0) fsL = 2.5; if (fsG <= 0) fsG = 0.7; if (ga <= 0) ga = 3;
    double tr = b.get("nav/ils/course-true-deg"); crs_ = (b.has("nav/ils/course-true-deg") && tr != 0 ? tr : b.get("nav/ils/course-deg") + s.magvar) * kRad; double d = std::max(0.0, b.get("nav/ils/dist-nm") * kNm); double toLoc = b.get("nav/ils/loc-antenna-m"); if (toLoc <= 0) toLoc = 3800; dLoc_ = d + toLoc;
    if (v_ == ROLL) dLoc_ = std::max(500.0, toLoc - d);
    if (!locOk_) { ilsInit_ = false; ey_ = vy_ = 0; } else {
        double dev = b.get("nav/ils/loc-dev"), m = -std::tan(dev * fsL * kRad) * dLoc_, vt = s.gs * std::sin(wrap180((s.track - crs_) * kDeg) * kRad); bool satd = std::fabs(dev) > 0.98;
        if (!ilsInit_ || satd) { y_ = m; if (!ilsInit_) yb_ = 0; ilsInit_ = true; if (satd) vy_ = vt + yb_; } if (!satd) { double e = m - y_; yb_ = clamp(yb_ + 0.05 * e * dt, -12, 12); y_ += (vt + yb_ + 0.6 * e) * dt; vy_ = vt + yb_; } ey_ = -y_;
    }
    if (gsOk_) {
        double dev = b.get("nav/ils/gs-dev"), near = std::max(s.ra + 2, 3.0) / std::sin(ga * kRad), far = d + 300; dGs_ = lerp(near, far, smooth(d, 2500, 6000)); double m = std::tan(dev * fsG * kRad) * dGs_, vr = -s.vs - s.gs * std::tan(ga * kRad); if (!gsInit_ || std::fabs(dev) > 0.98) { gsInit_ = true; he_ = m; vhe_ = vr; heb_ = 0; } else { double e = m - he_; heb_ = clamp(heb_ + 0.05 * e * dt, -2, 2); he_ += (vr + heb_ + 0.7 * e) * dt; vhe_ = vr + heb_; }
    } else { he_ = vhe_ = heb_ = 0; gsInit_ = false; }
}
void AirbusAutoflight::navLeg(const AfIn& i, PropertyBus& b) {
    const State& s = i.s; int n = (int)b.get("nav/route/count"), a = (int)b.get("nav/route/active"); navOk_ = false; if (b.get("fms/off-1") > 0.5 && b.get("fms/off-2") > 0.5) n = 0; conAlt_ = 0; if (v_ == DES || v_ == OPDES) conDes_ = true; else if (v_ == CLB || v_ == OPCLB || v_ == SRS || v_ == GA) conDes_ = false;   /* climb constraints on the way up, arrival constraints on the way down */ if (n <= 0 || a >= n) return; a = std::max(a, 0);
    auto wp = [&](int k, const char* f) { return b.get("nav/route/" + std::to_string(k) + "/" + f); };
    if (const double q = b.get("nav/route/seq"); q != seq_) { seq_ = q; legSeen_ = -1; }   // a new plan can have another first leg under the same number
    if (a != legSeen_) { legSeen_ = leg_ = a; fromLat_ = a > 0 ? wp(a - 1, "lat") : s.lat; fromLon_ = a > 0 ? wp(a - 1, "lon") : s.lon; }
    double la = wp(leg_, "lat"), lo = wp(leg_, "lon"), pn, pe, fn, fe; geo::offset(la, lo, s.lat, s.lon, pn, pe); geo::offset(la, lo, fromLat_, fromLon_, fn, fe); double len = std::hypot(fn, fe), c = len > 200 ? std::atan2(-fe, -fn) : std::atan2(-pe, -pn); legDist_ = -(pn * std::cos(c) + pe * std::sin(c)); xtk_ = -pn * std::sin(c) + pe * std::cos(c); legCrs_ = c; navOk_ = true;
    // holding pattern at the fix this leg goes to
    const bool nav = l_ == NAV; const int hd = (int)wp(leg_, "hold"); if (hold_.ph != HoldPath::Off && (!nav || !hd || std::fabs(la - hLat_) > 1e-6 || std::fabs(lo - hLon_) > 1e-6)) { hold_.ph = HoldPath::Off; b.set("nav/hold/exit", 0); }
    if (hd) {
        const double hc = wp(leg_, "hold-crs") * kRad, al = i.altIndFt, mn = wp(leg_, "hold-min") > 0 ? wp(leg_, "hold-min") : al > 14000 ? 1.5 : 1, a = pn * std::cos(hc) + pe * std::sin(hc), y = pe * std::cos(hc) - pn * std::sin(hc); const V3 w = s.windNed; const double ws = std::hypot(w.x, w.y), hw = -(w.x * std::cos(hc) + w.y * std::sin(hc));
        auto fit = [&](double tas) { hold_.dir = hd > 0 ? 1 : -1; hold_.c = hc; hold_.size(tas, ws, hw, bank_, mn); };
        if (hold_.ph == HoldPath::Off) { if (nav && !s.wow && legDist_ < 2.3 * s.gs && std::hypot(pn, pe) < 5500) { hLat_ = la; hLon_ = lo; fit(s.tas); hold_.start(s.track, y); b.set("nav/hold/exit", 0); } else fit(s.tas / std::max(s.cas, 60.0) * std::max(i.spd.gd, i.spd.vls)); }
        if (hold_.ph != HoldPath::Off) {
            const int laps = hold_.laps; hold_.exit = b.get("nav/hold/exit") > 0.5; const bool done = hold_.step(a, y, s.track, s.gs); if (hold_.laps != laps) fit(s.tas);      // a new racetrack for the speed and the wind of now
            legCrs_ = hold_.crs; xtk_ = hold_.xt; legDist_ = hold_.left; if (done) { hold_.ph = HoldPath::Off; fromLat_ = la - 12 / 60. * std::cos(hc); fromLon_ = lo - 12 / 60. * std::sin(hc) / std::cos(la * kRad); b.set("nav/route/" + std::to_string(leg_) + "/hold", 0); b.set("nav/hold/exit", 0); }
        }
    }
    const bool flying = hold_.ph != HoldPath::Off, fix = hd && b.get("nav/route/" + std::to_string(leg_) + "/hold") != 0; int hk = -1; for (int k = leg_; k < n && hk < 0; k++) if (wp(k, "hold") != 0) hk = k;
    b.set("nav/hold/state", flying ? (double)hold_.ph : 0); b.set("nav/hold/entry", hold_.entry); b.set("nav/hold/laps", hold_.laps); b.set("nav/hold/idx", hk + 1); b.set("nav/hold/xtk-nm", hold_.xt / kNm); b.set("nav/hold/time-s", flying ? hold_.left / std::max(60.0, s.gs) : 0);
    if (hk >= 0) { if (hk != leg_) { HoldPath q; const V3 w = s.windNed; const double hc = wp(hk, "hold-crs") * kRad, al = wp(hk, "alt-ft") > 0 ? wp(hk, "alt-ft") : i.altIndFt; q.size(std::max(i.spd.gd, i.spd.vls) * (1 + al * 1.6e-5), std::hypot(w.x, w.y), -(w.x * std::cos(hc) + w.y * std::sin(hc)), bank_, wp(hk, "hold-min") > 0 ? wp(hk, "hold-min") : al > 14000 ? 1.5 : 1); b.set("nav/hold/r-nm", q.R / kNm); b.set("nav/hold/l-nm", q.L / kNm); } else { b.set("nav/hold/r-nm", hold_.R / kNm); b.set("nav/hold/l-nm", hold_.L / kNm); } }
    // speed: the limits of the flight plan, and green dot for a hold. On the way up a limit counts until its point is passed, on the way down from its point on
    conSpd_ = 0; auto cap = [&](double kt) { if (kt > 0 && (conSpd_ <= 0 || kt * kKt < conSpd_)) conSpd_ = kt * kKt; }; auto slow = [&](double from, double to) { return std::max(0.0, (from - to) / kKt) / 10 * (conDes_ && !(v_ == ALT || v_ == ALTs) ? 2.0 : 1.3) * kNm + 1500; };
    { double dd = std::max(legDist_, 0.0); holdSlow_ = flying || (fix && nav && dd < slow(s.cas, i.spd.gd)); for (int k = leg_; k < n && k < leg_ + 15; k++) { if (k > leg_) { double x, y; geo::offset(wp(k - 1, "lat"), wp(k - 1, "lon"), wp(k, "lat"), wp(k, "lon"), x, y); dd += std::hypot(x, y); } const double sp = wp(k, "spd-kt"); if (sp <= 0) continue; if (wp(k, "phase") < 0.5 ? !conDes_ : dd < slow(s.cas, sp * kKt) && !flying) cap(sp); }
      if (conDes_ || app_) for (int k = leg_ - 1; k >= 0 && wp(k, "phase") > 0.5; k--) if (const double sp = wp(k, "spd-kt"); sp > 0) { cap(sp); break; } }
    b.set("ap/speed-limit-kt", conSpd_ / kKt); if (flying) { conAlt_ = 0; double al = wp(leg_, "alt-ft"); if (conDes_ && al > 0) { conAlt_ = al; conDist_ = legDist_; } return; }
    double lead = 600; if (leg_ + 1 < n) { double nn, ne; geo::offset(la, lo, wp(leg_ + 1, "lat"), wp(leg_ + 1, "lon"), nn, ne); double dc = std::fabs(wrap180((std::atan2(ne, nn) - c) * kDeg)) * kRad, R = s.gs * s.gs / (kG * std::tan(bank_ * 0.9)); lead = clamp(R * std::tan(std::min(dc, 2.2) / 2) + s.gs * 4, 300, 15000); } if (fix && nav) lead = -1e9;      // a hold is entered over its fix, not cut short
    if (legDist_ < lead && leg_ + 1 < n) { fromLat_ = la; fromLon_ = lo; leg_++; legSeen_ = leg_; b.set("nav/route/active", leg_); }
    double acc = std::max(legDist_, 0.0); for (int k = leg_; k < n && k < leg_ + 12; k++) { if (k > leg_) { double x, y; geo::offset(wp(k - 1, "lat"), wp(k - 1, "lon"), wp(k, "lat"), wp(k, "lon"), x, y); acc += std::hypot(x, y); } double al = wp(k, "alt-ft"); if (al > 0 && (conDes_ ? wp(k, "phase") > 1.5 : wp(k, "phase") < 0.5)) { conAlt_ = al; conDist_ = acc; break; } }
}
void AirbusAutoflight::speeds(double dt, const AfIn& i, PropertyBus& b, AfOut& o) {
    const State& s = i.s; const Speeds& v = i.spd; double alt = i.altIndFt, p = s.press; bool eo = i.eo();
    if (s.wow || i.leverConf < 1) gaPh_ = false; else if (v_ == GA) gaPh_ = true;     // go-around phase until the flaps are in: no slipping back to the approach speeds
    if (!s.wow && !app_ && !gaPh_ && i.leverConf >= 1 && v_ != SRS && v_ != GA && v_ != CLB && v_ != OPCLB && s.vs < 1.5 && alt < 15000 && s.cas < 1.15 * v.gd && s.airTime > 60) app_ = true;
    if (!s.wow && !app_ && conDes_ && l_ == NAV && s.airTime > 60 && !holdSlow_) { double dd = b.get("nav/dist-to-dest-nm"); if (dd > 0.5 && dd < 21) app_ = true; }                         // DECEL point of the flight plan
    double t; bool m = false;
    if (s.wow && v_ != SRS) t = v.v2 > 0 ? v.v2 + 10 * kKt : s.cas;
    else if (v_ == SRS) { if (eo && !eoLatched_) { eoLatched_ = true; eoSpeed_ = clamp(s.cas, v2Hold_, v2Hold_ + 15 * kKt); } if (s.wow) v2Hold_ = std::max(v2Hold_, v.v2); t = eoLatched_ ? eoSpeed_ : v2Hold_ + 10 * kKt; }
    else if (v_ == GA) t = std::max(eoSpeed_, v.vls);
    else if (!spdMan_) { double x = alt > 25000 ? 1 : 0; if (x > 0 && !machSel_ && !machMan_ && b.get("ap/target-spd-kt") > 0 && machFromCas(b.get("ap/target-spd-kt") * kKt, p) > crzMach_ - 0.005 && v_ != DES && v_ != OPDES) { machSel_ = true; b.set("ap/target-mach", std::round(machFromCas(b.get("ap/target-spd-kt") * kKt, p) * 100) / 100); } double mt = b.get("ap/target-mach"); if (machSel_ && !machMan_ && casFromMach(std::max(mt, 0.3), p) > desCas_ + 8 * kKt && (v_ == DES || v_ == OPDES || (v_ == VS && s.vs < -2))) { machSel_ = false; b.set("ap/target-spd-kt", std::round(casFromMach(mt, p) / kKt)); } if (alt < 20000) machSel_ = false; m = machSel_ && mt > 0.3; t = m ? casFromMach(mt, p) : clamp(b.get("ap/target-spd-kt"), 90, 360) * kKt; }
    else if (app_) { int c = i.leverConf; t = c == 0 ? v.gd : c == 1 ? v.s : c == 2 ? v.f : c == 3 ? std::max(v.f * 0.97, v.vapp) : v.vapp; }
    else { bool des = v_ == DES || v_ == OPDES || (v_ == VS && s.vs < -2); double cas = des ? desCas_ : climbCas_; if (alt < limAlt_ || (des && alt < limAlt_ + 1500)) cas = std::min(cas, std::max(limCas_, v.gd)); const bool up = v_ == CLB || v_ == OPCLB; const double mm = des ? desMach_ : up ? clbMach_ : crzMach_, mc = casFromMach(mm, p); m = mc < cas; t = std::min(cas, mc); b.set("ap/managed-mach", mm); if (eo && !des) t = std::min(t, v.gd); const int c = i.leverConf; const double least = c == 0 ? v.gd : c == 1 ? v.s : c == 2 ? v.f : v.vls; if (holdSlow_ && least < t) { t = least; m = false; } if (conSpd_ > 0 && std::max(conSpd_, least) < t) { t = std::max(conSpd_, least); m = false; } }
    b.set("ap/mach-mode", m); b.set("ap/spd-is-mach", machSel_ && !spdMan_); double lo = s.wow || v_ == SRS || v_ == GA ? 0 : v.vls, hi = v.vmax - (app_ ? 0 : 5 * kKt); t = clamp(t, std::min(lo, hi), hi); tgt_ = t; tgtF_ = tgtF_ <= 0 || std::fabs(tgtF_ - t) > 80 ? t : seek(tgtF_, t, 1.2, dt); o.targetCas = tgt_; o.spdManaged = spdMan_;
}
void AirbusAutoflight::vertical(double dt, const AfIn& i, PropertyBus& b, Guidance& g) {
    const State& s = i.s; const double Vt = std::max(s.tas, 60.0), alt = i.altIndFt, tgtAlt = b.get("ap/target-alt-ft"), dh = (tgtAlt - alt) * kFt, fieldFt = (s.alt - field_) / kFt; modeT_ += dt; nzF_ = lag(nzF_, s.nzS, 0.15, dt); if (s.ra < 15 && s.ra > 0.5 && !s.wow) slopeF_ = lag(slopeF_, clamp((s.ra - raP_) / dt - s.vs, -0.6, 0.6), 1.0, dt); else if (s.ra > 15) slopeF_ = 0; raP_ = s.ra; bool eo = i.eo();
    auto set = [&](V m) { if (v_ != m) { v_ = m; modeT_ = 0; } };
    // transitions
    if ((v_ == SRS || v_ == GA) && !s.wow && fieldFt > typed(b, eo ? "fms/eo-acc-ft" : "fms/acc-ft", accAlt_) && s.airTime > 5 && !(eo && s.vs < 1.0)) { altMan_ = l_ == NAV; set(altMan_ ? CLB : OPCLB); app_ = false; if (v_ == CLB && l_ == GATRK) l_ = HDG; }
    if ((v_ == CLB || v_ == OPCLB) && dh < -60) set(altMan_ ? DES : OPDES); if ((v_ == DES || v_ == OPDES) && dh > 60) set(altMan_ ? CLB : OPCLB);
    double capT = tgtAlt; if (v_ == CLB && conAlt_ > 0 && conAlt_ > alt - 100 && conAlt_ < tgtAlt) capT = conAlt_; double dc = (capT - alt) * kFt;
    bool vert = v_ == CLB || v_ == OPCLB || v_ == DES || v_ == OPDES || v_ == VS || v_ == SRS || v_ == GA; bool towards = s.vs * dc > 0 || std::fabs(dc) < 8;
    if (vert && armAlt_ && !s.wow && s.airTime > 5 && towards && std::fabs(s.vs) >= std::fabs(altProfile(dc)) - 0.05 && std::fabs(dc) < 1200) { altRef_ = capT; set(ALTs); }
    if (v_ == ALTs) { if (std::fabs(altRef_ - tgtAlt) > 1 && altRef_ != conAlt_) { set(VS); { b.set("ap/target-vs-fpm", std::round(s.vs / kFt * 60 / 100) * 100); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); } } else if (std::fabs((altRef_ - alt) * kFt) < 8 && std::fabs(s.vs) < 1.2 && modeT_ > 1) set(ALT); }
    if (v_ == ALT && altMan_ && std::fabs(altRef_ - tgtAlt) > 50 && conAlt_ != altRef_) set(tgtAlt > alt ? CLB : DES);
    if (armGs_ && gsOk_ && (l_ == LOC || l_ == LOCs)) {                                                          // closing on the beam from either side: capture with lead; on or drifting off it: at once within a quarter scale
        const double dev = std::fabs(b.get("nav/ils/gs-dev")), err = std::fabs(he_); const bool closing = he_ * vhe_ < 0;
        if (closing ? dev < 0.9 && err < std::max(4.05 * std::fabs(vhe_), 6.0) : dev < 0.25 || err < 8) { armGs_ = false; set(GSs); app_ = true; gsInt_ = 0; }
    }
    if (v_ == GSs && modeT_ > 6 && std::fabs(b.get("nav/ils/gs-dev")) < 0.08 && std::fabs(vhe_) < 0.8) set(GS);
    const bool rnv = b.get("nav/ils/rnav") > 0.5, steep = rnv || b.get("nav/ils/gs-angle-deg") > maxLandGs_;                                                // no autoland on a steep slope: G/S to 100 ft, then the pilot
    if (steep && (v_ == GS || v_ == GSs) && s.ra < (rnv ? 160 : 100) * kFt && !s.wow && (ap_[0] || ap_[1])) disconnect(b, true);
    if (!steep && (v_ == GS || v_ == GSs) && l_ == LOC && s.ra < 400 * kFt && s.ra > 5) set(LAND); if ((v_ == GS || v_ == GSs) && !gsOk_ && s.ra > 60) { set(VS); { b.set("ap/target-vs-fpm", std::round(s.vs / kFt * 6) * 10); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); } }
    double hf = std::max(flareH_, flareH_ + (-s.vs - 3.7) * 3.0); if (v_ == LAND && s.ra < hf && s.airTime > 5) { set(FLARE); flInt_ = 0; }
    if ((v_ == FLARE || v_ == LAND) && (s.wowL || s.wowR)) set(ROLL); if (v_ == ROLL && !s.wow && s.airTime > 0.35 && s.ra > 0.4) { set(FLARE); flInt_ = -0.02 * kG; } if (v_ == ROLL && s.gs < 1 && modeT_ > 5) { set(VNone); l_ = LNone; disconnect(b, true); app_ = false; }
    if (land() && !s.wow && !ap_[0] && !ap_[1] && s.ra > 122 && s.vs > 2.5) { l_ = HDG; b.set("ap/target-hdg-deg", std::round(wrap360(s.track * kDeg - s.magvar))); v_ = VS; vsSel_ = std::round(s.vs / kFt * 60 / 100) * 100; b.set("ap/target-vs-fpm", vsSel_); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); armGs_ = armLoc_ = false; app_ = false; }   // flown away from the runway by hand with the flaps up (no go-around mode): LAND ends above 400 ft
    if (s.wow && v_ != SRS && v_ != ROLL && s.wowTime > 0.5 && !land()) { v_ = VNone; if (l_ != RWY) l_ = LNone; armGs_ = armLoc_ = false; app_ = false; } if (v_ == SRS && s.wow && i.in.tlaMax() < 0.5) { v_ = VNone; l_ = LNone; t_ = TOff; athr_ = false; }
    // flight-path demand
    const double casErr = tgtF_ - casLp_, k = 0.11; auto speedOnPitch = [&](double lim) { double vd = clamp(k * casErr * (s.tas / std::max(s.cas, 40.0)), -lim, lim); return s.energyRate - vd / kG; };
    double gm = s.gamA, lim = 0.13, kg = 0.55;
    switch (v_) {
        case SRS: gm = clamp(speedOnPitch(1.4), 0.008, 0.24); lim = 0.22; break;
        case GA: gm = clamp(speedOnPitch(1.4), 0.008, 0.22); lim = 0.30; kg = 0.7; break;
        case CLB: case OPCLB: { double e = s.energyRate; gm = clamp(speedOnPitch(0.5), std::min(0.35 * std::max(e, 0.0), 0.02), 0.25); if (s.cas < i.spd.vls - 2) gm = std::min(gm, e); if (casLp_ > i.spd.vmax - 10 * kKt) lim = 0.2; break; }
        case OPDES: gm = clamp(speedOnPitch(casLp_ > i.spd.vmax - 4 * kKt ? 0.9 : 0.45), -0.150, -0.0015); if (casLp_ > i.spd.vmax - 10 * kKt) lim = 0.2; break;
        case DES: { gm = clamp(speedOnPitch(0.45), -0.105, -0.005); if (hold_.ph != HoldPath::Off && !hold_.exit) { gm = conAlt_ > tgtAlt + 50 && alt < conAlt_ + 150 ? clamp((conAlt_ - alt) * kFt / 900, -0.012, 0.012) : std::asin(-1000 * kFt / 60 / Vt); }   /* in a hold: 1000 ft/min down */ else if (conAlt_ > 0 && conAlt_ < alt - 50 && conAlt_ >= tgtAlt - 50) { double pth = std::atan2((alt - conAlt_) * kFt, std::max(conDist_, 500.0)); gm = pth > 0.036 ? -clamp(pth, 0.0, 0.085) : std::max(-std::max(pth, 0.008), gm); decel_ = spdMan_ && s.cas > tgt_ + (decel_ ? 2 : 10) * kKt; if (decel_ && pth < 0.073 && b.get("controls/speedbrake") < 0.3) gm = std::max(gm, -0.013);   /* deceleration segment: a clean airliner does not slow down on 3 degrees */ } else if (conAlt_ > tgtAlt + 50 && alt <= conAlt_ + 50 && alt > conAlt_ - 400) gm = clamp((conAlt_ - alt) * kFt / 900, -0.012, 0.012);   /* reached the constraint early: level until the point is passed */
            { const double top = std::min(tgt_ + 20 * kKt, i.spd.vmax - 8 * kKt), vd = clamp(k * (top - casLp_) * (s.tas / std::max(s.cas, 40.0)), -0.5, 0.5); if (casLp_ > top - 5 * kKt) gm = std::max(gm, std::min(s.energyRate - vd / kG, 0.0)); }   /* too fast for the path: speed has priority */ break; }
        case VS: { double vs = clamp(b.get("ap/target-vs-fpm"), -6000, 6000); vsSel_ = vs; gm = trk_ ? std::asin(clamp(s.gs * std::tan(clamp(b.get("ap/target-fpa-deg"), -9.9, 9.9) * kRad) / Vt, -0.3, 0.3)) /* the angle selected is the one over the ground */ : std::asin(clamp(vs * kFt / 60 / Vt, -0.3, 0.3)); break; }
        case ALTs: case ALT: { double e = (altRef_ - alt) * kFt; gm = clamp(altProfile(e), -25.0, 25.0) / Vt; kg = v_ == ALT ? 0.5 : 0.55; if (v_ == ALTs) lim = 0.15; break; }
        case GSs: case GS: case LAND: { double ga = b.get("nav/ils/gs-angle-deg"); if (ga <= 0) ga = 3; const double near = 1 - smooth(s.ra / kFt, 700, 1800), sat = lerp(2.0, 4.0, near), k = v_ == LAND ? 0.24 : lerp(0.10, 0.17, near);     // metres of deviation grow with range: gentle far out, tight close in
            gsInt_ = clamp(gsInt_ + 0.006 * clamp(he_, -10, 10) * dt * (v_ != GSs), -0.8, 0.8); double vs = -s.gs * std::tan(ga * kRad) + heb_ + clamp(k * he_, -sat, sat) + gsInt_; if (!gsOk_) vs = -s.gs * std::tan(ga * kRad); gm = vs / Vt; lim = lerp(0.09, 0.17, near); kg = lerp(0.5, 0.75, near); break; }
        default: break;
    }
    // speed protection of the path modes (V/S, FPA, ALT*, DES; not after a level-off, not in ALT): never slower than VLS, never faster than VMO/MMO - 1 kt, with flaps or gear out VFE/VLE (the warning comes at + 4)
    vProt_ = false; if (!s.wow && (v_ == ALTs || v_ == DES || (v_ == VS && std::fabs(b.get(trk_ ? "ap/target-fpa-deg" : "ap/target-vs-fpm")) > (trk_ ? 0.05 : 1)))) {
        const double low = i.spd.vls + (athr_ && t_ == TSpeed ? -3 : 2) * kKt, top = i.spd.vmax + (i.leverConf > 0 || s.cas > i.spd.vmax + 8 || b.get("controls/gear") > 0.5 ? 0 : -1) * kKt, g0 = gm;      // while the autothrust holds the speed only 3 kt below VLS: nearer to it the two chased each other into a descent with idle thrust
        if (s.cas < low) gm = std::min(gm, std::max(athr_ && t_ == TSpeed ? -0.05 : -0.3, s.energyRate - clamp(0.12 * (low - casLp_), 0, 0.8) / kG));
        { const double e = top - casLp_; gm = std::max(gm, std::min(0.0, s.energyRate - clamp((e > 0 ? 0.1 : 0.2) * e, -1.2, 3.0) / kG)); if (e < 8 * kKt) lim = 0.2; }      // the closer, the less it may still accelerate
        vProt_ = v_ == VS && std::fabs(gm - g0) * Vt > 1.5;      // more than 300 ft/min away from the selected value
    }
    gamCmd_ = gm; double base = s.gEff * std::cos(s.gamA) / std::max(0.6, std::cos(s.phi)), nz;
    if (v_ == FLARE) {                                                                                           // exponential h' = -(h / tau + v0), evaluated T ahead to cover the pitch / lift build-up
        const double tau = flareH_ / (std::max(3.4, s.gs * 0.0524) - tdVs_), T = 0.8, vr = s.vs + slopeF_, a = clamp((nzF_ - base) * kG, -2.0, 3.0), hp = std::max(s.ra - 0.25 + vr * T, 0.0), vp = vr + a * T, e = -(hp / tau + tdVs_) - vp;
        flInt_ = clamp(flInt_ + 0.20 * e * dt, -0.05 * kG, 0.05 * kG); nz = base + clamp((-vp / tau * smooth(hp, 0, 2) + 0.95 * e + flInt_) / kG, -0.08, 0.22);
    }
    else nz = base + clamp(kg * Vt / kG * (gm - s.gamA), -lim, lim);
    g.nzCmd = clamp(nz, 0.5, 1.6); g.flare = v_ == FLARE; double bar = (gm - s.gamA) * kDeg * 1.3; if (v_ == SRS && s.wow) bar = s.cas > i.spd.vr - 2 ? 12.5 - s.theta * kDeg : (s.theta < 0.02 ? -4 : 0); if (v_ == FLARE) bar = (nz - s.nzS) * 25; if (v_ == ROLL) bar = 0; bpF_ = lag(bpF_, clamp(bar, -15, 15), 0.35, dt);
}
void AirbusAutoflight::lateral(double dt, const AfIn& i, PropertyBus& b, Guidance& g) {
    const State& s = i.s; const double Vg = std::max(s.gs, 50.0); double lim = bank_; bool eo = i.eo(); double ph = 0; if ((v_ == SRS || v_ == GA) && (s.cas < i.spd.vls * 1.05 || eo)) lim = 15 * kRad;
    auto toTrack = [&](double crs, double y, double vyb, double Ky, double Kd, double maxVy) { double vyc = clamp(-Ky * y, -maxVy, maxVy), vy = s.gs * std::sin(wrap180((s.track - crs) * kDeg) * kRad) + vyb; return std::atan(Kd * (vyc - vy) / kG); };
    // captures
    if (armLoc_ && locOk_ && !s.wow && std::fabs(b.get("nav/ils/loc-dev")) < 0.95) { double Ky = 0.075, dx = std::fabs(wrap180((s.track - crs_) * kDeg)); if (dx < 115 && ((ey_ * vy_ > 0 && std::fabs(vy_) > Ky * std::fabs(ey_) * 0.92) || std::fabs(ey_) < 60 || (std::fabs(b.get("nav/ils/loc-dev")) < 0.4 && dx < 15))) { armLoc_ = armNav_ = false; l_ = LOCs; locT_ = 0; app_ = app_ || armGs_; } }
    if (l_ == LOCs) { locT_ += dt; if (std::fabs(ey_) < 40 && std::fabs(vy_) < 3 && locT_ > 3) l_ = LOC; } if ((l_ == LOC || l_ == LOCs) && !locOk_ && !land()) { l_ = HDG; b.set("ap/target-hdg-deg", std::round(wrap360(s.track * kDeg - s.magvar))); }
    if (armNav_ && navOk_ && !s.wow && s.ra > 30 * kFt && l_ != LOC && l_ != LOCs) { double Ky = 0.06, dx = wrap180((s.track - legCrs_) * kDeg), v = s.gs * std::sin(dx * kRad); if (s.airTime < 40 || std::fabs(xtk_) < 1850 || (xtk_ * v < 0 && std::fabs(v) > Ky * std::fabs(xtk_))) { l_ = NAV; armNav_ = false; } }
    if (l_ == NAV && !navOk_) { l_ = HDG; b.set("ap/target-hdg-deg", std::round(wrap360(s.psi * kDeg - s.magvar))); }
    if (l_ == RWY && !s.wow && s.ra > 9) { l_ = GATRK; trkHold_ = locOk_ ? crs_ : s.track; } if (l_ == LNone && !s.wow && v_ == SRS && s.ra > 9) { l_ = GATRK; trkHold_ = s.track; }
    if (s.wow) trkHold_ = s.track;
    g.align = false; g.betaCmd = 0; g.rollout = false; g.rudderCmd = 0;
    switch (l_) {
        case HDG: { double e = wrap180(b.get("ap/target-hdg-deg") - wrap360((trk_ && s.gs > 20 ? s.track : s.psi) * kDeg - s.magvar)); if (std::fabs(e) > 172 && std::fabs(phiCmd_) > 5 * kRad) e = sgn(phiCmd_) * std::fabs(e); ph = std::atan(0.115 * e * kRad * std::max(s.tas, 60.0) / kG); break; }
        case NAV: ph = hold_.ph != HoldPath::Off && hold_.turn ? hold_.turn * bank_ : toTrack(legCrs_, xtk_, 0, 0.045, 0.30, Vg * 0.6) + (hold_.ph != HoldPath::Off ? hold_.ff : 0); break;
        case LOCs: ph = toTrack(crs_, y_, yb_, 0.075, 0.42, Vg * 0.65); lim = 28 * kRad; break;
        case LOC: ph = toTrack(crs_, y_, yb_, s.ra < 200 ? 0.13 : 0.10, s.ra < 200 ? 0.52 : 0.45, Vg * 0.3); lim = s.ra < 60 ? 8 * kRad : 25 * kRad; break;
        case GATRK: case RWY: { double e = wrap180((trkHold_ - s.track) * kDeg) * kRad; ph = std::atan(0.13 * e * Vg / kG); break; }
        default: ph = 0;
    }
    if (l_ == LOC && (v_ == FLARE || (v_ == LAND && s.ra < 23)) && !s.wow) {                                      // align the fuselage with the runway: sideslip demand with bank into wind
        g.align = true; double air = wrap180((s.psi + s.beta - crs_) * kDeg) * kRad; double a = clamp(0.85 * air, -8.5 * kRad, 8.5 * kRad) * smooth(-s.ra, -22, -7); g.betaCmd = a; ph += 0.45 * a; lim = 6 * kRad;
    }
    ph = clamp(ph, -lim, lim); phiCmd_ = seek(phiCmd_, ph, (l_ == LOC && s.ra < 60 ? 6 : 5) * kRad, dt); g.phiCmd = phiCmd_;
    if (v_ != ROLL) roInt_ = 0; else {
        g.rollout = true; const double hd = crs_ + clamp(ey_ * 0.006, -4 * kRad, 4 * kRad), e = wrap180((hd - s.psi) * kDeg); roInt_ = clamp(roInt_ + 0.05 * e * dt, -0.4, 0.4); g.rudderCmd = clamp(0.28 * e - 0.45 * s.r * kDeg + roInt_, -1, 1); g.phiCmd = 0; phiCmd_ = 0;
    }
    brF_ = lag(brF_, v_ == ROLL ? 0 : clamp((g.phiCmd - s.phi) * kDeg, -30, 30), 0.25, dt);
}
void AirbusAutoflight::thrust(double dt, const AfIn& i, PropertyBus& b, AfOut& o) {
    const State& s = i.s; const EngineAmb& a = i.amb; bool gnd = s.wow, fi = !gnd, ai = !gnd && i.leverConf >= appIdle_; const int ne = s.lay.ne; double lev[kEng]; for (int k = 0; k < ne; k++) lev[k] = leverN1c(i.in.tla[k], i.deck, a, fi, ai, i.flexN1c, gnd || v_ == SRS); bool eo = i.eo();
    double tla = i.in.tlaMax(); if (eo) { tla = i.in.tla[ne - 1]; for (int k = ne - 1; k >= 0; k--) if (i.engOk[k]) tla = i.in.tla[k]; } const double top = eo ? 0.86 : 0.71; double mv = 0, was = 0; for (int k = 0; k < ne; k++) was = std::max(was, tlaPrev_[k]); for (int k = 0; k < ne; k++) { mv += std::fabs(i.in.tla[k] - tlaPrev_[k]); tlaPrev_[k] = i.in.tla[k]; } const bool moved = mv > 0.01; const double fieldFt = (s.alt - field_) / kFt; double idle = i.deck.idle(a, fi, ai), clbN = i.deck.rating(eo ? EngineDeck::MCT : EngineDeck::CLB, a);
    if (!i.law.alphaFloor) flHold_ = false; if ((t_ == TFloor || t_ == TLk) && was > 0.02 && i.in.tlaMax() <= 0.02) { flHold_ = t_ == TFloor; athr_ = floor_ = false; t_ = TOff; }      // levers pulled to idle: autothrust off, also out of A.FLOOR and TOGA LK; the floor comes again only after the angle of attack was low once
    if (i.law.alphaFloor && !flHold_ && !gnd && s.airTime > 5 && t_ != TFloor && i.law.law == "NORMAL") { t_ = TFloor; athr_ = true; floor_ = true; } if (t_ == TFloor && !i.law.alphaFloor) t_ = TLk; if (gnd && (t_ == TFloor || t_ == TLk)) { t_ = TOff; athr_ = false; }
    { const bool held = b.get("controls/press/Pb_AthrDisc1") > 0.5 || b.get("controls/press/Pb_AthrDisc2") > 0.5; discT_ = held ? discT_ + dt : 0; if (discT_ > 15) b.set("ap/athr-inhibit", 1); }      // held for 15 s: no autothrust and no alpha floor for the rest of the flight
    if (athr_ && b.get("sys/eng/n1-mode") > 0.5) { athr_ = false; floor_ = false; if (std::fabs(i.in.tla[0] - 0.70) < 0.02 && t_ != TMan) { t_ = TThrLk; for (int k = 0; k < kEng; k++) lkN1_[k] = n1Cmd_[k]; } else t_ = TOff; }      // engines rated by N1: autothrust lost, the thrust stays locked until the levers move
    if (b.get("ap/athr-inhibit") > 0.5) { athr_ = false; floor_ = false; t_ = TOff; }
    if (athr_ && t_ != TFloor && t_ != TLk) {
        if (!gnd && s.airTime > 3 && tla <= 0.02 && v_ != FLARE && v_ != ROLL && v_ != LAND) { athr_ = false; t_ = TOff; } if (gnd && v_ != SRS && tla <= 0.02) { athr_ = false; t_ = TOff; }   // after touchdown idle is held until the levers are retarded
    }
    if (t_ == TThrLk && moved) t_ = TOff;
    if (athr_ && t_ != TFloor && t_ != TLk) {
        if (tla > top || (gnd && v_ == SRS)) t_ = TMan;
        else { T want; switch (v_) { case CLB: case OPCLB: case SRS: case GA: want = TClb; break; case OPDES: want = s.cas < i.spd.vls + 1 && s.vs > -3 ? TSpeed : TIdle; break;      /* from a climb at the lowest speed: idle only once the nose is down */ case DES: want = conAlt_ > 0 && conAlt_ < i.altIndFt - 50 && gamCmd_ > -0.04 ? TSpeed : TIdle; if (want == TIdle && ((s.cas < tgt_ - 4 * kKt && gamCmd_ > -0.036) || s.cas < i.spd.vls - 1 * kKt || (t_ == TSpeed && s.cas < std::min(tgt_, i.spd.vls + 4 * kKt)))) want = TSpeed;      /* a path too shallow for idle thrust, or at the lowest speed */ break; case FLARE: want = s.ra < 30 * kFt || t_ == TIdle ? TIdle : TSpeed; break; case ROLL: want = TIdle; break; default: want = gnd ? TIdle : TSpeed; } if (t_ != want) { t_ = want; fLp_ = 0; } }
    }
    double fNow = 0, maxF = 0; int n = 0; for (int k = 0; k < ne; k++) if (i.engOk[k]) { fNow += i.eng[k].thrust; n++; maxF = i.deck.netThrust(clbN, a); } fNow = n ? fNow / n : 0; if (fLp_ == 0) fLp_ = fNow;
    casLp_ = lag(casLp_, s.cas, 0.8, dt); fLp_ = lag(fLp_, fNow, 1.0, dt); double cmd = idle;
    if (t_ == TSpeed && n) {
        double k = s.tas / std::max(s.cas, 40.0), err = (tgtF_ - casLp_) * k, vd = clamp(0.085 * err, -0.7, 0.8); if (tgtF_ != tgt_) vd = clamp(vd + sgn(tgt_ - tgtF_) * 0.55, -0.7, 0.8);
        double ga = ap_[0] || ap_[1] ? clamp(gamCmd_, -0.12, 0.2) : s.gamA, lead = clamp((ga - s.gamA) * kG * 0.75, -0.8, 0.8); if (lead < 0) lead *= clamp(1 - (std::min(tgt_, tgtF_) - casLp_) / (5 * kKt), 0, 1);      /* not ahead of the nose when already slow */ double dF = s.mass * (vd - s.vdot + lead) / n; double F = clamp(fLp_ + dF, -30000, maxF); cmd = i.deck.n1cForThrust(F, a);
    } else if (t_ == TClb) cmd = clbN; else if (t_ == TIdle) cmd = idle;
    for (int k = 0; k < ne; k++) {
        double c; switch (t_) { case TOff: case TMan: c = lev[k]; break; case TFloor: case TLk: c = i.deck.rating(EngineDeck::TOGA, a); break; case TThrLk: c = lkN1_[k]; break; default: c = clamp(cmd, idle, std::max(idle, std::min(lev[k], clbN))); }
        double up = t_ == TClb && s.cas > i.spd.vmax - 12 * kKt ? 0.018 : t_ == TClb && s.cas > tgt_ - 15 * kKt ? 0.045 : t_ == TSpeed || t_ == TClb ? 0.10 : 1.0 /* climb thrust comes slowly while the nose is still coming up, or the speed runs away */, dn = t_ == TIdle && v_ == FLARE ? 0.055 : t_ == TIdle && s.cas < i.spd.vls + 1 ? 0.035 : t_ == TSpeed || t_ == TIdle ? 0.10 : 1.0; n1Cmd_[k] = clamp(c, n1Cmd_[k] - dn * dt, n1Cmd_[k] + up * dt); if (t_ == TOff || t_ == TMan || t_ == TFloor) n1Cmd_[k] = c; o.n1c[k] = n1Cmd_[k];
    }
    b.set("ap/lever-match", t_ == TFloor || t_ == TLk ? clamp(tla, 0.0, 1.0) /* full thrust of the protection: the levers stay where the pilot has them */ : clamp(0.70 * (n1Cmd_[0] - idle) / std::max(0.05, clbN - idle), 0.0, 0.70));      // lever position that gives the present thrust by hand
    if (athr_ && t_ == TMan && !gnd && fieldFt > typed(b, "fms/thr-red-ft", redAlt_) && !eo && v_ != VNone) msg_ = "LVR CLB"; else if (athr_ && t_ == TMan && !gnd && fieldFt > typed(b, "fms/eo-acc-ft", redAlt_) && eo && tla > 0.9) msg_ = "LVR MCT"; else if (athr_ && (t_ == TSpeed || t_ == TClb) && tla < 0.68 && !gnd && s.ra > 60 && v_ != FLARE) msg_ = eo ? "LVR MCT" : "LVR CLB"; else if (t_ == TThrLk) msg_ = "THR LK";
    leT_ = !gnd && s.cas < i.spd.vls - 10 * kKt ? leT_ + dt : 0;                                                        // more than 10 kt below VLS for half a second (BEA report on F-HTYO), in any configuration; and early while the speed still falls with flaps
    b.set("ap/low-energy", !gnd && s.ra > 30 && s.ra < 610 && t_ != TFloor && i.law.law == "NORMAL" && tla < 0.9 && (leT_ > 0.5 || (i.leverConf >= 2 && s.cas < i.spd.vls - 4 * kKt && s.vdot < 0.15)));
}
void AirbusAutoflight::fma(const AfIn& i, PropertyBus& b) {
    static const char* vn[] = {"", "SRS", "SRS", "CLB", "OP CLB", "DES", "OP DES", "V/S", "ALT*", "ALT", "G/S*", "G/S", "", "", ""}; static const char* ln[] = {"", "RWY", "HDG", "NAV", "LOC*", "LOC", "GA TRK"}; const State& s = i.s; bool eo = i.eo(); double tla = i.in.tlaMax();
    std::string t; if (t_ == TFloor) t = "A.FLOOR"; else if (t_ == TLk) t = "TOGA LK"; else if (athr_ && t_ == TMan) { if (tla >= 0.98) t = "MAN TOGA"; else if (tla >= 0.84 && (s.wow || v_ == SRS)) { double fx = b.get("ap/flex-temp-c"); t = fx > 0 ? "MAN FLX " + std::to_string((int)fx) : "MAN FLX"; } else if (tla >= 0.84) t = "MAN MCT"; else t = "MAN THR"; }
    else if (t_ == TClb) t = tla < 0.68 ? "THR LVR" : eo ? "THR MCT" : "THR CLB"; else if (t_ == TIdle) t = "THR IDLE"; else if (t_ == TSpeed && athr_) t = b.get("ap/mach-mode") > 0.5 ? "MACH" : "SPEED";
    bool show = fd_ || ap_[0] || ap_[1]; std::string v = show ? vn[v_] : "", l = show ? ln[l_] : "", va, la, ld; if (v_ == VS && show) { char q[24]; if (trk_) std::snprintf(q, sizeof q, "FPA %+.1f°", b.get("ap/target-fpa-deg")); else std::snprintf(q, sizeof q, "V/S %+d", (int)std::lround(b.get("ap/target-vs-fpm"))); v = q; } if (v_ == ALT && show && std::fabs(altRef_ - b.get("ap/target-alt-ft")) < 1 && altRef_ > 28000) v = "ALT CRZ"; if (v_ == ALT && altMan_ && altRef_ == conAlt_ && altRef_ != b.get("ap/target-alt-ft")) v = "ALT CST"; if (l_ == GATRK && !gaTrk_ && show) l = "RWY TRK"; if (l_ == HDG && trk_ && show) l = "TRACK";
    if (show) { if (v_ != ALT && v_ != ALTs && !glide() && v_ != VNone) va = "ALT"; if (armGs_) va += va.empty() ? "G/S" : " G/S"; if (s.wow && v_ == SRS) va = "CLB"; if (armLoc_) la = "LOC"; else if (armNav_) la = "NAV"; ld = v_ == LAND ? "LAND" : v_ == FLARE ? "FLARE" : v_ == ROLL ? "ROLL OUT" : ""; if (!ld.empty()) v = l = ""; }
    const bool rnav = b.get("nav/ils/rnav") > 0.5; if (rnav) for (std::string* x : {&v, &va, &l, &la}) for (const char* k : {"G/S", "LOC"}) { size_t q = x->find(k); if (q != std::string::npos) x->insert(q, "F-"); }
    b.setStr("ap/fma/thrust", t); b.setStr("ap/fma/vert", v); b.setStr("ap/fma/vert-armed", va); b.setStr("ap/fma/lat", l); b.setStr("ap/fma/lat-armed", la); b.setStr("ap/fma/land", ld); bool apr = armGs_ || glide(); int n = ap_[0] + ap_[1]; { const int lv = !apr || !n || rnav || b.get("nav/ils/gs-angle-deg") > maxLandGs_ ? 0 : n; if (lv && lv < capP_ && !s.wow) b.set("ap/triple-click-seq", b.get("ap/triple-click-seq") + 1); capP_ = lv; }      /* landing capability gone down */ b.setStr("ap/fma/app-cat", !apr ? "" : rnav ? "F-APP" : n && b.get("nav/ils/gs-angle-deg") <= maxLandGs_ ? "CAT 3" : "CAT 1"); b.setStr("ap/fma/appr", !apr || !n ? "" : n == 2 ? "DUAL" : "SINGLE"); b.setStr("ap/fma/msg", msg_); b.set("ap/vs-prot", vpT_ > 1 && v_ == VS && show);
}
void AirbusAutoflight::step(double dt, const AfIn& i, PropertyBus& b, Guidance& g, AfOut& o) {
    const State& s = i.s; clkT_ += dt; if (s.wow && s.wowTime > 2) { field_ = s.groundElev; eoLatched_ = false; } if (!s.wow && app_) field_ = lerp(field_, s.groundElev, clamp(dt * 0.5, 0, 1)); spdPre_ = std::max(0.0, spdPre_ - dt); hdgPre_ = std::max(0.0, hdgPre_ - dt); vsPre_ = std::max(0.0, vsPre_ - dt); buttons(i, b); { const double o = vpT_; vpOff_ = vProt_ ? 0 : vpOff_ + dt; vpT_ = vProt_ || (vpT_ > 1 && vpOff_ < 3 && v_ == VS) ? vpT_ + dt : 0; if (o <= 1 && vpT_ > 1) b.set("ap/triple-click-seq", b.get("ap/triple-click-seq") + 1); } msg_.clear(); ils(dt, i, b); navLeg(i, b); speeds(dt, i, b, o); vertical(dt, i, b, g); lateral(dt, i, b, g); thrust(dt, i, b, o);
    bank45_ = !s.wow && std::fabs(s.phi) > (bank45_ ? 40 : 45) * kRad; b.set("ap/bank-45", bank45_);      // beyond 45 degrees of bank: autopilot off, flight director bars gone until 40
    bool on = ap_[0] || ap_[1]; if (on && !s.wow && (std::fabs(i.in.pitch) > 0.45 || std::fabs(i.in.roll) > 0.45 || i.law.alphaProt || i.law.law == "DIRECT" || i.law.highSpeedProt || bank45_)) { disconnect(b, false); on = false; } if (on && s.wow && v_ != ROLL && !land()) { disconnect(b, false); on = false; } if (on && v_ == ROLL && (std::fabs(i.in.pitch) > 0.45 || std::fabs(i.in.yaw) > 0.6)) { disconnect(b, false); on = false; }
    if (ap_[0] && ap_[1] && !(armGs_ || glide())) ap_[1] = false; offWarnings(dt, i, b, on); g.ap = on; if (!on) { g.rollout = g.flare = g.align = false; }
    g.fdPitch = g.fdRoll = fd_; b.set("ap/ap1", ap_[0]); b.set("ap/ap2", ap_[1]); b.set("ap/fd", fd_); b.set("ap/fd1", fd_); b.set("ap/fd2", fd_); b.set("ap/athr", athr_); b.set("ap/athr-active", athr_ && t_ != TMan && t_ != TOff); b.set("ap/spd-managed", spdMan_); b.set("ap/fma/nav", l_ == NAV); b.set("ap/hdg-managed", l_ == NAV || l_ == LOC || l_ == LOCs || armNav_); b.set("ap/alt-managed", altMan_ && (v_ == CLB || v_ == DES || v_ == ALT || v_ == ALTs)); bool bars = fd_ && v_ != VNone; b.set("ap/fd-pitch-deg", bars ? bpF_ : 0); b.set("ap/fd-roll-deg", bars ? brF_ : 0); b.set("ap/fd-valid", bars);
    b.set("ap/loc-armed", armLoc_); b.set("ap/appr-armed", armGs_ || glide()); b.set("ap/loc-mode", l_ == LOC || l_ == LOCs || armLoc_); if (v_ != VS) b.set("ap/target-vs-shown", 0); else b.set("ap/target-vs-shown", 1); fma(i, b);
    // without a preset the knobs start from what is flown now
    if (!spdMan_) spdPre_ = 0; else if (spdPre_ <= 0) b.set("ap/target-spd-kt", std::round(tgt_ / kKt)); const bool lm = l_ == NAV || l_ == LOC || l_ == LOCs; if (!lm && !armNav_) hdgPre_ = 0; else if (hdgPre_ <= 0 && lm) b.set("ap/target-hdg-deg", std::fmod(std::round(wrap360((trk_ && s.gs > 20 ? s.track : s.psi) * kDeg - s.magvar)), 360.0));
    if (v_ == VS) vsPre_ = 0; else if (vsPre_ <= 0) { b.set("ap/target-vs-fpm", 0); b.set("ap/target-fpa-deg", 0); }
    spdSeen_ = b.get("ap/target-spd-kt"); hdgSeen_ = b.get("ap/target-hdg-deg"); vsSeen_ = b.get("ap/target-vs-fpm"); fpaSeen_ = b.get("ap/target-fpa-deg"); b.set("ap/spd-preset", spdPre_ > 0); b.set("ap/hdg-preset-on", hdgPre_ > 0); b.set("ap/vs-preset", vsPre_ > 0); b.set("ap/speed-target-kt", std::round(tgt_ / kKt));
}
std::unique_ptr<Autoflight> makeAirbusAutoflight(const json& j) { return std::make_unique<AirbusAutoflight>(j); }
}  // namespace fdm
