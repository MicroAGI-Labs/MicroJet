#pragma once
// Flight plans as the flight management pages handle them, shared by the MCDU of the A330/A340 and the MFD and tablet of the A350/A380.
#include "Canvas.h"
#include <algorithm>
#include <cstdlib>
#include <string>
#include <vector>
namespace av::fm {
struct Wp { std::string id; double la = 0, lo = 0, alt = 0; int ph = 1; double spd = 0; int hold = 0; double hcrs = 0, hmin = 0; };      // spd: speed limit kt; hold: 1 right, -1 left, inbound course (true), minutes of a straight leg (0 = standard)
struct Plan { std::vector<Wp> w; int act = 0; std::string dep, depRwy, dest, destRwy; };
inline double hav(double a, double b, double c, double d) { const double x = std::pow(std::sin((c - a) * kD2R / 2), 2) + std::cos(a * kD2R) * std::cos(c * kD2R) * std::pow(std::sin((d - b) * kD2R / 2), 2); return 2 * 3440.065 * std::asin(std::sqrt(clampd(x, 0, 1))); }      // NM
inline double brg(double a, double b, double c, double d) { const double l = (d - b) * kD2R; return wrap360(std::atan2(std::sin(l) * std::cos(c * kD2R), std::cos(a * kD2R) * std::sin(c * kD2R) - std::sin(a * kD2R) * std::cos(c * kD2R) * std::cos(l)) / kD2R); }
inline std::vector<std::string> split(const std::string& s, char c) { std::vector<std::string> r; size_t a = 0; for (;;) { const size_t b = s.find(c, a); r.push_back(s.substr(a, b == std::string::npos ? b : b - a)); if (b == std::string::npos) break; a = b + 1; } return r; }
inline bool number(const std::string& s, double& v) { if (s.empty()) return false; char* e = nullptr; v = std::strtod(s.c_str(), &e); return e && !*e; }
inline std::vector<Wp> points(const std::string& s) { std::vector<Wp> r; for (auto& q : split(s, ';')) { const auto f = split(q, ','); if (f.size() >= 5) { Wp w{f[0], atof(f[1].c_str()), atof(f[2].c_str()), atof(f[3].c_str()), atoi(f[4].c_str())}; if (f.size() >= 9) w.spd = atof(f[5].c_str()), w.hold = atoi(f[6].c_str()), w.hcrs = atof(f[7].c_str()), w.hmin = atof(f[8].c_str()); r.push_back(w); } } return r; }
inline std::string order(const Plan& P) { std::string q = fmt("SET %d|", P.act) + P.dep + "|" + P.depRwy + "|" + P.dest + "|" + P.destRwy + "|"; for (auto& w : P.w) q += w.id + fmt(",%.7f,%.7f,%.0f,%d,%.0f,%d,%.1f,%.1f;", w.la, w.lo, w.alt, w.ph, w.spd, w.hold, w.hcrs, w.hmin); return q; }      // what Sim::fmsRequest understands
inline double legMin(double typed, double altFt) { return typed > 0 ? typed : altFt > 14000 ? 1.5 : 1; }
// radius and straight leg (NM) of a hold flown at green dot speed at this height, as the flight guidance will size it
inline void holdSize(double gdKt, double altFt, double windKt, double minutes, double& r, double& l) { const double v = gdKt * (1 + altFt * 1.6e-5), V = (v + windKt) * .5144; r = std::max(900.0, V * V / (9.81 * .4040)) / 1852; l = clampd(minutes * v / 60, 1.6, 20); }
// a racetrack: fix, px per NM, inbound course on the screen (0 = up), +1 right turns, -1 left
inline void drawHold(Canvas& v, Pt fix, double k, double crs, int dir, double r, double l, Col c, bool dash) {
    const double ux = std::sin(crs * kD2R), uy = -std::cos(crs * kD2R), rx = -uy * dir, ry = ux * dir; std::vector<Pt> q; auto P = [&](double a, double y) { q.push_back({fix.x + (ux * a + rx * y) * k, fix.y + (uy * a + ry * y) * k}); };
    for (int i = 0; i <= 14; i++) { const double t = i * M_PI / 14; P(r * std::sin(t), r * (1 - std::cos(t))); } for (int i = 0; i <= 14; i++) { const double t = i * M_PI / 14; P(-l - r * std::sin(t), r * (1 + std::cos(t))); } P(0, 0);
    if (dash) { for (size_t i = 1; i < q.size(); i++) v.dash(q[i - 1].x, q[i - 1].y, q[i].x, q[i].y, c, 2.8, 12, 8); } else v.poly(q, c, 2.8, true);
}
} // namespace av::fm
