#pragma once
// Sound system. The engine is fully data driven: aircraft/<id>/sounds/sounds.json describes shafts, synthesis layers, loops, sources, events, warnings and voices.
// Threading: create/update/set* on the main (sim) thread; synthesis runs in the AVAudioSourceNode callback, fed through a lock-free triple buffer + event ring.
#include <functional>
#include <memory>
#include <string>
#include "../core/PropertyBus.h"

struct AudioListener {
    bool interior = true;
    double camPos[3] = {2.9, -0.53, 0.95};   // aircraft frame, metres (X aft, Y right, Z up)
    double camVel[3] = {0, 0, 0};            // velocity of the camera relative to the aircraft, m/s, aircraft frame (chase view: 0; tower/fly-by: minus the aircraft velocity)
    double camRight[3] = {0, 1, 0};          // unit vectors of the camera in the aircraft frame
    double camFwd[3] = {-1, 0, 0};
    double headingRel = 0;                   // camera heading relative to the aircraft nose, degrees (informative; panning uses camRight/camFwd)
};

class AudioEngine {
public:
    // Reads <aircraftDir>/sounds/sounds.json (falls back to <commonDir>/sounds/sounds.json). Never fails hard: with nothing to load or no output device it stays silent.
    // The output device is opened by the first update() call, not here. Environment: MICROJET_NO_AUDIO=1 never opens the device.
    static std::unique_ptr<AudioEngine> create(const std::string& aircraftDir, const std::string& commonDir, PropertyBus&);
    virtual ~AudioEngine() = default;
    virtual void update(const AudioListener&, double dt) = 0;                       // once per frame
    virtual void pause(bool) = 0;                                                   // app in the background; false also restarts an engine the system stopped
    virtual void setVolume(double) = 0;                                             // 0..1 (perceptual taper)
    virtual void setMuted(bool) = 0;
    virtual void setPaused(bool) = 0;                                               // fades out and freezes the synthesis
    // Renders to a 48 kHz stereo 16-bit WAV without touching the audio hardware. step(t) is called every 1/60 s and must set the bus and call update().
    virtual bool renderOffline(const std::string& wavPath, double seconds, std::function<void(double t)> step) = 0;
    // Real-time safe pull of 48 kHz audio by an external host (tests, video capture) instead of the output device; use only with MICROJET_NO_AUDIO=1.
    virtual void pull(float* left, float* right, int frames) = 0;
    // A video is being made: the output device stops and pull() may be used; false: sound comes from the device again.
    virtual void film(bool) = 0;
    // Diagnostics
    struct Stats { double cpuLoad = 0; /* render time / audio time, average */ double cpuPeak = 0; double limiterDb = 0; int shots = 0; uint64_t underruns = 0; bool deviceRunning = false; int warnings = 0; /* mistakes found in sounds.json and missing files, all engines of this process */ };
    virtual Stats stats() const = 0;
};
