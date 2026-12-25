#pragma once
// Displays of the A330/A340 flight deck (six square display units, MCDUs, standby instrument, small windows). Colours, canvas and property helpers are those of the A350 suite.
#include "../a350/A350.h"
#include <algorithm>
namespace av::a330 {
using namespace av::a350;
// ---- engines
enum Param { P_EPR, P_N1, P_TPR };
struct EngType { Param par = P_EPR; bool n3 = true; double egtTo = 900, egtMct = 850, egtStart = 700, n1 = 99, n2 = 103.3, n3Max = 100; };
extern int g_param;                                          // what the engine file of the aircraft says (-1 = unknown)
EngType engType(Props&); void loadDeck(const std::string& aircraftDir);   // reads fdm/fdm.json and the engine file it names
inline double E(Props& p, int e, const char* k, double d = 0) { return p.gs("eng/" + std::to_string(e) + "/" + k, d); }
inline double tla(Props& p, int e) { return p.gs("controls/tla-" + std::to_string(e)); }
double primary(Props&, const EngType&, int e);               // value on the upper dial
double primaryAt(Props&, const EngType&, double thrPct);     // value that belongs to a thrust in per cent of the take-off thrust
double primaryMax(Props&, const EngType&);                   // at take-off thrust
struct Rating { std::string mode; double thr; bool flex; double temp; };
Rating rating(Frame&);
inline double vSpeed(Props& p, const char* typed, const char* model) { const double q = p.g(typed); return q > 0 ? q : p.g(model); }      // typed on the MCDU, else from the flight model
// the inertial and the air data unit a side shows: 1 captain, 2 first officer, 3 when the SWITCHING panel says so (0 CAPT ON 3, 1 NORM, 2 F/O ON 3)
inline int unitOf(Props& p, const char* sw, int side) { return std::lround(p.g(sw, 1)) == (side ? 2 : 0) ? 3 : side + 1; }
struct Source { bool att, hdg, nav, air; };                  // attitude, heading, speed over the ground and wind, air data
Source source(Props&, int side);
inline bool onGround(Props& p) { return p.on("gear/left/wow") || p.on("gear/right/wow"); }
// ---- six display units, 640 x 640 logical
void pfd330(Frame&, int side); void nd330(Frame&, int side); void ewd330(Frame&); void sd330(Frame&);
void setLongHull(bool);      // five pairs of doors (A340-600)
// ---- small screens
void isis330(Frame&); void fcuLeft(Frame&); void fcuRight(Frame&); void baroWindow(Frame&, int side); void rmpWindow(Frame&, int n); void clockFace(Frame&); void rudTrim(Frame&); void batVolts(Frame&); void xpdr(Frame&);
// ---- MCDU: the pages are made on the simulation thread (Mcdu330.mm) and travel as text lines on the bus, "mcdu/<n>/line/<0..13>"
void mcdu(Frame&, int n);                                    // 960 x 768 logical
extern std::string g_acName, g_engName; extern double g_wing;      // type, engine and wing area as the data files of the aircraft give them
class McduLogic;
McduLogic* newMcdu(); void deleteMcdu(McduLogic*); void stepMcdu(McduLogic*, PropertyBus&, double dt, const std::function<std::string(const std::string&)>& app);
} // namespace av::a330
