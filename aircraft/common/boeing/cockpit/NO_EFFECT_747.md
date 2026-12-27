# 747-400: controls that only keep their position
Written by `check.py` from `cockpit.json`, `INTERFACES.md` and the sources in `src/`. They move, click and show their position (they stay where they are when a new flight begins, until the reset in `src/` covers `b/...`), but nothing in the flight model, the screens or the sound reads their property. As soon as a source file reads the name, the row disappears with the next run.

## Without counterpart in the simulator (82)
| Control | Property |
|---|---|
| APU START SOURCE | `b/x/apu-start-src` |
| AUTO IGNITION | `b/x/ign` |
| AUTOSTART | `b/x/autostart-off` |
| Audio panel (left) | `controls/rmp1-int-rad` |
| Audio panel (observer) | `b/x/obs-lsk1` |
| Audio panel (observer) | `b/x/obs-lsk2` |
| Audio panel (observer) | `b/x/obs-lsk3` |
| Audio panel (observer) | `b/x/obs-tx-int` |
| Audio panel (observer) | `b/x/obs-tx-cab` |
| Audio panel (observer) | `b/x/obs-tx-pa` |
| Audio panel (observer) | `b/x/obs-tx-hf1` |
| Audio panel (observer) | `b/x/obs-tx-hf2` |
| Audio panel (observer) | `b/x/obs-tx-sat1` |
| Audio panel (observer) | `b/x/obs-tx-sat2` |
| Audio panel (observer) | `b/x/obs-voice` |
| Audio panel (observer) | `b/x/obs-nav-sel` |
| Audio panel (observer) | `b/x/obs-int-rad` |
| Audio panel (observer) CAB | `b/x/obs-vol-cab` |
| Audio panel (observer) CAB | `b/x/obs-rx-cab` |
| Audio panel (observer) FLT | `b/x/obs-vol-int` |
| Audio panel (observer) FLT | `b/x/obs-rx-int` |
| Audio panel (observer) HF L | `b/x/obs-vol-hf1` |
| Audio panel (observer) HF L | `b/x/obs-rx-hf1` |
| Audio panel (observer) HF R | `b/x/obs-vol-hf2` |
| Audio panel (observer) HF R | `b/x/obs-rx-hf2` |
| Audio panel (observer) PA | `b/x/obs-vol-pa` |
| Audio panel (observer) PA | `b/x/obs-rx-pa` |
| Audio panel (observer) SAT 1 | `b/x/obs-vol-sat1` |
| Audio panel (observer) SAT 1 | `b/x/obs-rx-sat1` |
| Audio panel (observer) SAT 2 | `b/x/obs-vol-sat2` |
| Audio panel (observer) SAT 2 | `b/x/obs-rx-sat2` |
| Audio panel (observer) SPKR | `b/x/obs-vol-ils` |
| Audio panel (observer) SPKR | `b/x/obs-rx-ils` |
| Audio panel (observer) VHF C | `b/x/obs-vol-vhf2` |
| Audio panel (observer) VHF C | `b/x/obs-rx-vhf2` |
| Audio panel (observer) VHF L | `b/x/obs-vol-vhf1` |
| Audio panel (observer) VHF L | `b/x/obs-rx-vhf1` |
| Audio panel (observer) VHF R | `b/x/obs-vol-vhf3` |
| Audio panel (observer) VHF R | `b/x/obs-rx-vhf3` |
| Audio panel (observer) VOR ADF | `b/x/obs-vol-vor1` |
| Audio panel (observer) VOR ADF | `b/x/obs-rx-vor1` |
| Audio panel (right) | `controls/rmp2-int-rad` |
| CARGO FIRE DISCH (the bottle is released by the ARM switch) | `b/x/cargo-disch` |
| CENTER TANK SCAVENGE PUMP | `b/x/scav-pump` |
| CON IGNITION | `b/x/con-ign` |
| DATA LOADER | `b/x/data-load` |
| EEC MAINT POWER 1 (ground test) | `b/x/eec-maint-1` |
| EEC MAINT POWER 2 (ground test) | `b/x/eec-maint-2` |
| EEC MAINT POWER 3 (ground test) | `b/x/eec-maint-3` |
| EEC MAINT POWER 4 (ground test) | `b/x/eec-maint-4` |
| EIU selector | `b/x/eiu-sel` |
| EQUIPMENT COOLING | `b/x/equip-cool-sel` |
| FLT DECK ACCESS LIGHTS | `b/x/access-lt` |
| FLT DIR source selector | `b/x/src-fd-l` |
| FLT DIR source selector | `b/x/src-fd-r` |
| GASPER | `b/x/gasper-off` |
| GEN FIELD MANUAL RESET 1 | `b/x/gen-field-1` |
| GEN FIELD MANUAL RESET 2 | `b/x/gen-field-2` |
| GEN FIELD MANUAL RESET 3 | `b/x/gen-field-3` |
| GEN FIELD MANUAL RESET 4 | `b/x/gen-field-4` |
| GROUND TESTS | `b/x/gnd-tests` |
| HUMIDIFIER of flight deck and upper deck | `b/x/humid` |
| IRS source selector | `b/x/src-irs-l` |
| IRS source selector | `b/x/src-irs-r` |
| Left windshield WASHER | `b/x/washer-l` |
| OBSERVER AUDIO | `b/x/obs-audio` |
| Oxygen mask | `b/x/oxy-test-l` |
| Oxygen mask | `b/x/oxy-test-r` |
| Printer | `b/x/printer-feed` |
| Printer | `b/x/printer-reset` |
| Printer | `b/x/printer-cut` |
| Printer | `b/x/printer-test` |
| Right windshield WASHER | `b/x/washer-r` |
| SHOULDER HEATER | `b/x/shoulder-heat-l` |
| SHOULDER HEATER | `b/x/shoulder-heat-r` |
| SPLIT SYSTEM BREAKER | `b/x/split-breaker` |
| STBY IGNITION | `b/x/stby-ign` |
| Standby horizon | `b/x/stby-cage` |
| TOWING POWER | `b/x/towing-power` |
| WINDSHIELD AIR | `b/x/windshield-air-l` |
| WINDSHIELD AIR | `b/x/windshield-air-r` |
| ZONE RESET | `b/x/zone-reset` |

## Agreed in INTERFACES.md, not yet read by the program (5)
| Control | Property |
|---|---|
| Audio panel (left) | `controls/rmp1-nav-sel` |
| Audio panel (right) | `controls/rmp2-nav-sel` |
| EIU source selector | `b/sw/dspl-l` |
| EIU source selector | `b/sw/dspl-r` |
| Standby horizon | `b/stby/ils` |

## Lamps on the panels that no source file switches on (5)
They light in the lamp test only: `atc-fail`, `cargo-det-fault`, `door-auto-unlk`, `door-lock-fail`, `duct-ovht-1`
