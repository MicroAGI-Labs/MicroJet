# Sound sources and licences, Boeing types

Every file in this folder was made for this project. No recording of a real aircraft, of a real warning system or of another simulator is included; recordings were only measured (see below).

| Files | Origin |
|---|---|
| `*.wav` | synthesised by `tools/audio/build_boeing.py` with the notes, rhythm and harmonics of the table below |
| `voice/airspeed_low.wav` | speech synthesis with the open model Kokoro-82M (Apache 2.0, voice "am_michael"), `tools/audio/build_voices.py`; checked with speech recognition. All other calls: `aircraft/a350-900/sounds/voice_male`. Not a copy of the voice of a real aircraft |
| engines, airflow, wheels, cabin | generated while the simulator runs, from `aircraft/<type>/sounds/sounds.json`, written by `aircraft/common/boeing/gen_sounds.py` |

## What was measured (26 December 2026; the videos were played muted, nothing was stored)

How sure: **A** real aircraft or real unit on film, or published figures, and a clear reading; **B** labelled collection of unknown origin, or a film with noise; **C** estimate.

| Tone (file) | Result | Source | |
|---|---|---|---|
| 737 take-off and cabin altitude horn (`horn_to_737`) | 201.75 Hz with all harmonics up to 6 kHz, strongest 12th, 7th, 20th; 0.22 s on, one blast every 0.52 s | real 737NG flight deck: youtube.com/watch?v=SiW1AtiH2k0 at 2.2 s. Same rhythm in a real 737-300 warning unit on the bench (vcGc3piy5hs), there 422.6 Hz | A |
| 737 gear horn, steady (`horn_gear_737`) | the note above without breaks | a real 737-200 has 223.55 Hz, steady, all harmonics (945mF7uR6TQ); no film of the 737-800's own steady horn found, so its note is taken from its take-off horn | C |
| 727 horns (`horn_to_727`, `horn_gear_727`) | 620 Hz, 4th to 6th harmonic strongest; 0.50 s on, 0.30 s off, or steady | spectra: R. D. Patterson, CAA Paper 82017 (1982), fig. 1.3 (605 to 625 Hz); rhythm and note: GMR5bNirYSQ, labelled 727-100 (627.5 Hz) | A, rhythm B |
| 737 autopilot disconnect (`wailer_737`) | rises from 75 to 165 Hz, 175 - 100 e^(-t / 0.28 s), all harmonics, strongest around 1.6 kHz; 0.62 s on, 0.14 s off | two 737-800 films agree: nURUEOpiSk0, HysesPU2hio | A |
| 747-400, 777 autopilot disconnect (`wailer_eicas`) | 140 to 333 Hz in 0.40 s, no gap, odd harmonics (3rd -13 dB, 5th -17 dB) | real 777 flight deck C0M8DwapM_I; same in collections 7-t2249R910 (777), D62j-yhtBnY (747) | A, 747 B |
| 787 autopilot disconnect (`wailer_787`) | 150 to 545 Hz in 0.40 s, 3rd harmonic -6 dB, 5th -12 dB | collection KJfP9bzSYx0 | B |
| 757, 767 siren (`siren_757`), also for the disconnected autopilot | two units together, 220.8 and 240.9 Hz, for 0.235 s, then 898 Hz for 0.205 s | BFP4CVgJFZs and i5o_XIxBqbo give the same; real 757 PQsTH-NZyJw: 233 / 236 and 991 / 1026 Hz, 0.46 s; dnds4SsZT00: 0.435 s | A for the pattern, the notes differ from aircraft to aircraft |
| 747-400, 777 siren (`siren_eicas`) | 248.7 and 953.4 Hz, 0.25 s each | collection 7-t2249R910 (777); 747-400 taken as the same | B, 747 C |
| 787 siren (`siren_787`) | 250 Hz for 0.24 s, 950 Hz for 0.26 s, strong odd harmonics | collection KJfP9bzSYx0 | B |
| 737 clacker (`clacker_737`) | 8.24 double strokes a second, 34 ms apart, 2.0 to 2.7 kHz, 20 dB down in 30 to 40 ms | 737NG warning tests uGxtJOBDZTE at 50.8 s; the 737-300 unit: 6.96 a second, 40 ms | A |
| 727 clacker (`clacker_727`) | 7.29 double strokes a second, 40 ms apart, 365 Hz and 1.9 to 2.3 kHz | l0Z1pIf7cTE, labelled 727-100 | B |
| 737, 727 stick shaker (`shaker_737`) | 16.36 turns a second, second column 16.17, two to three knocks a turn, about 10 dB deep | 737: ChAOi1FcMok, uGxtJOBDZTE at 41.2 s | A, 727 C |
| 747, 757, 767, 777, 787 stick shaker (`shaker_wide`) | 17.29 turns a second, second column 17.49, 120 to 1000 Hz, about 5 dB deep | real 777: SgYygv-LH5A | A for the 777, others C |
| 737 fire bell (`bell_737`) | 36.7 strokes a second without a break, 743 to 8794 Hz, strongest 840, 2084, 3578 Hz | 737NG uGxtJOBDZTE at 35.5 s (the 737-300 unit: 41.6 a second) | A |
| 727 fire bell (`bell_727`) | 540 to 4110 Hz, strongest 4110 Hz | partials: CAA Paper 82017, fig. 1.4; strokes a second as on the 737 | A, strokes C |
| 757, 767 fire bell (`bell_757`) | 14.89 strokes a second, 792 and 1847 Hz, 0.8 s, again every 10.1 s | real 767-300F, IVaJeA7vzHE from 74 s, five times. The collection r8vn5MavhTI repeats after 2.25 s | A, 757 C |
| 747-400 fire bell (`bell_747`) | 14.89 strokes a second, 788.5 and 2075 Hz, 1.95 s, again every 4.8 s | FG-wONOwrj4 | A |
| 777, 787 fire bell (`bell_eicas`) | 14.89 strokes a second, 796 and 2052 Hz, 2.0 s, again every 5.1 s | real 777, 9icBJqXTDlQ | A, 787 C |
| caution, 747-400, 777, 787 (`beeper_eicas`) | four beeps 0.19 s apart, each climbs from 350 to 985 Hz in 70 ms and holds | collections 7-t2249R910, KJfP9bzSYx0 | B, 747 C |
| caution, 757, 767 (`beeper_757`) | struck note of 581 Hz, with it four beeps 0.19 s apart, 1230 falling to 985 and 1047 Hz (two units) | BFP4CVgJFZs at 6.2 and 27.5 s, wa1Bk9kf7BY | A |
| 737 altitude alert (`alt_alert_737`) | chord 512.7, 638.2, 783.9 Hz, 1.0 s | real 737-300 warning unit, vcGc3piy5hs | A, for the 737-800 C |
| 727 altitude alert (`alt_alert_727`) | 552 and 665 Hz | cockpit voice recorder of a 727-200, tl6G3c-CZWo, very noisy; length not readable, 1.0 s | C |
| trim wheels (`trim_737`) | broad rattle 1.6 to 10 kHz, swells 1.94 times a second (one turn) and 6.4 times | real 737-800, yjuD2yaNzro | A, 727 C |
| call, datalink message | high-low chime 587 and 494 Hz: the A350's `chime_hilo` has the same notes | collection 7-t2249R910 | B |

The collections do not say where their sounds come from, some may come from other simulators; where a film of the real aircraft or a real unit was found, its figures were used. How loud one tone is against another was not measured: all are played as loud as the Airbus warnings. The CAA paper: www.pdn.cam.ac.uk/system/files/documents/AuditoryWarningSystems_CAA82017.pdf.

Not made: an autopilot disconnect tone for the 727. A film of a 727-200 simulator (N56G6hYkxrI) has a wail from 315 to 548 Hz every 0.73 s; the flight model has no signal for it.

## Engines

| Figure | Source |
|---|---|
| fan blades: GE90-115B 22, CF6-80C2 38 | GE90 article of Wikipedia and Aircraft Commerce, issue 84 (GE90 specifications); one Flight article (flightglobal.com/power-house/67846.article) gives 36 for the CF6-80C2, against a 1987 Flight cutaway with 38 |
| GEnx-1B 18 | flightglobal.com/power-house/67846.article, aviationpros.com/home/article/10372016 |
| CFM56-7B 24 | trade press and the CFM56 article of Wikipedia |
| RB211-535E4 22, JT8D-15 27 | no document found, estimates |
| JT8D core speed 12250 rpm, fan 8600 rpm at 100 % | FAA engine data sheet of the JT8D family |
| loudness of the JT8D's jet above 330 m/s, its crackle | estimate |

Rebuild (nothing is played): `.venv/bin/python tools/audio/build_boeing.py`, `build/tts/v/bin/python tools/audio/build_voices.py aircraft/common/boeing/sounds/voice --voice am_michael --only airspeed_low`, `.venv/bin/python aircraft/common/boeing/gen_sounds.py [type ...]`. Check: `tests/audio/verify_boeing.py` (measures the files again and, with the output of `audiotest … boeing`, which tone sounds when).
