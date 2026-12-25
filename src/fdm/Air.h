#pragma once
// Air that moves by itself: downbursts and the wake vortices of aircraft. Positions in metres in any local east / north / up frame. Used by the app (which knows where they are) and by the tests.
#include <cstdint>
#include <deque>
#include <vector>
namespace fdm {
struct P3 { double x = 0, y = 0, z = 0; };
// Downburst: Oseguera and Bowles, "A simple, analytic 3-dimensional downburst model" (NASA TM-100632, 1988). R: radius of the downdraught, umax: strongest outflow (at 1.12 R, height zm).
struct Microburst {
    double x = 0, y = 0, ground = 0, R = 1000, umax = 18, zm = 45, t0 = 0, grow = 150, hold = 270, fade = 330;
    double strength(double t) const;
    bool over(double t) const { return t > t0 + grow + hold + fade; }
    P3 wind(double px, double py, double pz, double t) const;
};
// Trail of two counter-rotating vortices behind an aircraft: circulation from its weight, Burnham-Hallock cores, slow decay followed by a rapid one that starts earlier in turbulent air, sinking by mutual induction, drifting with the wind.
struct WakeTrail {
    struct Node { P3 p; double hx = 0, hy = 1, t = 0; };       // point between the vortices, flight direction, time of passage
    std::deque<Node> n; double G0 = 600, b0 = 50;
    static WakeTrail behind(double massKg, double span, double tas, double rho);
    void add(P3 p, double hx, double hy, double t) { n.push_back({p, hx, hy, t}); }
    double circulation(double age, double turb) const;
    double sinkRate(double age, double turb) const { return circulation(age, turb) / (2 * 3.14159265358979 * b0); }
    void step(double t, double dt, double turb, double windE, double windN, double groundZ);
    P3 wind(const P3& q, double t, double turb) const;
};
// Thunderstorm cells: one every 20-30 km where the weather is stormy, each with a life of half an hour: updraught, then hail, heavy rain and a downburst, then decay. The same place and time give the same cell.
class StormField {
public:
    double storm = 0, base = 1500, top = 11000; uint32_t seed = 1;          // strength 0..1 of the weather, cloud base and top (m MSL)
    struct Cell { double x, y, R, s, t0, stage; Microburst burst; };       // centre, radius (m), strength 0..1, time of birth, age 0..1
    std::vector<Cell> cells(double px, double py, double t, double reach) const;
    struct Air { P3 wind; double turb = 0, lwc = 0, iwc = 0, hail = 0, core = 0, dbz = 0; };
    Air at(double px, double py, double alt, double agl, double tempC, double t, bool echoOnly = false) const;
};
// Predictive windshear: 0 nothing, 1 within 5 nm, 2 caution, 3 warning, for a flight direction (unit vector) and the known downbursts
int shearAhead(const std::vector<Microburst>&, double px, double py, double hx, double hy, double t, bool landing, double* distM = nullptr);
}  // namespace fdm
