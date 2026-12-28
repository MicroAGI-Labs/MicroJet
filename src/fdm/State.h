#pragma once
// Shared state exchanged between the modules of one FlightModel instance. SI + radians unless a suffix says otherwise.
#include <array>
#include "Util.h"
namespace fdm {
constexpr int kEng = 4, kLegs = 5, kTanks = 4, kSpl = 8, kHyd = 4, kApu = kEng;   // room for the largest aircraft: engines (1..n from left to right), legs (nose, left, right, then centre or left and right body gear), tanks (left, right, centre, trim), spoilers per side, hydraulic systems (green, yellow, blue; Boeing: A, B, standby, or left, centre, right, or 1 to 4); kApu: place of the APU in the fire arrays
struct Layout {                                                                       // what the aircraft has (fdm.json). Defaults: a twin with two hydraulic systems, the A350
    int ne = 2, legs = 3, spl = 7, nh = 2, gen[4] = {0, 0, 1, 1}; V3 eng[kEng]; double hydP = 5000, hydLow = 2900, genKva = 100, apuKva = 150, extKva = 180, loadK = 1; bool pump[kHyd][kEng] = {}, trim = false, ties = false /* 747: a switch for every bus tie, two generators on the APU */, ehas = true, ratHyd = false, elecAuto = true, rev[kEng] = {true, true, true, true};   // gen: engine that drives generator n (-1: not fitted); ehas: electric actuators keep the surfaces alive without hydraulics; ratHyd: the ram air turbine presses the green system
    int gearH = 0, steerH = 1, brakeH[2] = {0, 1}, flapH[2] = {0, 1}, slatH[2] = {0, -1};   // hydraulic system of each user, -1: electric motor
    bool boeing = false; int crew = 2, elec[kHyd] = {0, 0, 0, 0}, elecBus[kHyd] = {0, 1, 1, 1}, ratH = 0; bool air[kHyd] = {}, rat = true, ratGen = false; int ctr = 0, irs = 3; bool pack3 = false;      // Boeing: electric pump of each system (0 as on the Airbus, 1 runs while its switch is on, 2 helps when the engine pump is weak, 3 only when armed), its bus, system pressed by the ram air turbine, pump driven by bleed air, turbine fitted; ctr: centre system with several pumps (1: two electric and two on bleed air, 777; 2: two electric, 757 and 787; 3: two electric and one on bleed air, 767); irs: switches of the inertial units (the 777 has one unit for all three)
    bool rops = false, ropsOne = false; double ropsDry = 3.3, ropsWet = 2.3, btvRef = 2.0, abHi = 0;   // runway overrun protection fitted; warns for the runway state the crew has selected (A350) or for dry and wet (A380); deceleration with full brakes on a dry and a wet runway, of brake to vacate, of autobrake HI at landing (0: no such setting), m/s2
    const char* genName[4] = {"1a", "1b", "2a", "2b"}; const char* genText[4] = {"1A", "1B", "2A", "2B"};
    Layout() { eng[0] = {26, -10.5, -2.8}; eng[1] = {26, 10.5, -2.8}; for (int h = 0; h < 2; h++) for (int e = 0; e < 2; e++) pump[h][e] = true; }
    explicit Layout(const json& c) : Layout() {
        boeing = c.contains("boeing"); if (boeing) crew = c["boeing"].value("crew", 2); const double y = c.value("engine_y", 10.5); eng[0].y = -y; eng[1].y = y; if (c.contains("damage") && c["damage"].contains("wing")) eng[0].x = eng[1].x = c["damage"]["wing"].value("engine_x", 26.0);
        if (c.contains("engines")) { ne = 0; for (auto& e : c["engines"]) if (ne < kEng) eng[ne++] = {e[0], e[1], e[2]}; }
        if (c.contains("reversers")) { for (bool& r : rev) r = false; for (int e : c["reversers"]) rev[e - 1] = true; }
        if (c.contains("gear")) legs = c["gear"].contains("body") ? 5 : c["gear"].contains("centre") ? 4 : 3; if (c.contains("surfaces") && c["surfaces"].contains("spoiler_arm")) spl = std::min(kSpl, (int)c["surfaces"]["spoiler_arm"].size()); trim = c.contains("fuel") && c["fuel"].value("trim_kg", 0.0) > 1;
        if (c.contains("rops")) { const json& r = c["rops"]; rops = true; ropsOne = r.value("one_state", false); ropsDry = r.value("dry", 3.3); ropsWet = r.value("wet", 2.3); btvRef = r.value("btv", 2.0); } if (c.contains("gear") && c["gear"].contains("brakes")) abHi = c["gear"]["brakes"].value("autobrake_hi", 0.0);
        const json s = c.value("systems", json::object()); genKva = s.value("gen_kva", 100.0); apuKva = s.value("apu_kva", 150.0); extKva = s.value("ext_kva", 180.0); loadK = s.value("load_scale", 1.0); ties = s.value("bus_ties", false); irs = std::clamp(s.value("irs", 3), 1, 3); pack3 = s.value("third_pack", false); if (s.contains("generators")) { static const char* const one[4] = {"1", "2", "3", "4"}; for (int g = 0; g < 4; g++) { gen[g] = s["generators"][(size_t)g]; if (gen[g] >= 0) genName[g] = genText[g] = one[gen[g]]; } }
        if (s.contains("hydraulics")) {
            const json& h = s["hydraulics"]; hydP = h.value("psi", 5000.0); hydLow = h.value("low_psi", 0.58 * hydP); ehas = h.value("electric_actuators", true); ratHyd = h.value("rat_green", false); elecAuto = h.value("electric_auto", true); nh = (int)h["pumps"].size(); for (auto& r : pump) for (bool& b : r) b = false; for (int k = 0; k < nh && k < kHyd; k++) for (int e : h["pumps"][(size_t)k]) pump[k][e - 1] = true;
            gearH = h.value("gear", 0); steerH = h.value("steering", 1); auto two = [&](const char* n, int* v) { if (h.contains(n)) for (size_t k = 0; k < 2; k++) v[k] = h[n][k]; }; two("brakes", brakeH); two("flaps", flapH); two("slats", slatH); rat = h.value("rat", true); ratH = h.value("rat_system", 0); ratGen = h.value("rat_generator", false); ctr = h.value("centre_pumps", 0); if (h.contains("electric")) for (size_t k = 0; k < h["electric"].size() && k < (size_t)kHyd; k++) elec[k] = h["electric"][k]; if (h.contains("electric_bus")) for (size_t k = 0; k < h["electric_bus"].size() && k < (size_t)kHyd; k++) elecBus[k] = h["electric_bus"][k]; if (h.contains("air_pump")) for (size_t k = 0; k < h["air_pump"].size() && k < (size_t)kHyd; k++) air[k] = h["air_pump"][k];
        }
    }
    int hydOf(int e) const { if (nh == 2) return side(e); for (int h = nh - 1; h > 0; h--) if (pump[h][e]) return h; return 0; }      // the hydraulic system that suffers when engine e comes apart
    int side(int e) const { return eng[e].y > 0; }                                    // 0: left wing, 1: right wing
    int engineAt(double y) const { int b = 0; for (int e = 1; e < ne; e++) if (std::fabs(eng[e].y - y) < std::fabs(eng[b].y - y)) b = e; return b; }
};
struct Inputs {
    double pitch = 0, roll = 0, yaw = 0, tla[kEng] = {0, 0, 0, 0}, flaps = 0, gear = 1, speedbrake = 0, brakeL = 0, brakeR = 0, tiller = 0;
    bool spoilersArmed = false, parkBrake = false, master[kEng] = {false, false, false, false}; int startSel = 0, autobrake = 0; double autobrakeSel = 0; double pitchTrim = 0;      // engines that do not exist repeat the levers of the others
    double tlaMin() const { return std::min(std::min(tla[0], tla[1]), std::min(tla[2], tla[3])); } double tlaMax() const { return std::max(std::max(tla[0], tla[1]), std::max(tla[2], tla[3])); }
};
struct State {
    Layout lay; double t = 0;
    double lat = 0, lon = 0, alt = 0, groundElev = 0, agl = 0, ra = 0;                 // deg, deg, m MSL (cg), m, m cg above ground, m main wheels (extended, level) above ground
    int groundType = 0;
    double phi = 0, theta = 0, psi = 0, p = 0, q = 0, r = 0;                           // rad, rad/s body
    double pdot = 0, qdot = 0, rdot = 0;
    V3 uvw, vNed, aBody;                                                              // ground-relative body velocity, NED velocity, specific force (m/s^2) body axes at cg
    double nx = 0, ny = 0, nz = 1, nzS = 1, gEff = 1;                                           // body axes; nzS: along lift axis; gEff: apparent gravity (latitude, altitude, Coriolis) / 9.80665
    double alpha = 0, beta = 0, mach = 0, qbar = 0, tas = 0, cas = 0, gs = 0, vs = 0, gamma = 0, gamA = 0, track = 0, vdot = 0;   // gamma: path over the ground; gamA: path through the air mass (mean wind), sin(gamA) = vs / TAS; vdot: d(TAS)/dt low-passed
    V3 uvwA;                                                                          // body axes, m/s: velocity in the air mass (mean wind, without gusts)
    double p0 = 101325, T = 288.15, rho = 1.225, soundSpeed = 340, tat = 288.15, press = 101325, pAlt = 0;             // pAlt m (1013)
    double mass = 200000, cgx = 31, cgy = 0, cgz = -0.8, cgPct = 28, Ixx = 1e7, Iyy = 2e7, Izz = 3e7;
    double cl = 0, cd = 0, energyRate = 0;                                            // energyRate = sin(gamma_air) + vdot/g
    bool wow = false, wowNose = false, wowL = false, wowR = false; double wowTime = 0, airTime = 0;
    double magvar = 0;
    V3 windNed;
};
struct Surfaces {   // degrees, + = trailing edge down; rudder + = TE right; stab + = nose-up trim; spoilers + = up
    double ailLI = 0, ailLO = 0, ailRI = 0, ailRO = 0, elevL = 0, elevR = 0, rudder = 0, stab = 0, flap = 0, slat = 0, droop = 0, ailDroop = 0, spDroop = 0;
    std::array<double, kSpl> spL{}, spR{};
    double conf = 0;                                                                  // aerodynamic configuration index 0..5 interpolated from slat/flap angle
    bool gndSpoilers = false;
};
struct SurfaceCmd {
    double ailLI = 0, ailLO = 0, ailRI = 0, ailRO = 0, elev = 0, rudder = 0, stab = 0;
    std::array<double, kSpl> spL{}, spR{};
};
struct Guidance {   // autopilot / flight director -> control law
    bool ap = false, rollout = false, flare = false, align = false; double nzCmd = 1, phiCmd = 0, thetaFd = 0, phiFd = 0, betaCmd = 0, rudderCmd = 0;
    bool fdPitch = false, fdRoll = false;
};
struct Speeds { // m/s CAS
    double vls = 0, vmax = 0, vfeNext = 0, vapp = 0, f = 0, s = 0, gd = 0, v1 = 0, vr = 0, v2 = 0, vsw = 0, vprot = 0, vref = 0, vs1g = 0, vfloor = 0, target = 0;
    std::array<double, 6> vsConf{}; double man = 0, up = 0; std::array<double, 12> manV{}; int det = 0, ldgDet = 0; bool landing = false;      // Boeing: manoeuvring speed of the present flap position, with flaps up and of every detent; flap detent, the one planned for landing, landing flaps out
};
struct EngineOut {
    double n1 = 0, n2 = 0, n3 = 0, thr = 0, egt = 15, ff = 0, thrust = 0, epr = 1, eprInd = 1, oilP = 0, oilT = 15, oilQ = 22, vib = 0, rev = 0, fanAngle = 0, used = 0;
    bool running = false, starting = false; double maxThrust = 1, idleThrust = 0; int bangs = 0; bool surging = false, seized = false;   // bangs: compressor surges so far
};
struct Hydraulics { double green = 0, yellow = 0, blue = 0, fourth = 0; double psi(int h) const { return h == 0 ? green : h == 1 ? yellow : h == 2 ? blue : fourth; } double& psi(int h) { return h == 0 ? green : h == 1 ? yellow : h == 2 ? blue : fourth; } bool on(int h) const { return psi(h) > 1500; } bool any() const { return best() > 1500; } double best() const { return std::max(std::max(green, fourth), std::max(yellow, blue)); } };     // psi; a system that is not fitted stays at zero
struct SystemsOut {
    Hydraulics hyd; bool acPower = false, dcPower = true; double bleed[kEng] = {0, 0, 0, 0}, apuBleed = 0; bool startAir[kEng] = {false, false, false, false};
    bool acBus[4] = {true, true, true, true}, ac[2] = {true, true}, dcEmer[2] = {true, true}, dc2 = true; double duct[2] = {0, 0};     // AC 1A 1B 2A 2B, side 1 / 2, emergency direct current 1 / 2, DC 2; bleed ducts left / right (psi)
    double apuN = 0, apuEgt = 15; bool apuAvail = false;
};
struct LawInfo { double yawDamper = 0; std::string law = "NORMAL", phase = "GROUND"; bool sbInhibit = false, alphaProt = false, highSpeedProt = false, bankProt = false, alphaFloor = false; double alphaProtDeg = 12, alphaFloorDeg = 13, alphaMaxDeg = 15, alphaStallDeg = 16, alphaWarnDeg = 15; double trimRate = 0, trimRefKt = 0, tacDeg = 0, feetTrim = 0 /* 727 to 767: what the feet of the second pilot held when he hands over, as a share of the rudder trim, for one step */; double feet = 0, rudTrim = 0; /* A330, A340: how much of an engine failure is left to the feet of the pilot (0..1); rudder trim (deg) that the autopilot or the trim help leaves behind */ double pedalUse = 1; /* share of the pedal travel that does something at this speed; beyond it the rudder or the sideslip demand is at its limit */ };      // Boeing: stabiliser running (deg/s), trim reference speed, rudder of the thrust asymmetry compensation
enum Reset { R_PRIM, R_SEC, R_FCDC, R_ADR, R_IR, R_FMS, R_CDS, R_AESS, R_ATC, R_RMP, R_LGERS, R_BRK, R_SFCC, R_CIDS, R_AFS, R_OIS, R_FWS, R_BMC, R_PACK, R_CPCS, R_AVS, R_VCS, R_TCS, R_SLAT, R_TRE, R_FQMS, R_EIPA, R_EIPB, R_AICU, R_DSMS, R_N };
struct Faults {     // what is broken: written by Damage (and by the crew through switches), read by everybody else.  [2]: left, right; [kEng]: engine; [kHyd]: green, yellow, blue
    double wingCut[2] = {99, 99}, crack[2] = {0, 0}, finCut = 99, finCrack = 0, noseCut = 0; bool cargoDoor = true;       // span / height (m) at which the wing / fin is broken off, damage 0..1 of the remaining structure
    bool tail = true, stab[2] = {true, true}, elev[2] = {true, true}, rudder = true, ailIn[2] = {true, true}, ailOut[2] = {true, true}, flap[2][2] = {{true, true}, {true, true}}, slat[2] = {true, true}, sp[2][kSpl];   // still there and connected
    bool flapJam = false, slatJam = false, frls = false, engOn[kEng] = {true, true, true, true};
    double hydLeak[kHyd] = {0, 0, 0, 0}, hydQty[kHyd] = {100, 100, 100, 100}, fuelLeak[kTanks] = {0, 0, 0, 0}, fuelFloor[kTanks] = {0, 0, 0, 0}, engLeak[kEng] = {0, 0, 0, 0}, hull = 0, icePitot[3] = {0, 0, 0};    // litres/s, %, kg/s per tank and where the leak stops, kg/s behind the engine valve, hole in the pressure hull (m2), pitot blockage 0..1
    bool gen[4] = {true, true, true, true}, apuGen = true, apu = true, pack[2] = {true, true}, bleed[kEng] = {true, true, true, true}, adr[3] = {true, true, true}, pump[kHyd] = {true, true, true, true}, antiskid = true, nws = true, prim[3] = {true, true, true}, sec[3] = {true, true, true};
    double fire[kEng + 1] = {}, fireT[kEng + 1] = {}, tankFire = 0; bool det[kEng + 1] = {}, lpShut[kEng] = {}, bottle[kEng + 1][2] = {{true, true}, {true, true}, {true, true}, {true, true}, {true, true}};      // engines, then the APU (kApu): intensity 0..1, time burning, detection loops, fuel valve closed by the fire push-button, extinguisher bottles left
    double flutter = 0, flutterPh = 0, shake = 0;                                     // wing-tip amplitude (m), phase, vibration of the airframe 0..1
    double cargo[2] = {0, 0}, cargoT[2] = {0, 0}; bool cargoDet[2] = {false, false}, cargoBottle = true, cargoSup[2] = {false, false};     // fire in the forward / aft cargo hold: intensity, time, smoke detected, bottles full, hold filled with agent
    bool wingAiOff = false, primOff[3] = {false, false, false}, secOff[3] = {false, false, false}, adrOff[3] = {false, false, false}; int irLost = 0; bool rst[2][R_N] = {};     /* computers without supply: reset button pulled, or still starting up; order as on the panel (enum Reset) */ bool spOff[kSpl] = {};          // switched off by the crew; inertial units without attitude
    bool primOk(int k) const { return prim[k] && !primOff[k]; } bool secOk(int k) const { return sec[k] && !secOff[k]; } bool adrOk(int k) const { return adr[k] && !adrOff[k]; }
    int law = 0; bool lost = false, damaged = false; std::string lostWhy;             // least degraded control law still possible; aircraft destroyed
    Faults() { for (auto& a : sp) for (bool& b : a) b = true; }
};
}  // namespace fdm
