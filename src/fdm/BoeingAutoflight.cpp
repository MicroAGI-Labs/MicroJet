// Boeing autoflight: autopilot flight director system with mode control panel, and an autothrottle that moves the thrust levers.
// The guidance loops (beam, flight plan, altitude, speed on pitch, flare, rollout) are those of AirbusAutoflight.h; what differs is here: which modes exist and how they follow each other, the speed window,
// the autothrottle with its hold and arm modes, one or several channels for the landing, control wheel steering, annunciations.
// Inside, the modes keep the neutral names of the base class (published as ap/fma/*, read by the co-pilot and the menus); what the pilots see is published as ap/ann/*.
#include <cstdio>
#include "AirbusAutoflight.h"
namespace fdm {
class BoeingAutoflight final : public AirbusAutoflight {
public:
    explicit BoeingAutoflight(const json& c) : AirbusAutoflight(c) {
        const json j = c.value("autoflight_data", json::object()); const std::string st = j.value("style", std::string("737")); style_ = st == "737" ? S737 : st == "727" ? S727 : st == "777" ? S777 : S767; auto g = [&](const char* k, double d) { return j.value(k, d); };
        at_ = j.value("autothrottle", style_ != S727); vnavOk_ = j.value("vnav", style_ != S727); autoland_ = j.value("autoland", style_ != S727); roll_ = j.value("rollout", style_ == S767 || style_ == S777); wake_ = j.value("wake_up", style_ == S777); cwsOk_ = j.value("cws", style_ == S737 || style_ == S727);
        toAdd_ = g("takeoff_speed_add_kt", style_ == S737 ? 20 : 15) * kKt; holdV_ = g("throttle_hold_kt", style_ == S737 ? 84 : 80) * kKt; engFt_ = g("engage_min_ft", style_ == S777 ? 200 : 400); vnavFt_ = g("vnav_engage_ft", 400); retFt_ = g("retard_ft", style_ == S737 ? 27 : style_ == S777 ? 25 : 30); over_ = g("lever_over", 0); vloFt_ = g("minimum_use_ft", style_ == S737 ? 50 : 100);
        nDet_ = (int)c["surfaces"]["lever_conf"].size(); appIdle_ = 3;
    }
    std::unique_ptr<Autoflight> clone() const override { return std::make_unique<BoeingAutoflight>(*this); }
    void reset(const State& s, PropertyBus& b, bool gnd) override {
        AirbusAutoflight::reset(s, b, gnd); for (auto n : kCmd) b.set(std::string("ap/cmd/") + n, 0); fresh_ = true; tm_ = gnd ? BOff : BSpd; if (!at_) { tm_ = BOff; athr_ = false; t_ = TOff; } vArm_ = hhold_ = cwsP_ = cwsR_ = false; ga2_ = false; idleDone_ = false; atDisc_ = false; tdT_ = 0; vWas_ = v_; for (double& x : lev_) x = -9; chan_ = 0; spdMan_ = false; handT_ = 0; limTo_ = false; for (double& x : newT_) x = 99; for (auto& x : seen_) x.clear();
        for (auto n : {"ap/ann/thrust", "ap/ann/lat", "ap/ann/vert", "ap/ann/lat-armed", "ap/ann/vert-armed", "ap/ann/status"}) b.setStr(n, "");
    }
    void step(double dt, const AfIn& i, PropertyBus& b, Guidance& g, AfOut& o) override {
        if (fresh_) { fresh_ = false; const bool on = !i.s.wow || i.eng[0].running; b.set("controls/at-arm", at_ && on); b.set("controls/fd-1", on); b.set("controls/fd-2", on); }
        raFt_ = i.s.ra / kFt; assist_ = b.get("ap/assist") > 0.5; if (!at_ && !assist_ && tm_ != BOff) { tm_ = BOff; athr_ = false; t_ = TOff; } static const double lim[6] = {0, 10, 15, 20, 25, 30}; const int bl = (int)std::lround(b.get("controls/bank-limit")); hdgLim_ = bl > 0 && bl < 6 ? lim[bl] * kRad : 0; bank_ = 30 * kRad; if (hdgLim_ <= 0) hdgLim_ = 25 * kRad;
        AirbusAutoflight::step(dt, i, b, g, o); annunciate(dt, i, b);
    }

private:
    enum Style { S727, S737, S767, S777 }; enum B { BOff, BArm, BTo, BHold, BSpd, BRef, BIdle, BGa };
    static constexpr const char* kCmd[] = {"b-lnav", "b-vnav", "b-lvlchg", "b-hdgsel", "b-hdghold", "b-althold", "b-vs", "b-vorloc", "b-app", "b-n1", "b-speed", "b-co", "b-cmd-a", "b-cmd-b", "b-cmd-c", "b-cws-a", "b-cws-b", "b-spdintv", "b-altintv", "b-toga", "b-at-disc", "b-ap-disc", "b-at"};
    void buttons(const AfIn&, PropertyBus&) override;
    void speeds(double dt, const AfIn&, PropertyBus&, AfOut&) override;
    void vertical(double dt, const AfIn&, PropertyBus&, Guidance&) override;
    void lateral(double dt, const AfIn&, PropertyBus&, Guidance&) override;
    void thrust(double dt, const AfIn&, PropertyBus&, AfOut&) override;
    void disconnect(PropertyBus& b, bool byPilot) override { AirbusAutoflight::disconnect(b, byPilot && assist_); cwsP_ = cwsR_ = false; }      // the wailer goes on until the button on the yoke is pressed a second time (in easy flying the other pilot does that)
    void annunciate(double dt, const AfIn&, PropertyBus&);
    bool canLand() const override { return autoland_ && (style_ != S737 || (ap_[0] && ap_[1]) || !(ap_[0] || ap_[1])); }                    // 737: both autopilots, or the pilot by hand
    double minUse() const override { return vloFt_; }
    bool earlyRate() const override { return true; }
    double early(double V) const override { return std::asin(clamp(1000 * kFt / 60 / std::max(V, 60.0), 0.008, 0.06)); }                                                                                          // VNAV descent begun early: 1000 ft/min until the path is met
    bool accelerate(bool there) const override { return v_ == SRS && vArm_ ? raFt_ >= vnavFt_ : there && assist_; }
    bool leaveAlt(double alt, double tgt, PropertyBus& b) const override { return assist_ || (tgt < alt ? descent(alt, b) : altRef_ == conAlt_); }
    double hdgRef(PropertyBus& b) const override { return hhold_ ? hh_ : b.get("ap/target-hdg-deg"); }
    bool forced(const AfIn& i) const override { return !cwsP_ && !cwsR_ && AirbusAutoflight::forced(i); }
    static bool descent(double alt, PropertyBus& b) { const double d = b.get("nav/dist-to-dest-nm"), e = b.get("fms/ldg-elev-ft"); return d > 0.5 && d < (alt - e) / 318 + 9; }                                                     // top of descent: 3 degrees and room to slow down
    bool vnav() const { return altMan_ && (v_ == CLB || v_ == DES || v_ == ALT || v_ == ALTs); }
    Style style_; bool at_, vnavOk_, autoland_, roll_, wake_, cwsOk_, fresh_ = true, assist_ = false, vArm_ = false, hhold_ = false, cwsP_ = false, cwsR_ = false, ga2_ = false, idleDone_ = false, limTo_ = false, atDisc_ = false, low_ = false /* since the take-off not yet above 400 ft */; double toAdd_, holdV_, engFt_, vnavFt_, retFt_, over_, vloFt_, raFt_ = 0, hh_ = 0, cwsG_ = 0, cwsPhi_ = 0, lev_[kEng] = {-9, -9, -9, -9}, tdT_ = 0, handT_ = 0, newT_[6] = {99, 99, 99, 99, 99, 99}; std::string seen_[6]; B tm_ = BOff; int vWas_ = VNone;                          // -1: none, the next look at the mode counts as a change
    int chan_ = 0, nDet_ = 9;
};
void BoeingAutoflight::buttons(const AfIn& i, PropertyBus& b) {
    auto hit = [&](const char* n) { const std::string k = std::string("ap/cmd/") + n; if (b.get(k) > 0.5) { b.set(k, 0); return true; } return false; }; auto either = [&](const char* x, const char* y) { const bool p = hit(x), q = hit(y); return p || q; }; const State& s = i.s; const double alt = i.altIndFt, tgtAlt = b.get("ap/target-alt-ft"); const bool gnd = s.wow, route = b.get("nav/route/count") > 0;
    trk_ = b.get("ap/trk-fpa") > 0.5; auto hdgNow = [&] { return std::round(wrap360((trk_ && s.gs > 20 ? s.track : s.psi) * kDeg - s.magvar)); }; auto vsNow = [&] { vsSel_ = std::round(s.vs / kFt * 60 / 100) * 100; b.set("ap/target-vs-fpm", vsSel_); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); };
    if (trk_ != trkP_) { trkP_ = trk_; if (l_ == HDG || !gnd) b.set("ap/target-hdg-deg", hdgNow()); b.set("ap/target-fpa-deg", std::round(s.gamma * kDeg * 10) / 10); b.set("ap/target-vs-fpm", std::round(s.vs / kFt * 60 / 100) * 100); }
    auto sel = [&](V m) { v_ = m; modeT_ = 0; cwsP_ = false; armGs_ = armGs_ && m != GS; }; auto openSpd = [&] { if (spdMan_ && !assist_) { spdMan_ = false; b.set("ap/target-spd-kt", std::round(tgt_ / kKt)); b.set("ap/target-mach", std::round(machFromCas(tgt_, s.press) * 100) / 100); } };      // the speed window opens with the speed flown so far
    if (either("spd-mach", "b-co")) if (!vnav() || !spdMan_) if (alt >= 15000) { machSel_ = !machSel_; machMan_ = true; if (machSel_) b.set("ap/target-mach", std::round(machFromCas(b.get("ap/target-spd-kt") * kKt, s.press) * 100) / 100); else b.set("ap/target-spd-kt", std::round(casFromMach(std::max(b.get("ap/target-mach"), 0.3), s.press) / kKt)); } if (alt < 15000) machMan_ = false;
    // flight directors: two switches
    if (hit("fd")) { const bool on = b.get("controls/fd-1") > 0.5 || b.get("controls/fd-2") > 0.5; b.set("controls/fd-1", !on); b.set("controls/fd-2", !on); } fd_ = i.acPower && (b.get("controls/fd-1") > 0.5 || b.get("controls/fd-2") > 0.5);
    // autopilots
    const bool shake = !gnd && s.alpha * kDeg > i.law.alphaWarnDeg - 0.2, bar = b.get("controls/ap-disengage-bar") > 0.5, both = armGs_ || glide(), canAp = !gnd && s.airTime > 5 && raFt_ > (assist_ ? 100 : engFt_) && std::fabs(s.phi) < 45 * kRad && i.law.law != "DIRECT" && !shake && !bar;
    int want = -1; if (either("ap1", "b-cmd-a")) want = 0; if (either("ap2", "b-cmd-b")) want = 1; if (hit("b-cmd-c")) want = 2; int cws = -1; if (hit("b-cws-a")) cws = 0; if (hit("b-cws-b")) cws = 1; if (!cwsOk_) cws = -1;
    if (want >= 0 || cws >= 0) {
        const int k = std::min(1, want >= 0 ? want : cws); const bool on = ap_[0] || ap_[1];
        if (style_ == S737 && want >= 0 && ap_[k] && !cwsP_ && !cwsR_) { if (ap_[k ^ 1]) ap_[k] = false; else disconnect(b, true); }      // 737: a lit CMD button pressed again lets go
        else if (canAp && (style_ == S737 || style_ == S727 || !on)) {
            if (style_ == S737 && both && want >= 0) ap_[k] = true; else { ap_[0] = ap_[1] = false; ap_[style_ == S737 ? k : 0] = true; } chan_ = std::max(want, 0); cwsP_ = cwsR_ = false;
            if (cws >= 0) { cwsP_ = cwsR_ = true; } else { if (v_ == VNone) { if (cwsOk_ && !fd_ && !assist_) cwsP_ = true; else { v_ = VS; modeT_ = 0; vsNow(); } } if (l_ == LNone || l_ == RWY) { if (cwsOk_ && !fd_ && !assist_) cwsR_ = true; else { l_ = HDG; hhold_ = true; hh_ = hdgNow(); if (assist_) { hhold_ = false; b.set("ap/target-hdg-deg", hh_); } } } }
            if (cwsP_) { v_ = VNone; cwsG_ = s.gamA; } if (cwsR_) { l_ = LNone; cwsPhi_ = s.phi; }
        } else if (!on && !gnd) chan_ = std::max(want, 0);
    }
    if (either("disconnect", "b-ap-disc")) { if (ap_[0] || ap_[1]) disconnect(b, true); else hush(b); } if (hit("ap-lost") || (bar && (ap_[0] || ap_[1]))) disconnect(b, false);
    // 737 in command mode with a firm hand on the yoke: that axis goes over to control wheel steering
    if (cwsOk_ && !assist_ && (ap_[0] || ap_[1]) && !gnd && !land()) { if (std::fabs(i.in.pitch) > 0.45 && !cwsP_) { cwsP_ = true; v_ = VNone; armGs_ = false; cwsG_ = s.gamA; } if (std::fabs(i.in.roll) > 0.45 && !cwsR_) { cwsR_ = true; l_ = LNone; armNav_ = armLoc_ = false; cwsPhi_ = s.phi; } }
    // autothrottle
    if (either("athr", "b-at")) { if (tm_ != BOff && tm_ != BArm) { tm_ = BOff; athr_ = false; t_ = TOff; if (style_ == S737) b.set("controls/at-arm", 0); } else if ((at_ || assist_) && !gnd) { b.set("controls/at-arm", 1); tm_ = BSpd; athr_ = true; idleDone_ = false; vWas_ = -1; } else if (at_) b.set("controls/at-arm", 1); }
    if (either("athr-disconnect", "b-at-disc")) { atDisc_ = true; if (!athr_) atW_ = 0; tm_ = BOff; athr_ = false; t_ = TOff; if (style_ == S737) b.set("controls/at-arm", 0); }
    if (hit("b-n1") && at_ && !gnd && b.get("controls/at-arm") > 0.5) { tm_ = BRef; athr_ = true; limTo_ = false; idleDone_ = false; } if (hit("b-speed") && at_ && !gnd && b.get("controls/at-arm") > 0.5) { tm_ = BSpd; athr_ = true; openSpd(); }
    // speed: spd-push = speeds of the flight management computer (window blank with VNAV; without VNAV the other pilot turns the knob), spd-pull = the value in the window
    if (hit("spd-push")) spdMan_ = true; if (hit("b-spdintv") && vnav()) { if (spdMan_) { spdMan_ = false; b.set("ap/target-spd-kt", std::round(tgt_ / kKt)); b.set("ap/target-mach", std::round(machFromCas(tgt_, s.press) * 100) / 100); machSel_ = alt > 26000; } else spdMan_ = true; }
    if (hit("spd-pull")) { if (spdMan_) { spdMan_ = false; const bool pre = spdPre_ > 0; if (!pre) b.set("ap/target-spd-kt", std::round((assist_ ? s.cas : tgt_) / kKt)); b.set("ap/target-mach", std::round(machFromCas(b.get("ap/target-spd-kt") * kKt, s.press) * 100) / 100); machSel_ = alt > 28000; } }
    // lateral modes
    const bool caught = glide() && (l_ == LOC || l_ == LOCs);                                                 // localizer and glide path both captured: only go-around or switching off leads out of the approach
    if (hit("b-hdgsel") && !caught && !land() && !(gnd && v_ != SRS)) { l_ = HDG; hhold_ = cwsR_ = false; armNav_ = armLoc_ = false; armGs_ = false; }
    if (hit("hdg-pull") && !land()) { l_ = HDG; hhold_ = cwsR_ = false; armNav_ = armLoc_ = false; if (glide()) { v_ = VS; vsNow(); } armGs_ = false; if (b.get("ap/hdg-preset") < 0.5 && b.get("ap/target-hdg-deg") <= 0) b.set("ap/target-hdg-deg", hdgNow()); }
    if (hit("b-hdghold") && !caught && !gnd) { l_ = HDG; hhold_ = true; cwsR_ = false; hh_ = hdgNow(); armNav_ = armLoc_ = armGs_ = false; }
    if (hit("hdg-push") && !land() && route) armNav_ = true; if (hit("b-lnav") && !caught && !land() && route) armNav_ = !armNav_ && l_ != NAV;
    if (either("loc", "b-vorloc")) { if (l_ == LOC || l_ == LOCs) { if (!land() && !caught) { l_ = HDG; hhold_ = false; b.set("ap/target-hdg-deg", hdgNow()); } } else { armLoc_ = !armLoc_; armGs_ = false; } }
    { const bool gen = hit("appr"); if (hit("b-app") || gen) { if (armGs_) { armGs_ = armLoc_ = false; } else if (glide()) { if (gen && !land()) { armGs_ = armLoc_ = false; sel(VS); vsNow(); l_ = HDG; hhold_ = false; b.set("ap/target-hdg-deg", hdgNow()); } } else if (!land() && b.get("nav/ils/tuned") > 0.5) { armGs_ = true; if (l_ != LOC && l_ != LOCs) armLoc_ = true; app_ = true; } } }
    // vertical modes
    if (!land() && !gnd) {
        const bool lvl = v_ == ALT || (v_ == ALTs && std::fabs(altRef_ - alt) < 200);
        if (hit("alt-pull")) { altMan_ = false; sel(tgtAlt > alt ? OPCLB : OPDES); } if (hit("b-lvlchg") && !caught) { openSpd(); altMan_ = false; sel(tgtAlt > alt ? OPCLB : OPDES); }
        if (hit("alt-push")) { altMan_ = true; vArm_ = false; sel(tgtAlt > alt ? CLB : DES); } if (hit("b-altintv") && vnav()) sel(tgtAlt > alt ? CLB : DES);
        if (hit("b-vnav") && !caught && vnavOk_ && route) { if (v_ == SRS && raFt_ < vnavFt_) vArm_ = !vArm_; else if (vnav()) { altMan_ = false; openSpd(); if (v_ == CLB) sel(OPCLB); else if (v_ == DES) sel(VS), vsNow(); } else { altMan_ = true; spdMan_ = true; if (!(lvl && (std::fabs(tgtAlt - alt) < 200 || (tgtAlt < alt && !descent(alt, b))))) sel(tgtAlt > alt ? CLB : DES); } }
        if (hit("b-vs") && !caught) { openSpd(); altMan_ = false; vsNow(); sel(VS); } if (hit("vs-pull")) { if (std::fabs(b.get(trk_ ? "ap/target-fpa-deg" : "ap/target-vs-fpm")) < (trk_ ? 0.05 : 1)) vsNow(); altMan_ = false; sel(VS); } if (hit("vs-push")) { b.set("ap/target-vs-fpm", 0); b.set("ap/target-fpa-deg", 0); sel(VS); }
        if (hit("b-althold") && !caught) { openSpd(); altMan_ = false; altRef_ = std::round(alt / 10) * 10; sel(ALT); }
    } else { if (hit("b-vnav") && gnd && vnavOk_ && route) vArm_ = !vArm_; if (hit("alt-push") && gnd && vnavOk_) vArm_ = true; for (auto n : {"alt-pull", "alt-push", "vs-pull", "vs-push", "b-lvlchg", "b-altintv", "b-vs", "b-althold", "b-vnav"}) hit(n); } hit("exped");
    // neither flight director nor autopilot: no modes
    if (!gnd && s.airTime > 5) { const bool gd = fd_ || ap_[0] || ap_[1]; if (!gd && guided_ && v_ != FLARE && v_ != ROLL) { v_ = VNone; l_ = LNone; armGs_ = armLoc_ = armNav_ = false; vArm_ = false; } else if (gd && !guided_ && v_ == VNone && !cwsP_) { v_ = VS; modeT_ = 0; vsNow(); l_ = HDG; hhold_ = false; b.set("ap/target-hdg-deg", hdgNow()); } guided_ = gd; } else guided_ = fd_ || ap_[0] || ap_[1] || gnd;
    // TO/GA switches on the levers. In easy flying the other pilot presses them when the levers go forward
    const bool btn = either("toga", "b-toga"), push = i.in.tlaMin() > 0.55; if (gnd && vnavOk_ && assist_ && route && s.gs < 40) vArm_ = true;
    if (gnd && s.gs < 45 && (btn || (assist_ && push)) && v_ != SRS && s.wowTime > 2) { v_ = SRS; gaTrk_ = false; modeT_ = 0; l_ = LNone; trkHold_ = s.psi; spdMan_ = true; app_ = false; armAlt_ = true; armGs_ = armLoc_ = false; if (assist_) armNav_ = route && b.get("ap/hdg-preset") < 0.5; v2Hold_ = i.spd.v2; if (at_ && b.get("controls/at-arm") > 0.5) { tm_ = BTo; athr_ = true; limTo_ = true; } }
    const bool full = assist_ && i.in.tlaMax() >= 0.98 && !togaPrev_; togaPrev_ = i.in.tlaMax() >= 0.98;
    if (!gnd && s.airTime > 10 && (btn || full) && (i.det > 0 || glide()) && v_ != SRS) {
        if (v_ == GA) ga2_ = true; else { const bool one = style_ == S737 && !(ap_[0] && ap_[1]); v_ = GA; ga2_ = raFt_ < 50 || assist_; modeT_ = 0; l_ = GATRK; hhold_ = false; gaTrk_ = true; trkHold_ = s.track; armLoc_ = armGs_ = false; app_ = false; spdMan_ = true; altMan_ = false; cwsP_ = cwsR_ = false; eoSpeed_ = std::max(i.spd.man, std::min(s.cas, i.spd.vls + 20 * kKt)); if (one && !assist_ && (ap_[0] || ap_[1])) disconnect(b, false); else if (ap_[0] && ap_[1]) ap_[1] = false; if (at_ && b.get("controls/at-arm") > 0.5) { tm_ = BGa; athr_ = true; limTo_ = true; } }
    }
}
void BoeingAutoflight::speeds(double dt, const AfIn& i, PropertyBus& b, AfOut& o) {
    const State& s = i.s; const Speeds& v = i.spd; const double alt = i.altIndFt, p = s.press, fieldFt = (s.alt - field_) / kFt; const bool eo = i.eo(), low = fieldFt < typed(b, "fms/acc-ft", accAlt_);
    if (s.wow || i.det < 1) gaPh_ = false; else if (v_ == GA) gaPh_ = true; if (v_ == CLB && gaPh_ && !low) gaPh_ = false;
    if (!s.wow && !app_ && !gaPh_ && i.det >= 1 && v_ != SRS && v_ != GA && v_ != CLB && v_ != OPCLB && s.vs < 1.5 && alt < 15000 && s.cas < 1.2 * v.up && s.airTime > 60) app_ = true;
    if (!s.wow && !app_ && conDes_ && l_ == NAV && s.airTime > 60 && !holdSlow_) { const double dd = b.get("nav/dist-to-dest-nm"); if (dd > 0.5 && dd < 21) app_ = true; }
    if ((v_ == GSs || v_ == GS || v_ == LAND) && spdMan_ && !assist_) { spdMan_ = false; altMan_ = false; b.set("ap/target-spd-kt", std::round(tgt_ / kKt)); }                                // glide path captured: VNAV ends and the speed window opens
    double t; bool m = false; const double least = i.det > 0 ? v.man : v.up;
    if (s.wow && v_ != SRS) t = v.v2 > 0 ? v.v2 + toAdd_ : s.cas;
    else if (v_ == SRS || (v_ == CLB && spdMan_ && low && i.det > 0 && v2Hold_ > 0 && s.airTime < 240)) { if (eo && !eoLatched_) { eoLatched_ = true; eoSpeed_ = clamp(s.cas, v2Hold_, v2Hold_ + toAdd_); } if (s.wow) v2Hold_ = std::max(v2Hold_, v.v2); t = eoLatched_ ? eoSpeed_ : v2Hold_ + toAdd_; }
    else if (v_ == GA) t = std::max(eoSpeed_, v.vls);
    else if (!spdMan_) { if (alt > 26000 && !machSel_ && !machMan_ && v_ != DES && v_ != OPDES && machFromCas(b.get("ap/target-spd-kt") * kKt, p) > crzMach_ - 0.005) { machSel_ = true; b.set("ap/target-mach", std::round(machFromCas(b.get("ap/target-spd-kt") * kKt, p) * 100) / 100); } const double mt = b.get("ap/target-mach"); if (machSel_ && !machMan_ && casFromMach(std::max(mt, 0.3), p) > desCas_ + 8 * kKt && (v_ == DES || v_ == OPDES || (v_ == VS && s.vs < -2))) { machSel_ = false; b.set("ap/target-spd-kt", std::round(casFromMach(mt, p) / kKt)); } if (alt < 15000) machSel_ = false; m = machSel_ && mt > 0.3; t = m ? casFromMach(mt, p) : clamp(b.get("ap/target-spd-kt"), 90, 380) * kKt; }
    else if (app_) t = v.landing ? v.vapp : i.det > 0 ? v.man : v.up;
    else { const bool des = v_ == DES || v_ == OPDES || (v_ == VS && s.vs < -2); const auto fmc = [&](const char* n, double own, double lo, double hi) { const double q = b.get(n); return q >= lo && q <= hi ? q : own; };     /* the executed speeds of the CLB, CRZ and DES pages */ double cas = des ? fmc("b/fmc/des-cas", desCas_ / kKt, 150, 400) * kKt : fmc("b/fmc/clb-cas", climbCas_ / kKt, 150, 400) * kKt; if (alt < limAlt_ || (des && alt < limAlt_ + 1500)) cas = std::min(cas, std::max(limCas_, v.up)); const bool up = v_ == CLB || v_ == OPCLB; const double mm = des ? fmc("b/fmc/des-mach", desMach_, .4, .95) : up ? fmc("b/fmc/clb-mach", clbMach_, .4, .95) : fmc("b/fmc/crz-mach", crzMach_, .4, .95), mc = casFromMach(mm, p); m = mc < cas; t = std::min(cas, mc); b.set("ap/managed-mach", mm); if (eo && !des) t = std::min(t, v.up); if (holdSlow_ && least < t) { t = least; m = false; } if (conSpd_ > 0 && std::max(conSpd_, least) < t) { t = std::max(conSpd_, least); m = false; } }
    b.set("ap/mach-mode", m); b.set("ap/spd-is-mach", machSel_ && !spdMan_); const double lo = s.wow || v_ == SRS || v_ == GA || (v_ == CLB && low) ? 0 : v.vls, hi = v.vmax - (app_ ? 1 : 5) * kKt; t = clamp(t, std::min(lo, hi), hi); tgt_ = t; tgtF_ = tgtF_ <= 0 || std::fabs(tgtF_ - t) > 80 ? t : seek(tgtF_, t, 1.2, dt); o.targetCas = tgt_; o.spdManaged = spdMan_;
}
void BoeingAutoflight::vertical(double dt, const AfIn& i, PropertyBus& b, Guidance& g) {
    const State& s = i.s; const V was = v_; const bool arm = vArm_; AirbusAutoflight::vertical(dt, i, b, g);
    if (was == SRS && (v_ == CLB || v_ == OPCLB)) { altMan_ = arm; v_ = arm ? CLB : OPCLB; vArm_ = false; spdMan_ = true; } if (was == GA && v_ == CLB && !vnavOk_) v_ = OPCLB;
    if (v_ == ROLL && !roll_ && modeT_ > 1.0) { if (ap_[0] || ap_[1]) disconnect(b, true); v_ = VNone; l_ = LNone; app_ = false; }                                                                                       // without a rollout mode the autopilot is switched off after touchdown
    if (cwsP_ && (ap_[0] || ap_[1])) { cwsG_ = clamp(cwsG_ + i.in.pitch * 2.2 * kRad * dt, -10 * kRad, 14 * kRad); const double base = s.gEff * std::cos(s.gamA) / std::max(0.6, std::cos(s.phi)); g.nzCmd = clamp(base + clamp(0.6 * std::max(s.tas, 60.0) / kG * (cwsG_ - s.gamA), -0.25, 0.25), 0.5, 1.6); g.flare = false; }
    if (!(ap_[0] || ap_[1])) cwsP_ = cwsR_ = false;
}
void BoeingAutoflight::lateral(double dt, const AfIn& i, PropertyBus& b, Guidance& g) {
    AirbusAutoflight::lateral(dt, i, b, g); if (cwsR_ && (ap_[0] || ap_[1])) { cwsPhi_ = clamp(cwsPhi_ + i.in.roll * 14 * kRad * dt, -35 * kRad, 35 * kRad); if (std::fabs(i.in.roll) < 0.03 && std::fabs(cwsPhi_) < 6 * kRad) cwsPhi_ = seek(cwsPhi_, 0, 3 * kRad, dt); g.phiCmd = cwsPhi_; phiCmd_ = cwsPhi_; }
}
void BoeingAutoflight::thrust(double dt, const AfIn& i, PropertyBus& b, AfOut& o) {
    const State& s = i.s; const EngineAmb& a = i.amb; const bool gnd = s.wow, fi = !gnd, ai = !gnd && i.leverConf >= appIdle_, eo = i.eo(); const int ne = s.lay.ne; const double fieldFt = (s.alt - field_) / kFt;
    const double idle = i.deck.idle(a, fi, ai), toga = i.deck.rating(EngineDeck::TOGA, a), clb = i.deck.rating(eo ? EngineDeck::MCT : EngineDeck::CLB, a) - (eo ? 0 : climbDerate(b, s)), to = b.get("ap/flex-temp-c") > 0 ? i.flexN1c : toga; auto lever = [&](double n) { return leverForN1(n, i.deck, a, fi, ai, over_); };
    const bool arm = (at_ || assist_) && b.get("controls/at-arm") > 0.5 && i.acPower && b.get("ap/athr-inhibit") < 0.5; if (!arm && tm_ != BOff) { tm_ = BOff; athr_ = false; } if (arm && tm_ == BOff && (style_ == S737 || style_ == S767)) tm_ = BArm; if (tm_ != BOff && tm_ != BArm) atDisc_ = false;
    // hand on the levers: where the servo holds them the autothrottle gives way and disconnects
    bool servo = tm_ == BTo || tm_ == BSpd || tm_ == BRef || tm_ == BGa || (tm_ == BIdle && !idleDone_), moved = false; for (int k = 0; k < ne; k++) moved |= lev_[k] > -5 && std::fabs(i.in.tla[k] - lev_[k]) > 0.03; if (servo && moved) { tm_ = BOff; athr_ = false; servo = false; if (style_ == S737) b.set("controls/at-arm", 0); }
    if (gnd && i.in.tlaMin() < -0.02 && tm_ != BOff) { tm_ = BOff; athr_ = false; servo = false; if (style_ == S737) b.set("controls/at-arm", 0); }
    if (limTo_ && !gnd && v_ != SRS && v_ != GA && fieldFt > typed(b, eo ? "fms/eo-acc-ft" : "fms/thr-red-ft", redAlt_)) limTo_ = false; if (assist_ && limTo_ && !gnd && (v_ == SRS || v_ == GA) && fieldFt > typed(b, "fms/thr-red-ft", redAlt_) && !eo) limTo_ = false;
    // which mode now
    if (tm_ == BTo && gnd && s.cas > holdV_) tm_ = BHold; if (gnd && (tm_ == BTo || tm_ == BHold) && v_ != SRS) { tm_ = BArm; athr_ = false; }
    if (tm_ == BHold && !gnd) { if (style_ == S737 && raFt_ > 800) { if (assist_ && !limTo_) tm_ = BRef; else if (v_ == SRS) tm_ = BArm; } else if (v_ == SRS && assist_ && !limTo_) tm_ = BRef; }
    if (gnd) low_ = true; else if (raFt_ > 400) low_ = false;
    if (!gnd && arm) {
        const bool climbDes = v_ == OPCLB || v_ == OPDES || v_ == CLB || v_ == DES, change = v_ != vWas_ && (!atDisc_ || climbDes); if (style_ == S777 && tm_ == BOff && change && climbDes) tm_ = BArm;      // disconnected by the pilot: comes back with FLCH or VNAV, not when a height or the glide path is captured
        const bool live = tm_ != BOff && (tm_ != BArm || (change && v_ != VNone)) && !(tm_ == BHold && v_ == SRS) && tm_ != BGa; const bool holdable = tm_ == BIdle && idleDone_;
        if (live || (tm_ == BGa && v_ != GA)) {
            B w = tm_; switch (v_) {
                case CLB: case OPCLB: w = BRef; break;
                case OPDES: w = !wake_ && s.cas < i.spd.vls + 1 && s.vs > -3 ? BSpd : BIdle; break;
                case DES: w = conAlt_ > 0 && conAlt_ < i.altIndFt - 50 && gamCmd_ > -0.04 ? BSpd : BIdle; if (w == BIdle && (desSlow(s.cas, 15, style_ == S727 ? -2 : 1) || (s.cas < tgt_ - 4 * kKt && gamCmd_ > -0.036) || s.cas < i.spd.vls - kKt || (tm_ == BSpd && s.cas < std::min(tgt_, i.spd.vls + 4 * kKt)))) w = BSpd; break;
                case SRS: w = tm_ == BRef ? BRef : BHold; break; case GA: w = tm_ == BRef && !limTo_ ? BRef : BGa; break; case ROLL: w = BIdle; break;
                case VNone: w = tm_ == BRef || tm_ == BIdle ? tm_ : BSpd; break;
                default: w = BSpd;
            }
            if (w != tm_ && !(holdable && w == BIdle)) { tm_ = w; idleDone_ = false; fLp_ = 0; }
        }
        if (tm_ == BGa && assist_ && !limTo_) tm_ = BRef;
        if (raFt_ < retFt_ && v_ != GA && v_ != SRS && s.vs < 0.5 && i.det > 2 && (tm_ == BSpd || tm_ == BRef)) { tm_ = BIdle; idleDone_ = false; }                                                     // retards for the landing, also when the pilot flies by hand
        if (wake_ && (tm_ == BOff || tm_ == BArm || (tm_ == BIdle && idleDone_)) && raFt_ > 100 && !low_ && s.cas < i.spd.vls - 8 * kKt && v_ != OPDES && v_ != OPCLB && v_ != SRS && v_ != GA) { tm_ = BSpd; idleDone_ = false; fLp_ = 0; }      // 777, 787: wakes up when the speed falls into the amber band, but not in FLCH or TO/GA and not below 400 ft after take-off (else it takes the thrust away after an engine failure)
    }
    vWas_ = v_; if (gnd && s.airTime == 0 && tm_ == BIdle) { tdT_ += dt; if (tdT_ > 2) { tm_ = BOff; if (style_ == S737) b.set("controls/at-arm", 0); } } else tdT_ = 0; athr_ = tm_ != BOff && tm_ != BArm;
    t_ = tm_ == BOff || tm_ == BArm ? TOff : tm_ == BTo || tm_ == BHold || (tm_ == BIdle && idleDone_ && !assist_) ? TMan : tm_ == BSpd ? TSpeed : tm_ == BIdle ? TIdle : TClb; servo = tm_ == BTo || tm_ == BSpd || tm_ == BRef || tm_ == BGa || (tm_ == BIdle && !idleDone_);
    // thrust asked for
    double fNow = 0, maxF = i.deck.netThrust(clb, a); int n = 0; for (int k = 0; k < ne; k++) if (i.engOk[k]) { fNow += i.eng[k].thrust; n++; } fNow = n ? fNow / n : 0; if (fLp_ == 0) fLp_ = fNow; casLp_ = lag(casLp_, s.cas, 0.8, dt); fLp_ = lag(fLp_, fNow, 1.0, dt); double cmd = idle, up = 0.10, dn = 0.10;
    if (tm_ == BSpd && n) {
        const double k = s.tas / std::max(s.cas, 40.0), err = (tgtF_ - casLp_) * k; double vd = clamp(0.085 * err, -0.7, 0.8); if (tgtF_ != tgt_) vd = clamp(vd + sgn(tgt_ - tgtF_) * 0.55, -0.7, 0.8); if (v_ == DES && slow_ && gamCmd_ < -0.036) vd = std::min(vd, 0.2);      /* back to the target of an idle descent: gently, no climb thrust (judgement, 0.4 kt per second) */ const double ga = ap_[0] || ap_[1] ? clamp(gamCmd_, -0.12, 0.2) : s.gamA; double lead = clamp((ga - s.gamA) * kG * 0.75, -0.8, 0.8); lead *= clamp(1 - (lead < 0 ? std::min(tgt_, tgtF_) - casLp_ : casLp_ - std::max(tgt_, tgtF_)) / (5 * kKt), 0, 1);
        cmd = i.deck.n1cForThrust(clamp(fLp_ + s.mass * (vd - s.vdot + lead) / n, -30000, maxF), a);
    } else if (tm_ == BTo) { cmd = to; up = 0.22; } else if (tm_ == BRef) { cmd = limTo_ ? to : clb; up = s.cas > i.spd.vmax - 12 * kKt ? 0.02 : s.cas > tgt_ - 15 * kKt ? 0.05 : 0.09; }
    else if (tm_ == BGa) { up = 0.25; cmd = toga; if (!ga2_ && !eo && n) cmd = std::min(toga, i.deck.n1cForThrust(clamp(fLp_ + s.mass * (kG * (10.2 / std::max(s.tas, 60.0)) - s.energyRate * kG) / n, 0, i.deck.netThrust(toga, a)), a)); }                                              // first press: enough for about 2000 ft/min, second press: full thrust
    else if (tm_ == BIdle) dn = raFt_ < 60 ? 0.13 : 0.07;
    satF_ = lag(satF_, tm_ == BSpd && n && cmd >= clb - 0.003 ? 1 : 0, 1.5, dt); const double want = lever(clamp(cmd, idle, toga)); for (int k = 0; k < ne; k++) {
        static const char* const tn[kEng] = {"controls/tla-1", "controls/tla-2", "controls/tla-3", "controls/tla-4"}; double x = i.in.tla[k]; if (servo && x >= -0.02) { x = clamp(clamp(want, x - dn * dt, x + up * dt), 0, 1); b.set(tn[k], x); lev_[k] = x; } else lev_[k] = -9; n1Cmd_[k] = leverThrustN1(x, i.deck, a, fi, ai, over_); static const char* const eec[4] = {"controls/ovhd/n1-mode-1", "controls/ovhd/n1-mode-2", "controls/ovhd/n1-mode-3", "controls/ovhd/n1-mode-4"}; o.n1c[k] = n1Cmd_[k] * (b.get(eec[k]) > 0.5 ? 1 + 0.02 * clamp(x, 0, 1) : 1);      // engine control in its alternate mode: a little more thrust for the same lever, the limit no longer guarded (E: 2 % N1)
       
    }
    if (tm_ == BIdle && i.in.tlaMax() < 0.01) idleDone_ = true; b.set("ap/lever-match", clamp(i.in.tlaMax(), 0, 1)); b.set("ap/lever-follow", servo); b.set("eng/lever-to", lever(to)); b.set("eng/lever-ga", lever(toga)); b.set("eng/lever-clb", lever(i.deck.rating(EngineDeck::CLB, a))); b.set("eng/lever-mct", lever(i.deck.rating(EngineDeck::MCT, a))); b.set("ap/low-energy", 0); for (int k = 0; k < kEng; k++) tlaPrev_[k] = i.in.tla[k];
}
void BoeingAutoflight::annunciate(double dt, const AfIn& i, PropertyBus& b) {
    const State& s = i.s; const bool on = ap_[0] || ap_[1], show = fd_ || on, vn = vnav(), mach = b.get("ap/mach-mode") > 0.5, rnav = b.get("nav/ils/rnav") > 0.5; std::string th, la, ve, laA, veA, st; const Style S = style_; (void)mach;
    // thrust
    switch (tm_) {
        case BOff: break; case BArm: th = S == S737 ? "ARM" : ""; break; case BTo: th = S == S737 ? "N1" : "THR REF"; break; case BHold: th = S == S737 ? "THR HLD" : "HOLD"; break;
        case BSpd: th = S == S737 ? (vn && spdMan_ ? "FMC SPD" : "MCP SPD") : "SPD"; break; case BRef: th = S == S737 ? "N1" : v_ == OPCLB && S == S777 ? "THR" : "THR REF"; break;
        case BIdle: th = S == S737 ? (idleDone_ ? "ARM" : "RETARD") : idleDone_ && raFt_ > 100 ? "HOLD" : "IDLE"; break; case BGa: th = S == S737 ? "GA" : ga2_ ? "THR REF" : "THR"; break;
    }
    // roll and pitch
    const char* app = S == S737 ? "VOR/LOC" : "LOC"; const bool trk = trk_ && S == S777;
    if (show) {
        if (cwsR_) la = S == S737 ? "CWS R" : "MAN"; else switch (l_) { case RWY: la = "TO/GA"; break; case HDG: la = hhold_ ? (trk ? "TRK HOLD" : "HDG HOLD") : trk ? "TRK SEL" : S == S737 ? "HDG SEL" : "HDG SEL"; break; case NAV: la = "LNAV"; break; case LOCs: case LOC: la = v_ == ROLL ? "ROLLOUT" : rnav ? "FAC" : app; break; case GATRK: la = S == S737 ? "" : "TO/GA"; break; default: la = v_ == SRS && S != S737 ? "TO/GA" : ""; }
        if (cwsP_) ve = S == S737 ? "CWS P" : "MAN"; else switch (v_) {
            case SRS: case GA: ve = "TO/GA"; break; case CLB: ve = S == S727 ? "IAS" : "VNAV SPD"; break; case OPCLB: case OPDES: ve = S == S737 ? "MCP SPD" : S == S727 ? "IAS" : "FLCH SPD"; break;
            case DES: ve = tm_ == BIdle && gamCmd_ < -0.055 ? "VNAV SPD" : "VNAV PTH"; break; case VS: ve = trk ? "FPA" : "V/S"; break; case ALTs: ve = vn ? (altRef_ == conAlt_ ? "VNAV PTH" : "VNAV ALT") : S == S737 ? "ALT ACQ" : "ALT"; break;
            case ALT: ve = vn ? (altRef_ > 20000 || altRef_ == conAlt_ ? "VNAV PTH" : "VNAV ALT") : S == S737 || S == S767 ? "ALT HOLD" : S == S727 ? "ALT HOLD" : "ALT"; break; case GSs: case GS: case LAND: ve = rnav ? "G/P" : "G/S"; break; case FLARE: ve = "FLARE"; break; default: break;
        }
        if (vArm_) veA = "VNAV"; if (armGs_) veA = rnav ? "G/P" : "G/S"; if (armLoc_) laA = rnav ? "FAC" : app; else if (armNav_) laA = "LNAV"; const bool multi = on && canLand() && glide() && raFt_ < 1500 && !rnav && b.get("nav/ils/gs-angle-deg") <= maxLandGs_;
        if (multi && v_ != FLARE && v_ != ROLL) { veA = "FLARE"; if (roll_) laA = "ROLLOUT"; }
        const bool sick = b.get("nav/ils/gs-angle-deg") > maxLandGs_ || rnav; int land = 0; if (on && S != S737 && glide() && raFt_ < 1500) { int bad = 0; for (int h = 0; h < s.lay.nh; h++) bad += b.get(h == 0 ? "sys/hyd/green-psi" : h == 1 ? "sys/hyd/yellow-psi" : "sys/hyd/blue-psi") < s.lay.hydLow; bad += i.eo(); land = sick || !autoland_ ? -1 : bad == 0 ? 3 : bad == 1 ? 2 : -1; }
        if (S == S737) st = !on ? "FD" : cwsP_ && cwsR_ ? "CWS" : (armGs_ || glide()) && !(ap_[0] && ap_[1]) && l_ == LOC ? "1 CH" : "CMD"; else if (S == S727) st = on ? "AP" : "FD"; else st = land == 3 ? "LAND 3" : land == 2 ? "LAND 2" : land < 0 ? "NO AUTOLAND" : !on ? (S == S777 ? "FLT DIR" : "FD") : S == S777 ? "A/P" : "CMD"; b.set("ap/ann/land", land);
    }
    const std::string* now[6] = {&th, &la, &ve, &laA, &veA, &st}; static const char* const nm[6] = {"ap/ann/thrust", "ap/ann/lat", "ap/ann/vert", "ap/ann/lat-armed", "ap/ann/vert-armed", "ap/ann/status"}, * const nt[6] = {"ap/ann/thrust-t", "ap/ann/lat-t", "ap/ann/vert-t", "ap/ann/lat-armed-t", "ap/ann/vert-armed-t", "ap/ann/status-t"};
    for (int k = 0; k < 6; k++) { newT_[k] = *now[k] != seen_[k] ? 0 : std::min(99.0, newT_[k] + dt); if (*now[k] != seen_[k]) { seen_[k] = *now[k]; b.setStr(nm[k], *now[k]); } b.set(nt[k], newT_[k]); }                                                             // a new mode is framed for ten seconds
    // lamps of the mode control panel and windows
    auto L = [&](const char* k, bool v) { b.set(k, v); }; const bool pw = i.acPower; L("ap/b/n1", pw && tm_ == BRef); L("ap/b/speed", pw && tm_ == BSpd); L("ap/b/lvlchg", pw && show && (v_ == OPCLB || v_ == OPDES)); L("ap/b/vnav", pw && show && (vn || vArm_)); L("ap/b/hdgsel", pw && show && l_ == HDG && !hhold_); L("ap/b/hdghold", pw && show && l_ == HDG && hhold_); L("ap/b/lnav", pw && show && (l_ == NAV || armNav_)); L("ap/b/vorloc", pw && show && (armLoc_ || l_ == LOC || l_ == LOCs) && !armGs_ && !glide()); L("ap/b/app", pw && show && (armGs_ || glide())); L("ap/b/althold", pw && show && v_ == ALT && !vn); L("ap/b/vs", pw && show && v_ == VS);
    const bool c3 = S == S767; L("ap/b/cmd-a", on && !cwsP_ && !cwsR_ && (c3 ? chan_ == 0 || (glide() && raFt_ < 1500) : ap_[0])); L("ap/b/cmd-b", on && !cwsP_ && !cwsR_ && (c3 ? chan_ == 1 || (glide() && raFt_ < 1500) : S == S777 ? on : ap_[1])); L("ap/b/cmd-c", c3 && on && (chan_ == 2 || (glide() && raFt_ < 1500))); L("ap/b/cws-a", (cwsP_ || cwsR_) && ap_[0]); L("ap/b/cws-b", (cwsP_ || cwsR_) && ap_[1]); L("ap/b/at-arm", pw && b.get("controls/at-arm") > 0.5); L("ap/b/ma", pw && fd_);
    b.set("ap/b/spd-window", pw && !(vn && spdMan_)); b.set("ap/b/vs-window", pw && show && v_ == VS); b.set("ap/vnav", vn || vArm_); b.set("ap/hdg-hold", hhold_ && l_ == HDG); b.set("ap/hdg-hold-deg", hh_); b.set("ap/thr-limit", limTo_ ? (v_ == GA ? 2 : 0) : i.eo() ? 3 : 1); b.set("ap/at-mode", tm_);
    b.set("ap/fd1", fd_ && b.get("controls/fd-1") > 0.5); b.set("ap/fd2", fd_ && b.get("controls/fd-2") > 0.5);
}
std::unique_ptr<Autoflight> makeBoeingAutoflight(const json& j) { return std::make_unique<BoeingAutoflight>(j); }
}  // namespace fdm
