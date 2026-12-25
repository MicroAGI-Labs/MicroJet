#pragma once
// Real-time part of the sound system. Built once on the main thread, afterwards touched only by render(); parameters arrive as whole frames through a
// triple buffer, one-shots through a single-producer/single-consumer ring. No allocation, lock or Objective-C message on the render path.
#include <atomic>
#include "Dsp.h"
namespace snd {
constexpr int kMaxSlots = 1024, kMaxSrc = 8, kMaxCh = 3, kMaxShots = 40, kEvents = 256;

struct SrcParam {                      // per exterior source, already evaluated for the current camera
    float tau = 0.01f, rate = 0;       // propagation delay (s) and its derivative
    float tau2 = 0.02f, rate2 = 0;     // same for the ground reflection
    float g[kMaxCh] = {0, 0, 0};       // direct gain per channel (distance, directivity, convective amplification)
    float lpc[kMaxCh] = {2e4f, 2e4f, 2e4f};  // directivity low-pass per channel
    float refl = 0, lp = 2e4f, reflLp = 3000.f, pan = 0, scint = 0;
    uint32_t cut = 0;                  // changes when the delay jumps (camera switch) -> cross-fade to a new read head
};
struct Frame { float slot[kMaxSlots]; SrcParam src[kMaxSrc]; bool paused = false; float volume = 1; };
struct Event { int sample = -1; float gL = 0, gR = 0, gOut = 0; int chan = -1; float inc = 1; int delay = 0; int group = 0; float lp = 0; bool warn = false; };

struct Shaft { int sHz = -1; float jit = 0, jitHz = 1; SlowNoise n; double ph = 0; float hz = 0; double start = 0; float rel[CB]; };
struct Filter { SvfCoef c; SvfState st[2]; Flt type = Flt::LP; int sF = -1, sG = -1; float q = 0.7f; };
struct Layer {
    enum Type { Loop, Noise, Tone, Rotor, Grain } type = Noise;
    int sIn = -1, sOut = -1, sExt = -1, chan = -1;             // gain slots: flight deck/cabin, positioned exterior source, non-positioned exterior ambience; source channel
    bool stereo = false; float width = 1; int sPan = -1; float panGain[2] = {0.7071f, 0.7071f};
    std::vector<Filter> flt;
    float modDb = 0, modHz = 0.5f; int sMod = -1; SlowNoise mod[2]; float modG[2] = {1, 1};
    int amShaft = -1, sAm = -1; float amOrder = 1;
    const Sample* smp = nullptr; double pos = 0; int sPitch = -1;                   // Loop
    float color[2] = {0, 0}; bool pink = false; float pk[2][3] = {};                // Noise
    int shaft = -1, sF = -1; double order = 1, ph = 0; float hayBw = 0, hay = 0; SlowNoise hi, hq; float hI = 0, hQ = 0; std::vector<std::pair<float, float>> harm;  // Tone
    std::vector<float> table[4]; int tn = 0; float grpG[4] = {1, 1, 1, 1}; SlowNoise grp[4]; float grpDb = 2, grpHz = 0.8f;             // Rotor
    std::vector<const Sample*> grains; int sRate = -1; bool poisson = false; float jitter = 0.1f, spreadDb = 3, pitchRand = 0.05f, gp = 0, gnext = 1;  // Grain
    struct G { const Sample* s = nullptr; double pos = 0; float inc = 1, g = 0, pan = 0; } gv[10]; float panSpread = 0;
};
struct Gate { const Sample* s = nullptr; int sOn = -1; float gain = 1; bool on = false; double pos = 0; float fade = 0; int gapN = 0; };
struct Head {
    bool on = false; double tau = 0, tau2 = 0; float rate = 0, rate2 = 0, fade = 0; int dir = 0; SrcParam p; float g[kMaxCh] = {}, refl = 0, pan = 0;
    SvfState lp1, lp2, rl, cl[kMaxCh], shL, shR; float lpf = 1e4f, hist[2 * CB] = {};
};
struct Source {
    int nch = 1; uint32_t N = 0, mask = 0; std::vector<float> ring; Head h[2]; int cur = 0; uint32_t cut = 0; bool first = true; SlowNoise sc[2]; float scG = 1;
    int sInG[kMaxCh] = {-1, -1, -1}, sInLp[kMaxCh] = {-1, -1, -1}; float inHp[kMaxCh] = {40, 40, 40}; int sInPan = -1; SvfState ilp[kMaxCh], ihp[kMaxCh]; int chBase = 0;
};
struct Shot { const Sample* s = nullptr; double pos = 0; float inc = 1, gL = 0, gR = 0, gOut = 0; int chan = -1, delay = 0, group = 0; float fade = 1, dfade = 0; bool warn = false; SvfCoef c; SvfState st[2]; bool filt = false; };

class Synth {
public:
    Synth();
    // ---- configuration (before rendering starts)
    std::vector<std::unique_ptr<Sample>> samples; std::vector<Shaft> shafts; std::vector<Layer> layers; std::vector<Source> sources; std::vector<Gate> gates; int nch = 0, nslots = 0;
    float slotTau[kMaxSlots]; int sInterior = -1, sExterior = -1, sWarn = -1, sDuckAmt = -1; float ceiling = 0.84f, extThr = 1.f, extSlope = 0.f, extMakeup = 1.f, extTop = 1.f;   // extTop: above this output rms the ratio rises to 5:1; exterior programme compressor: threshold (rms), 1 - 1/ratio, make-up
    void finalize();
    // ---- main thread
    Frame& back() { return fr_[backIdx_]; }
    void publish();
    bool push(const Event&);
    // ---- render thread
    void render(float* L, float* R, int n);
    std::atomic<float> meterLimiter{1.f}; std::atomic<int> meterShots{0}; std::atomic<bool> frozen{false};
private:
    void block(float* L, float* R);
    void fetch(); void doLayer(Layer&, float (*ch)[CB], float* iL, float* iR, float* eL, float* eR); void doSource(Source&, int idx, float (*ch)[CB], float* iL, float* iR, float* eL, float* eR);
    bool headRender(Source&, Head&, float* eL, float* eR);
    float c(int s) const { return s < 0 ? 1.f : cur_[s]; } float p(int s) const { return s < 0 ? 1.f : prv_[s]; }
    Frame fr_[3]; int backIdx_ = 0, frontIdx_ = 1; std::atomic<int> mid_{2};                       // bit 2 = fresh
    Event ev_[kEvents]; std::atomic<uint32_t> ew_{0}, er_{0};
    float s1_[kMaxSlots], cur_[kMaxSlots], prv_[kMaxSlots], k_[kMaxSlots]; bool primed_ = false;
    Shot shot_[kMaxShots]; Rng rng_{77}; int64_t wpos_ = 0; float since_ = 0;
    float fifoL_[CB], fifoR_[CB]; int fifoN_ = 0, fifoPos_ = 0;
    float ch_[kMaxSrc * kMaxCh][CB];
    float extEnv_ = 0, extG_ = 1; float duck_ = 1, vol_ = 0, lim_ = 1, need_ = 1, dl_[2][CB]; SvfCoef hp_; SvfState hps_[2];
};
}  // namespace snd
