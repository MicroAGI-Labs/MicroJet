# 727-200: controls that only keep their position
Written by `check.py` from `cockpit.json`, `INTERFACES.md` and the sources in `src/`. They move, click and show their position (they stay where they are when a new flight begins, until the reset in `src/` covers `b/...`), but nothing in the flight model, the screens or the sound reads their property. As soon as a source file reads the name, the row disappears with the next run.

## Without counterpart in the simulator (93)
| Control | Property |
|---|---|
| ADF 1 gain | `b/x/adf1-gain` |
| ADF 1 tuning (the simulation tunes the nearest beacon by itself) | `b/x/adf1-khz` |
| ADF 2 gain | `b/x/adf2-gain` |
| ADF 2 tuning (the simulation tunes the nearest beacon by itself) | `b/x/adf2-khz` |
| AIRSPEED WARNING mode A / B | `b/x/airspeed-warning-mode` |
| ANTI-ICE valve test selector | `b/x/ai-test` |
| Audio panel 1 | `controls/rmp1-int-rad` |
| Audio panel 1 | `b/x/acp-mask-1` |
| Audio panel 1 | `b/x/acp-alt-1` |
| Audio panel 2 | `controls/rmp2-int-rad` |
| Audio panel 2 | `b/x/acp-mask-2` |
| Audio panel 2 | `b/x/acp-alt-2` |
| Audio panel 3 | `controls/rmp3-lsk1` |
| Audio panel 3 | `controls/rmp3-lsk2` |
| Audio panel 3 | `controls/rmp3-lsk3` |
| Audio panel 3 | `controls/rmp3-tx-hf1` |
| Audio panel 3 | `controls/rmp3-tx-hf2` |
| Audio panel 3 | `controls/rmp3-tx-int` |
| Audio panel 3 | `controls/rmp3-tx-cab` |
| Audio panel 3 | `controls/rmp3-tx-pa` |
| Audio panel 3 | `controls/rmp3-int-rad` |
| Audio panel 3 | `b/x/acp-mask-3` |
| Audio panel 3 | `controls/rmp3-voice` |
| Audio panel 3 | `b/x/acp-alt-3` |
| Audio panel 3 ADF 1 | `controls/rmp3-vol-adf1` |
| Audio panel 3 ADF 1 | `controls/rmp3-rx-adf1` |
| Audio panel 3 ADF 2 | `controls/rmp3-vol-adf2` |
| Audio panel 3 ADF 2 | `controls/rmp3-rx-adf2` |
| Audio panel 3 FLT | `controls/rmp3-vol-int` |
| Audio panel 3 FLT | `controls/rmp3-rx-int` |
| Audio panel 3 HF 1 | `controls/rmp3-vol-hf1` |
| Audio panel 3 HF 1 | `controls/rmp3-rx-hf1` |
| Audio panel 3 HF 2 | `controls/rmp3-vol-hf2` |
| Audio panel 3 HF 2 | `controls/rmp3-rx-hf2` |
| Audio panel 3 MKR | `controls/rmp3-vol-mkr` |
| Audio panel 3 MKR | `controls/rmp3-rx-mkr` |
| Audio panel 3 NAV 1 | `controls/rmp3-vol-vor1` |
| Audio panel 3 NAV 1 | `controls/rmp3-rx-vor1` |
| Audio panel 3 NAV 2 | `controls/rmp3-vol-vor2` |
| Audio panel 3 NAV 2 | `controls/rmp3-rx-vor2` |
| Audio panel 3 PA | `controls/rmp3-vol-pa` |
| Audio panel 3 PA | `controls/rmp3-rx-pa` |
| Audio panel 3 SPKR | `controls/rmp3-vol-ils` |
| Audio panel 3 SPKR | `controls/rmp3-rx-ils` |
| Audio panel 3 SVC | `controls/rmp3-vol-cab` |
| Audio panel 3 SVC | `controls/rmp3-rx-cab` |
| Audio panel 3 VHF 1 | `controls/rmp3-vol-vhf1` |
| Audio panel 3 VHF 1 | `controls/rmp3-rx-vhf1` |
| Audio panel 3 VHF 2 | `controls/rmp3-vol-vhf2` |
| Audio panel 3 VHF 2 | `controls/rmp3-rx-vhf2` |
| Audio panel 3 VHF 3 | `controls/rmp3-vol-vhf3` |
| Audio panel 3 VHF 3 | `controls/rmp3-rx-vhf3` |
| CARGO FIRE DISCH (the bottle is released by the ARM button) | `b/x/cargo-disch` |
| CARGO FIRE detector select AFT | `b/x/cargo-det-aft` |
| CARGO FIRE detector select FWD | `b/x/cargo-det-fwd` |
| COMPASS 1 | `b/x/compass-free-1` |
| COMPASS 1 | `b/x/compass-set-1` |
| COMPASS 2 | `b/x/compass-free-2` |
| COMPASS 2 | `b/x/compass-set-2` |
| COMPASS source | `b/sw/compass` |
| Clock | `b/x/clock-wind-l` |
| Clock | `b/x/clock-wind-r` |
| FOOT AIR pull | `b/x/foot-air-l` |
| FOOT AIR pull | `b/x/foot-air-r` |
| Fire detector loops A / BOTH / B | `b/x/ovht-det-1` |
| Flight director 1 | `b/x/fd-test-1` |
| Flight director 2 | `b/x/fd-test-2` |
| Fuel used counters | `b/x/fuel-used-reset` |
| HF radio | `b/x/hf-mode` |
| HF radio TUNE | `b/x/hf-tune` |
| HF radio sensitivity | `b/x/hf-sens` |
| MARKER BEACON sensitivity LOW / HIGH | `b/x/marker-high` |
| OIL COOLER of the generator drives | `b/x/csd-cooler` |
| Oxygen mask | `b/x/oxy-test-l` |
| Oxygen mask | `b/x/oxy-test-r` |
| PASSENGER ADDRESS monitor | `b/x/pa-monitor` |
| PASSENGER ADDRESS volume | `b/x/pa-volume` |
| Radio altimeter | `b/x/ra-test-l` |
| Radio altimeter | `b/x/ra-test-r` |
| SELCAL HF 1 | `b/x/selcal-4` |
| SELCAL HF 2 | `b/x/selcal-5` |
| SELCAL VHF 1 | `b/x/selcal-1` |
| SELCAL VHF 2 | `b/x/selcal-2` |
| SELCAL VHF 3 | `b/x/selcal-3` |
| STAB BRAKE RELEASE | `b/x/stab-brake-release` |
| STATIC SOURCE | `b/x/static-l` |
| STATIC SOURCE | `b/x/static-r` |
| Standby horizon | `b/x/stby-cage` |
| TRIP AND DATE | `b/x/fdr-trip` |
| VHF COMM 1 TEST | `b/x/comm-test-1` |
| VHF COMM 2 TEST | `b/x/comm-test-2` |
| WINDSHIELD AIR pull | `b/x/windshield-air-l` |
| WINDSHIELD AIR pull | `b/x/windshield-air-r` |

## Agreed in INTERFACES.md, not yet read by the program (0)
| Control | Property |
|---|---|

## Lamps on the panels that no source file switches on (12)
They light in the lamp test only: `atc-fail`, `cargo-det-fault`, `door-airstair`, `door-equip`, `door-service`, `duct-ovht-1`, `duct-ovht-2`, `ground-call`, `press-auto-fail`, `window-heat-1`, `window-heat-2`, `zone-temp-3`
