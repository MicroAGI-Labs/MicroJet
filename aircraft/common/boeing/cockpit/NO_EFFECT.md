# 737-800: controls that only keep their position
Written by `check.py` from `cockpit.json`, `INTERFACES.md` and the sources in `src/`. They move, click and show their position (they stay where they are when a new flight begins, until the reset in `src/` covers `b/...`), but nothing in the flight model, the screens or the sound reads their property. As soon as a source file reads the name, the row disappears with the next run.

## Without counterpart in the simulator (63)
| Control | Property |
|---|---|
| Audio panel 1 | `controls/rmp1-int-rad` |
| Audio panel 1 | `b/x/acp-mask-1` |
| Audio panel 1 | `b/x/acp-alt-1` |
| Audio panel 2 | `controls/rmp2-int-rad` |
| Audio panel 2 | `b/x/acp-mask-2` |
| Audio panel 2 | `b/x/acp-alt-2` |
| Audio panel 3 | `b/x/obs-lsk1` |
| Audio panel 3 | `b/x/obs-lsk2` |
| Audio panel 3 | `b/x/obs-lsk3` |
| Audio panel 3 | `b/x/obs-tx-hf1` |
| Audio panel 3 | `b/x/obs-tx-hf2` |
| Audio panel 3 | `b/x/obs-tx-int` |
| Audio panel 3 | `b/x/obs-tx-cab` |
| Audio panel 3 | `b/x/obs-tx-pa` |
| Audio panel 3 | `b/x/obs-int-rad` |
| Audio panel 3 | `b/x/acp-mask-3` |
| Audio panel 3 | `b/x/obs-voice` |
| Audio panel 3 | `b/x/acp-alt-3` |
| Audio panel 3 ADF 1 | `b/x/obs-vol-adf1` |
| Audio panel 3 ADF 1 | `b/x/obs-rx-adf1` |
| Audio panel 3 ADF 2 | `b/x/obs-vol-adf2` |
| Audio panel 3 ADF 2 | `b/x/obs-rx-adf2` |
| Audio panel 3 FLT | `b/x/obs-vol-int` |
| Audio panel 3 FLT | `b/x/obs-rx-int` |
| Audio panel 3 HF 1 | `b/x/obs-vol-hf1` |
| Audio panel 3 HF 1 | `b/x/obs-rx-hf1` |
| Audio panel 3 HF 2 | `b/x/obs-vol-hf2` |
| Audio panel 3 HF 2 | `b/x/obs-rx-hf2` |
| Audio panel 3 MKR | `b/x/obs-vol-mkr` |
| Audio panel 3 MKR | `b/x/obs-rx-mkr` |
| Audio panel 3 NAV 1 | `b/x/obs-vol-vor1` |
| Audio panel 3 NAV 1 | `b/x/obs-rx-vor1` |
| Audio panel 3 NAV 2 | `b/x/obs-vol-vor2` |
| Audio panel 3 NAV 2 | `b/x/obs-rx-vor2` |
| Audio panel 3 PA | `b/x/obs-vol-pa` |
| Audio panel 3 PA | `b/x/obs-rx-pa` |
| Audio panel 3 SPKR | `b/x/obs-vol-ils` |
| Audio panel 3 SPKR | `b/x/obs-rx-ils` |
| Audio panel 3 SVC | `b/x/obs-vol-cab` |
| Audio panel 3 SVC | `b/x/obs-rx-cab` |
| Audio panel 3 VHF 1 | `b/x/obs-vol-vhf1` |
| Audio panel 3 VHF 1 | `b/x/obs-rx-vhf1` |
| Audio panel 3 VHF 2 | `b/x/obs-vol-vhf2` |
| Audio panel 3 VHF 2 | `b/x/obs-rx-vhf2` |
| Audio panel 3 VHF 3 | `b/x/obs-vol-vhf3` |
| Audio panel 3 VHF 3 | `b/x/obs-rx-vhf3` |
| CARGO FIRE detector select AFT | `b/x/cargo-det-aft` |
| CARGO FIRE detector select FWD | `b/x/cargo-det-fwd` |
| HF radio | `b/x/hf-mode` |
| HF radio TUNE | `b/x/hf-tune` |
| HF radio sensitivity | `b/x/hf-sens` |
| OVHT DET 1 | `b/x/ovht-det-1` |
| OVHT DET 2 | `b/x/ovht-det-2` |
| Observer microphone | `b/x/observer-mask` |
| Observer push to talk | `b/x/observer-ptt` |
| Printer | `b/x/printer-slew` |
| Printer | `b/x/printer-cut` |
| Printer | `b/x/printer-test` |
| SELCAL HF 1 | `b/x/selcal-4` |
| SELCAL HF 2 | `b/x/selcal-5` |
| SELCAL VHF 1 | `b/x/selcal-1` |
| SELCAL VHF 2 | `b/x/selcal-2` |
| SELCAL VHF 3 | `b/x/selcal-3` |

## Agreed in INTERFACES.md, not yet read by the program (0)
| Control | Property |
|---|---|

## Lamps on the panels that no source file switches on (26)
They light in the lamp test only: `apu-maint`, `apu-overspeed`, `atc-fail`, `cargo-det-fault`, `cowl-ai-1`, `cowl-ai-2`, `door-auto-unlk`, `door-cargo-aft`, `door-entry-aft`, `door-equip`, `door-lock-fail`, `door-owl-aft`, `door-owl-fwd`, `door-owr-aft`, `door-owr-fwd`, `door-service-aft`, `door-service-fwd`, `gps`, `ground-call`, `press-auto-fail`, `pseu`, `window-heat-1`, `window-heat-2`, `zone-temp-1`, `zone-temp-2`, `zone-temp-3`
