#include "Ash.h"
namespace fdm {
double AshCloud::depth(double px, double py, double alt) const {
    if (!on) return -1e9; const double dx = px - x, dy = py - y, a = dx * hx + dy * hy, b = dx * hy - dy * hx; const double r = 0.8 * W, u = std::max(std::fabs(a) - L + r, 0.0), v = std::max(std::fabs(b) - W + r, 0.0);
    const double in = r - std::hypot(u, v), side = u > 0 || v > 0 ? in : r + std::min(L - r - std::fabs(a), W - r - std::fabs(b));   // rounded outline
    const double rim = 0.30 * (z1 - z0) * sq(clamp(1 - side / 9000, 0, 1));                                                           // the top falls off towards the edge
    return std::min({side, 3 * (alt - z0), 3 * (z1 - rim - alt)});
}
double AshCloud::at(double px, double py, double alt) const {
    const double d = depth(px, py, alt); if (d <= 0) return 0; const double dx = px - x, dy = py - y, n = 0.5 + 0.5 * std::sin(dx / 1900 + 1.3 * std::sin(dy / 2700)) * std::sin(dy / 2300 + alt / 900); return peak * smooth(d, 0, 1500) * (0.6 + 0.8 * n);
}
double Ash::t4(const EngineOut& o) { return (o.egt + 273.15) * (1.25 + 0.75 * clamp(o.n1 / 95, 0, 1)); }
double Ash::stick(double T) { return smooth(T, 1173, 1573); }
void Ash::reset(Rng& r) { *this = Ash(); for (double& v : var_) v = 0.85 + 0.35 * r.uni(); for (double& v : pv_) v = 0.7 + 0.8 * r.uni(); }
void Ash::step(double dt, double c, double tas, int ne, const bool* bleed, const EngineOut* eo, Engine* eng) {
    conc = c; dose += c * dt; scour += c * dt * std::pow(tas / 240, 3) / 45; for (int k = 0; k < 3; k++) pit[k] += tas > 60 ? c * dt * tas / 240 / (34 * pv_[k]) : 0;
    for (int k = 0; k < ne; k++) {
        const EngineOut& o = eo[k]; const double d = c * dt * var_[k];
        if (o.running) { cool_[k] = 0; const double s = stick(t4(o)); dep[k] += d * s / 85; top_[k] = std::max(top_[k], dep[k]); if (s < 0.02) dep[k] -= dep[k] * dt / 1200; }
        else { cool_[k] += dt; if (cool_[k] > 40) dep[k] += (0.12 * top_[k] - dep[k]) * dt / 280; }                                                           // the blades are cold: the glass is brittle and flakes off
        const double w = d * sq(o.n1 / 85); wear[k] += w; eng[k].fault.loss = std::min(0.9, eng[k].fault.loss + 0.0010 * w);
        eng[k].fault.block = std::max(0.0, dep[k] + 0.0012 * wear[k] - (bleed[k] && dep[k] > 0 ? 0.08 : 0));                                                    // air bled off the compressor gives back some margin
    }
}
}  // namespace fdm
