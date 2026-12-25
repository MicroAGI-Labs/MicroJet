#include "Air.h"
#include <algorithm>
#include <cmath>
namespace fdm {
static double ramp(double x) { x = std::clamp(x, 0.0, 1.0); return x * x * (3 - 2 * x); }
double Microburst::strength(double t) const { const double a = t - t0; return a <= 0 ? 0 : a < grow ? ramp(a / grow) : 1 - ramp((a - grow - hold) / fade); }
P3 Microburst::wind(double px, double py, double pz, double t) const {
    const double dx = px - x, dy = py - y, r = std::hypot(dx, dy), h = std::max(0.0, pz - ground), k = strength(t); if (k <= 0 || r > 9 * R || h > 4000) return {};
    const double zs = zm / 0.22, ep = zm / 2.75, lam = k * umax / (0.2357 * R), g = std::exp(-(r / R) * (r / R)), a = std::exp(-h / zs), b = std::exp(-h / ep);      // z* and epsilon from the height of the strongest outflow
    const double ur = r < 1 ? 0 : lam * R * R / (2 * r) * (1 - g) * (a - b), top = 1 - ramp((h - 1500) / 1500); return {ur * dx / std::max(r, 1.0) * top, ur * dy / std::max(r, 1.0) * top, -lam * g * (ep * (b - 1) - zs * (a - 1)) * top};
}
WakeTrail WakeTrail::behind(double m, double span, double tas, double rho) { WakeTrail w; w.b0 = 3.14159265 / 4 * span; w.G0 = m * 9.81 / (rho * std::max(tas, 50.0) * w.b0); return w; }
double WakeTrail::circulation(double age, double turb) const {
    const double T = std::max(0.0, age) * G0 / (2 * 3.14159265 * b0 * b0), T2 = 4.2 - 2.8 * std::clamp(turb / 0.3, 0.0, 1.0); return G0 * (1 - 0.06 * std::min(T, T2)) * (T > T2 ? std::exp(-(T - T2) / 1.2) : 1);
}
void WakeTrail::step(double t, double dt, double turb, double we, double wn, double gz) {
    while (n.size() > 1 && circulation(t - n[1].t, turb) < 0.04 * G0) n.pop_front();
    for (auto& q : n) { q.p.x += we * dt; q.p.y += wn * dt; q.p.z = std::max(std::min(q.p.z, gz + 0.5 * b0), q.p.z - sinkRate(t - q.t, turb) * dt); }                      // near the ground they stop sinking at about half their distance
}
P3 WakeTrail::wind(const P3& q, double t, double turb) const {
    double best = 1e18, u = 0; size_t at = 0; if (n.size() < 2) return {};
    for (size_t i = 0; i + 1 < n.size(); i++) {
        const P3 &a = n[i].p, &b = n[i + 1].p; const double ex = b.x - a.x, ey = b.y - a.y, L2 = std::max(ex * ex + ey * ey, 1e-6), s = std::clamp(((q.x - a.x) * ex + (q.y - a.y) * ey) / L2, 0.0, 1.0), dx = a.x + s * ex - q.x, dy = a.y + s * ey - q.y, d = dx * dx + dy * dy;
        if (d < best) { best = d; at = i; u = s; }
    }
    if (best > 9 * b0 * b0) return {}; const Node &A = n[at], &B = n[at + 1]; auto mix = [u](double a, double b) { return a + u * (b - a); };
    const P3 c{mix(A.p.x, B.p.x), mix(A.p.y, B.p.y), mix(A.p.z, B.p.z)}; double hx = mix(A.hx, B.hx), hy = mix(A.hy, B.hy); const double hl = std::max(std::hypot(hx, hy), 1e-9); hx /= hl; hy /= hl;
    const double along = (q.x - c.x) * hx + (q.y - c.y) * hy, end = 1 - ramp((std::fabs(along) - 5) / b0); if (end <= 0) return {};                              // beyond the ends of the trail
    const double y = (q.x - c.x) * hy - (q.y - c.y) * hx, z = q.z - c.z, age = t - mix(A.t, B.t), G = circulation(age, turb) * end, rc = 0.035 * b0 + 0.12 * std::sqrt(std::max(age, 0.0)); double vy = 0, vz = 0;
    for (int s = -1; s <= 1; s += 2) { const double dy = y - s * 0.5 * b0, k = s * G / (2 * 3.14159265 * (dy * dy + z * z + rc * rc)); vy -= k * z; vz += k * dy; }        // seen from behind the right-hand vortex turns to the left, the other to the right: air sinks between them
    return {vy * hy, -vy * hx, vz};
}
std::vector<StormField::Cell> StormField::cells(double px, double py, double t, double reach) const {
    std::vector<Cell> r; if (storm < 0.1) return r; const double G = 24000, life = 2100; const int n = (int)std::ceil(reach / G), cx = (int)std::floor(px / G), cy = (int)std::floor(py / G);
    for (int i = cx - n; i <= cx + n; i++) for (int j = cy - n; j <= cy + n; j++) for (int gen = 0; gen < 2; gen++) {
        uint32_t h = seed * 2654435761u ^ (uint32_t)i * 73856093u ^ (uint32_t)j * 19349663u ^ (uint32_t)gen * 83492791u; auto rnd = [&] { h ^= h >> 15; h *= 2246822519u; h ^= h >> 13; h *= 3266489917u; h ^= h >> 16; h += 0x9E3779B9u; return (h >> 4) / 268435456.0; };
        const double ph = rnd() * life, cyc = std::floor((t + ph) / life); h ^= (uint32_t)(int64_t)cyc * 2971215073u; if (rnd() > 0.38 * storm) continue;                                                                    // most fields stay empty: about one cell in 1500 square kilometres at a time
        Cell c; c.x = (i + rnd()) * G; c.y = (j + rnd()) * G; c.R = 2200 + 2200 * rnd(); c.s = storm * (0.6 + 0.4 * rnd()); c.t0 = cyc * life - ph; c.stage = (t - c.t0) / life; if (std::hypot(c.x - px, c.y - py) > reach) continue;
        c.burst.x = c.x + (rnd() - 0.5) * c.R; c.burst.y = c.y + (rnd() - 0.5) * c.R; c.burst.R = 700 + 700 * rnd(); c.burst.umax = c.s * (13 + 12 * rnd()); c.burst.t0 = c.t0 + 0.40 * life; r.push_back(c);
    }
    return r;
}
StormField::Air StormField::at(double px, double py, double alt, double agl, double T, double t, bool echo) const {
    Air a; for (auto& c : cells(px, py, t, 14000)) {
        const double r2 = ((px - c.x) * (px - c.x) + (py - c.y) * (py - c.y)) / (c.R * c.R), grow = ramp(c.stage / 0.25) * (1 - ramp((c.stage - 0.55) / 0.35)), rain = ramp((c.stage - 0.18) / 0.2) * (1 - ramp((c.stage - 0.75) / 0.25)), h = (alt - base) / std::max(1000.0, top - base), in = ramp((h + 0.05) / 0.15) * (1 - ramp((h - 0.9) / 0.2));
        const double z = c.s * rain * std::exp(-r2 / 1.3) * (h < 0.45 ? 1 : 1 - 0.75 * ramp((h - 0.45) / 0.5)); a.dbz = std::max(a.dbz, 58 * z); if (echo) continue;
        const double core = c.s * std::exp(-r2), up = std::exp(-r2 / 0.35) * grow; a.wind.z += c.s * (24 * up * in * std::sin(3.14159265 * std::clamp(h * 0.9 + 0.1, 0.0, 1.0)) - 3 * std::exp(-r2 / 3) * (1 - std::exp(-r2 / 0.4)) * in); a.core = std::max(a.core, core * std::max(grow, rain) * std::max(in, 0.25));
        a.turb = std::max(a.turb, 1.6 * c.s * std::exp(-r2 / 1.8) * std::max(grow, rain) * (0.35 + 0.65 * in)); if (T < 0 || in > 0) a.lwc = std::max(a.lwc, 2.6 * c.s * up * in); a.iwc = std::max(a.iwc, 8.5 * c.s * std::exp(-r2 / 2.2) * std::max(grow, rain) * ramp((-T - 25) / 15) * in); a.hail = std::max(a.hail, ramp((58 * z - 33) / 14) * (h < 0 ? 0.4 : 1));
        const P3 w = c.burst.wind(px, py, agl, t); a.wind.x += w.x; a.wind.y += w.y; a.wind.z += w.z;
    }
    return a;
}
int shearAhead(const std::vector<Microburst>& bs, double px, double py, double hx, double hy, double t, bool landing, double* dist) {
    int lev = 0; double best = 1e9; for (auto& b : bs) {
        if (b.umax * b.strength(t) < 8) continue; const double dx = b.x - px, dy = b.y - py, along = dx * hx + dy * hy - 0.8 * b.R, off = std::fabs(dx * hy - dy * hx); if (along < -0.5 * b.R || along > 5 * 1852 || off > 0.6 * along + b.R) continue;
        const int l = off < 463 + 0.6 * b.R && along < (landing ? 1.5 : 3) * 1852 ? 3 : along < 3 * 1852 ? 2 : 1; if (l > lev || (l == lev && along < best)) { lev = l; best = along; }
    }
    if (dist) *dist = std::max(0.0, best); return lev;
}
}  // namespace fdm
