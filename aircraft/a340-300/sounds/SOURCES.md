# Sound sources and licences

Every file in this folder and in `aircraft/common/sounds` was made for this project. Nothing was downloaded, and no recording of a real aircraft or of a real warning system is included.

| Files | Origin |
|---|---|
| `*.wav` here (fans, packs, gear, touchdown, relays, crash) and all of `aircraft/common/sounds` | synthesised by `tools/audio/build_sounds.py` |
| `crc`, `single_chime`, `cavalry_charge`, `triple_click`, `c_chord*`, `cricket`, `stall_loop`, `buzzer` | tones synthesised by `tools/audio/build_sounds.py` with notes and rhythm measured in recordings, listed in `aircraft/a350-900/sounds/SOURCES.md`. `stall_loop` also contains `voice/stall.wav`, `stall_loop_male` the other voice |
| `voice/*.wav`, `voice_male/*.wav` | macOS speech synthesis (`say`, voices "Samantha", en_US, and "Daniel", en_GB), then filtered and compressed by `tools/audio/build_voices.py`. The settings choose between them ("Cockpit voice"). Not a copy of the voice of a real Airbus: no source found says which voice the A350 has |
| `chime_*`, `ground_horn`, `evac_horn`, `atc_ring`, `elt`, `printer`, `door_*`, `wiper_end`, `repellent` | synthesised by `tools/audio/build_sounds.py . cabin` from general descriptions; approximations, not copies |
| co-pilot, ground crew, controllers, weather broadcast | macOS speech, made while the game runs (`src/audio/Speech.mm`), then filtered like a radio or intercom. Nothing is stored |
| engines, airflow, rain, rolling and system hum | generated while the simulator runs, from `sounds.json` |

The FlightGear A350 package under `refs/fg-a350` (GPL) was looked at; none of its sounds is used.

The voice files are output of Apple's system voice. Check the macOS software licence before distributing them outside this Mac; `build_voices.py --voice <name>` rebuilds them with another voice.

Rebuild (nothing is played): `.venv/bin/python tools/audio/build_voices.py aircraft/a350-900/sounds/voice` (and `--voice Daniel … voice_male`), then `.venv/bin/python tools/audio/build_sounds.py .`
