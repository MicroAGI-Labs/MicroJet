#pragma once
// The unevenness of the ground under the wheels, and the bending of the fuselage that carries it to the cockpit.
#include <array>
#include "State.h"
namespace fdm {
// Height of the surface around its smooth shape: waves of 1 to 45 m whose spectrum falls with the square of the wave number (ISO 8608; runways measured by Houbolt).
// Amplitude 1 is a very good runway (class A, G(n0) = 16e-6 m3); taxiways and aprons are about 1.6, mown grass 6. Two crossed waves per band, so that every direction of travel finds some.
struct Roughness {
    struct Wave { double kn, ke, a, ph; }; std::array<Wave, 20> w;
    Roughness() {
        const double C = 16e-6 * sq(0.1 * 2 * kPi) / (2 * kPi), lo = 1.1, hi = 45; const int nb = 10;
        for (int i = 0; i < nb; i++) {
            const double l0 = lo * std::pow(hi / lo, i / (double)nb), l1 = lo * std::pow(hi / lo, (i + 1) / (double)nb), k = 2 * kPi / std::sqrt(l0 * l1), a = std::sqrt(C * (l1 - l0) / (2 * kPi)), th = 2.39996 * i;
            for (int c = 0; c < 2; c++) { const double t = th + c * 0.5 * kPi; w[(size_t)(2 * i + c)] = {k * std::cos(t), k * std::sin(t), a, 1.7 * i + 2.9 * c}; }
        }
    }
    double at(double n, double e, double& gn, double& ge) const { double z = 0; gn = ge = 0; for (auto& v : w) { const double p = v.kn * n + v.ke * e + v.ph, s = std::sin(p), c = std::cos(p) * v.a; z += v.a * s; gn += c * v.kn; ge += c * v.ke; } return z; }
};
// First vertical bending mode of the fuselage: 1 at the nose and the tail, slightly negative at the wing. The ends of a long aircraft go on nodding for a second or two after a bump or a firm touchdown.
// The frequency goes with the length (3.1 Hz for the A350-900) and the damping are estimates, Airbus does not publish them.
struct BodyBend {
    double hz = 3.1, q = 0, v = 0, a = 0; bool init = false;
    void step(double dt, double fNose, double fMain, double fBody, double mass) {
        const double M = 0.13 * mass, om = 2 * kPi * hz, f = (0.7 * fNose - 0.15 * fMain - 0.1 * fBody) / std::max(M, 1.0); if (!init) { q = f / (om * om); v = 0; init = true; }
        a = f - 2 * 0.035 * om * v - om * om * q; v += a * dt; q += v * dt; if (!std::isfinite(q)) { q = v = a = 0; init = false; }
    }
    double cockpit() const { return 0.85 * a; }                     // m/s2, up
};
}  // namespace fdm
