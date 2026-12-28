#pragma once
// Autoflight of the Airbus family, and the guidance loops that the Boeing autopilots share with it.
#include "Autoflight.h"
#include "Geo.h"
#include "Holding.h"
namespace fdm {
class AirbusAutoflight : public Autoflight {
public:
    explicit AirbusAutoflight(const json& c) {
        const json j = c.value("autoflight_data", json::object()); auto g = [&](const char* k, double d) { return j.value(k, d); };
        accAlt_ = g("acceleration_alt_ft", 1500); redAlt_ = g("thrust_reduction_alt_ft", 1500); climbCas_ = g("climb_cas_kt", 310) * kKt; desCas_ = g("descent_cas_kt", 300) * kKt; crzMach_ = g("cruise_mach", 0.85); clbMach_ = g("climb_mach", crzMach_); desMach_ = g("descent_mach", crzMach_); limCas_ = g("speed_limit_kt", 250) * kKt; limAlt_ = g("speed_limit_alt_ft", 10000);
        bank_ = g("bank_limit_deg", 25) * kRad; flareH_ = g("flare_height_ft", 50) * kFt; tdVs_ = g("touchdown_vs_mps", 0.85); maxLandGs_ = g("autoland_max_gs_deg", 3.5); mmo_ = c["limits"]["mmo"]; vmo_ = (double)c["limits"]["vmo_kt"] * kKt; appIdle_ = 3;
    }
    std::unique_ptr<Autoflight> clone() const override { return std::make_unique<AirbusAutoflight>(*this); }
    void reset(const State&, PropertyBus&, bool onGround) override;
    void step(double dt, const AfIn&, PropertyBus&, Guidance&, AfOut&) override;

protected:
    enum V { VNone, SRS, GA, CLB, OPCLB, DES, OPDES, VS, ALTs, ALT, GSs, GS, LAND, FLARE, ROLL };
    enum L { LNone, RWY, HDG, NAV, LOCs, LOC, GATRK };
    enum T { TOff, TMan, TSpeed, TClb, TIdle, TFloor, TLk, TThrLk };
    virtual void buttons(const AfIn&, PropertyBus&);
    void ils(double dt, const AfIn&, PropertyBus&);
    void navLeg(const AfIn&, PropertyBus&);
    virtual void vertical(double dt, const AfIn&, PropertyBus&, Guidance&);
    virtual void lateral(double dt, const AfIn&, PropertyBus&, Guidance&);
    virtual void speeds(double dt, const AfIn&, PropertyBus&, AfOut&);
    virtual void thrust(double dt, const AfIn&, PropertyBus&, AfOut&);
    virtual void fma(const AfIn&, PropertyBus&);
    virtual void disconnect(PropertyBus&, bool byPilot);
    void hush(PropertyBus& b) { if (offW_ > 1 || (offW_ && offT_ < 1.5)) b.set("ap/disc-cut", b.get("ap/disc-cut") + 1); offW_ = 0; }      // second press, MASTER WARN or autopilot on again: the tone stops at once
    void offWarnings(double dt, const AfIn&, PropertyBus&, bool on);
    double typed(PropertyBus& b, const char* n, double d) const { const double a = b.get(n); return a > 0 ? std::max(400.0, a - field_ / kFt) : d; }   // thrust reduction and acceleration altitudes from the PERF page, as heights above the airport
    // where another make of aircraft differs (BoeingAutoflight.cpp)
    virtual bool canLand() const { return true; }                                                              // the autopilot may flare; otherwise it lets go at minUse() feet
    virtual bool earlyRate() const { return false; }                                                         // that slope is flown whatever the speed does (thrust holds the speed)
    virtual double early(double) const { return 0.008; }                                                       // slope down to a constraint that is still far away, before its path is reached (argument: true speed m/s)
    virtual double minUse() const { return 100; }
    virtual bool accelerate(bool there) const { return there; }                                                // end of the take-off and go-around modes; there: acceleration altitude reached
    virtual bool leaveAlt(double, double, PropertyBus&) const { return true; }                                 // level in a managed mode, another altitude selected: go there now
    virtual double hdgRef(PropertyBus& b) const { return b.get("ap/target-hdg-deg"); }
    virtual bool forced(const AfIn& i) const { return std::fabs(i.in.pitch) > 0.45 || std::fabs(i.in.roll) > 0.45; }      // a firm hand on the stick ends the autopilot
    double hdgLim_ = 0;                                                                                        // bank limit of the heading mode chosen by the crew (rad, 0: none)
    bool land() const { return v_ == LAND || v_ == FLARE || v_ == ROLL; }
    bool glide() const { return v_ == GSs || v_ == GS || land(); }
    static double altProfile(double e) { const double a = 0.42, k = 0.115, l = a / (k * k); double m = std::fabs(e); return sgn(e) * (m > l ? std::sqrt(2 * a * (m - l / 2)) : k * m); }
    double accAlt_, redAlt_, climbCas_, desCas_, crzMach_, clbMach_, desMach_, limCas_, limAlt_, bank_, flareH_, tdVs_, maxLandGs_, mmo_, vmo_; int appIdle_;
    double discT_ = 0, satF_ = 0, enF_ = 0, bkF_ = 1, nzP_ = 2;                                                                     // satF_: the thrust asked for in SPEED is the limit (0 to 1, smoothed); enF_: smoothed climb angle that the present thrust and drag give at constant speed; bkF_: factor on the lowest speed for the bank; nzP_: load factor at which the angle-of-attack protection begins
    int offW_ = 0, atW_ = 0; double offT_ = 0, offSeq_ = 0, atT_ = 0, upT_ = 0; bool athrP_ = false, bank45_ = false;      // autopilot off, autothrust off: 1 = by the pilot, 2 = by itself
    double spdPre_ = 0, hdgPre_ = 0, vsPre_ = 0, spdSeen_ = -1, hdgSeen_ = -1, vsSeen_ = -1e9, fpaSeen_ = -1e9;      // selector knobs turned while the aircraft follows managed targets: seconds left in which a pull takes the new value
    V v_ = VNone; L l_ = LNone; T t_ = TOff; bool conDes_ = false, decel_ = false, slow_ = false; double desTg_ = 0, slowD_ = 0; int slowK_ = -1; bool desSlow(double cas, double kt, double off) { if (cas < tgt_ - kt * kKt) slow_ = true; else if (cas > tgt_ - off * kKt) slow_ = false; return slow_; }      /* on the path of a managed descent the thrust comes back when the speed has fallen kt below the target, and goes to idle again off below it. Airbus: it holds the lower end of the speed range (target - 20). Boeing: it brings the target back (both from pilots' accounts of the manuals) */ bool gaPh_ = false, vProt_ = false, guided_ = true; double vpT_ = 0, vpOff_ = 9; int capP_ = 0; bool ap_[2] = {false, false}, fd_ = true, athr_ = false, armAlt_ = true, armLoc_ = false, armGs_ = false, armNav_ = false, spdMan_ = true, app_ = false, apLand_ = false, togaPrev_ = false, altMan_ = false, machSel_ = false, machMan_ = false, trk_ = false, trkP_ = false, floor_ = false, flHold_ = false, gaTrk_ = false, wasGnd_ = true, eoLatched_ = false;
    double leT_ = 0, tgt_ = 0, tgtF_ = 0, vsSel_ = 0, trkHold_ = 0, phiCmd_ = 0, gamCmd_ = 0, field_ = 0, modeT_ = 0, locT_ = 0, y_ = 0, yb_ = 0, ey_ = 0, vy_ = 0, he_ = 0, heb_ = 0, vhe_ = 0, fLp_ = 0, casLp_ = 0, n1Cmd_[kEng] = {0.25, 0.25, 0.25, 0.25}, lkN1_[kEng] = {0.5, 0.5, 0.5, 0.5}, crs_ = 0, bpF_ = 0, brF_ = 0, tlaPrev_[kEng] = {0, 0, 0, 0}, altRef_ = 0, nzF_ = 1, slopeF_ = 0, raP_ = 0, gsInt_ = 0, roInt_ = 0, flInt_ = 0, eoSpeed_ = 0, clkT_ = 0, msgT_ = 0, v2Hold_ = 0, xtk_ = 0, legCrs_ = 0, legDist_ = 0; bool locOk_ = false, gsOk_ = false, gsInit_ = false, ilsInit_ = false, navOk_ = false; int leg_ = -1, legSeen_ = -1; double seq_ = 0; double fromLat_ = 0, fromLon_ = 0; double dLoc_ = 0, dGs_ = 0, conAlt_ = 0, conDist_ = 0; HoldPath hold_; double hLat_ = 0, hLon_ = 0, conSpd_ = 0; bool holdSlow_ = false;   /* conSpd_: speed limit of the flight plan that counts now (m/s, 0 = none); holdSlow_: slow down for a hold, or in it */ std::string msg_;
};
}  // namespace fdm
