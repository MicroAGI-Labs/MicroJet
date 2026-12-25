#pragma once
// A holding pattern as the flight management computer flies it: a racetrack fixed to the ground, large enough that the wind never asks for more than the normal bank.
// Axes at the fix: a = along the inbound course (positive beyond the fix), y = to the right of it. The entry follows the ICAO sectors: direct, offset (30 degrees), parallel.
#include "Util.h"
#include <algorithm>
#include <cmath>
namespace fdm {
struct HoldPath {
    enum Phase { Off, TurnOut, Outbound, TurnIn, Inbound, Offset, ParTurn, ParOut, ParIn };
    Phase ph = Off; int dir = 1, laps = 0, entry = 0; bool exit = false;      // dir: 1 right turns, -1 left; entry: 0 direct, 1 offset, 2 parallel
    double c = 0, R = 3000, L = 7000, y0 = 0;                                 // inbound course rad, radius m, straight leg m, line of the parallel leg
    double crs = 0, xt = 0, ff = 0, left = 0; int turn = 0;                   // for the guidance: course, distance right of it, bank of the curve, way left to the fix; turn: a full turn to this side
    void size(double tas, double wind, double headwindIn, double bank, double minutes) { const double V = tas + wind; R = std::max(900.0, V * V / (kG * std::tan(bank * 0.88))); L = clamp(minutes * 60 * std::max(55.0, tas - headwindIn), 3000, 37000); }
    void start(double track, double y) { const double t = dir * std::remainder(track - c, 2 * M_PI) * 180 / M_PI; laps = 0; exit = false; entry = t >= -70 && t < 110 ? 0 : t >= 110 || t < -179.9 ? 1 : 2; ph = entry == 0 ? TurnOut : entry == 1 ? Offset : ParTurn; y0 = y; }
    // position in the axes of the hold, track rad, ground speed; true = inbound with the exit wanted: from here the fix is an ordinary waypoint again
    bool step(double a, double y, double track, double gs) {
        const double lead = 2.3 * gs, out = c + M_PI, over = 330 * M_PI / 180; ff = 0; turn = 0;      // lead: way flown while the wings roll into a turn
        auto rest = [&](double to, int side) { const double r = std::fmod(side * (to - track), 2 * M_PI); return r < 0 ? r + 2 * M_PI : r; };      // turn still to go to this side, 0 .. 2 pi
        // along the half circle around (ca, dir * R); far from it a full turn. True when the turn is done
        auto arc = [&](double ca, double to) {
            const double dy = y - dir * R, da = a - ca, tg = c + std::atan2(dy, da) + dir * M_PI / 2, e = dir * (R - std::hypot(da, dy)), q = rest(to, dir); const bool on = std::fabs(e) < 0.3 * R && std::fabs(std::remainder(track - tg, 2 * M_PI)) < 0.45;
            crs = tg; xt = e; if (on) ff = dir * std::atan(gs * gs / (kG * R)); else turn = dir; if (q >= (on ? 0.10 : 0.5) && q <= over) return false; ff = 0; turn = 0; return true;
        };
        for (int k = 0; k < 4; k++) switch (ph) {
            case Off: return false;
            case TurnOut: left = R * std::min(M_PI, rest(out, dir)) + 2 * L + M_PI * R; if (!arc(0, out)) return false; ph = Outbound; break;
            case Outbound: crs = out; xt = dir * 2 * R - y; left = std::max(0.0, a + L) + M_PI * R + L; if (exit && a < -lead) L = std::min(L, lead - a); if (a > lead - L) return false; ph = TurnIn; break;
            case TurnIn: left = R * std::min(M_PI, rest(c, dir)) + L; if (!arc(-L, c)) return false; ph = Inbound; break;
            case Inbound: crs = c; xt = y; left = std::max(0.0, -a); if (exit) return true; if (a > -lead) { laps++; ph = TurnOut; break; } return false;
            case Offset: { const double k = M_PI - dir * M_PI / 6; crs = c + k; xt = y * std::cos(k) - a * std::sin(k); left = 2 * L + M_PI * R; if (dir * y < 1.6 * R && !(exit && a < -lead)) return false; L = std::max(lead, -a); ph = TurnIn; break; }
            case ParTurn: turn = -dir; crs = out; xt = 0; left = 2 * L + M_PI * R; { const double q = rest(out, -dir); if (q >= 0.4 && q <= over) return false; } ph = ParOut; turn = 0; y0 = y - dir * 0.1 * R; break;
            case ParOut: crs = out; xt = y0 - y; left = std::max(0.0, a + std::max(L, 3 * R)) + 2 * M_PI * R + 2 * R; if (a > -std::max(L, 3 * R)) return false; ph = ParIn; break;
            case ParIn: turn = -dir; crs = c; xt = y; left = M_PI * R + std::max(0.0, -a); { const double q = rest(c, -dir); if (q >= 0.5 && q <= over) return false; } ph = Inbound; turn = 0; break;
        }
        return false;
    }
};
} // namespace fdm
