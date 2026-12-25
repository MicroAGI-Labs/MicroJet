#pragma once
// What happens when a button or a field of the MFD or of the tablet (OIS) is pressed.  Runs on the simulation thread; the pages show what it writes on the property bus:
//   ui/edit, ui/text            field being typed into and its text            ui/menu-l, -r      open menu of an MFD ("active", "wpt", ...), ui/wpt-l, -r its waypoint
//   fms/tmpy, nav/tmpy/...      temporary flight plan, same layout as nav/route  nav/sec/...        secondary flight plan
//   ui/apts                     airports that can be chosen                     ui/pick...         destination chosen on the tablet and the way to it
//   ui/rwys-apt, ui/rwys        runways of one airport for the pages DEPARTURE and ARRIVAL
#include "Fmplan.h"
#include "Touch.h"
#include "../core/PropertyBus.h"
#include <functional>
namespace av {
class FmsUi {
public:
    using App = std::function<std::string(const std::string&)>;
    void step(PropertyBus& b, Touch& t, double dt, const App& app);
private:
    PropertyBus* b_ = nullptr; const App* app_ = nullptr; bool init_ = false, tmp_ = false; double time_ = 0, seq_ = -1, aptT_ = 0, msgT_ = 0, crz_ = 0, pickCrz_ = 0; fm::Plan tm_, sec_, pick_; std::string edit_, text_, rwyApt_; double page_[2] = {}, ois_[2] = {};
    double g(const std::string& n, double d = 0) const { return b_->has(n) ? b_->get(n) : d; } bool on(const std::string& n) const { return g(n) > .5; } std::string s(const std::string& n) const { return b_->str(n); } void str(const std::string& n, const std::string& v) { if (b_->str(n) != v) b_->setStr(n, v); }
    bool ground() const { return on("gear/left/wow") || on("gear/right/wow"); } std::string ask(const std::string& q) const { return (*app_)(q); }
    void act(const std::string& a); void commit(); void say(const std::string& m); void close() { edit_.clear(); text_.clear(); }
    fm::Plan active() const; void publish(const char* base, const fm::Plan* P); void temporary(const fm::Plan& P); bool insert(fm::Plan P, double crz); void ahead(fm::Wp& w) const; bool way(const std::string& icao, const std::string& rwy, const std::string& dep, fm::Plan& P, double& crz, std::string& info); void runways(const std::string& icao); void choose(const std::string& icao, const std::string& rwy); void reset();
};
} // namespace av
