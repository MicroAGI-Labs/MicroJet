// FlightModel implementation: JSBSim integrates the airframe (6-DoF, WGS-84, atmosphere, aerodynamic tables), everything else is co-simulated here.
#include <cstdio>
#include <fstream>
#include <optional>
#include <type_traits>
#include "Autoflight.h"
#include "ControlLaws.h"
#include "Damage.h"
#include "FGFDMExec.h"
#include "FlightModel.h"
#include "Gear.h"
#include "Icing.h"
#include "Geo.h"
#include "Performance.h"
#include "Systems.h"
#include "initialization/FGInitialCondition.h"
#include "input_output/FGGroundCallback.h"
#include "models/FGAccelerations.h"
#include "models/FGAtmosphere.h"
#include "models/FGAuxiliary.h"
#include "models/FGInertial.h"
#include "models/FGMassBalance.h"
#include "models/FGPropagate.h"
#include "models/atmosphere/FGStandardAtmosphere.h"
#include "models/atmosphere/FGWinds.h"
#include "simgear/magvar/coremag.hxx"

namespace fdm {
using namespace JSBSim;
constexpr double kTick = 1.0 / 120, kSub = 1.0 / 240;
constexpr int kSubs = 2;
static const char* const kAiEng[kEng] = {"controls/anti-ice-eng", "controls/anti-ice-eng2", "controls/anti-ice-eng3", "controls/anti-ice-eng4"};

namespace {
class TerrainCallback : public FGGroundCallback {                                       // plane last sampled under the aircraft
public:
    double elevM = 0;
    double GetAGLevel(double, const FGLocation& l, FGLocation& c, FGColumnVector3& n, FGColumnVector3& v, FGColumnVector3& w) const override {
        v.InitMatrix(); w.InitMatrix(); double la = l.GetGeodLatitudeRad(), lo = l.GetLongitude(), h = l.GetGeodAltitude(); n = FGColumnVector3(std::cos(la) * std::cos(lo), std::cos(la) * std::sin(lo), std::sin(la));
        c = l; double agl = h - elevM / kFt; c -= FGLocation(agl * n); return agl;
    }
};
class QuietLogger : public FGLogger { public: void Message(const std::string& m) override { if (log_level >= LogLevel::ERROR) std::fprintf(stderr, "[jsbsim] %s", m.c_str()); } };
}  // namespace

class JsbFlightModel final : public FlightModel {
public:
    JsbFlightModel(const std::string& dir, PropertyBus& b, EnvCallbacks env, json cfg)
        : bus_(b), env_(std::move(env)), cfg_(std::move(cfg)), deck_(json::parse(std::ifstream(dir + "/" + cfg_["engine"].get<std::string>()))), eng_{Engine(deck_), Engine(deck_), Engine(deck_), Engine(deck_)}, lay_(cfg_), gear_(cfg_["gear"]), dmg_(cfg_), sys_(cfg_), spd_(cfg_), flex_(cfg_["wing_flex"]),
          law_(ControlLaw::make(cfg_.value("control_laws", "direct"), cfg_)), af_(Autoflight::make(cfg_.value("autoflight", "none"), cfg_)) {
        SetLogger(std::make_shared<QuietLogger>()); { const json none = json::object(); const double xt = cfg_.value("damage", none).value("fuselage", none).value("x_tail", 61.5); bend_.hz = 3.1 * std::pow(61.5 / xt, 1.5); }
        fdm_ = std::make_unique<FGFDMExec>(); fdm_->SetDebugLevel(0); auto pm = fdm_->GetPropertyManager();
        static const char* in[] = {"conf", "stab-deg", "elev-deg", "ail-in-deg", "ail-out-deg", "ail-sym-deg", "ail-diff-abs", "rud-deg", "rud-eff-deg", "sp-lift", "sp-drag", "sp-roll", "gear-drag", "stab-elev", "roll-asym", "yaw-asym", "p-gust", "q-gust", "r-gust"};
        for (auto n : in) pm->GetNode(std::string("sky/") + n, true);
        std::string model = cfg_["model"], full = dir + "/" + model; size_t sl = full.rfind('/'), dot = full.rfind('.'); std::string d = full.substr(0, sl), name = full.substr(sl + 1, dot - sl - 1);
        fdm_->SetAircraftPath(SGPath(d)); fdm_->SetEnginePath(SGPath(d + "/engines")); fdm_->SetSystemsPath(SGPath(d)); ok_ = fdm_->LoadModel(name, false); if (!ok_) return;
        fdm_->Setdt(kSub); ground_ = new TerrainCallback; fdm_->GetInertial()->SetGroundCallback(ground_);
        auto nd = [&](const char* p) { return pm->GetNode(p, true); };
        for (size_t i = 0; i < std::size(in); i++) sky_[i] = nd((std::string("sky/") + in[i]).c_str());
        ne_ = lay_.ne; nt_ = lay_.trim ? 4 : 3; ns_ = (size_t)lay_.spl; for (int i = 0; i < ne_; i++) fThr_[i] = nd(("external_reactions/thrust-" + std::to_string(i + 1) + "/magnitude").c_str());
        const char* g[] = {"gear-x/magnitude", "gear-y/magnitude", "gear-z/magnitude", "gear-l/magnitude-lbsft", "gear-m/magnitude-lbsft", "gear-n/magnitude-lbsft"}; for (int i = 0; i < 6; i++) fGear_[i] = nd((std::string("external_reactions/") + g[i]).c_str());
        for (int i = 0; i < nt_; i++) { const std::string t = "propulsion/tank[" + std::to_string(i) + "]/"; tank_[i] = nd((t + "contents-lbs").c_str()); tankX_[i][0] = nd((t + "x-position").c_str()); tankX_[i][1] = nd((t + "y-position").c_str()); for (int k = 0; k < 2; k++) tank0_[i][k] = tankX_[i][k]->getDoubleValue(); }
        pay_[0] = nd("inertia/pointmass-weight-lbs[0]"); pay_[1] = nd("inertia/pointmass-weight-lbs[1]"); nCL_ = nd("aero/sky/CL-tot"); nCD_ = nd("aero/sky/CD-tot"); for (int i = 0; i < ne_ + 3; i++) lost_[i] = nd(("inertia/pointmass-weight-lbs[" + std::to_string(i + 2) + "]").c_str());
        for (int i = 0; i < 3; i++) for (int k = 0; k < 3; k++) lostX_[i][k] = nd((std::string("inertia/pointmass-location-") + "XYZ"[k] + "-inches[" + std::to_string(i + 2 + ne_) + "]").c_str());
        nWb_ = nd("aero/sky/CL-wb"); nHl_ = nd("aero/sky/CL-hl"); nSp_ = nd("aero/sky/CL-sp"); mAi_ = nd("aero/moment/l-ail-in"); mAo_ = nd("aero/moment/l-ail-out"); mSp_ = nd("aero/moment/l-sp"); vfe_ = cfg_["limits"]["vfe_kt"].get<std::vector<double>>();
        if (cfg_.contains("damage")) { const json& d = cfg_["damage"]; if (d.contains("blowdown_kt")) { blowEl_ = d["blowdown_kt"].value("elevator", 999.0); blowAil_ = d["blowdown_kt"].value("aileron", 999.0); blowRud_ = d["blowdown_kt"].value("rudder", 999.0); } if (d.contains("spoiler_circuit")) for (size_t k = 0; k < ns_; k++) spHyd_[k] = d["spoiler_circuit"][k]; }
        for (auto& a : spOn_) for (double& x : a) x = 1;
        auto& a = cfg_["aero"]; mac_ = a["mac"]; lemac_ = a["lemac"]; S_ = a["s"]; turb_.span = a["b"]; clA_ = a.value("cla", 5.0); { const json v = cfg_["surfaces"].value("vortex_points", json::object()), L = {lemac_ + 3.3 * mac_, 0.15 * turb_.span, 1.0}, V = {lemac_ + 3.2 * mac_, 5.0}; wkSweep_ = std::tan(v.value("sweep_deg", 30.0) * kRad); for (size_t k = 0; k < 3; k++) wkStab_[k] = v.value("stab", L)[k]; for (size_t k = 0; k < 2; k++) wkFin_[k] = v.value("fin", V)[k]; } flexW_ = (double)cfg_["wing_flex"].value("ref_mass_kg", 250000.0) * kG; wheelR_ = cfg_["gear"]["main"]["tyre_radius"]; auto& s = cfg_["surfaces"]; hlSlat_ = s["slat_deg"].get<std::vector<double>>(); hlFlap_ = s["flap_deg"].get<std::vector<double>>(); ailDroop_ = s["aileron_droop"].get<std::vector<double>>(); spDroop_ = s["spoiler_droop"].get<std::vector<double>>(); if (lay_.boeing) { bo_ = true; levConf_ = s["lever_conf"].get<std::vector<double>>(); levFlap_ = s["lever_flap_deg"].get<std::vector<double>>(); levSlat_ = s["lever_slat_deg"].get<std::vector<double>>(); levEquiv_ = s["lever_equiv"].get<std::vector<int>>(); nDet_ = (int)levConf_.size(); manRev_ = s.value("manual_reversion", 0.0); autoSlatTo_ = s.value("autoslat_to_detent", 0); altRate_ = s.value("alternate_flap_factor", 0.2); if (s.contains("flap_time")) flapK_ = Table1(s["flap_time"]); if (s.contains("load_relief")) for (auto& r : s["load_relief"]) relief_.push_back({(double)r[0], (double)r[1], (double)r[2], (double)r[3]}); relOn_.assign(relief_.size(), 0); std::string nm; for (auto& q : s["lever_name"]) nm += (nm.empty() ? "" : "|") + q.get<std::string>(); bus_.setStr("cfg/flap-names", nm); rudTrimMax_ = cfg_["boeing"].value("rudder_trim_deg", 8.0); } else if (s.contains("lever_conf")) leverMap_ = s["lever_conf"].get<std::vector<int>>(); if (s.contains("lever1_alt")) { alt1_ = s["lever1_alt"]["conf"]; alt1Below_ = s["lever1_alt"]["from_clean_below_kt"]; alt1Max_ = s["lever1_alt"]["max_kt"]; }
        for (int& m : suH_) m = 15; if (s.contains("hydraulics")) { static const char* const n[8] = {"aileron_l_in", "aileron_l_out", "aileron_r_in", "aileron_r_out", "elevator_l", "elevator_r", "rudder", "stabiliser"}; for (size_t k = 0; k < 8; k++) if (s["hydraulics"].contains(n[k])) { suH_[k] = 0; for (int h : s["hydraulics"][n[k]]) suH_[k] |= 1 << h; } }
        auto& r = s["rates"]; rAil_ = r["aileron"]; rEl_ = r["elevator"]; rRud_ = r["rudder"]; kRudSep_ = s.value("rudder_separation", 0.007); rStab_ = r["stab"]; rSp_ = r["spoiler"]; rFlap_ = r["flap"]; rSlat_ = r["slat"]; spGnd_ = s["spoiler_ground"]; if (s.contains("buffet_start")) { if (auto& bs = s["buffet_start"]; bs.is_array()) { bufM0_ = bs[0]; bufM1_ = bs[1]; bufOn_ = bs[2]; } else bufOn_ = bs; } blowSp_ = s.value("spoiler_blowdown_kt", 999.0); if (s.contains("spoiler_arm")) for (size_t k = 0; k < ns_; k++) spArm_[k] = s["spoiler_arm"][k]; if (s.contains("spoiler_weight")) for (size_t k = 0; k < ns_; k++) spW_[k] = s["spoiler_weight"][k]; ailMax_ = s["aileron_max"]; elUp_ = s["elevator"][0]; elDn_ = s["elevator"][1]; rudMax_ = s["rudder_max"]; stabLo_ = s["stab"][0]; stabHi_ = s["stab"][1]; stabRef_ = s.value("stab_ref", 0.0);
        rpx_ = lemac_ + 0.25 * mac_; rpz_ = a["ref_z"]; bindBus();
        // what the aircraft has, for displays and app: they draw as many engines, systems, legs and tanks as there are
        bus_.set("cfg/btv", lay_.rops); bus_.setStr("cfg/altn-max", cfg_["limits"].value("altn_max", std::string("310/.82"))); if (cfg_.contains("type")) bus_.setStr("cfg/type", cfg_["type"].get<std::string>());
        for (auto& [k, v] : std::initializer_list<std::pair<const char*, double>>{{"cfg/engines", ne_}, {"cfg/boeing", lay_.boeing}, {"cfg/crew", lay_.crew}, {"cfg/flap-detents", nDet_}, {"cfg/hydraulics", lay_.nh}, {"cfg/hyd-psi", lay_.hydP}, {"cfg/hyd-low-psi", lay_.hydLow}, {"cfg/legs", lay_.legs}, {"cfg/main-axles", cfg_["gear"]["main"].value("axles", 2)}, {"cfg/spoilers", ns_}, {"cfg/trim-tank", lay_.trim}, {"cfg/centre-tank", cfg_["fuel"].value("centre_kg", 1.0) > 1}, {"cfg/family", cfg_.value("family", 350)}, {"cfg/three-spool", deck_.spools == 3}, {"cfg/ac-volt", cfg_.value("systems", json::object()).value("ac_volt", 230.0)}}) bus_.set(k, (double)v);
    }
    bool ok() const { return ok_; }
    bool reset(const InitState&) override;
    void step(double dt) override;
    std::shared_ptr<const void> save() const override;
    bool load(const std::shared_ptr<const void>&) override;
    void setEnvironment(const EnvCallbacks& e) override { env_ = e; applyAtmosphere(); }

private:
    struct Snap; double tank0_[kTanks][2] = {}; void placeFuel(); void tick();
    // A/BRK: turning the selector arms the mode, the push-button arms and disarms it, and braking with the pedals ends it for good
    double abMed_ = 3.0; int thrLimN_ = 0; bool toVls_ = false, dep_ = false; int toConf_ = 0, depConf_ = 0; int abSel_ = -1; bool abWas_ = false; int brakeArm(int sel) { if (sel != abSel_) { bus_.set("controls/autobrake-arm", sel > 0); abSel_ = sel; } const bool now = gear_.autobrakeActive > 0; if (abWas_ && !now && s_.wow && std::max(in_.brakeL, in_.brakeR) > 0.35) bus_.set("controls/autobrake-arm", 0); abWas_ = now; return bus_.get("controls/autobrake-arm") > 0.5 ? sel : 0; }
    template <class F> void nodes(F f) { for (auto& n : sky_) f(n); for (auto& n : fThr_) f(n); for (auto& n : fGear_) f(n); for (auto& n : tank_) f(n); for (auto& t : tankX_) for (auto& n : t) f(n); for (auto& n : pay_) f(n); for (auto& n : lost_) f(n); for (auto& t : lostX_) for (auto& n : t) f(n); }   // what this model writes into JSBSim
    void readInputs();
    void readState(double dt);
    void sampleGround();
    void sampleWind(double dt);
    void applyAtmosphere();
    void pushSurfaces();
    void pushForces(const V3& F, const V3& M);
    void heal() { fdm_->GetPropagate()->InitModel(); fdm_->GetAccelerations()->InitModel(); }                                                             // forgets the earlier steps: an invalid number in there would stay for ever
    void boeingSwitches(LawIn& L);
    void actuators(double dt);
    void highLift(double dt);
    void publish(double dt);
    void bindBus();
    size_t confOf(int lever) const { return (size_t)(lever == 1 && conf1F_ ? alt1_ : leverMap_[(size_t)clamp(lever, 0, (double)leverMap_.size() - 1)]); }   // flap lever -> aerodynamic configuration
    bool trimAir(const InitState&);
    double vmcFactor() const { auto f = [&](double p, double T, double dT, double h) { double tas = 0.2 * std::sqrt(1.4 * 287.053 * T); EngineAmb a{p, T, 0.2, tas, 0.5 * p / (287.053 * T) * tas * tas, h, dT, 0}; return deck_.netThrust(deck_.rating(EngineDeck::TOGA, a), a); }; return clamp(std::sqrt(f(s_.press, s_.T, env_.isa_dev_C, s_.pAlt) / f(101325, 288.15, 0, 0)), 0.6, 1.03); }
    EngineAmb amb() const { return {s_.press, s_.T, s_.mach, s_.tas, s_.qbar, s_.pAlt, env_.isa_dev_C, aiN1_}; }
    Icing ice_; WindSample air_; V3 wakeB_, gustB_; double aiN1_ = 0, autoIce_ = 0, stallA_ = 12, shF_ = 0, shLp_ = 0, crys_[3] = {0, 0, 0}, wkAcc_ = 0, clA_ = 5, wkSweep_ = 0.6, wkStab_[3], wkFin_[2]; void iceStep(double dt); void wakeStep();

    PropertyBus& bus_; EnvCallbacks env_; json cfg_; EngineDeck deck_; Engine eng_[kEng]; Layout lay_; Gear gear_; Damage dmg_; Systems sys_; SpeedModel spd_; WingFlex flex_; Turbulence turb_;
    std::unique_ptr<ControlLaw> law_; std::unique_ptr<Autoflight> af_; std::unique_ptr<FGFDMExec> fdm_; TerrainCallback* ground_ = nullptr; bool ok_ = false, ready_ = false;
    int ne_ = 2, nt_ = 3, suH_[8] = {15, 15, 15, 15, 15, 15, 15, 15}; int fcW_ = 15, fcT_ = 15 /* open shutoff valves of the flight controls in wing and tail, one bit for each hydraulic system */; size_t ns_ = 7; SGPropertyNode_ptr sky_[19], fThr_[kEng], fGear_[6], tank_[kTanks], tankX_[kTanks][2], pay_[2], nCL_, nCD_, lost_[kEng + 3], lostX_[3][3], nWb_, nHl_, nSp_, mAi_, mAo_, mSp_; double blowEl_ = 999, blowAil_ = 999, blowRud_ = 999, spOn_[2][kSpl], frlsT_ = 0; int spHyd_[kSpl] = {1, 0, 1, 0, 1, 0, 1, 0}, deg_ = 0; std::vector<double> vfe_;
    V3 windLp_;   /* mean wind, 3 s behind */ State s_; Surfaces f_; SurfaceCmd cmd_; Inputs in_; Guidance gd_; Speeds v_; LawInfo li_; AfOut ao_; EngineCmd ec_[kEng]; EngineOut eo_[kEng]; GroundPlane gp_[kLegs]; BodyBend bend_; double nzCk_ = 1, eyeX_ = 3.3; bool anyRun() const { for (int k = 0; k < ne_; k++) if (eo_[k].running) return true; return false; } V3 wind_; double turbSev_ = 0;
    bool gearCmd_ = true; double blowSp_ = 999, bufOn_ = 0 /* start of the high-speed buffet as a share of the angle of highest lift; 0: .80 */, bufM0_ = 0.5, bufM1_ = 0.7 /* Mach numbers between which it falls to that from .92 */, kRudSep_ = 0.007, acc_ = 0, mac_, lemac_, rpx_, rpz_, rAil_, rEl_, rRud_, rStab_, rSp_, rFlap_, rSlat_, spGnd_, spArm_[kSpl] = {0.55, 0.7, 0.85, 1, 1.15, 1.3, 1.45, 1.6}, spW_[kSpl] = {1.2, 1.2, 1, 1, 0.95, 0.9, 0.75, 0.7}, ailMax_, elUp_, elDn_, rudMax_, stabLo_, stabHi_, stabRef_ = 0, tasLp_ = 0, buffet_ = 0; std::vector<double> hlSlat_, hlFlap_, ailDroop_, spDroop_;
    // Boeing: flap lever with its own detents. conf stays the index 0..5 of the aerodynamic tables; levEquiv_ is the comparable Airbus position (1 slats, 3 and 4 landing) for code that only needs that
    bool bo_ = false; int nDet_ = 5, det_ = 0, autoSlatTo_ = 0; bool autoSlat_ = false; double manRev_ = 0, altRate_ = 0.2, rudTrimMax_ = 8; std::vector<double> levConf_, levFlap_, levSlat_; std::vector<int> levEquiv_; std::vector<std::array<double, 4>> relief_; std::vector<char> relOn_; Table1 flapK_; void highLiftB(double dt);
    int leverConf_ = 0, conf1F_ = 0; std::vector<int> leverMap_{0, 1, 3, 4, 5}; int alt1_ = 2; double alt1Below_ = 100, alt1Max_ = 210, S_ = 1, flexW_ = 1, wheelR_ = 0.7; double crashT_ = 0, spGndT_ = 0, pldT_ = 0; bool crashed_ = false; std::string crashReason_; Rng rng_; FGPropagate::VehicleState good_; double wetness_ = 0, trackLp_ = 0, turnRate_ = 0;
    std::vector<int> id_; size_t pi_ = 0; bool bind_ = false; int magCount_ = 0;
    void out(const char* n, double v) { if (bind_) id_.push_back(bus_.id(n)); bus_.set(id_[pi_++], v); }
    struct { int pitch, roll, yaw, tla[kEng], m[kEng], flaps, gear, sb, arm, bl, br, park, ab, til, start, paused, wet, degrade; } c_;
};

void JsbFlightModel::bindBus() {
    auto i = [&](const char* n) { return bus_.id(n); };
    c_ = {i("controls/pitch"), i("controls/roll"), i("controls/yaw"), {i("controls/tla-1"), i("controls/tla-2"), i("controls/tla-3"), i("controls/tla-4")}, {i("controls/engine-master-1"), i("controls/engine-master-2"), i("controls/engine-master-3"), i("controls/engine-master-4")}, i("controls/flaps"), i("controls/gear"), i("controls/speedbrake"), i("controls/spoilers-armed"), i("controls/brake-left"), i("controls/brake-right"),
          i("controls/parking-brake"), i("controls/autobrake"), i("controls/tiller"), i("controls/engine-start"), i("sim/paused"), i("env/runway-wet"), i("fbw/degrade")};
}
void JsbFlightModel::readInputs() {
    auto g = [&](int i, double lo, double hi) { double v = bus_.get(i); return std::isfinite(v) ? clamp(v, lo, hi) : 0.0; };
    in_.pitch = clamp(g(c_.pitch, -1, 1) + bus_.get("controls/pitch-2"), -1, 1); in_.roll = clamp(g(c_.roll, -1, 1) + bus_.get("controls/roll-2"), -1, 1); in_.yaw = g(c_.yaw, -1, 1); if (!bo_ && bus_.get("ap/ap1") + bus_.get("ap/ap2") < 0.5 && !(li_.feet > 0 && bus_.get("fbw/trim-help") > 0.5)) in_.yaw = clamp(in_.yaw + bus_.get("controls/rudder-trim-deg") / rudMax_, -1, 1);      /* the rudder trim moves the neutral position of the pedals */ for (int k = 0; k < kEng; k++) { in_.tla[k] = k < ne_ ? g(c_.tla[k], -1, 1) : in_.tla[k - ne_]; in_.master[k] = k < ne_ ? g(c_.m[k], 0, 1) > 0.5 : in_.master[k - ne_]; } in_.flaps = g(c_.flaps, 0, nDet_ - 1); in_.gear = g(c_.gear, 0, 1); in_.speedbrake = g(c_.sb, 0, 1);
    in_.spoilersArmed = g(c_.arm, 0, 1) > 0.5; in_.brakeL = g(c_.bl, 0, 1); in_.brakeR = g(c_.br, 0, 1); in_.parkBrake = g(c_.park, 0, 1) > 0.5; in_.autobrake = (int)g(c_.ab, 0, 3); in_.autobrakeSel = g(c_.ab, 0, 3); in_.tiller = g(c_.til, -1, 1);
    in_.startSel = (int)std::lround(g(c_.start, -1, 3)); in_.pitchTrim = clamp(bus_.get("controls/pitch-trim"), -1, 1); wetness_ = g(c_.wet, 0, 1);
}
void JsbFlightModel::applyAtmosphere() {
    if (!ok_) return; auto atm = std::static_pointer_cast<FGStandardAtmosphere>(fdm_->GetAtmosphere());
    atm->SetTemperatureBias(FGAtmosphere::eCelsius, clamp(env_.isa_dev_C, -60, 50)); atm->SetPressureSL(FGAtmosphere::ePascals, clamp(env_.qnh_hPa, 870, 1085) * 100); s_.p0 = env_.qnh_hPa * 100;
}
void JsbFlightModel::sampleGround() {
    const Rot R(s_.phi, s_.theta, s_.psi);
    for (int i = 0; i < gear_.n; i++) {
        V3 n = R.fwd({-(gear_.leg[i].pos.x - s_.cgx), gear_.leg[i].pos.y - s_.cgy, 0}); double la, lo; geo::move(s_.lat, s_.lon, n.x, n.y, la, lo);
        GroundSample g; if (env_.ground) g = env_.ground(la, lo); if (!std::isfinite(g.elevation_m)) g.elevation_m = gp_[i].elev; if (!(g.nz > 0.3)) { g.nx = g.ny = 0; g.nz = 1; }
        gp_[i].elev = g.elevation_m; gp_[i].up = unit({g.ny, g.nx, -g.nz}); gp_[i].type = g.type;
        GroundPlane& p = gp_[i]; StripSample q; const bool on = env_.rough > 0 && env_.strip && s_.agl < 30 && env_.strip(la, lo, q); p.pn = (la - 46.8) * 111194.9; p.pe = (lo - 8.2) * 111194.9 * 0.68455;
        const double amp = env_.rough * (g.type == 0 ? (on ? 1.0 : 1.6) : g.type == 1 ? 6.0 : 0.0); p.amp = s_.agl > 30 ? amp : lag(p.amp, amp, 1.0 / std::max(3.0, s_.gs), kTick);
        p.lights = on && q.lights; if (p.lights) { p.s = q.s; p.y = q.y; p.cd = std::cos(q.trackDeg * kRad); p.sd = std::sin(q.trackDeg * kRad); p.len = q.len; p.gap = q.gap; p.off = q.off; p.lh = q.h; }
    }
    GroundSample g; if (env_.ground) g = env_.ground(s_.lat, s_.lon); if (std::isfinite(g.elevation_m)) s_.groundElev = g.elevation_m; s_.groundType = g.type; ground_->elevM = s_.groundElev;
}
void JsbFlightModel::sampleWind(double dt) {
    WindSample w; if (env_.wind) w = env_.wind(s_.lat, s_.lon, s_.alt); if (!std::isfinite(w.e + w.n + w.u + w.turb)) w = {};
    double lim = 120; V3 t{clamp(w.n, -lim, lim), clamp(w.e, -lim, lim), -clamp(w.u, -30, 30)}; wind_ = dt > 0 ? V3{lag(wind_.x, t.x, 0.25, dt), lag(wind_.y, t.y, 0.25, dt), lag(wind_.z, t.z, 0.25, dt)} : t; turbSev_ = clamp(w.turb, 0, 1.5);
    if (dt > 0) turb_.step(dt, turbSev_, s_.agl, s_.tas); double c = std::cos(s_.psi), sn = std::sin(s_.psi); double k = smooth(s_.agl, 0, 12);
    s_.windNed = wind_ + V3{c * turb_.u() - sn * turb_.v(), sn * turb_.u() + c * turb_.v(), k * turb_.w()};
    air_ = w; if (w.vortex && env_.vortex) { wakeStep(); s_.windNed += Rot(s_.phi, s_.theta, s_.psi).fwd(wakeB_); } else wakeB_ = gustB_ = {};
    fdm_->GetWinds()->SetWindNED(s_.windNed.x / kFt, s_.windNed.y / kFt, s_.windNed.z / kFt); const double on = s_.agl > 8 ? 1 : 0; sky_[16]->setDoubleValue(on * turb_.pG + gustB_.x); sky_[17]->setDoubleValue(on * turb_.qG + gustB_.y); sky_[18]->setDoubleValue(on * turb_.rG + gustB_.z);
    // windshear as the aircraft feels it: energy lost through wind that turns into a tailwind and through sinking air, averaged over a few seconds (F-factor, NASA / FAA)
    if (dt > 0) { const double ct = std::cos(s_.track), st = std::sin(s_.track), wa = s_.windNed.x * ct + s_.windNed.y * st; if (s_.gs < 20) shLp_ = wa; const double d = (wa - shLp_) / 3.5; shLp_ = lag(shLp_, wa, 3.5, dt); shF_ = lag(shF_, d / kG + s_.windNed.z / std::max(s_.tas, 50.0), 1.0, dt); } else { shLp_ = s_.windNed.x * std::cos(s_.psi) + s_.windNed.y * std::sin(s_.psi); shF_ = 0; }
}
void JsbFlightModel::wakeStep() {                                                                                                                         // the vortices are smaller than the aircraft: ask for the wind along the wing and at the tail
    const Rot R(s_.phi, s_.theta, s_.psi); auto at = [&](double x, double y, double z) { V3 n = R.fwd({-(x - s_.cgx), y - s_.cgy, -(z - s_.cgz)}); double la, lo; geo::move(s_.lat, s_.lon, n.x, n.y, la, lo); const WindSample a = env_.vortex(la, lo, s_.alt - n.z); return R.inv({a.n, a.e, -a.u}); };
    V3 m; double sw = 0, sp = 0, sy = 0; const double h = 0.5 * turb_.span, x0 = lemac_ + 0.25 * mac_; for (int i = -5; i <= 5; i++) { const double y = i / 5.5 * h, c = std::sqrt(1 - sq(y / h)); const V3 v = at(x0 + (std::fabs(y) - 0.42 * h) * wkSweep_, y, 0); m += v * c; sw += c; sp -= v.z * y * c; sy += y * y * c; }
    m = m * (1 / sw); V3 t = (at(wkStab_[0], -wkStab_[1], wkStab_[2]) + at(wkStab_[0], wkStab_[1], wkStab_[2])) * 0.5; const V3 fn = at(wkFin_[0], 0, wkFin_[1]); const double lt = wkStab_[0] - x0, lf = wkFin_[0] - x0; wakeB_ = m; gustB_ = {clamp(sp / sy, -1.5, 1.5), clamp(-(t.z - m.z) / lt, -0.5, 0.5), clamp((fn.y - m.y) / lf, -0.5, 0.5)};
}
void JsbFlightModel::iceStep(double dt) {
    autoIce_ = ice_.detected > 0 && !s_.wow ? 130 : std::max(0.0, autoIce_ - dt); auto set = [&](const char* n) { const double v = bus_.get(n); return v > 0.5 || (v > 0.1 && autoIce_ > 0); }; bus_.set("sys/ice/auto-on", autoIce_ > 0);      // selector at AUTO (777, 787: .25): on with the first ice, off about two minutes after the last
    bool eh[kEng] = {}; int nh = 0; for (int k = 0; k < ne_; k++) nh += eh[k] = set(kAiEng[k]) && eo_[k].running; const bool sel = set("controls/anti-ice-wing"), wh = sel && !dmg_.f.wingAiOff && !s_.wow && sys_.out.duct[0] > 12 && sys_.out.duct[1] > 12;
    const double cmd = bus_.get("fail/ice"); if (cmd < 0.5) wkAcc_ = 0; ice_.force = cmd > 0.5 && wkAcc_ < 25 ? 0.25 : 0; wkAcc_ += ice_.force * dt; ice_.dent = 1.2 * dmg_.dents();
    ice_.step(dt, s_, {air_.lwc, air_.mvd, air_.iwc}, wh, eh, eo_, eng_, rng_); aiN1_ = lag(aiN1_, 0.006 * nh / ne_ + 0.009 * wh, 2, dt);
    // probes: heated as soon as an engine runs; without heat they freeze shut, and dense ice crystals can overpower the heat for a while (Air France 447)
    Faults& f = dmg_.f; const bool heat = (sys_.out.acPower || sys_.emer) && (anyRun() || bus_.get("controls/ovhd/probe-heat") > 0.5); const double g = Icing::growth(s_.T < 233 ? 0 : air_.lwc, air_.mvd, s_.tas, s_.T, s_.rho, 0.006);
    for (int k = 0; k < 3; k++) { const double lim = 5.5 + 0.8 * k; if (!heat && g > 0.002) crys_[k] += dt / 40; else if (heat && air_.iwc > lim && s_.T < 238) crys_[k] += dt / 25; else crys_[k] -= dt / (heat ? 35 : 400); crys_[k] = clamp(crys_[k], 0, 1.6); if (dmg_.ash.pit[k] >= 1) { if (f.icePitot[k] < 0.05) f.icePitot[k] = 0.06; continue; } if (bus_.get(k ? "fail/pitot-all" : "fail/pitot-1") > 0.5 || bus_.get("fail/pitot-all") > 0.5) continue; if (crys_[k] >= 1 && f.icePitot[k] < 0.05) f.icePitot[k] = 0.06; else if (crys_[k] <= 0) f.icePitot[k] = 0; }
}
void JsbFlightModel::readState(double dt) {
    auto P = fdm_->GetPropagate(); auto A = fdm_->GetAuxiliary(); auto X = fdm_->GetAccelerations(); auto T = fdm_->GetAtmosphere(); auto M = fdm_->GetMassBalance();
    s_.lat = P->GetGeodLatitudeDeg(); s_.lon = P->GetLongitudeDeg(); s_.alt = P->GetGeodeticAltitude() * kFt; s_.phi = P->GetEuler(1); s_.theta = P->GetEuler(2); s_.psi = P->GetEuler(3); s_.p = P->GetPQR(1); s_.q = P->GetPQR(2); s_.r = P->GetPQR(3);
    s_.uvw = {P->GetUVW(1) * kFt, P->GetUVW(2) * kFt, P->GetUVW(3) * kFt}; s_.vNed = {P->GetVel(1) * kFt, P->GetVel(2) * kFt, P->GetVel(3) * kFt}; auto& pd = X->GetPQRdot(); s_.pdot = pd(1); s_.qdot = pd(2); s_.rdot = pd(3);
    auto& ab = X->GetBodyAccel(); s_.aBody = {ab(1) * kFt, ab(2) * kFt, ab(3) * kFt}; s_.nx = s_.aBody.x / kG; s_.ny = s_.aBody.y / kG; s_.nz = -s_.aBody.z / kG;
    s_.tas = A->GetVt() * kFt; s_.alpha = s_.tas > 8 ? A->Getalpha() : 0; s_.beta = s_.tas > 8 ? A->Getbeta() : 0; s_.mach = A->GetMach(); s_.qbar = A->Getqbar() * 47.880259; s_.cas = A->GetVcalibratedKTS() * kKt; if (!std::isfinite(s_.cas)) s_.cas = 0;
    { double sl = std::sin(s_.lat * kRad), Re = 6371000 + s_.alt; s_.gEff = (9.780327 * (1 + 0.0053024 * sl * sl) * (1 - 3.14e-7 * s_.alt) - (s_.vNed.x * s_.vNed.x + s_.vNed.y * s_.vNed.y) / Re - 2 * 7.292115e-5 * std::cos(s_.lat * kRad) * s_.vNed.y) / kG; }
    s_.nzS = s_.nz * std::cos(s_.alpha) + s_.nx * std::sin(s_.alpha); s_.gs = std::hypot(s_.vNed.x, s_.vNed.y); s_.vs = -s_.vNed.z; if (s_.gs > 0.5) s_.track = std::atan2(s_.vNed.y, s_.vNed.x); else s_.track = s_.psi; s_.gamma = std::atan2(s_.vs, std::max(s_.gs, 1.0));
    s_.T = T->GetTemperature() / 1.8; s_.press = T->GetPressure() * 47.880259; s_.rho = T->GetDensity() * 515.378818; s_.soundSpeed = T->GetSoundSpeed() * kFt; s_.tat = s_.T * (1 + 0.2 * s_.mach * s_.mach); s_.pAlt = pressureAlt(s_.press);
    s_.mass = M->GetMass() * 14.59390294; s_.cgx = M->GetXYZcg(1) * 0.0254; s_.cgy = M->GetXYZcg(2) * 0.0254; s_.cgz = M->GetXYZcg(3) * 0.0254; s_.cgPct = (s_.cgx - lemac_) / mac_ * 100; auto& J = M->GetJ(); s_.Ixx = J(1, 1) * 1.3558179; s_.Iyy = J(2, 2) * 1.3558179; s_.Izz = J(3, 3) * 1.3558179;
    s_.cl = nCL_->getDoubleValue(); s_.cd = nCD_->getDoubleValue(); s_.agl = s_.alt - s_.groundElev;
    const Rot R(s_.phi, s_.theta, s_.psi); double hm = 0; for (int i = 1; i < 3; i++) { const auto& l = gear_.leg[i]; hm += 0.5 * (s_.alt - R.fwd({-(l.pos.x - s_.cgx), l.pos.y - s_.cgy, -(l.pos.z - s_.cgz)}).z - wheelR_ - gp_[i].elev); } s_.ra = hm;
    if (dt > 0) {
        // Acceleration along the flight path, from the inertial sensors, so that gusts do not disturb it. In flight it counts in the air mass (mean wind): a turn in a steady wind changes
        // the ground speed by twice the wind and the airspeed not at all, and the autothrust, the speed trend and the energy warnings need the airspeed. Changes of the wind itself (shear) are not in it: they show up as a speed error, as in the aircraft. On the ground: along the runway.
        const V3 wm{wind_.x, wind_.y, 0}; if (s_.wow || norm(windLp_ - wm) > 40) windLp_ = wm; windLp_ += (wm - windLp_) * std::min(dt / 3, 1.0); const bool air = !s_.wow && s_.tas > 30; const V3 va = air ? s_.vNed - windLp_ : s_.vNed;
        s_.uvwA = R.inv(s_.vNed - windLp_); s_.gamA = air ? std::asin(clamp(s_.vs / std::max(norm(va), 30.0), -1, 1)) : s_.gamma;
        double v = std::max(norm(va), 1.0), acc = (dot(R.inv(va), s_.aBody) - kG * s_.vs) / v; s_.vdot = lag(s_.vdot, norm(s_.vNed) > 1 ? acc : 0, 0.35, dt); s_.energyRate = lag(s_.energyRate, s_.vs / std::max(s_.tas, 40.0) + s_.vdot / kG, 0.4, dt);
        if (s_.wow) { s_.wowTime += dt; s_.airTime = 0; } else { s_.airTime += dt; s_.wowTime = 0; }
        double tr = s_.gs > 5 ? wrap180((s_.track - trackLp_) * kDeg) / dt * 1.0 : s_.r * kDeg; trackLp_ = s_.track; turnRate_ = lag(turnRate_, clamp(tr, -30, 30), 0.5, dt);
    } else { windLp_ = {wind_.x, wind_.y, 0}; const V3 va = s_.vNed - windLp_; s_.uvwA = R.inv(va); s_.gamA = s_.wow || norm(va) < 30 ? s_.gamma : std::asin(clamp(s_.vs / norm(va), -1, 1)); s_.vdot = 0; s_.energyRate = std::sin(s_.gamma); trackLp_ = s_.track; turnRate_ = 0; }
}
void JsbFlightModel::highLiftB(double dt) {
    const double kt = s_.cas / kKt; const Faults& F0 = dmg_.f; det_ = (int)std::lround(in_.flaps); leverConf_ = levEquiv_[(size_t)det_]; int eff = det_;
    // load relief: too fast for the selected flaps they run back to the next position, and out again a few knots slower
    for (size_t k = 0; k < relief_.size(); k++) { const auto& r = relief_[k]; const bool here = det_ == (int)r[0] && !s_.wow && sys_.out.acPower; relOn_[k] = here && kt > (relOn_[k] ? r[3] : r[2]); if (relOn_[k]) eff = std::min(eff, (int)r[1]); } dmg_.f.frls = eff != det_;
    double fT = levFlap_[(size_t)eff], sT = levSlat_[(size_t)eff];
    // autoslats (737): close to the stall the slats run from the middle to the full position by themselves
    if (autoSlatTo_ > 0) { const double al = s_.alpha * kDeg; autoSlat_ = det_ > 0 && det_ <= autoSlatTo_ && !s_.wow && al > li_.alphaWarnDeg - (autoSlat_ ? 3.5 : 1.2); if (autoSlat_) sT = levSlat_.back(); }
    auto drive = [&](int h) { return h < 0 ? sys_.out.ac[1] : sys_.out.hyd.on(h); }; const Faults& F = F0; double vf = F.flapJam ? 0 : 0.5 * (drive(lay_.flapH[0]) + drive(lay_.flapH[1])), vs = F.slatJam ? 0 : 0.5 * (drive(lay_.slatH[0]) + drive(lay_.slatH[1]));
    const bool sep = sys_.boFamily() == 757 || sys_.boFamily() == 767, te = bus_.get("controls/alt-flaps-arm") > 0.5, le = sep ? bus_.get("b/x/altn-le") > 0.5 : te;      // 757, 767: a switch each for the flaps (TE) and the slats (LE)
    if (te || le) {                                                        // alternate drive: electric motors, slowly, moved by the alternate switch and not by the lever; the slats go out fully and stay
        const double sw = clamp(bus_.get("controls/alt-flaps"), -1, 1); const bool pw = sys_.out.ac[0] || sys_.out.ac[1]; if (te) { fT = sw > 0.5 ? levFlap_.back() : sw < -0.5 ? 0 : f_.flap; vf = F.flapJam || !pw ? 0 : altRate_; } if (le) { sT = sw > 0.5 || f_.flap > 0.5 ? levSlat_.back() : f_.slat; vs = F.slatJam || !pw ? 0 : 0.5; }
    }
    f_.slat = seek(f_.slat, sT, rSlat_ * vs, dt); f_.flap = seek(f_.flap, fT, rFlap_ * (flapK_.empty() ? 1.0 : flapK_(f_.flap + (fT > f_.flap ? 0.02 : -0.02))) * vf, dt); const double sl = clamp(f_.slat / std::max(hlSlat_[1], 0.1), 0, 1); double cf = 0;
    for (size_t i = 1; i <= 5; i++) cf += clamp((f_.flap - hlFlap_[i - 1]) / std::max(hlFlap_[i] - hlFlap_[i - 1], 0.01), 0, 1); double c = cf <= 1 ? (hlFlap_[1] > 0.05 ? 0.4 * cf + 0.6 * sl : sl) : 1 + (cf - 1) * sl; if (autoSlat_ && f_.slat > hlSlat_[1] + 1) c = std::min(5.0, c + 0.35 * clamp((f_.slat - hlSlat_[1]) / std::max(levSlat_.back() - hlSlat_[1], 1.0), 0, 1));
    f_.conf = c; const int k = std::min(4, (int)c); f_.ailDroop = lerp(ailDroop_[(size_t)k], ailDroop_[(size_t)k + 1], c - k); f_.spDroop = lerp(spDroop_[(size_t)k], spDroop_[(size_t)k + 1], c - k); f_.droop = clamp(f_.slat, 0, 30);
}
void JsbFlightModel::highLift(double dt) {
    if (bo_) { highLiftB(dt); return; }
    int lv = (int)std::lround(in_.flaps); double kt = s_.cas / kKt;
    if (lv == 1) { if (leverConf_ == 0) conf1F_ = kt < alt1Below_; else if (leverConf_ >= 2) conf1F_ = kt < alt1Max_; if (conf1F_ && kt > alt1Max_) conf1F_ = 0; }
    leverConf_ = lv; size_t t = confOf(lv); Faults& F = dmg_.f;
    // flap load relief: above VFE + 2.5 kt the flaps run back one step, and out again below VFE - 2.5 kt
    if (!s_.wow && t >= 3 && sys_.out.acPower && deg_ < 2) { if (kt > vfe_[t] + 2.5) frlsT_ += dt; else if (kt < vfe_[t] - 2.5) frlsT_ = 0; F.frls = frlsT_ > 0.5 || (F.frls && kt > vfe_[t] - 2.5); } else { F.frls = false; frlsT_ = 0; } if (F.frls) t--;
    // two motors per drive: flaps green + yellow, slats green + electric; one motor = half speed, a jam or a big asymmetry locks the wing-tip brakes
    auto drive = [&](int h) { return h < 0 ? sys_.out.ac[1] : sys_.out.hyd.on(h); }; const bool c1 = !F.rst[0][R_SFCC], c2 = !F.rst[1][R_SFCC]; const double vf = F.flapJam ? 0 : 0.5 * ((drive(lay_.flapH[0]) && c1) + (drive(lay_.flapH[1]) && c2)), vs = F.slatJam ? 0 : 0.5 * ((drive(lay_.slatH[0]) && c1 && !F.rst[0][R_SLAT]) + (drive(lay_.slatH[1]) && c2 && !F.rst[1][R_SLAT]));     // each computer drives one motor
    f_.slat = seek(f_.slat, hlSlat_[t], rSlat_ * vs, dt); f_.flap = seek(f_.flap, hlFlap_[t], rFlap_ * vf, dt); double c = 0;
    if (f_.flap < 0.01) c = clamp(f_.slat / hlSlat_[1], 0, 1); else { c = 1; for (int i = 2; i <= 5; i++) c += clamp((f_.flap - hlFlap_[(size_t)i - 1]) / (hlFlap_[(size_t)i] - hlFlap_[(size_t)i - 1]), 0, 1); c = std::min(c, 1 + 4 * clamp(f_.slat / hlSlat_[1], 0, 1)); }
    f_.conf = c; int k = std::min(4, (int)c); f_.ailDroop = lerp(ailDroop_[(size_t)k], ailDroop_[(size_t)k + 1], c - k); f_.spDroop = lerp(spDroop_[(size_t)k], spDroop_[(size_t)k + 1], c - k); f_.droop = clamp(f_.slat, 0, 25);
}
// Boeing: trim motors, yaw dampers and thrust asymmetry compensation as their switches leave them
void JsbFlightModel::boeingSwitches(LawIn& L) {
    const int fam = sys_.boFamily(); auto on = [&](const char* n) { return bus_.get(n) > 0.5; }; L.tacOn = !on("b/x/tac-off"); L.stallOff = on("b/stall-warn-off"); L.stabRate = L.ydGain = 1; L.cutOvrd = (fam == 737 && on("b/x/stab-trim-ovrd")) || (fam == 727 && on("b/x/stab-brake-release"));
    struct M { const char* sw; int h; };      // two motors turn the screw jack of the stabiliser, each with its own cutout switch and supply (h: hydraulic system, -1: electric): with one of them it moves at half speed
    static const M m4[2] = {{"controls/stab-cutout", 1}, {"b/x/stab-cutout-3", 2}}, m5[2] = {{"controls/stab-cutout", 1}, {"b/x/stab-cutout-l", 0}}, m7[2] = {{"controls/stab-cutout", 1}, {"b/x/stab-cutout-r", 2}}, m8[2] = {{"controls/stab-cutout", -1}, {"b/x/stab-cutout-r", -1}};
    if (const M* m = fam == 747 ? m4 : fam == 757 || fam == 767 ? m5 : fam == 777 ? m7 : fam == 787 ? m8 : nullptr) { int n = 0; for (int k = 0; k < 2; k++) n += !on(m[k].sw) && (m[k].h < 0 ? sys_.out.acPower || sys_.emer : sys_.out.hyd.on(m[k].h)); L.stabCut = n == 0; L.stabRate = 0.5 * n; bus_.set("b/x/stab-trim-slow", n == 1 && !(s_.wow && s_.gs < 1)); }
    if (fam > 737) { static const char* const w[2][4] = {{"b/x/fc-valve-wing-l-off", "b/x/fc-valve-wing-c-off", "b/x/fc-valve-wing-r-off", nullptr}, {"b/x/fc-valve-wing-1-off", "b/x/fc-valve-wing-2-off", "b/x/fc-valve-wing-3-off", "b/x/fc-valve-wing-4-off"}}, * const t[2][4] = {{"b/x/fc-valve-tail-l-off", "b/x/fc-valve-tail-c-off", "b/x/fc-valve-tail-r-off", nullptr}, {"b/x/fc-valve-tail-1-off", "b/x/fc-valve-tail-2-off", "b/x/fc-valve-tail-3-off", "b/x/fc-valve-tail-4-off"}}; const int f4 = fam == 747; fcW_ = fcT_ = 15; for (int h = 0; h < 3 + f4; h++) { if (on(w[f4][h])) fcW_ &= ~(1 << h); if (on(t[f4][h])) fcT_ &= ~(1 << h); } }
    if (fam == 727 || fam == 747 || fam == 757 || fam == 767) { const int n = !on("controls/yaw-damper-off") + !on(fam <= 747 ? "b/x/yaw-damper-lwr-off" : "b/x/yaw-damper-r-off"); L.yd = n > 0 && sys_.out.hyd.any() && sys_.out.acPower; L.ydGain = 0.5 * n; }      // two yaw dampers, each with half of the authority
}
void JsbFlightModel::actuators(double dt) {
    double q = 1.0; const Faults& D = dmg_.f; const double kc = s_.cas / kKt; auto blow = [&](double mx, double v0) { return kc > v0 ? mx * v0 * v0 / (kc * kc) : mx; }; const double elU = blow(elUp_, blowEl_), elD = blow(elDn_, blowEl_ + 60), aiM = blow(ailMax_, blowAil_), ruM = blow(rudMax_, blowRud_), spM = blow(spGnd_, blowSp_);   // the air load on the hinge grows with the dynamic pressure until the actuator stalls
    auto act = [&](double& x, double c, double lo, double hi, double rate, double tau) { double t = clamp(std::isfinite(c) ? c : x, lo, hi); x += clamp((t - x) / tau, -rate * q, rate * q) * dt; };
    static const char* const lk[kHyd] = {"controls/ovhd/leak-g", "controls/ovhd/leak-y", "controls/ovhd/leak-b", "controls/ovhd/leak-4"}; bool hy[kHyd]; for (int h = 0; h < kHyd; h++) hy[h] = sys_.out.hyd.on(h) && !(s_.wow && !lay_.ehas && bus_.get(lk[h]) > 0.5);     /* leak measurement valves (ground): that system no longer reaches the primary flight controls */ bool hs[kHyd]; for (int h = 0; h < kHyd; h++) hs[h] = hy[h]; const bool f7 = bo_ && sys_.boFamily() == 727; bool hE[3] = {}, hR[3] = {}; static const char* const eo[2] = {"b/fc/elev-a-off", "b/fc/elev-b-off"}, * const ro[2] = {"b/fc/rud-a-off", "b/fc/rud-b-off"};      /* 727: ailerons, elevators and rudders have switches of their own for each system */ if (bo_) { static const char* const fo[2] = {"b/fc/a-off", "b/fc/b-off"}, * const so[2] = {"b/fc/spl-a-off", "b/fc/spl-b-off"}; if (f7) for (int h = 0; h < 3; h++) { hE[h] = hy[h] && (h > 1 || bus_.get(eo[h]) < 0.5); hR[h] = hy[h] && (h > 1 || bus_.get(ro[h]) < 0.5); } for (int h = 0; h < 2; h++) { hs[h] = hy[h] && bus_.get(so[h]) < 0.5; hy[h] = hy[h] && bus_.get(fo[h]) < 0.5; } }     /* 737, 727: shutoff valves of the flight controls and of the spoilers */ bool ht[kHyd]; for (int h = 0; h < kHyd; h++) { ht[h] = hy[h] && (fcT_ >> h & 1); hy[h] = hy[h] && (fcW_ >> h & 1); hs[h] = hs[h] && hy[h]; }     /* the other Boeings: valves of the wing and of the tail for each system (ground tests) */ q = hE[0] || hE[1] || hR[0] || hR[1] || hR[2] || hy[0] || hy[1] || hy[2] || hy[3] || ht[0] || ht[1] || ht[2] || ht[3] ? 1 : bo_ && manRev_ > 0 ? 0.35 : !lay_.ehas ? (s_.tas > 60 && sys_.out.hyd.best() > 400 ? 0.25 : 0) : sys_.out.acPower ? 0.6 : sys_.emer ? 0.45 : 0;             // two hydraulic and two electric circuits: without hydraulics the electro-hydrostatic actuators keep the surfaces alive, slower
    // surfaces with hydraulic actuators only: when all the systems of a surface are lost it trails in the wind, damped; the screw jack of the stabiliser holds where it is
    const int up = hy[0] | hy[1] << 1 | hy[2] << 2 | hy[3] << 3; const int upT = ht[0] | ht[1] << 1 | ht[2] << 2 | ht[3] << 3; const int upE = f7 ? hE[0] | hE[1] << 1 : upT, upR = f7 ? hR[0] | hR[1] << 1 | hR[2] << 2 : upT; const double rudK = !f7 ? 1 : 0.5 * (hR[0] || hR[2]) + 0.5 * hR[1];      /* 727: two rudders, the lower one on system A or standby, the upper one on B; with one of them trailing half the effect is left */ const double qAll = q; auto sur = [&](int k, double& x, double c, double lo, double hi, double rate, double tau) { const bool dead = !lay_.ehas && !(suH_[k] & (k < 4 ? up : k < 6 ? upE : k == 6 ? upR : f7 ? 15 : upT)); if (dead && manRev_ > 0 && k < 6) { q = 0.35; act(x, c * manRev_, lo, hi, rate, 0.12); q = qAll; return; }      /* 737, 727: cables and tabs still move ailerons and elevators, heavily */ q = !dead ? qAll : k == 7 ? 0 : s_.tas > 40 ? 0.3 : 0; act(x, dead && k < 7 ? 0 : c, lo, hi, rate, tau); q = qAll; };
    sur(0, f_.ailLI, cmd_.ailLI, -aiM, aiM, rAil_, 0.045); sur(1, f_.ailLO, cmd_.ailLO, -aiM, aiM, rAil_, 0.045); sur(2, f_.ailRI, cmd_.ailRI, -aiM, aiM, rAil_, 0.045); sur(3, f_.ailRO, cmd_.ailRO, -aiM, aiM, rAil_, 0.045);
    sur(4, f_.elevL, cmd_.elev, -elU, elD, rEl_, 0.045); sur(5, f_.elevR, cmd_.elev, -elU, elD, rEl_, 0.045); sur(6, f_.rudder, cmd_.rudder * (rudK > 0 ? rudK : 1), -ruM, ruM, rRud_, 0.05); sur(7, f_.stab, cmd_.stab, stabLo_, stabHi_, rStab_, 0.3);
    // ground spoilers
    bool idle = in_.tlaMax() < 0.03, rev = in_.tlaMin() < -0.02, wm = s_.wowL && s_.wowR; double kt = s_.uvw.x / kKt;
    if (!f_.gndSpoilers) { if (((in_.spoilersArmed || rev) && idle && wm && (kt > 72 || (rev && kt > 30)))) f_.gndSpoilers = true; spGndT_ = 0; }
    else { if (!idle || (!in_.spoilersArmed && !rev) || (in_.speedbrake > 0.02 && kt < 20)) f_.gndSpoilers = false; if (!s_.wow) { spGndT_ += dt; if (spGndT_ > 3 || s_.ra > 3) f_.gndSpoilers = false; } else spGndT_ = 0; }
    const bool pld = !bo_ && in_.spoilersArmed && idle && !f_.gndSpoilers && kt > 72 && (s_.wowL || s_.wowR || (pldT_ > 0 && s_.ra < 1.5)); pldT_ = s_.wowL || s_.wowR ? 3.0 : std::max(0.0, pldT_ - dt);   // phased lift dumping (Airbus): first main gear on the ground; Boeing: nothing moves before both are down (777, GCAA report on A6-EMW, 1.6)
    for (size_t i = 0; i < ns_; i++) { double l = std::max(cmd_.spL[i], f_.spDroop), r = std::max(cmd_.spR[i], f_.spDroop); if (cmd_.spL[i] <= 0.01) l = f_.spDroop; if (cmd_.spR[i] <= 0.01) r = f_.spDroop; if (f_.gndSpoilers) l = r = spGnd_; else if (pld) l = std::max(l, 12.0), r = std::max(r, 12.0); if (!hs[spHyd_[i]] || !D.sp[0][i] || D.spOff[i]) l = 0; if (!hs[spHyd_[i]] || !D.sp[1][i] || D.spOff[i]) r = 0; const double q0 = q; if (!hs[spHyd_[i]]) q = s_.tas > 40 ? 0.4 : 0; act(f_.spL[i], std::min(l, spM), -15, spGnd_, rSp_, 0.06); act(f_.spR[i], std::min(r, spM), -15, spGnd_, rSp_, 0.06); q = q0; }   // without pressure the air pushes them down
}
void JsbFlightModel::pushSurfaces() {
    const Faults& D = dmg_.f; double sl = 0, sd = 0, sr = 0; const double mx = std::sin(spGnd_ * kRad), sw = (double)ns_;                 // panel effectiveness weights (area x local chord loading)
    for (size_t i = 0; i < ns_; i++) { double a = std::sin(std::max(0.0, f_.spL[i]) * kRad) / mx, b = std::sin(std::max(0.0, f_.spR[i]) * kRad) / mx, w = spW_[i] / sw; if (!D.sp[0][i]) a = 0; if (!D.sp[1][i]) b = 0; sl += 0.5 * w * (std::pow(a, 0.85) + std::pow(b, 0.85)); sd += 0.5 * w * (std::pow(a, 1.35) + std::pow(b, 1.35)); sr += w * (std::pow(b, 0.9) - std::pow(a, 0.9)) * spArm_[i]; }
    const double li = D.ailIn[0] ? f_.ailLI : 0, lo = D.ailOut[0] ? f_.ailLO : 0, ri = D.ailIn[1] ? f_.ailRI : 0, ro = D.ailOut[1] ? f_.ailRO : 0, eL = D.elev[0] ? f_.elevL : 0, eR = D.elev[1] ? f_.elevR : 0, st = f_.stab * 0.5 * (D.stab[0] + D.stab[1]);
    double in = 0.5 * (li - ri), ou = 0.5 * (lo - ro), sym = 0.25 * (li + ri + lo + ro) - f_.ailDroop, ru = D.rudder ? f_.rudder : 0; double re = ru - sgn(ru) * kRudSep_ * std::max(0.0, std::fabs(ru) - 14) * std::max(0.0, std::fabs(ru) - 14);
    auto set = [&](int i, double v) { sky_[i]->setDoubleValue(v); };
    set(0, f_.conf); set(1, st - stabRef_);   /* the coefficients belong to this setting; a lost tailplane also takes away the download it carried there */ set(2, 0.5 * (eL + eR)); set(3, in); set(4, ou); set(5, sym); set(6, std::fabs(in) + std::fabs(ou)); set(7, ru); set(8, re); set(9, sl); set(10, sd); set(11, sr);
    double gd = 0; const double gw = 2.0 / (gear_.n - 1); for (int i = 0; i < gear_.n; i++) gd += (i ? 0.40 * gw : 0.20) * gear_.leg[i].ext + (i ? 0.05 * gw : 0.04) * gear_.leg[i].door; set(12, gd); set(13, st - stabRef_ - 0.24 * (eL + eR));
    // wing drop once the stall is well developed: slow random asymmetry, zero in attached flow
    int ci = (int)std::lround(clamp(f_.conf, 0, 5)); double as = ci == 0 ? spd_.maxM(s_.mach) + 0.6 : spd_.alphaStall[(size_t)ci], ex = smooth(s_.alpha * kDeg, as + 0.5, as + 5);
    stallA_ = as; const double il = ice_.stallLoss(); if (il > 0) ex = smooth(s_.alpha * kDeg, as - il + 0.5, as - il + 5); double asym = ex > 0 ? ex * 0.018 * std::sin(1.7 * s_.t + 1.3 * std::sin(0.61 * s_.t)) : 0; set(14, asym + (D.damaged ? dmg_.tailRoll(f_) : 0)); set(15, -0.15 * asym);
    double on = ci == 0 ? spd_.maxM(s_.mach) * lerp(0.92, bufOn_ > 0 ? bufOn_ : 0.80, clamp((s_.mach - bufM0_) / (bufM1_ - bufM0_), 0, 1)) : spd_.alphaMax[(size_t)ci] * 0.97; if (il > 0) on = std::min(on, as - il - 1.5); buffet_ = lag(buffet_, s_.tas > 50 ? std::max(smooth(s_.alpha * kDeg, on, on + 3.5), std::max(0.35 * smooth(sd, 0.12, 0.5) * (s_.wow ? 0.3 : 1), smooth(s_.mach, 0.90, 0.95))) : 0, 0.15, kSub);
}
void JsbFlightModel::pushForces(const V3& F, const V3& M) {                                                                                                  // gear loads about the cg -> JSBSim force at AERORP + pure moment
    V3 arm{-(rpx_ - s_.cgx), 0 - s_.cgy, -(rpz_ - s_.cgz)}, m = M - cross(arm, F); const double v[6] = {F.x / kLbf, F.y / kLbf, F.z / kLbf, m.x / 1.3558179, m.y / 1.3558179, m.z / 1.3558179}; for (int i = 0; i < 6; i++) fGear_[i]->setDoubleValue(v[i]);
    for (int i = 0; i < ne_; i++) fThr_[i]->setDoubleValue(eo_[i].thrust / kLbf);
}
bool JsbFlightModel::trimAir(const InitState& n) {                                                                                                           // Newton on alpha, stabiliser, thrust for steady level flight
    auto ic = fdm_->GetIC(); double x[3] = {5 * kRad, 1.0, 0.5 / ne_ * s_.mass * kG / 9}; const double st[3] = {0.002, 0.1, 4000}; pushForces({}, {});
    auto eval = [&](const double* y, double* r) {
        f_.stab = y[1]; f_.elevL = f_.elevR = 0; pushSurfaces(); for (int i = 0; i < ne_; i++) { eo_[i].thrust = y[2]; fThr_[i]->setDoubleValue(y[2] / kLbf); }
        ic->SetGeodLatitudeDegIC(n.latDeg); ic->SetLongitudeDegIC(n.lonDeg); ic->SetAltitudeASLFtIC(n.altM / kFt); ic->SetPsiDegIC(n.hdgTrueDeg); ic->SetPhiDegIC(0); ic->SetVcalibratedKtsIC(clamp(n.iasKt, 60, 480)); ic->SetFlightPathAngleDegIC(0); ic->SetAlphaRadIC(y[0]); fdm_->RunIC(); readState(0);
        const auto f = fdm_->GetAccelerations()->GetForces(); const auto m = fdm_->GetAccelerations()->GetMoments(); double W = s_.mass * kG, ct = std::cos(s_.theta), sn = std::sin(s_.theta); r[0] = (f(1) * kLbf - W * sn) / W; r[1] = (f(3) * kLbf + W * ct) / W; r[2] = m(2) * 1.3558179 / (W * mac_);
    };
    double r[3]; eval(x, r);
    for (int it = 0; it < 25; it++) {
        double J[3][4]; for (int k = 0; k < 3; k++) { double y[3] = {x[0], x[1], x[2]}, q[3]; y[k] += st[k]; eval(y, q); for (int i = 0; i < 3; i++) J[i][k] = (q[i] - r[i]) / st[k]; } for (int i = 0; i < 3; i++) J[i][3] = -r[i];
        for (int c = 0; c < 3; c++) { int p = c; for (int i = c + 1; i < 3; i++) if (std::fabs(J[i][c]) > std::fabs(J[p][c])) p = i; for (int k = 0; k < 4; k++) std::swap(J[c][k], J[p][k]); if (std::fabs(J[c][c]) < 1e-12) return false; for (int i = 0; i < 3; i++) if (i != c) { double m = J[i][c] / J[c][c]; for (int k = c; k < 4; k++) J[i][k] -= m * J[c][k]; } }
        const double lim[3] = {4 * kRad, 4, 80000}; for (int k = 0; k < 3; k++) x[k] += clamp(J[k][3] / J[k][k], -lim[k], lim[k]);
        x[0] = clamp(x[0], -6 * kRad, 15 * kRad); x[1] = clamp(x[1], stabLo_, stabHi_); x[2] = clamp(x[2], -30000, 400000); eval(x, r); if (std::fabs(r[0]) + std::fabs(r[1]) + std::fabs(r[2]) < 1e-7) break;
    }
    return std::fabs(r[0]) + std::fabs(r[1]) + std::fabs(r[2]) < 1e-2;
}
bool JsbFlightModel::reset(const InitState& n) {
    if (!ok_) return false;
    gear_.probe = [this](double north, double east, GroundPlane& gp) { if (!env_.ground) return false; double la, lo; geo::move(s_.lat, s_.lon, north, east, la, lo); GroundSample g = env_.ground(la, lo); if (!std::isfinite(g.elevation_m)) return false; if (!(g.nz > 0.3)) { g.nx = g.ny = 0; g.nz = 1; } gp.elev = g.elevation_m; gp.up = unit({g.ny, g.nx, -g.nz}); gp.type = g.type; return true; };
    toVls_ = dep_ = false; toConf_ = depConf_ = 0; ready_ = false; crashed_ = false; crashT_ = pldT_ = 0; abSel_ = -1; abWas_ = false; crashReason_.clear(); acc_ = 0; s_ = State{}; s_.lay = lay_; f_ = Surfaces{}; cmd_ = SurfaceCmd{}; li_ = LawInfo{}; gd_ = Guidance{}; v_ = Speeds{}; ao_ = AfOut{}; turb_.reset(1); buffet_ = 0; rng_.seed(7); ice_.reset(); air_ = {}; wakeB_ = gustB_ = {}; aiN1_ = shF_ = wkAcc_ = 0; for (double& x : crys_) x = 0;
    fdm_->GetIC()->InitializeIC();                                                                                             // JSBSim keeps angles and wind axes of the previous start otherwise
    for (auto n0 : sky_) n0->setDoubleValue(0); wetness_ = bus_.get(c_.wet); bend_.init = false; bend_.q = bend_.v = bend_.a = 0; nzCk_ = 1; applyAtmosphere(); s_.lat = n.latDeg; s_.lon = n.lonDeg; s_.psi = n.hdgTrueDeg * kRad; s_.wow = n.onGround;
    // controls follow the requested state so that levers and aircraft agree; spoilers-armed and autobrake are the caller's choice and stay
    bus_.set(c_.flaps, n.flaps); bus_.set(c_.gear, n.onGround || n.gearDown); bus_.set(c_.sb, 0); for (int k = 0; k < ne_; k++) { bus_.set(c_.m[k], n.enginesRunning || !n.onGround); bus_.set(c_.tla[k], n.onGround ? 0 : bo_ ? 0.5 : 0.70); } bus_.set(c_.start, 0); bus_.set(c_.park, n.onGround);
    bus_.set("sim/crash", 0); bus_.setStr("sim/crash-reason", ""); dmg_.reset(bus_, gear_); abSel_ = -1; abWas_ = false; for (int i = 0; i < ne_ + 3; i++) lost_[i]->setDoubleValue(0); deg_ = 0; for (int i = 0; i < ne_; i++) { eng_[i].fault = Engine::Fault{}; eng_[i].failed = false; } bus_.set("sim/touchdown-seq", 0); bus_.set("sim/touchdown-fpm", 0); bus_.set(c_.degrade, 0); readInputs(); bool run = n.enginesRunning || !n.onGround;
    // mass
    double pay = clamp(n.payloadKg, 0, (double)cfg_["mass"]["max_payload_kg"]); sys_.setFuel(n.fuelKg); for (int i = 0; i < nt_; i++) tank_[i]->setDoubleValue(sys_.tank[i] / kLbm); placeFuel();
    auto& ms = cfg_["mass"]; double oew = ms["oew_kg"], cg0 = lemac_ + (double)ms["oew_cg"] * mac_, tgt = lemac_ + (bus_.get("cfg/load-cg") > 0.01 ? bus_.get("cfg/load-cg") : (double)ms["zfw_cg"]) * mac_, xf = ms["payload_x"][0], xa = ms["payload_x"][1]; double fr = pay > 1 ? clamp(((tgt * (oew + pay) - oew * cg0) / pay - xf) / (xa - xf), 0, 1) : 0.5; pay_[0]->setDoubleValue(pay * (1 - fr) / kLbm); pay_[1]->setDoubleValue(pay * fr / kLbm);
    gear_.init(n.onGround || n.gearDown); conf1F_ = n.onGround || n.iasKt < 200; if (bo_) { det_ = (int)clamp(n.flaps, 0, nDet_ - 1); leverConf_ = levEquiv_[(size_t)det_]; f_.slat = levSlat_[(size_t)det_]; f_.flap = levFlap_[(size_t)det_]; autoSlat_ = false; relOn_.assign(relief_.size(), 0); highLift(0); spd_.det = det_; } else { leverConf_ = n.flaps; size_t t = confOf(n.flaps); f_.slat = hlSlat_[t]; f_.flap = hlFlap_[t]; highLift(0); }
    f_.ailLI = f_.ailLO = f_.ailRI = f_.ailRO = f_.ailDroop; for (size_t i = 0; i < ns_; i++) f_.spL[i] = f_.spR[i] = f_.spDroop; s_.alt = n.altM; sampleGround(); wind_ = {}; auto ic = fdm_->GetIC();
    if (n.onGround) {
        f_.stab = 0; pushSurfaces(); pushForces({}, {}); double h = 5.5, th = 0;
        auto place = [&](double z) { ic->SetGeodLatitudeDegIC(n.latDeg); ic->SetLongitudeDegIC(n.lonDeg); ic->SetAltitudeASLFtIC(z / kFt); ic->SetPsiDegIC(n.hdgTrueDeg); ic->SetPhiDegIC(0); ic->SetUBodyFpsIC(0); ic->SetVBodyFpsIC(0); ic->SetWBodyFpsIC(0); ic->SetThetaRadIC(th); fdm_->RunIC(); readState(0); s_.wow = true; };
        place(s_.groundElev + h); h = gear_.solveStance(s_, gp_, th);                                                                                          // terrain slope along the wheelbase
        V3 up = gp_[1].up; double nose = gp_[0].elev, main = 0.5 * (gp_[1].elev + gp_[2].elev), wb = gear_.leg[1].pos.x - gear_.leg[0].pos.x; double sl = std::atan2(nose - main, wb); (void)up; double xm = gear_.leg[1].pos.x - s_.cgx; th += sl; place(main + h + xm * std::sin(sl)); 
    } else { s_.wow = false; if (!trimAir(n)) std::fprintf(stderr, "[fdm] warning: no 1-g trim at %.0f kt, %.0f t, flap lever %d\n", n.iasKt, s_.mass / 1000, n.flaps); }
    for (int i = 0; i < ne_; i++) { eng_[i].init(run, amb(), !n.onGround); if (!n.onGround) eng_[i].seedPower(deck_.n1cForThrust(eo_[i].thrust, amb()), amb()); EngineCmd c0; c0.master = run; c0.flightIdle = !n.onGround; c0.n1c = eng_[i].n1c(); eng_[i].step(1e-6, c0, amb()); if (run) eng_[i].seedPower(eng_[i].n1c(), amb()); eo_[i] = eng_[i].out; ao_.n1c[i] = eng_[i].n1c(); if (bo_ && !n.onGround) bus_.set(c_.tla[i], Autoflight::leverForN1(eng_[i].n1c(), deck_, amb(), true, leverConf_ >= 3)); }
    sampleWind(0); if (!n.onGround) {                                                                                   // the trim was for still air: keep the airspeed and drift with the wind
        const V3 w = Rot(s_.phi, s_.theta, s_.psi).inv(s_.windNed); auto pr = fdm_->GetPropagate(); pr->SetUVW(1, pr->GetUVW(1) + w.x / kFt); pr->SetUVW(2, pr->GetUVW(2) + w.y / kFt); pr->SetUVW(3, pr->GetUVW(3) + w.z / kFt); readState(0);
    }
    sys_.reset(n.fuelKg, run, s_, bus_); spd_.dep = dep_ = n.onGround; depConf_ = leverConf_; spd_.step(1e3, s_, f_, leverConf_, gear_.downLocked(), n.onGround, 0, v_); spd_.vmcF = vmcFactor(); spd_.takeoff(s_.mass, std::max(1, n.flaps), s_.pAlt, 0, wetness_ > 0.3, v_); law_->reset(s_, f_); af_->reset(s_, bus_, n.onGround);
    cmd_.stab = f_.stab; cmd_.elev = f_.elevL; cmd_.ailLI = cmd_.ailLO = cmd_.ailRI = cmd_.ailRO = f_.ailDroop; flex_.init(s_.qbar * S_ * s_.cl / flexW_, sys_.tank[0] / sys_.cap[0], sys_.tank[1] / sys_.cap[1], s_.nz); s_.airTime = n.onGround ? 0 : 60; s_.wowTime = n.onGround ? 60 : 0; tasLp_ = s_.tas;
    good_ = fdm_->GetPropagate()->GetVState(); ready_ = true; magCount_ = 0;
    if (n.onGround) for (int i = 0; i < 240; i++) tick();                                                                                                     // let struts, tyres and hydraulics settle
    s_.t = 0; publish(0); return true;
}
void JsbFlightModel::step(double dt) {
    if (!ready_ || !(dt > 0) || bus_.get(c_.paused) > 0.5) return; acc_ += std::min(dt, 0.25); int n = 0;
    while (acc_ >= kTick - 1e-9) { acc_ -= kTick; tick(); n++; } if (n) publish(n * kTick);
}
// ---- rewinding: everything that changes during a flight. JSBSim itself is started again at the saved place, attitude and speed.
#define SNAP_VALUES(X) \
    X(abMed_) X(autoIce_) X(thrLimN_) X(toVls_) X(toConf_) X(dep_) X(depConf_) X(abSel_) X(abWas_) X(ice_) X(air_) X(wakeB_) X(gustB_) X(aiN1_) X(stallA_) X(shF_) X(shLp_) X(crys_) X(wkAcc_) X(turb_) X(spOn_) X(frlsT_) X(spHyd_) X(deg_) X(suH_) X(windLp_) X(s_) X(f_) X(cmd_) \
    X(in_) X(gd_) X(v_) X(li_) X(ao_) X(ec_) X(eo_) X(gp_) X(bend_) X(nzCk_) X(wind_) X(turbSev_) X(gearCmd_) X(acc_) X(tasLp_) X(buffet_) X(leverConf_) X(conf1F_) X(crashT_) X(spGndT_) X(pldT_) X(crashed_) X(crashReason_) X(det_) X(autoSlat_) X(relOn_) X(rng_) X(wetness_) X(trackLp_) X(turnRate_) X(magCount_) X(eng_)
#define SNAP_PARTS(X) X(gear_) X(dmg_) X(sys_) X(spd_) X(flex_)
template <class T> static void take(T& a, const T& b) { if constexpr (std::is_array_v<T>) { for (size_t i = 0; i < std::extent_v<T>; i++) take(a[i], b[i]); } else a = b; }
struct JsbFlightModel::Snap {
#define X(m) std::remove_cv_t<decltype(JsbFlightModel::m)> m;
    SNAP_VALUES(X)
#undef X
#define X(m) std::optional<decltype(JsbFlightModel::m)> m;
    SNAP_PARTS(X)
#undef X
    std::unique_ptr<ControlLaw> law; std::unique_ptr<Autoflight> af; double geo[3], euler[3], uvw[3], pqr[3]; std::vector<double> node;
};
std::shared_ptr<const void> JsbFlightModel::save() const {
    if (!ready_) return nullptr; auto o = std::make_shared<Snap>();
#define X(m) take(o->m, m);
    SNAP_VALUES(X)
#undef X
#define X(m) o->m.emplace(m);
    SNAP_PARTS(X)
#undef X
    o->law = law_->clone(); o->af = af_->clone(); auto P = fdm_->GetPropagate(); o->geo[0] = P->GetGeodLatitudeDeg(); o->geo[1] = P->GetLongitudeDeg(); o->geo[2] = P->GetAltitudeASL(); for (int i = 0; i < 3; i++) { o->euler[i] = P->GetEuler(i + 1); o->uvw[i] = P->GetUVW(i + 1); o->pqr[i] = P->GetPQR(i + 1); }
    const_cast<JsbFlightModel*>(this)->nodes([&](SGPropertyNode_ptr& n) { if (n) o->node.push_back(n->getDoubleValue()); }); return o;
}
bool JsbFlightModel::load(const std::shared_ptr<const void>& q) {
    if (!q || !ok_) return false; const Snap& o = *static_cast<const Snap*>(q.get());
#define X(m) take(m, o.m);
    SNAP_VALUES(X)
#undef X
#define X(m) m = *o.m;
    SNAP_PARTS(X)
#undef X
    law_ = o.law->clone(); af_ = o.af->clone(); size_t k = 0; nodes([&](SGPropertyNode_ptr& n) { if (n) n->setDoubleValue(o.node[k++]); });
    if (const auto& v = fdm_->GetPropagate()->GetVState(); !std::isfinite(v.vPQR.Magnitude() + v.vUVW.Magnitude())) heal();
    auto ic = fdm_->GetIC(); ic->InitializeIC(); applyAtmosphere(); ic->SetGeodLatitudeDegIC(o.geo[0]); ic->SetLongitudeDegIC(o.geo[1]); ic->SetAltitudeASLFtIC(o.geo[2]); ic->SetPsiRadIC(o.euler[2]); ic->SetThetaRadIC(o.euler[1]); ic->SetPhiRadIC(o.euler[0]);
    ic->SetUBodyFpsIC(o.uvw[0]); ic->SetVBodyFpsIC(o.uvw[1]); ic->SetWBodyFpsIC(o.uvw[2]); ic->SetPRadpsIC(o.pqr[0]); ic->SetQRadpsIC(o.pqr[1]); ic->SetRRadpsIC(o.pqr[2]); ground_->elevM = o.s_.groundElev;
    fdm_->GetWinds()->SetWindNED(o.s_.windNed.x / kFt, o.s_.windNed.y / kFt, o.s_.windNed.z / kFt); fdm_->RunIC(); readState(0); take(s_, o.s_); good_ = fdm_->GetPropagate()->GetVState(); ready_ = true; return true;
}
void JsbFlightModel::placeFuel() { if (!sys_.net.on()) return; for (int i = 0; i < std::min(nt_, 2); i++) { double x, y; sys_.net.centroid(i, x, y); tankX_[i][0]->setDoubleValue(tank0_[i][0] + x / 0.0254); tankX_[i][1]->setDoubleValue(tank0_[i][1] + y / 0.0254); } }      // the centre of the fuel moves as the tanks of a wing empty one after the other
void JsbFlightModel::tick() {
    const double dt = kTick; readInputs(); s_.t += dt; if (crashed_) { crashT_ += dt; if (crashT_ > 240 || (crashT_ > 2 && norm(s_.uvw) < 0.6)) return; in_.pitch = in_.roll = in_.yaw = 0; for (int k = 0; k < kEng; k++) in_.tla[k] = 0, in_.master[k] = false; in_.brakeL = in_.brakeR = 1; }
    sampleGround(); sampleWind(dt); iceStep(dt); highLift(dt); const auto& rs = dmg_.f.rst; const bool lgOff = rs[0][R_LGERS] && rs[1][R_LGERS]; if (!lgOff) gearCmd_ = in_.gear > 0.5; bool gearDn = gearCmd_;     // without both gear computers the lever does nothing (gravity extension still works)
    double head = 0; { double c = std::cos(s_.psi), sn = std::sin(s_.psi); head = -(wind_.x * c + wind_.y * sn); } int ph = sys_.phase; (void)ph; if (s_.wow) { toVls_ = true; toConf_ = leverConf_; } else if (leverConf_ < toConf_) toVls_ = false; const bool to = toVls_; if (s_.wow || (bus_.get("ap/ga-phase") > 0.5 && leverConf_ > 0)) dep_ = true; else if (leverConf_ == 0 || leverConf_ > depConf_) dep_ = false; depConf_ = leverConf_; spd_.dep = dep_;     // VLS stays at 1.13 VS1g after take-off until the first step of flaps is retracted, then 1.23
     if (bo_) { spd_.det = det_; const int want = (int)std::lround(bus_.get("fms/ldg-det")); spd_.ldgDet = want > 0 && want < nDet_ ? want : cfg_["speeds"]["boeing"].value("landing_default", nDet_ - 2); } spd_.ldg3 = bus_.get("fms/ldg-conf3") > 0.5; spd_.warnDeg = !bo_ && (li_.law.empty() || li_.law == "NORMAL") ? 0 : li_.alphaWarnDeg; spd_.step(dt, s_, f_, leverConf_, gear_.leg[1].ext > 0.02, to && !(s_.airTime > 0 && leverConf_ == 0), head, v_); if (s_.wow && s_.gs < 15) { spd_.vmcF = vmcFactor(); spd_.takeoff(s_.mass, std::max(1, leverConf_), s_.pAlt, 0, wetness_ > 0.3, v_); }
    { auto typed = [&](const char* n, double& v) { const double k = bus_.get(n); if (k >= 90 && k <= 220) v = k * kKt; }; typed("fms/v1-man", v_.v1); typed("fms/vr-man", v_.vr); typed("fms/v2-man", v_.v2); typed("fms/vapp-man", v_.vapp); }   // speeds the crew typed into the flight management system replace the computed ones
    const EngineAmb am = amb(); double flexT = bus_.get("ap/flex-temp-c"); double toga = deck_.rating(EngineDeck::TOGA, am), derate = flexT > 0 ? clamp(deck_.tempSlope * std::max(0.0, flexT - std::max(30.0, s_.T - 273.15)), 0, 0.11) : 0.06; const double flexN = bo_ ? toga - derate : std::max(toga - derate, deck_.rating(EngineDeck::CLB, am) - 0.02);       // Boeing: up to a quarter less thrust, also below the climb rating
    if (++thrLimN_ % 15 == 1) { const double t0 = std::max(1.0, deck_.netThrust(toga, am)); auto lim = [&](const char* n, double x) { bus_.set(n, clamp(100 * deck_.netThrust(x, am) / t0, 20, 100)); }; lim("eng/thr-flx", flexN); lim("eng/thr-clb", deck_.rating(EngineDeck::CLB, am) - (bo_ ? climbDerate(bus_, s_) : 0)); lim("eng/thr-mct", deck_.rating(EngineDeck::MCT, am)); }      // the ratings in per cent of the take-off thrust available now
    AfIn ai{s_, f_, in_, v_, eo_, deck_, am, li_}; ai.leverConf = leverConf_; ai.det = det_; for (int k = 0; k < ne_; k++) ai.engOk[k] = eo_[k].running; ai.gearDown = gear_.downLocked(); ai.flexN1c = flexN; ai.acPower = sys_.out.dcPower; ai.altIndFt = pressureAlt(s_.press, bus_.get("controls/baro-std") > 0.5 ? 101325 : s_.p0) / kFt; af_->step(dt, ai, bus_, gd_, ao_); if (ao_.targetCas > 0) v_.target = ao_.targetCas;
    LawIn L{s_, f_, in_, gd_, v_}; const int deg = std::max({(int)bus_.get(c_.degrade), deg_, bo_ && bus_.get("b/x/pfc-disc") > 0.5 ? 2 : 0}); L.degrade = deg; L.leverConf = leverConf_; if (bo_) { L.ailTrim = clamp(bus_.get("controls/aileron-trim"), -1, 1); L.rudTrim = clamp(bus_.get("controls/rudder-trim-deg") / rudTrimMax_, -1, 1); L.yd = bus_.get("controls/yaw-damper-off") < 0.5 && sys_.out.hyd.any() && sys_.out.acPower; L.trimHelp = bus_.get("fbw/trim-help") > 0.5; L.stabCutAp = bus_.get("b/fc/stab-cut-ap") > 0.5; L.stabCut = bus_.get("controls/stab-cutout") > 0.5 || !(sys_.out.acPower || sys_.out.hyd.any()); boeingSwitches(L); } else { L.rudTrim = bus_.get("controls/rudder-trim-deg"); L.trimHelp = bus_.get("fbw/trim-help") > 0.5; } L.thrustAsym = 0; for (int k = 0; k < ne_; k++) L.thrustAsym -= eo_[k].thrust * lay_.eng[k].y; law_->step(dt, L, cmd_, li_); if (!bo_ && li_.rudTrim != L.rudTrim) bus_.set("controls/rudder-trim-deg", li_.rudTrim); if (li_.feetTrim != 0) { bus_.set("controls/rudder-trim-deg", clamp(L.rudTrim + li_.feetTrim, -1, 1) * rudTrimMax_); li_.feetTrim = 0; }
    SysIn si{s_, f_, in_, v_, gear_, eo_, li_, cfg_, leverConf_, bus_.get("ap/ap1") + bus_.get("ap/ap2") > 0.5, bus_.get("ap/athr") > 0.5, bus_.get("ap/target-alt-ft"), (gd_.flare || gd_.rollout) && bus_.get("ap/ap1") + bus_.get("ap/ap2") > 0.5 /* automatic landing: RETARD comes at 10 ft, by hand at 20 */, deg, env_.isa_dev_C, dmg_.f}; si.ice = &ice_; si.shearF = shF_; si.athrIdle = true; for (int k = 0; k < ne_; k++) si.athrIdle &= eo_[k].thr < 25; sys_.step(dt, si, bus_, ec_); for (size_t n = 0; n < ns_; n++) { static const int pc[kSpl] = {0, 1, 2, 0, 1, 2, 0, 1}, sc[kSpl] = {2, 0, 1, 1, 2, 0, 1, 2}; dmg_.f.spOff[n] = !dmg_.f.primOk(pc[n]) && !dmg_.f.secOk(sc[n]); }                       // every spoiler pair has two computers that can drive it (assignment E)
    deg_ = std::max(dmg_.f.law, sys_.out.acPower ? 0 : 1);
    for (int i = 0; i < ne_; i++) {
        EngineCmd& c = ec_[i]; c.flightIdle = !s_.wow; c.approachIdle = !s_.wow && leverConf_ >= 3; double t = in_.tla[i]; bool rev = t < -0.05 && s_.wow && lay_.rev[i]; c.rev = rev ? 1 : 0; c.n1c = ao_.n1c[i];
        if (rev) c.n1c = eo_[i].rev > 0.85 ? lerp((double)deck_.idleGnd, deck_.maxRevN1c, clamp((-t - 0.1) / 0.9, 0, 1)) : deck_.idleGnd; else if (eo_[i].rev > 0.05 || (t < -0.05 && !lay_.rev[i])) c.n1c = std::min(c.n1c, deck_.idleGnd); if (crashed_) c.master = false;
    }
    GearIn gi; gi.brakeL = in_.brakeL; gi.brakeR = in_.brakeR; gi.park = in_.parkBrake; gi.tiller = in_.tiller; gi.pedal = in_.yaw; gi.autobrake = brakeArm(rs[0][R_BRK] && rs[1][R_BRK] ? 0 : in_.autobrake); gi.abDecel = sys_.btvDecel; gi.abFull = sys_.ropMax; if (bo_) { gi.abDecel = sys_.abLand ? sys_.abDecel : -1; gi.landHi = gi.abRamp = sys_.abLand; } else if (lay_.abHi > 0 && gi.abDecel < 0) { if (in_.autobrakeSel > 2.1 && in_.autobrakeSel < 2.9) gi.abDecel = 0.5 * (abMed_ + lay_.abHi); else if (gi.autobrake == 3 && s_.airTime > 60) gi.landHi = true, gi.abDecel = lay_.abHi; } gi.gndSpoilers = f_.gndSpoilers; gi.tug = bus_.get("ground/tug") > 0.5; if (gi.tug) { gi.tugSteer = clamp(bus_.get("ground/tug-steer-deg"), -65, 65); gi.tugV = clamp(bus_.get("ground/tug-mps"), 0, 2.5); } gi.hydGear = sys_.out.hyd.on(lay_.gearH); gi.hydBody = lay_.legs == 5 ? sys_.out.hyd.on(1) : gi.hydGear; gi.hydSteer = sys_.out.hyd.on(sys_.boFamily() == 737 && bus_.get("b/x/nws-alt") > 0.5 ? 1 : lay_.steerH);      /* 737: ALT takes the pressure from system B */ gi.hydBrake = sys_.out.hyd.on(lay_.brakeH[0]) || sys_.out.hyd.on(lay_.brakeH[1]); gi.gearDown = gearDn; gi.gravity = bus_.get("controls/gear-gravity") > 0.5; gi.gravityW = sys_.boFamily() == 747 ? bus_.get("b/x/altn-gear-wing") > 0.5 : gi.gravity; if ((sys_.boFamily() == 757 || sys_.boFamily() == 767) && bus_.get("b/x/reserve-brakes") > 0.5 && sys_.out.acPower) gi.hydBrake = gi.hydSteer = true; if (const double pb = sys_.pneuBrake(); pb > 0.02) { gi.hydBrake = true; gi.brakeL = std::max(gi.brakeL, 0.6 * pb); gi.brakeR = std::max(gi.brakeR, 0.6 * pb); }       /* 757, 767: an electric pump with fluid of its own for brakes and steering */ gi.inhibit = !s_.wow && s_.cas > 280 * kKt; gi.fan = bus_.get("controls/brake-fan") > 0.5 && sys_.out.acPower; gi.accu = sys_.accu(); gi.bayDoor = bus_.get("controls/ovhd/gnd-hyd-l2") > 0.5 && s_.wow && s_.gs < 1; if (bus_.get("controls/nws-pedal-disc") > 0.5) gi.pedal = 0; gi.nws = dmg_.f.nws && !lgOff; gi.wet = wetness_; gi.water = clamp(bus_.get("env/water-mm"), 0, 12); if (gd_.rollout) { gi.steerAutoOn = true; gi.steerAuto = gd_.rudderCmd * 10 * clamp((140 - s_.gs / kKt) / 70, 0, 1); }
    for (int k = 0; k < kSubs; k++) {
        actuators(kSub); pushSurfaces(); for (int i = 0; i < ne_; i++) { eng_[i].step(kSub, ec_[i], amb()); eo_[i] = eng_[i].out; }
        gi.tSince = k * kSub; V3 F, M; if (s_.agl < 60 || gear_.leg[1].ext < 1 || gear_.leg[1].ext > 0) gear_.step(kSub, s_, gi, gp_, F, M);
        if (dmg_.f.damaged) { V3 dF, dM; dmg_.loads(s_, nWb_->getDoubleValue(), nHl_->getDoubleValue(), dF, dM); F += dF; M += dM; const size_t e0 = (size_t)ne_; for (size_t n = 0; n < e0 + 3; n++) { V3 at; const double m = dmg_.lostMass(n, &at); lost_[n]->setDoubleValue(-m / kLbm); if (n >= e0 && m > 0) { lostX_[n - e0][0]->setDoubleValue(at.x / 0.0254); lostX_[n - e0][1]->setDoubleValue(at.y / 0.0254); lostX_[n - e0][2]->setDoubleValue(at.z / 0.0254); } } }
        ice_.loads(s_, stallA_, clA_, S_, mac_, rpx_, rpz_, F, M); pushForces(F, M); for (int i = 0; i < nt_; i++) tank_[i]->setDoubleValue(sys_.tank[i] / kLbm); if (k == 0) placeFuel(); fdm_->Run();
        if (dmg_.f.damaged || crashed_ || s_.agl < 60) {   // a wreck that has lost half of its mass in the ground: the forces of the contact are too stiff for a step, the spin may not grow without limit (once ended in invalid numbers that going back in time could not cure)
            auto pr = fdm_->GetPropagate(); const auto& v = pr->GetVState(); const double w = v.vPQR.Magnitude(), u = v.vUVW.Magnitude(); if (!std::isfinite(w + u) || u > 3000) { heal(); pr->SetVState(good_); pushForces({}, {}); if (!crashed_) { crashed_ = true; crashReason_ = "STRUCTURAL FAILURE"; } } else if (w > 9) { auto n = v; n.vPQR *= 9 / w; pr->SetVState(n); }
        }
        readState(kSub);
        flex_.damping(!lay_.ehas && (bus_.get("controls/ovhd/turb-damp-off") > 0.5 || s_.wow) ? 0.6 : 1);      // turbulence damping works in the air only (E: 40 % of the damping of the first modes)
        double Lg = s_.qbar * S_ * s_.cl / flexW_, asy = 0.04 * (f_.ailLI - f_.ailRI + f_.ailLO - f_.ailRO) / 20; double sl = sky_[11]->getDoubleValue() * 0.08; const double wl = sq(std::min(1.0, dmg_.f.wingCut[0] / (32 / 64.75 * turb_.span))), wr = sq(std::min(1.0, dmg_.f.wingCut[1] / (32 / 64.75 * turb_.span))); flex_.step(kSub, Lg * (1 + asy + sl) * wl, Lg * (1 - asy - sl) * wr, sys_.tank[0] / sys_.cap[0], sys_.tank[1] / sys_.cap[1], s_.nz);
        bend_.step(kSub, gear_.leg[0].load, gear_.leg[1].load + gear_.leg[2].load, gear_.n > 3 ? gear_.leg[3].load + (gear_.n > 4 ? gear_.leg[4].load : 0) : 0, s_.mass);
        nzCk_ = lag(nzCk_, s_.nz + (s_.qdot * (s_.cgx - eyeX_) + bend_.cockpit()) / kG, 0.012, kSub);                                             // what the pilots feel: ahead of the centre of gravity, at the end of a beam that bends
    }
    if (!std::isfinite(s_.alt + s_.phi + s_.theta + s_.psi + s_.uvw.x + s_.uvw.y + s_.uvw.z + s_.p + s_.q + s_.r) || std::fabs(s_.alt) > 40000 || norm(s_.uvw) > 700) { heal(); fdm_->GetPropagate()->SetVState(good_); pushForces({}, {}); if (!crashed_) { crashed_ = true; crashReason_ = "STRUCTURAL FAILURE"; } readState(0); } else good_ = fdm_->GetPropagate()->GetVState();
    { const double qSb = std::max(s_.qbar * S_ * turb_.span, 1.0) / 1.3558179; DmgIn d{s_, f_, in_, gear_, eng_, eo_, sys_.out, sys_.tank, sys_.cap, s_.cl, nWb_->getDoubleValue(), nHl_->getDoubleValue(), nSp_->getDoubleValue(), mAi_->getDoubleValue() / qSb, mAo_->getDoubleValue() / qSb, mSp_->getDoubleValue() / qSb, sys_.emer, buffet_, turbSev_}; d.net = sys_.net.on() ? &sys_.net : nullptr; d.gustP = turb_.pG + gustB_.x; d.hail = air_.hail; d.storm = air_.storm; d.ash = air_.ash; for (int k = 0; k < ne_; k++) d.bleed[k] = bus_.get(kAiEng[k]) > 0.5; d.ign = in_.startSel == 1 || (bo_ && std::max(bus_.get("b/start-1"), std::max(bus_.get("b/start-2"), std::max(bus_.get("b/start-3"), bus_.get("b/start-4")))) > 1.5); for (int k = 0; k < ne_; k++) if (ice_.ingest[k] > 0) { dmg_.iceIngest(k, ice_.ingest[k], d); ice_.ingest[k] = 0; } dmg_.step(dt, d, bus_); }
    if (!crashed_ && dmg_.f.lost) { crashed_ = true; crashReason_ = dmg_.f.lostWhy; } if (crashed_ && bus_.get("sim/crash") < 0.5) { bus_.set("sim/crash", 1); bus_.setStr("sim/crash-reason", crashReason_); }
}
void JsbFlightModel::publish(double) {
    if (id_.empty()) bind_ = true; pi_ = 0;
    double conv, E, N; geo::wgsToLv95(s_.lat, s_.lon, E, N, &conv); if (magCount_-- <= 0) { double fld[6]; double ov = bus_.get("env/magvar-deg"); s_.magvar = ov != 0 ? ov : calc_magvar(s_.lat * kRad, s_.lon * kRad, s_.alt / 1000, 2461041, fld) * kDeg; magCount_ = 600; }
    const double mv = s_.magvar, hdg = wrap360(s_.psi * kDeg), c = std::cos(conv * kRad), sn = std::sin(conv * kRad); auto grid = [&](double n, double e, double& ge, double& gn) { gn = n * c + e * sn; ge = e * c - n * sn; };
    double wx, wy; grid(s_.vNed.x, s_.vNed.y, wx, wy); const Rot R(s_.phi, s_.theta, s_.psi); V3 o = R.fwd({s_.cgx, -s_.cgy, s_.cgz}); double ox, oy; grid(o.x, o.y, ox, oy);
    out("pos/lat-deg", s_.lat); out("pos/lon-deg", s_.lon); out("pos/alt-msl-m", s_.alt); out("pos/alt-msl-ft", s_.alt / kFt); out("pos/alt-ind-ft", pressureAlt(s_.press, bus_.get("controls/baro-std") > 0.5 ? 101325 : bus_.get("controls/baro-hpa") > 800 ? bus_.get("controls/baro-hpa") * 100 : s_.p0) / kFt); out("pos/alt-press-ft", s_.pAlt / kFt); out("pos/agl-m", s_.agl); out("pos/tail-gap-m", gear_.tailGap); out("pos/ra-ft", s_.ra / kFt); out("pos/ground-elev-m", s_.groundElev); out("pos/world-x", E); out("pos/world-y", N); out("pos/grid-convergence-deg", conv);
    out("pos/origin-x", E + ox); out("pos/origin-y", N + oy); out("pos/origin-z", s_.alt - o.z); out("att/hdg-grid-deg", wrap360(hdg - conv));
    out("att/pitch-deg", s_.theta * kDeg); out("att/roll-deg", s_.phi * kDeg); out("att/hdg-true-deg", hdg); out("att/hdg-mag-deg", wrap360(hdg - mv)); out("att/track-true-deg", wrap360(s_.track * kDeg)); out("att/track-mag-deg", wrap360(s_.track * kDeg - mv)); out("att/fpa-deg", s_.gs > 5 ? s_.gamma * kDeg : 0); out("att/p-dps", s_.p * kDeg); out("att/q-dps", s_.q * kDeg); out("att/r-dps", s_.r * kDeg); out("att/turn-rate", turnRate_); out("att/magvar-deg", mv);
    double kt = s_.cas / kKt; { const double sh = bus_.get("air/ias-shown-kt"); out("vel/ias-kt", sh < 30 ? (s_.uvw.x > 1 ? sh : 0) : sh); } out("vel/cas-kt", kt); out("vel/tas-kt", s_.tas / kKt); out("vel/gs-kt", s_.gs / kKt); out("vel/mach", s_.mach); out("vel/vs-fpm", s_.vs / kFt * 60); out("vel/u-mps", s_.uvw.x); out("vel/v-mps", s_.uvw.y); out("vel/w-mps", s_.uvw.z); out("vel/wx-mps", wx); out("vel/wy-mps", wy); out("vel/wz-mps", s_.vs); out("vel/accel-kt-per-s", s_.vdot / kKt * (s_.tas > 1 ? s_.cas / std::max(s_.tas, 1.0) : 1));
    out("air/alpha-deg", s_.alpha * kDeg); out("air/beta-deg", s_.beta * kDeg); out("air/alpha-prot-deg", li_.alphaProtDeg); out("air/alpha-floor-deg", li_.alphaFloorDeg); out("air/alpha-max-deg", li_.alphaMaxDeg); out("air/sat-c", s_.T - 273.15); out("air/tat-c", s_.tat - 273.15 + sys_.tatTest()); out("air/isa-dev-c", env_.isa_dev_C); out("air/qnh-hpa", env_.qnh_hPa); out("air/density", s_.rho);
    const V3& w = s_.windNed; double ws = std::hypot(wind_.x, wind_.y); out("air/wind-dir-deg", ws > 0.1 ? wrap360(std::atan2(-wind_.y, -wind_.x) * kDeg) : 0); out("air/wind-kt", ws / kKt); out("air/wind-e-mps", w.y); out("air/wind-n-mps", w.x); out("air/wind-u-mps", -w.z); out("air/turb", turbSev_); out("air/lwc", air_.lwc); out("air/hail", air_.hail); out("air/ash", air_.ash); out("air/iwc", air_.iwc); out("air/shear-f", shF_); out("air/wake-roll", gustB_.x * kDeg); out("ice/slat-mm", ice_.slat); out("ice/wing-mm", ice_.wing); out("ice/tail-mm", ice_.tail); for (int k = 0; k < ne_; k++) { static const char* const fn[kEng] = {"ice/fan-1-mm", "ice/fan-2-mm", "ice/fan-3-mm", "ice/fan-4-mm"}, * const lp[kEng] = {"ice/lip-1-mm", "ice/lip-2-mm", "ice/lip-3-mm", "ice/lip-4-mm"}; out(fn[k], ice_.fan[k]); out(lp[k], ice_.lip[k]); } out("ice/detected", ice_.detected); out("air/qbar-pa", s_.qbar); out("air/cl", s_.cl); out("air/cd", s_.cd + ice_.cd); out("air/buffet", buffet_);
    out("acc/nx", s_.nx); out("acc/ny", s_.ny); out("acc/nz", s_.nz); out("acc/nz-cockpit", nzCk_); out("gear/nose/on-lights", gear_.onLights); out("gear/hydroplaning", gear_.planing);
    out("surf/aileron-l-in", f_.ailLI); out("surf/aileron-l-out", f_.ailLO); out("surf/aileron-r-in", f_.ailRI); out("surf/aileron-r-out", f_.ailRO); out("surf/elevator-l", f_.elevL); out("surf/elevator-r", f_.elevR); out("surf/rudder", f_.rudder); out("surf/stab", f_.stab); out("surf/flap-deg", f_.flap); out("surf/flap-pos", f_.flap / hlFlap_.back()); out("surf/flap-fowler", clamp(std::pow(f_.flap / hlFlap_.back(), 0.6), 0, 1)); out("surf/slat-deg", f_.slat); out("surf/slat-pos", f_.slat / hlSlat_.back()); out("surf/droop-nose-deg", f_.droop);
    static const char* spn[2][kSpl] = {{"surf/spoiler-l1", "surf/spoiler-l2", "surf/spoiler-l3", "surf/spoiler-l4", "surf/spoiler-l5", "surf/spoiler-l6", "surf/spoiler-l7", "surf/spoiler-l8"}, {"surf/spoiler-r1", "surf/spoiler-r2", "surf/spoiler-r3", "surf/spoiler-r4", "surf/spoiler-r5", "surf/spoiler-r6", "surf/spoiler-r7", "surf/spoiler-r8"}}; for (size_t i = 0; i < ns_; i++) { out(spn[0][i], f_.spL[i]); out(spn[1][i], f_.spR[i]); }
    { const double fl = dmg_.f.flutter * std::sin(dmg_.f.flutterPh); out("surf/wing-flex-l", flex_.tip(0) + fl); out("surf/wing-flex-r", flex_.tip(1) + fl); } out("surf/conf", f_.conf); out("surf/ground-spoilers", f_.gndSpoilers);
#define ENG(p, e) out(p "n1", e.n1); out(p "n2", e.n2); out(p "n3", e.n3); out(p "thr", e.thr); out(p "egt-c", e.egt); out(p "ff-kgph", e.ff * 3600); out(p "thrust-kn", e.thrust / 1000); out(p "epr", e.epr); out(p "epr-ind", e.eprInd); out(p "oil-press-psi", e.oilP); out(p "oil-temp-c", e.oilT); out(p "oil-qty", e.oilQ); out(p "vib", e.vib); out(p "bangs", e.bangs); out(p "rev-pos", e.rev); out(p "fan-rpm", e.n1 / 100 * deck_.n1Ref); out(p "fan-angle-deg", e.fanAngle); out(p "running", e.running); out(p "starting", e.starting); out(p "fuel-used-kg", e.used);
    ENG("eng/1/", eo_[0]) ENG("eng/2/", eo_[1]) if (ne_ > 2) { ENG("eng/3/", eo_[2]) } if (ne_ > 3) { ENG("eng/4/", eo_[3]) }
#undef ENG
#define LEG(p, i) { const auto& l = gear_.leg[i]; const auto& a = gear_.wheel[(size_t)l.first]; out(p "pos", l.ext); out(p "door", l.door); out(p "compression-m", std::max(0.0, l.s)); out(p "wow", l.wow); out(p "wheel-speed-radps", a.w); out(p "wheel-angle-deg", a.ang); out(p "bogie-pitch-deg", l.bp * kDeg); double t = 0, sl = 0; for (int k = 0; k < l.count; k++) { const auto& x = gear_.wheel[(size_t)(l.first + k)]; t = std::max(t, x.temp); sl += std::hypot(x.slip, x.N > 1 ? std::atan2(x.uy * std::fabs(x.w * x.R), 0.7 * std::max(1.0, std::fabs(x.w * x.R))) : 0) / l.count; } out(p "brake-temp-c", t); out(p "slip", sl); out(p "load-n", l.load); }
    LEG("gear/nose/", 0) LEG("gear/left/", 1) LEG("gear/right/", 2) if (gear_.n == 4) LEG("gear/centre/", 3) if (gear_.n == 5) { LEG("gear/body-left/", 3) LEG("gear/body-right/", 4) out("gear/body-left/steer-deg", gear_.leg[3].steer); out("gear/body-right/steer-deg", gear_.leg[4].steer); } out("gear/nose/steer-deg", gear_.leg[0].steer); out("gear/ground-type", gp_[0].type == 0 && gp_[1].type == 0 && gp_[2].type == 0 ? 0 : std::max(gp_[1].type, gp_[2].type));
#undef LEG
    out("gear/autobrake-active", gear_.autobrakeActive); out("gear/autobrake-hi", lay_.abHi > 0 && (s_.airTime > 60 || !s_.wow)); if (gear_.leg[1].count == 6) {      // six-wheel bogies: numbered axle by axle, left to right
        static const char* const n[12] = {"gear/brake-temp-1", "gear/brake-temp-2", "gear/brake-temp-5", "gear/brake-temp-6", "gear/brake-temp-9", "gear/brake-temp-10", "gear/brake-temp-3", "gear/brake-temp-4", "gear/brake-temp-7", "gear/brake-temp-8", "gear/brake-temp-11", "gear/brake-temp-12"}; for (size_t i = 0; i < 12; i++) out(n[i], gear_.wheel[i + 2].temp); }
    else if (gear_.wheel.size() < 10) { static const char* const n[4] = {"gear/brake-temp-1", "gear/brake-temp-2", "gear/brake-temp-3", "gear/brake-temp-4"}; for (size_t i = 2; i < gear_.wheel.size() && i < 6; i++) out(n[i - 2], gear_.wheel[i].temp); }        // 727, 737: one axle on each leg
    else { double bt[8]; for (int i = 0; i < 8; i++) bt[i] = gear_.wheel[(size_t)i + 2].temp; out("gear/brake-temp-1", bt[0]); out("gear/brake-temp-2", bt[1]); out("gear/brake-temp-3", bt[4]); out("gear/brake-temp-4", bt[5]); out("gear/brake-temp-5", bt[2]); out("gear/brake-temp-6", bt[3]); out("gear/brake-temp-7", bt[6]); out("gear/brake-temp-8", bt[7]); { static const char* const n[12] = {"gear/brake-temp-9", "gear/brake-temp-10", "gear/brake-temp-11", "gear/brake-temp-12", "gear/brake-temp-13", "gear/brake-temp-14", "gear/brake-temp-15", "gear/brake-temp-16", "gear/brake-temp-17", "gear/brake-temp-18", "gear/brake-temp-19", "gear/brake-temp-20"}; for (size_t i = 10; i < gear_.wheel.size() && i < 22; i++) out(n[i - 10], gear_.wheel[i].temp); } }
    out("fuel/total-kg", sys_.totalFuel()); out("fuel/left-kg", sys_.tank[0]); out("fuel/right-kg", sys_.tank[1]); out("fuel/centre-kg", sys_.tank[2]); out("fuel/trim-kg", sys_.tank[3]); out("mass/gross-kg", s_.mass); out("mass/cg-pct-mac", s_.cgPct); out("mass/cg-x-m", s_.cgx); out("mass/cg-y-m", s_.cgy); out("mass/cg-z-m", s_.cgz);
    out("spd/vls", v_.vls / kKt); out("spd/vmax", v_.vmax / kKt); out("spd/vfe-next", v_.vfeNext / kKt); out("spd/vapp", v_.vapp / kKt); out("spd/f-speed", v_.f / kKt); out("spd/s-speed", v_.s / kKt); out("spd/green-dot", v_.gd / kKt); out("spd/v1", v_.v1 / kKt); out("spd/vmcg", spd_.vmcg * spd_.vmcF / kKt); out("spd/vmca", spd_.vmca * spd_.vmcF / kKt); out("spd/vr", v_.vr / kKt); out("spd/v2", v_.v2 / kKt); out("spd/vsw", v_.vsw / kKt); out("spd/valpha-prot", v_.vprot / kKt); out("spd/vref", v_.vref / kKt); out("spd/vs1g", v_.vs1g / kKt); out("spd/target-kt", v_.target / kKt);
    if (bo_) {
        out("surf/flap-detent", det_); out("surf/flap-want-deg", levFlap_[(size_t)det_]); out("surf/slat-want-deg", autoSlat_ ? levSlat_.back() : levSlat_[(size_t)det_]); out("surf/autoslat", autoSlat_); out("surf/load-relief", dmg_.f.frls); out("spd/man", v_.man / kKt); out("spd/up", v_.up / kKt); out("spd/shaker", v_.vsw / kKt); out("spd/ldg-detent", v_.ldgDet); out("spd/landing-flaps", v_.landing); out("fbw/trim-rate", li_.trimRate); out("fbw/trim-ref-kt", li_.trimRefKt); out("fbw/tac-deg", li_.tacDeg); out("fbw/shaker-alpha-deg", li_.alphaWarnDeg); static const char* const mn[12] = {"spd/man-0", "spd/man-1", "spd/man-2", "spd/man-3", "spd/man-4", "spd/man-5", "spd/man-6", "spd/man-7", "spd/man-8", "spd/man-9", "spd/man-10", "spd/man-11"}; for (int k = 0; k < std::min(nDet_, 12); k++) out(mn[k], v_.manV[(size_t)k] / kKt);
    }
    if (bo_) out("surf/yaw-damper-deg", li_.yawDamper); out("fbw/pedal-use", li_.pedalUse); out("fbw/engine-out-feet", li_.feet); out("fbw/high-aoa-prot", li_.alphaProt); out("fbw/speedbrake-inhibit", li_.sbInhibit); out("fbw/high-speed-prot", li_.highSpeedProt); out("fbw/bank-prot", li_.bankProt); bus_.setStr("fbw/law", li_.law); bus_.setStr("fbw/phase", li_.phase);
    if (gear_.tdSeq != (int)bus_.get("sim/touchdown-seq")) { out("sim/touchdown-fpm", -gear_.tdSink / kFt * 60); } else out("sim/touchdown-fpm", bus_.get("sim/touchdown-fpm")); out("sim/touchdown-seq", gear_.tdSeq); out("sim/touchdown-nz", gear_.tdNz); out("sim/time-s", s_.t); bus_.setStr("gear/event", gear_.event); bind_ = false; dmg_.publish(bus_, gear_);
}
}  // namespace fdm

std::unique_ptr<FlightModel> FlightModel::create(const std::string& dir, PropertyBus& bus, EnvCallbacks env, const std::string& overridesJson) {
    using fdm::json; json cfg = json::object(), over;                                                            // fdm/fdm.json is the source; a merged copy in aircraft.json only fills gaps, "fdm_overrides" there always wins
    try {
        if (std::ifstream a(dir + "/aircraft.json"); a) { json j = json::parse(a, nullptr, true, true); if (j.contains("fdm")) cfg = j["fdm"]; if (j.contains("fdm_overrides")) over = j["fdm_overrides"]; }
        if (std::ifstream f(dir + "/" + cfg.value("file", "fdm/fdm.json")); f) cfg.merge_patch(json::parse(f, nullptr, true, true));
        if (over.is_object()) cfg.merge_patch(over); if (!overridesJson.empty()) if (json o = json::parse(overridesJson, nullptr, true, true); o.is_object()) cfg.merge_patch(o);
        auto m = std::make_unique<fdm::JsbFlightModel>(dir, bus, std::move(env), std::move(cfg)); if (!m->ok()) { std::fprintf(stderr, "[fdm] JSBSim could not load the model in %s\n", dir.c_str()); return nullptr; } return m;
    } catch (const std::exception& e) { std::fprintf(stderr, "[fdm] %s: %s\n", dir.c_str(), e.what()); return nullptr; }
}
