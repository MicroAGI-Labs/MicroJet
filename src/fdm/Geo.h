#pragma once
// WGS84 <-> Swiss LV95 (EPSG:2056): rigorous CH1903+ (Bessel ellipsoid, 3-parameter shift) + swiss oblique Mercator; sub-millimetre self-consistent.
#include "Util.h"
namespace fdm::geo {
inline void toEcef(double lat, double lon, double h, double a, double e2, double& X, double& Y, double& Z) {
    double N = a / std::sqrt(1 - e2 * std::sin(lat) * std::sin(lat));
    X = (N + h) * std::cos(lat) * std::cos(lon); Y = (N + h) * std::cos(lat) * std::sin(lon); Z = (N * (1 - e2) + h) * std::sin(lat);
}
inline void fromEcef(double X, double Y, double Z, double a, double e2, double& lat, double& lon, double& h) {
    lon = std::atan2(Y, X); double p = std::hypot(X, Y); lat = std::atan2(Z, p * (1 - e2));
    for (int i = 0; i < 6; i++) { double N = a / std::sqrt(1 - e2 * std::sin(lat) * std::sin(lat)); h = p / std::cos(lat) - N; lat = std::atan2(Z, p * (1 - e2 * N / (N + h))); }
}
constexpr double wA = 6378137.0, wE2 = 0.0066943799901413165, bA = 6377397.155, bE2 = 0.006674372230614;
constexpr double dX = 674.374, dY = 15.056, dZ = 405.346;
struct Som {
    double phi0 = (46 + 57 / 60.0 + 8.66 / 3600) * kRad, lam0 = (7 + 26 / 60.0 + 22.5 / 3600) * kRad, R, alpha, b0, K, e = std::sqrt(bE2);
    Som() {
        double s = std::sin(phi0), c = std::cos(phi0);
        R = bA * std::sqrt(1 - bE2) / (1 - bE2 * s * s); alpha = std::sqrt(1 + bE2 / (1 - bE2) * c * c * c * c); b0 = std::asin(s / alpha);
        K = std::log(std::tan(kPi / 4 + b0 / 2)) - alpha * std::log(std::tan(kPi / 4 + phi0 / 2)) + alpha * e / 2 * std::log((1 + e * s) / (1 - e * s));
    }
};
inline const Som& som() { static const Som s; return s; }
inline void wgsToLv95(double latDeg, double lonDeg, double& E, double& N, double* convDeg = nullptr) {
    const Som& m = som(); double X, Y, Z, la, lo, h;
    toEcef(latDeg * kRad, lonDeg * kRad, 0, wA, wE2, X, Y, Z); fromEcef(X - dX, Y - dY, Z - dZ, bA, bE2, la, lo, h);
    double s = std::sin(la), S = m.alpha * std::log(std::tan(kPi / 4 + la / 2)) - m.alpha * m.e / 2 * std::log((1 + m.e * s) / (1 - m.e * s)) + m.K;
    double b = 2 * (std::atan(std::exp(S)) - kPi / 4), l = m.alpha * (lo - m.lam0);
    double lb = std::atan(std::sin(l) / (std::sin(m.b0) * std::tan(b) + std::cos(m.b0) * std::cos(l)));
    double bb = std::asin(std::cos(m.b0) * std::sin(b) - std::sin(m.b0) * std::cos(b) * std::cos(l));
    E = 2600000 + m.R * lb; N = 1200000 + m.R / 2 * std::log((1 + std::sin(bb)) / (1 - std::sin(bb)));
    if (convDeg) *convDeg = std::atan2(std::sin(m.b0) * std::sin(l) , std::cos(m.b0) * std::cos(b) + std::sin(m.b0) * std::sin(b) * std::cos(l)) * kDeg;  // grid north relative to true north
}
inline void lv95ToWgs(double E, double N, double& latDeg, double& lonDeg) {
    const Som& m = som(); double lb = (E - 2600000) / m.R, bb = 2 * (std::atan(std::exp((N - 1200000) / m.R)) - kPi / 4);
    double b = std::asin(std::cos(m.b0) * std::sin(bb) + std::sin(m.b0) * std::cos(bb) * std::cos(lb));
    double l = std::atan(std::sin(lb) / (std::cos(m.b0) * std::cos(lb) - std::sin(m.b0) * std::tan(bb)));
    double lo = m.lam0 + l / m.alpha, la = b;
    for (int i = 0; i < 8; i++) {
        double S = (std::log(std::tan(kPi / 4 + b / 2)) - m.K) / m.alpha + m.e * std::log(std::tan(kPi / 4 + std::asin(m.e * std::sin(la)) / 2));
        la = 2 * std::atan(std::exp(S)) - kPi / 2;
    }
    double X, Y, Z, lw, ow, h; toEcef(la, lo, 0, bA, bE2, X, Y, Z); fromEcef(X + dX, Y + dY, Z + dZ, wA, wE2, lw, ow, h);
    latDeg = lw * kDeg; lonDeg = ow * kDeg;
}
// local flat-earth offsets (metres) from a reference point - good to 1e-4 over 50 km
inline void offset(double lat0, double lon0, double lat, double lon, double& north, double& east) {
    double s = std::sin(lat0 * kRad), w = std::sqrt(1 - wE2 * s * s), M = wA * (1 - wE2) / (w * w * w), Nn = wA / w;
    north = (lat - lat0) * kRad * M; east = wrap180(lon - lon0) * kRad * Nn * std::cos(0.5 * (lat + lat0) * kRad);
}
inline void move(double lat0, double lon0, double north, double east, double& lat, double& lon) {
    double s = std::sin(lat0 * kRad), w = std::sqrt(1 - wE2 * s * s), M = wA * (1 - wE2) / (w * w * w), Nn = wA / w;
    lat = lat0 + north / M * kDeg; lon = lon0 + east / (Nn * std::cos(0.5 * (lat + lat0) * kRad)) * kDeg;
}
}  // namespace fdm::geo
