# Flight decks of the Boeings: kit, 737-800, 777-300ER, 787-9, 747-400, 757-200, 767-300ER, 727-200
Build (about 85 s, no graphics chip), from the project folder:

    nice -n 10 .venv/bin/python aircraft/common/boeing/cockpit/build737.py

writes `aircraft/b737-800/cockpit/cockpit.glb`, `cockpit.json`, `textures/`. Then `tools/merge_aircraft.py aircraft/b737-800`. Options: `--notex` (lettering sheets stay), `--loose` (a failed skin check is only printed). The build stops when a part comes closer than 60 mm to the outside skin of `model/exterior.glb` (window frames 10 mm).

## Files
| File | Content |
|---|---|
| `bkit.py` | the kit: colours, `BP` (a panel) with `mod` module plate, `tog` toggle, `cover` guard, `sel` rotary selector, `knob`, `dim`, `turn`, `push` key with lamp, `ann` annunciator, `lamp`, `dial` / `ticks` / `nums` / `needle` gauges, `win` readout, `square_du` display unit; `deck`, `loft`, `capfit` (lettering that fits its cap) |
| `lay737.py` | all main dimensions (metres, X aft of the nose, Y right, Z up from the reference line) |
| `main737.py` | main panel, clock panels, glareshield panels, EFIS, MCP, panels beside the CDUs, forward electronics bay |
| `ovh737.py` | `forward()` and `aft()` overhead |
| `ped737.py` | `stand()` control stand, `aft()` aft pedestal |
| `shell737.py` | lining, windows, glareshield, ledges, breakers, floor, rear wall, lamps |
| `furn737.py` | yokes, pedals, tiller, seats, folded observer seat |
| `build737.py` | materials, views, defaults, output, skin check |
| `check.py` | nodes, tooltips, labels, screens, lamps, property names against `src/` and `INTERFACES.md`; writes `NO_EFFECT.md` |
| `view.py`, `ray.py`, `arts.py`, `b.sh` | pictures without the graphics chip; which part a pixel shows; lettering sheets alone; build with short output |

Vector drawing, mesh tools and window frames are imported from the A350 and A330 kits and not changed.

## Next type
Copy `lay737.py` (eye points, panel places, tilts) and the panel files, keep `bkit.py`. A panel is `deck(name, origin, tilt, width mm, height mm, px per mm)`; positions on it are millimetres from its upper left corner. The lining follows the skin function of the type, so its window openings line up by themselves. Look at the result in the program too: it does not draw surfaces from behind, `view.py` does.

## Node names
`Cockpit` everything that never moves (one node). `Sw_` toggle, `Gd_` guard, `Knob_`, `Pb_` key, `Lit_` lamp, `DU_<screen>` glass (material `screen_<id>`). `ThrustLever<n>` with `ReverserLever<n>`, `Pb_Toga<n>`, `Pb_AtDisc<n>`; `StartLever<n>`, `SpeedbrakeLever`, `FlapLever`, `ParkBrakeLever`, `GearLever`, `TrimWheel_l|r`, `TrimIndex_l|r`; `FireHandle_1|APU|2` with turn ends `_L`, `_R`; `Column_l|r` with `Yoke_l|r`, `Sw_Trim_..`, `Pb_ApDisc_..`; `Pedal_<seat>_<l|r>` with `_toe`; `Tiller_l`, `CompassCard`.

## Two functions on one switch (right click = second one)
FLT CONTROL A/B: STBY RUD (standby pump). APU: START. POSITION: strobes. Pressurisation mode: ALTN. Speed brake lever: ARMED. Gear lever: OFF. Retractable landing lights: EXTEND.
BACKGROUND turns `controls/light-flood`, AFDS FLOOD `controls/light-console-l`, CIRCUIT BREAKER `controls/light-floor-l`.

PACK switches: the switch is AUTO / OFF, a click on the word HIGH below it (`Pb_PackHigh1|2`) sets the third position, `controls/ovhd/air-flow` 1 or 3, for both packs.

## Estimated
Given were only the eye points (`data/b737-800.json`) and the window openings (outside skin). By eye from the general look of the type: places, sizes and tilts of all panels, ledges, cabinets; sizes and travel of the levers; scale of the stabiliser trim (units = degrees + 4) and its green band (2.4 to 6.2); scales and marks of the gauges; texts of the placards; names and number of the circuit breakers (invented). The overhead sits about 30 mm further aft than first planned, so that its front corners clear the windshield frame.

## Not there
Second observer seat; moving handles of the sliding windows (modelled, fixed); wipers belong to the outside model. The lower display and the readouts show what `src/avionics/boeing` draws. Switches without a function: `NO_EFFECT.md`.

## 777-300ER
Build (about 75 s, no graphics chip), from the project folder:

    nice -n 10 .venv/bin/python aircraft/common/boeing/cockpit/build777.py

writes `aircraft/b777-300er/cockpit/`; then `tools/bo_package.sh b777-300er`. Check: `check.py b777-300er` (writes `NO_EFFECT_777.md`). Short output: `AC=777 aircraft/common/boeing/cockpit/b.sh`.

| File | Content |
|---|---|
| `gkit.py` | additions to the kit for the later types: `sq` square switch with lit legends, `lid` hinged lid, `pk` small dark key, `stabscale` stabiliser indicator |
| `deck.py` | export for the later types: `begin()`, `finish(own materials, suite, views, lights, defaults, eye)`, helpers `m t e V L`, compass card, skin check |
| `lay777.py` | all main dimensions, sets `AC_TYPE` and the panel colour (import it first) |
| `main777.py` | main panel, clock panels, CDUs and lower display, EFIS, MCP, display select panel, glareshield ends |
| `ovh777.py`, `ped777.py` | overhead and maintenance panel; control stand, cursor pads, fuel control, aisle stand |
| `shell777.py`, `furn777.py` | lining, windows, glareshield, side consoles with tillers, closets, door; yokes, pedals, seats |

Node names as on the 737. More: `FuelControl<n>`, `AltnTrim<n>`, `Ccd_l|r`, `Pb_CcdLoc_..`, `Pb_Ecl_l|r`, `FireHandle_L|R|APU` with turn ends `_1`, `_2`, `PedalAdj_l|r`.

Two functions on one switch (right click): APU selector START, demand pumps ON, speed brake lever ARMED. ALTN PITCH TRIM: left button nose down, right button nose up. OUTFLOW VALVE manual: left CLOSE, right OPEN.

Estimated: height of the eyes (.85 m above the reference line, from the vision angles of the planning document through the measured windows; "5.5 m above ground" would put it outside the window opening), places, sizes and colours of all panels, engine fire switches on the aisle stand, limits printed on the placards, names of the circuit breakers (invented), order of the maintenance panel. Not there: handles of the opening windows that move, printer paper that moves.

## 787-9
Build (about 50 s, no graphics chip), from the project folder:

    nice -n 10 .venv/bin/python aircraft/common/boeing/cockpit/build787.py

writes `aircraft/b787-9/cockpit/`; then `tools/bo_package.sh b787-9`. Check: `check.py b787-9` (writes `NO_EFFECT_787.md`). Short output: `AC=787 aircraft/common/boeing/cockpit/b.sh`.

| File | Content |
|---|---|
| `lay787.py` | all main dimensions, `use(module)` gives a module of the 777 the places of this deck, `wide_du` wide display unit |
| `main787.py` | main panel with five wide displays, turned outboard panels, narrow side panels (sources, brightness), flight bags, two multifunction keypads, display select panels, MCP, glareshield ends |
| `ovh787.py`, `ped787.py` | overhead and maintenance panel; control stand with ten flap stations, three tuning panels, audio, fire handles, rudder trim, printer |
| `shell787.py`, `furn787.py` | lining with four windows, glareshield, side consoles, escape hatch, closets, door; yokes, pedals, seats, two head-up displays |

`skin.pane` of the A350 kit expects three panes on each side; `deck.py` answers for the third one with the second.

Node names as on the 777. More: `Mfk<1|2>_<KEY>` keypad, `Tcp<n>_<KEY>` tuning panel, `Dsp_<key>_<s>`, `HudCombiner_l|r` (a click stows the glass; the click goes through the picture, so use the frame or the arm), `EfbPwr_l|r`.

The four generators use the names `controls/ovhd/gen-1a-off`, `gen-1b-off`, `gen-2a-off`, `gen-2b-off` and `drive-1a-disc` ... `drive-2b-disc` (L1 L2 R1 R2); lamps `b/lt/gen-off-<1..4>`, `b/lt/drive-<1..4>`. `fdm.json` must have no `generators` entry (removed on 26 December), else two generators share one name.

Estimated: height of the eyes (.93 m above the reference line, from the vision angles of the planning document), size and place of all panels and displays, turn of the outboard panels (13 deg) and of the flight bags (50 deg), side consoles, escape hatch, closets, order of the maintenance panel, limits printed on the placard, colours. The post between windshield and side window is as wide as the outside model makes it (about .37 m). No magnetic compass, no circuit breakers (both on the displays), no aileron trim. Not there: printer paper that moves, descent devices behind the hatch.

## 747-400
Build (about 130 s, no graphics chip), from the project folder:

    nice -n 10 .venv/bin/python aircraft/common/boeing/cockpit/build747.py

writes `aircraft/b747-400/cockpit/`; then `tools/bo_package.sh b747-400`. Check: `check.py b747-400` (writes `NO_EFFECT_747.md`). Short output: `AC=747 aircraft/common/boeing/cockpit/b.sh`.

| File | Content |
|---|---|
| `lay747.py` | main dimensions. The nose of the 747 has nearly the size of that of the 777, so all parts are built **in the frame of the 777** (eyes 2.26 / .85 m) and moved up to the upper deck at the end (`SHIFT` = 3.28 m aft, 2.07 m up). The module `fuselage` is replaced by a shifted one for that; the skin check at the end uses the real one |
| `gauges.py` | mechanical instruments for this and the older types: `horizon` (ball, roll ring, ILS bars), `airspeed`, `altimeter` (needle, height and pressure drums), `disc`, `hand`, `drum`; their cards lie on one lettering sheet (`sheet`) |
| `main747.py` | main panel with six square displays, three standby instruments, clock panels with source selectors, forward electronics bay, MCP with the EICAS keys on its right |
| `ovh747.py`, `ped747.py` | overhead in three columns, maintenance panel and circuit breakers; control stand with four thrust levers and four fuel control switches |
| `shell747.py`, `furn747.py` | lining with three fixed windows on each side, glareshield, escape hatch in the roof; yokes, pedals and seats as on the 777 |

Node names as on the 777. More: `FireHandle_<1..4,APU>` with the invisible halves `_A`, `_B` to turn (`_1` for the APU), `StartKnob<1..4>` (pull), `Ball_Stby` / `Horizon_Stby`, `Needle_StbyIas`, `Dsp_<key>`.

The property `b/start-<n>` is 1 = in, 0 = pulled (starter on). Bus ties, second APU generator and transfer valves use new names (`INTERFACES.md`, section 6); nothing reads them yet.

Estimated: height of the eyes (2.92 m above the reference line, from the vision angles of the planning document), size and place of all panels, order of the maintenance panel, limits printed on the placards, names of the circuit breakers (invented), look of the escape hatch. Left out: position AUX of demand pump 4, crew rest and bunk door behind the flight deck, printer paper that moves.

## 757-200 and 767-300ER
Build (about 130 s each, no graphics chip), from the project folder:

    nice -n 10 .venv/bin/python aircraft/common/boeing/cockpit/build757.py
    nice -n 10 .venv/bin/python aircraft/common/boeing/cockpit/build767.py

write `aircraft/b757-200/cockpit/` and `aircraft/b767-300er/cockpit/`; then `tools/bo_package.sh b757-200 b767-300er`. Check: `check.py b757-200` (`NO_EFFECT_757.md`), `check.py b767-300er` (`NO_EFFECT_767.md`).

One kit for both, as the two types share their flight deck: `BO_FAM` = 757 or 767 (set by the build files) chooses nose, side windows, fuel panel, speed limits and the few switches that differ. `lay757.py`, `main757.py`, `ovh757.py`, `ped757.py`, `shell757.py`, `furn757.py`; everything is built in the frame of the 777 and moved at the end.

Estimated: places, sizes and tilts of all panels; angle from the eye down over the glareshield (21 degrees here, 23 in the planning document of the 757); marks of the round instruments; texts of the placards; names of the circuit breakers (invented).

## 727-200
Build (about 120 s, no graphics chip), from the project folder:

    nice -n 10 .venv/bin/python aircraft/common/boeing/cockpit/build727.py

writes `aircraft/b727-200/cockpit/`; then `tools/bo_package.sh b727-200`. Check: `check.py b727-200` (writes `NO_EFFECT_727.md`); with `RANGES=<file>` of a flight made with `SKY_RANGES=<file>` it also lists what an instrument reads and never moved in that flight. Short output: `AC=727 aircraft/common/boeing/cockpit/b.sh`.

| File | Content |
|---|---|
| `lay727.py` | main dimensions; frame, eyes and front windows of `lay737.py`, longer cabin (rear wall at x 4.02), place of the engineer's panels |
| `main727.py` | mechanical instruments of both pilots, engine gauges for three engines, glareshield with fire handles, radar and two CDUs in the forward bay |
| `ovh727.py`, `ped727.py` | the small overhead; control stand with three thrust, reverse and start levers, aft panel with autopilot, radios, audio, trims |
| `eng727.py` | flight engineer: `upper()` electrics, air, pressurisation; `lower()` fuel, oil, hydraulics, doors; the panel at the rear wall with fuel dump, APU, leading edge lights |
| `shell727.py`, `furn727.py` | lining with eyebrow windows (panes 4 and 5), breaker walls, table; seats, the engineer's turned to the right |

672 controls on 584 properties, 1420 animations, 1368 nodes, 125 lamps, 9 screens, 23 panels; 796 000 triangles, `cockpit.glb` 45 MB, 99 million texture pixels.

16 views: those of the other types, and Flight Engineer, Engineer upper / lower / aft panel, Jump seat, Flight deck. Power-off flags of the captain's horizon, course indicator and compass card follow `b/elec/ess-ok`, those of the first officer `sys/elec/dc`.

### What is estimated
**The place of every single panel and of every switch on it is an estimate.** Given were the eye points and the window openings (planning document, outside skin) and the list of switches in `data/b727-200.json`; no drawing with measures was used. In detail:
- Certain in kind, estimated in place: which instruments, switches and lights exist, three engines side by side, engine gauges in the middle, fire handles on the glareshield, electrics above and fuel below at the engineer's station, dump and APU on the rear panel.
- Estimated freely: order of the groups inside the engineer's two panels, sizes of the panels (740 mm wide), distance of the engineer's seat and eye, height of the table, look of the breaker walls, width of the overhead and its order, forward bay (radar and CDUs were fitted later in real airplanes, each airline in another way).
- Lower than real: glareshield panels 76 mm high and the pilots' instruments 22 mm lower than first drawn, so that both stay in sight together.
- Scales: marks of the gauges, limits (red and amber arcs), reference speeds on the placard, table of cabin altitudes.
- Invented: names and number of the circuit breakers, texts of the placards.

Values without their own simulation: fuel temperature (total air temperature + 8), temperature of hydraulic system B (from pressure and air temperature), passenger oxygen pressure (1800), hours of the flight recorder (187), pneumatic brake pressure (3000), oil quantity (converted from the general engine model). The light RUDDER LOAD LIMITER follows the pressure of system B. Lamps without a source in `src/` (doors 3 and 9, fuel filter icing, aft zone overheat, cargo detector fault, ground call) light in the test only.

### Not there
Audio panel 3 (flight engineer) moves but has no radio behind it; doppler or inertial units of long-range versions; the folding of the table; second observer seat.
