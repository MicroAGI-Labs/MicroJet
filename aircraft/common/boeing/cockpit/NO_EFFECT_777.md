# 777-300ER: controls that only keep their position
Written by `check.py` from `cockpit.json`, `INTERFACES.md` and the sources in `src/`. They move, click and show their position (they stay where they are when a new flight begins, until the reset in `src/` covers `b/...`), but nothing in the flight model, the screens or the sound reads their property. As soon as a source file reads the name, the row disappears with the next run.

## Without counterpart in the simulator (69)
| Control | Property |
|---|---|
| APU MAINT POWER (ground test) | `b/x/apu-maint` |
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
| BACKUP GEN L | `b/x/backup-gen-1-off` |
| BACKUP GEN R | `b/x/backup-gen-2-off` |
| CARGO FIRE DISCH (the bottle is released by the ARM switch) | `b/x/cargo-disch` |
| CARGO TEMP SELECT BULK | `b/x/temp-bulk` |
| EEC MAINT POWER left (ground test) | `b/x/eec-maint-1` |
| EEC MAINT POWER right (ground test) | `b/x/eec-maint-2` |
| Engine fire switch L lock override (the switch can always be pulled here) | `b/x/fire-ovrd-l` |
| Engine fire switch R lock override (the switch can always be pulled here) | `b/x/fire-ovrd-r` |
| GASPER | `b/x/gasper-off` |
| ISLN VALVE L | `b/x/isln-l` |
| ISLN VALVE R | `b/x/isln-r` |
| LOCK OVRD | `b/x/gear-lock-ovrd` |
| Left windshield WASHER | `b/x/washer-l` |
| MASTER BRIGHT | `b/x/master-bright` |
| MASTER BRIGHT | `b/x/master-bright-on` |
| Oxygen mask | `b/x/oxy-test-l` |
| Oxygen mask | `b/x/oxy-test-r` |
| Printer | `b/x/printer-feed` |
| Printer | `b/x/printer-reset` |
| Printer | `b/x/printer-cut` |
| Printer | `b/x/printer-test` |
| RECIRC FANS LOWER | `b/x/recirc-lwr-off` |
| Right windshield WASHER | `b/x/washer-r` |
| SHOULDER HEATER | `b/x/shoulder-heat-l` |
| SHOULDER HEATER | `b/x/shoulder-heat-r` |
| TOWING POWER | `b/x/towing-power` |
| WINDSHIELD AIR | `b/x/windshield-air-l` |
| WINDSHIELD AIR | `b/x/windshield-air-r` |

## Agreed in INTERFACES.md, not yet read by the program (5)
| Control | Property |
|---|---|
| Audio panel (left) | `controls/rmp1-nav-sel` |
| Audio panel (right) | `controls/rmp2-nav-sel` |
| CENTER DSPL CTRL SOURCE | `b/sw/dspl-c` |
| DSPL CTRL | `b/sw/dspl-l` |
| DSPL CTRL | `b/sw/dspl-r` |

## Lamps on the panels that no source file switches on (4)
They light in the lamp test only: `atc-fail`, `cargo-det-fault`, `door-auto-unlk`, `door-lock-fail`
