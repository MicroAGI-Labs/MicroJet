#pragma once
// Shared parts of the Boeing screens (737NG first; 747-400, 757/767, 777, 787 use the same tapes, map, FMC). Everything is drawn in units of a 1024 x 1024 display unit, y down.
// Mode texts, lamps and speeds come from the flight model (src/fdm/BoeingAutoflight.cpp, BoeingSystems.cpp); names of the panels' properties: aircraft/common/boeing/INTERFACES.md.
#include "../Canvas.h"
#include "../DisplaySuite.h"
#include "../Props.h"
#include <array>
#include <cstring>
#include <functional>
#include <map>
namespace av::boeing {
constexpr Col kWhite = rgb(0xF3F5F7), kGreen = rgb(0x22EE3C), kMag = rgb(0xFF66FA), kAmber = rgb(0xFFA51C), kRed = rgb(0xFF2D22), kCyan = rgb(0x3ADCF8), kSky = rgb(0x1C74D8), kGround = rgb(0x85501C),
              kTape = rgb(0x474E57), kGrey = rgb(0xA3ABB3), kBack = rgb(0x000000), kWxG = rgb(0x18C832), kWxY = rgb(0xF2E21E), kWxR = rgb(0xEE2018), kWxM = rgb(0xE83AD8);
using TerrainFn = std::function<double(double lat, double lon)>;

// a round picture of 200 x 200 points, enlarged once to the pixels of the screen and kept until the next sweep of the antenna or the terrain computer
struct Raster { double t = -100, hi = 0, lo = 0; CGImageRef im = nullptr; CGRect at{}; Raster() = default; Raster(const Raster&) = delete; ~Raster() { if (im) CGImageRelease(im); } };
struct State {      // what the drawing side has to remember (display thread only)
    TerrainFn terrain, radar; std::map<std::string, Raster> raster; std::map<std::string, std::pair<std::string, double>> seen; std::map<std::string, double> num; int type = 737;      // 737, 747, 777, 787: small differences of the common pictures
    double mapL = 0, mapR = 1024;      // left and right edge of a map: wider than its height on a full 787 display; the aircraft stays at 512
    std::function<bool(CGContextRef, CGRect, int)> camera; std::function<std::shared_ptr<const GroundChart>(const std::string&)> chart; std::function<std::vector<CGPoint>()> taxiRoute; std::vector<double> profile; double profileT = -100, profileKey = 0;
    double since(const std::string& key, const std::string& v, double t) { auto& s = seen[key]; if (s.first != v || t < s.second) s = {v, t}; return t - s.second; }      // seconds since a text changed
};
struct Frame { Canvas& v; Props& p; State& st; double t; bool flash(double period = 1, double on = .6) const { return std::fmod(t, period) < on * period; } };

inline int nEng(Props& p) { return (int)p.g("cfg/engines", 2); }
inline double eng(Props& p, int e, const char* k, double def = 0) { char n[64]; snprintf(n, sizeof n, "eng/%d/%s", e, k); return p.gs(n, def); }
inline bool ground(Props& p) { return p.g("gear/left/wow", 1) > .5 || p.g("gear/right/wow", 1) > .5; }
inline double baroAlt(double hpa) { return 145366.45 * (1 - std::pow(hpa / 1013.25, .190284)); }      // pressure altitude of a setting, feet
inline bool iceOn(Props& p, int e) { static const char* const n[5] = {"controls/anti-ice-wing", "controls/anti-ice-eng", "controls/anti-ice-eng2", "controls/anti-ice-eng3", "controls/anti-ice-eng4"}; const double v = p.gs(n[e]); return v > .5 || (v > .1 && p.on("sys/ice/auto-on")); }      // anti-ice of the wing (0) or of an engine; .25 = AUTO of the 777 and 787
inline bool isMach(Props& p) { return p.on("ap/spd-is-mach"); }

// where a pilot's screens take their data from: inertial unit, air data, flight management computer; follows the transfer switches of the overhead panel
struct Source { bool att, hdg, nav, air, fmc; int irs, adc, fms; };
Source source(Props& p, int side);
bool stdBaro(Props& p, int side);
double altitude(Props& p, int side);      // as this pilot's altimeter shows it
int efis(Props& p, int side);             // the control panel that belongs to this side (CONTROL PANEL switch)
double minimums(Props& p, int side, bool& baro);      // 0 = none
bool minsReached(Props& p, int side);

// ---- parts of a primary flight display. (x, y, w, h) = place of the part; yc = its middle
struct SpeedBug { double v; std::string s; Col c; int kind; };      // kind 0 label with a tick, 1 hollow white triangle (V2 + 15), 2 label only
struct SpeedTape { double least = 45 /* 747, 777, 787: 30 */, ias = 45, trend = 0, sel = 0, mach = 0, max = 0, manMax = 0, manMin = 0, shaker = 0, mcp = 0; bool selOn = true, valid = true, noV = false, low = false; std::string foot; Col footCol = kGreen; std::vector<SpeedBug> bugs; };
void speedTape(Frame&, const SpeedTape&, double x, double y, double w, double h);
struct AltTape { double alt = 0, sel = 0, mins = 0, landing = -9999; bool minsBaro = false, minsHit = false, metres = false, alert = false, alertAmber = false, valid = true; };
void altTape(Frame&, const AltTape&, double x, double y, double w, double h);
void vsScale(Frame&, double fpm, double sel, bool selOn, double raLo, double raHi, bool valid, double x, double yc);
struct Attitude { double pitch = 0, roll = 0, slip = 0, fdPitch = 0, fdRoll = 0, pli = 99, fpa = 0, drift = 0, ra = 3000, loc = 0; bool fd = false, fdPitchOn = true, fdRollOn = true, vbar = false, fpv = false, valid = true, fdFail = false, runway = false, minsHit = false, raText = true; double raUp = 0, raDn = 0; std::string warn; };
void attitude(Frame&, const Attitude&, double cx, double cy, double hw, double hh, double k);
void headingArc(Frame&, double hdg, double trk, double sel, bool trueNorth, bool valid, double cx, double top, double r, double halfWidth, double bottom);
void modes(Frame&, double x, double y, double w, double h);      // the three columns; the line below them (CMD, FD ...) is drawn by status()
void status(Frame&, double cx, double cy);
void locScale(Frame&, double cx, double y, double dev, bool dots, bool valid, bool wide), gsScale(Frame&, double x, double cy, double dev, bool dots, bool valid);
void drum(Canvas&, double xr, double yc, double value, int step, int digits, double size, Col c, double hh);      // rolling last digits: value modulo 10^digits in steps
SpeedTape speeds(Props&, int side);      // bugs and bands from spd/...
AltTape altitudes(Props&, int side);
struct StaticErr { double alt = 0, ias = 0; }; StaticErr staticError(Props&, int side);      // what the alternate static port adds to altitude (ft) and speed (kt)
const std::vector<std::string>& eventNames();      // figures an event record of the 757 and 767 keeps
Attitude attitudeOf(Frame&, int side);

// ---- 777 (and later 747, 787): EICAS, pages of the multifunction display, checklist
enum Page7 { P_NONE, P_ENG, P_STAT, P_ELEC, P_HYD, P_FUEL, P_AIR, P_DOOR, P_GEAR, P_FCTL, P_CAM, P_CHKL, P_COMM, P_NAV, P_EICAS, P_CDU, P_INFO };
void pfd(Frame&, int side); void eicas(Frame&, bool compact), eicas787(Frame&, bool secondary), engines2(Frame&), synoptic(Frame&, int page), checklist(Frame&, const std::string& screen, std::vector<struct ClickSpot>* spots), commPage(Frame&, std::vector<struct ClickSpot>* spots);
struct ClickSpot { double x, y, w, h; std::string act; };      // in units of the display
// ---- 787: half of a wide unit (1024 x 1280), block beside the primary display (640 x 1200), tuning panel (640 x 480), head-up display (1280 x 960, transparent)
void half787(Frame&, int page, int half, int side, bool second, std::vector<ClickSpot>* spots), corners787(Frame&, int side), aux787(Frame&, int side), infoPage(Frame&, double top, double bottom, std::vector<ClickSpot>* spots), tuning787(Frame&, int n, std::vector<ClickSpot>* spots), headUp(Frame&, int side);
// ---- 747-400: EICAS with four engines, pages of the lower unit, landing altitude window (512 x 128)
void eicas747(Frame&, bool compact), synoptic747(Frame&, int page), ldgAltWindow(Frame&);
// ---- 757 and 767: attitude display (800 x 640), upper and lower EICAS (1024 x 768), standby engine instrument (256 x 384), fuel quantity window (512 x 256); the map is navDisplay() on 720 x 720
void adi757(Frame&, int side), eicas757(Frame&, bool compact), lower757(Frame&, int page), standbyEngine(Frame&), fuelWindow(Frame&), dmeWindow(Frame&, int side);
inline bool usesEpr(Props& p) { const double f = p.g("cfg/family"); return f == 757 || f == 727; }      // the engines of 757 (Rolls-Royce) and 727 (Pratt & Whitney) are set by pressure ratio, all others here by N1
std::string thrustWord(Props& p, int type);      // autothrottle mode in the words of the type
std::string autobrakeName(Props& p); std::vector<std::string> statusMessages(const PropertyBus&);
void mcpWindow777(Frame&, int field), radioWindow777(Frame&, int n);

// letters with accents as plain capitals ("Zürich" -> "ZURICH")
std::string plain(const std::string& s);
// navigation data cycle of a day (28 days each; cycle 2601 began on 22 January 2026)
struct Cycle { char no[8], dates[16]; };
Cycle cycle(int year, int month, int day);
// ---- map
inline bool isRunway(Props& p, const std::string& id) { return id.size() > 4 && id[4] >= '0' && id[4] <= '9' && (int)p.g("nav/route/active") == (int)p.g("nav/route/count") - 1; }      // the last point of the route: airport and runway in one word
struct MapGeo { Pt o; double k, up, lat, lon, x0 = 0, x1 = 1024; Pt at(double la, double lo) const { const double n = (la - lat) * 60, e = wrap180(lo - lon) * 60 * std::cos(lat * kD2R), a = up * kD2R; return {o.x + (e * std::cos(a) - n * std::sin(a)) * k, o.y - (n * std::cos(a) + e * std::sin(a)) * k}; } };      // o: place of the aircraft (or of the waypoint in the middle), k: px per NM, up: true direction that points up
void terrainPicture(Frame&, const MapGeo&, double rangeNm, double R, double behind), weatherPicture(Frame&, const MapGeo&, double rangeNm, double R);
void navDisplay(Frame&, int side);
void miniMap(Frame&, int side, double cx, double top, double r, double halfWidth, double bottom);      // small map below the attitude of the 787
void verticalDisplay(Frame&, int side, double x0, double x1, double y0, double y1);      // side view of the way ahead: terrain, waypoints, runway

// ---- pictures of the 737NG suite
void pfdNg(Frame&, int side);
void enginePrimaryNg(Frame&, int side), engineSecondaryNg(Frame&), systemsNg(Frame&);
bool upperCompact(Props&);
struct Dial { double v = 0, lo = 0, top = 110, red = 0, amber = 0, bug = 0, cmd = -1, low = 0; int dec = 1; bool ok = true; std::string over; Col overCol = kGreen; double size = 1; };
void dial(Canvas&, const Dial&, double x, double y, double r, int majors, double step, bool numbers); double lb(Props&); bool failed(Props&, int engine);      // round gauge with its reading; weight unit; an engine that has stopped by itself
void isfd(Frame&), mcpWindows(Frame&), clockNg(Frame&, int side), radioWindow(Frame&, int n), xpdrWindow(Frame&), pressWindows(Frame&), elecMeter(Frame&), irsWindow(Frame&);
void cduScreen(Frame&, int n);
void segments(Canvas&, double x, double yc, const std::string& s, double h, Col on, Align a = L, double pitch = .78);      // seven segments (digits, a few letters); (x, yc) = end of the line, middle

struct FmcLogic; FmcLogic* newFmc(const std::string& dir); void deleteFmc(FmcLogic*); void stepFmc(FmcLogic*, PropertyBus&, double dt, const std::function<std::string(const std::string&)>& app);
inline double ilsFreq(Props& p) { const double f = p.g("nav/ils/freq"); return f > 1000 ? f / 1000 : f; }      // MHz
} // namespace av::boeing
