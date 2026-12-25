#pragma once
// Shared by the pages of the multifunction display (Mfd.mm, MfdPages.mm).  Half a screen, 634 x 800.
// controls/mfd-l-page, controls/mfd-r-page: 0 = left F-PLN, right PERF; 1 F-PLN, 2 PERF, 3 FUEL&LOAD, 7 DIR TO, 8 INIT, 9 SEC INDEX, 12 ARRIVAL, 13 DEPARTURE, 14 POSITION, 15 HOLD (4 to 11: see also Mfd380.mm)
#include "A350.h"
#include "../Fmplan.h"
#include <algorithm>
namespace av::a350 {
constexpr double kTx = 15.5;
void field(Canvas& v, double x, double y, double w, const std::string& s, Col k = kCyan, bool box = true, Align a = RT, double sz = kTx);
void efield(Frame& f, double x, double y, double w, const std::string& id, const std::string& s, Col k = kCyan, Align a = RT);      // a field that takes text (FmsUi::commit knows the names)
void press(Frame& f, double x, double y, double w, double h, const std::string& s, double size, const std::string& act, int arrow = 0, bool lit = false);      // a button that does something
void radio(Frame& f, double x, double y, const std::string& s, bool on, const std::string& act);
void unit(Canvas& v, double x, double y, const char* u); std::string clock(double s, bool colon = true);
void header(Frame& f, const char* page, int tab, int side); void footer(Frame& f, int side);
inline const char* lr(int side) { return side ? "r" : "l"; } inline std::string to(int side, int page) { return fmt("page %s %d", lr(side), page); }
inline bool tmpy(Props& p) { return p.on("fms/tmpy"); }
double tripNm(Props& p); double tripKg(Props& p);      // rest of the route, and roughly the fuel for it
void mfdPage(Frame& f, int side); void menus(Frame& f, int side, double low);      // the page, and the open menus on top of it; low: how much further down the foot of the screen is
void initPage(Frame& f, int side); void directTo(Frame& f, int side); void secondary(Frame& f, int side); void arrival(Frame& f, int side, bool dep); void position(Frame& f, int side); void holdPage(Frame& f, int side);
} // namespace av::a350
// ---- tablet (OIS), 1280 x 800.  controls/ois-l-page, -r-page: 0 automatic, 1 flight log, 2 airport chart, 3 approach chart, 4 flight planning, 5 performance, 6 logbook, 7 menu
namespace av::a350 {
constexpr Col kOBg = rgb(0xD5DAE0), kOInk = rgb(0x10151B), kOBar = rgb(0x2B3D52), kOLine = rgb(0x5E6B78), kOBlue = rgb(0x1F6FC4), kOPaper = rgb(0xF7F8FA);
int oisPage(Frame& f, int side); void oisFrame(Frame& f, const std::string& title, int side); std::string acType(Props& p);
void obutton(Frame& f, double x, double y, double w, double h, const std::string& s, const std::string& act, bool lit = false, double size = 14);
void planning(Frame& f, int side); void takeoffPage(Frame& f, int side); void logbook(Frame& f, int side); void menuPage(Frame& f, int side); void keyboard(Frame& f);
} // namespace av::a350
