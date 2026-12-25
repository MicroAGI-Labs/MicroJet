#pragma once
// Small real-time DSP toolbox (no allocation, no locks).
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <memory>
#include <vector>
namespace snd {
constexpr int CB = 64;                 // control block (samples): everything is rendered in blocks of this size
constexpr float SR = 48000.f;
constexpr float kPi = 3.14159265358979f;

struct Rng {
    uint32_t s = 0x9E3779B9u;
    explicit Rng(uint32_t seed = 1) { s = seed * 2654435761u ^ 0x9E3779B9u; if (!s) s = 1; for (int i = 0; i < 8; i++) u(); }
    uint32_t u() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
    float w() { return (float)(int32_t)u() * (1.f / 2147483648.f); }                 // white, uniform -1..1 (rms 0.577)
    float uni() { return (float)(u() >> 8) * (1.f / 16777216.f); }
    float gauss() { return w() + w() + w(); }                                        // rms 1
};
// Zero-delay-feedback state-variable filter (A. Simper); coefficients are shared by the channels.
enum class Flt { LP, HP, BP, PK, LS, HS, LP1, HP1 };
struct SvfCoef {
    float g = 0, k = 1, a1 = 0, a2 = 0, a3 = 0, A = 1; Flt t = Flt::LP;
    void set(Flt type, float f, float q, float gainLin = 1) {
        t = type; f = std::clamp(f, 8.f, SR * 0.46f); g = std::tan(kPi * f / SR); k = 1.f / std::max(q, 0.05f); A = gainLin;
        if (t == Flt::LP1 || t == Flt::HP1) { a1 = g / (1 + g); return; }
        a1 = 1.f / (1.f + g * (g + k)); a2 = g * a1; a3 = g * a2;
    }
    double mag2(double f) const {                                                    // |H(f)|^2 of the digital filter
        double w = std::tan(M_PI * std::min(f, SR * 0.499) / SR) / g, w2 = w * w;
        if (t == Flt::LP1) return 1 / (1 + w2);
        if (t == Flt::HP1) return w2 / (1 + w2);
        double re = 1 - w2, im = k * w, d = re * re + im * im;
        switch (t) {
            case Flt::LP: return 1 / d;
            case Flt::HP: return w2 * w2 / d;
            case Flt::BP: return im * im / d;
            case Flt::PK: return (re * re + im * im * A * A) / d;
            case Flt::LS: return ((A - w2) * (A - w2) + im * im * A) / d;            // simple shelves: H = (A + sqrt(A) k s + s^2)/(1 + k s + s^2)
            case Flt::HS: return ((1 - A * w2) * (1 - A * w2) + im * im * A) / d;
            default: return 1;
        }
    }
};
struct SvfState {
    float z1 = 0, z2 = 0;
    void run(const SvfCoef& c, float* x, int n) {
        float ic1 = z1, ic2 = z2;
        if (c.t == Flt::LP1) { for (int i = 0; i < n; i++) { float v = (x[i] - ic1) * c.a1, y = v + ic1; ic1 = y + v; x[i] = y; } z1 = ic1; return; }
        if (c.t == Flt::HP1) { for (int i = 0; i < n; i++) { float v = (x[i] - ic1) * c.a1, y = v + ic1; ic1 = y + v; x[i] -= y; } z1 = ic1; return; }
        float m0 = 0, m1 = 0, m2 = 0;
        switch (c.t) {
            case Flt::LP: m2 = 1; break;
            case Flt::HP: m0 = 1; m1 = -c.k; m2 = -1; break;
            case Flt::BP: m1 = c.k; break;
            case Flt::PK: m0 = 1; m1 = (c.A - 1) * c.k; break;
            case Flt::LS: m0 = 1; m1 = c.k * (std::sqrt(c.A) - 1); m2 = c.A - 1; break;
            case Flt::HS: m0 = c.A; m1 = c.k * (std::sqrt(c.A) - c.A); m2 = 1 - c.A; break;
            default: break;
        }
        for (int i = 0; i < n; i++) {
            float v3 = x[i] - ic2, v1 = c.a1 * ic1 + c.a2 * v3, v2 = ic2 + c.a2 * ic1 + c.a3 * v3;
            ic1 = 2 * v1 - ic1; ic2 = 2 * v2 - ic2; x[i] = m0 * x[i] + m1 * v1 + m2 * v2;
        }
        z1 = std::fabs(ic1) < 1e-15f ? 0 : ic1; z2 = std::fabs(ic2) < 1e-15f ? 0 : ic2;
    }
    void reset() { z1 = z2 = 0; }
};
// Smooth random curve (cubic value noise), unit-ish rms, evaluated at control rate.
struct SlowNoise {
    float p[4] = {0, 0, 0, 0}, x = 0;
    void init(Rng& r) { for (float& v : p) v = r.gauss(); x = r.uni(); }
    float step(Rng& r, float hz) {
        x += hz * (float)CB / SR;
        while (x >= 1) { x -= 1; p[0] = p[1]; p[1] = p[2]; p[2] = p[3]; p[3] = r.gauss(); }
        float a = -0.5f * p[0] + 1.5f * p[1] - 1.5f * p[2] + 0.5f * p[3], b = p[0] - 2.5f * p[1] + 2 * p[2] - 0.5f * p[3], c = 0.5f * (p[2] - p[0]);
        return (((a * x + b) * x + c) * x + p[1]) * 1.15f;
    }
};
inline float dbToLin(float db) { return db <= -95.f ? 0.f : std::pow(10.f, db * 0.05f); }
// sin(2*pi*x) for any x, error < 2e-4, vectorises
inline float sin1(float x) {
    x = x - std::floor(x + 0.5f); float y = x * (8.f - 16.f * std::fabs(x)); return y * (0.775f + 0.225f * std::fabs(y));
}
inline float hermite(float a, float b, float c, float d, float t) {
    float c1 = 0.5f * (c - a), c2 = a - 2.5f * b + 2.f * c - 0.5f * d, c3 = 0.5f * (d - a) + 1.5f * (b - c); return ((c3 * t + c2) * t + c1) * t + b;
}
struct Sample {                        // planar float, normalised at load so that loops have unit rms (one-shots: unit peak)
    std::vector<float> d; int ch = 1, n = 0; float rms = 0, peak = 0; std::string name;
    const float* c(int i) const { return d.data() + (size_t)(ch == 1 ? 0 : i) * (size_t)n; }
};
}  // namespace snd
