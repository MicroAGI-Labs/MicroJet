#pragma once
#include <functional>
// Landing gear: gas/oil struts with unsprung mass, bogie pitch, ten individually spinning wheels with transient (relaxation-length) tyres, carbon brakes
// with heat sinks, anti-skid, autobrake, nose-wheel steering, retraction sequence and structural contact / damage detection.
#include "State.h"
#include "Surface.h"
namespace fdm {
struct GroundPlane { double elev = 0; V3 up{0, 0, -1}; int type = 0; double pn = 0, pe = 0, amp = 0; bool lights = false; double s = 0, y = 0, cd = 1, sd = 0, len = 0, gap = 15, off = 0, lh = 0; };     // height (m MSL) at the leg position, unit normal in NED (up); place in the pattern of unevenness (m north, east) and its size; place on the runway with its centre-line lights
struct GearIn {
    double brakeL = 0, brakeR = 0, tiller = 0, pedal = 0, steerAuto = 0; bool park = false; int autobrake = 0; double abDecel = -1; bool abFull = false, landHi = false, abRamp = false /* Boeing landing settings: the deceleration asked for builds up */;     /* deceleration asked for (-1: that of the setting), full pressure (runway overrun protection), HI chosen for the landing instead of the rejected take-off */  bool gndSpoilers = false, hydGear = true, hydBody = true, hydSteer = true, hydBrake = true, gearDown = true, steerAutoOn = false, toLogic = false, gravity = false, gravityW = false /* the same for the wing legs: a switch of its own in the 747 */, inhibit = false, nws = true, fan = false, bayDoor = false; double accu = 5000;   // fan: brake cooling fans, bayDoor: main gear doors opened on the ground, accu: brake accumulator pressure (psi), gravity: extension switch, inhibit: too fast to open the doors
    double wet = 0, water = 0 /* standing water, mm */, tSince = 0 /* s since the ground was sampled */, tla = 0; bool tug = false; double tugSteer = 0, tugV = 0;   // pushback tug at the nose wheel: steering angle (deg) and speed (m/s, positive backwards)
};
class Gear {
public:
    explicit Gear(const json& cfg);
    void init(bool down);
    double solveStance(State& s, const GroundPlane* g, double& theta);     // returns cg height above the plane under the cg; fills strut states
    V3 staticLoads(double h, double theta, const State& s, double& moment);
    std::function<bool(double north, double east, GroundPlane&)> probe;       // ground at an offset (m) from the cg position
    void step(double dt, State& s, const GearIn&, const GroundPlane* g, V3& F, V3& M);   // body-axis force (N) / moment about cg (N m)
    struct Leg {
        V3 pos; bool bogie = false; double C, L, F0, c1, c2, c2r, mu, stroke;               // pos: axle, fully extended, aircraft frame
        double s = 0, sd = 0, bp = 0, bpd = 0, load = 0, steer = 0, ext = 1, door = 0, maxLoad = 3e6, burst = 8e5 /* load on one wheel that bursts the tyre, N */; bool wow = false, collapsed = false;
        double strength = 1, peak = 0, side = 0, sidePeak = 0; bool doorLost = false, jam = false, flatStrut = false;   // damage: remaining strength, highest vertical / side load since the last look (N), extension mechanism stuck, strut without gas
        int first = 0, count = 0;
    } leg[kLegs]; int n = 3;                                                               // nose, left, right; then a centre leg or left and right body legs
    struct Wheel { double dx, dy, R, kt, I; int leg; bool braked, aft; double w = 0, ang = 0, ux = 0, uy = 0, N = 0, brk = 0, temp = 15, slip = 0, lim = 1, ks = 8; double flat = 0, skid = 0, rim = 15, vp = 60, wid = 0.4; };   // flat 0..1, scrubbing energy in the tread (J), wheel rim temperature (C)
    std::vector<Wheel> wheel;
    struct Contact { std::string name; V3 p; double k; std::string kind; bool hit = false; double sink = 0; V3 p0; double d = 0, v = 0, Fn = 0, E = 0, maxSink = 0; int type = 0, touches = 0; bool gone = false; };   // depth (m), sliding speed, normal force, friction energy so far (J), hardest touch (m/s)
    std::vector<Contact> contacts;
    double onLights = 0, planing = 0;                                                       // 0..1: a nose wheel runs over the centre-line lights; the tyres ride on water
    std::string event; bool antiskid = true, brakesOk = true;                             // notable event; loads and contacts are judged by Damage
    double abT_ = 0, tdSink = 0; int tdSeq = 0; double tdNz = 1, tdRoll = 0, tdPitch = 0, tdDrift = 0, tdLat = 0; int autobrakeActive = 0; double maxBrakeTemp() const;
    double tailGap = 99;                                                                    // height of the lowest point of the tail above the ground (m, below 30 m)
    double bogieTrim = 9 * kRad; bool downLocked() const { for (int i = 0; i < n; i++) if (leg[i].ext < 0.999) return false; return true; }
    int sideOf(int i) const { return leg[i].pos.y > 0.5 ? 1 : 0; }                         // whose brake pedal and whose wing
    int legUnder(const V3& p) const { return p.y < -1 ? 1 : p.y > 1 ? 2 : p.x < noseX_ ? 0 : 1; }
private:
    Roughness rough_; double gas(const Leg&, double s) const;
    void retract(double dt, const State&, const GearIn&);
    double asSlip_ = 0.085 /* wheel slip the anti-skid holds */, tMaxBrake_, brakeMass_, brakeCp_, steerMax_, pedalSteer_, steerRate_, abDecel_[4], abPress_ = 0; bool abWasGs_ = false, wasWow_ = true; double airT_ = 0, noWowT_ = 0;
    double pedL_ = 0, pedR_ = 0, kLong_, sigma_, noseX_ = 15, bodySteer_ = 0, aftSteer_ = 0, trim_[kLegs] = {};
};
}  // namespace fdm
