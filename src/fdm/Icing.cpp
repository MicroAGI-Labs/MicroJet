#include "Icing.h"
namespace fdm {
double Icing::growth(double lwc, double mvd, double V, double T, double rho, double R, double* melt) {
    const double mu = 1.458e-6 * std::pow(T, 1.5) / (T + 110.4), Ts = T + 0.85 * V * V / 2010, h = 2.2 * 0.99 * 0.024 / (2 * R) * std::sqrt(rho * std::max(V, 1.0) * 2 * R / mu);       // temperature and heat transfer (rough surface) at the stagnation line
    if (melt) *melt = Ts > 273.15 ? 1000 * h * (Ts - 273.15) / (880 * 334e3) : 0; if (lwc <= 0 || V < 20 || Ts >= 273.15) return 0;
    const double d = mvd * 1e-6, K = 1000 * d * d * V / (18 * mu * R), Re = rho * V * d / mu, K0 = 0.125 + (K - 0.125) / (1 + 0.0967 * std::pow(Re, 0.6367)); if (K0 <= 0.125) return 0;
    const double a = 1.4 * std::pow(K0 - 0.125, 0.84), beta = a / (1 + a), m = beta * lwc * 1e-3 * V, f = clamp(3.2 * h * (273.15 - Ts) / (m * 334e3), 0, 1); return 1000 * f * m / 880;       // 3.2: evaporation, and a rough surface where the water that runs back freezes as horns (45 minutes of holding give about 7 cm, the shape used for certification)
}
void Icing::step(double dt, const State& s, const IceEnv& e, bool wh, const bool* eh, const EngineOut* eo, Engine* eng, Rng& rng) {
    const double lw = s.T < 233 ? 0 : e.lwc, V = s.tas; double melt = 0;                                                                                                          // below -40 C the drops are frozen and bounce off
    auto grow = [&](double& x, double R, double heat, double v, double T) { const double g = growth(lw, e.mvd, v, T, s.rho, R, &melt) + force; if (force > 0) melt = 0; x = std::max(0.0, x + (g - melt - heat - (lw <= 0 && force <= 0 ? 0.0002 : 0)) * dt); if (melt > 0) x *= std::exp(-dt / 40); return g; };
    bool any = false; for (int k = 0; k < s.lay.ne; k++) any |= eo[k].running; heat_ = lag(heat_, wh && any ? 1 : 0, 12, dt); grow(wing, 0.10, 0, V, s.T); grow(slat, 0.15, 1.5 * smooth(heat_, 0.5, 0.9), V, s.T); grow(tail, 0.07, 0, V, s.T);
    // detector: a vibrating probe reports every half millimetre and then melts it off; eight times without wing anti-ice, or large drops, means severe
    probe_ += (growth(lw, e.mvd, V, s.T, s.rho, 0.004) + force) * dt; clear += dt; if (probe_ > 0.5) { probe_ = 0; clear = 0; cyc_ = heat_ > 0.5 ? 0 : cyc_ + 1; } if (clear > 60) cyc_ = 0; if (heat_ > 0.5) cyc_ = 0; detected = clear > 60 || s.wow ? 0 : cyc_ >= 8 || e.mvd > 100 ? 2 : 1;
    for (int k = 0; k < s.lay.ne; k++) {
        if (!eo[k].running) { lip[k] = std::max(0.0, lip[k] - 0.01 * dt); fan[k] *= std::exp(-dt / 200); eng[k].fault.ice = eng[k].fault.iceLoss = 0; continue; }
        const double n = eo[k].n1, vf = lerp(45.0, 185.0, clamp(n / 100, 0, 1)), Tf = s.T + (V * V - vf * vf) / 2010; grow(lip[k], 0.12, eh[k] ? 0.5 : 0, vf, Tf); grow(fan[k], 0.05, 0, vf, Tf);              // the intake air has its own speed and temperature: ice also at +3 C on the ground
        if (eh[k] && lip[k] > 7) { ingest[k] = lip[k]; lip[k] = 0; } if (!eh[k] && lip[k] > 22 && rng.uni() < 0.01 * dt) { ingest[k] = lip[k]; lip[k] = 3; }                          // the heater loosens it in one piece; or it breaks off by itself
        if (thr_[k] >= 1 && fan[k] > 0) thr_[k] = 0.75 + 0.2 * rng.uni(); if (fan[k] > thr_[k] * 16 * sq(50 / std::max(n, 20.0))) { shed_[k] = 1; fan[k] *= 0.35; thr_[k] = 1; } shed_[k] *= std::exp(-dt / 9);     // the blades throw it off when it is heavy enough, never all at once
        eng[k].fault.ice = 0.10 * std::min(fan[k], 25.0) + 4.5 * shed_[k]; eng[k].fault.iceLoss = clamp(0.0022 * fan[k] + 0.0012 * lip[k], 0, 0.12);
    }
}
void Icing::loads(const State& s, double as, double cla, double S, double mac, double rx, double rz, V3& F, V3& M) const {
    const double t = thick(); cd = 0; if (t < 0.05 || s.tas < 20) return; const double k = effect(), al = s.alpha * kDeg, ai = as - stallLoss();
    const double over = std::max(0.0, al - (ai - 2)), dL = -0.025 * k * std::max(0.0, s.cl) - std::min(0.40 * k * std::max(s.cl, 0.8), 0.62 * cla * kRad * over * over / (over + 2)), dD = 0.0075 * (1 - std::exp(-t / 15)) + 0.0010 * k * sq(std::max(0.0, al - 4)) + 0.0016 * (1 - std::exp(-tail / 15));
    const double m = -0.10 * dL, ca = std::cos(s.alpha), sa = std::sin(s.alpha), qS = s.qbar * S; const V3 f{qS * (-dD * ca + dL * sa), 0, qS * (-dL * ca - dD * sa)}, r{-(rx - s.cgx), -s.cgy, -(rz - s.cgz)}; cd = dD; F += f; M += V3{0, m * mac * qS, 0} + cross(r, f);     // the outer wing loses its lift first: nose up
}
}  // namespace fdm
