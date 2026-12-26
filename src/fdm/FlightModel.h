#pragma once
// Public interface of the flight-dynamics + systems library (see docs/ARCHITECTURE.md).
#include <functional>
#include <memory>
#include <string>
#include "../core/PropertyBus.h"

struct GroundSample { double elevation_m = 0; double nx = 0, ny = 0, nz = 1; int type = 0; };  // normal in ENU; type 0 paved 1 grass 2 water
struct StripSample { double s = 0, y = 0, trackDeg = 0, len = 0, gap = 15, off = 0.6, h = 0.0065; bool lights = false; };   // position on a runway: along and to the right of its centre line (m), true direction of "along"; centre-line lights every `gap` m, `off` m to the right, standing out by h
struct WindSample {
    double e = 0, n = 0, u = 0, turb = 0;                                                       // m/s ENU, turbulence 0..1
    double lwc = 0, mvd = 20, iwc = 0, hail = 0, storm = 0, ash = 0; bool vortex = false;                // liquid water (g/m3) and its drop size (micrometres), ice crystals (g/m3), hail 0..1, storm core 0..1; a wake is near: ask `vortex` below at several points of the aircraft
};
struct EnvCallbacks {
    std::function<GroundSample(double latDeg, double lonDeg)> ground;
    std::function<WindSample(double latDeg, double lonDeg, double altM)> wind, vortex;          // vortex: only the small-scale wind (wake of other aircraft), at one point
    std::function<bool(double latDeg, double lonDeg, StripSample&)> strip;                     // false: not on a runway
    double qnh_hPa = 1013.25, isa_dev_C = 0, rough = 0;                                        // rough: unevenness of the ground, 1 as measured on good runways, 0 perfectly smooth
};
struct InitState {
    double latDeg = 46.24, lonDeg = 6.11, altM = 0, hdgTrueDeg = 0, iasKt = 0;
    bool onGround = true, enginesRunning = false;
    double fuelKg = 30000, payloadKg = 30000;
    int flaps = 0;
    bool gearDown = true;
};

class FlightModel {
public:
    static std::unique_ptr<FlightModel> create(const std::string& aircraftDir, PropertyBus&, EnvCallbacks, const std::string& overridesJson = "");   // overrides: merge patch on fdm.json (aircraft variants)
    virtual ~FlightModel() = default;
    virtual bool reset(const InitState&) = 0;
    virtual void step(double dt) = 0;            // fixed 1/120 s ticks inside (1/240 s airframe, 1/1920 s wheels)
    virtual std::shared_ptr<const void> save() const = 0;       // the whole state of the aircraft and its systems, without the properties on the bus
    virtual bool load(const std::shared_ptr<const void>&) = 0;  // back to a saved state of this same aircraft; the caller puts the bus back
    virtual void setEnvironment(const EnvCallbacks&) = 0;   // QNH / ISA deviation / callbacks may change in flight
};
