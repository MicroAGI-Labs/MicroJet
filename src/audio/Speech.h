#pragma once
// Spoken radio, interphone and crew messages: Apple's system voices rendered silently into memory (nothing is played here), then given the sound of the channel.
#include <functional>
#include <string>
#include <vector>
namespace speech {
enum Kind { Vhf = 0, Interphone = 1, Cockpit = 2 };
// "Zurich GND: MJT350, taxi to runway 28 via B1" -> "MicroJet three five zero, taxi to runway two eight via bravo one"
std::string phraseology(const std::string& text);
// Calls done(48 kHz mono samples, peak 1) on an unspecified thread; empty when no voice is available. The same station always gets the same voice.
void render(const std::string& text, Kind kind, std::function<void(std::vector<float>)> done);
}
