#include "Speech.h"
#import <AVFoundation/AVFoundation.h>
#import <objc/runtime.h>
#include <algorithm>
#include <cctype>
#include <cmath>
#include <memory>
#include <mutex>

static char kFinish;                                                                 // what to do when an utterance is complete
@interface SpeechEnd : NSObject <AVSpeechSynthesizerDelegate> @end
@implementation SpeechEnd
- (void)over:(AVSpeechUtterance*)u { if (void (^f)(void) = objc_getAssociatedObject(u, &kFinish)) f(); }
- (void)speechSynthesizer:(AVSpeechSynthesizer*)s didFinishSpeechUtterance:(AVSpeechUtterance*)u { [self over:u]; }
- (void)speechSynthesizer:(AVSpeechSynthesizer*)s didCancelSpeechUtterance:(AVSpeechUtterance*)u { [self over:u]; }
@end
namespace speech {
static const char* kDigit[10] = {"zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "niner"};
static const char* kAlpha[26] = {"alpha", "bravo", "charlie", "delta", "echo", "foxtrot", "golf", "hotel", "india", "juliett", "kilo", "lima", "mike", "november", "oscar", "papa", "quebec", "romeo", "sierra", "tango", "uniform", "victor", "whiskey", "x-ray", "yankee", "zulu"};
static std::string digits(const std::string& s) { std::string o; for (char c : s) if (isdigit((unsigned char)c)) o += std::string(o.empty() ? "" : " ") + kDigit[c - '0']; else if (c == '.') o += " decimal"; return o; }
// altitudes and distances: "three thousand two hundred"
static std::string whole(long v) { if (v <= 0 || v % 100 || v > 45000) return digits(std::to_string(v)); std::string o; if (v >= 1000) o = digits(std::to_string(v / 1000)) + " thousand"; if (v % 1000) o += (o.empty() ? "" : " ") + digits(std::to_string(v % 1000 / 100)) + " hundred"; return o; }
std::string phraseology(const std::string& in) {
    std::string t = in; if (const size_t c = t.find(": "); c != std::string::npos && c < 40) t = t.find("ATIS") < c ? t.substr(0, t.find("ATIS")) + "information. " + t.substr(c + 2) : t.substr(c + 2);
    std::vector<std::string> w; std::string cur; for (char c : t + " ") if (c == ' ' || c == '\n') { if (!cur.empty()) w.push_back(cur); cur.clear(); } else cur += c;
    std::string o;
    for (size_t i = 0; i < w.size(); i++) {
        std::string a = w[i], end; while (!a.empty() && strchr(",.:;!?", a.back())) { end = std::string(1, a.back()) + end; a.pop_back(); }
        const size_t nd = std::count_if(a.begin(), a.end(), [](unsigned char c) { return isdigit(c); }), nu = std::count_if(a.begin(), a.end(), [](unsigned char c) { return isupper(c); }); std::string r = a;
        if (a.rfind("MJT", 0) == 0 && nd == a.size() - 3) r = "MicroJet " + digits(a.substr(3));
        else if (a == "QNH") r = "Q N H"; else if (a == "ILS") r = "I L S"; else if (a == "APU") r = "A P U";
        else if (nd && nd + (a.find('.') != std::string::npos) == a.size()) { const std::string next = i + 1 < w.size() ? w[i + 1] : ""; r = next.rfind("feet", 0) == 0 || next.rfind("metres", 0) == 0 ? whole(atol(a.c_str())) : digits(a); }
        else if (nd && nd + nu == a.size() && a.size() <= 4) { r.clear(); const bool rwy = isdigit((unsigned char)a[0]); for (char c : a) r += std::string(r.empty() ? "" : " ") + (isdigit((unsigned char)c) ? kDigit[c - '0'] : rwy && c == 'L' ? "left" : rwy && c == 'R' ? "right" : rwy && c == 'C' ? "centre" : kAlpha[c - 'A']); }   // taxiways, stands and runways
        else if (nu == 1 && a.size() == 1 && a != "I" && a != "A") r = kAlpha[a[0] - 'A']; else if (a == "A" && i && (w[i - 1] == "via" || w[i - 1].back() == ',')) r = "alpha";
        else if (nu == a.size() && a.size() > 3) { for (size_t k = 1; k < r.size(); k++) r[k] = (char)tolower(r[k]); }
        o += (o.empty() ? "" : " ") + r + end;
    }
    return o;
}
static AVSpeechSynthesisVoice* voiceFor(const std::string& key, Kind kind) {
    static NSArray<AVSpeechSynthesisVoice*>* all; static dispatch_once_t once; dispatch_once(&once, ^{ NSMutableArray* a = [NSMutableArray array]; for (AVSpeechSynthesisVoice* v in [AVSpeechSynthesisVoice speechVoices]) if ([v.language hasPrefix:@"en"] && [v.identifier hasPrefix:@"com.apple.voice."]) [a addObject:v]; all = [a sortedArrayUsingComparator:^(AVSpeechSynthesisVoice* x, AVSpeechSynthesisVoice* y) { return [x.identifier compare:y.identifier]; }]; });
    if (!all.count) return [AVSpeechSynthesisVoice voiceWithLanguage:@"en-GB"];
    if (kind == Cockpit) { for (AVSpeechSynthesisVoice* v in all) if ([v.name hasPrefix:@"Karen"]) return v; for (AVSpeechSynthesisVoice* v in all) if (![v.name hasPrefix:@"Samantha"] && ![v.name hasPrefix:@"Daniel"]) return v; return all.firstObject; }   // the warning voice is Samantha or Daniel: the co-pilot must not sound like it
    size_t h = 5381; for (char c : key) h = h * 33 + (unsigned char)c; return all[h % all.count];
}
static void channel(std::vector<float>& x, Kind kind) {
    if (x.empty()) return; const double sr = 48000; auto biquad = [&](double f, double q, bool hp) { const double w = 2 * M_PI * f / sr, c = std::cos(w), al = std::sin(w) / (2 * q), a0 = 1 + al, b1 = hp ? -(1 + c) : 1 - c, b0 = std::fabs(b1) / 2, a1 = -2 * c, a2 = 1 - al; double z1 = 0, z2 = 0; for (float& s : x) { const double y = b0 / a0 * s + z1; z1 = b1 / a0 * s - a1 / a0 * y + z2; z2 = b0 / a0 * s - a2 / a0 * y; s = (float)y; } };
    if (kind == Cockpit) { biquad(110, .7, true); biquad(7500, .7, false); } else { biquad(340, .8, true); biquad(340, .7, true); biquad(kind == Vhf ? 2700 : 3300, .9, false); biquad(kind == Vhf ? 2900 : 3600, .7, false); }
    float p = 1e-6f; for (float s : x) p = std::max(p, std::fabs(s)); const float drive = kind == Cockpit ? 1.2f : kind == Vhf ? 4.0f : 2.4f; for (float& s : x) s = std::tanh(s / p * drive);
    if (kind == Vhf) {                                                               // carrier noise under the voice, a short burst when the squelch closes
        uint32_t r = 2463534242u; auto rnd = [&] { r ^= r << 13; r ^= r >> 17; r ^= r << 5; return (float)((double)r / 2147483648.0 - 1); }; const size_t lead = 2600, burst = 3400, n = x.size(); std::vector<float> y(lead + n + burst); float lp = 0, hp = 0;
        for (size_t i = 0; i < y.size(); i++) { const float w = rnd(); lp += .30f * (w - lp); hp += .04f * (lp - hp); const bool b = i >= lead + n; const float g = b ? .85f * (1 - (float)(i - lead - n) / burst * .4f) : .055f; y[i] = (lp - hp) * g + (i >= lead && !b ? x[i - lead] : 0); } for (size_t i = 0; i < 60; i++) { y[i] *= i / 60.f; y[y.size() - 1 - i] *= i / 60.f; } x.swap(y);
    }
    p = 1e-6f; for (float s : x) p = std::max(p, std::fabs(s)); for (float& s : x) s /= p;
}
void render(const std::string& text, Kind kind, std::function<void(std::vector<float>)> done) {
    @autoreleasepool {
        static AVSpeechSynthesizer* syn; static SpeechEnd* end; static dispatch_once_t once; dispatch_once(&once, ^{ syn = [[AVSpeechSynthesizer alloc] init]; end = [SpeechEnd new]; syn.delegate = end; });
        AVSpeechUtterance* u = [AVSpeechUtterance speechUtteranceWithString:@(phraseology(text).c_str())]; const size_t c = text.find(": "); u.voice = voiceFor(c == std::string::npos ? "" : text.substr(0, c), kind); u.rate = kind == Vhf ? .54f : .52f; u.preUtteranceDelay = 0; u.postUtteranceDelay = 0;
        struct State { std::vector<float> x; double sr = 22050; bool sent = false; std::mutex m; }; auto st = std::make_shared<State>(); auto cb = std::make_shared<std::function<void(std::vector<float>)>>(std::move(done));
        auto finish = [st, cb, kind] {
            std::lock_guard<std::mutex> lk(st->m); if (st->sent) return;
            st->sent = true; auto& s = st->x; while (!s.empty() && std::fabs(s.back()) < .003f) s.pop_back(); size_t a = 0; while (a < s.size() && std::fabs(s[a]) < .003f) a++; s.erase(s.begin(), s.begin() + (long)a);
            const double k = st->sr / 48000; std::vector<float> y((size_t)(s.size() / k)); for (size_t i = 0; i < y.size(); i++) { const double q = i * k; const size_t j = (size_t)q; const double f = q - j; auto at = [&](long n) { return n < 0 || n >= (long)s.size() ? 0.0 : (double)s[(size_t)n]; }; const double p0 = at((long)j - 1), p1 = at((long)j), p2 = at((long)j + 1), p3 = at((long)j + 2); y[i] = (float)(p1 + .5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0)))); }
            channel(y, kind); (*cb)(std::move(y));
        };
        objc_setAssociatedObject(u, &kFinish, ^{ finish(); }, OBJC_ASSOCIATION_COPY_NONATOMIC);
        [syn writeUtterance:u toBufferCallback:^(AVAudioBuffer* b) {
            { std::lock_guard<std::mutex> lk(st->m); if (st->sent) return; AVAudioPCMBuffer* p = [b isKindOfClass:[AVAudioPCMBuffer class]] ? (AVAudioPCMBuffer*)b : nil;
              if (p && p.frameLength) { st->sr = p.format.sampleRate; if (p.floatChannelData) st->x.insert(st->x.end(), p.floatChannelData[0], p.floatChannelData[0] + p.frameLength); else if (p.int16ChannelData) for (AVAudioFrameCount i = 0; i < p.frameLength; i++) st->x.push_back(p.int16ChannelData[0][i] / 32768.f); if (st->x.size() < (size_t)(st->sr * 45)) return; } }
            finish();                                                                    // up to macOS 26 and iPadOS 26 an empty buffer says that this was all; later systems only tell the delegate
        }];
    }
}
}  // namespace speech
