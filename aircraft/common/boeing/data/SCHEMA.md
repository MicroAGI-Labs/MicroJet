# Published figures of the seven Boeing types: what to collect and how to write it down
Types (folder id, variant, engine): `b727-200` 727-200 Advanced, JT8D-15 (or -17 where that is what the source covers; say so) | `b737-800` 737-800 with blended winglets, CFM56-7B26 | `b747-400` 747-400, CF6-80C2B1F | `b757-200` 757-200, RB211-535E4 | `b767-300er` 767-300ER, CF6-80C2B6F | `b777-300er` 777-300ER, GE90-115B | `b787-9` 787-9, GEnx-1B74/75.

One file per type: `aircraft/common/boeing/data/<id>.json`, plus `<id>.md` with the sources (link or file, page), contradictions and open points.

Rules
* Every value is `{"v": <value>, "q": "P|D|E", "src": "<key>"}`. P = published by Boeing, FAA, EASA, UK CAA, NTSB/AAIB/BEA, ICAO, an engine maker, or read in a flight manual; D = derived from published numbers (say how in `note`); E = estimate or a single forum/training note. `sources` maps each key to title + URL/file + page. A value without a source is E. Never make up a source or a page.
* Units: kg, m, kt, ft, degrees, psi, litres, kN. Aircraft frame: x aft from the nose tip, y to the right, z up.
* Prefer: `refs/boeing/acap/*.pdf` (Boeing airport planning, already here: weights, fuel, gear, take-off/landing/payload-range charts, turning radii, ground clearances), FAA/EASA type certificate data sheets, FAA/NTSB/AAIB reports, NASA reports, ICAO engine databank (`aircraft/common/airbus/engines_icao.csv`). Training manuals and forums only for what nobody else says.
* Facts and numbers only, in your own words. Do not copy text or pictures of manuals into the project, no code from other simulators. Do not get around sites that refuse automated access or need a login. Downloads go into `refs/boeing/src/<name>/`, each into its own folder; read them with `python -I`. Never send the user's name, mail address or project to a site; use a plain browser User-Agent.
* PDF text: `.venv/bin/python -I` with `pymupdf`; pages as pictures: `page.get_pixmap(dpi=130)`, then look at them.
* No graphics jobs, no builds; do not touch anything outside `aircraft/common/boeing/data` and `refs/boeing`.

Keys (leave out what does not exist on the type, write `null` + note where nothing was found)
```
identity: title, tc_name, engine, first_flight, winglets
weights:  mtow, mlw, mzfw, oew (typical, all options), max_ramp, fuel_total, max_payload, pax_typical
geometry: length, span, height, wing_area, mac, lemac_x, wheelbase, track, tyre_main (diameter, width, psi), tyre_nose, bogie (axle spacing, twin spacing), fuselage_width, tailplane_span, tail_strike_deg (wheels on ground: struts compressed / extended), wing_sweep_c4, engine_xyz, cg_limits_pct, sills of doors
limits:   vmo, mmo, vd, md, vfe {detent: kt}, vlo_ret, vlo_ext, mlo.., vle, mle, turbulence_speed, max_operating_alt, max_flap_alt, max_takeoff_landing_alt, crosswind_takeoff, crosswind_land, tailwind, load factors, tyre_speed, max_autobrake.., window/other
flaps:    detents [..], flap_deg per detent, slat/krueger position per detent, takeoff_flaps, landing_flaps, extension times, autoslat / load relief / flap asymmetry protection
surfaces: aileron (up/down, inboard/outboard, lockout speeds), elevator (up/down), rudder (max, reduction with speed), stabiliser (range in degrees and in cockpit units, green band, trim rates per flap position, manual/autopilot), spoilers per side (number, which are flight spoilers / ground spoilers, max angle air / ground / roll), speedbrake detents, yaw damper authority, column/wheel travel and forces, feel system
control:  cables / fly-by-wire and what the law does: 777/787 C*U normal law, trim reference speed, bank protection, stall and overspeed protection, thrust asymmetry compensation, secondary and direct mode; 737 speed trim, Mach trim; 727/757/767/747 Mach trim, stick nudger / pusher; stick shaker onset (margin over stall, how computed)
stall:    1 g or minimum stall speeds against weight for each flap (certificate/flight manual/accident report), CLmax if published
speeds:   vref table {flap: [[t, kt]..]}, v1/vr/v2 table per weight and flaps at sea level ISA, flap manoeuvring speeds (how built: Vref40+x or Vref30+x), min drag / best angle, climb/cruise/descent schedule, vmca, vmcg, vmcl
performance: takeoff field length points [[t, m, flaps, condition]], landing distance points, payload-range points, climb times, service ceiling, cruise Mach and fuel flow at stated weight/altitude, N1 (or EPR) and pitch for 3 degree approach, level flight and climb (unreliable airspeed tables), take-off N1/EPR
engines:  max takeoff thrust, max continuous, flat rating temp, N1/N2(/N3) 100 % rpm and red lines, EGT limits (start, takeoff, continuous), EPR take-off, idle N1/N2, bypass ratio, fan diameter, blades, spool-up time, start sequence, reverser type, oil limits, EEC modes, derates
fuel:     tanks {name: litres}, usable, order of use, pumps (names, psi), crossfeed, imbalance limits, jettison rate, density used
systems:  hydraulics (names, psi, pumps, users), electrics (generators kVA, buses, transfer, battery, RAT), pneumatics/packs (or electric compressors 787), pressurisation (max differential, cabin altitude schedule), APU, anti-ice (wing/engine/which slats), fire protection (loops, bottles), oxygen, brakes (autobrake settings and decelerations, antiskid, accumulator), nose wheel steering angles (tiller, pedal), gear extension/retraction times, alternate extension
autoflight: MCP or autopilot panel: every button and window, modes and exact annunciations on the mode display, capture rules, A/T modes and lever movement, TO/GA behaviour, autoland (capability, flare height, align height), alpha floor equivalents (A/T wake-up), disconnect behaviour, speed protection, LNAV/VNAV rules
warnings: takeoff configuration warning (conditions), landing gear warning, overspeed clacker/siren, stall warning, autopilot disconnect tone, altitude alert, cabin altitude, fire bell, EICAS message list (level: warning/caution/advisory/status, exact wording) or for 727/737 the master caution groups and annunciator light names per panel; radio altimeter callouts in use; GPWS version
cockpit:  layout from left to right / top to bottom of every panel: names of all switches, knobs, lights with their positions; number and size of screens; what each screen shows; colours of panels and lettering; pilot's eye position (x, y, z) if published (visual aids / turning data), cutoff angle over the nose; seats; yoke
sounds:   description of the warning sounds (frequency, rhythm if measured), engine character
checks:   independent flight data to test the simulator against: accident/incident report plots (which event, which page, weight, configuration, conditions, what can be compared), NASA test data
```
Most important: weights, limits, flaps, surfaces, stall, speeds, performance, engines, autoflight, warnings, cockpit. Be complete there before the rest.
