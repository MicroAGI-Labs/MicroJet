#include "Synth.h"
#pragma clang fp contract(fast) reassociate(on)
namespace snd {
Synth::Synth() {
    std::memset(s1_, 0, sizeof s1_); std::memset(cur_, 0, sizeof cur_); std::memset(prv_, 0, sizeof prv_); std::memset(dl_, 0, sizeof dl_);
    for (auto& f : fr_) std::memset(f.slot, 0, sizeof f.slot);
    for (float& t : slotTau) t = 0.022f; hp_.set(Flt::HP, 24, 0.7f);
}
void Synth::finalize() {
    for (int i = 0; i < kMaxSlots; i++) k_[i] = 1 - std::exp(-(float)CB / SR / std::max(slotTau[i], 1e-3f));
    Rng r(4242);
    for (auto& h : shafts) h.n.init(r);
    for (auto& l : layers) {
        for (auto& m : l.mod) m.init(r); for (auto& m : l.grp) m.init(r); l.hi.init(r); l.hq.init(r); l.ph = r.uni(); if (l.smp) l.pos = r.uni() * 0.99 * l.smp->n; l.gnext = r.uni();
    }
    for (auto& q : sources) { for (auto& m : q.sc) m.init(r); }
}
// ---------------------------------------------------------------- parameter exchange
void Synth::publish() {
    int m = mid_.exchange(backIdx_ | 4, std::memory_order_acq_rel); int old = m & 3; std::memcpy(&fr_[old], &fr_[backIdx_], sizeof(Frame)); backIdx_ = old;
}
void Synth::fetch() {
    if (mid_.load(std::memory_order_relaxed) & 4) { int m = mid_.exchange(frontIdx_, std::memory_order_acq_rel); frontIdx_ = m & 3; since_ = 0; }
}
bool Synth::push(const Event& e) {
    uint32_t w = ew_.load(std::memory_order_relaxed); if (w - er_.load(std::memory_order_acquire) >= (uint32_t)kEvents) return false;
    ev_[w % kEvents] = e; ew_.store(w + 1, std::memory_order_release); return true;
}
void Synth::render(float* L, float* R, int n) {
#if defined(__aarch64__)
    uint64_t fpcr; __asm__ __volatile__("mrs %0, fpcr" : "=r"(fpcr)); __asm__ __volatile__("msr fpcr, %0" : : "r"(fpcr | (1ull << 24)));   // flush denormals
#endif
    int o = 0;
    while (o < n) {
        if (fifoPos_ >= fifoN_) { block(fifoL_, fifoR_); fifoN_ = CB; fifoPos_ = 0; }
        int m = std::min(n - o, fifoN_ - fifoPos_); std::memcpy(L + o, fifoL_ + fifoPos_, (size_t)m * 4); std::memcpy(R + o, fifoR_ + fifoPos_, (size_t)m * 4); o += m; fifoPos_ += m;
    }
#if defined(__aarch64__)
    __asm__ __volatile__("msr fpcr, %0" : : "r"(fpcr));
#endif
}
// ---------------------------------------------------------------- layers
static inline float ramp(float a, float b, int i) { return a + (b - a) * ((float)(i + 1) * (1.f / CB)); }
void Synth::doLayer(Layer& l, float (*ch)[CB], float* iL, float* iR, float* eL, float* eR) {
    float gi0 = p(l.sIn), gi1 = c(l.sIn), go0 = l.chan < 0 ? 0 : p(l.sOut), go1 = l.chan < 0 ? 0 : c(l.sOut);
    float gx0 = l.sExt < 0 ? 0 : p(l.sExt), gx1 = l.sExt < 0 ? 0 : c(l.sExt); if (l.sIn < 0) gi0 = gi1 = 0;
    if (l.type != Layer::Grain && std::max({gi0, gi1, go0, go1, gx0, gx1}) < 2e-6f) { if (l.type == Layer::Tone && l.shaft < 0) l.ph += c(l.sF) * CB / SR; return; }
    float x[2][CB]; int nc = l.stereo ? 2 : 1;
    switch (l.type) {
        case Layer::Noise:
            for (int k = 0; k < nc; k++) {
                float* y = x[k];
                if (l.pink) {                                                        // Kellet's economy pink filter, about unit rms
                    float a = l.pk[k][0], b = l.pk[k][1], d = l.pk[k][2];
                    for (int i = 0; i < CB; i++) { float w = rng_.w(); a = 0.99765f * a + w * 0.0990460f; b = 0.96300f * b + w * 0.2965164f; d = 0.57000f * d + w * 1.0526913f; y[i] = (a + b + d + w * 0.1848f) * 0.61f; }
                    l.pk[k][0] = a; l.pk[k][1] = b; l.pk[k][2] = d;
                } else for (int i = 0; i < CB; i++) y[i] = rng_.w() * 1.7320508f;
            }
            break;
        case Layer::Loop: {
            const Sample& s = *l.smp; double pos = l.pos, inc = l.sPitch < 0 ? 1.0 : (double)std::clamp(c(l.sPitch), 0.05f, 4.f); const int n = s.n;
            for (int k = 0; k < nc; k++) {
                const float* d = s.c(k); float* y = x[k]; double q = pos;
                if (inc == 1.0 && pos + CB + 3 < n && pos == std::floor(pos)) { std::memcpy(y, d + (int64_t)pos, CB * 4); continue; }
                for (int i = 0; i < CB; i++) {
                    int j = (int)q; float t = (float)(q - j); int a = j == 0 ? n - 1 : j - 1, b = j + 1 >= n ? j + 1 - n : j + 1, e = j + 2 >= n ? j + 2 - n : j + 2;
                    y[i] = hermite(d[a], d[j], d[b], d[e], t); q += inc; if (q >= n) q -= n;
                }
            }
            pos += inc * CB; while (pos >= n) pos -= n; l.pos = pos; break;
        }
        case Layer::Tone: {
            float* y = x[0]; float I0 = l.hI, Q0 = l.hQ, a = std::sqrt(1 - l.hay), h = std::sqrt(l.hay * 0.5f);
            if (l.hay > 0) { l.hI = h * l.hi.step(rng_, l.hayBw); l.hQ = h * l.hq.step(rng_, l.hayBw); } else l.hI = l.hQ = 0;
            float rel[CB]; double st, topHz;
            if (l.shaft >= 0) { const Shaft& s = shafts[(size_t)l.shaft]; st = s.start * l.order; float o = (float)l.order; for (int i = 0; i < CB; i++) rel[i] = s.rel[i] * o; topHz = s.hz * l.order; }
            else { float f0 = p(l.sF), f1 = c(l.sF); st = l.ph; for (int i = 0; i < CB; i++) rel[i] = (f0 * (float)i + (f1 - f0) * (float)(i * i) * (0.5f / CB)) / SR; l.ph += 0.5 * (f0 + f1) * CB / SR; if (l.ph > 1e6) l.ph -= 1e6; topHz = f1; }
            std::memset(y, 0, sizeof x[0]); float fade = (float)std::clamp((20000.0 - topHz) / 3000.0, 0.0, 1.0);
            if (l.harm.empty()) {
                float b = (float)(st - std::floor(st));
                for (int i = 0; i < CB; i++) { float t = (float)i * (1.f / CB), f = b + rel[i]; y[i] = 1.41421f * fade * ((a + I0 + (l.hI - I0) * t) * sin1(f) + (Q0 + (l.hQ - Q0) * t) * sin1(f + 0.25f)); }
            } else for (auto& hm : l.harm) {
                if (topHz * hm.first > 19000) continue; double q = st * hm.first; float b = (float)(q - std::floor(q)), g = hm.second * 1.41421f;
                for (int i = 0; i < CB; i++) { float t = (float)i * (1.f / CB), f = b + rel[i] * hm.first; y[i] += g * ((a + I0 + (l.hI - I0) * t) * sin1(f) + (Q0 + (l.hQ - Q0) * t) * sin1(f + 0.25f)); }
            }
            break;
        }
        case Layer::Rotor: {
            const Shaft& s = shafts[(size_t)l.shaft]; float* y = x[0]; std::memset(y, 0, sizeof x[0]); float b = (float)(s.start - std::floor(s.start)), N = (float)l.tn;
            for (int g = 0; g < 4; g++) {
                if (l.table[g].empty()) continue; float g0 = l.grpG[g]; l.grpG[g] = std::max(0.15f, 1 + l.grpDb * 0.1151f * l.grp[g].step(rng_, l.grpHz)); const float* T = l.table[g].data() + 1;
                for (int i = 0; i < CB; i++) { float f = b + s.rel[i]; f -= std::floor(f); f *= N; int j = (int)f; float t = f - (float)j; y[i] += ramp(g0, l.grpG[g], i) * hermite(T[j - 1], T[j], T[j + 1], T[j + 2], t); }
            }
            break;
        }
        case Layer::Grain: {
            std::memset(x, 0, sizeof x); nc = 2; float rate = c(l.sRate), gmax = std::max({gi0, gi1, go0, go1, gx0, gx1}); bool trig = false;
            if (l.poisson) trig = rng_.uni() < rate * CB / SR; else { l.gp += rate * CB / SR; if (l.gp >= l.gnext) { l.gp -= l.gnext; if (l.gp > 1) l.gp = 0; l.gnext = 1 + l.jitter * rng_.w(); trig = true; } }
            if (trig && gmax > 1e-5f && !l.grains.empty()) for (auto& v : l.gv) if (!v.s) {
                v.s = l.grains[rng_.u() % l.grains.size()]; v.pos = -(double)(rng_.u() % CB); v.inc = 1 + l.pitchRand * rng_.w(); v.g = std::pow(10.f, l.spreadDb * 0.05f * rng_.w()); v.pan = l.panSpread * rng_.w(); break; }
            bool any = false;
            for (auto& v : l.gv) if (v.s) {
                any = true; const Sample& s = *v.s; float gl = v.g * std::sqrt(0.5f * (1 - v.pan)) * 1.414f, gr = v.g * std::sqrt(0.5f * (1 + v.pan)) * 1.414f; const float *a = s.c(0), *b = s.c(1);
                for (int i = 0; i < CB; i++) {
                    if (v.pos >= 0) { int j = (int)v.pos; if (j + 1 >= s.n) { v.s = nullptr; break; } float t = (float)(v.pos - j); x[0][i] += gl * (a[j] + (a[j + 1] - a[j]) * t); x[1][i] += gr * (b[j] + (b[j + 1] - b[j]) * t); }
                    v.pos += v.inc;
                }
            }
            if (!any) return; break;
        }
    }
    for (auto& f : l.flt) { f.c.set(f.type, c(f.sF), f.q, f.sG < 0 ? 1.f : c(f.sG)); for (int k = 0; k < nc; k++) f.st[k].run(f.c, x[k], CB); }
    if (l.modDb > 0 || l.sMod >= 0) {                                                  // slow random level modulation (turbulence)
        float d = (l.sMod < 0 ? l.modDb : c(l.sMod)) * 0.1151f;
        for (int k = 0; k < nc; k++) { float g0 = l.modG[k], g1 = std::exp(std::clamp(d * l.mod[k].step(rng_, l.modHz), -3.f, 1.6f)); if (k == 1) g1 = 0.6f * g1 + 0.4f * l.modG[0]; l.modG[k] = g1; for (int i = 0; i < CB; i++) x[k][i] *= ramp(g0, g1, i); }
    }
    if (l.amShaft >= 0) { const Shaft& s = shafts[(size_t)l.amShaft]; double q = s.start * l.amOrder; float b = (float)(q - std::floor(q)), a = c(l.sAm); for (int k = 0; k < nc; k++) for (int i = 0; i < CB; i++) x[k][i] *= 1 + a * sin1(b + s.rel[i] * l.amOrder); }
    if (go0 > 0 || go1 > 0) { float* o = ch[l.chan]; if (nc == 2) for (int i = 0; i < CB; i++) o[i] += 0.7071f * (x[0][i] + x[1][i]) * ramp(go0, go1, i); else for (int i = 0; i < CB; i++) o[i] += x[0][i] * ramp(go0, go1, i); }
    if (gx0 > 0 || gx1 > 0) for (int i = 0; i < CB; i++) { float g = ramp(gx0, gx1, i); eL[i] += x[0][i] * g; eR[i] += x[nc - 1][i] * g; }
    if (gi0 > 0 || gi1 > 0) {
        if (nc == 2) { for (int i = 0; i < CB; i++) { float g = ramp(gi0, gi1, i); iL[i] += x[0][i] * g; iR[i] += x[1][i] * g; } }
        else { float a0 = l.panGain[0], b0 = l.panGain[1], pn = l.sPan < 0 ? 0 : std::clamp(c(l.sPan), -1.f, 1.f), a1 = std::sqrt(0.5f * (1 - pn)), b1 = std::sqrt(0.5f * (1 + pn)); l.panGain[0] = a1; l.panGain[1] = b1;
            for (int i = 0; i < CB; i++) { float g = ramp(gi0, gi1, i) * x[0][i]; iL[i] += g * ramp(a0, a1, i); iR[i] += g * ramp(b0, b1, i); } }
    }
}
// ---------------------------------------------------------------- exterior propagation
bool Synth::headRender(Source& s, Head& h, float* eL, float* eR) {
    const float dtb = (float)CB / SR; const double dMax = (double)(s.N - 4 * CB), t0 = h.tau, t2 = h.tau2;
    if (h.dir >= 0) {                                                                  // live head follows the published geometry
        const SrcParam& q = h.p; h.rate += (q.rate - h.rate) * 0.04f; h.rate2 += (q.rate2 - h.rate2) * 0.04f; float lead = std::min(since_, 0.12f);
        double e1 = q.tau + q.rate * lead - h.tau, e2 = q.tau2 + q.rate2 * lead - h.tau2; h.tau += h.rate * dtb + e1 * (dtb / 0.35); h.tau2 += h.rate2 * dtb + e2 * (dtb / 0.35);
    } else { h.tau += h.rate * dtb; h.tau2 += h.rate2 * dtb; }
    h.tau = std::max(h.tau, 1e-4); h.tau2 = std::max(h.tau2, 1.2e-4);
    double d0 = std::clamp(t0 * SR, 4.0, dMax), d1 = std::clamp(h.tau * SR, 4.0, dMax), r0 = std::clamp(t2 * SR, 4.0, dMax), r1 = std::clamp(h.tau2 * SR, 4.0, dMax);
    float m[CB], w[CB]; std::memset(m, 0, sizeof m); std::memset(w, 0, sizeof w); const int nc = s.nch; const float kg = 0.06f, refl0 = h.refl; h.refl += (h.p.refl - h.refl) * kg;
    float dirBuf[kMaxCh][CB], refBuf[kMaxCh][CB]; const float* R = s.ring.data(); const uint32_t mk = s.mask; bool doRef = refl0 > 1e-4f || h.refl > 1e-4f;
    auto read = [&](double a0, double a1, float (*out)[CB]) {
        double st = (double)wpos_ - a0, inc = 1.0 - (a1 - a0) / CB; int64_t base = (int64_t)std::floor(st); float fr = (float)(st - (double)base), fi = (float)inc;
        for (int i = 0; i < CB; i++) {
            float f = fr + fi * (float)i; int j = (int)f; float t = f - (float)j; uint32_t b = (uint32_t)(base + j);
            for (int k = 0; k < nc; k++) out[k][i] = hermite(R[((b - 1) & mk) * (uint32_t)nc + (uint32_t)k], R[(b & mk) * (uint32_t)nc + (uint32_t)k], R[((b + 1) & mk) * (uint32_t)nc + (uint32_t)k], R[((b + 2) & mk) * (uint32_t)nc + (uint32_t)k], t);
        }
    };
    read(d0, d1, dirBuf); if (doRef) read(r0, r1, refBuf);
    for (int k = 0; k < nc; k++) {
        float g0 = h.g[k]; h.g[k] += (h.p.g[k] - h.g[k]) * kg; float g1 = h.g[k]; if (g0 < 1e-7f && g1 < 1e-7f) continue;
        if (h.p.lpc[k] < 15000) { SvfCoef cc; cc.set(Flt::LP1, h.p.lpc[k], 0.7f); h.cl[k].run(cc, dirBuf[k], CB); }
        for (int i = 0; i < CB; i++) m[i] += dirBuf[k][i] * ramp(g0, g1, i);
        if (doRef) for (int i = 0; i < CB; i++) w[i] += refBuf[k][i] * ramp(g0, g1, i);
    }
    if (doRef) { SvfCoef rc; rc.set(Flt::LP1, h.p.reflLp, 0.7f); h.rl.run(rc, w, CB); for (int i = 0; i < CB; i++) m[i] += w[i] * ramp(refl0, h.refl, i); }
    h.lpf += (h.p.lp - h.lpf) * 0.05f; if (h.lpf < 19000) { SvfCoef a; a.set(Flt::LP1, h.lpf, 0.7f); h.lp1.run(a, m, CB); h.lp2.run(a, m, CB); }
    float f0 = h.fade; if (h.dir != 0) h.fade = std::clamp(h.fade + (float)h.dir * dtb / 0.05f, 0.f, 1.f); float f1 = h.fade; if (h.dir > 0 && f1 >= 1) h.dir = 0;
    // stereo: equal-power pan, up to 0.25 ms interaural delay and head shadow
    std::memmove(h.hist, h.hist + CB, CB * 4); std::memcpy(h.hist + CB, m, CB * 4); float pn0 = h.pan; h.pan += (h.p.pan - h.pan) * 0.05f; float pn1 = h.pan;
    float wl0 = std::sqrt(0.5f * (1 - pn0)), wl1 = std::sqrt(0.5f * (1 - pn1)), wr0 = std::sqrt(0.5f * (1 + pn0)), wr1 = std::sqrt(0.5f * (1 + pn1)); float yl[CB], yr[CB];
    for (int i = 0; i < CB; i++) {
        float pn = ramp(pn0, pn1, i), dl = 1 + std::max(0.f, pn) * 12, dr = 1 + std::max(0.f, -pn) * 12; float a = (float)(CB + i) - dl, b = (float)(CB + i) - dr; int ja = (int)a, jb = (int)b; float ta = a - (float)ja, tb = b - (float)jb;
        float fd = ramp(f0, f1, i); yl[i] = (h.hist[ja] + (h.hist[ja + 1] - h.hist[ja]) * ta) * fd * ramp(wl0, wl1, i); yr[i] = (h.hist[jb] + (h.hist[jb + 1] - h.hist[jb]) * tb) * fd * ramp(wr0, wr1, i);
    }
    SvfCoef sh; sh.set(Flt::LP1, 17000 - 13000 * std::max(0.f, h.pan), 0.7f); h.shL.run(sh, yl, CB); sh.set(Flt::LP1, 17000 - 13000 * std::max(0.f, -h.pan), 0.7f); h.shR.run(sh, yr, CB);
    float g0 = s.scG; for (int i = 0; i < CB; i++) { eL[i] += yl[i] * g0; eR[i] += yr[i] * g0; }
    return !(h.dir < 0 && f1 <= 0);
}
void Synth::doSource(Source& s, int idx, float (*ch)[CB], float* iL, float* iR, float* eL, float* eR) {
    const int nc = s.nch;
    for (int i = 0; i < CB; i++) { uint32_t b = ((uint32_t)(wpos_ + i) & s.mask) * (uint32_t)nc; for (int k = 0; k < nc; k++) s.ring[b + (uint32_t)k] = ch[s.chBase + k][i]; }
    if (c(sInterior) > 1e-5f || p(sInterior) > 1e-5f) {                                 // transfer through the structure into the flight deck / cabin
        float pn = s.sInPan < 0 ? 0 : std::clamp(c(s.sInPan), -1.f, 1.f), wl = std::sqrt(0.5f * (1 - pn)), wr = std::sqrt(0.5f * (1 + pn));
        for (int k = 0; k < nc; k++) {
            float g0 = s.sInG[k] < 0 ? 0 : p(s.sInG[k]), g1 = s.sInG[k] < 0 ? 0 : c(s.sInG[k]); if (g0 < 1e-6f && g1 < 1e-6f) continue;
            float t[CB]; std::memcpy(t, ch[s.chBase + k], sizeof t); SvfCoef a; a.set(Flt::LP, c(s.sInLp[k]), 0.6f); s.ilp[k].run(a, t, CB); a.set(Flt::HP1, s.inHp[k], 0.7f); s.ihp[k].run(a, t, CB);
            for (int i = 0; i < CB; i++) { float v = t[i] * ramp(g0, g1, i); iL[i] += v * wl; iR[i] += v * wr; }
        }
    }
    const SrcParam& q = fr_[frontIdx_].src[idx]; Head& h = s.h[s.cur];
    if (s.first || (q.cut != s.cut && !s.h[s.cur ^ 1].on)) {                           // one cross-fade at a time, a further jump waits for its end
        s.cut = q.cut; if (!s.first) { h.dir = -1; s.cur ^= 1; } Head& n = s.h[s.cur]; bool f = s.first; s.first = false; n = Head{}; n.on = true; n.p = q; n.tau = q.tau; n.tau2 = q.tau2; n.rate = q.rate; n.rate2 = q.rate2; n.fade = f ? 1 : 0; n.dir = f ? 0 : 1; n.refl = q.refl; n.pan = q.pan; n.lpf = q.lp; for (int k = 0; k < nc; k++) n.g[k] = q.g[k];
    }
    if (c(sExterior) < 1e-5f && p(sExterior) < 1e-5f) { Head& a = s.h[s.cur]; a.p = q; s.cut = q.cut; a.tau = q.tau; a.tau2 = q.tau2; a.rate = q.rate; a.rate2 = q.rate2; a.refl = q.refl; a.pan = q.pan; a.lpf = q.lp; a.fade = 1; a.dir = 0; for (int k = 0; k < nc; k++) a.g[k] = q.g[k]; s.h[s.cur ^ 1].on = false; return; }
    s.scG = std::exp(std::clamp(q.scint * 0.1151f * (0.8f * s.sc[0].step(rng_, 0.5f) + 0.6f * s.sc[1].step(rng_, 2.3f)), -0.9f, 0.45f)) * 0.25f + s.scG * 0.75f;
    if (q.cut == s.cut) s.h[s.cur].p = q; for (int k = 0; k < 2; k++) if (s.h[k].on && !headRender(s, s.h[k], eL, eR)) s.h[k].on = false;
}
// ---------------------------------------------------------------- one control block
void Synth::block(float* L, float* R) {
    fetch(); const Frame& f = fr_[frontIdx_]; const float volT = f.paused ? 0.f : f.volume;
    if (f.paused && vol_ < 1e-4f) { std::memset(L, 0, CB * 4); std::memset(R, 0, CB * 4); vol_ = 0; frozen.store(true, std::memory_order_relaxed); er_.store(ew_.load(std::memory_order_acquire), std::memory_order_release); return; }
    frozen.store(false, std::memory_order_relaxed);
    if (!primed_) { for (int i = 0; i < nslots; i++) s1_[i] = cur_[i] = prv_[i] = f.slot[i]; primed_ = true; }
    for (int i = 0; i < nslots; i++) { prv_[i] = cur_[i]; s1_[i] += (f.slot[i] - s1_[i]) * k_[i]; cur_[i] += (s1_[i] - cur_[i]) * k_[i]; }
    // events -> shots
    uint32_t r = er_.load(std::memory_order_relaxed), w = ew_.load(std::memory_order_acquire);
    for (; r != w; r++) {
        const Event& e = ev_[r % kEvents]; if (e.group) for (auto& s : shot_) if (s.s && s.group == e.group) s.dfade = -1.f / (0.018f * SR);
        if (e.sample < 0) continue; Shot* b = nullptr; for (auto& s : shot_) if (!s.s) { b = &s; break; } if (!b) { b = &shot_[0]; for (auto& s : shot_) if (s.pos / std::max(1, s.s->n) > b->pos / std::max(1, b->s->n)) b = &s; }
        *b = Shot{}; b->s = samples[(size_t)e.sample].get(); b->inc = e.inc; b->gL = e.gL; b->gR = e.gR; b->gOut = e.gOut; b->chan = e.chan; b->delay = e.delay; b->group = e.group; b->warn = e.warn; if (e.lp > 0 && e.lp < 18000) { b->filt = true; b->c.set(Flt::LP, e.lp, 0.6f); }
    }
    er_.store(r, std::memory_order_release);
    for (auto& s : shafts) {
        float h0 = s.hz, h1 = c(s.sHz) * (1 + s.jit * s.n.step(rng_, s.jitHz)); if (h1 < 1e-3f) h1 = 0; s.hz = h1; double end = 0.5 * (double)(h0 + h1) * CB / SR; s.start = s.ph; for (int i = 0; i < CB; i++) s.rel[i] = (h0 * (float)i + (h1 - h0) * (float)(i * i) * (0.5f / CB)) * (1.f / SR); s.ph += end;
    }
    float (*ch)[CB] = ch_; std::memset(ch, 0, sizeof(float) * CB * (size_t)std::max(nch, 1));
    float iL[CB] = {}, iR[CB] = {}, eL[CB] = {}, eR[CB] = {}, wL[CB] = {}, wR[CB] = {};
    for (auto& l : layers) doLayer(l, ch, iL, iR, eL, eR);
    bool talk = false; int ns = 0;
    for (auto& s : shot_) if (s.s) {
        ns++; if (s.group == 1) talk = true; const int n = s.s->n; const float *a = s.s->c(0), *b = s.s->c(1); float t[2][CB] = {}; bool stereo = s.s->ch == 2, done = false;
        for (int i = 0; i < CB; i++) {
            if (s.delay > 0) { s.delay--; continue; } int j = (int)s.pos; if (j + 1 >= n) { done = true; break; } float u = (float)(s.pos - j), g = s.fade; s.fade += s.dfade; if (s.fade <= 0) { done = true; break; }
            t[0][i] = (a[j] + (a[j + 1] - a[j]) * u) * g; t[1][i] = stereo ? (b[j] + (b[j + 1] - b[j]) * u) * g : t[0][i]; s.pos += s.inc;
        }
        if (s.filt) { s.st[0].run(s.c, t[0], CB); if (stereo) s.st[1].run(s.c, t[1], CB); else std::memcpy(t[1], t[0], sizeof t[0]); }
        float* oL = s.warn ? wL : iL; float* oR = s.warn ? wR : iR; for (int i = 0; i < CB; i++) { oL[i] += t[0][i] * s.gL; oR[i] += t[1][i] * s.gR; }
        if (s.chan >= 0 && s.gOut > 0) for (int i = 0; i < CB; i++) ch[s.chan][i] += 0.5f * (t[0][i] + t[1][i]) * s.gOut;
        if (done) s.s = nullptr;
    }
    for (auto& g : gates) {                                                            // continuous warnings: start from the attack, stop with a short fade
        bool on = f.slot[g.sOn] > 0.5f; if (on && !g.on) { g.pos = 0; g.fade = 1; } g.on = on; if (!on && g.fade <= 0) continue; const Sample& s = *g.s; float d = on ? 0 : -1.f / (0.03f * SR); const float *a = s.c(0), *b = s.c(1);
        for (int i = 0; i < CB; i++) { int j = (int)g.pos; if (g.fade > 0 && j < s.n) { wL[i] += a[j] * g.gain * g.fade; wR[i] += b[j] * g.gain * g.fade; } g.pos += 1; if (g.pos >= s.n + g.gapN) g.pos = 0; g.fade = std::max(0.f, g.fade + d); }
    }
    for (size_t i = 0; i < sources.size(); i++) doSource(sources[i], (int)i, ch, iL, iR, eL, eR);
    wpos_ += CB; since_ += (float)CB / SR;
    // outside, sound pressure spans > 60 dB between a distant and a close engine: a slow compressor plays the role of the ear / of a recording's level control
    float e2 = 0; for (int i = 0; i < CB; i++) e2 += eL[i] * eL[i] + eR[i] * eR[i]; e2 *= 0.5f / CB; extEnv_ += (e2 - extEnv_) * (e2 > extEnv_ ? 0.012f : 0.0022f);
    float over = extEnv_ / (extThr * extThr), x0 = extG_, x1 = (over > 1 ? std::pow(over, -0.5f * extSlope) : 1.f) * extMakeup; float top = extEnv_ * x1 * x1 / (extTop * extTop); if (top > 1) x1 *= std::pow(top, -0.4f); extG_ = x1; for (int i = 0; i < CB; i++) { float g = ramp(x0, x1, i); eL[i] *= g; eR[i] *= g; }
    // mix, duck under speech, high-pass, look-ahead limiter
    float dT = talk ? c(sDuckAmt) : 1.f, d0 = duck_; duck_ += (dT - duck_) * (dT < duck_ ? 0.05f : 0.008f); float gi0 = p(sInterior), gi1 = c(sInterior), ge0 = p(sExterior), ge1 = c(sExterior), gw0 = p(sWarn), gw1 = c(sWarn);
    float x[2][CB]; for (int i = 0; i < CB; i++) { float d = ramp(d0, duck_, i), a = ramp(gi0, gi1, i) * d, b = ramp(ge0, ge1, i), w2 = ramp(gw0, gw1, i); x[0][i] = iL[i] * a + eL[i] * b + wL[i] * w2; x[1][i] = iR[i] * a + eR[i] * b + wR[i] * w2; }
    float pk = 1e-9f; for (int k = 0; k < 2; k++) { hps_[k].run(hp_, x[k], CB); for (int i = 0; i < CB; i++) { if (!std::isfinite(x[k][i])) { x[k][i] = 0; hps_[k].reset(); } pk = std::max(pk, std::fabs(x[k][i])); } }
    float need = std::min(1.f, ceiling / pk), g0 = lim_, g1 = std::min({need, need_, g0 + (1 - g0) * 0.006f}); need_ = need; lim_ = g1; float v0 = vol_; vol_ += (volT - vol_) * 0.03f; if (std::fabs(vol_ - volT) < 1e-5f) vol_ = volT;
    for (int i = 0; i < CB; i++) { float g = ramp(g0, g1, i) * ramp(v0, vol_, i); L[i] = dl_[0][i] * g; R[i] = dl_[1][i] * g; }
    std::memcpy(dl_[0], x[0], sizeof x[0]); std::memcpy(dl_[1], x[1], sizeof x[1]);
    meterLimiter.store(lim_, std::memory_order_relaxed); meterShots.store(ns, std::memory_order_relaxed);
}
}  // namespace snd
