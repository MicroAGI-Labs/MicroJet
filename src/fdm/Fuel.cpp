#include "Fuel.h"
#include <algorithm>
#include <cmath>
namespace fdm {
namespace { bool sw(PropertyBus& b, const std::string& n) { return b.get(n) > 0.5; } const std::string O = "controls/ovhd/"; enum { K330 = 1, K346 = 2, K380 = 3, KBOE = 4 }; }
int FuelNet::find(const std::string& id) const { for (size_t i = 0; i < cell.size(); i++) if (cell[i].id == id) return (int)i; return -1; }
void FuelNet::load(const json& f, const Layout& l) {
    if (!f.contains("cells")) return; ne_ = l.ne; const std::string k = f.value("scheme", "a330"); kind_ = k == "a380" ? K380 : k == "a346" ? K346 : k == "boeing" ? KBOE : K330;
    for (auto& c : f["cells"]) { Cell q; q.id = c["id"]; q.name = c["name"]; q.side = c["side"]; q.group = c.value("group", 0); q.cap = c["kg"]; q.x = c["x"]; q.y = c["y"]; groups = std::max(groups, q.group + 1); cell.push_back(q); }
    for (auto& e : f["engine_cell"]) feed_.push_back(find(e)); apu_ = find(f.value("apu_cell", cell[0].id));
    for (auto& p : f["pumps"]) { Pump q; q.key = p["key"]; q.sw = O + "fuel-" + q.key + "-off"; q.cell = find(p["cell"]); q.eng = p.value("eng", 0) - 1; q.stby = p.value("stby", false); if (p.contains("over")) for (int e : p["over"]) q.over.push_back(e - 1); q.rank = p.value("rank", 0); q.leave = p.value("leave_kg", -1.0); pump.push_back(q); } xfOpen_ = f.value("crossfeed_open", false); fe_ = f.value("engineer", false); feSt_ = -1; feT_ = 0;
    if (f.contains("transfer")) for (auto& t : f["transfer"]) { Move m; m.from = find(t["from"]); m.to = find(t["to"]); m.watch = find(t.value("watch", t["to"].get<std::string>())); m.below = t["below_kg"]; m.rate = t["kgps"]; m.power = t.value("power", false); m.sw = t.value("switch", std::string()); m.leave = t.value("leave_kg", 0.0); m.off = t.value("pump_off", std::vector<std::string>{}); move_.push_back(m); }
    for (auto& s : f["refuel"]) { Stage q; for (auto& c : s["cells"]) q.c.push_back(find(c)); q.to = s["to"].get<std::vector<double>>(); stage_.push_back(q); }
    if (f.contains("trim_by_fuel")) { trimBy_ = Table1(f["trim_by_fuel"]); hasTrim_ = true; }
    if (f.contains("jettison")) { auto& j = f["jettison"]; jettRate_ = j["kgps"]; jettStop_ = j["leave_kg"]; for (auto& c : j["from"]) jettFrom_.push_back(find(c)); }
}
void FuelNet::fill(double kg) { xfInit_ = true; feSt_ = -1;
    for (auto& c : cell) c.kg = 0; double all = 0; for (auto& c : cell) all += c.cap; kg = clamp(kg, 0, all); const int t = find("trim"); double tr = 0;
    if (t >= 0 && hasTrim_) { tr = std::min(std::max(trimBy_(kg), 0.0), cell[(size_t)t].cap); tr = std::max(tr, kg - (all - cell[(size_t)t].cap)); cell[(size_t)t].kg = tr; } double left = kg - tr;
    for (auto& s : stage_) {                                                                                           // every stage raises its tanks together to their level
        double want = 0; for (size_t i = 0; i < s.c.size(); i++) want += std::max(0.0, std::min(s.to[i], cell[(size_t)s.c[i]].cap) - cell[(size_t)s.c[i]].kg); if (want <= 0) continue; const double k = std::min(1.0, left / want);
        for (size_t i = 0; i < s.c.size(); i++) { auto& c = cell[(size_t)s.c[i]]; const double d = k * std::max(0.0, std::min(s.to[i], c.cap) - c.kg); c.kg += d; left -= d; } if (left <= 1e-6) break;
    }
    if (left > 0) { double room = 0; for (auto& c : cell) if (c.side != 3) room += c.cap - c.kg; const double k = room > 0 ? std::min(1.0, left / room) : 0; for (auto& c : cell) if (c.side != 3) { const double d = k * (c.cap - c.kg); c.kg += d; left -= d; } }
    if (left > 0 && t >= 0) cell[(size_t)t].kg = std::min(cell[(size_t)t].cap, cell[(size_t)t].kg + left);
    for (bool* a : {top_, trimTop_, outTop_}) for (int i = 0; i < 8; i++) a[i] = false; ctrTop_[0] = ctrTop_[1] = outer_ = false; for (auto& p : pump) p.run = p.dry = false; for (int& s : state_) s = 0; for (bool& p : press) p = true; jettKgps = 0;
}
void FuelNet::approach(double total, double kg, bool add) {
    std::vector<double> now; for (auto& c : cell) now.push_back(c.kg); fill(total); std::vector<double> to; for (auto& c : cell) to.push_back(c.kg); double up = 0; for (size_t i = 0; i < cell.size(); i++) { cell[i].kg = now[i]; up += std::max(0.0, to[i] - now[i]); }
    if (up < 1e-6) return; const double k = std::min(1.0, kg / up); for (size_t i = 0; i < cell.size(); i++) { const double d = to[i] - now[i]; if (d > 0 || !add) cell[i].kg += k * d; }
}
void FuelNet::sums(double* tank, double* cap) const { for (int k = 0; k < kTanks; k++) { double a = 0, c = 0; for (auto& q : cell) if (q.side == k) a += q.kg, c += q.cap; if (tank) tank[k] = a; if (cap) cap[k] = c; } }
void FuelNet::sync(const double* tank) {
    for (int k = 0; k < kTanks; k++) { double have = 0; for (auto& q : cell) if (q.side == k) have += q.kg; double lose = have - tank[k]; if (lose <= 1e-9) continue; for (int g = groups - 1; g >= 0 && lose > 0; g--) { double a = 0; for (auto& q : cell) if (q.side == k && q.group == g) a += q.kg; if (a <= 0) continue; const double r = std::min(1.0, lose / a); for (auto& q : cell) if (q.side == k && q.group == g) q.kg -= r * q.kg; lose -= r * a; } }
}
void FuelNet::spread(const double* tank) {
    for (int k = 0; k < kTanks; k++) { double have = 0; for (auto& q : cell) if (q.side == k) have += q.kg; double d = tank[k] - have; for (int g = 0; g < groups && std::fabs(d) > 1e-9; g++) { double room = 0; for (auto& q : cell) if (q.side == k && q.group == g) room += d > 0 ? q.cap - q.kg : q.kg; if (room <= 0) continue; const double r = std::min(1.0, std::fabs(d) / room), s = d > 0 ? 1 : -1; for (auto& q : cell) if (q.side == k && q.group == g) q.kg += s * r * (d > 0 ? q.cap - q.kg : q.kg); d -= s * r * room; } }
}
double FuelNet::group(int side, int g, double* cap) const { double a = 0, c = 0; for (auto& q : cell) if (q.side == side && q.group == g) a += q.kg, c += q.cap; if (cap) *cap = c; return a; }
void FuelNet::centroid(int side, double& x, double& y) const { double m = 0, mx = 0, my = 0, c = 0, cx = 0, cy = 0; for (auto& q : cell) if (q.side == side) { m += q.kg; mx += q.kg * q.x; my += q.kg * q.y; c += q.cap; cx += q.cap * q.x; cy += q.cap * q.y; } x = m > 1 && c > 0 ? mx / m - cx / c : 0; y = m > 1 && c > 0 ? my / m - cy / c : 0; }
double FuelNet::take(const std::vector<int>& from, double kg, bool all) { double n = 0; for (int i : from) if (cell[(size_t)i].kg > 0) n++; double got = 0; (void)all; for (int i : from) { auto& c = cell[(size_t)i]; if (c.kg <= 0 || n < 1) continue; const double d = std::min(c.kg, kg / n); c.kg -= d; got += d; } return got; }
// Boeing: every engine has its main tank with its own pumps. Override pumps (centre tank; 747 also main tanks 2 and 3) press harder and therefore feed first, straight into the engine lines; crossfeed valves join the lines
void FuelNet::feedBoeing(double dt, const FuelIn& i, PropertyBus& b, EngineCmd* ec, double& leaked) {
    auto pw = [&](int side) { return side == 0 ? i.acL : side == 1 ? i.acR : i.acL || i.acR; }; auto C = [&](int k) -> Cell& { return cell[(size_t)k]; };
    static const char* const xs[kEng] = {"controls/fuel-xfeed", "controls/ovhd/xfeed-2", "controls/ovhd/xfeed-3", "controls/ovhd/xfeed-b"};
    if (xfOpen_) {                                                                                                     // 747: crossfeeds open and override pumps on, until tank 2 is down to tank 1 and 3 to 4; then the crew (the second pilot in easy flying) sets tank to engine
        const bool te = cell[1].kg <= cell[0].kg + 60 && cell[2].kg <= cell[3].kg + 60 && C(6).kg < 900; b.set("sys/fuel/tank-eng", te); const bool open = sw(b, xs[0]) || sw(b, xs[3]);
        auto set = [&](bool o) { b.set(xs[0], o); b.set(xs[3], o); b.set(xs[1], 1); b.set(xs[2], 1); for (auto& p : pump) if (p.rank == 1) b.set(p.sw, !o); }; if (xfInit_) set(!te), xfInit_ = false; else if (te && open && sw(b, "ap/assist")) set(false);
    }
    if (fe_ && b.get("b/fe/hands-off") < .5) {                                                                           // 727: the flight engineer. Take-off and landing: every engine from its own tank; in between tank 2 feeds all three until the tanks are level. He turns the knobs only when he changes over, so the pilot may set something else
        const double side = std::max(C(0).kg, C(2).kg); feT_ = i.wow ? 0 : feT_ + dt; const int want = i.wow || feT_ < 90 || C(1).kg <= side + (feSt_ == 1 ? 25 : 350) ? 0 : 1;
        if (want != feSt_) { if (feSt_ >= 0 || want == 1) { for (int k = 0; k < 3; k++) b.set(xs[k], want); for (auto& p : pump) if (p.cell != 1) b.set(p.sw, want); } feSt_ = want; } b.set("b/fe/fuel-tank2-all", feSt_ == 1);
    }
    int line[kEng] = {0, 1, 2, 3}; if (ne_ == 2) { if (sw(b, xs[0])) line[1] = 0; } else { int first = -1; for (int n = 0; n < ne_; n++) if (sw(b, xs[n])) { if (first < 0) first = n; else line[n] = first; } }      // engines on one line
    for (auto& p : pump) { auto& c = C(p.cell); const int side = c.side < 2 ? c.side : p.over.empty() ? 2 : p.over[0] < (ne_ + 1) / 2 ? 0 : 1; p.dry = c.kg <= (p.leave > 0 ? p.leave : p.over.empty() ? 30 : 60); p.run = !sw(b, p.sw) && (pw(side) || (i.emer && p.over.empty() && !p.stby)) && !p.dry && i.need; }
    for (int n = 0; n < ne_; n++) if (line[n] == n) {                                                                  // one line after the other
        double burn = 0; std::vector<int> ov, mn; int rk = 99; for (int e = 0; e < ne_; e++) if (line[e] == n) for (auto& p : pump) if (p.run && std::find(p.over.begin(), p.over.end(), e) != p.over.end()) rk = std::min(rk, p.rank); auto add = [](std::vector<int>& v, int k) { if (std::find(v.begin(), v.end(), k) == v.end()) v.push_back(k); };
        for (int e = 0; e < ne_; e++) if (line[e] == n) { burn += i.eng[e].ff * dt; for (auto& p : pump) if (p.run) { if (p.rank == rk && std::find(p.over.begin(), p.over.end(), e) != p.over.end()) add(ov, p.cell); if (p.over.empty() && p.eng == e) add(mn, p.cell); } }
        const std::vector<int>& src = ov.empty() ? mn : ov; const bool ok = !src.empty(); if (ok) for (int k : src) C(k).kg = std::max(0.0, C(k).kg - burn / (double)src.size());
        for (int e = 0; e < ne_; e++) if (line[e] == n) { auto& c = C(feed_[(size_t)e]); press[e] = ok; if (!ok) c.kg = std::max(0.0, c.kg - i.eng[e].ff * dt); const bool grav = i.pAlt < 7600 && c.kg > 40; ec[e].fuelAvail = !i.f.lpShut[e] && (ok || grav); if (!i.f.lpShut[e] && i.f.engLeak[e] > 0 && i.in.master[e]) { const double l = std::min(c.kg, i.f.engLeak[e] * dt); c.kg -= l; leaked += l; } }
    }
}
void FuelNet::step(double dt, const FuelIn& i, PropertyBus& b, EngineCmd* ec, double& leaked) {
    auto pw = [&](int side) { return side == 0 ? i.acL : side == 1 ? i.acR : i.acL || i.acR; }; auto C = [&](int k) -> Cell& { return cell[(size_t)k]; };
    if (kind_ == KBOE) feedBoeing(dt, i, b, ec, leaked); else {
    // ---- engine feed: the stand-by pump runs when no main pump of its engine delivers
    bool own[kEng] = {}; for (auto& p : pump) if (p.eng >= 0 && !p.stby) { auto& c = C(p.cell); const bool w = !sw(b, p.sw) && (pw(c.side) || i.emer) && c.kg > 30; p.run = w && i.need; p.dry = c.kg <= 30; own[p.eng] |= w; }
    { bool m[kEng]; for (int n = 0; n < kEng; n++) m[n] = own[n]; for (auto& p : pump) if (p.eng >= 0 && p.stby) { auto& c = C(p.cell); const bool w = !m[p.eng] && !sw(b, p.sw) && (pw(c.side) || i.emer) && c.kg > 30; p.run = w && i.need; p.dry = c.kg <= 30; own[p.eng] |= w; } }
    static const char* const xs[kEng] = {"controls/fuel-xfeed", "controls/ovhd/xfeed-2", "controls/ovhd/xfeed-3", "controls/ovhd/xfeed-b"}; bool xo[kEng] = {}; int nx = 0, np = 0; for (int n = 0; n < ne_; n++) { xo[n] = sw(b, ne_ > 2 ? xs[n] : xs[0]); nx += xo[n]; np += xo[n] && own[n]; }
    double pool = 0, burn[kEng] = {}; for (int n = 0; n < ne_; n++) { const double q = i.eng[n].ff * dt; if (xo[n] && nx > 1 && np > 0) pool += q; else burn[n] += q; } if (np > 0) for (int n = 0; n < ne_; n++) if (xo[n] && own[n]) burn[n] += pool / np;         // lines joined by the crossfeed: every tank with a running pump gives the same share
    for (int n = 0; n < ne_; n++) {
        auto& c = C(feed_[(size_t)n]); press[n] = own[n] || (xo[n] && nx > 1 && np > 0); c.kg = std::max(0.0, c.kg - burn[n]); const bool grav = i.pAlt < 6100 && c.kg > 40;       // without pumps by gravity, at low altitude only
        ec[n].fuelAvail = !i.f.lpShut[n] && (press[n] || grav); if (!i.f.lpShut[n] && i.f.engLeak[n] > 0 && i.in.master[n]) { const double l = std::min(c.kg, i.f.engLeak[n] * dt); c.kg -= l; leaked += l; }
    }
    }
    if (i.apuFlow > 0) { auto& c = C(apu_); c.kg = std::max(0.0, c.kg - i.apuFlow * dt); }
    for (int k = 0; k < kTanks; k++) if (i.f.fuelLeak[k] > 0) { double t = 0; for (auto& q : cell) if (q.side == k) t += q.kg; double l = std::min(std::max(0.0, t - i.f.fuelFloor[k]), i.f.fuelLeak[k] * dt); leaked += l; const bool torn = i.f.fuelFloor[k] > 0; for (int g = groups - 1; g >= 0 && l > 0; g--) for (auto& q : cell) if (q.side == k && q.group == (torn ? g : groups - 1 - g) && q.kg > 0) { const double d = std::min(q.kg, l); q.kg -= d; l -= d; } }
    // ---- transfers. A source tank gives as much as its pumps carry: 5 kg/s each (E)
    for (int& s : state_) s = 0; if (kind_ != KBOE) for (auto& p : pump) if (p.eng < 0) { auto& c = C(p.cell); p.run = false; p.dry = c.kg <= 1; }
    const bool jett = !i.wow && jettRate_ > 0 && sw(b, O + "jett-arm") && sw(b, O + "jett-active"); jettKgps = 0;
    auto carry = [&](const std::vector<int>& src, const std::vector<int>& dst, double hiFrac) {                          // through the gallery into the tanks that ask for fuel; returns kg
        double cap = 0; std::vector<int> from; for (int s : src) { double q = 0; for (auto& p : pump) if (p.eng < 0 && p.cell == s && !sw(b, p.sw) && pw(C(s).side) && C(s).kg > 1) { p.run = true; q += 5; } if (q > 0) { from.push_back(s); cap += q * dt; } }
        double want = 0; for (int d : dst) want += std::max(0.0, hiFrac * C(d).cap - C(d).kg); const double mv = std::min(cap, want); if (mv <= 0 || from.empty()) return 0.0; const double got = take(from, mv, true); for (int d : dst) C(d).kg += got * std::max(0.0, hiFrac * C(d).cap - C(d).kg + 0.0) / want; return got;
    };
    if (kind_ == KBOE) { for (size_t n = 0; n < move_.size(); n++) { const Move& m = move_[n]; int run = 0; for (auto& q : m.off) run += !sw(b, q); const double mv = std::min({m.rate * dt * (m.off.empty() ? 1.0 : (double)run / (double)m.off.size()), C(m.from).kg - m.leave, C(m.to).cap - C(m.to).kg}); if (mv > 0 && (C(m.watch).kg < m.below || (!m.sw.empty() && sw(b, m.sw))) && (!m.power || pw(2))) { C(m.from).kg -= mv; C(m.to).kg += mv; if (n < 4) state_[n] = 1; } } }
    else if (kind_ == K380) {
        // the four feed tanks are kept nearly full from the inner, then the mid tanks; the trim tank follows when they fall below 6 t, the outer tanks below 4 t
        const std::vector<int> F(feed_.begin(), feed_.end()), I = {find("li"), find("ri")}, M = {find("lm"), find("rm")}, U = {find("lo"), find("ro")}, T = {find("trim")}; auto left = [&](const std::vector<int>& v) { double s = 0; for (int k : v) s += C(k).kg; return s; };
        std::vector<int> a, tq, oq; const bool im = left(I) + left(M) > 2, lowMid = left(I) < 2 && left(M) < 8000; double lo = 1e9; for (int n = 0; n < 4; n++) lo = std::min(lo, C(F[(size_t)n]).kg);
        for (int n = 0; n < 4; n++) { auto& c = C(F[(size_t)n]); const double f = lowMid ? c.kg / 21700 : c.fill(); if (f < 0.882) top_[n] = true; if (f > 0.927) top_[n] = false; if (top_[n] && im && (!lowMid || c.kg < lo + 400)) a.push_back(F[(size_t)n]); if (c.kg < 5900) trimTop_[n] = true; if (c.kg > 6900) trimTop_[n] = false; if (trimTop_[n]) tq.push_back(F[(size_t)n]); if (c.kg < 4000) outTop_[n] = true; if (c.kg > 5000) outTop_[n] = false; if (outTop_[n]) oq.push_back(F[(size_t)n]); }
        const bool mi = sw(b, O + "fuel-xi-man"), mm = sw(b, O + "fuel-xm-man"), mo = sw(b, O + "fuel-xo-man"), mt = sw(b, O + "fuel-xt-man"); const int tf = (int)std::lround(b.get(O + "trim-feed"));
        const bool au = i.fqms && !jett; if (mi) state_[0] = carry(I, F, 1) > 0; else if (au && !a.empty() && left(I) > 2) state_[0] = carry(I, a, .93) > 0; if (mm) state_[1] = carry(M, F, 1) > 0; else if (au && !a.empty() && left(I) <= 2 && left(M) > 2) state_[1] = carry(M, a, .93) > 0;
        // the trim tank also comes forward when the centre of gravity is further aft than planned. TRIM TK FEED: ISOL -1, AUTO 0, FWD 1
        if (tf >= 0) { if (mt || tf > 0) state_[2] = carry(T, F, 1) > 0; else if (i.fqms && !tq.empty()) state_[2] = carry(T, tq, .32) > 0; else if (i.fqms && !i.wow && i.cg > 0.425 && C(T[0]).kg > 1) state_[2] = carry(T, M, 1) > 0; }
        if (mo) state_[3] = carry(U, F, 1) > 0; else if (i.fqms && !oq.empty() && left(T) <= 2) state_[3] = carry(U, oq, .24) > 0;
    } else {
        // the centre tank keeps the inner tanks full: a transfer begins when one is 2 t below full and ends when it is full. In MAN it runs all the time
        const int ctr = find("ctr"); std::vector<int> in[2]; for (size_t k = 0; k < cell.size(); k++) if (cell[k].id[0] == 'i') in[cell[k].side].push_back((int)k); const bool man = sw(b, O + "fuel-ctr-feed-man");
        if (ctr >= 0 && C(ctr).cap > 10) for (int s = 0; s < 2; s++) {
            Pump* p = nullptr; for (auto& q : pump) if (q.eng < 0 && q.cell == ctr && q.key == (s ? "ctr-r" : "ctr-l")) p = &q; bool low = false, full = true; for (int k : in[s]) low |= C(k).kg < C(k).cap - 2000, full &= C(k).kg > C(k).cap - 20; if (low) ctrTop_[s] = true; if (full) ctrTop_[s] = false;
            const bool sel = p && !sw(b, p->sw) && pw(s) && i.need, go = sel && (C(ctr).kg > 1 || man) && ((ctrTop_[s] && i.fqms) || man); if (p) { p->run = go; } if (!go || C(ctr).kg <= 0) continue;
            double want = 0; for (int k : in[s]) want += C(k).cap - C(k).kg; const double mv = std::min({7.0 * dt, want, C(ctr).kg}); if (want > 0) { C(ctr).kg -= mv; for (int k : in[s]) C(k).kg += mv * (C(k).cap - C(k).kg + mv * 0) / want; state_[0] = 1; }
        }
        // the outer tanks empty into the inner ones by gravity when an inner tank falls below 3.5 t, or by push-button
        bool low = false; for (int s = 0; s < 2; s++) for (int k : in[s]) low |= C(k).kg < 3500; if (low) outer_ = true; const bool ox = outer_ || sw(b, O + "fuel-outr-xfr"); for (int s = 0; s < 2 && ox; s++) { auto& o = C(find(s ? "or" : "ol")); if (o.kg <= 0) continue; int to = in[s][0]; for (int k : in[s]) if (C(k).kg < C(to).kg) to = k; const double mv = std::min({2.0 * dt, o.kg, C(to).cap - C(to).kg}); if (mv > 0) { o.kg -= mv; C(to).kg += mv; state_[3] = 1; } }
        // A340-500/-600: once the centre tank is empty the larger inboard tanks (engines 2 and 3) help the outboard ones until all four hold the same
        if (kind_ == K346) for (int s = 0; s < 2; s++) { auto& big = C(find(s ? "i3" : "i2")); auto& sm = C(find(s ? "i4" : "i1")); if ((ctr < 0 || C(ctr).kg < 1) && big.kg > sm.kg + 200 && sm.kg < sm.cap - 20 && pw(s)) { const double mv = std::min(4.0 * dt, big.kg - sm.kg); big.kg -= mv; sm.kg += mv; state_[1] = 1; } }
    }
    // ---- to the other wing by push-button, 9.4 t/h (E)
    static const char* xw[2] = {"controls/ovhd/fuel-xfr-l", "controls/ovhd/fuel-xfr-r"}; for (int s = 0; s < 2; s++) { state_[4 + s] = 0; if (!sw(b, xw[s]) || !pw(s)) continue; int src = -1, dst = -1; for (size_t k = 0; k < cell.size(); k++) { if (cell[k].side == s && cell[k].group < groups - 1 && (src < 0 || cell[k].kg > C(src).kg)) src = (int)k; if (cell[k].side == (s ^ 1) && cell[k].group < groups - 1 && (dst < 0 || cell[k].cap - cell[k].kg > C(dst).cap - C(dst).kg)) dst = (int)k; } if (src < 0 || dst < 0 || C(src).kg < 1500) continue; const double mv = std::min(2.6 * dt, C(dst).cap - C(dst).kg); C(src).kg -= mv; C(dst).kg += mv; state_[4 + s] = 1; }
    // ---- jettison: the transfer tanks through the pipes at the trailing edge, down to what must stay on board
    if (jett) { double all = 0; for (auto& c : cell) all += c.kg; double can = 0; std::vector<int> from; for (int k : jettFrom_) { const bool w = pw(C(k).side); if (w && C(k).kg > 1) from.push_back(k), can += C(k).kg; for (auto& p : pump) if (p.cell == k && p.eng < 0 && w && C(k).kg > 1) p.run = true; } const double q = std::min({jettRate_ * dt, can, std::max(0.0, all - std::max(jettStop_, kind_ == KBOE ? b.get("b/fuel/remain-kg") : 0.0))}); if (q > 0) jettKgps = take(from, q, true) / dt; }
}
void FuelNet::publish(PropertyBus& b, bool powered) {
    for (auto& c : cell) b.set("fuel/cell-" + c.id + "-kg", c.kg); b.set("cfg/fuel-scheme", kind_); b.set("sys/fuel/jett-kgps", jettKgps); static const char* st[6] = {"sys/fuel/xfr-inner", "sys/fuel/xfr-mid", "sys/fuel/xfr-trim", "sys/fuel/xfr-outer", "sys/fuel/xfr-l", "sys/fuel/xfr-r"}; for (int k = 0; k < 6; k++) b.set(st[k], state_[k]);
    for (auto& p : pump) { const bool off = sw(b, p.sw); const std::string n = "sys/fuel/" + p.key; b.set(n, off ? 0 : p.run ? 1 : 2); const int s = cell[(size_t)p.cell].side; (void)s; b.set(n + "-fault", kind_ == KBOE ? powered && !p.run && (p.eng >= 0 || !off) : !off && powered && p.eng >= 0 && p.dry); }
    static const char* pr[kEng] = {"sys/fuel/press-1", "sys/fuel/press-2", "sys/fuel/press-3", "sys/fuel/press-4"}; for (int n = 0; n < ne_; n++) b.set(pr[n], press[n]);
}
}  // namespace fdm
