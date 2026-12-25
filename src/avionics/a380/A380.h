#pragma once
#include "../a350/A350.h"
#include <algorithm>
// Shared by the A380 painters.  Logical size of an upright unit: 640 wide like half an A350 screen, 853.75 high (1024 x 1366 pixels).
namespace av::a380 {
using namespace av::a350;
constexpr double LW = 640, LH = 853.75, ENGH = 293;     // ENGH: height of the engine part of the E/WD
using App = std::function<std::string(const std::string&)>;
// Values and lines changed for one painter only: the bus of the displays is a copy, and everything is put back afterwards
struct Hold {
    PropertyBus& b; std::vector<std::pair<int, double>> v; std::vector<std::pair<std::string, std::string>> s; explicit Hold(PropertyBus& bus) : b(bus) {} Hold(const Hold&) = delete;
    void set(const char* n, double x) { if (!b.has(n)) return; const int i = b.id(n); v.push_back({i, b.get(i)}); b.set(i, x); }
    void str(const std::string& n, const std::string& x) { s.push_back({n, b.str(n)}); b.setStr(n, x); }
    ~Hold() { for (size_t i = v.size(); i-- > 0;) b.set(v[i].first, v[i].second); for (size_t i = s.size(); i-- > 0;) b.setStr(s[i].first, s[i].second); }
};
void ewdStatic(Canvas&); void ewdEngines(Frame&);
void ewdWarnings(Frame&);                               // warning part: procedures, checklists and memos of the A350 painter, moved under the engine part
void sdStatic(Canvas&); void sdUnit(Frame&);            // system page, permanent data, ATC mailbox
void fuelPage(Frame&); void acEss(Frame&);              // SD: the page FUEL of the A380; on ELEC AC what feeds the essential bus
void mfdUnit(Frame&, int side);
struct TaxiCam { double x, z, pitch, fov; };            // cameras of the TAXI view: 0 fin, 1 under the nose
bool taxiView(Frame&, int side, const TaxiCam (&cam)[2]);
void videoDim(Frame&, double x, double y, double w, double h);     // VIDEO knob of the ECAM control panel
// air data and inertial units: 1 for the Captain, 2 for the First Officer, 3 when the selector says so
struct Source { int adr, ir; bool air, att, hdg; }; Source source(Props& p, int side);
// small screens (Small380.mm)
class Clock { double rst_ = 0, chr_ = 0, sum_ = 0, time_ = -1, utc_ = 0; bool run_ = false, show_ = false, init_ = false; public: void step(PropertyBus& b); };     // publishes clock/chr-s, -1 = nothing shown
void clockFace(Frame& f);
void rudderTrim(Frame& f);
void batteryVolts(Frame& f);
void bearings(Frame& f, int side);                     // bearing pointers ADF1 and VOR2 on the navigation display (keys of the EFIS control panel)
void oitStatus(Frame& f);                               // OIT, NSS AVNCS side: state of the data links, servers and cockpit systems with a switch
// keyboards and cursor units of the MFDs: runs with the simulation, not with the drawing
class Kccu {
public:
    void step(PropertyBus& b, const App& app);
private:
    void key(PropertyBus& b, const App& app, int side, int code); std::string direct(PropertyBus& b, const App& app, int to);
    double page_[2] = {}, wheel_[2] = {}, keys_[2] = {}, click_[2] = {}, rec_[2] = {}, time_ = -1; bool init_ = false;
};
} // namespace av::a380
