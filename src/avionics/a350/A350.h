#pragma once
#include "../Canvas.h"
#include "../DisplaySuite.h"
#include "../Touch.h"
#include "../Props.h"
#include <cstring>
#include <functional>
#include <map>
namespace av::a350 {
// Airbus CDS colour set as it reads on the real LCDs
constexpr Col kGreen = rgb(0x2BFF3C), kCyan = rgb(0x2FE6FF), kAmber = rgb(0xFF9A1E), kMag = rgb(0xF07CFF), kWhite = rgb(0xF4F6F8), kRed = rgb(0xFF2B1E),
              kYellow = rgb(0xFFE81F), kSky = rgb(0x2F73DC), kGround = rgb(0x8C4A1A), kTape = rgb(0x68757F), kGrey = rgb(0x9AA3AB), kDark = rgb(0x2A3036),
              kBack = rgb(0x000000), kBlue = rgb(0x2C6CFF), kBar = rgb(0x77808F), kBtn = rgb(0x5A626B), kBtnHi = rgb(0xB8C0C8), kBtnLo = rgb(0x2B3036);
Col colorByName(const std::string& n);

using TerrainFn = std::function<double(double lat, double lon)>;     // metres MSL, NaN = no data

// Per-suite persistent state that is not on the bus (mode-change boxes, trend filters, terrain raster …)
struct Persist {
    std::map<std::string, std::pair<std::string, double>> seen;       // string -> (value, change time)
    bool changed(const std::string& key, const std::string& v, double t, double hold = 10);   // true while the change is < hold s old
    std::map<std::string, bool> ticked; double tickSeq = -1, moveSeq = 0; int cursor = 0;     // lines of a procedure ticked by the crew
    double flightStart = -1, elapsed = 0, lastT = -1, engStart = -1, liftoff = -1; int phase = 0; double phaseT = 0; bool airborne = false;
    std::function<std::shared_ptr<const GroundChart>(const std::string&)> chart; std::function<std::vector<CGPoint>()> taxiRoute; TerrainFn terrain, radar; std::function<bool(CGContextRef, CGRect, int)> camera; double terrLat = 0, terrLon = 0;/*highest and lowest ground in the terrain picture, ft*/
    Canvas::Big terrPic[2], wxPic[2], chartPic[2];      // one per side: two pilots with different ranges must not throw away each other's
};
struct Frame { Canvas& v; Props& p; Persist& st; double t; std::vector<Spot>* spots = nullptr; double pw = 1, ph = 1; bool flash() const { return std::fmod(t, 1.0) < 0.62; }
    void tap(double x, double y, double w, double h, const std::string& act) const {      // this part of the picture does something when it is clicked
        if (!spots) return; const CGRect r = CGRectIntersection(CGRectMake(x, y, w, h), CGContextGetClipBoundingBox(v.c)); if (CGRectIsNull(r) || r.size.width < 2 || r.size.height < 2) return; const CGAffineTransform m = CGContextGetCTM(v.c); const CGPoint a = CGPointApplyAffineTransform(r.origin, m), b = CGPointApplyAffineTransform(CGPointMake(r.origin.x + r.size.width, r.origin.y + r.size.height), m);
        const double u0 = std::min(a.x, b.x) / pw, u1 = std::max(a.x, b.x) / pw, v0 = 1 - std::max(a.y, b.y) / ph, v1 = 1 - std::min(a.y, b.y) / ph; spots->push_back({(float)u0, (float)v0, (float)u1, (float)v1, act}); }
};

// flight management system that feeds a side: FMS selector on the centre panel, BOTH ON 1 / NORM / BOTH ON 2; a system pulled by its reset button is replaced only by hand
inline int fmsOf(Props& p, int side) { const int s = (int)p.g("controls/fms-sw", 1); return s < 1 ? 1 : s > 1 ? 2 : side + 1; }
inline bool fmsOk(Props& p, int side) { return !p.on(fmsOf(p, side) == 2 ? "fms/off-2" : "fms/off-1"); }
inline int nEng(Props& p) { return (int)p.g("cfg/engines", 2); }
inline double sumEng(Props& p, const char* k) { double s = 0; for (int e = 1; e <= nEng(p); e++) s += p.gs("eng/" + std::to_string(e) + "/" + k); return s; }
inline bool engOut(Props& p) { int n = 0; for (int e = 1; e <= nEng(p); e++) n += p.gs("eng/" + std::to_string(e) + "/running", 1) > .5; return n > 0 && n < nEng(p); }      // some run, some do not
inline bool anyEng(Props& p, const char* k) { for (int e = 1; e <= (int)p.g("cfg/engines", 2); e++) if (p.gs("eng/" + std::to_string(e) + "/" + k) > .5) return true; return false; }
enum Phase { ELEC_PWR = 1, ENG_START = 2, TAKEOFF = 3, LIFTOFF = 4, CLIMB_CRUISE = 6, FINAL = 7, TOUCHDOWN = 8, ROLLOUT = 9, ENG_OFF = 10 };

// static layers
extern int g_engines;     // number of engines, for the fixed parts of the pictures
void pfdStatic(Canvas&); void ecamStatic(Canvas&);
// half-DU painters: 640 x 800 logical, canvas already translated to the half
void pfd(Frame&, int side); void nd(Frame&, int side);
void ewd(Frame&); void sd(Frame&); void wd(Frame&); bool sdFamily(Frame&, int page);     // sdFamily: pages of the other types, false = the common one
void mfd(Frame&, int side);
// full DU 1280 x 800
void ois(Frame&, int side); void oisAvionics(Frame&, int side);
void isis(Frame&); void isnd(Frame&);                     // 480 x 480 logical
void hud(Frame&, int side);                               // 1280 x 960 logical, transparent
void fcuSpdHdg(Frame&); void fcuAltVs(Frame&); void efisWindow(Frame&, int side); void rmp(Frame&, int n);
// helpers shared by several displays
const char* gearText(Frame&); void flapGraphic(Frame&, double x, double y, double k);
double altInd(Frame&, int side); bool std_(Frame&, int side); bool lsOn(Frame&, int side); double qnh(Frame&);
void button(Canvas&, double x, double y, double w, double h, const std::string& s, double size, int arrow = 0, bool lit = false);  // MFD-like 3D key
} // namespace av::a350
