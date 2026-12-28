# Sound sources and licences

Every file in this folder and in `aircraft/common/sounds` was made for this project. No recording of a real aircraft or of a real warning system is included; recordings were only measured (see below).

| Files | Origin |
|---|---|
| `*.wav` here (fans, packs, gear, touchdown, relays, crash) and all of `aircraft/common/sounds` | synthesised by `tools/audio/build_sounds.py` |
| `crc`, `single_chime`, `cavalry_charge`, `triple_click`, `c_chord*`, `cricket`, `stall_loop`, `buzzer` | tones synthesised by `tools/audio/build_sounds.py` with the notes, rhythm and harmonics measured in recordings (table below). `stall_loop` also contains `voice/stall.wav`, `stall_loop_male` the other voice |
| `voice/*.wav`, `voice_male/*.wav` | speech synthesis with the open model Kokoro-82M (Apache 2.0, voices "af_heart" and "am_michael"), then filtered and compressed by `tools/audio/build_voices.py`. Checked with speech recognition. The settings choose between them ("Cockpit voice"). Not a copy of the voice of a real aircraft |
| `chime_*` | synthesised by `tools/audio/build_sounds.py . cabin`, notes and decay measured (table below) |
| `ground_horn`, `evac_horn`, `atc_ring`, `elt`, `printer`, `door_*`, `wiper_end`, `repellent` | synthesised by `tools/audio/build_sounds.py . cabin` from general descriptions; approximations, not copies |
| co-pilot, ground crew, controllers, weather broadcast | macOS speech, made while the game runs (`src/audio/Speech.mm`), then filtered like a radio or intercom. Nothing is stored |
| engines, airflow, rain, rolling and system hum | generated while the simulator runs, from `sounds.json` |

## What was measured (24 December 2026; the videos were played muted, nothing was stored)

| Tone | Result | Source |
|---|---|---|
| autopilot disconnect | 1660 and 830 Hz in turns, high-low-high-low-high, 40 ms each, harmonics of a square wave, one burst every 0.40 s | real A350 cockpit: youtube.com/watch?v=K5V-vMlL-Cs at 9:24 (one burst, 1665 / 825 Hz, silenced by the second press); real A321: oiiptQue98U (1665 Hz); labelled collections: QcKaVPNcAzk (A350), Neu1tGzMBCM (all types) |
| three bursts for one press | seen in collection mJB_WkTVPwA and in FlightGear's A320 file; accident report f-zu110722 (BEA) gives 1.5 s at most | |
| continuous repetitive chime, single chime | 1000 Hz with odd harmonics, four strokes a second, 5 dB decay per stroke | QcKaVPNcAzk ("overspeed"), mJB_WkTVPwA |
| triple click | three ticks of 1627 Hz, about 12 ms, 0.255 s apart | mJB_WkTVPwA |
| altitude alert | chord 512, 640, 768 Hz, 1.25 s | mJB_WkTVPwA |
| cricket (stall) | 1664 / 952 Hz in turns, 60 ms each, 1 s | mJB_WkTVPwA, K4egEB8IiSI |
| buzzer | 300 Hz square wave | mJB_WkTVPwA, QcKaVPNcAzk |
| cabin chimes | sign: 496 Hz, decays in 0.2 s (real A350 cabin, F7YHS87Ok-E); call: 588 then 496 Hz (QcKaVPNcAzk) | |

The collections do not say where their sounds come from; only the A350 and A321 cockpit films and the A350 cabin film show the real aircraft. The same tones are used for all types.

The FlightGear A350 package under `refs/fg-a350` (GPL) and warning tones of FlightGear's A320 and A330 (GPL) were looked at and measured; none of their sounds is used.

Until 25 December 2026 the voices were made with macOS system voices; those files are not part of the published game.

Rebuild (nothing is played): `build/tts/v/bin/python tools/audio/build_voices.py aircraft/a350-900/sounds/voice` (and `--voice am_michael … voice_male`; the head of the script says how to get the model), then `.venv/bin/python tools/audio/build_sounds.py .`

The tone at the end of fast forward (`aircraft/common/sounds/time_back.wav`) is our own (`tools/audio/time_back.py`): two alternating notes that slow down and fall. No aircraft has it; it is only related in character to a disconnect tone.
