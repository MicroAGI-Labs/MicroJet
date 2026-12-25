#pragma once
#include <algorithm>
#include <cmath>
#include <string>
#include <vector>
#include "../../third_party/single/json.hpp"

namespace fdm {
using json = nlohmann::json;
constexpr double kPi = 3.14159265358979323846, kG = 9.80665, kKt = 1852.0 / 3600.0, kFt = 0.3048, kDeg = 180.0 / kPi, kRad = kPi / 180.0,
                 kNm = 1852.0, kLbf = 4.4482216152605, kLbm = 0.45359237, kGamma = 1.4, kRair = 287.05287;

inline double clamp(double v, double lo, double hi) { return v < lo ? lo : v > hi ? hi : v; }
inline double sat(double v, double m) { return clamp(v, -m, m); }
inline double lerp(double a, double b, double t) { return a + (b - a) * t; }
inline double smooth(double x, double a, double b) { double t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
inline double wrap180(double d) { d = std::fmod(d + 180.0, 360.0); return (d < 0 ? d + 360.0 : d) - 180.0; }
inline double wrap360(double d) { d = std::fmod(d, 360.0); return d < 0 ? d + 360.0 : d; }
inline double seek(double v, double target, double rate, double dt) { double d = rate * dt; return v < target ? std::min(v + d, target) : std::max(v - d, target); }
inline double lag(double v, double target, double tau, double dt) { return tau <= 0 ? target : v + (target - v) * (1 - std::exp(-dt / tau)); }
inline double sq(double v) { return v * v; }
inline double sgn(double v) { return v > 0 ? 1.0 : v < 0 ? -1.0 : 0.0; }

struct Table1 {
    std::vector<double> x, y;
    Table1() = default;
    Table1(std::vector<double> a, std::vector<double> b) : x(std::move(a)), y(std::move(b)) {}
    explicit Table1(const json& j) { for (auto& p : j) { x.push_back(p[0]); y.push_back(p[1]); } }
    double operator()(double v) const {
        if (x.empty()) return 0;
        if (v <= x.front()) return y.front();
        if (v >= x.back()) return y.back();
        size_t i = size_t(std::upper_bound(x.begin(), x.end(), v) - x.begin());
        return y[i - 1] + (y[i] - y[i - 1]) * (v - x[i - 1]) / (x[i] - x[i - 1]);
    }
    bool empty() const { return x.empty(); }
};

struct V3 {
    double x = 0, y = 0, z = 0;
    V3 operator+(const V3& o) const { return {x + o.x, y + o.y, z + o.z}; }
    V3 operator-(const V3& o) const { return {x - o.x, y - o.y, z - o.z}; }
    V3 operator*(double s) const { return {x * s, y * s, z * s}; }
    V3& operator+=(const V3& o) { x += o.x; y += o.y; z += o.z; return *this; }
};
inline double dot(const V3& a, const V3& b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 cross(const V3& a, const V3& b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline double norm(const V3& a) { return std::sqrt(dot(a, a)); }
inline V3 unit(const V3& a) { double n = norm(a); return n > 1e-12 ? a * (1 / n) : V3{0, 0, 0}; }
// body -> NED rotation for Euler angles (rad)
struct Rot {
    double m[3][3];
    Rot() : m{{1, 0, 0}, {0, 1, 0}, {0, 0, 1}} {}
    Rot(double ph, double th, double ps) {
        double cp = std::cos(ph), sp = std::sin(ph), ct = std::cos(th), st = std::sin(th), cs = std::cos(ps), ss = std::sin(ps);
        double r[3][3] = {{ct * cs, sp * st * cs - cp * ss, cp * st * cs + sp * ss}, {ct * ss, sp * st * ss + cp * cs, cp * st * ss - sp * cs}, {-st, sp * ct, cp * ct}};
        for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) m[i][j] = r[i][j];
    }
    V3 fwd(const V3& b) const { return {m[0][0] * b.x + m[0][1] * b.y + m[0][2] * b.z, m[1][0] * b.x + m[1][1] * b.y + m[1][2] * b.z, m[2][0] * b.x + m[2][1] * b.y + m[2][2] * b.z}; }
    V3 inv(const V3& n) const { return {m[0][0] * n.x + m[1][0] * n.y + m[2][0] * n.z, m[0][1] * n.x + m[1][1] * n.y + m[2][1] * n.z, m[0][2] * n.x + m[1][2] * n.y + m[2][2] * n.z}; }
};

// ISA helpers (static pressure <-> altitude in metres, calibrated airspeed)
inline double isaPressure(double h) { return h < 11000 ? 101325 * std::pow(1 - 2.25577e-5 * h, 5.25588) : 22632.06 * std::exp(-(h - 11000) / 6341.62); }
inline double pressureAlt(double p, double p0 = 101325) { double r = std::max(p, 1.0) / p0; double h = (1 - std::pow(r, 1 / 5.25588)) / 2.25577e-5; return h < 11000 ? h : 11000 - 6341.62 * std::log(p * 101325 / p0 / 22632.06); }
inline double casFromMach(double M, double p) { double qc = p * (std::pow(1 + 0.2 * M * M, 3.5) - 1); return 340.294 * std::sqrt(5 * (std::pow(qc / 101325 + 1, 2.0 / 7.0) - 1)); }
inline double machFromCas(double cas, double p) { double qc = 101325 * (std::pow(1 + 0.2 * (cas / 340.294) * (cas / 340.294), 3.5) - 1); return std::sqrt(5 * (std::pow(qc / std::max(p, 1.0) + 1, 2.0 / 7.0) - 1)); }

struct Rng { // xorshift128+, deterministic across platforms
    uint64_t a = 0x9E3779B97F4A7C15ull, b = 0xD1B54A32D192ED03ull;
    void seed(uint64_t s) { a = s * 0x9E3779B97F4A7C15ull + 1; b = s ^ 0xD1B54A32D192ED03ull; for (int i = 0; i < 8; i++) next(); }
    uint64_t next() { uint64_t x = a, y = b; a = y; x ^= x << 23; b = x ^ y ^ (x >> 17) ^ (y >> 26); return b + y; }
    double uni() { return double(next() >> 11) * (1.0 / 9007199254740992.0); }
    double gauss() { return std::sqrt(-2 * std::log(uni() + 1e-300)) * std::cos(2 * kPi * uni()); }
};
}  // namespace fdm
