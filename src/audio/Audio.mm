#include "Audio.h"
#import <AVFoundation/AVFoundation.h>
#import <mach/mach_time.h>
#include <fstream>
#include <set>
#include "Node.h"
#include "Synth.h"
#include "Speech.h"
#include <mutex>
namespace snd {
static std::string slurp(const std::string& p) { std::ifstream f(p, std::ios::binary); return f ? std::string((std::istreambuf_iterator<char>(f)), {}) : std::string(); }
static bool soundLog() { static const bool on = getenv("SKY_SOUNDLOG") != nullptr; return on; }      // tests: names every warning tone and callout that is played
static std::atomic<int> g_warnings{0};
static void warn(const std::string& s) { g_warnings++; fprintf(stderr, "[audio] %s\n", s.c_str()); }
static std::string normKey(const std::string& s) { std::string o; for (char c : s) { if (std::isalnum((unsigned char)c)) o += (char)std::toupper((unsigned char)c); else if (c == ' ' && !o.empty() && o.back() != ' ') o += ' '; } while (!o.empty() && o.back() == ' ') o.pop_back(); return o; }
struct V { double x, y, z; };
static V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static V operator*(V a, double k) { return {a.x * k, a.y * k, a.z * k}; }
static double dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static double len(V a) { return std::sqrt(dot(a, a)); }
static V vec(const double* p) { return {p[0], p[1], p[2]}; }
static V vec(const json& j) { return {j[0].get<double>(), j[1].get<double>(), j[2].get<double>()}; }
struct Table { std::vector<std::pair<double, double>> t; Table() = default; explicit Table(const json& j) { for (auto& e : j) t.push_back({e[0].get<double>(), e[1].get<double>()}); }
    double operator()(double x) const { if (t.empty()) return 0; if (x <= t.front().first) return t.front().second; for (size_t i = 1; i < t.size(); i++) if (x < t[i].first) return t[i - 1].second + (t[i].second - t[i - 1].second) * (x - t[i - 1].first) / (t[i].first - t[i - 1].first); return t.back().second; } };

class Impl final : public AudioEngine {
    struct SlotNode { int slot; Node n; int gate = 0; };                               // gate 1: only while the camera is inside, 2: outside
    struct NoiseNorm { size_t layer; int sIn, sOut, sExt; std::vector<std::pair<int, int>> fs; std::vector<float> last; double norm = 1; };
    struct SrcCfg { V pos; double ref = 50, roll = 1, rmin = 6, shield = 0, scint = 2, maxTau = 10; struct Ch { Table dir, lp; double conv = 1.5; }; std::vector<Ch> ch; V prevCam{0, 0, 0}, obs{0, 0, 0}; double prevTau = 0; bool init = false; uint32_t cut = 1; int sPan = -1; double side = 0; };
    struct PanCfg { int slot; V pos; };
    struct Ready { std::vector<float> x; int kind; }; struct TalkBox { std::mutex m; std::vector<Ready> q; int waiting = 0; }; std::shared_ptr<TalkBox> talk_ = std::make_shared<TalkBox>(); int talkSlot_[4] = {-1, -1, -1, -1}; double talkFree_[4] = {0, 0, 0, 0}, talkEnd_ = 0, talkT_ = 0, talkSeq_ = -1;   // spoken messages: four sample slots in turn, a slot is reused only after it has finished
    struct EvCfg { std::string name; int mode = 0; int id = -1; bool aux = false; Node trig, cond; bool hasCond = false; double at = 0.5, last = 0; bool init = false; std::vector<int> files; std::string sel; std::map<std::string, std::vector<int>> by; Node in, out; int chan = -1; double pitchRand = 0.02, delay = 0, minGap = 0.03, tLast = -1e9, lp = 0; bool hasPos = false; V pos{0, 0, 0}; bool warn = false; int group = 0, cut = 0; int turn = 0; std::string dedupe; };
    struct VoiceCfg { int seq = -1, alt = -1; std::string str; std::map<std::string, int> map, map2; float gain = 0.5f; std::map<std::string, Node> suppress; double lastSeq = 0; bool init = false; } voice_;

public:
    Impl(const std::string& ad, const std::string& cd, PropertyBus& b) : dirs_{ad + "/sounds/", cd + "/sounds/"}, bus_(b), synth_(new Synth) {
        std::string t; for (auto& d : dirs_) if ((t = slurp(d + "sounds.json")).size()) break;
        if (t.empty()) warn("no sounds.json in " + ad + " or " + cd + ", staying silent"); else try { const json j = json::parse(t, nullptr, true, true); if (j.contains("files_from")) dirs_.insert(dirs_.begin() + 1, ad + "/" + j["files_from"].get<std::string>() + "/"); build(j); } catch (const std::exception& e) { warn(std::string("sounds.json: ") + e.what()); }
        if (sInt_ < 0) { sInt_ = slot(0); sExt_ = slot(0); sWarn_ = slot(0); sDuck_ = slot(1); }
        synth_->sInterior = sInt_; synth_->sExterior = sExt_; synth_->sWarn = sWarn_; synth_->sDuckAmt = sDuck_; synth_->nslots = nslot_; synth_->finalize();
        std::memcpy(shadow_, synth_->back().slot, sizeof shadow_);
        { const char* e = getenv("MICROJET_NO_AUDIO"); noDevice_ = e && *e && std::string(e) != "0"; } if (missing_ > 4) warn(std::to_string(missing_) + " sound files missing in total"); q_ = dispatch_queue_create("microjet.audio", DISPATCH_QUEUE_SERIAL);
    }
    ~Impl() override {
        if (obs_) [[NSNotificationCenter defaultCenter] removeObserver:obs_];
        dispatch_sync(q_, ^{ this->stopDevice(); });
    }
    void update(const AudioListener& l, double dt) override;
    void pause(bool on) override { if (on) dispatch_async(q_, ^{ @try { if (this->eng_) [this->eng_ pause]; } @catch (NSException*) {} }); else restart_.store(true); }
    void setVolume(double v) override { volume_ = std::clamp(v, 0.0, 1.0); }
    void setMuted(bool m) override { muted_ = m; }
    void setPaused(bool p) override { paused_ = p; }
    bool renderOffline(const std::string&, double, std::function<void(double)>) override;
    void pull(float* L, float* R, int n) override { synth_->render(L, R, n); }
    void film(bool on) override { if (on == filming_) return; filming_ = on; if (on) dispatch_sync(q_, ^{ this->stopDevice(); }); retry_ = 0; }
    Stats stats() const override { Stats s; s.warnings = g_warnings.load(); double a = audioT_.load(), r = renderT_.load(); s.cpuLoad = a > 0 ? r / a : 0; s.cpuPeak = peak_.load(); s.limiterDb = 20 * std::log10(std::max(1e-6f, synth_->meterLimiter.load())); s.shots = synth_->meterShots.load(); s.underruns = under_.load(); s.deviceRunning = running_.load(); return s; }

private:
    // ---- building
    int slot(double init, double tau = 0.022) { if (nslot_ >= kMaxSlots) throw std::runtime_error("too many parameters"); synth_->back().slot[nslot_] = (float)init; synth_->slotTau[nslot_] = (float)tau; return nslot_++; }
    int slotFor(const json& j, int gate = 0, double tau = 0.022) { Node n(j, bus_, aux_); int s = slot(0, tau); nodes_.push_back({s, std::move(n), gate}); return s; }
    int sample(const std::string& f, bool loop) {
        std::string key = f + (loop ? "|L" : "|S"); auto it = smap_.find(key); if (it != smap_.end()) return it->second; int id = -1;
        for (auto& d : dirs_) if (auto s = load(d + f, loop)) { id = (int)synth_->samples.size(); synth_->samples.push_back(std::move(s)); break; }
        if (id < 0 && ++missing_ <= 4) warn("missing sound file " + f); return smap_[key] = id;
    }
    std::unique_ptr<Sample> load(const std::string& path, bool loop);
    static std::vector<json> expand(const json& list) {                               // "foreach":["1","2"] instantiates with $ replaced; "per":{"1":{...}} adds instance specific keys
        std::vector<json> o; for (auto& e : list) { if (!e.contains("foreach")) { o.push_back(e); continue; }
            for (auto& v : e["foreach"]) { json c = e, per; c.erase("foreach"); if (c.contains("per")) { per = c["per"].value(v.get<std::string>(), json::object()); c.erase("per"); } std::string s = c.dump(), r; for (char ch : s) { if (ch == '$') r += v.get<std::string>(); else r += ch; } c = json::parse(r); if (per.is_object()) c.update(per); o.push_back(c); } }
        return o;
    }
    int chan(const std::string& n) const { auto it = chans_.find(n); if (it == chans_.end()) throw std::runtime_error("unknown source channel " + n); return it->second; }
    void build(const json& j);
    void buildRotor(Layer& l, const json& e);
    // ---- run time
    void derive(const AudioListener&, double dt); void geometry(const AudioListener&, Frame&, double dt); void events(const AudioListener&, double dt); void voices(double dt); void talk(double dt); void fire(EvCfg&, const std::vector<int>&, const AudioListener&, const Ctx&);
    double prop(const char* n) const { return bus_.get(std::string(n)); }
    // ---- device
    AVAudioSourceNode* makeNode(AVAudioFormat* f); void startDevice(); void stopDevice();

    std::vector<std::string> dirs_; PropertyBus& bus_; PropertyBus aux_; std::unique_ptr<Synth> synth_; float shadow_[kMaxSlots] = {};
    std::vector<SlotNode> nodes_; std::vector<NoiseNorm> norms_; std::vector<SrcCfg> src_; std::vector<PanCfg> pans_; std::vector<EvCfg> evs_; std::map<std::string, int> smap_, chans_, shafts_; std::map<std::string, double> dedupe_;
    int nslot_ = 0, sInt_ = -1, sExt_ = -1, sWarn_ = -1, sDuck_ = -1; V ref_{0, 0, 0}; double warnExt_ = 0, masterGain_ = 1, extGain_ = 1;
    double t_ = 0, volume_ = 1; int missing_ = 0; double simT_ = 0, resync_ = 0; bool filming_ = false; bool muted_ = false, paused_ = false, offline_ = false, noDevice_ = false, firstUpdate_ = true; Rng rng_{99};
    static constexpr int kSoft = 1 << 24;   /* half volume: the first GLIDESLOPE call */ double voiceEnd_ = -1; std::vector<int> voiceQ_; int cautPrev_ = 0; bool cautInit_ = false; double altHold_ = 0, altPrevTgt_ = -1e9; bool altCap_ = false, altNear_ = false; std::vector<int> ecam_;
    AVAudioEngine* eng_ = nil; dispatch_queue_t q_; id obs_ = nil; std::atomic<bool> starting_{false}, running_{false}, restart_{false}; double retry_ = 0;
    std::atomic<double> audioT_{0}, renderT_{0}, peak_{0}; std::atomic<uint64_t> under_{0};
};

std::unique_ptr<Sample> Impl::load(const std::string& path, bool loop) {
    @autoreleasepool {
        NSString* p = [NSString stringWithUTF8String:path.c_str()]; if (![[NSFileManager defaultManager] fileExistsAtPath:p]) return nullptr; NSError* e = nil;
        AVAudioFile* f = [[AVAudioFile alloc] initForReading:[NSURL fileURLWithPath:p] commonFormat:AVAudioPCMFormatFloat32 interleaved:NO error:&e]; if (!f || f.length < 2) { warn("cannot read " + path); return nullptr; }
        AVAudioPCMBuffer* b = [[AVAudioPCMBuffer alloc] initWithPCMFormat:f.processingFormat frameCapacity:(AVAudioFrameCount)f.length]; if (![f readIntoBuffer:b error:&e]) { warn("cannot decode " + path); return nullptr; }
        auto s = std::make_unique<Sample>(); s->ch = std::min(2, (int)b.format.channelCount); double q = b.format.sampleRate / SR; int m = (int)b.frameLength; s->n = (int)std::floor(m / q); s->d.resize((size_t)s->n * (size_t)s->ch); s->name = path;
        for (int c = 0; c < s->ch; c++) { const float* x = b.floatChannelData[c]; float* y = s->d.data() + (size_t)c * (size_t)s->n; if (q == 1) std::memcpy(y, x, (size_t)s->n * 4); else for (int i = 0; i < s->n; i++) { double u = i * q; int k = (int)u; auto at = [&](int z) { return loop ? x[(z % m + m) % m] : (z < 0 || z >= m ? 0.f : x[z]); }; y[i] = hermite(at(k - 1), at(k), at(k + 1), at(k + 2), (float)(u - k)); } }
        double r = 0; float pk = 1e-6f; for (float v : s->d) { r += v * v; pk = std::max(pk, std::fabs(v)); } s->rms = (float)std::sqrt(r / (double)s->d.size()); s->peak = pk; float g = loop ? 1 / std::max(s->rms, 1e-6f) : 1 / pk; for (float& v : s->d) v *= g;
        return s;
    }
}
void Impl::buildRotor(Layer& l, const json& e) {
    // One shaft revolution as wavetables: per-order amplitudes with random blade-to-blade scatter, orders dealt to 4 groups which fluctuate independently.
    const int N = 4096, blades = e["blades"], maxOrd = e.value("orders", 176); Rng r(e.value("seed", 1u)); double tot = 0; Table shape(e["shape"]); double sc = e.value("scatter_db", 5.0); json bl = e.value("blade_db", json::array()); std::vector<double> amp((size_t)maxOrd + 1, 0), ph((size_t)maxOrd + 1, 0);
    for (int m = 1; m <= maxOrd; m++) { double g = shape(m) + sc * r.gauss() * 0.9; if (m % blades == 0) { size_t k = (size_t)(m / blades - 1); g = k < bl.size() ? bl[k].get<double>() : -120; } amp[(size_t)m] = g < -90 ? 0 : std::pow(10, g / 20); ph[(size_t)m] = r.uni() * 2 * M_PI; tot += 0.5 * amp[(size_t)m] * amp[(size_t)m]; }
    l.tn = N; double k = 1 / std::sqrt(std::max(tot, 1e-20)); for (auto& t : l.table) t.assign((size_t)N + 4, 0.f);
    for (int m = 1; m <= maxOrd; m++) if (amp[(size_t)m] > 0) { auto& t = l.table[r.u() & 3]; for (int i = 0; i < N + 4; i++) t[(size_t)i] += (float)(k * amp[(size_t)m] * std::sin(2 * M_PI * m * (i - 1) / N + ph[(size_t)m])); }
    l.grpDb = e.value("group_db", 2.0f); l.grpHz = e.value("group_hz", 0.8f);
}
void Impl::build(const json& j) {
    synth_->ceiling = dbToLin(j.value("ceiling_db", -1.5f)); masterGain_ = dbToLin(j.value("master_gain_db", 0.f)); extGain_ = dbToLin(j.value("exterior_gain_db", 0.f)); if (j.contains("exterior_compressor")) { auto& x = j["exterior_compressor"]; synth_->extThr = dbToLin(x[0]); synth_->extSlope = 1 - 1 / std::max(1.f, x[1].get<float>()); synth_->extMakeup = dbToLin(x[2]); if (x.size() > 3) synth_->extTop = dbToLin(x[3]); } warnExt_ = dbToLin(j.value("warnings_exterior_db", -100.f)); if (j.contains("ref_point")) ref_ = vec(j["ref_point"]);
    sInt_ = slot(0, 0.02); sExt_ = slot(0, 0.02); sWarn_ = slot(0, 0.02); sDuck_ = slot(dbToLin(j.value("duck_db", -3.f)));
    std::map<std::string, Flt> ft = {{"lp", Flt::LP}, {"hp", Flt::HP}, {"bp", Flt::BP}, {"pk", Flt::PK}, {"ls", Flt::LS}, {"hs", Flt::HS}, {"lp1", Flt::LP1}, {"hp1", Flt::HP1}};
    for (auto& e : expand(j.value("shafts", json::array()))) { Shaft s; s.sHz = slotFor(e["hz"], 0, 0.03); s.jit = e.value("jitter", 0.0005f); s.jitHz = e.value("jitter_hz", 1.0f); shafts_[e["name"]] = (int)synth_->shafts.size(); synth_->shafts.push_back(std::move(s)); }
    for (auto& e : expand(j.value("sources", json::array()))) {
        if (synth_->sources.size() >= (size_t)kMaxSrc) throw std::runtime_error("too many sources"); Source s; SrcCfg c; c.pos = vec(e["pos"]); c.ref = e.value("ref", 50.0); c.roll = e.value("rolloff", 1.0); c.rmin = e.value("rmin", 6.0); c.shield = e.value("shield_db", 0.0); c.scint = e.value("scint_db", 2.0); s.chBase = synth_->nch; s.nch = 0; std::string nm = e["name"];
        double md = e.value("max_dist", 5000.0); uint32_t n = 4096; while (n < md / 330 * SR) n *= 2; s.N = n; s.mask = n - 1; c.maxTau = (double)(n - 8 * CB) / SR; s.sInPan = c.sPan = slot(0);
        for (auto& h : e["channels"]) { if (s.nch >= kMaxCh) throw std::runtime_error("too many channels"); SrcCfg::Ch q; q.dir = Table(h.value("dir_db", json::array())); q.lp = Table(h.value("dir_lp", json::array())); q.conv = h.value("convective", 1.5); chans_[nm + "." + h["name"].get<std::string>()] = s.chBase + s.nch;
            if (h.contains("in_gain")) { s.sInG[s.nch] = slotFor(h["in_gain"], 1); s.sInLp[s.nch] = slotFor(h.value("in_lp", json(800))); s.inHp[s.nch] = h.value("in_hp", 30.f); } c.ch.push_back(q); s.nch++; }
        s.ring.assign((size_t)n * (size_t)s.nch, 0.f); synth_->nch += s.nch; synth_->sources.push_back(std::move(s)); src_.push_back(c);
    }
    for (auto& e : expand(j.value("layers", json::array()))) try {
        if (e.value("off", false)) continue;
        Layer l; std::string ty = e["type"]; NoiseNorm nn; l.stereo = e.value("stereo", false);
        if (e.contains("in")) l.sIn = slotFor(e["in"], 1); if (e.contains("ext")) l.sExt = slotFor(e["ext"], 2); if (e.contains("out")) { l.sOut = slotFor(e["out"]); l.chan = chan(e["to"]); }
        for (auto& f : e.value("filters", json::array())) { Filter x; x.type = ft.at(f[0]); x.sF = slotFor(f[1], 0, 0.03); x.q = f.size() > 2 ? f[2].get<float>() : 0.7f; if (f.size() > 3) x.sG = slotFor(f[3]); nn.fs.push_back({x.sF, x.sG}); l.flt.push_back(x); }
        if (e.contains("mod")) { if (e["mod"][0].is_number()) l.modDb = e["mod"][0]; else l.sMod = slotFor(e["mod"][0]); l.modHz = e["mod"][1]; }
        if (e.contains("am")) { l.amShaft = shafts_.at(e["am"][0]); l.amOrder = e["am"][1]; l.sAm = slotFor(e["am"][2]); }
        if (e.contains("pos")) { l.sPan = slot(0); pans_.push_back({l.sPan, vec(e["pos"])}); }
        if (ty == "noise" || ty == "pink") { l.type = Layer::Noise; l.pink = ty == "pink"; nn.layer = synth_->layers.size(); nn.sIn = l.sIn; nn.sOut = l.sOut; nn.sExt = l.sExt; nn.last.assign(nn.fs.size() * 2, -1.f); norms_.push_back(nn); }
        else if (ty == "loop") { l.type = Layer::Loop; int s = sample(e["file"], true); if (s < 0) continue; l.smp = synth_->samples[(size_t)s].get(); l.stereo = l.smp->ch == 2; if (e.contains("pitch")) l.sPitch = slotFor(e["pitch"], 0, 0.04); }
        else if (ty == "tone") { l.type = Layer::Tone; l.stereo = false; if (e.contains("shaft")) { l.shaft = shafts_.at(e["shaft"]); l.order = e.value("order", 1.0); } else l.sF = slotFor(e["hz"], 0, 0.03); if (e.contains("hay")) { l.hay = e["hay"][0]; l.hayBw = e["hay"][1]; } if (e.contains("harmonics")) { double p = 0; for (auto& h : e["harmonics"]) { float a = dbToLin(h[1]); l.harm.push_back({h[0].get<float>(), a}); p += a * a; } for (auto& h : l.harm) h.second /= (float)std::sqrt(p); } }
        else if (ty == "rotor") { l.type = Layer::Rotor; l.stereo = false; l.shaft = shafts_.at(e["shaft"]); buildRotor(l, e); }
        else if (ty == "grain") { l.type = Layer::Grain; l.stereo = true; for (auto& f : e["files"]) { int s = sample(f, false); if (s >= 0) l.grains.push_back(synth_->samples[(size_t)s].get()); } if (l.grains.empty()) continue; l.sRate = slotFor(e["rate"]); l.poisson = e.value("poisson", false); l.jitter = e.value("jitter", 0.1f); l.spreadDb = e.value("spread_db", 3.f); l.pitchRand = e.value("pitch_rand", 0.05f); l.panSpread = e.value("pan_spread", 0.f); }
        else throw std::runtime_error("unknown layer type " + ty);
        synth_->layers.push_back(std::move(l));
    } catch (const std::exception& x) { warn("layer " + e.value("name", "?") + ": " + x.what()); }
    auto files = [&](const json& a) { std::vector<int> o; for (auto& f : a) { int s = sample(f, false); if (s >= 0) o.push_back(s); } return o; };
    json events = j.value("events", json::array()); events.push_back(json{{"name", "end of fast forward"}, {"on", {{"counter", "sim/time-back-seq"}}}, {"files", {"time_back.wav"}}, {"in", {{"db", -5}}}, {"warn", true}, {"pitch_rand", 0}, {"min_gap", 0.5}});   // in every aircraft
    for (auto& e : expand(events)) try {
        EvCfg v; v.name = e.value("name", "?"); auto& on = e["on"];
        if (on.contains("counter")) { std::string n = on["counter"]; v.mode = 0; v.trig = Node(json(n), bus_, aux_); } else if (on.contains("change")) { v.mode = 3; v.trig = Node(on["change"], bus_, aux_); } else if (on.contains("rise")) { v.mode = 1; v.trig = Node(on["rise"], bus_, aux_); v.at = on.value("at", 0.5); } else if (on.contains("fall")) { v.mode = 2; v.trig = Node(on["fall"], bus_, aux_); v.at = on.value("at", 0.5); } else throw std::runtime_error("no trigger");
        if (e.contains("if")) { v.cond = Node(e["if"], bus_, aux_); v.hasCond = true; } v.files = files(e.value("files", json::array())); if (e.contains("select")) { v.sel = e["select"]; for (auto& [k, a] : e["by"].items()) v.by[k] = files(a); }
        v.in = e.contains("in") ? Node(e["in"], bus_, aux_) : Node(0.0); if (e.contains("out")) { v.out = Node(e["out"], bus_, aux_); v.chan = chan(e["to"]); } v.pitchRand = e.value("pitch_rand", 0.02); v.delay = e.value("delay", 0.0); v.minGap = e.value("min_gap", 0.03); v.lp = e.value("lp", 0.0); v.warn = e.value("warn", false); v.group = e.value("group", 0); v.cut = e.value("cut", 0); v.dedupe = e.value("dedupe", ""); if (e.contains("pos")) { v.hasPos = true; v.pos = vec(e["pos"]); }
        evs_.push_back(std::move(v));
    } catch (const std::exception& x) { warn("event " + e.value("name", "?") + ": " + x.what()); }
    for (auto& e : expand(j.value("gates", json::array()))) try { int s = sample(e["file"], false); if (s < 0) continue; Gate g; g.s = synth_->samples[(size_t)s].get(); g.gain = dbToLin(e.value("db", -12.f)); g.gapN = (int)(e.value("gap", 0.0) * SR); g.sOn = slotFor(e["on"]); synth_->gates.push_back(g); } catch (const std::exception& x) { warn("gate " + e.value("name", "?") + ": " + x.what()); }
    if (j.contains("voices")) { auto& v = j["voices"]; voice_.seq = bus_.id(v["counter"]); voice_.str = v["string"]; voice_.gain = dbToLin(v.value("db", -6.f)); std::string d = v.value("dir", "voice"), d2 = v.value("alt_dir", ""); if (!d2.empty()) voice_.alt = bus_.id(v.value("alt", "ui/voice-male")); for (auto& [k, f] : v["map"].items()) { int s = sample(d + "/" + f.get<std::string>(), false); if (s >= 0) voice_.map[normKey(k)] = s; if (voice_.alt >= 0) if (const int s2 = sample(d2 + "/" + f.get<std::string>(), false); s2 >= 0) voice_.map2[normKey(k)] = s2; } for (auto& k : v.value("silent", json::array())) voice_.map[normKey(k)] = -1; if (v.contains("suppress")) for (auto& [k, n] : v["suppress"].items()) voice_.suppress[normKey(k)] = Node(n, bus_, aux_); }
    aux_.id("@interior"); for (int& k : talkSlot_) { k = (int)synth_->samples.size(); auto q = std::make_unique<Sample>(); q->name = "speech"; q->d.assign(8, 0.f); q->n = 8; q->peak = 1; synth_->samples.push_back(std::move(q)); }
}
// ---------------------------------------------------------------- derived variables
void Impl::derive(const AudioListener& l, double dt) {
    auto S = [&](const char* n, double v) { aux_.set(std::string(n), v); };
    double ias = prop("vel/ias-kt"), q = prop("air/qbar-pa"); if (q <= 0 && ias > 0) q = 0.5 * 1.225 * std::pow(ias * 0.514444, 2); S("@q", q / 1000); S("@interior", l.interior); S("@cam-x", l.camPos[0]); S("@cam-y", l.camPos[1]); S("@cam-z", l.camPos[2]); S("@cabin", std::clamp((l.camPos[0] - 5.5) / 5, 0.0, 1.0));
    double p = prop("att/pitch-deg") * M_PI / 180, r = prop("att/roll-deg") * M_PI / 180; auto up = [&](V a) { return -a.x * std::sin(p) + std::cos(p) * (a.z * std::cos(r) - a.y * std::sin(r)); }; S("@cam-agl", std::max(0.2, prop("pos/agl-m") + up(vec(l.camPos)) - up(ref_)));
    double sp = 0; for (int k = 1; k <= 7; k++) { char b[32]; snprintf(b, 32, "surf/spoiler-l%d", k); double a = prop(b); b[13] = 'r'; sp += std::max(0.0, a) + std::max(0.0, prop(b)); } S("@spoiler", std::clamp(sp / 14 / 45, 0.0, 1.0));
    double wow = std::max({prop("gear/left/wow"), prop("gear/right/wow"), prop("gear/nose/wow")}) > 0.5; S("@ground", wow); double gs = prop("vel/gs-kt") * 0.514444; S("@gs", gs); S("@roll", wow ? gs : 0);
    double duct = std::max({prop("sys/bleed/eng1-psi"), prop("sys/bleed/eng2-psi"), prop("sys/bleed/apu-psi")}); if (duct <= 0 && (prop("eng/1/running") > 0.5 || prop("eng/2/running") > 0.5 || prop("eng/3/running") > 0.5 || prop("eng/4/running") > 0.5)) duct = 40;
    bool start = prop("eng/1/starting") > 0.5 || prop("eng/2/starting") > 0.5 || prop("eng/3/starting") > 0.5 || prop("eng/4/starting") > 0.5; S("@packs", bus_.has("sys/packs-running") ? (prop("sys/packs-running") > 0 ? std::clamp(prop("sys/cond/flow-pct") / 100, 0.35, 1.35) : 0.0) : (double)(duct > 14 && !start && prop("controls/packs-off") < 0.5)); S("@power", prop("sys/elec/ac-power") > 0.5 || prop("sys/elec/ac") > 0.5 || prop("eng/1/running") > 0.5 || prop("eng/2/running") > 0.5);
    double ab = prop("gear/autobrake-active") > 0.5 ? 0.7 : 0, br = std::max({prop("controls/brake-left"), prop("controls/brake-right"), prop("controls/parking-brake"), ab}); S("@brake", wow ? br * std::min(1.0, gs / 2) : 0);
    { double lat = prop("pos/lat-deg") * M_PI / 180, lon = prop("pos/lon-deg"), h = (prop("sim/time-utc-s") / 86400 - 0.5) * 2 * M_PI + lon * M_PI / 180, doy = prop("sim/day-of-year"), dec = doy > 0 ? -0.409 * std::cos(2 * M_PI * (doy + 10) / 365) : 0; S("@sun", std::sin(lat) * std::sin(dec) + std::cos(lat) * std::cos(dec) * std::cos(h)); }
    // single chime for new cautions: rising edge of master caution or one more amber ECAM line
    if (ecam_.empty()) for (int i = 0; i < 20; i++) ecam_.push_back(i); int am = prop("warn/master-caut") > 0.5 ? 100 : 0; for (int i = 0; i < 20; i++) am += bus_.str("ecam/line/" + std::to_string(i)).rfind("AMBER|", 0) == 0; if (!cautInit_) { cautPrev_ = am; cautInit_ = true; } if (am > cautPrev_ && am >= 100) S("@caution-seq", aux_.get(std::string("@caution-seq")) + 1); cautPrev_ = am;
    // altitude alert: 1.5 s C-chord 750 ft before the FCU altitude when flown manually, continuous when leaving it by more than 250 ft; inhibited with gear down
    double alt = prop("pos/alt-ind-ft"), tgt = prop("ap/target-alt-ft"), d = std::fabs(alt - tgt); bool ap = prop("ap/ap1") > 0.5 || prop("ap/ap2") > 0.5, inh = wow || prop("gear/left/pos") > 0.99 || tgt < 100 || firstUpdate_;
    if (std::fabs(tgt - altPrevTgt_) > 1) { altCap_ = false; altNear_ = d < 750; altPrevTgt_ = tgt; altHold_ = 0; } if (d < 200) { altCap_ = true; altHold_ = 0; }
    if (inh) { altNear_ = d < 750; altHold_ = 0; if (d > 250) altCap_ = false; } else { if (d < 750 && !altNear_ && !altCap_ && !ap) S("@alt-alert-seq", aux_.get(std::string("@alt-alert-seq")) + 1); if (d < 750) altNear_ = true; else if (d > 900) altNear_ = false; if (altCap_ && d > 250) altHold_ = 1; if (d > 750) { altHold_ = 0; altCap_ = false; } }
    S("@alt-alert", altHold_ > 0 || prop("warn/alt-alert") > 0.5); (void)dt;
}
// ---------------------------------------------------------------- propagation geometry
void Impl::geometry(const AudioListener& l, Frame& f, double dt) {
    double sat = prop("air/sat-c"), c = 331.3 * std::sqrt(std::max(150.0, 273.15 + sat) / 273.15), p = prop("att/pitch-deg") * M_PI / 180, r = prop("att/roll-deg") * M_PI / 180, agl = prop("pos/agl-m"); V cam = vec(l.camPos), vel = vec(l.camVel), right = vec(l.camRight), fwd = vec(l.camFwd);
    V u{-std::sin(p), -std::cos(p) * std::sin(r), std::cos(p) * std::cos(r)}; double h0 = agl - dot(ref_, u); bool grass = prop("gear/ground-type") == 1;
    for (size_t i = 0; i < src_.size(); i++) {
        SrcCfg& s = src_[i]; SrcParam& q = f.src[i]; V R = cam - s.pos, v = vel;
        if (s.init && dt > 1e-4) { V n = (cam - s.prevCam) * (1 / dt); if (len(n) > 320) n = V{0, 0, 0}; s.obs = s.obs + (n - s.obs) * (1 - std::exp(-dt / 0.12)); if (len(vel) < 0.5) v = s.obs * std::clamp((len(s.obs) - 4) / 10, 0.0, 1.0); }  // camera velocity not supplied: use the smoothed observed one
        double vv = len(v); if (vv > 0.93 * c) { v = v * (0.93 * c / vv); vv = 0.93 * c; } s.prevCam = cam;
        auto tauOf = [&](V x) { double a = c * c - dot(v, v), b = dot(x, v); return (-b + std::sqrt(b * b + a * dot(x, x))) / a; };
        auto tau2Of = [&](V x, double t) { V e = x - v * t; double hs = std::max(0.4, h0 + dot(s.pos, u)), hl = std::max(0.3, hs + dot(e, u)), d = c * t; return std::sqrt(d * d + 4 * hs * hl) / c; };
        double tau = tauOf(R), t2 = tau2Of(R, tau), h = 0.01, tb = tauOf(R + v * h), t2b = tau2Of(R + v * h, tb), rate = (tb - tau) / h, rate2 = (t2b - t2) / h; if (tau > s.maxTau) { tau = s.maxTau; rate = 0; } if (t2 > s.maxTau) { t2 = s.maxTau; rate2 = 0; }
        if (!s.init || std::fabs(tau - (s.prevTau + rate * dt)) > 0.012 + 0.6 * std::fabs(rate * dt) + 0.05 * dt) s.cut++; s.prevTau = tau; s.init = true; q.cut = s.cut; q.tau = (float)tau; q.rate = (float)rate; q.tau2 = (float)t2; q.rate2 = (float)rate2;
        V e = R - v * tau; double d = std::max(len(e), 0.5), th = std::acos(std::clamp(-e.x / d, -1.0, 1.0)) * 180 / M_PI, g = std::pow(s.ref / std::max(d, s.rmin), s.roll), D = 1; if (vv > 1) { double cs = dot(v * -1, e) / (vv * d); D = 1 / std::max(0.25, 1 - vv / c * cs); }
        if (s.shield > 0 && s.pos.y != 0) { double lat = -cam.y * (s.pos.y > 0 ? 1 : -1), el = std::fabs(cam.z - s.pos.z) / d; g *= dbToLin((float)(-s.shield * std::clamp((lat - 3) / 8, 0.0, 1.0) * std::clamp(1.2 - 2 * el, 0.0, 1.0))); }
        g *= extGain_; for (size_t k = 0; k < s.ch.size(); k++) { auto& ch = s.ch[k]; q.g[k] = (float)(g * (ch.dir.t.empty() ? 1 : std::pow(10, ch.dir(th) / 20)) * std::pow(D, ch.conv)); q.lpc[k] = ch.lp.t.empty() ? 2e4f : (float)ch.lp(th); }
        double dr = c * (t2 - tau); q.refl = (float)((grass ? 0.45 : 0.8) * d / (c * t2) * std::exp(-d / 1500) * std::clamp((60 - dr) / 30, 0.0, 1.0)); q.reflLp = grass ? 1200 : 3500;
        q.lp = (float)std::clamp(1350 * std::pow(3 / (4.5 * d / 1000), 0.667), 180.0, 2e4); V dir = e * (-1 / d); double pr = dot(dir, right); (void)fwd; q.pan = (float)(0.85 * pr * std::clamp(d / 8, 0.0, 1.0)); q.scint = (float)(s.scint * std::clamp(d / 300, 0.2, 1.0));
        V w = s.pos - cam; f.slot[s.sPan] = (float)(0.35 * dot(w, right) / std::max(1.0, len(w)));
    }
}
// ---------------------------------------------------------------- one-shots
void Impl::fire(EvCfg& e, const std::vector<int>& fs, const AudioListener& l, const Ctx& c) {
    if (e.cut) { Event v; v.group = e.cut; synth_->push(v); if (soundLog()) fprintf(stderr, "[sound] %.1f s  %s\n", prop("sim/time-s"), e.name.c_str()); return; }      // no sound of its own: ends the sounds of that group
    if (fs.empty() || t_ - e.tLast < e.minGap) return; if (e.hasCond && e.cond.eval(c) < 0.5) return; if (!e.dedupe.empty()) { auto it = dedupe_.find(e.dedupe); if (it != dedupe_.end() && t_ - it->second < 0.15) return; dedupe_[e.dedupe] = t_; } e.tLast = t_;
    Event v; v.sample = fs[(size_t)(e.turn++) % fs.size()]; double gi = l.interior || e.warn ? e.in.eval(c) : 0, go = e.out.eval(c), pan = 0; if (e.hasPos) { V w = e.pos - vec(l.camPos); pan = 0.6 * dot(w, vec(l.camRight)) / std::max(0.4, len(w)); }
    v.gL = (float)(gi * std::sqrt(0.5 * (1 - pan)) * 1.414); v.gR = (float)(gi * std::sqrt(0.5 * (1 + pan)) * 1.414); v.gOut = (float)go; v.chan = e.chan; v.inc = (float)(1 + e.pitchRand * rng_.w()); v.delay = (int)(e.delay * SR); v.group = e.group; v.lp = (float)e.lp; v.warn = e.warn;
    if (v.gL + v.gR + v.gOut > 1e-5f) synth_->push(v);
    if (soundLog() && v.warn) fprintf(stderr, "[sound] %.1f s  %s\n", prop("sim/time-s"), e.name.c_str());
}
void Impl::events(const AudioListener& l, double dt) {
    Ctx c{bus_, aux_, dt};
    for (auto& e : evs_) {
        double v = e.trig.eval(c); if (!e.init) { e.last = v; e.init = true; continue; } bool f = false; switch (e.mode) { case 0: f = v > e.last + 0.5; break; case 1: f = v > e.at && e.last <= e.at; break; case 2: f = v < e.at && e.last >= e.at; break; case 3: f = std::fabs(v - e.last) > 1e-3; break; } e.last = v; if (!f || resync_ > 0) continue;
        if (e.sel.empty()) fire(e, e.files, l, c); else { auto it = e.by.find(bus_.str(e.sel)); if (it == e.by.end()) it = e.by.find("*"); if (it != e.by.end()) fire(e, it->second, l, c); }
    }
}
void Impl::voices(double dt) {
    if (voice_.seq < 0) return; Ctx c{bus_, aux_, dt}; double s = bus_.get(voice_.seq); if (!voice_.init) { voice_.init = true; voice_.lastSeq = s; }
    if (s > voice_.lastSeq) { std::string k = normKey(bus_.str(voice_.str)); auto it = voice_.map.find(k); auto sp = voice_.suppress.find(k); bool sup = sp != voice_.suppress.end() && sp->second.eval(c) > 0.5; if (it == voice_.map.end()) { static std::set<std::string> seen; if (seen.insert(k).second) warn("no voice for callout '" + k + "'"); } else if (!sup && it->second >= 0) { int smp = it->second; if (voice_.alt >= 0 && bus_.get(voice_.alt) > 0.5) if (auto j = voice_.map2.find(k); j != voice_.map2.end()) smp = j->second; if (voiceQ_.size() > 1) voiceQ_.erase(voiceQ_.begin()); voiceQ_.push_back(bus_.get(std::string("callout/soft")) > 0.5 ? smp | kSoft : smp); if (soundLog()) fprintf(stderr, "[sound] %.1f s  voice (%s): %s%s\n", prop("sim/time-s"), voice_.alt >= 0 && bus_.get(voice_.alt) > 0.5 ? "man" : "woman", k.c_str(), aux_.get(std::string("@interior")) > 0.5 ? "" : "  [outside view]"); } }
    voice_.lastSeq = s; if (resync_ > 0) voiceQ_.clear(); if (voiceQ_.empty()) return; double left = voiceEnd_ - t_; if (left > 0 && left < 0.4) return;            // let a word that is nearly finished end, otherwise the newer call takes over
    Event e; e.sample = voiceQ_.front() & ~kSoft; e.gL = e.gR = voice_.gain * (voiceQ_.front() & kSoft ? 0.5f : 1.0f); voiceQ_.erase(voiceQ_.begin()); e.group = 1; e.warn = true; voiceEnd_ = t_ + (double)synth_->samples[(size_t)e.sample]->n / SR - 0.03; synth_->push(e);
}
// controllers, crew and co-pilot: "radio/speech" (text), "radio/speech-kind" (0 radio, 1 interphone, 2 in the cockpit), "radio/speech-seq"
void Impl::talk(double dt) {
    talkT_ += dt;                                                                    // own clock: stands still while the sound is paused
    const double seq = bus_.get(std::string("radio/speech-seq")); if (talkSeq_ < 0) talkSeq_ = seq;
    if (seq > talkSeq_ && resync_ <= 0 && prop("sim/time-scale") < 2.5 /* fast forward: the words would come minutes late */ && (!noDevice_ || offline_)) { const std::string t = bus_.str("radio/speech"); const int kind = std::clamp((int)prop("radio/speech-kind"), 0, 2); auto box = talk_; { std::lock_guard<std::mutex> k(box->m); box->waiting++; }
        speech::render(t, (speech::Kind)kind, [box, kind](std::vector<float> x) { std::lock_guard<std::mutex> k(box->m); box->waiting--; if (!x.empty()) box->q.push_back({std::move(x), kind}); }); }
    talkSeq_ = seq;
    if (offline_) for (int i = 0; i < 400; i++) { { std::lock_guard<std::mutex> k(talk_->m); if (!talk_->waiting) break; } [[NSRunLoop currentRunLoop] runUntilDate:[NSDate dateWithTimeIntervalSinceNow:0.02]]; }      // tests: do not depend on the speed of the synthesiser
    Ready r; { std::lock_guard<std::mutex> k(talk_->m); if (talk_->q.empty() || talkT_ < talkEnd_) return; if (talk_->q.size() > 3) talk_->q.erase(talk_->q.begin(), talk_->q.end() - 3); r = std::move(talk_->q.front()); talk_->q.erase(talk_->q.begin()); }
    int k = -1; for (int i = 0; i < 4; i++) if (talkSlot_[i] >= 0 && talkT_ > talkFree_[i]) { k = i; break; } if (k < 0) return; const double g = r.kind == 0 ? prop("radio/vol-vhf") * std::max(prop("controls/loudspeaker-l"), prop("controls/loudspeaker-r")) : r.kind == 1 ? prop("radio/vol-int") : 1.0;
    Sample& s = *synth_->samples[(size_t)talkSlot_[k]]; s.d = std::move(r.x); s.n = (int)s.d.size(); s.ch = 1; s.peak = 1; talkEnd_ = talkT_ + (double)s.n / SR + 0.25; talkFree_[k] = talkEnd_ + 1.5;
    Event e; e.sample = talkSlot_[k]; e.gL = e.gR = (float)(dbToLin(r.kind == 2 ? -11.f : r.kind == 1 ? -12.f : -14.f) * std::min(1.6, g)); e.warn = false; if (bus_.get(std::string("sim/speech-off")) < 0.5 && e.gL > 1e-4f && aux_.get(std::string("@interior")) > 0.5) synth_->push(e);
}
// ---------------------------------------------------------------- frame
void Impl::update(const AudioListener& l, double dt) {
    dt = std::clamp(dt, 0.0, 0.25); t_ += dt; bool stop = paused_ || prop("sim/paused") > 0.5; Frame& f = synth_->back(); f.paused = stop; f.volume = (float)(filming_ ? masterGain_ : muted_ ? 0 : masterGain_ * volume_ * volume_);/*a film is as loud as it should be, however quiet the game is*/
    if (!stop) {
        { double st = prop("sim/time-s"); if (st < simT_ - 0.5 || st > simT_ + 1.5 * std::max(1.0, prop("sim/time-scale"))) resync_ = 0.4; else resync_ = std::max(0.0, resync_ - dt); simT_ = st; }   // flight restarted: follow the jumps of the bus without playing them as events
        derive(l, dt); Ctx c{bus_, aux_, dt}; for (auto& n : nodes_) { double v = n.n.eval(c); if ((n.gate == 1 && !l.interior) || (n.gate == 2 && l.interior)) v = 0; f.slot[n.slot] = (float)v; }
        for (auto& p : pans_) { V w = p.pos - vec(l.camPos); f.slot[p.slot] = (float)(0.7 * dot(w, vec(l.camRight)) / std::max(0.5, len(w))); }
        for (auto& n : norms_) {                                                       // noise layers: keep the rms equal to the requested gain whatever the filters do
            bool ch = false; for (size_t i = 0; i < n.fs.size(); i++) { float a = f.slot[n.fs[i].first], b = n.fs[i].second < 0 ? 1 : f.slot[n.fs[i].second]; if (std::fabs(a - n.last[2 * i]) > 0.01f * std::fabs(a) || std::fabs(b - n.last[2 * i + 1]) > 0.02f * std::fabs(b)) { ch = true; n.last[2 * i] = a; n.last[2 * i + 1] = b; } }
            if (ch) { auto& L = synth_->layers[n.layer]; std::vector<SvfCoef> co(n.fs.size()); for (size_t i = 0; i < co.size(); i++) co[i].set(L.flt[i].type, n.last[2 * i], L.flt[i].q, n.last[2 * i + 1]); double pw = 0, f0 = 15, k = std::pow(23000 / f0, 1.0 / 72); for (int i = 0; i < 72; i++) { double a = f0 * std::pow(k, i + 0.5), w = a * (k - 1) / std::sqrt(k), g = L.pink ? w / a / std::log(24000 / 10.0) : w / 24000; for (auto& x : co) g *= x.mag2(a); pw += g; } n.norm = 1 / std::sqrt(std::max(pw, 1e-9)); }
            if (n.sIn >= 0) f.slot[n.sIn] *= (float)n.norm;
            if (n.sOut >= 0) f.slot[n.sOut] *= (float)n.norm; if (n.sExt >= 0) f.slot[n.sExt] *= (float)n.norm;
        }
        f.slot[sInt_] = l.interior ? 1 : 0; f.slot[sExt_] = l.interior ? 0 : 1; f.slot[sWarn_] = l.interior ? 1 : (float)warnExt_; f.slot[sDuck_] = shadow_[sDuck_];
        geometry(l, f, dt); events(l, dt); voices(dt); talk(dt); firstUpdate_ = false;
    }
    synth_->publish(); if (!offline_ && !noDevice_ && !filming_) startDevice();
}
// ---------------------------------------------------------------- output device
AVAudioSourceNode* Impl::makeNode(AVAudioFormat* fmt) {
    Synth* s = synth_.get(); std::atomic<double>*at = &audioT_, *rt = &renderT_, *pk = &peak_; std::atomic<uint64_t>* un = &under_; mach_timebase_info_data_t tb; mach_timebase_info(&tb); const double k = (double)tb.numer / tb.denom * 1e-9;
    return [[AVAudioSourceNode alloc] initWithFormat:fmt renderBlock:^OSStatus(BOOL*, const AudioTimeStamp*, AVAudioFrameCount n, AudioBufferList* o) {
        uint64_t t0 = mach_absolute_time(); s->render((float*)o->mBuffers[0].mData, (float*)o->mBuffers[o->mNumberBuffers > 1 ? 1 : 0].mData, (int)n); double dt = (double)(mach_absolute_time() - t0) * k, a = n / (double)SR;
        at->store(at->load(std::memory_order_relaxed) + a, std::memory_order_relaxed); rt->store(rt->load(std::memory_order_relaxed) + dt, std::memory_order_relaxed); if (n >= 256 && dt / a > pk->load(std::memory_order_relaxed)) pk->store(dt / a, std::memory_order_relaxed); if (dt > a) un->fetch_add(1, std::memory_order_relaxed); return noErr;
    }];
}
void Impl::startDevice() {
    if (restart_.exchange(false)) { retry_ = 0; if (running_) { running_ = false; dispatch_async(q_, ^{ this->stopDevice(); }); } }
    if (running_ || starting_ || t_ < retry_) return; starting_ = true; retry_ = t_ + 5;       // without an output device: try again every 5 s
    dispatch_async(q_, ^{
        @autoreleasepool { @try {
            this->stopDevice(); AVAudioEngine* e = [[AVAudioEngine alloc] init]; AVAudioFormat* hw = [e.outputNode outputFormatForBus:0]; NSError* err = nil;
            if (hw.sampleRate > 0 && hw.channelCount > 0) {
                AVAudioFormat* f = [[AVAudioFormat alloc] initStandardFormatWithSampleRate:SR channels:2]; AVAudioSourceNode* n = this->makeNode(f); [e attachNode:n]; [e connect:n to:e.mainMixerNode format:f]; [e prepare];
                if ([e startAndReturnError:&err]) { this->eng_ = e; std::atomic<bool>* r = &this->restart_; this->obs_ = [[NSNotificationCenter defaultCenter] addObserverForName:AVAudioEngineConfigurationChangeNotification object:e queue:nil usingBlock:^(NSNotification*) { r->store(true); }]; this->running_ = true; }
                else warn(std::string("output device: ") + (err ? err.localizedDescription.UTF8String : "?"));
            }
        } @catch (NSException* x) { warn(std::string("output device: ") + x.reason.UTF8String); } }
        this->starting_ = false;
    });
}
void Impl::stopDevice() { if (obs_) { [[NSNotificationCenter defaultCenter] removeObserver:obs_]; obs_ = nil; } if (eng_) { @try { [eng_ stop]; } @catch (NSException*) {} eng_ = nil; } running_ = false; }

bool Impl::renderOffline(const std::string& path, double seconds, std::function<void(double)> step) {
    dispatch_sync(q_, ^{ this->stopDevice(); }); offline_ = true; bool ok = true; const int fr = 800; std::vector<int16_t> pcm; pcm.reserve((size_t)(seconds * SR) * 2 + 4096); audioT_ = renderT_ = peak_ = 0;
    @autoreleasepool {
        AVAudioFormat* f = [[AVAudioFormat alloc] initStandardFormatWithSampleRate:SR channels:2]; AVAudioEngine* e = [[AVAudioEngine alloc] init]; NSError* err = nil; bool eng = [e enableManualRenderingMode:AVAudioEngineManualRenderingModeOffline format:f maximumFrameCount:fr error:&err];
        if (eng) { AVAudioSourceNode* n = makeNode(f); [e attachNode:n]; [e connect:n to:e.mainMixerNode format:f]; eng = [e startAndReturnError:&err]; } if (!eng) warn("manual rendering unavailable, rendering directly");
        AVAudioPCMBuffer* b = [[AVAudioPCMBuffer alloc] initWithPCMFormat:f frameCapacity:fr]; Rng d(5); long frames = (long)std::llround(seconds * 60);
        for (long i = 0; i < frames && ok; i++) {
            if (step) step((double)i / 60.0);
            if (eng) { AVAudioEngineManualRenderingStatus st = [e renderOffline:fr toBuffer:b error:&err]; if (st != AVAudioEngineManualRenderingStatusSuccess || b.frameLength != (AVAudioFrameCount)fr) { warn("manual rendering failed"); ok = false; break; } } else { b.frameLength = fr; synth_->render(b.floatChannelData[0], b.floatChannelData[1], fr); }
            for (int k = 0; k < fr; k++) for (int c = 0; c < 2; c++) { float v = b.floatChannelData[c][k] * 32767.f + 0.5f * (d.w() + d.w()); pcm.push_back((int16_t)std::clamp(std::lround(v), -32768l, 32767l)); }
        }
        if (eng) [e stop];
    }
    offline_ = false; std::ofstream o(path, std::ios::binary); if (!o) { warn("cannot write " + path); return false; }
    auto u32 = [&](uint32_t v) { o.write((char*)&v, 4); }; auto u16 = [&](uint16_t v) { o.write((char*)&v, 2); }; uint32_t n = (uint32_t)(pcm.size() * 2); o << "RIFF"; u32(36 + n); o << "WAVEfmt "; u32(16); u16(1); u16(2); u32((uint32_t)SR); u32((uint32_t)SR * 4); u16(4); u16(16); o << "data"; u32(n); o.write((char*)pcm.data(), n); return ok && (bool)o;
}
}  // namespace snd

std::unique_ptr<AudioEngine> AudioEngine::create(const std::string& a, const std::string& c, PropertyBus& b) { return std::make_unique<snd::Impl>(a, c, b); }
