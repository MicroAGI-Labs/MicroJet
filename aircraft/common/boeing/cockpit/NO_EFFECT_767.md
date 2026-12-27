# 767-300ER: controls that only keep their position
Written by `check.py` from `cockpit.json`, `INTERFACES.md` and the sources in `src/`. They move, click and show their position (they stay where they are when a new flight begins, until the reset in `src/` covers `b/...`), but nothing in the flight model, the screens or the sound reads their property. As soon as a source file reads the name, the row disappears with the next run.

## Without counterpart in the simulator (105)
| Control | Property |
|---|---|
| AFT CAB | `b/x/temp-aft` |
| ALTN FLAPS LE, leading edge | `b/x/altn-le` |
| AUDIO SPEAKER | `b/x/speaker-l` |
| AUDIO SPEAKER | `b/x/speaker-r` |
| AUTO RATE | `b/x/cab-rate` |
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
| B/CRS | `b/x/back-course` |
| CARGO FIRE BTL DISCH (the bottle is released by the ARM switch) | `b/x/cargo-disch` |
| COMPUTER | `b/x/eicas-comp` |
| DSPL SEL of the inertial display (this simulator shows track and ground speed in every position) | `b/x/irs-dspl` |
| EICAS MAINT AUTO EVENT | `b/x/event-auto` |
| EICAS MAINT CONF/MCDP | `b/x/eicas-conf` |
| EICAS MAINT ENGEXCD | `b/x/eicas-excd` |
| EICAS MAINT ERASE | `b/x/eicas-erase` |
| EICAS MAINT MAN EVENT | `b/x/event-man` |
| EICAS MAINT REC | `b/x/eicas-rec` |
| ENGINE CONTROL MAINTENANCE POWER L (ground test) | `b/x/eec-maint-l` |
| ENGINE CONTROL MAINTENANCE POWER R (ground test) | `b/x/eec-maint-r` |
| EQUIPMENT COOLING | `b/x/equip-cool-sel` |
| EVENT RECORD | `b/x/event-record` |
| Engine fire switch L lock override (the switch can always be pulled here) | `b/x/fire-ovrd-l` |
| Engine fire switch R lock override (the switch can always be pulled here) | `b/x/fire-ovrd-r` |
| FLIGHT DIRECTOR source selector | `b/x/src-fd-l` |
| FLIGHT DIRECTOR source selector | `b/x/src-fd-r` |
| FLIGHT RECORDER | `b/x/flt-rec` |
| GEN FIELD MANUAL RESET APU | `b/x/gen-field-apu` |
| GEN FIELD MANUAL RESET L | `b/x/gen-field-l` |
| GEN FIELD MANUAL RESET R | `b/x/gen-field-r` |
| HF radio L | `b/x/hf-l` |
| HF radio R | `b/x/hf-r` |
| IGNITION | `b/x/ign` |
| IRS source | `b/x/src-irs-l` |
| IRS source | `b/x/src-irs-r` |
| Key 0 of the inertial display (position entry goes through the control display units) | `b/x/isdu-0` |
| Key 1 of the inertial display (position entry goes through the control display units) | `b/x/isdu-1` |
| Key 3 of the inertial display (position entry goes through the control display units) | `b/x/isdu-3` |
| Key 7 of the inertial display (position entry goes through the control display units) | `b/x/isdu-7` |
| Key 9 of the inertial display (position entry goes through the control display units) | `b/x/isdu-9` |
| Key CLR of the inertial display (position entry goes through the control display units) | `b/x/isdu-clr` |
| Key E / 6 of the inertial display (position entry goes through the control display units) | `b/x/isdu-6` |
| Key ENT of the inertial display (position entry goes through the control display units) | `b/x/isdu-ent` |
| Key H / 5 of the inertial display (position entry goes through the control display units) | `b/x/isdu-5` |
| Key N / 2 of the inertial display (position entry goes through the control display units) | `b/x/isdu-2` |
| Key S / 8 of the inertial display (position entry goes through the control display units) | `b/x/isdu-8` |
| Key W / 4 of the inertial display (position entry goes through the control display units) | `b/x/isdu-4` |
| Left windshield WASHER | `b/x/washer-l` |
| MAX IND RESET | `b/x/max-ind` |
| MID CAB | `b/x/temp-mid` |
| Oxygen mask | `b/x/oxy-test-l` |
| Oxygen mask | `b/x/oxy-test-r` |
| Printer | `b/x/printer-feed` |
| Printer | `b/x/printer-reset` |
| Printer | `b/x/printer-cut` |
| Printer | `b/x/printer-test` |
| SHOULDER HEATER | `b/x/shoulder-heat-l` |
| SHOULDER HEATER | `b/x/shoulder-heat-r` |
| SYS DSPL | `b/x/irs-sys` |
| Standby horizon | `b/x/stby-cage` |
| THRUST REF SET | `b/x/thr-ref` |
| VHF COMM C | `b/x/com-test-c` |
| VHF COMM L | `b/x/com-test-l` |
| VHF COMM R | `b/x/com-test-r` |
| VHF NAV / ILS L | `b/x/nav-test-navl` |
| VHF NAV / ILS R | `b/x/nav-test-navr` |
| WINDSHIELD AIR | `b/x/windshield-air-l` |
| WINDSHIELD AIR | `b/x/windshield-air-r` |
| Weather radar test | `b/x/wxr-test` |

## Agreed in INTERFACES.md, not yet read by the program (5)
| Control | Property |
|---|---|
| Audio panel (left) | `controls/rmp1-nav-sel` |
| Audio panel (right) | `controls/rmp2-nav-sel` |
| EFI source | `b/sw/dspl-l` |
| EFI source | `b/sw/dspl-r` |
| Standby horizon | `b/stby/ils` |

## Lamps on the panels that no source file switches on (6)
They light in the lamp test only: `atc-fail`, `cargo-det-fault`, `door-auto-unlk`, `door-lock-fail`, `duct-ovht-1`, `duct-ovht-2`
