# Flight decks: what the 3D cockpits and the screens agree on
A330/A340 and A380 first, [the Boeings](#the-boeings) at the end. The A350 is described in `docs/ARCHITECTURE.md`.

## Files
| | A330 / A340 | A380 |
|---|---|---|
| 3D cockpit generator | `aircraft/common/airbus/cockpit330/` (`VARIANT=a330` two engines, `VARIANT=a340` four) | `aircraft/common/airbus/cockpit380/` |
| writes | `aircraft/a330-300/` and `aircraft/a340-300/`: `model/cockpit.glb`, `cockpit/cockpit.json`, `cockpit/textures/` | `aircraft/a380-800/` the same |
| other types | borrow it (`"cockpit": {"from": "a330-300", "offset": [0,0,0]}` in package.json, written by `package.py`) | |
| screens | `src/avionics/a330/`, suite name `a330` | `src/avionics/a380/`, suite name `a380` |
| pilot's eye (x aft of nose, y, z over section centre) | 2.30, ∓0.53, 1.05 | 2.86, ∓0.53, 0.74 |
| shell (nose shape, window outlines) | `aircraft/common/airbus/model/ty.py` (`NOSE`, `PANES`) and `fuselage.py` | same |

## Screens of the A330/A340 (`displays.screens` in cockpit.json; material `display:<id>`, texture origin top left)
| id | pixels | what |
|---|---|---|
| PFD_L, ND_L, EWD, SD, ND_R, PFD_R | 1024 x 1024 | the six square display units |
| ISIS | 768 x 768 | standby instrument |
| MCDU_1 (captain), MCDU_2 (first officer), MCDU_3 (centre, aft) | 960 x 768 | 24 columns x 14 lines |
| FCU_SPDHDG, FCU_ALTVS | 1024 x 320 | windows of the flight control unit |
| EFISCP_L, EFISCP_R | 512 x 256 | QNH/QFE windows |
| RMP_1, RMP_2 | 768 x 192 | left half ACTIVE, right half STBY/CRS |
| CLOCK | 512 x 512 | CHR, UTC, ET |
| RUDTRIM | 256 x 128 | rudder trim position |
| BATV | 512 x 128 | battery volts on the overhead panel (BAT 1, BAT 2, APU BAT) |
| XPDR | 384 x 128 | transponder code |

## Screens of the A380
PFD_L, ND_L, EWD, SD, ND_R, PFD_R, MFD_L, MFD_R: 1024 x 1366 (eight identical upright display units); OIS_L, OIS_R 2048 x 1280 (as on the A350); SFD, SND 768 x 768 (standby flight and navigation display); FCU_SPDHDG, FCU_ALTVS, EFISCP_L, EFISCP_R, RMP_1..3 as on the A350 (RMP_3 on the overhead repeats RMP 1: the simulation has two radio panels). Also CLOCK 384 x 752, RUDTRIM 256 x 128, BATV 384 x 128 (volts of the battery chosen with `controls/bat-sel`: 1 ESS, 2 APU, 3 BAT 1, 4 BAT 2).

### Functions of the suite `a380` beyond the A350 painters
* SD page 7 FUEL (`Sd380.mm`): eleven tanks, twenty pumps, four crossfeed valves, transfers, trim tank, jettison; everything read from `src/fdm/Fuel.cpp`. ELEC AC shows which bus feeds AC ESS (`sys/elec/ac-ess-src`).
* MFD pages `controls/mfd-l-page`, `-r-page`: 0 automatic, 1 F-PLN, 2 PERF, 3 FUEL&LOAD, 4 SURV, 5 NAVAIDS, 6 ATC messages, 7 DIR TO, 8 INIT, 9 SEC INDEX, 10 F-PLN at the destination, 11 ATC connection.
* KCCU (`Kccu::step`, runs with the simulation): `controls/mfd-key-l/-r` set to 1 up, 2 down, 3 ENT, 4 CLR INFO (counted presses); `controls/mfd-click-l/-r` trackball button; `controls/mfd-wheel-l/-r` wheel. Results: `mfd/scroll-l/-r`, `mfd/sel-l/-r`, `mfd/sec`, `fms/message`. DIR TO + ENT inserts the changed flight plan through the simulator's `SET` request. `controls/kbd-off-l/-r` and `controls/ccd-off-l/-r` switch keys or wheel and trackball off. Letter and number keys have no function (no text entry).
* `controls/reconfig-l/-r`: each press exchanges ND and MFD of that side (`cds/reconf-l/-r`); combines with PFD/ND.
* ATT HDG and AIR DATA selectors: each side uses its own ADR and IR, or number 3 (`source()` in `Ewd380.mm`); a failed unit is replaced only by hand, the E/WD shows the action line and the memo SWITCHG PNL.
* `controls/surv-vd-azim` (A380): degrees left or right of the track for the terrain cut of the vertical display, 0 = along the track. Clock: `Clock::step` publishes `clock/chr-s` (-1 = blank).
* `controls/video-brightness`: camera pictures (SD VIDEO, TAXI). `controls/tcas-range`: ABV / BLW / THRT label on the ND. OIT with the switch at NSS AVNCS: state of data links, servers, cockpit door, foot warmers.
* The suite sets the string `cfg/type` ("A380-800"); the title of the OIS pages uses it. Other suites may do the same.
* Tests: `./build/av380/avionics380_test x kccu` (keyboard, wheel, RECONFIG, clock), `./build/av380/avionics380_test logs/av380` (pictures of all screens in six situations), `sh tests/avionics380/audit_extra.sh` after `AC=a380-800 sh tests/controls/audit.sh all` (situations only the A380 needs, with the report over all logs).

## Keys
* MCDU n (1..3): `mcdu/<n>/key/<KEY>`, control action `push`; KEY = `L1`..`L6`, `R1`..`R6`, `DIR PROG PERF INIT DATA FPLN RADNAV FUEL SEC ATC MENU AIRPORT LEFT RIGHT UP DOWN`, `A`..`Z`, `0`..`9`, `DOT SLASH SP OVFY PLUSMINUS CLR BRT DIM`
* ECAM panel: `controls/sd-page` with the page numbers of the A350 suite
* Engine n: `controls/engine-master-<n>`, `controls/tla-<n>`; all other switches: names of the flight model (`docs/ARCHITECTURE.md`, `src/fdm/Overhead.cpp`)

## The suite `a330` in detail (`src/avionics/a330/`)
* ND bearing pointers: `controls/efis-<l|r>-brg1`, `-brg2` (-1 ADF, 0 off, 1 VOR). Terrain picture: `controls/efis-terr` (both) or `controls/efis-<l|r>-terr`; weather: `controls/efis-<l|r>-wx`; constraints: `controls/efis-cstr`.
* Screens: `controls/pfd-nd-xfr-<l|r>` swaps PFD and ND, `controls/ecam-nd-xfr` (-1, 1) puts the system page on an ND, with `controls/ewd-brightness` at zero the upper centre picture moves down. Brightness: `controls/pfd-brightness-<l|r>`, `nd-brightness-<l|r>`, `ewd-brightness`, `sd-brightness`, `light-fcu`, `mcdu/<n>/bright` (keys BRT and DIM).
* The MCDUs think on the simulation thread: `DisplaySuite::step(bus, dt, app)`, called once per step by `Sim::step`; the display thread only draws `mcdu/<n>/line/<0..13>` (24 colour letters `w g c a m y`, capital = large font, then 24 characters; `#` entry box, `{ } ^ |` arrows, `` ` `` degree sign). A key counts when its value goes above 0.5 or its press counter (`count/<name>`) moves, and is set back to 0.
* `app` is `Sim::fmsRequest` (`src/app/Fms.mm`). Questions: `WPT <name>`, `RWYS <airport>`, `PLAN <from>|<to>`, `ARR <airport> <runway>`; orders: `SET ...` (new route), `CRZ <ft>`, `ILS <name or frequency>`.
* Typed values: `fms/v1-man`, `vr-man`, `v2-man`, `vapp-man` (displays only), `fms/flex-man-c` (-1 = none; read by `TakeoffPerf.mm`), `fms/thr-red-ft`, `acc-ft`, `eo-acc-ft`, `trans-alt-ft`, `trans-lvl`, `crz-fl`, `cost-index`, `block-kg`, `zfw-kg`, `baro-min-ft`, `radio-min-ft`.
* Tuned stations: `nav/vor1|2/...` and `nav/adf1|2/...` with `ident freq lat lon manual` (VOR also `crs dist-nm`); the nearest ones unless typed on RAD NAV.
* Thrust parameter: `eng/<n>/epr` if the flight model publishes it, otherwise the fan pressure ratio from the engine file (not the scale of the real gauge).
* Pictures: `avionics_test --suite=a330 --dir=aircraft/<id> --base=<bus file> <dir> <situation> <screen> 1 [name=1.5] [name='text'] [test/wx=1] --keys=1:INIT,1:R3`; the bus file comes from `fdm_test --dir=aircraft/<id> --bus ""`.

## The 3D cockpit of the A330/A340 (`aircraft/common/airbus/cockpit330/`)
* **Build**: `tools/family_cockpits.sh [a330] [a340]` (3 to 5 min each, low priority, no GPU, logs in `logs/cockpit_<v>.log`; ends with a check that nothing sticks through the skin of `model/exterior.glb`), then `tools/family_packages.sh <types>`. `package.py` gives the other types the flight deck of `a330-300` or `a340-300`.
* **Files**: `lay330.py` measures and helpers, `main330.py` main panel and glareshield, `ped330.py` pedestal, `ovh330.py` overhead panel, `shell330.py` walls, window frames and glareshield body, `furn330.py` seats, side consoles and door, `build330.py` puts it together and writes `cockpit.json`. The helpers of `aircraft/a350-900/cockpit/src` are imported.
* **Switching panel**: each side shows its own inertial and air data unit (1 or 2), or unit 3 with ATT HDG / AIR DATA at CAPT ON 3 or F/O ON 3 (`source()` in `Pfd330.mm`). DMC switches: a side whose computer is off stays blank until another one is chosen.
* **Radio and audio panels**: `cfg/rmp-classic` = 1 in `property_defaults` turns on their logic in `src/app/Panels.mm` (keys, tuning knobs, transfer key, transmit keys).
* **Control audit**: `tests/controls/audit.sh` was written for the A350's node names; special situations need the names used here (`Rmp1_HF1`, `Pb_Clr_l`, ...).
* **Controls that act only in rare situations**: `fuel-split-l/-r` (fuel leak), `evac-capt-only` (fire on the ground after landing).
* **Without a function**: `apu-ext-reset`, `cond-fans-reset`, `cmc-1`, `tmr-reset`, `svce-int`, `hf-dl-off`, `foot-warmer-l/-r` (maintenance and comfort); RMP 3 and ACP 3 on the overhead panel, the MLS and BFO keys and the DCDU places are only shown.
* **Estimated**: places and sizes of many small panels (taken from general arrangement drawings), the ends of the glareshield, the view down over the glareshield (about 18 degrees, the chart says 20.6), blanking time after a DMC change. Seats and side sticks are the A350's.

## The Boeings
The complete list of names, one table per panel, is `aircraft/common/boeing/INTERFACES.md`; why things are as they are is in `aircraft/common/boeing/PLAN.md`.

| | 727-200 | 737-800 | 747-400 | 757-200, 767-300ER | 777-300ER | 787-9 |
|---|---|---|---|---|---|---|
| 3D cockpit, in `aircraft/common/boeing/cockpit/` | `build727.py` | `build737.py` | `build747.py` | `build757.py`, `build767.py` | `build777.py` | `build787.py` |
| screens, in `src/avionics/boeing/` | `Suite727.mm` | `Suite737.mm` | `Suite747.mm` | `Suite757.mm` | `Suite777.mm` | `Suite787.mm` |
| flight computer | none in the cockpit | `Fmc737.mm` | `Fmc777.mm` | `Fmc737.mm`, with the thrust mode panel | `Fmc777.mm` | `Fmc777.mm` |
| warnings | lamps and horns | lamps, MASTER CAUTION, six-pack | EICAS | EICAS | EICAS, electronic checklist | EICAS, electronic checklist |

* **Build** one: `AC=747 aircraft/common/boeing/cockpit/b.sh` (1 to 2 min), then `tools/merge_aircraft.py aircraft/b747-400`; the game reads only the merged `aircraft.json`. `cockpit/check.py <type>` looks for controls and lamps without a partner.
* **Names**: a switch that every aircraft has uses the general name (`controls/...`). Whatever only a Boeing has starts with `b/`, its lamps with `b/lt/`. Names with `b/x/` were given to controls that no Airbus has a counterpart for; most have a function now (`INTERFACES.md`, section 8). Those that still only move are listed in `cockpit/NO_EFFECT*.md`, written by `cockpit/check.py`.
* **Keys that count**: a push button raises `count/<name>` by one. Read it with `push()` (screens) or by comparing the counter with the last step. Do not look at the value of the property: it may be zero again before you see it.
* **Tests**: `AC=b767-300er sh tests/controls/audit.sh boeing` presses everything in 16 situations, then `AC=b767-300er .venv/bin/python tests/controls/report.py dead`.
