#pragma once
// Logic behind the small panels of the cockpit: radio management panels, ECAM control panel with the electronic checklists, chronometers, datalink messages, cabin calls, signs, recorders, emergency lights.
// Reads and writes properties only; the displays, lamps and sounds follow them.
#include <map>
#include <string>
#include <vector>
#include "../core/PropertyBus.h"
#include "../core/AircraftPackage.h"
class Sim;
class Panels {
public:
    void load(const std::string& aircraftDir);                      // checklists.json of the aircraft
    void reset(Sim&);                                               // new flight
    void step(Sim&, double dt);
private:
    struct Item { std::string text, act; struct Cond { std::string prop; double lo, hi; }; std::vector<Cond> sensed; bool ticked = false; };
    struct List { std::string name; std::vector<Item> items; bool started = false; };
    struct Rmp { int page = 0, row = 0; std::string typed; bool stby = false; double hf[2] = {5505, 8891}; double act[3] = {118.7, 121.5, 0}, sby[3] = {119.525, 131.15, 121.5}; int tel = -1, telState = 0; double telT = 0; bool ident[3] = {false, false, false}; double nav[3] = {0, 0, 0}; };
    bool hit(PropertyBus&, const std::string& prop);                // pressed since the last step
    void radios(Sim&, double dt); void rmpDraw(Sim&, int n); void checklists(Sim&, double dt); void datalink(Sim&, double dt); void cabin(Sim&, double dt); void recorders(Sim&, double dt);
    std::string who(Sim&, double mhz, bool withKind = true); double freqOf(Sim&, const std::string& icao, std::initializer_list<const char*> kinds); void event(Sim&, const std::string&);
    std::map<std::string, std::pair<double, double>> last_; std::vector<List> normal_, abnormal_; Rmp rmp_[2]; int clMode_ = 0, clList_ = 0, clCur_ = 0, sector_ = 0, squawk_ = 2000; double t_ = 0, ringT_ = 0, replyKind_ = 0, atcT_ = 0, eraseT_ = 0, emerLt_ = 600, morseT_ = 0, atisT_ = 0, txT_ = 0, callT_ = 0, clrFreq_ = 0; std::string reply_, clrWho_; double chrono_[2] = {0, 0}; int chState_[2] = {0, 0}, belts_ = -1, mobile_ = -1, events_ = 0, all_ = 0; double lap_[2] = {1, 1}; std::vector<std::string> log_; bool identOn_ = false, alarmElt_ = false, clDone_ = false;
};
