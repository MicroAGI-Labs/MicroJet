// The smaller switches of the Boeing flight decks: igniters and start by hand, backup and second generators, field reset, cooling of the equipment, fans and air outlets of the flight deck,
// fuel balance and scavenge pump, oxygen mask test, fire detector test, oil cooler of the 727 generator drives. What a switch does here follows public descriptions of the types; rates marked (E) are estimates.
#include "Systems.h"
#include <algorithm>
#include <cmath>
namespace fdm {
namespace {
bool on(const PropertyBus& b, const char* n) { return b.get(n) > 0.5; }
const char* const kSel[kEng] = {"b/start-1", "b/start-2", "b/start-3", "b/start-4"}, * const kMan[kEng] = {"controls/ovhd/man-start-1", "controls/ovhd/man-start-2", "controls/ovhd/man-start-3", "controls/ovhd/man-start-4"};
}
// Igniter 1 (left) lives on the main bus of its side, igniter 2 (right) on the standby bus, which the battery keeps alive. 777 and 787: the engine controller has a supply of its own and chooses
bool Systems::igniter(int k, const PropertyBus& b) const {
    if (!lay_.boeing || boFam_ == 727 || boFam_ == 777 || boFam_ == 787) return true;
    const int s = b.get(kSel[k]) > 2.5 ? 0 : (int)std::lround(b.get("b/x/ign")); const bool main = out.ac[lay_.side(k)], stby = out.dcEmer[0];
    return (s <= 0 && main) || (s >= 0 && stby) || (boFam_ == 747 && on(b, "b/x/stby-ign") && stby);      // FLT on the start selector: both, whatever the ignition switch says
}
// Started by hand without the automatic sequence, the fuel comes as soon as the lever is moved, also when the core still turns too slowly
bool Systems::fuelByHand(int k, const PropertyBus& b) const { return lay_.boeing && on(b, kMan[k]) && !((boFam_ == 747 || boFam_ == 777 || boFam_ == 787) && !on(b, "b/x/autostart-off")); }
// 777: two backup generators on the engines, which carry the transfer buses when both main generators and the APU are gone
bool Systems::backupGen(const EngineOut* e, const PropertyBus& b) const { return boFam_ == 777 && ((e[0].running && !on(b, "b/x/backup-gen-1-off")) || (e[1].running && !on(b, "b/x/backup-gen-2-off"))); }
// cooling air for the instruments and the electronics bay: +1 flows, 0 no flow, 2 without fans, by the pressure of the cabin (OVRD)
int Systems::equipAir(const SysIn& i, const PropertyBus& b) const {
    const bool a = out.ac[0], c = out.ac[1], press = !i.s.wow && std::fabs(b.get("sys/press/diff-psi")) > 1;
    switch (boFam_) {
        case 737: return (on(b, "b/x/equip-supply") ? c : a) && (on(b, "b/x/equip-exhaust") ? c : a);
        case 747: case 757: case 767: { const double s = b.get("b/x/equip-cool-sel"); return s > 0.5 ? (press ? 2 : 0) : s < -0.5 ? c : a || c; }
        case 777: return on(b, "b/x/equip-cool-ovrd") ? (press ? 2 : 0) : a || c;
        case 787: return on(b, "b/x/equip-cool-fwd-ovrd") && on(b, "b/x/equip-cool-aft-ovrd") ? (press ? 2 : 0) : a || c;
        default: return a || c || !out.dcPower;
    }
}
// recirculation fans that run, 0 to 1
double Systems::recircFans(const PropertyBus& b) const {
    switch (boFam_) { case 737: return on(b, "b/x/recirc-r-off") ? 0.5 : 1; case 757: case 767: return 1 - 0.5 * on(b, "b/x/recirc-l-off") - 0.5 * on(b, "b/x/recirc-r-off"); case 777: case 787: return on(b, "b/x/recirc-lwr-off") ? 0.5 : 1; default: return 1; }
}
void Systems::boeingSmall(double dt, const SysIn& i, PropertyBus& b) {
    // GEN FIELD MANUAL RESET: a generator that its protection took off the line may come back
    static const char* const gf[2][4] = {{"b/x/gen-field-1", "b/x/gen-field-2", "b/x/gen-field-3", "b/x/gen-field-4"}, {"b/x/gen-field-l", "b/x/gen-field-r", nullptr, nullptr}};
    if (boFam_ == 747 || boFam_ == 757 || boFam_ == 767) for (int g = 0; g < 4; g++) if (const int k = lay_.gen[g]; k >= 0) if (const char* n = gf[boFam_ != 747][k]; n && on(b, n)) { trip_[g] = false; ovl_[g] = 0; }
    // oxygen masks: press to test. The flow takes a little out of the bottle; with the valve closed only the line empties and the pressure falls at once
    const int test = on(b, "b/x/oxy-test-l") + on(b, "b/x/oxy-test-r"); const bool shut = on(b, "controls/ovhd/crew-oxy-off");
    if (test) { bs_.oxyT += dt; crewO2_ = std::max(0.0, crewO2_ - 0.25 * test * dt); } else bs_.oxyT = 0; bs_.line = shut ? std::max(0.0, bs_.line - (test ? 1400 * test : 0.4) * dt) : seek(bs_.line, crewO2_, 900, dt); b.set("b/oxy/flow", test && bs_.line > 40);
    if (net.on() && out.acPower) {
        auto find = [&](const char* id) -> FuelNet::Cell* { for (auto& c : net.cell) if (c.id == id) return &c; return nullptr; };
        // 747: the scavenge pump brings what the main pumps of the centre tank leave behind into main tank 2, 0.15 kg/s (E)
        if (boFam_ == 747 && on(b, "b/x/scav-pump")) if (auto* c = find("ctr"), * m = find("m2"); c && m && c->kg > 0 && c->kg < 3000) { const double q = std::min({0.15 * dt, c->kg, std::max(0.0, m->cap - m->kg)}); c->kg -= q; m->kg += q; tank[2] -= q; tank[0] += q; }
        // 787: BALANCE pumps from the heavier main tank into the lighter one, 0.9 kg/s (E), and switches itself off when they are even
        if (boFam_ == 787 && on(b, "b/x/fuel-balance")) if (auto* l = find("m1"), * r = find("m2"); l && r) { const double d = l->kg - r->kg; if (std::fabs(d) < 25 || on(b, "controls/fuel-xfeed")) b.set("b/x/fuel-balance", 0); else { const double q = std::copysign(std::min(0.9 * dt, std::fabs(d) / 2), d); l->kg -= q; r->kg += q; tank[0] -= q; tank[1] += q; } }
    }
    // 747: START SOURCE of the APU: its own battery, or the transformer of the ground power
    bs_.apuTr = boFam_ == 747 && on(b, "b/x/apu-start-src");
}
}  // namespace fdm
