#pragma once
// Pieces from which the system pictures and the EICAS of all types are put together.
// Symbols: thick green line = pressure, current or flow; thin grey line = nothing there; circle with a bar = valve (bar along the line: open); amber = failed.
#include "Boeing.h"
namespace av::boeing {
const Col kDead = kWhite.dim(.42);
struct SynBase {
    Frame& f; Canvas& v; Props& p; double k; explicit SynBase(Frame& q) : f(q), v(q.v), p(q.p), k(lb(q.p) / 1000) {}
    double g(const std::string& n, double d = 0) { return p.gs(n, d); } bool on(const std::string& n, double d = 0) { return p.gs(n, d) > .5; }
    void flow(const std::vector<Pt>& q, bool live, Col c = kGreen) { v.poly(q, live ? c : kDead, live ? 8 : 2.6); }
    void valve(double x, double y, bool open, bool upright, bool live, bool fault = false, double r = 20) { const Col c = fault ? kAmber : open ? kGreen : kWhite; v.disc(x, y, r, kBack); v.circle(x, y, r, c, 3.4); const bool along = open == upright; along ? v.line(x, y - r, x, y + r, c, open && live ? 8 : 4) : v.line(x - r, y, x + r, y, c, open && live ? 8 : 4); }
    void box(double x, double y, double w, double h, const std::string& a, Col c, double sz = 20, const std::string& b = "") { v.fillRect(x - w / 2, y - h / 2, w, h, kBack); v.rect(x - w / 2, y - h / 2, w, h, c, 3.4); if (b.empty()) v.text(x, y, a, sz, c, C); else { v.text(x, y - h * .19, a, sz, c, C); v.text(x, y + h * .22, b, sz, c, C); } }
    static Col state(int s) { return s == 1 ? kGreen : s == 2 ? kAmber : s == 3 ? kCyan : kWhite; }      // 0 off, 1 working, 2 failed or no pressure, 3 armed
    void pump(double x, double y, const std::string& a, const std::string& b, int s, double w = 86) { box(x, y, w, 62, a, state(s), 17, b); }
    void head(const std::string& s, double x, double y, double sz = 22) { v.text(x, y, s, sz, kCyan, C); }
    void val(double x, double y, const std::string& s, const std::string& unit, Col c = kWhite, double sz = 26, Align a = RT) { v.text(x, y, s, sz, c, a); if (!unit.empty()) v.text(x + 7, y + sz * .13, unit, sz * .62, kCyan); }
};
// limits of the engines (certificates; aircraft/common/boeing/data): red lines and continuous limits of the gauges
struct EngLim { double n1, egt, egtC, n2, oilP, oilT, oilTr, start, diff, mlw; }; EngLim engLim(Props& p);      // the last two: highest cabin pressure difference (psi), highest landing weight (kg)
// ---- parts of the EICAS (Eicas.mm)
std::string degC(double t); void unitC(Canvas& v, double x, double y, double t, double sz, Col k); void messages(Frame& f, double x, double y, double w, int rows), gearBox(Frame& f, double x, double y), flaps(Frame& f, double x, double y, double h), cabin(Frame& f, double y0); double fuelTemp(Frame& f);
void column(Canvas& v, double x, double y, double h, double val, double lo, double hi, double redLo, double amLo, double amHi, double redHi, int dec, bool left, double boxW);      // vertical gauge with its reading
void thrustMode(Frame& f);      // air temperature, thrust limit in force, assumed temperature
} // namespace av::boeing
