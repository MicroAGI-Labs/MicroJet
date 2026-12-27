#include "Panels.h"
#include "../core/Engines.h"
#include "Sim.h"
#include <cmath>
#include <fstream>
namespace {
double nmBetween(double la1, double lo1, double la2, double lo2) { const double r = M_PI / 180, a = std::pow(std::sin((la2 - la1) * r / 2), 2) + std::cos(la1 * r) * std::cos(la2 * r) * std::pow(std::sin((lo2 - lo1) * r / 2), 2); return 2 * 3440.065 * std::asin(std::sqrt(a)); }
std::string fmt(const char* f, ...) { char t[256]; va_list a; va_start(a, f); vsnprintf(t, sizeof t, f, a); va_end(a); return t; }
std::string clock(Sim& s) { const double u = s.bus.get("sim/time-utc-s"); return fmt("%02d:%02d", (int)(u / 3600) % 24, (int)(u / 60) % 60); }
const char* morseOf(char c) { static const char* L[26] = {".-", "-...", "-.-.", "-..", ".", "..-.", "--.", "....", "..", ".---", "-.-", ".-..", "--", "-.", "---", ".--.", "--.-", ".-.", "...", "-", "..-", "...-", ".--", "-..-", "-.--", "--.."}; static const char* D[10] = {"-----", ".----", "..---", "...--", "....-", ".....", "-....", "--...", "---..", "----."}; return c >= 'A' && c <= 'Z' ? L[c - 'A'] : c >= '0' && c <= '9' ? D[c - '0'] : ""; }
// is the tone of this identification on at time t (dot = 0.13 s, repeated every 8 s)?
bool morseAt(const std::string& id, double t) { const double u = 0.13; double x = std::fmod(t, 8.0) / u, p = 0; for (char c : id) { for (const char* m = morseOf(c); *m; m++) { const double d = *m == '-' ? 3 : 1; if (x >= p && x < p + d) return true; p += d + 1; } p += 2; } return false; }
}  // namespace

void Panels::load(const std::string& dir) {
    std::ifstream f(dir + "/checklists.json"); if (!f) return; const json j = json::parse(f, nullptr, false, true); if (j.is_discarded()) { fprintf(stderr, "checklists.json is not valid\n"); return; }
    auto rd = [](const json& a, std::vector<List>& out) { out.clear(); for (auto& l : a) { List L; L.name = l["name"]; for (auto& i : l["items"]) { Item it; it.text = i[0]; it.act = i[1]; for (size_t k = 2; k < i.size(); k++) it.sensed.push_back({i[k][0], i[k][1], i[k][2]}); L.items.push_back(it); } out.push_back(L); } };
    rd(j.value("normal", json::array()), normal_); rd(j.value("abnormal", json::array()), abnormal_);
}
void Panels::reset(Sim& s) {
    auto& b = s.bus; last_.clear(); for (auto* L : {&normal_, &abnormal_}) for (auto& l : *L) { l.started = false; for (auto& i : l.items) i.ticked = false; } clMode_ = clList_ = clCur_ = all_ = 0; b.set("ecam/more-on", 0); b.set("ecam/cl/mode", 0); log_.clear(); events_ = 0; reply_.clear(); chState_[0] = chState_[1] = 0; chrono_[0] = chrono_[1] = 0; belts_ = mobile_ = -1; emerLt_ = 600; atcT_ = 0; alarmElt_ = false; clrFreq_ = 0;
    const bool air = b.get("gear/left/wow") < 0.5; sector_ = air ? 3 : 0; squawk_ = 1000 + (int)(std::fmod(b.get("sim/time-utc-s"), 700)); { int q = squawk_, o = 0, m = 1; for (int k = 0; k < 4; k++) { o += (q % 8) * m; q /= 8; m *= 10; } squawk_ = o; }
    b.setStr("atc/mailbox", ""); b.set("atc/msg-pending", 0); if (b.get("com/squawk") <= 0 || !air) b.set("com/squawk", air ? squawk_ : 2000); const std::string dep = b.str("fms/dep"), dst = b.str("fms/dest");
    for (Rmp& r : rmp_) { r.page = r.row = 0; r.typed.clear(); r.tel = -1; r.telState = 0; }
    const double gnd = freqOf(s, dep, {"GND", "TWR"}), twr = freqOf(s, dep, {"TWR"}), app = freqOf(s, dst, {"APP", "ARR"}); for (Rmp& r : rmp_) { if (air) { r.act[0] = app > 0 ? app : 124.7; r.sby[0] = freqOf(s, dst, {"TWR"}) > 0 ? freqOf(s, dst, {"TWR"}) : 118.1; } else { r.act[0] = gnd > 0 ? gnd : 121.7; r.sby[0] = twr > 0 ? twr : 118.1; } }
}
bool Panels::hit(PropertyBus& b, const std::string& p) { const double v = b.get(p), c = b.get("count/" + p); auto it = last_.find(p); if (it == last_.end()) { last_[p] = {v, c}; return false; } const bool h = c > it->second.second + 0.5 || v > it->second.first + 0.5; it->second = {v, c}; return h; }
void Panels::event(Sim& s, const std::string& t) { log_.push_back(clock(s) + "  " + t); if (log_.size() > 12) log_.erase(log_.begin()); for (size_t k = 0; k < 12; k++) s.bus.setStr("acms/log/" + std::to_string(k), k < log_.size() ? log_[k] : ""); s.bus.set("acms/count", (double)log_.size()); }

// ---------------------------------------------------------------- frequencies of the airports around, from the open airport data
double Panels::freqOf(Sim& s, const std::string& icao, std::initializer_list<const char*> kinds) { const Airport* a = s.nav.apt(icao); if (!a) return 0; for (auto* k : kinds) for (auto& f : a->freqs) if (f.first.rfind(k, 0) == 0) return f.second; return 0; }
std::string Panels::who(Sim& s, double mhz, bool kind) {
    if (std::fabs(mhz - 121.5) < 0.004) return "GUARD"; const double la = s.bus.get("pos/lat-deg"), lo = s.bus.get("pos/lon-deg"); double best = 160; std::string r;
    for (auto& a : s.nav.apts) for (auto& f : a.freqs) if (std::fabs(f.second - mhz) < 0.004) { const double d = nmBetween(la, lo, a.lat, a.lon); if (d < best) { best = d; std::string c = a.city.empty() ? a.ident : a.city; for (char& x : c) x = (char)toupper(x); r = kind ? c + " " + f.first : c; } }
    return r;
}
void Panels::radios(Sim& s, double dt) {
    auto& b = s.bus; static const char* pk[6] = {"vhf", "hf", "tel", "sqwk", "menu", "nav"}; static const char keys[14] = " 123456789.0C"; bool tx = b.get("com/ptt") > 0.5; const bool classic = b.get("cfg/rmp-classic") > 0.5, voice = classic && (b.get("controls/rmp1-voice") > 0.5 || b.get("controls/rmp2-voice") > 0.5);
    b.set("sim/date-day", s.day); b.set("sim/date-month", s.month); b.set("sim/date-year", s.year);
    if (classic) { const bool ptt = tx; tx = false; for (int n = 1; n <= 2; n++) { const std::string p = "controls/rmp" + std::to_string(n) + "-"; bool other = false; for (const char* k : {"tx-hf1", "tx-hf2", "tx-int", "tx-cab", "tx-pa"}) other |= b.get(p + k) > 0.5; tx |= !other && ((n == 1 && ptt) || b.get(p + "int-rad") < -0.5); } }      // RAD = push to talk; nobody on VHF hears HF, interphone or PA
    double elt = 0, morse = 0, open = 0; const double la = b.get("pos/lat-deg"), lo = b.get("pos/lon-deg"); static const char* dir[3] = {"COMPANY DISPATCH", "MAINTENANCE CTL", "MEDICAL"};
    for (int n = 0; n < 2; n++) {
        Rmp& r = rmp_[n]; const std::string q = "controls/rmp" + std::to_string(n + 1) + "-"; const bool pw = b.get(n ? "sys/elec/ac-2" : "sys/elec/dc-e1") > 0.5; for (int k = 0; k < 6; k++) if (hit(b, q + pk[k]) && pw) { r.page = k; r.typed.clear(); r.row = 0; }
        const std::string kp = q + "key"; if (const double c = b.get("count/" + kp), v = b.get(kp); (c > last_[kp].second + 0.5 || v != last_[kp].first)) { last_[kp] = {v, c}; const int k = (int)std::lround(v); if (k > 0 && k <= 12 && pw) { const char ch = keys[k]; if (ch == 'C') { if (!r.typed.empty()) r.typed.pop_back(); } else if (r.typed.size() < (r.page == 3 ? 4u : 8u) && !(ch == '.' && (r.typed.find('.') != std::string::npos || r.page == 3))) r.typed += ch; } }
        // A330/A340 panel (cfg/rmp-classic): a radio is chosen with its key, two knobs move the standby frequency, the transfer key makes it active
        if (b.get("cfg/rmp-classic") > 0.5) {
            auto turn = [&](const char* w) { const std::string p = q + w; const double v = b.get(p); auto it = last_.find(p); const double d = it == last_.end() ? 0 : v - it->second.first; last_[p] = {v, 0}; return pw && std::fabs(d) < 200 ? (int)std::lround(d) : 0; };
            for (int k = 0; k < 2; k++) if (hit(b, q + (k ? "hf2" : "hf1")) && pw) { r.page = 1; r.row = k; r.typed.clear(); }
            static const char* nk[3] = {"nav-vor", "nav-ls", "nav-adf"}; for (int k = 0; k < 3; k++) if (hit(b, q + nk[k]) && pw) { r.page = 5; r.row = k; r.typed.clear(); }
            if (hit(b, q + "nav-key") && pw) { r.page = r.page == 5 ? 0 : 5; r.row = 0; r.typed.clear(); }
            const int mhz = turn("tune-mhz"), khz = turn("tune-khz"), k = std::clamp(r.row, 0, 2); auto wrap = [](int v, int n) { return ((v % n) + n) % n; };
            if ((mhz || khz) && r.page == 0) { int c = (int)std::lround((r.sby[k] - 118) * 40); if (c < 0 || c >= 760) c = 0; c = wrap(c / 40 + mhz, 19) * 40 + wrap(c % 40 + khz, 40); r.sby[k] = 118 + c * 0.025; }
            else if ((mhz || khz) && r.page == 1 && k < 2) r.hf[k] = std::clamp(r.hf[k] + mhz * 100 + khz, 2000.0, 29999.0);
            else if ((mhz || khz) && r.page == 5 && k < 2) {
                double f = r.nav[k] > 0 ? r.nav[k] : k ? b.get("nav/ils/freq") : b.get("com/vor-freq"); int c = f >= 108 && f < 118 ? (int)std::lround((f - 108) * 20) : 0; c = wrap(c / 20 + mhz, 10) * 20 + wrap(c % 20 + khz, 20); r.nav[k] = f = 108 + c * 0.05;
                if (k == 1) for (auto& e : s.nav.ends) if (e.ils && std::fabs(atof(e.freq.c_str()) - f) < 0.004 && nmBetween(la, lo, e.lat, e.lon) < 60) { s.selectILS(&e); s.say("ILS " + e.ident + ", " + e.apt + " runway " + e.id, 4); break; }
            } else if ((mhz || khz) && r.page == 5) { double f = r.nav[2] > 0 ? r.nav[2] : b.get("com/adf-freq") > 0 ? b.get("com/adf-freq") : 350; r.nav[2] = std::clamp(f + mhz * 10 + khz, 190.0, 1749.0); }
            // transmission keys of the audio panel: one at a time, a VHF key ends the others; HF also calls up its frequency
            static const char* tk[5] = {"tx-hf1", "tx-hf2", "tx-int", "tx-cab", "tx-pa"}; for (int j = 0; j < 5; j++) if (hit(b, q + tk[j]) && b.get(q + tk[j]) > 0.5) { for (int i = 0; i < 5; i++) if (i != j) b.set(q + tk[i], 0); if (j < 2 && pw) { r.page = 1; r.row = j; r.typed.clear(); } }
            for (int j = 1; j <= 3; j++) { const std::string p = q + "lsk" + std::to_string(j); auto it = last_.find(p); if (it != last_.end() && b.get("count/" + p) > it->second.second + 0.5) for (const char* k : tk) b.set(q + k, 0); }
            if (hit(b, q + "xfr") && pw && r.page == 0) { std::swap(r.act[k], r.sby[k]); rmp_[n ^ 1].act[k] = r.act[k]; rmp_[n ^ 1].sby[k] = r.sby[k]; b.set("ui/rmp-seq", b.get("ui/rmp-seq") + 1); const std::string w = who(s, r.act[k]); if (!w.empty()) s.say("VHF" + std::to_string(k + 1) + "  " + fmt("%.3f", r.act[k]) + "  " + w, 3); }
            if (hit(b, q + "reset")) for (const char* c : {"vhf1", "vhf2", "vhf3", "hf1", "hf2", "int", "cab", "pa", "vor1", "vor2", "adf1", "adf2", "ils", "mkr"}) b.set(q + "rx-" + c, 0);
            if (r.page) for (int j = 0; j < 3; j++) if (hit(b, q + "lsk" + std::to_string(j + 1)) && pw) { r.page = 0; r.row = j; r.typed.clear(); }
        }
        for (int k = 0; k < 3; k++) if (hit(b, q + "lsk" + std::to_string(k + 1)) && pw) {
            double v = r.typed.empty() ? 0 : atof(r.typed.c_str()); b.set("ui/rmp-seq", b.get("ui/rmp-seq") + 1);
            if (r.page == 0) {
                if (!r.typed.empty()) { if (r.typed.find('.') == std::string::npos && v > 1000) while (v >= 1000) v /= 10; if (v >= 118 && v < 137) { r.sby[k] = std::round(v * 200) / 200; if (std::fabs(v * 1000 - std::round(v * 1000 / 5) * 5) > 0.5) r.sby[k] = std::round(v * 1000) / 1000; r.row = k; } else s.say("VHF range is 118.000 to 136.990", 3); r.typed.clear(); }
                else if (r.row == k) { std::swap(r.act[k], r.sby[k]); if (n < 2) rmp_[n ^ 1].act[k] = r.act[k], rmp_[n ^ 1].sby[k] = r.sby[k]; const std::string w = who(s, r.act[k]); if (!w.empty()) s.say("VHF" + std::to_string(k + 1) + "  " + fmt("%.3f", r.act[k]) + "  " + w, 3); } else r.row = k;                  // first press: transmit on this radio; again: standby becomes active
            } else if (r.page == 1 && k < 2) { if (!r.typed.empty()) { if (v < 30) v *= 1000; if (v >= 2000 && v < 30000) r.hf[k] = std::round(v); r.typed.clear(); } r.row = k; }
            else if (r.page == 2) { if (r.tel == k && r.telState) { r.telState = 0; r.tel = -1; } else { r.tel = k; r.telState = 1; r.telT = 0; } }
            else if (r.page == 3) { if (k == 0 && r.typed.size() == 4) { bool ok = true; for (char c : r.typed) ok &= c >= '0' && c <= '7'; if (ok) b.set("com/squawk", atof(r.typed.c_str())); else s.say("Transponder codes use the digits 0 to 7", 3); r.typed.clear(); } else if (k == 0) b.set("com/squawk", 2000); else if (k == 1) b.set("com/xpdr-stby", b.get("com/xpdr-stby") < 0.5); else b.set("com/alt-rptg-off", b.get("com/alt-rptg-off") < 0.5); }
            else if (r.page == 4) { if (k == 0) r.stby = !r.stby; else if (k == 1) b.set("com/tones-off", b.get("com/tones-off") < 0.5); else { r = Rmp{}; r.page = 4; } }
            else if (r.page == 5) { if (!r.typed.empty()) { if (k < 2 ? (v >= 108 && v < 118) : (v >= 190 && v < 1750)) { r.nav[k] = v; if (k == 1) for (auto& e : s.nav.ends) if (e.ils && std::fabs(atof(e.freq.c_str()) - v) < 0.004 && nmBetween(la, lo, e.lat, e.lon) < 60) { s.selectILS(&e); s.say("ILS " + e.ident + ", " + e.apt + " runway " + e.id, 4); break; } } r.typed.clear(); } else { r.ident[k] = !r.ident[k]; } r.row = k; }
        }
        if (r.telState == 1 && (r.telT += dt) > 6) r.telState = 2;
        if (!pw) continue; for (int k = 0; k < 3; k++) if (r.act[k] > 118) { open = 1; if ((b.get("controls/ovhd/elt") > 0.5 || alarmElt_) && std::fabs(r.act[k] - 121.5) < 0.004) elt = 1; }
        for (int k = 0; k < 3; k++) if (r.ident[k]) { std::string id; if (k == 1) id = b.get("nav/ils/tuned") > 0.5 ? b.str("nav/ils/ident") : ""; else { double best = k ? 80 : 130; for (auto& a : s.nav.aids) { const bool ndb = a.type.find("NDB") != std::string::npos; if (ndb != (k == 2) || (!ndb && a.type.find("VOR") == std::string::npos)) continue; const double d = nmBetween(la, lo, a.lat, a.lon); if (d < best && (r.nav[k] <= 0 || std::fabs(a.freq - r.nav[k]) < 0.02)) { best = d; id = a.ident; b.setStr(k ? "com/adf-ident" : "com/vor-ident", a.ident); b.set(k ? "com/adf-freq" : "com/vor-freq", a.freq); } } } if (!id.empty() && morseAt(id, morseT_)) morse = 1; }
    }
    morseT_ += dt; if (b.get("com/tones-off") > 0.5 || voice) morse = 0; const bool cids = b.get("cabin/cids-off") < 0.5; auto hear = [&](const char* k) { double v = 0; for (int n = 1; n <= 2; n++) { const std::string q = "controls/rmp" + std::to_string(n) + "-"; if (b.get(q + "rx-" + k) > 0.5 && (b.get("com/rmp" + std::to_string(n) + "/reset") < 0.5 || (classic && std::lround(b.get("controls/audio-sw")) == (n == 1 ? 0 : 2)))) v = std::max(v, b.get(q + "vol-" + k) / 0.6);      /* AUDIO SWITCHING: audio panel 3 takes over for a dead one */ } return v; }; const double vhf = std::max({hear("vhf1"), hear("vhf2"), hear("vhf3")}); b.set("radio/vol-vhf", vhf); b.set("radio/vol-int", hear("int")); b.set("radio/vol-cab", cids ? hear("cab") : 0); const double spk = std::max(b.get("controls/loudspeaker-l"), b.get("controls/loudspeaker-r")) * vhf; b.set("radio/morse", morse * spk); b.set("radio/elt", elt * spk); b.set("radio/open", open * spk); b.set("radio/tx", tx);
    // transmitting: whoever is on the frequency answers
    if (tx) txT_ += dt; else { if (txT_ > 0.5) { const std::string w = who(s, rmp_[0].act[rmp_[0].row]); std::string t = b.str("fms/flight-number"); if (t.empty()) t = "MJT350"; if (!w.empty() && w != "GUARD") { reply_ = w + ": " + t + ", go ahead"; replyKind_ = 0; atcT_ = -2.2; } else if (w == "GUARD") reply_ = "Station on guard, this is a distress frequency", replyKind_ = 0, atcT_ = -2; } txT_ = 0; }
    if (!reply_.empty() && atcT_ < 0) { atcT_ += dt; if (atcT_ >= 0) { s.talk(reply_, replyKind_, 5); reply_.clear(); } }
    // ATIS: read out what the weather is while its frequency is active
    { const std::string w = who(s, rmp_[0].act[rmp_[0].row]); if (w.size() > 5 && w.rfind("ATIS") == w.size() - 4) { atisT_ -= dt; if (atisT_ <= 0) { atisT_ = 25; const auto& x = s.wx; s.talk(w + ": wind " + fmt("%03.0f degrees %.0f knots", x.windDir, x.windKt) + (x.gust > 3 ? fmt(" gusting %.0f", x.windKt + x.gust) : "") + (x.fog > 0.3 ? ", fog" : x.precip > 0.3 ? ", rain" : "") + fmt(", cloud base %.0f feet, QNH %.0f", std::round(x.base * 3.281 / 100) * 100, x.qnh), 0, 12); } } else atisT_ = 0; }
    // transponder keys of the A330/A340: 0..7, 10 = CLR; the fourth digit sets the code
    if (hit(b, "controls/xpdr-key")) { const int k = (int)std::lround(b.get("controls/xpdr-key")), m = (int)b.get("com/xpdr-digits"); const double c = b.get("com/xpdr-typed") * 10 + k; if (k > 7) b.set("com/xpdr-digits", 0), b.set("com/xpdr-typed", 0); else if (m >= 3) b.set("com/squawk", c), b.set("com/xpdr-digits", 0), b.set("com/xpdr-typed", 0), s.say("Transponder code " + fmt("%04.0f", c), 2); else b.set("com/xpdr-digits", m + 1), b.set("com/xpdr-typed", c); }
    if (hit(b, "controls/surv-ident")) { b.set("com/ident-t", b.get("sys/surv/xpdr-off") > 0.5 || b.get("com/xpdr-stby") > 0.5 ? 0 : 18); s.say("Transponder IDENT", 2); } b.set("com/ident-t", std::max(0.0, b.get("com/ident-t") - dt)); for (int n = 1; n <= 2; n++) rmpDraw(s, n); (void)dir;
}
// four text columns per row: name, active, standby, state (0 off, 1 selected, 2 transmitting, 3 info)
void Panels::rmpDraw(Sim& s, int n) {
    auto& b = s.bus; const Rmp& r = rmp_[n - 1]; const std::string P = "com/rmp" + std::to_string(n) + "/"; auto row = [&](int k, const std::string& nm, const std::string& a, const std::string& y, int st, const std::string& note = "") { const std::string q = P + "r" + std::to_string(k) + "/"; b.setStr(q + "name", nm); b.setStr(q + "act", a); b.setStr(q + "sby", y); b.set(q + "st", st); b.setStr(q + "note", note); };
    b.set(P + "page", r.page); b.setStr(P + "typed", r.typed); b.set(P + "row", r.row); b.set(P + "sel", r.page == 1 ? 3 + r.row : r.page == 5 ? 10 + r.row : r.page ? 30 : r.row); const bool tx = b.get("com/ptt") > 0.5; static const char* dir[3] = {"DISPATCH", "MAINT CTL", "MEDICAL"};
    switch (r.page) {
        case 0: for (int k = 0; k < 3; k++) row(k, "VHF" + std::to_string(k + 1), r.act[k] > 0 ? fmt("%.3f", r.act[k]) : "DATA", fmt("%.3f", r.sby[k]), r.row == k ? (tx ? 2 : 1) : 0, r.act[k] > 0 ? who(s, r.act[k]) : "ACARS"); break;
        case 1: for (int k = 0; k < 2; k++) row(k, "HF" + std::to_string(k + 1), fmt("%.0f", r.hf[k]), "USB", r.row == k ? (tx ? 2 : 1) : 0, "SELCAL AK-LM"); row(2, "", "", "", 0); break;
        case 2: for (int k = 0; k < 3; k++) row(k, "TEL" + std::to_string(k + 1), dir[k], r.tel == k ? (r.telState == 2 ? "CONNECTED" : "DIALLING") : "", r.tel == k ? 1 + (r.telState == 2) : 0); break;
        case 3: row(0, "CODE", fmt("%04.0f", b.get("com/squawk")), r.typed.empty() ? "VFR 2000" : r.typed, 1, b.get("com/ident-t") > 0 ? "IDENT" : ""); row(1, "XPDR", b.get("com/xpdr-stby") > 0.5 ? "STBY" : "AUTO", "", 0); row(2, "ALT RPTG", b.get("com/alt-rptg-off") > 0.5 ? "OFF" : "ON", "", 0); break;
        case 4: row(0, "STBY NAV", r.stby ? "ON" : "OFF", "", r.stby); row(1, "NAV IDENT", b.get("com/tones-off") > 0.5 ? "MUTED" : "ON", "", 0); row(2, "RESET", "RMP " + std::to_string(n), "", 0); break;
        case 5: row(0, "VOR", r.nav[0] > 0 ? fmt("%.2f", r.nav[0]) : b.get("com/vor-freq") > 0 ? fmt("%.2f", b.get("com/vor-freq")) : "AUTO", r.ident[0] ? "IDENT ON" : "IDENT OFF", r.ident[0] ? 1 : 0, b.str("com/vor-ident")); row(1, "LS", b.get("nav/ils/tuned") > 0.5 ? fmt("%.2f", b.get("nav/ils/freq")) : "AUTO", r.ident[1] ? "IDENT ON" : "IDENT OFF", r.ident[1] ? 1 : 0, b.get("nav/ils/tuned") > 0.5 ? b.str("nav/ils/ident") : ""); row(2, "ADF", r.nav[2] > 0 ? fmt("%.0f", r.nav[2]) : b.get("com/adf-freq") > 0 ? fmt("%.0f", b.get("com/adf-freq")) : "AUTO", r.ident[2] ? "IDENT ON" : "IDENT OFF", r.ident[2] ? 1 : 0, b.str("com/adf-ident")); break;
    }
}

// ---------------------------------------------------------------- controller-pilot datalink: clearance at the stand, then the next frequency at every hand-over
void Panels::datalink(Sim& s, double dt) {
    auto& b = s.bus; std::string fn = b.str("fms/flight-number"); if (fn.empty()) fn = "MJT350"; const std::string dep = b.str("fms/dep"), dst = b.str("fms/dest"); const bool gnd = b.get("gear/left/wow") > 0.5; const double alt = b.get("pos/alt-msl-ft"), ra = b.get("pos/ra-ft"), dist = b.get("nav/dist-to-dest-nm"); ringT_ += dt;
    auto send = [&](const std::string& from, const std::string& text) { b.setStr("atc/mailbox", from + "  " + clock(s) + "Z\n" + text); b.set("atc/msg-pending", 1); b.set("atc/msg-seq", b.get("atc/msg-seq") + 1); ringT_ = 0; };
    auto contact = [&](const std::string& icao, std::initializer_list<const char*> kinds) { const double f = freqOf(s, icao, kinds); if (f <= 0) return false; clrFreq_ = f; clrWho_ = who(s, f); if (clrWho_.empty()) clrWho_ = icao; send("ATC", fn + "\nCONTACT " + clrWho_ + "\n" + fmt("%.3f", f)); return true; };
    if (b.get("atc/msg-pending") < 0.5) switch (sector_) {
        case 0: if (gnd && !dep.empty() && !dst.empty() && (t_ > 20 || b.get("vel/gs-kt") > 60)) { sector_ = 1; if (b.get("vel/gs-kt") < 5) send(dep + " DELIVERY", fn + " CLRD TO " + dst + "\nRWY " + b.str("fms/dep-rwy") + "  SQK " + fmt("%04d", squawk_) + "\nCLB FL" + fmt("%.0f", b.get("fms/crz-fl")) + " AS FILED"); } else if (!gnd) sector_ = 1; break;
        case 1: if (!gnd && ra > 1500) { sector_ = 2; contact(dep, {"DEP", "APP", "RDR"}); } break;
        case 2: if (alt > 13000) { sector_ = 3; const double la = b.get("pos/lat-deg"), lo = b.get("pos/lon-deg"); double best = 1e9; const Airport* A = nullptr; for (auto& a : s.nav.apts) for (auto& f : a.freqs) if (f.first.rfind("RDR", 0) == 0 || f.first.rfind("FIC", 0) == 0) { const double d = nmBetween(la, lo, a.lat, a.lon); if (d < best) best = d, A = &a; } if (A) contact(A->ident, {"RDR", "FIC"}); } else if (dist > 0 && dist < 35) sector_ = 3; break;
        case 3: if (!gnd && dist > 0 && dist < 40 && alt < 15000) { sector_ = 4; contact(dst, {"APP", "ARR"}); } break;
        case 4: if (!gnd && dist > 0 && dist < 12) { sector_ = 5; contact(dst, {"TWR"}); } break;
        case 5: if (gnd && b.get("vel/gs-kt") < 40) { sector_ = 6; contact(dst, {"GND", "TWR"}); } break;
    }
    for (Rmp& r : rmp_) for (double a : r.act) if (clrFreq_ > 0 && std::fabs(a - clrFreq_) < 0.004) { reply_ = clrWho_ + ": " + fn + ", identified"; replyKind_ = 0; atcT_ = -3; clrFreq_ = 0; b.set("atc/msg-pending", 0); b.setStr("atc/mailbox", ""); }
    if (hit(b, "atc/ack")) {
        b.set("atc/ack", 0); last_["atc/ack"].first = 0;
        if (b.get("atc/msg-pending") > 0.5) { b.set("atc/msg-pending", 0); std::string m = b.str("atc/mailbox"); b.setStr("atc/mailbox", m + "\nWILCO SENT"); if (clrFreq_ > 0) { for (Rmp& r : rmp_) r.sby[0] = clrFreq_; s.say(s.H.bo ? "Frequency loaded into the standby window of VHF 1: press the transfer key to change" : "Frequency loaded into RMP standby: press the VHF1 line key to change", 5); } else if (m.find("SQK") != std::string::npos) b.set("com/squawk", squawk_); }
        else if (b.str("atc/mailbox").empty()) { send(b.str("fms/dest"), fmt("QNH %.0f  WIND %03.0f/%.0f", s.wx.qnh, s.wx.windDir, s.wx.windKt) + "\nNO OTHER MESSAGE"); b.set("atc/msg-pending", 0); } else b.setStr("atc/mailbox", "");
    }
    b.set("atc/ring", b.get("atc/msg-pending") > 0.5 && ringT_ > 15 && std::fmod(ringT_, 15) < 0.4 && b.get("sys/flight-phase") != 4);
}

// ---------------------------------------------------------------- electronic checklists and the keys of the ECAM control panel
void Panels::checklists(Sim& s, double dt) {
    auto& b = s.bus; (void)dt; auto met = [&](const Item& i) { if (i.sensed.empty()) return i.ticked; for (auto& c : i.sensed) { const double v = b.get(c.prop); if (v < c.lo || v > c.hi) return false; } return true; }; auto done = [&](const List& l) { for (auto& i : l.items) if (!met(i)) return false; return true; };
    bool alert = false; for (int k = 0; k < 3; k++) { const std::string l = b.str("ecam/line/" + std::to_string(k)); alert |= l.rfind("RED|", 0) == 0 || l.rfind("AMBER|", 0) == 0; }
    const bool menu = hit(b, "ecam/cl-menu"), abn = hit(b, "ecam/abn-proc"), up = hit(b, "ecam/up"), down = hit(b, "ecam/down"), tick = hit(b, "ecam/tick"); for (auto* k : {"ecam/cl-menu", "ecam/abn-proc", "ecam/up", "ecam/down", "ecam/tick"}) if (b.get("count/" + std::string(k)) <= 0 || true) { b.set(k, 0); last_[k].first = 0; }
    if (menu) { clMode_ = clMode_ == 1 || clMode_ == 2 ? 0 : 1; clCur_ = 0; if (clMode_) for (size_t k = 0; k < normal_.size(); k++) if (!done(normal_[k])) { clCur_ = (int)k; break; } }
    if (abn) { clMode_ = clMode_ == 3 || clMode_ == 4 ? 0 : 3; clCur_ = 0; }
    std::vector<List>& L = clMode_ >= 3 ? abnormal_ : normal_; const bool list = clMode_ == 2 || clMode_ == 4;
    if (clMode_ && L.empty()) clMode_ = 0;
    if (clMode_) {
        const int n = list ? (int)L[(size_t)clList_].items.size() + 1 : (int)L.size(); if (up) clCur_ = std::max(0, clCur_ - 1); if (down) clCur_ = std::min(n - 1, clCur_ + 1);
        if (tick) { if (!list) { clList_ = clCur_; clMode_++; clCur_ = 0; L[(size_t)clList_].started = true; auto& it = L[(size_t)clList_].items; while (clCur_ < (int)it.size() && met(it[(size_t)clCur_])) clCur_++; } else { auto& it = L[(size_t)clList_].items; if (clCur_ < (int)it.size()) { if (it[(size_t)clCur_].sensed.empty()) it[(size_t)clCur_].ticked = !it[(size_t)clCur_].ticked; else s.say("This line follows the aircraft: " + it[(size_t)clCur_].text + ", " + it[(size_t)clCur_].act, 3); while (clCur_ < (int)it.size() && met(it[(size_t)clCur_])) clCur_++; } else { clMode_ = clMode_ == 2 && done(L[(size_t)clList_]) ? 1 : 0; clCur_ = clMode_ ? std::min(clList_ + 1, (int)L.size() - 1) : 0; } } }
    } else if (alert) { if (tick) b.set("ecam/alert-tick", b.get("ecam/alert-tick") + 1); if (up) b.set("ecam/alert-move", b.get("ecam/alert-move") - 1); if (down) b.set("ecam/alert-move", b.get("ecam/alert-move") + 1); }
    else if (tick || up || down) { b.set("ecam/cursor-blink", 1); }
    if (hit(b, "ecam/more")) { b.set("ecam/more", 0); last_["ecam/more"].first = 0; const bool on = b.get("ecam/more-on") < 0.5; b.set("ecam/more-on", on); if (on && !alert) b.set("controls/sd-page", 14); } if (b.get("ecam/more-on") > 0.5 && !alert && std::lround(b.get("controls/sd-page")) != 14) b.set("ecam/more-on", 0);
    // system page keys: a second press of the same key gives the page back to the automatic logic; ALL steps through the pages
    { const std::string k = "controls/sd-page"; const double v = b.get(k), c = b.get("count/" + k); auto& l = last_[k]; if (c > l.second + 0.5) { if (std::lround(v) == 99) { static const int seq[] = {1, 2, 3, 4, 5, 6, 15, 7, 8, 9, 10, 11, 12, 16, 14}; int at = -1; for (int q = 0; q < 15; q++) if (seq[q] == all_) at = q; all_ = seq[(at + 1) % 15]; b.set(k, all_); } else if (v > 0 && v == l.first) b.set(k, 0); } all_ = (int)std::lround(b.get(k)); l = {b.get(k), c}; }
    b.set("ecam/cl/mode", clMode_); b.set("ecam/cl/cursor", clCur_); if (!clMode_) { b.set("ecam/cl/n", 0); return; } const bool lst = clMode_ == 2 || clMode_ == 4; const List* sel = lst ? &L[(size_t)clList_] : nullptr; b.setStr("ecam/cl/title", sel ? sel->name : clMode_ == 1 ? "CHECKLISTS MENU" : "ABNORMAL PROC"); const size_t n = sel ? sel->items.size() : L.size(); b.set("ecam/cl/n", (double)n); b.set("ecam/cl/done", sel && done(*sel));
    for (size_t k = 0; k < n; k++) { const std::string q = "ecam/cl/" + std::to_string(k) + "/"; b.setStr(q + "text", sel ? sel->items[k].text : L[k].name); b.setStr(q + "act", sel ? sel->items[k].act : ""); b.set(q + "done", sel ? met(sel->items[k]) : L[k].started && done(L[k])); }
}

// ---------------------------------------------------------------- cabin: calls, signs, emergency lighting
void Panels::cabin(Sim& s, double dt) {
    auto& b = s.bus; const bool gnd = b.get("gear/left/wow") > 0.5, dc = b.get("sys/elec/dc") > 0.5; struct Call { const char* p; const char* who; int chime; }; static const Call C[] = {{"all", "Cabin crew: all stations ready", 1}, {"purs", "Purser: yes, captain?", 1}, {"fwd", "Forward galley: go ahead", 1}, {"exit2", "Door 2: go ahead", 1}, {"aft", "Aft galley: go ahead", 1}, {"rest", "Crew rest: good morning", 1}, {"emer", "Purser: on my way to the cockpit", 3}};
    const bool cids = b.get("cabin/cids-off") < 0.5; for (auto& c : C) if (hit(b, std::string("controls/ovhd/call-") + c.p) && dc && cids) { b.set("cabin/chime-n", c.chime); b.setStr("cabin/chime-kind", std::to_string(c.chime)); b.set("cabin/chime-seq", b.get("cabin/chime-seq") + 1); reply_ = c.who; replyKind_ = 1; atcT_ = -(c.chime == 3 ? 5 : 3.5); }
    const bool mech = b.get("controls/ovhd/call-mech") > 0.5; b.set("cabin/horn", mech && gnd && dc); if (hit(b, "controls/ovhd/call-mech") && dc) { if (gnd && b.get("vel/gs-kt") < 1) { reply_ = "Ground crew: go ahead, cockpit"; replyKind_ = 1; atcT_ = -4; } else s.say("The mechanic's horn is in the nose gear bay: it works on the ground only", 4); }
    // signs: ON, or AUTO with gear, slats, low altitude and cabin pressure
    const double sb = b.get("controls/seat-belts"), nm = b.get("controls/no-mobile"); const bool low = b.get("pos/alt-press-ft") < 10000, conf = b.get("controls/flaps") > 0.5 || b.get("gear/left/pos") > 0.5, press = b.get("sys/press/cabin-alt-ft") > 9550 && !gnd; const int belts = dc && (sb > 0.75 || (sb > 0.25 && (conf || press || (low && !gnd)))), mob = dc && (nm > 0.75 || (nm > 0.25 && (b.get("gear/left/pos") > 0.5 || press)));
    // cockpit lighting: every lamp needs its supply, so a dark aircraft is dark inside as well. Emergency power keeps the dome, flood and panel lights
    {   const double pdc = b.get("sys/elec/dc") > 0.5 ? 1 : 0, pan = b.get("sys/elec/ac") > 0.5 || b.get("sys/elec/emer") > 0.5 ? 1 : pdc * 0.7; static const char* L[] = {"dome", "flood", "flood-ped", "map-l", "map-r", "console-l", "console-r", "floor-l", "floor-r", "ois-l", "ois-r", "stby-compass", "map-obs"}; const bool storm = b.get("b/lights-storm") > 0.5; for (int k = 0; k < (int)std::size(L); k++) b.set(std::string("cockpit/") + L[k], (storm && (k < 3 || k == 5 || k == 6) ? 1 : b.get(std::string("controls/light-") + L[k])) * pdc);   // STORM: dome and flood lights full, against the glare of lightning
        const double mb = b.get("b/x/master-bright-on") > 0.5 ? b.get("b/x/master-bright") - 0.5 : 0; auto knob = [&](const char* n) { const double v = b.get(n); return v < 0.02 ? v : std::clamp(v + mb, 0.05, 1.0); };   /* MASTER BRIGHT of the 777 and 787 moves all of them together */ b.set("cockpit/integ", knob("controls/light-panel") * pan); b.set("cockpit/integ-ovhd", knob("controls/light-ovhd") * pan); const int ann = (int)std::lround(b.get("controls/ann-light")); const bool test = ann == 2 || b.get("controls/fcu-lt-test") > 0.5; b.set("cockpit/lamp", pdc * (ann == 1 && !test ? 0.42 : 1)); b.set("cockpit/lamp-test", test && pdc > 0); { const bool ev = b.get("controls/ovhd/evac") > 0.5; if (!ev) b.set("cabin/evac-horn-off", 0); else if (b.get("controls/ovhd/horn-off") > 0.5) b.set("cabin/evac-horn-off", 1); b.set("cabin/evac-horn", ev && b.get("cabin/evac-horn-off") < 0.5); } b.set("cabin/evac-lamp", b.get("controls/ovhd/evac") > 0.5 && std::fmod(t_, 0.8) < 0.45); }
    if (belts_ >= 0 && (belts != belts_ || mob != mobile_)) b.set("cabin/sign-seq", b.get("cabin/sign-seq") + 1); belts_ = belts; mobile_ = mob; b.set("sys/signs/belts", belts); b.set("sys/signs/mobile", mob);
    // emergency exit lights: ON, or ARM when the normal power is gone; their own batteries last ten minutes
    const double ex = b.get("controls/emer-exit-lt"); const bool lit = emerLt_ > 0 && (ex > 0.5 || (ex > -0.5 && b.get("sys/elec/ac") < 0.5)); if (lit && b.get("sys/elec/ac") < 0.5) emerLt_ -= dt; else if (!lit) emerLt_ = std::min(600.0, emerLt_ + dt * 0.1); b.set("sys/emer-lt", lit);
    // cockpit door: electric strikes; UNLOCK opens it for a moment, LOCK refuses the keypad outside; without power it is free
    const double d = b.get("controls/cockpit-door"); b.set("sys/doors/cockpit-open", d > 0.5 || !dc); b.set("sys/doors/cockpit-locked", d < -0.5 && dc); b.set("sys/doors/cockpit-fault", !dc);
    // windscreen washers: water on the glass while the button is held, wiped off quickly, dry after a while without the wipers
    if (b.has("b/x/washer-l")) { const bool on = dc && (b.get("b/x/washer-l") > 0.5 || b.get("b/x/washer-r") > 0.5), wipe = b.get("controls/wiper-l") > 0.5 || b.get("controls/wiper-r") > 0.5; const double w = b.get("ice/washer"); if (on || w > 0) b.set("ice/washer", std::clamp(w + (on ? 2.5 : wipe ? -0.45 : -0.09) * dt, 0.0, 1.0)); }
    for (int k = 0; k < 2; k++) { const char* sd = k ? "r" : "l"; const std::string p = std::string("controls/ovhd/rain-rplnt-") + sd, q = std::string("ice/repellent-") + sd; if (hit(b, p) && dc) b.set(q, std::min(1.0, b.get(q) + 0.6)); const double w = b.get(q); if (w > 0) b.set(q, std::max(0.0, w - dt / (b.get("env/rain") > 0.05 ? 90 : 600))); }
}

// ---------------------------------------------------------------- recorders, beacon, chronometers
void Panels::recorders(Sim& s, double dt) {
    auto& b = s.bus; const bool gnd = b.get("gear/left/wow") > 0.5, eng = enginesOn(b) > 0, park = b.get("controls/parking-brake") > 0.5, ac = b.get("sys/elec/ac") > 0.5; if (eng && b.get("controls/ovhd/rcdr") > 0.5) b.set("controls/ovhd/rcdr", 0); const bool rec = ac && (eng || !gnd || b.get("controls/ovhd/rcdr") > 0.5); b.set("sys/rcdr/on", rec);
    const bool test = b.get("controls/ovhd/cvr-test") > 0.5; b.set("sys/rcdr/tone", test && rec && (!gnd || park)); if (hit(b, "controls/ovhd/cvr-test") && !(rec && (!gnd || park))) s.say(rec ? "CVR TEST needs the parking brake" : "The recorders have no power: RCDR GND CTL first", 4);
    if (b.get("controls/ovhd/cvr-erase") > 0.5) { eraseT_ += dt; if (eraseT_ > 2 && eraseT_ - dt <= 2) { if (gnd && park && rec) { b.set("sys/rcdr/erased-seq", b.get("sys/rcdr/erased-seq") + 1); s.say("Voice recorder erased", 3); event(s, "CVR ERASED"); } else s.say("The voice recorder can be erased on the ground only, with the parking brake set", 4); } } else { if (hit(b, "controls/ovhd/cvr-erase") && eraseT_ < 2) s.say("Hold CVR ERASE for two seconds", 3); eraseT_ = 0; }
    if (hit(b, "controls/ovhd/dfdr")) { if (rec) { events_++; b.set("sys/rcdr/events", events_); event(s, fmt("DFDR EVENT %d  FL%03.0f  %.0f KT", events_, std::max(0.0, b.get("pos/alt-press-ft") / 100), b.get("vel/ias-kt"))); s.say("Event marked on the flight recorder", 3); } else s.say("The recorders have no power: RCDR GND CTL first", 4); }
    if (hit(b, "controls/ovhd/acms") && ac) { std::string o = "ACMS"; for (int e = 1; e <= engineCount(b); e++) o += fmt("  E%d %.1f/%.0f", e, ::eng(b, e, "n1"), ::eng(b, e, "egt-c")); event(s, o + fmt("  %.2fG", b.get("acc/nz"))); b.set("cabin/printer-seq", b.get("cabin/printer-seq") + 1); s.say("ACMS report stored (OIS, avionics side)", 3); }
    if (b.get("sim/accident") > 0.5 || b.get("sim/crash") > 0.5) alarmElt_ = true; b.set("sys/elt", b.get("controls/ovhd/elt") > 0.5 || alarmElt_);
    for (int k = 0; k < 2; k++) { const std::string p = k ? "controls/chrono-r" : "controls/chrono-l", q = k ? "nd/chrono-r" : "nd/chrono-l"; if (hit(b, p)) { chState_[k] = (chState_[k] + 1) % 3; if (chState_[k] == 1) chrono_[k] = 0; } if (chState_[k] == 1) chrono_[k] += dt; b.set(q, chrono_[k]); b.set(q + "-st", chState_[k]); }
    for (int k = 0; k < 2; k++) { const std::string S = k ? "-r" : "-l"; if (hit(b, "controls/ois-view" + S)) { const std::string q = k ? "controls/ois-r-page" : "controls/ois-l-page"; b.set(q, ((int)std::lround(b.get(q)) + 1) % 8); }     // flight bag computer: switched off, starting, running
        const int sw = b.has("controls/ois-laptop" + S) ? (int)std::lround(b.get("controls/ois-laptop" + S)) : 1; if (sw != 1) lap_[k] = 0; else lap_[k] = std::min(1.0, lap_[k] + dt / 12); b.set("ois/laptop" + S, lap_[k]); }
    for (int k = 0; k < 2; k++) { const char* p = k ? "controls/display-cycle-r" : "controls/display-cycle-l"; if (hit(b, p)) { const std::string q = k ? "cds/cycle-r" : "cds/cycle-l"; b.set(q, b.get(q) < 0.5); } }
    if (hit(b, "controls/tcas-test")) b.set("controls/tcas-test", 0);
}
void Panels::step(Sim& s, double dt) { t_ += dt; if (s.bus.get("sim/time-s") < 1) t_ = 0; checklists(s, dt); radios(s, dt); datalink(s, dt); cabin(s, dt); recorders(s, dt); }
