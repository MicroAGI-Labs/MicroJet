# Boeing family: plan and decisions (started 26 December 2026)
User's request: all Boeing airliners from the 727 on, best-known variants, best physics and pictures. Types and order: 737-800 (first, complete), 777-300ER, 787-9, 747-400, 767-300ER, 757-200, 727-200. Each type is finished and tested before it is offered in the menu (`package.json` "hidden": true until then).

## Who does what
* Data: `data/<id>.json|md` (published figures with sources, format `data/SCHEMA.md`).  * Shapes and exteriors: `shape.py`, `model/`, from Boeing's CAD drawings (`trace/`, `views.py`).
* Flight model: `gen_fdm.py` here builds on `../airbus/gen_fdm.py` (lattice, engine deck, fits). * Control laws `src/fdm/BoeingControls.cpp`, autopilot `src/fdm/BoeingAutoflight.cpp`, systems and warnings `src/fdm/BoeingSystems.cpp`. * Cockpit: `cockpit/` (kit) and one build per family. * Screens: `src/avionics/boeing/`.

## Decisions
1. **Aerodynamic configuration** stays the index 0..5 of the flight model; `surfaces.lever_conf` gives each flap detent a (fractional) index, `surfaces.lever_name` its label ("UP","1","2","5",..). `controls/flaps` = detent number 0..n-1. All tables over 6 settings stay.
2. **Control laws** (`fdm.json` "control_laws"): `boeing-cable` (727, 737, 747, 757, 767) and `boeing-cstar` (777, 787). No envelope protection on the first: it stalls. The stick or the keys are the yoke; force feel = deflection falls with dynamic pressure as the feel unit does. **No automatic trim by hand**: `controls/pitch-trim` -1..1 are the electric trim switches (keys, buttons on the tablet). In easy flying the second pilot trims (`Easy.mm`), with the same switches and rates.
3. **Autopilot** (`"autoflight": "boeing"`): derived from the Airbus class (shared guidance loops), own modes, own annunciations. It understands the generic commands of the co-pilot and the easy panel (`ap1` = CMD A / A/P, `athr` = A/T arm, `hdg-pull` = HDG SEL, `hdg-push` = LNAV, `alt-push` = VNAV, `alt-pull` = LVL CHG / FLCH, `vs-pull` = V/S, `loc`, `appr`, `toga`, `disconnect`, `athr-disconnect`, `spd-pull` = speed window open, `spd-push` = FMC speed) as well as the Boeing buttons `ap/cmd/b-<name>`: `b-lnav b-vnav b-lvlchg b-hdgsel b-hdghold b-althold b-vs b-vorloc b-app b-n1 b-speed b-co b-cmd-a b-cmd-b b-cmd-c b-cws-a b-cws-b b-spdintv b-altintv b-toga b-at-disc b-ap-disc`; switches `controls/ap-disengage-bar`, `controls/at-arm`(-1,-2), `controls/fd-1|2`, `controls/bank-limit`.
   Mode texts: `ap/fma/thrust`, `ap/fma/lat`, `ap/fma/vert`, `ap/fma/lat-armed`, `ap/fma/vert-armed`, `ap/fma/cmd` (CMD, FD, CWS P, LAND 3, ..) exactly as on the aircraft; `ap/fma/<x>-new` = seconds since a change (green box for 10 s).
4. **Thrust levers move** with the autothrottle: the law writes `controls/tla-<n>` back (`ap/lever-follow` 1); hand movement of an axis or key overrides. Lever scale of Boeing types: 0 idle .. 1 full, no detents (`thrust.detents` false in `fdm.json`); reverse as before below 0.
5. **Cockpit controls**: property `b/<panel>/<name>` (panel: ovh, fwd, mcp, efis, ped, fe, side), value = switch position counted from the left/top position 0; momentary buttons 1 while pressed; annunciator lights `b/lt/<name>` 0..1. List with meaning: `INTERFACES.md`. Where a function exists already (`controls/light-*`, `controls/engine-master-*`, fuel pumps ..) the cockpit still uses the `b/..` name and `BoeingSystems.cpp` translates.
6. **Displays**: `"displays": {"suite": "b737ng" | "b747" | "b757" | "b777" | "b787" | "b727"}`.
7. Fonts: only those of the project. No airline, no Boeing logo. Own words, own drawings.
8. Engine choice: JT8D-15, CFM56-7B26, CF6-80C2B1F, RB211-535E4, CF6-80C2B6F, GE90-115B, GEnx-1B74/75.

9. **More decisions (26 Dec):** `"control_laws":"boeing"` with `boeing.kind` cable | cstar in fdm.json; `ap/fma/*` keeps the neutral texts of the Airbus class, Boeing texts are in `ap/ann/*`; switches bind to the existing properties (INTERFACES.md); the 747 of NASA CR-2144 and CR-114494 is the yardstick of all derivatives (`gen_fdm.py`).

## State
(see the end of this file; newest first)

## Known deviations from published figures
* 767-300ER: take-off at light weight (142 t) is 11 % longer than the airport chart, at 158 to 186 t within 4 %.
* 727-200: take-offs with flaps 15 are up to 10 % shorter than the chart, with flaps 5 up to 5 % longer.
* Turning circles: steering up to about 50 degrees is compared with section 4.2 of the airport manuals (drawn without tyre slip), the largest steering angle with section 4.3 (smallest circle, tyres slipping): all within 6 %.
* 777: all twelve main wheels brake; the rear axles steer up to 8 degrees against the nose wheels beyond 13 degrees of nose steering.
* Ground effect: lift and induced drag from each type's own lattice (`gen_lattice.py`, `ground/<type>.json`; on the 747 it gives +0.22 CL at flaps 30 like Boeing's chart). The nose-down moment is Boeing's measurement on the 747 (NASA CR-114494, 19.0-3 and 19.0-9), scaled by the size of the effect in the lattice: the lattice alone lets it double with the angle of attack. Since 27 December the Airbus types use the 747 curve too (unscaled): recordings of an A330 and an A350-1000 fit it better than their own lattices.
* Lost parts and wing bending: `damage/<type>.json` from the same lattice. A new type needs `gen_lattice.py <type>` before `gen_fdm.py`, otherwise it silently gets the A350's numbers.
* Take-off references of the 777 (PT-MUG) and the 727 (DL1141, PA759) are taken before rotation and with the thrust that was really set.
* Lost parts: tested for every type (`type-break`): tail lost, fin lost (the 727 loses its tailplane with it), outer wing lost, 2.5 g pull-up without damage, break-up in a dive between 1.0 and 1.4 times the design dive speed. The share of the fin in the lattice is scaled so that body and wing alone keep the lattice's value.
* Pressure ratio of the 727: from NASA's thrust chart (JT8D-9, nearly one curve for Mach .1 to .3). Known difference: at 55 % N1 the chart's report gives 1.14 to 1.15, the model 1.25 (N1 at low power is an estimate).
* JT8D-15: jet 1.65 times as hot as air that was only compressed (`jet_heat`). That one number, chosen for the pressure ratio at take-off (2.10, NASA's chart 2.08), also gives the published climb thrust at 96 % N1 and a take-off thrust that needs almost no correction with speed. With the cold jet of the big fans the climb needed 104 % N1 and wore the engines out on warm days.
* Exhaust temperatures: a take-off at ISA+15 stays 25 degrees below the limit on every engine (E). The engine computer keeps the fan 0.8 % below its red line; on hot days that costs the 737 and the A340-300 some climb thrust.
* 727 engineer: fuel heat after about 25 minutes below freezing, FLT ALT and LAND ALT from the plan, pneumatic brake (3,000 psi, about four full pulls, 60 % of the brakes, no anti-skid) and rain repellent (about a minute) are estimates.
