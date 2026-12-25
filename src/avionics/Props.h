#pragma once
// Read-side convenience over PropertyBus: name lookups cached by literal address, defaults for names nobody has published yet.
#include "../core/PropertyBus.h"
#include <string>
#include <unordered_map>
#include <unordered_set>
namespace av {
class Props {
public:
    explicit Props(PropertyBus& b) : bus(b) {}
    double g(const char* n, double def = 0) {
        auto it = ids_.find(n); if (it != ids_.end()) return bus.get(it->second);
        size_t gen = bus.names().size(); if (gen != gen_) { miss_.clear(); gen_ = gen; } else if (miss_.count(n)) return def;
        std::string s(n); if (!bus.has(s)) { const char* a = alias(n); if (!a || !bus.has(a)) { miss_.insert(n); return def; } s = a; }
        int i = bus.id(s); ids_.emplace(n, i); return bus.get(i);
    }
    double gs(const std::string& n, double def = 0) const { return bus.has(n) ? bus.get(n) : def; }
    bool has(const char* n) { if (ids_.count(n)) return true; if (gen_ == bus.names().size() && miss_.count(n)) return false; if (bus.has(n)) return true; const char* a = alias(n); return a && bus.has(a); }
    bool on(const char* n, double def = 0) { return g(n, def) > 0.5; }
    std::string s(const std::string& n) const { return bus.str(n); }
    PropertyBus& bus;
    // Flight models may publish a property under a second accepted name; the display's own name wins when both exist.
    static const char* alias(const std::string& n) {
        static const std::unordered_map<std::string, const char*> m = {
            {"sys/elec/ac-power", "sys/elec/ac"}, {"sys/elec/dc-power", "sys/elec/dc"}, {"sys/elec/ext-power", "sys/elec/ext"}, {"sys/elec/load", "sys/elec/load-pct"},
            {"sys/bleed/psi", "sys/bleed/eng1-psi"}, {"ap/spd-is-mach", "ap/mach-mode"}, {"sys/brakes/autobrake-active", "gear/autobrake-active"}, {"sys/doors/any", "sys/doors/pax"},
            {"sys/hyd/elec-pump-green", "controls/hyd-elec-pump"}, {"sys/hyd/elec-pump-yellow", "controls/hyd-elec-pump"}, {"fms/flex-temp", "ap/flex-temp-c"}, {"nav/vor/count", "nav/aid/count"}};
        auto it = m.find(n); return it == m.end() ? nullptr : it->second;
    }
private:
    std::unordered_map<const char*, int> ids_; std::unordered_set<const char*> miss_; size_t gen_ = (size_t)-1;   // misses stay valid until a new name appears on the bus
};
} // namespace av
