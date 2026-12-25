#pragma once
// Cockpit display suites (headless CoreGraphics renderers). See docs/ARCHITECTURE.md.
#include "../core/PropertyBus.h"
#include "Touch.h"
#include <CoreGraphics/CoreGraphics.h>
#include <functional>
#include <memory>
#include <string>
#include <vector>

struct DisplayScreenInfo { std::string id; int w, h; double maxFps; bool transparent; };   // native pixel size + sensible refresh rate

// Airport map: positions in metres on the world grid (east, north), relative to e0/n0
struct GroundChart {
    std::string icao, name; double e0 = 0, n0 = 0, elevFt = 0;
    struct Runway { double x, y, hdg, len, wid; std::string id, other; }; std::vector<Runway> runways;                 // x, y: threshold of `id`
    struct Taxiway { double x0, y0, x1, y1; std::string name; }; std::vector<Taxiway> taxiways; std::vector<std::vector<CGPoint>> buildings; struct Stand { double x, y; std::string ref; }; std::vector<Stand> stands;
};
class DisplaySuite {
public:
    virtual ~DisplaySuite() = default;
    av::Touch touch;      // buttons and fields of the pages shown now, and what was pressed (see Touch.h)
    // Registry keyed by the aircraft.json "displays.suite" string ("a350"). Returns nullptr for unknown suites.
    static std::unique_ptr<DisplaySuite> create(const std::string& suite, PropertyBus& bus, const std::string& aircraftDir);
    using Factory = std::unique_ptr<DisplaySuite> (*)(PropertyBus&, const std::string&);
    static bool registerSuite(const std::string& name, Factory f);

    virtual std::vector<std::string> screens() const = 0;
    virtual std::vector<DisplayScreenInfo> screenInfo() const = 0;
    // Draws one complete frame. ctx: any bitmap context of w x h pixels in CoreGraphics' default (unflipped) state; the first row in
    // memory is the TOP of the screen, i.e. matches a texture with origin top-left. t = seconds (monotonic; drives flashing, 10 s boxes).
    // Fastest format: 8-bit BGRA, kCGImageAlphaPremultipliedFirst | kCGBitmapByteOrder32Little (= MTLPixelFormatBGRA8Unorm_sRGB).
    virtual void draw(const std::string& screenId, CGContextRef ctx, int w, int h, double t) = 0;
    virtual double rate(const PropertyBus&, const std::string&, double base) const { return base; }     // refresh rate right now (screens can swap their contents)
    // Called from the simulation thread every step with the main bus (what draw() writes is lost): keys of the MCDUs and other logic of the suite. app: asks the simulator, e.g. "DIRTO 5" (Sim::fmsRequest); the answer is "" when it was done, or the message to show.
    virtual void step(PropertyBus&, double dt, const std::function<std::string(const std::string&)>& app) { (void)dt; (void)app; }
    // Optional terrain database for ND terrain picture / vertical display: elevation in metres MSL at lat/lon (degrees), NaN = no data.
    virtual void setTerrain(std::function<double(double latDeg, double lonDeg)>) {}
    // Optional weather radar: echo in dBZ at lat/lon.  Called from the display thread.
    virtual void setCamera(std::function<bool(CGContextRef, CGRect, int)>) {}     // picture of the external camera, drawn into the rectangle (0 = fin, 1 = belly); false = none
    virtual void setRadar(std::function<double(double latDeg, double lonDeg)>) {}
    // Optional airport map for an ICAO code, and the cleared taxi route (world grid metres, empty = none). Called from the display thread.
    virtual void setGroundChart(std::function<std::shared_ptr<const GroundChart>(const std::string& icao)>, std::function<std::vector<CGPoint>()>) {}
};
