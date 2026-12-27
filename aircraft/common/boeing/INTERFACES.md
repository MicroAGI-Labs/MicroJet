# Boeing family: what cockpit, screens, flight model and app agree on
Rule: a switch of the cockpit acts **directly on the property the simulator already has** (first table), with the `values` of the control format turning its positions into that property's numbers ("ON" of a pump = `...-off` 0). Only what has no counterpart is a `b/...` property (second table). Nothing may be decoration that a pilot expects to work: a control without any effect in the flight model still moves, keeps its position (`b/x/<name>`, free to invent) and is listed in `cockpit/NO_EFFECT.md`.
Control format (see `aircraft/a330-300/cockpit/cockpit.json`): `{"node","prop","action":"toggle|set|drag|momentary","tooltip","values","labels","range","step","detents","push","pull","alt","axes","brake"}`; animations `translate|rotate|visible` with `prop, factor, offset, table, pivot, axis, min, max`. A pressed button moves with `controls/press/<node>`.

## 1. Existing properties (all types)
| Function | Property | Numbers |
|---|---|---|
| Yoke, pedals, tiller | `controls/pitch`, `controls/roll` (-1..1, pitch + = pull), `controls/yaw`, `controls/tiller` | both yokes and both pedal pairs move together |
| Thrust levers | `controls/tla-<n>` | -1..0 reverse, 0 idle, 1 full. The autothrottle moves them. TO/GA buttons: `ap/cmd/b-toga`; A/T disconnect buttons: `ap/cmd/b-at-disc`; A/P disconnect on the yoke: `ap/cmd/b-ap-disc` |
| Fuel control / start levers | `controls/engine-master-<n>` | 1 = IDLE/RUN, 0 = CUTOFF |
| Speed brake lever | `controls/speedbrake` 0..1 and `controls/spoilers-armed`; lever drawn from `b/speedbrake-lever` (0 down, .08 armed, 1 up) | |
| Flap lever | `controls/flaps` | number of the notch 0..n-1 (`surfaces.lever_name` in fdm.json); needle from `surf/flap-deg` |
| Alternate flaps | `controls/alt-flaps-arm` 0/1, `controls/alt-flaps` -1 up / 0 off / 1 down | |
| Gear lever, manual extension | `controls/gear` 1 down, `controls/gear-gravity` | 737/727 lever OFF position: `b/x/gear-off` |
| Parking brake, antiskid | `controls/parking-brake`, `controls/anti-skid-off` | |
| Stabiliser trim switches (yoke), cutout | `controls/pitch-trim` -1 nose down..1 nose up (momentary), `controls/stab-cutout` 1 = cut out | trim wheels turn with `b/trim-wheel` (degrees of stabiliser, add up), trim scale from `surf/stab` |
| Aileron, rudder trim | `controls/aileron-trim` -1..1, `controls/rudder-trim-deg` | |
| Yaw damper | `controls/yaw-damper-off` | |
| Hydraulics: system 0 = g, 1 = y, 2 = b, 3 = 4 in the names | engine pump `controls/ovhd/hyd-<g,y,b,4>-eng<n>-off`, electric or demand pump `controls/ovhd/hyd-<..>-elec-off` (OFF = 1), demand pump ON `...-elec-on` 1, AUTO both 0 | 737: A = g, B = y, STANDBY = b (its pump starts with `hyd-b-elec-on` 1, set by FLT CONTROL "STBY RUD" and ALTERNATE FLAPS ARM). 757/767/777/787: left = g, centre = y, right = b. 747: 1 g, 2 y, 3 b, 4 = 4. pressure `sys/hyd/green-psi`, `yellow-psi`, `blue-psi`, `4-psi`; quantity % `sys/hyd/<g,y,b,4>-qty` |
| Fuel pumps | `controls/ovhd/fuel-<key>-off`, keys in `fdm.json` fuel.pumps (737: l-main = 1 AFT, l-main2 = 1 FWD, r-main = 2 FWD, r-main2 = 2 AFT, ctr-l, ctr-r) | crossfeed `controls/fuel-xfeed`, 747 also `controls/ovhd/xfeed-2`, `-3`, `-b`; quantities `fuel/<cell id>-kg` and `fuel/total-kg` |
| Electrics | battery `controls/ovhd/bat-1-off`, ground power `controls/ext-power`, engine generators `controls/ovhd/gen-<n>-off`, APU generator `controls/ovhd/apu-gen-off`, drive disconnect `controls/ovhd/drive-<n>-disc`, bus transfer `controls/ovhd/bus-tie-off`, cabin power `controls/ovhd/galley-off` | the 737's GEN and APU GEN switches spring back to the middle: up = on (0), down = off (1) |
| APU | `controls/apu-master` (ON), `controls/apu-start` (START, momentary) | EGT `sys/apu/egt`, speed `sys/apu/n`, running `sys/apu/running` |
| Air | packs `controls/ovhd/pack-<1,2>-off` (747: these are packs 1 and 3, the middle one is `b/pack-mid-off`, runs as `sys/pack-3`), flow `controls/ovhd/air-flow` 1 AUTO.. 3 HIGH, engine bleed `controls/ovhd/bleed-<n>-off`, APU bleed `controls/apu-bleed`, isolation valve `controls/ovhd/xbleed` 0 CLOSE 1 AUTO 2 OPEN, trim air `controls/ovhd/hot-air-1-off`, temperatures `controls/ovhd/temp-ckpt`, `temp-cabin` | duct pressures `sys/bleed/duct-l-psi`, `-r-psi` |
| Pressurisation | landing altitude `controls/ldg-elev-ft` with `controls/ovhd/ldg-elev-man`, manual mode `controls/ovhd/cab-vs-man`, valve `controls/ovhd/cab-vs` -1/1 | cabin `sys/press/cabin-alt-ft`, `cabin-vs-fpm`, `diff-psi`, valve `sys/press/outflow` |
| Anti-ice | `controls/anti-ice-eng` (engine 1), `controls/anti-ice-eng2` .. `eng4`, `controls/anti-ice-wing` | |
| Fire | handles `controls/ovhd/fire-eng-<n>`, `controls/ovhd/fire-apu` (1 = pulled); bottles `controls/ovhd/agent-eng-<n>-<1,2>`, `agent-apu-1` (turned left / right); cargo `controls/ovhd/smoke-fwd`, `smoke-aft` | a handle comes out only when its lamp is lit or the lock is pressed (`b/x/`) |
| Signs, doors, lights | `controls/seat-belts` 0 OFF 1 ON (AUTO = 1), `controls/light-landing`, `light-turnoff`, `light-taxi`, `light-logo`, `light-wing`, `light-nav`, `light-strobe`, `light-beacon`, `light-dome`, `light-flood`, `light-panel`, `light-flood-ped`, `light-ovhd`, `light-map-l/-r` | the 737 POSITION switch: STROBE & STEADY = nav 1 + strobe 1, OFF, STEADY = nav 1 (use a second control action or `b/x/` plus `mirror`) |
| Inertial units | `controls/ir-1`, `ir-2` (`ir-3`) | 0 OFF, 1 ALIGN/NAV, 2 ATT as in the Airbus cockpits |
| Windshield, probes | `b/window-heat-off`, `b/probe-heat-off` | |
| Autopilot panel | windows `ap/target-spd-kt`, `ap/target-mach`, `ap/target-hdg-deg`, `ap/target-alt-ft`, `ap/target-vs-fpm`, courses `nav/crs-1`, `nav/crs-2`; buttons `ap/cmd/b-<name>`: lnav vnav lvlchg hdgsel hdghold althold vs vorloc app n1 speed co cmd-a cmd-b cmd-c cws-a cws-b spdintv altintv toga; A/T ARM `controls/at-arm`; flight directors `controls/fd-1`, `controls/fd-2`; DISENGAGE bar `controls/ap-disengage-bar`; bank limit `controls/bank-limit` 0 AUTO/25, 1 = 10, 2 = 15, 3 = 20, 4 = 25, 5 = 30 | button lamps `ap/b/<name>` (n1 speed lvlchg vnav hdgsel hdghold lnav vorloc app althold vs cmd-a cmd-b cmd-c cws-a cws-b at-arm ma), speed window open `ap/b/spd-window` (else blank), V/S window `ap/b/vs-window`, `ap/spd-is-mach` |
| Instruments panel of each pilot | same properties as the A330's EFIS panel where they exist (range, mode, baro, minimums, overlays): see `aircraft/a330-300/cockpit/cockpit.json` and `src/avionics/a330/Nd330.mm`; the rest `b/efis/<l,r>/<name>`, defined by the screens helper in section 4 | |
| Radios, transponder | as in the A330 cockpit (`controls/rmp..`, `controls/xpdr-..`) | |

## 2. New properties
| Property | Meaning |
|---|---|
| `b/start-<n>` | engine start selector 0 GND/GRD (springs back itself), 1 OFF or AUTO, 2 CONT, 3 FLT; ignition L/BOTH/R is `b/x/ign` (-1, 0, 1): igniter 1 hangs on the main AC bus, igniter 2 on the standby bus |
| `b/autobrake` | selector position, names in `fdm.json` systems.boeing.autobrake (737: RTO OFF 1 2 3 MAX) |
| `b/recall` | press the system annunciator (737, 727); `warn/ack` MASTER CAUTION / fire warning cap |
| `eicas/cancel`, `eicas/recall` | message screens of 747, 757, 767, 777, 787 |
| `controls/horn-cutout`, `b/alt-horn-cutout`, `b/bell-cutout` | horn and bell buttons (momentary) |
| `controls/to-config`, `b/lights-test`, `b/fire-test` | tests |
| `b/stall-warn-off`, `b/emer-lights-off` | switches |

## 3. Lamps `b/lt/<name>` 0..1 (0.35 to 0.4 = dim blue), numbered from 1
sp-flt-cont sp-irs sp-fuel sp-elec sp-apu sp-ovht-det sp-anti-ice sp-hyd sp-doors sp-eng sp-overhead sp-air-cond · master-caution master-warning fire-warn wheel-well fire-apu fire-eng-n cargo-fire-fwd cargo-fire-aft cargo-bottle bottle-1/2 bottle-apu · ap-disc at-disc to-config cabin-alt below-gs pull-up windshear stab-out-of-trim autobrake-disarm antiskid-inop yaw-damper speedbrake-armed speedbrake-ext speedbrake-dna le-transit le-ext le-full flap-load-relief · gear-nose-green gear-left-green gear-right-green gear-nose-red gear-left-red gear-right-red gear-doors · fuel-ctl-fire-n start-valve-n reverser-n rev-unlocked-n rev-green-n eng-control-n eng-valve-n spar-valve-n fuel-filter-n oil-press-n oil-qty-n cowl-ai-n cowl-valve-n bleed-trip-n bleed-off-n eng-hyd-n · drive-n gen-off-n source-off-1/2 xfr-bus-off-1/2 bus-off-1/2 standby-pwr-off bat-discharge tr-unit elec ground-power apu-gen-off apu-fault apu-oil apu-maint · pack-1/2 pack-off-1/2 duct-ovht-1/2 wing-valve-1/2 ram-door-1/2 window-heat-1/2 probe-1/2 trim-air-off dual-bleed press-auto-fail press-offsched off-sched press-altn press-manual equip-supply equip-exhaust equip-cooling · fuel-l-fwd fuel-l-aft fuel-r-fwd fuel-r-aft fuel-ctr-l fuel-ctr-r xfeed-valve fuel-low fuel-imbal · hyd-low-n hyd-elec-n hyd-qty-n fc-low-n hyd-ovht-n feel-diff speed-trim-fail mach-trim-fail autoslat-fail stby-rud · irs-align-1/2 irs-fault-1/2 irs-dc-1/2 · emer-exit pass-oxy door-entry door-cargo rat-pressure rat-unlocked altn-flaps alt-alert brake-press brake-temp gpws-inop. Not listed but wanted: tell the main session, or derive it in the cockpit file from an existing property with `min`/`max`.

## 4. Screens
Suite names: `b737ng`, `b747`, `b757`, `b777`, `b787`, `b727`; code `src/avionics/boeing/`. Identifiers of the 737 (material of the glass in the cockpit model = `screen_<id>`, as in the A330 kit):
| id | pixels | what |
|---|---|---|
| `DU_OL`, `DU_IL`, `DU_UP`, `DU_LO`, `DU_IR`, `DU_OR` | 1024x1024 | the six square display units: captain PFD, captain ND, engine primary (upper), engine secondary / systems (lower), first officer ND, PFD |
| `ISFD` | 512x512 | standby instrument |
| `CDU_1`, `CDU_2` | 960x768 | screens of the two control display units |
| `MCP` | 1536x128 | all windows of the mode control panel side by side: COURSE, IAS/MACH, HEADING, ALTITUDE, VERT SPEED, COURSE (six fields of 256x128) |
| `CLOCK_L`, `CLOCK_R` | 256x256 | clocks |
| `RAD_1`..`RAD_4` | 768x192 | radio panels: VHF COMM L, VHF COMM R, VHF NAV L, VHF NAV R (active and standby frequency) |
| `XPDR` | 384x128 | transponder code |
| `OVH_PRESS` | 512x256 | FLT ALT (upper half) and LAND ALT (lower half) windows |
| `OVH_ELEC` | 512x256 | electrical meter panel, two lines |
| `IRS` | 768x192 | inertial display unit |
Mode texts: `ap/ann/thrust`, `lat`, `vert` (green), `lat-armed`, `vert-armed` (white, small), `status`; `<name>-t` = seconds since a change (frame for 10 s); `ap/ann/land` 3, 2, -1, 0. Speeds: `spd/v1 vr v2 vref man up spd/man-<notch> spd/shaker spd/vmax spd/vls spd/target-kt`, `surf/flap-detent`, `cfg/flap-names`. Thrust: `eng/<n>/n1 n2 egt-c ff-kgph oil-psi oil-c oil-qty vib`, limits `eng/n1-to`, `ap/thr-limit` (0 TO, 1 CLB/CRZ, 2 G/A, 3 CON). Message screens: `ecam/line/0..19` = `RED|`, `AMBER|`, `ADVISORY|`, `WHITE|` + text.

### 777-300ER (suite `b777`)
| id | pixels | what |
|---|---|---|
| `DU_OL`, `DU_IL`, `DU_UP`, `DU_LO`, `DU_IR`, `DU_OR` | 1024x1024 | captain PFD, captain ND/MFD, EICAS, lower MFD (between the CDUs), first officer ND/MFD, PFD |
| `ISFD` | 512x512 | one combined standby instrument (option of newer aircraft; the older ones have three) |
| `CDU_1`, `CDU_2`, `CDU_3` | 960x768 | left, right, centre control display unit, each with pages of its own |
| `MCP` | 1536x128 | four fields of 384x128: IAS/MACH, HDG/TRK, V/S FPA, ALTITUDE |
| `CLOCK_L`, `CLOCK_R` | 256x256 | clocks |
| `RAD_1`..`RAD_3` | 768x192 | radio tuning panels left, centre, right (active and standby) |
| `XPDR` | 384x128 | transponder code |
### 787-9 (suite `b787`)
| id | pixels | what |
|---|---|---|
| `DU_OL`, `DU_IL`, `DU_LO`, `DU_IR`, `DU_OR` | 1920x1200 | five wide displays: PFD with mini map and AUX; MFD of two halves; lower MFD of two halves (CDU pages here or on an inboard half); EICAS on the inner half of an inboard display |
| `HUD_L`, `HUD_R` | as the head-up display of the A350 | two head-up displays |
| `ISFD` | 512x512 | standby instrument |
| `MCP` | 1536x128 | four fields as on the 777 |
| `TCP_1`..`TCP_3` | 640x480 | tuning and control panels |
| `EFB_1`, `EFB_2` | 1024x768 | side displays |
| `CLOCK_L`, `CLOCK_R` | not there: time is in the AUX part of the PFD | |
### 747-400 (suite `b747`)
As the 777 with `DU_OL`, `DU_IL`, `DU_UP` (EICAS), `DU_LO` (secondary EICAS), `DU_IR`, `DU_OR` 1024x1024; standby `STBY_ATT`, `STBY_ASI`, `STBY_ALT` are mechanical needles of the cockpit model unless `ISFD` is there; `CDU_1..3`; `MCP` four fields; `CLOCK_L/R`; `RAD_1..3`; `XPDR`; `OVH_PRESS` 512x128 (landing altitude); fuel quantities are on the EICAS.
### 757-200 and 767-300ER (suite `b757`)
`ADI_L`, `ADI_R` 960x768 (5:4), `HSI_L`, `HSI_R` 960x960 (square) (EADI, EHSI; the glass is small, the pixels are for sharp letters), `DU_UP`, `DU_LO` 1024x768 (EICAS), `CDU_1`, `CDU_2` 960x768, `MCP` 1536x128 four fields, `SEI` 256x384 (standby engine indicator), `CLOCK_L/R` 256x256, `RAD_1..5` 768x192, `XPDR` 384x128, `OVH_FUEL` 512x256 (fuel quantities), `OVH_PRESS` 512x128, `IRS` 768x192 (inertial display unit); `ISFD` 512x512 if the flight deck has one; speed, altitude, vertical speed, RMI are mechanical instruments of the cockpit model (needles bound to properties).
### 727-200 (suite `b727`)
Everything mechanical (needles, drums, flags of the cockpit model); small screens only for radio and transponder windows: `RAD_1`, `RAD_2` (VHF 1, 2), `RAD_3`, `RAD_4` (NAV 1, 2) 768x192, `XPDR` 384x128, `DME_L`, `DME_R` 384x128. `CDU_1`, `CDU_2` 960x768 only for the tablet, or for a unit fitted later.

## 5. CDU keys
Same scheme as the Airbus MCDU, so that the picture of the unit on the tablet, scripts (`mkeys N KEY ...`) and clicks use one name: property `mcdu/<1,2,3>/key/<NAME>`, action `push` (1 = pressed, the screens set it back to 0). 1 = captain (left), 2 = first officer (right), 3 = centre (747, 777).
| Keys | NAME |
|---|---|
| Line select keys, from the top | `L1`..`L6`, `R1`..`R6` |
| INIT REF, RTE, CLB, CRZ, DES | `INITREF`, `RTE`, `CLB`, `CRZ`, `DES` |
| MENU, LEGS, DEP ARR, HOLD, PROG, EXEC | `MENU`, `LEGS`, `DEPARR`, `HOLD`, `PROG`, `EXEC` |
| N1 LIMIT, FIX, PREV PAGE, NEXT PAGE | `N1LIMIT`, `FIX`, `PREV`, `NEXT` |
| other types | `THRLIM` (747, 757), `VNAV` (747, 777, 787), `DIRINTC` (757, 767), `FMCCOMM`, `ATC`, `NAVRAD`, `ALTN` |
| letters, digits | `A`..`Z`, `0`..`9` |
| . / SP DEL +/- CLR | `DOT`, `SLASH`, `SP`, `DEL`, `PLUSMINUS`, `CLR` |
| brightness (knob or BRT/DIM key) | `mcdu/<n>/bright` 0..1 (drag, step .05), or keys `BRT`, `DIM` |
Lamps 0..1, written by the screens: `b/lt/cdu-exec-<n>` (bar above EXEC, white), `cdu-call-<n>` (white), `cdu-fail-<n>` (amber), `cdu-msg-<n>` (white), `cdu-ofst-<n>` (white); on the front panel `b/lt/fmc-alert` (amber FMC P/RST light, both sides; press = `b/fwd/fmc-reset`, momentary).
Screen text for tests: `mcdu/<n>/line/<0..13>` (24 attribute letters + 24 characters, as the A330). Letters: w g c a m = white green cyan amber magenta, capital = large, r = shaded (MOD, a value not executed yet); the characters `#` = box to fill in, `` ` `` = degree sign.

## 6. EFIS panels and the other knobs of the screens
`<s>` = `l` (captain) or `r` (first officer). "Default" = must be in `property_defaults` of the cockpit file when it is not 0 (the screens assume the same value while a property does not exist). Actions as in `aircraft/a330-300/cockpit/cockpit.json`.
### EFIS control panel (one per pilot)
| Control | Property | Numbers |
|---|---|---|
| MINS outer ring RADIO/BARO | `b/efis/<s>/mins-ref` | 0 RADIO, 1 BARO |
| MINS middle knob | `b/efis/<s>/mins` | drag, feet, step 10 (range -10..15000; 0 or below = nothing shown). The screens copy the captain's value to `fms/radio-min-ft` / `fms/baro-min-ft` |
| MINS press RST | `b/efis/<s>/mins-rst` | push |
| FPV, MTRS buttons | `b/efis/<s>/fpv`, `b/efis/<s>/mtrs` | toggle |
| BARO outer ring IN/HPA | `controls/baro-inhg` | 0 HPA, 1 IN (one unit for both sides) |
| BARO middle knob | `controls/baro-hpa` | drag, step 1, range 940..1060, `push` = `controls/efis-<s>-std` |
| BARO press STD | `controls/efis-<s>-std` | toggle; while STD is on the knob presets the value below it |
| VOR1/ADF1, VOR2/ADF2 levers | `controls/efis-<s>-brg1`, `-brg2` | 1 VOR (up), 0 OFF, -1 ADF (down) |
| Mode selector | `controls/efis-<s>-mode` | APP 0, VOR 1, MAP 3, PLN 4 (2 = MAP centred, if a script asks for it). Default 3 |
| Mode press CTR | `b/efis/<s>/ctr` | toggle |
| Range selector | `controls/efis-<s>-range` | the miles themselves: 5 10 20 40 80 160 320 640. Default 20 / 40 |
| Range press TFC | `controls/efis-<s>-traf` | toggle. Default 1 |
| WXR STA WPT ARPT DATA POS TERR | `controls/efis-<s>-wx`, `-vord`, `-wpt`, `-arpt`, `-data`, `-pos`, `-terr` | toggle; WXR and TERR exclude each other (the screens switch the other one off) |
### Front panel
| Control | Property | Numbers |
|---|---|---|
| MAIN PANEL DUs, captain, first officer | `b/du/main-l`, `b/du/main-r` | from the left. Captain: 0 OUTBD PFD, 1 NORM, 2 INBD ENG PRI, 3 INBD PFD, 4 INBD MFD; first officer: 0 INBD MFD, 1 INBD PFD, 2 INBD ENG PRI, 3 NORM, 4 OUTBD PFD. Default 1 / 3 |
| LOWER DU, captain, first officer | `b/du/lower-l`, `b/du/lower-r` | 0 ENG PRI, 1 NORM, 2 ND. Default 1. The knob moved last wins |
| MFD ENG, SYS (and C/R of the 737 with checklist) | `b/mfd/eng`, `b/mfd/sys` | push; a second press blanks the lower unit |
| N1 SET outer, inner | `b/eng/n1-set`, `b/eng/n1-man` | 0 "2", 1 "1", 2 AUTO, 3 BOTH (default 2); inner drag, percent, step .5, range 60..104 |
| SPD REF outer, inner | `b/eng/spd-ref`, `b/eng/spd-ref-val` | 0 AUTO, 1 V1, 2 VR, 3 WT, 4 VREF, 5 white bug, 6 SET; inner drag, step 1, a counter without range |
| FUEL FLOW RESET / RATE / USED | `b/eng/ff` | -1 RESET, 0 RATE, 1 USED, springs back to 0 (`momentary`) |
| Brightness: captain outboard, inboard, first officer outboard, inboard, upper, lower | `controls/pfd-brightness-l`, `nd-brightness-l`, `pfd-brightness-r`, `nd-brightness-r`, `controls/ewd-brightness`, `controls/sd-brightness` | 0..1, default .85 / .8; windows of the MCP `controls/light-fcu` .8 |
| Standby instrument | `b/isfd/app` (inc), `b/isfd/hpin` (inc), `b/isfd/rst` (push), `b/isfd/plus`, `b/isfd/minus` (inc, brightness), baro knob `b/isfd/baro` (drag, hPa, step 1, range 940..1060) with press `b/isfd/std` (toggle) | the setting follows the captain's knob until it is turned itself |
| CLOCK button on the glareshield, CHR on the clock | `controls/chrono-<s>` | inc: start, stop, zero |
| Clock TIME/DATE | `b/clock/<s>/time` | inc: UTC time, UTC date, manual time, manual date |
| Clock ET | `b/clock/<s>/et` | -1 RESET (springs to 0), 0 HLD, 1 RUN. Default 1 |
| Clock + and - | `b/clock/<s>/plus`, `minus` | inc: hour of the manual time |
### Overhead
| Control | Property | Numbers |
|---|---|---|
| VHF NAV, IRS, FMC, DISPLAYS SOURCE, CONTROL PANEL | `b/sw/vhf-nav`, `b/sw/irs`, `b/sw/fmc`, `b/sw/dspl-source`, `b/sw/dspl-ctl` | 0 BOTH (ALL) ON 1 / L, 1 NORMAL (AUTO), 2 BOTH (ALL) ON 2 / R. Default 1 |
| IRS display: DSPL SEL, SYS DSPL, brightness | `b/irs/dspl`, `b/irs/sys`, `b/irs/bright` | 0 TEST 1 TK/GS 2 PPOS 3 WIND 4 HDG/STS (default 2); 0 L, 1 R; 0..1 (default .8) |
| IRS keyboard | `b/irs/key` | set (like `controls/xpdr-key`): 0..9, 10 ENT, 11 CLR (2 = N, 4 = W, 6 = E, 8 = S, 5 = H) |
| Electrical meter DC, AC selector, MAINT | `b/elec/dc`, `b/elec/ac`, `b/elec/maint` | DC 0 STBY PWR 1 BAT BUS 2 BAT 3 TR1 4 TR2 5 TR3 6 TEST (default 2); AC 0 STBY PWR 1 GRD PWR 2 GEN1 3 APU GEN 4 GEN2 5 INV 6 TEST (default 2); push |
| FLT ALT knob | `b/press/flt-alt-ft` | drag, step 500, range -1000..42000; 0 = the window shows the cruise altitude of the FMC |
| LAND ALT knob | `controls/ldg-elev-ft` | drag, step 50, range -1000..14000, sets `controls/ovhd/ldg-elev-man` 1 as in the A330 cockpit; before that the window shows the destination |
### Pedestal
| Control | Property | Numbers |
|---|---|---|
| VHF COMM L (RAD_1), COMM R (RAD_2): outer, inner knob, transfer | `controls/rmp<1,2>-tune-mhz`, `controls/rmp<1,2>-tune-khz`, `controls/rmp<1,2>-xfr` | drag step 1; inc. Needs `cfg/rmp-classic` 1. The left panel tunes VHF 1, the right one VHF 2 |
| VHF NAV L (RAD_3), NAV R (RAD_4) | `b/nav/<l,r>/tune-mhz`, `b/nav/<l,r>/tune-khz`, `b/nav/<l,r>/xfr`, `b/nav/<l,r>/test` | drag step 1; inc; push |
| Transponder: selector, ATC 1/2, IDENT | `controls/tcas-mode`, `controls/xpdr-sys`, `controls/surv-ident` | 0 STBY, 1 ALT RPTG OFF, 2 TA ONLY (also XPNDR), 3 TA/RA (default 3); 1/2; toggle |
| Transponder code: four digits | `b/xpdr/d1`..`b/xpdr/d4` (drag step 1, range 0..7) or keys `controls/xpdr-key` 0..7, 10 CLR | both work |
| Weather radar | `controls/wxr-mode` 0 WX 1 WX/TURB 2 MAP, `controls/wxr-gain`, `controls/wxr-tilt` -1..1 | as in the A330 cockpit |
| Audio panels | `controls/rmp<1,2>-...` | as in the A330 cockpit |
### 777-300ER: glareshield, front panel, pedestal (suite `b777`; the 787 and 747 will use the same names where they have the same key)
Everything not listed here is as in the tables above (EFIS panels, clocks, standby instrument, brightness). `<s>` = `l`, `r`.
| Control | Property | Numbers |
|---|---|---|
| EFIS panel: mode, range, CTR, TFC, MINS, BARO, bearing levers, FPV, MTRS, seven map keys | as on the 737 (table "EFIS control panel") | levers are VOR L / OFF / ADF L and VOR R / OFF / ADF R; range 10 20 40 80 160 320 640 (default 20 / 40); property_defaults: `controls/efis-<s>-mode` 3, `controls/efis-<s>-traf` 1, `b/efis/<s>/mins-ref` 1 |
| **Display select panel**: where the page goes, L INBD / LWR CTR / R INBD | `b/dsp/sel-l`, `b/dsp/sel-c`, `b/dsp/sel-r` | push. Lamps `b/lt/dsp-sel-l`, `-c`, `-r` (one is on, at first C). A page shows on an inboard unit only while its selector stands on MFD |
| page keys ENG STAT ELEC HYD FUEL AIR DOOR GEAR FCTL CAM CHKL COMM NAV | `b/dsp/eng`, `stat`, `elec`, `hyd`, `fuel`, `air`, `door`, `gear`, `fctl`, `cam`, `chkl`, `comm`, `nav` | push; the same key again blanks the unit. No lamps |
| CANC/RCL | `b/dsp/canc-rcl` | push. The screens turn it into `eicas/cancel` or, when nothing is left to cancel, `eicas/recall` |
| Shown page (for lamps and scripts; written by the screens) | `b/mfd/l`, `b/mfd/c`, `b/mfd/r` | 0 blank, 1 ENG 2 STAT 3 ELEC 4 HYD 5 FUEL 6 AIR 7 DOOR 8 GEAR 9 FCTL 10 CAM 11 CHKL 12 COMM 13 NAV |
| Inboard display selector, captain and first officer | `b/du/inbd-l`, `b/du/inbd-r` | from the left 0 EICAS, 1 NAV, 2 MFD, 3 PFD. Default 1 |
| Heading reference NORM / TRUE | `controls/true-mag` | 0 NORM, 1 TRUE (existing property) |
| FMC selector L / AUTO / R | `b/sw/fmc` | 0 L, 1 AUTO, 2 R. Default 1 |
| Source switches of each pilot: NAV, DSPL CTRL, AIR DATA/ATT | `b/sw/nav-<s>`, `b/sw/dspl-<s>`, `b/sw/adata-<s>` | NAV: 0 own FMC, 1 other FMC, 2 CDU; the others 0 normal, 1 alternate. Default 0 |
| Centre display control source | `b/sw/dspl-c` | 0 NORM, 1 ALTN |
| Datalink keys on the glareshield ACCEPT / CANCEL / REJECT (both sides) | `b/atc/accept`, `b/atc/cancel`, `b/atc/reject` | push |
| CLOCK button on the glareshield | `controls/chrono-<s>` | inc |
| Master warning / caution reset | `warn/ack` | push; lamps `b/lt/master-warning`, `b/lt/master-caution` |
| **Mode control panel** | windows `MCP`: IAS/MACH, HDG/TRK, V/S FPA, ALTITUDE | |
| A/P left, right · F/D left, right · DISENGAGE bar | `ap/cmd/b-cmd-a`, `ap/cmd/b-cmd-b` · `controls/fd-1`, `controls/fd-2` · `controls/ap-disengage-bar` | push · toggle, default 1 · toggle; lamps `ap/b/cmd-a`, `ap/b/cmd-b` |
| A/T ARM L and R | `controls/at-arm` (both switches show the same) | toggle, default 1 |
| A/T, CLB/CON, IAS/MACH, LNAV, VNAV, FLCH | `ap/cmd/b-at`, `b-n1`, `b-co`, `b-lnav`, `b-vnav`, `b-lvlchg` | push; lamps `ap/b/speed` (A/T), `lnav`, `vnav`, `lvlchg` |
| Speed knob, press | `ap/target-spd-kt`, `ap/cmd/b-spdintv` | drag, step 1 |
| HDG/TRK and V/S-FPA switches | `ap/trk-fpa` | toggle; the simulator has one reference for both, so both keys change both |
| Heading knob, press SEL, bank ring, HOLD | `ap/target-hdg-deg`, `ap/cmd/b-hdgsel`, `controls/bank-limit`, `ap/cmd/b-hdghold` | lamp of HOLD `ap/b/hdghold` |
| V/S wheel, VS/FPA key | `ap/target-vs-fpm` (step 100) and, while `ap/trk-fpa` is 1, `ap/target-fpa-deg` (step .1); `ap/cmd/b-vs` | lamp `ap/b/vs` |
| ALT knob, press, ring AUTO/1000 | `ap/target-alt-ft`, `ap/cmd/b-altintv`, `b/mcp/alt-1000` | drag, step 100 or 1000; 0 AUTO, 1 1000 |
| ALT HOLD, LOC, APP | `ap/cmd/b-althold`, `b-vorloc`, `b-app` | lamps `ap/b/althold`, `vorloc`, `app` |
| **Pedestal**: third CDU | `mcdu/3/key/<NAME>`, `mcdu/3/bright` | keys of the 777: `INITREF RTE DEPARR ALTN VNAV FIX LEGS HOLD FMCCOMM PROG EXEC MENU NAVRAD PREV NEXT`, letters, digits, `DOT SLASH SP DEL PLUSMINUS CLR`, line keys. The left and right unit have the same ones (no `N1LIMIT CLB CRZ DES`) |
| Radio tuning panels 1 left, 2 centre, 3 right (screens `RAD_1`..`RAD_3`) | `b/com/<1..3>/vhf-l`, `vhf-c`, `vhf-r`, `hf-l`, `hf-r`, `am` (push), `b/com/<n>/off` (toggle), `b/com/<n>/mhz`, `khz` (drag, step 1), `b/com/<n>/xfr` (push), `b/com/<n>/sens` (drag 0..1) | which radio is chosen: `b/com/<n>/sel` 0 VHF L 1 VHF C 2 VHF R 3 HF L 4 HF R (key lamp = value); offside light `b/lt/com-offside-<n>` |
| Audio panels | microphone keys VHF L, C, R `controls/rmp<1,2>-lsk1`, `-lsk2`, `-lsk3` (inc); the rest `controls/rmp<1,2>-...` as on the 737 | chosen: `com/rmp<n>/row` 0..2 |
| Transponder, TCAS, weather radar | as on the 737 | |
| Cursor control pads, left and right | `b/ccd/<s>/move` (drag, step 1, a counter), `b/ccd/<s>/sel` (push); location keys `b/ccd/<s>/loc-l`, `loc-c`, `loc-r` (push) | moves the frame on the checklist or COMM page and presses the line. A click on the glass of `DU_IL`, `DU_LO`, `DU_IR` does the same directly |
| Checklist switch on the yoke (option) | `b/ecl/yoke` | push: ticks the current line |
| Voice recorder, printer, door lock | `b/x/...` | no screen |
Added by the flight deck of the 777 (the names without `b/x/` work in the flight model since 26 December; the 787 uses the same ones):
| Control | Property | Numbers |
|---|---|---|
| Hydraulic centre system: C1 ELEC, C2 ELEC primary pumps, C1 AIR, C2 AIR demand pumps | `controls/ovhd/hyd-y-elec-off` (C1), `b/hyd/c2-elec-off`, `b/hyd/c1-air`, `b/hyd/c2-air` | 1 = OFF; demand pumps 0 OFF, 1 AUTO (default), 2 ON. The 787 has C1 and C2 only. Running: `sys/hyd/c1-run`, `c2-run`, `c1-air-run`, `c2-air-run` |
| 757 and 767, centre system | the same names; the 767 has one air pump (`b/hyd/c1-air`, lamp `b/lt/hyd-c1-air`), the 757 none | `sys/hyd/c1-run`, `c2-run`, `c1-air-run` tell which pump runs |
| 757: PTU | `b/hyd/ptu`, lamp `b/lt/hyd-ptu` | toggle; the right system drives a pump of the left one |
| Flight computers (777, 787) | `b/x/pfc-disc` | 1 = direct mode, message PRI FLIGHT COMPUTERS |
| Thrust asymmetry compensation (777) | `b/x/tac-off` | 1 = the rudder no longer follows the difference in thrust |
| Second trim motor | `b/x/stab-cutout-3` (747), `-l` (757, 767), `-r` (777, 787) beside `controls/stab-cutout` | one motor left: half speed, `b/x/stab-trim-slow` 1 |
| Second yaw damper | `b/x/yaw-damper-lwr-off` (747), `b/x/yaw-damper-r-off` (757, 767) | each damper has half of the authority |
| Shutoff valves of the flight controls | `b/x/fc-valve-<wing,tail>-<1..4 or l,c,r>-off` | that system no longer moves ailerons and spoilers, or elevators and rudder |
| 747: alternate gear, wing legs | `b/x/altn-gear-wing` | `controls/gear-gravity` is nose and body gear there |
| 757, 767: reserve brakes and steering | `b/x/reserve-brakes` | with electric power brakes and steering work without the right system |
| Valve lamps | `b/x/xfeed-fault*`, `nac-valve-*`, `eng-ai-valve-*`, `wing-valve`, `isln-valve*`, `apu-valve` | lit about two seconds while the valve moves |
| 737 tests | `b/x/ovht-test` (lamps `b/lt/wing-body-ovht-1`, `-2` after 5 s), `b/x/window-heat-test` (1: `b/lt/window-ovht-*`, -1: ON lamps), `b/x/tat-test` (temperature rises on the ground) | hold |
| L ELEC, R ELEC demand pumps | `controls/ovhd/hyd-g-elec-off` / `-on`, `controls/ovhd/hyd-b-elec-off` / `-on` | AUTO = both 0 |
| Anti-ice WING, L ENGINE, R ENGINE | `controls/anti-ice-wing`, `-eng`, `-eng2` | 0 OFF, .25 AUTO (default), 1 ON; at .25 it works by itself in icing (`sys/ice/auto-on` 1) |
| ADIRU | `controls/ir-1` | one switch for the unit; defaults of `controls/ir-2`, `-3` = 1; all three units follow it on the 777 (`systems.irs` 1; 737 and 787: 2, the third unit follows the first) |
| Stabiliser cutout C, R | `controls/stab-cutout`, `b/x/stab-cutout-r` | 1 = cut out |
| Outflow valves FWD, AFT: AUTO/MAN keys, OPEN/CLOSE switches | `controls/ovhd/cab-vs-man`, `controls/ovhd/cab-vs` | both pairs act on the one valve of the simulator |
| Fuel jettison ARM, nozzle L, R, FUEL TO REMAIN | `controls/ovhd/jett-arm`, `controls/ovhd/jett-active`, `b/fuel/remain-kg` | both nozzles together; stops at `b/fuel/remain-kg` |
| Evacuation COMMAND, horn shutoff | `controls/ovhd/evac`, `controls/ovhd/horn-off` | |
| Yoke, engine, light and test switches without counterpart | `b/x/tac-off`, `pfc-disc`, `ext-power-2`, `backup-gen-1/2-off`, `autostart-off`, `isln-l/r`, `fire-ovrd-l/r`, `gear-lock-ovrd`, `equip-cool-ovrd`, `gasper-off`, `recirc-lwr-off`, `air-cond-reset`, `storm-lt`, `master-bright`, `master-bright-on`, `washer-l/r`, `window-heat-ls-off`, `window-heat-rs-off`, `fc-valve-<wing,tail>-<l,c,r>-off`, `eec-maint-1/2`, `apu-maint`, `towing-power`, `temp-bulk`, `evac-test`, `cargo-disch`, `shoulder-heat-l/r`, `windshield-air-l/r`, `printer-feed/reset/cut/test`; `controls/rmp<1,2>-nav-sel`, `controls/rmp<1,2>-tx-sat1`, `-tx-sat2`, `controls/light-map-obs` | 1 = the unusual position, 0 = normal |
| Defaults of the cockpit | `b/com/<1..3>/sel` 0, 1, 2; `b/start-<n>` 1 (NORM) | |

Lamps written by the screens: `b/lt/dsp-sel-l|c|r`, `b/lt/cdu-*-<1..3>`, `b/lt/com-offside-<1..3>`. EICAS messages are drawn from `ecam/line/<k>`; the STATUS cue is `b/status-cue`.
**737, please rebind:** the knobs and transfer keys of `RAD_1` and `RAD_2` should be `b/com/1/mhz`, `khz`, `xfr` and `b/com/2/mhz`, `khz`, `xfr` instead of `controls/rmp<1,2>-tune-...` and `-xfr`: then the panel always tunes its own radio, whatever the microphone key says (the old names still work and follow the microphone key).
Done on 26 December: the 737 cockpit uses the `b/com/...` names.

### 787-9: glareshield, front panel, pedestal, head-up displays (suite `b787`)
Everything not listed here is as on the 777 (mode control panel, EFIS panels, source switches, FMC selector, data link keys, transponder, clocks are on the screens). `<s>` = `l`, `r`.

Screens: `DU_OL`, `DU_IL`, `DU_LO`, `DU_IR`, `DU_OR` 1920x1200; `HUD_L`, `HUD_R` 1600x1200 with transparent ground; `ISFD` 512x512; `MCP` 1536x128 (four windows as on the 777); `TCP_1` left, `TCP_2` right, `TCP_3` centre 640x480; `EFB_1`, `EFB_2` 1280x960 (4:3, sharper than 1024x768). The outboard units show the auxiliary field on the outer third and the primary flight display inside; the first officer's side is mirrored. Every inboard and lower unit has two halves.
| Control | Property | Numbers |
|---|---|---|
| Page of the six halves (written by the screens; also start values) | `b/mfd/1`..`b/mfd/6` | 1 left inboard outer, 2 left inboard inner, 3 lower left, 4 lower right, 5 right inboard inner, 6 right inboard outer. 2 STAT 3 ELEC 4 HYD 5 FUEL 6 AIR 7 DOOR 8 GEAR 9 FCTL, 11 CHKL, 12 COMM, 13 ND, 14 EICAS, 15 CDU, 16 INFO (airport map). Start 13 14 15 15 13 13. Two ND halves on one unit become one wide map |
| **Display select panel** of each pilot, where the page goes: L/R INBD, LWR | `b/dsp/<s>/inbd`, `b/dsp/<s>/lwr` | push; the same key again = the other half. Lamps `b/lt/dsp-<s>-inbd`, `b/lt/dsp-<s>-lwr`; chosen half `b/dsp/<s>/half` 1..6 |
| page keys SYS, CDU, INFO, CHKL, COMM, ND | `b/dsp/<s>/sys`, `cdu`, `info`, `chkl`, `comm`, `nd` | push; SYS again = next system page; ND again = full width and back |
| ENG, EICAS (to the own side) | `b/dsp/<s>/eng`, `b/dsp/<s>/eicas` | push; ENG shows or hides the secondary engine data (`b/eicas/second`) |
| CANC/RCL | `b/dsp/canc-rcl` | push, as on the 777 |
| Cursor pads | `b/ccd/<s>/move` (drag, step 1), `b/ccd/<s>/sel`, `loc-l`, `loc-c`, `loc-r` (push) | the frame walks over the tabs, keys and lines of the half it stands on; a click on the glass does the same directly |
| Two multifunction keypads | `mcdu/1/key/<NAME>`, `mcdu/2/key/<NAME>` | names as on the 777 CDU; the CDU pages stand on the halves (1..3 = unit 1, 4..6 = unit 2) and their line and page keys can be touched |
| Tuning panels 1 left, 2 right, 3 centre | `b/tcp/<n>/key/<L1..L4,R1..R4,VHF,HF,XPDR,WXR,NAV,MENU,0..9,DOT,CLR>` (push), `b/tcp/<n>/bright` (drag 0..1) | shown page `b/tcp/<n>/page` 0 VHF 1 HF 2 XPDR 3 WXR 4 NAV 5 MENU. Needs `cfg/rmp-classic` 1 |
| Flight bags | a touch on `EFB_1/2`; `b/efb/off-<s>` (toggle) | page `controls/ois-l-page`, `controls/ois-r-page` |
| Control columns out of the way (setting *Control columns* / *Yokes*, Shift+Y) | `ui/yoke-away` | 1 = `Column_l`, `Column_r` and everything on them are not drawn (`Model.mm`, needs these node names); the controls work as before |
| Head-up displays: brightness, stowed, declutter | `controls/hud-brightness` (drag 0..1), `controls/hud-stow-<s>`, `controls/hud-declutter` (toggle) | picture on the glass as in the A350: middle of the picture 8 % above centre = straight ahead (boresight at 42 % of the height), width = `hud/fov-deg` (35) |
| Brightness | outboard `controls/pfd-brightness-<s>`, inboard `controls/nd-brightness-<s>`, lower `controls/sd-brightness`, windows of the glareshield `controls/light-fcu` | drag 0..1 |
| Names on the auxiliary field (option) | `cfg/tail-number`, `cfg/selcal` (texts) | without them invented ones |

Added by the flight deck of the 787 (overhead and stand, everything else as on the 777):
| Control | Property | Numbers |
|---|---|---|
| GEN CTRL L1, L2, R1, R2; DRIVE DISC below them | `controls/ovhd/gen-1a-off`, `gen-1b-off`, `gen-2a-off`, `gen-2b-off`; `controls/ovhd/drive-1a-disc`, `drive-1b-disc`, `drive-2a-disc`, `drive-2b-disc` | toggle. Lamps `b/lt/gen-off-<1..4>`, `b/lt/drive-<1..4>`. `fdm.json` has no entry `generators` for this reason (removed on 26 December). Page ELEC and the status messages read `sys/elec/gen-`, `drive-`, `load-`, `gen-…-fault` with `1a`..`2b`; `gen-1` and `gen-2` are sums, `load-1`, `load-2`, `drive-1`, `drive-2` do not exist on the 787 |
| APU GEN L, R; second and third ground power | `controls/ovhd/apu-gen-off`, `b/x/apu-gen-2-off`; `controls/ext-power`, `b/x/ext-power-2`, `b/x/ext-power-3` | the simulator has one of each |
| Hydraulic pumps | L, R ENG and L, R ELEC as on the 777; `controls/ovhd/hyd-y-elec-off` (C1), `b/hyd/c2-elec-off` (C2) | FAULT lamps of C1, C2 from `sys/hyd/c1-run`, `c2-run` |
| IRS L, R | `controls/ir-1`, `controls/ir-2` | default 1 |
| Fuel CROSSFEED, BALANCE | `controls/fuel-xfeed`, `b/x/fuel-balance` | one crossfeed valve; BALANCE pumps 0.9 kg/s (E) from the fuller to the emptier main tank and switches itself off |
| EQUIP COOLING FWD, AFT; VENTILATION | `b/x/equip-cool-fwd-ovrd`, `b/x/equip-cool-aft-ovrd`; `b/x/ventilation-off` | |
| Flap lever | `controls/flaps` | 0..9 = UP 1 5 10 15 17 18 20 25 30 |

### 747-400: glareshield, front panel, pedestal, overhead (suite `b747`)
Everything not listed here is as on the 777 (EFIS panels, clocks, FMC selector, source switches, heading reference, datalink keys, radio tuning panels 1 left, 2 right, 3 centre, transponder, `ISFD` if the flight deck has one). `<s>` = `l`, `r`.
| Control | Property | Numbers |
|---|---|---|
| **Display select panel** ENG, STAT, ELEC, FUEL, ECS, HYD, DRS, GEAR (always for the lower unit) | `b/dsp/eng`, `stat`, `elec`, `fuel`, `air`, `hyd`, `door`, `gear` | push; the same key again blanks the lower unit. No lamps |
| CANC, RCL (two keys) | `b/dsp/canc`, `b/dsp/rcl` | push |
| Shown page of the lower unit (written by the screens) | `b/mfd/c` | 0 blank, 1 ENG 2 STAT 3 ELEC 4 HYD 5 FUEL 6 ECS 7 DRS 8 GEAR |
| Selectors of the picture tubes, both pilots: INBD CRT, LWR CRT | `b/du/inbd-<s>`, `b/du/lwr-<s>` | INBD 0 EICAS, 1 NORM, 2 PFD; LWR 0 EICAS PRI, 1 NORM, 2 ND. Default 1. While the lower unit is dark or shows something else, the engine data move to the EICAS by themselves |
| Brightness | `controls/pfd-brightness-<s>`, `controls/nd-brightness-<s>`, upper EICAS `controls/ewd-brightness`, lower unit `controls/sd-brightness`, windows `controls/light-fcu` | drag 0..1 |
| **Mode control panel**: THR, SPD | `ap/cmd/b-n1`, `ap/cmd/b-speed` | push; lamps `ap/b/n1`, `ap/b/speed` |
| LNAV, VNAV, FLCH · HDG HOLD, V/S, ALT HOLD · LOC, APP | as on the 777 | V/S wheel `ap/target-vs-fpm` only (no flight path angle: leave `ap/trk-fpa` at 0) |
| A/P ENGAGE L, C, R · DISENGAGE bar | `ap/cmd/b-cmd-a`, `b-cmd-b`, `b-cmd-c` · `controls/ap-disengage-bar` | push · toggle; lamps `ap/b/cmd-a`, `-b`, `-c` |
| Speed window IAS/MACH key (SEL), knob press | `ap/cmd/b-co`, `ap/cmd/b-spdintv` | push |
| A/T ARM (one switch) | `controls/at-arm` | toggle, default 1 |
| Three control display units | `mcdu/<1..3>/key/<NAME>` | `INITREF RTE DEPARR ATC VNAV FIX LEGS HOLD FMCCOMM PROG EXEC MENU NAVRAD PREV NEXT`, letters, digits and line keys. `ATC` and `FMCCOMM` open the same datalink page; `THRLIM` and `ALTN` work too. Letters are green (one colour), chosen text stands on a lighter ground |
| Fuel crossfeed valves 1..4 | `controls/fuel-xfeed`, `controls/ovhd/xfeed-2`, `controls/ovhd/xfeed-3`, `controls/ovhd/xfeed-b` | property_defaults 1 (normally open); the FUEL page draws them |
| Isolation valves L, R | `controls/ovhd/xbleed` | 0 closed, 1 normal: the ECS page draws both open |
| Landing altitude (window `OVH_PRESS`, 512x128) | as on the 777 (`sys/press/ldg-elev-ft`, `sys/press/ldg-man`) | |
| Bus ties | `b/elec/tie-<1..4>-off` | 1 = ISLN: the bus lives on its own generator and feeds no other |
| APU generator 2, ground power 2 | `b/elec/apu-gen-2-off`, `b/x/ext-power-2` | 1 = OFF (half the power of the APU); 1 = ON, not read |
| Fuel transfer MAIN 1 & 4, RESERVE 2 & 3 | `b/fuel/xfr-1-4`, `b/fuel/xfr-res` | 1 = ON: gravity transfer into MAIN 2 and 3 (estimates: 2 and 2.5 kg/s, 3.2 t stay in MAIN 1 and 4) |
| 747 stabiliser tank pumps | `b/fuel/stab-l-off`, `b/fuel/stab-r-off` | 1 = off: one pump carries half, none nothing |
| STORM light switch (747, 757, 767, 777, 787) | `b/lights-storm` | 1 = dome and flood lights full |
| Map light of the observer | `controls/light-map-obs` | 0..1, lamp `cockpit/map-obs` |
| Standby horizon: ILS bars; standby altimeter: its own setting | `b/stby/ils`; `b/stby/baro-d` | 0 OFF, 2 ILS; hPa difference to `controls/baro-hpa` (both work in the model of the instrument) |
Hydraulic system 4 and the middle pack: `sys/hyd/4-psi`, `4-qty`, `elec-pump-4`, `4-elec-fault`, `4-supply`; `sys/pack-3`, `sys/cond/pack-3-fault` (switch `b/pack-mid-off`). `sys/pack-1` and `sys/pack-2` are packs 1 and 3.

### 757-200 and 767-300ER: glareshield, front panel, pedestal, overhead (suite `b757`)
One cockpit for both types; `cfg/family` 757 or 767 decides what the screens show (757: EPR, three shafts; 767: N1, two shafts). Everything not listed here is as on the 747 (mode control panel, minimums, radios, clocks, transponder, `OVH_PRESS`). `<s>` = `l`, `r`.
| Control | Property | Numbers |
|---|---|---|
| **EFIS control panel**: EHSI selector | `b/hsi/<s>` | from the left 0 FULL VOR, 1 EXP VOR, 2 FULL ILS, 3 EXP ILS, 4 MAP, 5 PLAN. Default 4. The screens turn it into `controls/efis-<s>-mode` and `b/efis/<s>/ctr` |
| EHSI range, map keys, WXR, TERR | `controls/efis-<s>-range` (10 20 40 80 160 320), `controls/efis-<s>-…` as on the 737 | |
| DH REF knob, RST | `b/efis/<s>/mins`, `b/efis/<s>/mins-rst` | drag, feet; `b/efis/<s>/mins-ref` stays 0 (RADIO). DH stands above the radio altitude, both amber below it |
| EADI brightness, EHSI brightness | `controls/pfd-brightness-<s>`, `controls/nd-brightness-<s>` | drag 0..1 |
| **EICAS display panel**: ENGINE, STATUS | `b/dsp/eng`, `b/dsp/stat` | push; the same key again blanks the lower screen |
| CANCEL, RECALL | `b/dsp/canc`, `b/dsp/rcl` | push |
| EICAS brightness upper, lower | `controls/ewd-brightness`, `controls/sd-brightness` | drag 0..1 |
| Maintenance panel: ELEC/HYD, ECS/MSG, PERF/APU | `b/dsp/elec`, `b/dsp/air`, `b/dsp/perf` | push |
| Shown page of the lower screen (written by the screens) | `b/mfd/c` | 0 blank, 1 ENGINE, 2 STATUS, 3 ELEC/HYD, 6 ECS/MSG, 9 PERF/APU |
| **Thrust mode select panel**: TO/GA, CLB, CON, CRZ | `b/tmsp/toga`, `clb`, `con`, `crz` | push. In flight they hold that limit, pressed again the choice is automatic. On the ground TO/GA = full thrust |
| 1, 2 | `b/tmsp/1`, `b/tmsp/2` | push. On the ground TO 1, TO 2; in flight CLB 1, CLB 2 |
| TEMP SEL knob | `b/tmsp/temp-c` | drag, whole degrees C, -20..70: assumed temperature on the ground (D-TO); at or below the real temperature = none |
| Limit in force (written by the screens) | `b/n1/lim`, `b/n1/mode`, 757 also `b/epr/lim` | N1 in percent; name; pressure ratio |
| Standby engine indicator (screen `SEI`) | `b/sei/on` | 0 AUTO (dark until the upper EICAS has no power), 1 ON |
| **Control display units** | `mcdu/<1,2>/key/<NAME>` | `INITREF RTE CLB CRZ DES DIRINTC LEGS DEPARR HOLD PROG FIX PREV NEXT EXEC MENU`, `THRLIM`, letters, digits, line keys. `DIRINTC` opens LEGS, the waypoint goes into the lowest left line. Green letters |
| Radio windows | `RAD_1` VHF L, `RAD_2` VHF R, `RAD_3` VHF C; `RAD_4`, `RAD_5` | the last two show `b/nav/<s>/act`, `sby` as on the 737 |
| Speed tape of the attitude display | `cfg/eadi-tape` | 1 (default) with tape; 0 = the older picture with the fast/slow scale |

### 727-200: radios, and values for its mechanical instruments (suite `b727`; the suite `b757` writes the same values)
| Item | Property | Numbers |
|---|---|---|
| VHF 1, 2; NAV 1, 2; transponder | as on the 737 (`b/com/...`, `b/nav/<l,r>/...`, `b/xpdr/...`) | |
| Course knobs | `nav/crs-1`, `nav/crs-2` | drag, 1..360 |
| **Written by the screens** (`<s>` = `l`, `r`), ready for needles: | | already damped, no calculation needed |
| Course deviation bar | `b/cdi/<s>/dev`, flag `b/cdi/<s>/ok` | dots, positive = bar to the right, -2.4..2.4; `ok` 0 = flag in view |
| Glide slope pointer | `b/cdi/<s>/gs`, flag `b/cdi/<s>/gs-ok` | dots, positive = path is above |
| Selected course, TO/FROM | `b/cdi/<s>/crs-deg`, `b/cdi/<s>/to` | degrees; 1 TO, -1 FROM, 0 none (ILS or no signal) |
| Distance | `b/cdi/<s>/dme-nm`, `b/cdi/<s>/dme-ok` | nautical miles (also in the windows `DME_L`, `DME_R`) |
| Radio magnetic indicator, thin and wide pointer | `b/rmi/n1-deg`, `b/rmi/n2-deg`; `b/rmi/n1-ok`, `n2-ok` | degrees clockwise from the top of the instrument; without a signal they rest at 90 |
| VOR/ADF switches of the indicator | `b/rmi/n1-adf`, `b/rmi/n2-adf` | 0 VOR, 1 ADF |
| Pressure ratio gauges | `b/epr/1`..`b/epr/3` | 1.0..2.4, as shown to the crew (converted from `eng/<n>/epr`, estimate); limit for the bug `b/epr/lim` |
| Thrust rating | `b/n1/lim`, `b/n1/mode` | percent; name |

### 727-200: flight engineer's panel, front panel, overhead (suite `b727`)
Written every step by `Systems::engineer727` and `Overhead` (`src/fdm`), read by the instruments of `cockpit/eng727.py` and `main727.py`:
| Instrument | Property | Numbers |
|---|---|---|
| Tank gauges 1, 2, 3 | `b/fuel/qty-1-kg`, `b/fuel/qty-2-kg`, `b/fuel/qty-3-kg` | kg; run to zero while `b/fuel/qty-test-n` is pressed |
| Fuel shutoff valve lights | `b/lt/fuel-valve-1`..`b/lt/fuel-valve-3` | 0.35 = dim, closed |
| KW meters | `b/elec/kw-1`..`b/elec/kw-3` | percent, as `sys/elec/load-n`; reactive load while `b/elec/kvars` is held |
| Drive oil temperature | `b/elec/drive-temp-1`..`b/elec/drive-temp-3` | deg C; with `b/elec/drive-temp-rise` 1 the difference out minus in, shown from 40 |
| AC meters | `b/elec/ac-volts`, `b/elec/ac-hz` | 0 or 100..130 V, 0 or 396..404 Hz of the source chosen |
| DC meters | `b/elec/dc-volts`, `b/elec/dc-amps` | of the source chosen |
| Essential bus has power | `b/elec/ess-ok` | 0 = flags in the captain's horizon, course indicator and compass card |
| Aft cabin zone | `b/air/aft-valve`, `b/air/aft-temp` | 0 cold..1 hot; deg C |

| Control | Property | Positions |
|---|---|---|
| Essential power selector | `b/elec/ess-sel` | 0 STANDBY, 1 APU, 2..4 GEN 1..3, 5 EXT PWR; the simulated engineer turns it to a working source 4 s after a failure |
| AC meters / DC meters selector | `b/elec/ac-meter` / `b/elec/dc-meter` | 0 APU, 1 BUS TIE, 2..4 GEN 1..3, 5 EXT PWR / 0 BAT, 1 ESS TR, 2 TR 1, 3 TR 2 |
| Generators | `b/elec/field-<1..3>-off`, `b/elec/tie-<1..3>-off`, `b/elec/apu-field-off`, `b/elec/freq-<1..3>` | 1 = TRIP; frequency knob -4..4 Hz |
| Meter keys | `b/elec/kvars`, `b/elec/resid`, `b/elec/drive-temp-rise` | pressed / 1 = RISE |
| Ground service bus, galley 3 and 4 | `b/elec/grd-service`, `b/elec/galley-2-off` | 1 = ON / 1 = OFF |
| Fuel | `b/fuel/shutoff-<1..3>`, `b/fuel/heat-<1..3>`, `b/fuel/qty-test-<1..3>`, `controls/fuel-xfeed`, `controls/ovhd/xfeed-2`, `controls/ovhd/xfeed-3` | 1 = closed (engine starves) / 1 = ON / pressed / 1 = open |
| Boost pumps | `controls/ovhd/fuel-<t1-aft,t1-fwd,t2-lf,t2-rf,t2-la,t2-ra,t3-fwd,t3-aft>-off`, lamps `b/lt/fuel-<t1-aft,t1-fwd,t2-lf,t2-rf,t2-la,t2-ra,t3-fwd,t3-aft>` | 1 = OFF |
| Hydraulics | `b/hyd/b2-off`, `b/hyd/fluid-off-1`, `b/hyd/fluid-off-2`, `b/hyd/brake-interconnect`, `b/hyd/grd-int` | second pump of system B 1 = OFF; engine shutoff 1 = CLOSE; 1 = OPEN |
| Hydraulic power of the controls | `b/fc/a-off`, `b/fc/b-off` (aileron), `b/fc/elev-<a,b>-off`, `b/fc/rud-<a,b>-off`, `b/fc/spl-<a,b>-off` | 1 = OFF |
| Lower yaw damper | `b/x/yaw-damper-lwr-off` (upper: `controls/yaw-damper-off`) | 1 = OFF, as on the 747 |
| Air | `b/air/aft-zone`, `b/air/cargo-heat-off`, `b/air/door-1`, `b/air/door-2`, `b/air/pack-trip-off` | -1 COOLER, 1 WARMER; 1 = CLOSE; cooling doors -1 CLOSE, 1 OPEN; 1 = CUTOUT |
| Pressurisation | `b/press/flt-grd`, `b/press/stby-alt`, `b/press/stby-rate` | 1 FLT, 0 GRD (engineer after start and landing); knobs 0..1 of the STANDBY mode |
| Automatic fire shutdown of the APU | `b/apu/auto-fire-off` | 1 = OFF; the APU runs on the ground only |
| Autopilot | `ap/cmd/b-app`, `ap/cmd/b-lnav`, `ap/cmd/b-vorloc`, `ap/cmd/b-lvlchg` | as the keys of the 737 |

Air conditioning: `b/x/trip-reset` (727, 737), `b/x/pack-reset` (747) and `b/x/air-cond-reset` (777, 787) bring back a pack that shut itself down, once it has cooled for 30 s.

### Screen of the view without a cockpit
Every Boeing suite draws `HUD_V` (1280x960 units, transparent) itself: head-up display with the mode texts of the type, names of the flap positions, speed marks, and below on the left flaps, gear and speedbrake. The middle of the picture 8 % above centre is straight ahead, width 44 degrees as in the renderer (22 to each side).

### What the FMC of the screens publishes (written every step by `src/avionics/boeing/Fmc.mm`)
| Property | Meaning |
|---|---|
| `b/fmc/phase` | 0 take-off, 1 climb, 2 cruise, 3 descent, 4 approach, 5 go-around |
| `b/fmc/clb-cas`, `clb-mach`, `crz-mach`, `des-cas`, `des-mach` | speeds of the CLB, CRZ and DES pages (executed). The flight model flies them in VNAV (BoeingAutoflight.cpp); 0 = its own economy speeds |
| `b/n1/mode`, `b/n1/lim`, `b/n1/to`, `b/n1/assumed-c` | thrust limit in force (TO, TO 1, R-TO, CLB, CRZ, CON, G/A) and its N1 in percent; assumed temperature of the take-off thrust, 0 = none |
| `b/spd/v1`, `vr`, `v2`, `vref` | speeds selected on TAKEOFF REF and APPROACH REF, 0 = none ("NO VSPD") |
| `ap/clb-derate` | 0 CLB, 1 CLB 1, 2 CLB 2: chosen on the N1 LIMIT / THRUST LIM page, set with the take-off derate, 0 for a new flight |
| `b/fmc/tc-nm`, `td-nm`, `vdev-on`, `vdev-ft`, `dest-fuel-kg`, `ldg-elev-ft` | top of climb and descent ahead, deviation from the descent path (+ = too high), fuel at the destination |
| `b/leg/<i>/eta-s`, `b/mod/*`, `b/fix/*` | times over the route points, the changed route before EXEC, fixes for the map |

Options of the airline (`property_defaults` of the aircraft): `cfg/fd-vbar` 1 = flight director as one wedge instead of two bars; `cfg/lbs` 1 = fuel in pounds.


## 7. Exterior
Made by `aircraft/common/boeing/model/build.py` (`AC_TYPE=b737-800`). Node names, file set and property names are those of the Airbus packages; the renderer needs no change. Only properties the simulator already writes are used, so nothing has to be added for the model to move. This list says what is different on a Boeing. Checked with the 737-800; the other six types have measured shapes (`shape.py`) and no model yet.

| Part | Nodes (S = L, R) | Property and rule |
|---|---|---|
| Slats | `Slat1..4<S>` | `surf/slat-deg`, turned by that angle: 0, 14, 22 |
| Krueger flaps inboard of the engine | `Krueger1..2<S>`, `KruegerNose1..2<S>` | `surf/slat-deg`: fully out at 14 (737: any flap setting). Other end value: `SLAT_DEG` in `types_/<type>.py` |
| Flaps, two elements | `FlapInbd/Outbd<S>`, `FlapAftInbd/Outbd<S>`, `FlapTrack1..3<S>` | `surf/flap-deg` = the angle on the flap gauge (0, 1, 2, 5, 10, 15, 25, 30, 40). Travel aft, main and aft element follow from tables; there is no `surf/flap-tab-deg` |
| Aileron with balance tab | `AileronOutbd<S>`, `AileronTabOutbd<S>` | `surf/aileron-<l,r>-out`; tab -0.55 x aileron. The `-in` value is not used |
| Elevator with tab | `Elevator<S>`, `ElevatorTab<S>` | `surf/elevator-<l,r>`; tab -0.75 x elevator |
| Spoilers | `Spoiler1..6<S>` | `surf/spoiler-<l,r><1..6>`, 1 = next to the body; 1 and 6 are the ground spoilers |
| Reverser | `TRSleeve<n>`, `TRBlockers<n>`, `TRBlockersStowed<n>` | `eng/<n>/rev-pos` 0..1: the sleeve slides 0.468 m aft and uncovers the cascades, blocker doors close the duct |
| Main gear | `MainGearLeg<S>`, `MainGearPiston<S>`, `MainGearDoorLeg<S>` (on the leg), `MainGearHingedDoor<S>` | `gear/<left,right>/pos`, `.../compression-m`, `.../wheel-angle-deg`. The 737 has no door over the wheel: the outer wheel with its hub cap closes the opening. `gear/*/door` is not used |
| Nose gear | `NoseGearLeg`, `NoseGearSteer`, `NoseGearDoor<S>` | `gear/nose/...`; the doors stay open with the gear down |
| APU intake door | `APUInletDoor` | `sys/apu/flap` 0..1 |
| Wipers | `Wiper_l/r`, `WiperBlade_l/r` | `controls/wiper-pos-l/r` |

**Lights.** Landing lights in the wing root and the two retractable ones under the belly (`LandingLightRetr<S>`) both follow `controls/light-landing`; turn-off lights left and right both follow `controls/light-turnoff`; one taxi light on the nose leg (`controls/light-taxi`). Logo, wing, position, strobe and beacon lights as in the Airbus cockpits. Two things are simplified: (a) the retractable lights jump to their place, a property that runs from 0 to 1 in some seconds would make them swing out: enter it in `details.py` (`LandingLightRetr`); (b) a cockpit with separate left and right switches needs its own properties: `SIDE` in `build.py` and the light list in `details.py`; the lamps already have a material per side.

**Gear legs.** `axle_extended`, tyre radius and twin spacing in `types_/<type>.py` must equal `fdm.json`; `check.py` compares them and reports DIFFERENT. After a change of leg length also adapt the hinge, `tilt` and `WELL` (y is where the outer wheel comes to rest), then build and check again.

**Damage.** Nodes that can come off have the names of the A330 (`check.py` tests them), so `damage.json` can be written the same way.

**Next type.** 1. `types_/<type>.py` after the example of the 737-800 (doors, windows, bays, gear hinges, tracks, antennas, lights). 2. `build.py --quality .6 --textures --no-lod`, look with `softview.py` (draws on the processor, not the graphics chip). 3. `check.py <type>`. 4. `build.py --quality 1.25 --textures`. The modules cover underwing engines, single-axle main legs and the 737's open wells; bogies, body gear, rear engines (727) and wheel doors still have to be added.

## 8. Switches that work since 27 December 2026 (the others of `b/x/` move only: `cockpit/NO_EFFECT*.md`)
Values that somebody else reads:
| Property | Meaning |
|---|---|
| `b/ins/<l,r>/hdg`, `ias`, `mach`, `alt`, `alt-press`, `ra`, `fd-roll`, `fd-pitch`, `fd-on` | 727: what the needles of each pilot show, with the errors of a free compass or the alternate static port and the self tests; made in `Instr.mm` |
| `b/ins/stby/pitch`, `roll` | standby horizon with its gyro (all types with a mechanical one) |
| `b/ins/sync-<n>` | 727: difference between gyro and magnetic sensor of compass system n (deg, at most 10) |
| `b/excd/<e>/<value>`, `b/excd-s/...`, `b/max/...` | 757, 767: highest value above a limit, seconds above it, value shown until MAX IND RESET |
| `b/evt/<man,auto>/...`, `have` | 757, 767: stored engine figures |
| `b/irs/dspl`, `sys`, `key`, `typed` | inertial display unit of the 737, 757 and 767 (`sys` 0 L, 1 C or R of the 737, 2 R) |
| `ice/washer` | water of the windscreen washers on the glass, 0 to 1 |
| `sys/fire/ovrd-s-<n>`, `sys/gear/lock-ovrd-s` | seconds an overridden lock stays open |

Switches: `ign`, `stby-ign`, `con-ign`, `autostart-off` (start by hand: fuel too early makes a hot start), `backup-gen-1/2-off`, `isln-l/r`, `split-breaker`, `gen-field-<n>`, `apu-gen-2-off`, `apu-start-src`, `equip-supply`, `equip-exhaust`, `equip-cool-*`, `recirc-*`, `gasper-off`, `foot-air-*`, `shoulder-heat-*`, `windshield-air-*`, `temp-mid/aft/bulk`, `cab-rate`, `cargo-disch` (with ARM), `oxy-test-l/r`, `ext-test`, `stab-trim-ovrd`, `stab-brake-release`, `nws-alt`, `altn-le`, `scav-pump`, `fuel-balance`, `csd-cooler`, `fuel-used-reset`, `flt-rec`, `compass-free/set-<n>`, `static-l/r`, `ra-test-l/r`, `fd-test-<n>`, `airspeed-warning-mode`, `stby-cage`, `src-irs-l/r`, `nav-test-navl/navr`, `wxr-test`, `event-record`, `event-man/auto`, `eicas-rec/erase/conf/excd/comp`, `max-ind`, `master-bright(-on)`, `washer-l/r`, `gear-lock-ovrd`, `fire-ovrd-l/r`, `light-wheel-well`.
