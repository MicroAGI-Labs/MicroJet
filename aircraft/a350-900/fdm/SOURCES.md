# A350-941 flight model: where the numbers come from

Labels: **P** published value, **D** derived here from published values, **E** engineering estimate (no public source found; tuned only so that the P-values are met), **M** quoted from memory of a regulation or manual, not re-checked against the text, **S** second-hand: a manual quoted by somebody else, such as a pilots' forum.

Documents
- **AC**: Airbus *A350 Aircraft Characteristics, Airport and Maintenance Planning* (`refs/a350-ac.pdf`); section or PDF page in brackets.
- **TCDS E.111**: EASA type certificate data sheet, Trent XWB. **TCDS A.151**: EASA, A350.
- **ATCPFDB**: EUROCONTROL Aircraft Performance Database, entry A359 ("indicative").
- **ICAO databank**: engine emissions entry 18RR079 (Trent XWB-84), read from the OpenAP data set (github.com/junzis/openap).
- **WRAP**: flight performance statistics measured from ADS-B in the same data set. The A350-900 has no entry of its own; its named stand-in is the 787-9.
- **CR-2144**: Heffley and Jewell, *Aircraft Handling Qualities Data*, NASA CR-2144 (1972), tables IX-1 and IX-2: 747 landing and power-approach derivatives.
- **Study cards**: public A350 pilot limitation cards. Not an Airbus document; used where neither AC nor TCDS gives the value.

## Geometry, mass
| item | value | |
|---|---|---|
| length 66.80, span 64.75, engines y ±10.50, wheelbase 28.665, track 10.60, bogie 2.040 / 1.735 m, tyres 1400x530R23 and 1050x395R16 | `gear`, `contacts` | P AC 2-2, 2-9 |
| MAC 9.13 m, LEMAC 28.475 m | main-gear load share 91.5 % at 26.2 % MAC and 93.7 % at 33.2 % MAC, solved for both unknowns | D AC 7-2 |
| wing area 443 m² | commonly quoted reference area | P |
| MTOW 283 t, MLW 207 t, MZFW 195.7 t (WV020) | `mass` | P AC 2-1 |
| operating empty 142 t | MZFW minus maximum structural payload 53.7 t | D AC 2-1 |
| fuel 108.33 t: wings 23.49 t each, centre 61.35 t | tank litres (p. 515) at 0.785 kg/l | P/D |
| Ixx 10.4, Iyy 20.6, Izz 29.6 ·10⁶ kg m² empty | radii of gyration .264 b/2, .36 L/2, .46 (b+L)/4 | E textbook wide-twin values |
| empty CG 31 % MAC, zero-fuel CG 29 % | inside the AC envelope | E |

## Gear
Oleo gas curves are fitted to four static stances computed from the AC 2-3 ground clearances (283.9 t at 26.2 and 33.2 %, 140 t at 20 and 40 % MAC). Damping, tyre stiffness, brake torque and brake heat mass are **E**, set by the landing-distance, RTO and touchdown tests. Friction: dry 0.8-class peak, wet reduced with speed (E). Turning: steering angles and radii R3-R6 are P (AC 4-2, p. 245). Tiller 72° and pedals 6° are from the study cards and AC maximum steering angle; the brief asked for 75/8.
* Bogie: in flight the front wheels hang lowest (`bogie_trim_deg` -10). Photographs show it and the eye-to-wheel heights Airbus publishes for visual glide slope indicators only fit this way. The angle itself is an estimate. The rear wheels therefore touch last; lift-off counts when all main wheels are off.

## Aerodynamics (`tools/gen_model.py`)
| item | basis | |
|---|---|---|
| CLmax FULL, trimmed 2.182 | approach speed 140 kt at 207 t (AC) = VLS = 1.23 VS1g, so VS1g = 113.8 kt | D |
| CLmax of the other configurations | spacing of the published VFE and typical F/S speeds; take-off configuration by the TOFL chart | E |
| lift slope, Mach variation, zero-lift angle | lifting-line with Prandtl-Glauert below drag rise; cruise attitude 2-2.5° | E |
| clean polar CD0 0.0138, 1/(πARe) 0.0440 (e 0.76), drag rise from M0.85 and earlier above CL 0.5 | fitted to the payload-range chart (p. 229) and to the fuel economy certified for the CO2 standard ([EASA CO2 database](https://www.easa.europa.eu/en/domains/environment/easa-aeroplane-co2-emissions-database-0) issue 12, record CO200123: 1.650 kg/km at 283 t; floor area for the RGF 300 m2 estimated). L/D 19.1-19.4 at M0.85. OpenAP estimates 1/(πARe) 0.043. Until 25 December 0.0385: 8 % too little fuel | D/E |
| high-lift CD0 | second-segment gradient CS-25.121(b) at MTOW and take-off chart; full flaps and gear .095 together, the parasite part of the 747 landing drag (CD .263 at CL 1.76, CR-2144, with e = .85) | E. 1+F was lowered 0.0250 to 0.0226 on the 25.121 evidence |
| buffet and CLmax against Mach, post-stall to ±180° | generic supercritical wing; flat plate beyond stall | E |
| dihedral effect, roll damping, yaw and roll coupling, yaw damping, neutral point | `tools/vlm_a350.py`: vortex lattice of this aircraft's own shape, corrected by the ratio NASA 747 / lattice 747 (see below) | D |
| directional stability Cn_beta 0.105 clean, 0.126 FULL | lattice 0.045 to 0.066, DATCOM fin and body about 0.06 to 0.10, usual ratio to rudder power of transport aircraft 0.13 to 0.15 | **E**, 0.05 to 0.14 is possible |
| roll spoilers | half of the lift loss times the arm of the panels on the 3D model (12.8 m), less 8 % | D/E |
| stabiliser, elevator, rudder and aileron power | lattice 2.12 / 1.12 / 0.099 / .0013 per degree against 2.17 / 1.04 / 0.1082 / .00098 used. The rudder is fixed by the minimum control speed on the ground (124 kt, see "Rudder" below) | D/E |
| pitch damping -18, downwash lag, aeroelastic loss | tail volume and the stabiliser power above | E |
| wing flex 2.7 m in 1 g cruise | brief's target band 2.5-3.5 m; mode frequencies | E |

### Check of the vortex lattice on the 747 (`tools/vlm_747.py`)
Geometry scaled from the drawing in CR-2144 (its page 213), derivatives from its tables IX-1, IX-2 and plots, six flight conditions. Ratio lattice / NASA, mean and spread: lift slope 1.14 (0.91 to 1.31), directional stability 0.98 (0.77 to 1.08), yaw damping 1.20 (1.02 to 1.36), roll damping 1.18 (0.79 to 1.41), dihedral effect 1.32 (0.93 to 1.70), yaw due to roll 1.07 (0.51 to 1.70), roll due to yaw 1.41 (0.64 to 2.85, worst with flaps), side force 0.70 (fuselage cross flow is missing), pitch damping 1.72 and control power about 1.55 (no boundary layer, no bending of the rear fuselage). So the lattice alone is good to about 20 to 30 %; only its change from one shape to the other is used.

Speeds: VFE 255/220/212/195/186 kt, VLE 250 kt / M0.55, VMCA 131, VMCL 122, auto-retraction 210 kt, tyre 204 kt and VMO 340 / MMO 0.89: study cards; VMO/MMO as in the brief, which cites TCDS A.151 (that sheet itself was not opened).

## Engine
- P (TCDS E.111): 374.5 kN take-off net, 317.6 kN MCT, limits N1 99.1, N2 100.2, N3 98.6 %, TGT 900/850/700 °C, 100 % speeds 2700/8200/12600 rpm, oil limits. Bypass ratio 9.6 and about 1440 kg/s are commonly quoted.
- D: fan flow and pressure-ratio lines from that mass flow and thrust; net thrust = jet momentum minus ram drag, so the Mach lapse is physical, not a table.
- Fuel flow: a line against jet power, anchored on cruise SFC about 0.48-0.50 lb/lbf/h and about 2 % bleed and off-take (**E**). Checked afterwards against the ICAO points: +4 % at take-off, +3 % at 85 % and 30 %, +2 % at 7 % of the rated 379 kN, bleed included. EGT curve, idle N1 and spool rates are estimates.
- Climb rating above FL200: raised by up to 2 % N1 (N1 96 % at FL350, limit 99.1) so that the climb meets ATCPFDB at FL240 and WRAP in the Mach climb (**E**).
- Reverse thrust 0.27 of gross at 72 % N1: E.

- Shut-down engine: the fan runs down with the inertia of the low-pressure rotor (about 800 kg m2, **E**) and then windmills.
- Take-off rating rises a little with speed (`toga_mach_n1c`): **E**, tuned on the take-off chart. At Mach 0.24 the model keeps 79 % of the static thrust; two textbook formulas for this bypass ratio give 71 to 74 %. No published figure for this engine was found, so the take-off distances are right but thrust and drag at rotation may both be a few per cent too high.

## Take-off speeds and distances
- V-speeds: VR and V2 from the stall speed of the flap setting and the minimum control speeds. The margins follow CS-25.107 (**M**) and the explanation in [Airbus Safety First, take-off speeds](https://safetyfirst.airbus.com/app/themes/mh_newsdesk/iframe.php?p=75140). VMC changes with thrust, so it falls with height and temperature (**D**).
- `v1_ratio`: V1 / VR for the shortest balanced field, found with this flight model by weight and flap setting (**D**).
- `antiskid_slip` 0.0242: the slip the anti-skid holds, tuned on the landing and take-off charts (**E**).
- The take-off chart of the airport planning manual (section 3-3-0) was read at 49 points; the model differs by about 4 % (rms). Six of them at 0 ft are used for tuning, those at high airports are a check (`docs/PHYSICS.md`).
- Rotation: on the A350 the stick asks for a pitch rate, about 3°/s with a normal pull, lift-off 4 to 5 s later near 10° ([Airbus Safety First, a focus on the takeoff rotation](https://safetyfirst.airbus.com/a-focus-on-the-takeoff-rotation/), **P**). The rate for each stick position, the softening near the tail-strike angle and the hand-over to the flight law (0.8°/m of height) are **E**.
- Tail contact points: measured again on the 3D model on 23 December (they had been about 25 cm too low). With the wheels up the aircraft now rests on its engines and the rear fuselage, as twin-engined airliners with large engines do, and the report calls it a belly landing.
- Tail clearance: the smallest gap between tail and runway in the test take-offs must stay above 0.5 m (own limit). Until 23 December the test compared the pitch angle with 10.2°, which holds only with compressed legs; it failed by a few tenths of a degree while the tail was more than half a metre clear, and was replaced.
- `takeoff.json`: balanced field length and second-segment climb with one engine, flown by this model for 3 flap settings, 5 heights, 4 temperatures and 6 weights. The game turns them into flaps, FLEX temperature and the heaviest weight allowed. Factors for wet runways, snow and slope are **E**. Airlines use data that Airbus does not publish; so these figures are not for real use.

## Performance references used by the tests
- Take-off field length: AC p. 232 (ISA), p. 234 (ISA+15). Landing field length p. 238 (actual = chart x 0.6). Payload-range p. 229 with 5 % + 200 nm + 30 min hold, flown with this model's own fuel flow.
- Climb: ATCPFDB gives 3000 ft/min initial, 2300 to FL150, 1600 to FL240, 1400 in the Mach climb, at no stated weight. The test bands are for 250 t and wider.
- Fuel to FL350 at 250 t, 3.9-5.3 t: **D**, energy balance (potential 2.62e10 J, kinetic 0.79e10 J, drag 2.78e10 J, overall efficiency 0.37, plus take-off), ±15 %. Not a published figure.
- Cruise fuel flow: from the certified fuel economy (see the clean polar), 1 % more at M0.85 than at the best speed: 5.6 t/h at 220 t, 6.5 t/h at 249 t. Operator averages are 5.7-5.9 t/h.
- Autoland footprint 60-823 m, 8.2 m lateral, and near-ground turbulence scaling: CS-AWO, **M**.
- CS-25.121, 25.149, 25.207: **M** for the exact wording.
- Tail strike 10.2° compressed, 11.9° extended: D from AC 2-3 clearances.

## Control laws and autoflight
Structure and limits (+2.5/-1 g, +2/0 g, +30/-15°, 33/67° bank, 15°/s, alpha protections, A.FLOOR, FMA wording) follow the public descriptions of Airbus normal law. Airbus gains are not public: every value in `gains`, the C* crossover (240 kt), the automatic flare (50 ft, 0.85 m/s), the runway alignment between 72 and 23 ft and the glide-slope capture law are **E**, tuned by `tests/fdm`; the hand-flown flare comes from recordings (next section). No autoland above a 3.5° slope (`autoland_max_gs_deg`): typical certification range, **M**.
The speedbrakes extend by themselves at VMO + 5 kt whatever the lever says, unless the stick is held well forward (**P**, Airbus Safety First, overspeed article); they go back in below VMO (**E**).
On a 6° slope (Sion) idle thrust balances about 8 kt above VAPP with full flaps. The A350 has no steep-approach approval that we know of; the game flies it anyway.
Speedbrake inhibition in CONF FULL is assumed (**E**), not confirmed for the A350. AP can engage 5 s after lift-off (study cards); outside SRS it also needs 100 ft radio height (**E**).

### Compared with flight recorders (`tests/fdm/recorded`, `tools/replay.py`)
Accident reports print what the recorder of a real A350 stored: side-stick, thrust and pedals on one side, pitch, roll, load factor, height, control surfaces and N1 on the other. The curves were read off the printed plots, the recorded stick is fed to this model, and its answer is compared with the recorded one. The recorded airspeed is reproduced by adding the head wind it implies.
* [SACAA report on ET-AYB](https://caasanwebsitestorage.blob.core.windows.net/accidents-and-incidents-report/1383.pdf): A350-900, 178.2 t, CONF 3, landing at Johannesburg in a crosswind, 2021.
* [AAIB report on G-XWBC](https://assets.publishing.service.gov.uk/media/62e925308fa8f5033906b7f4/Airbus_A350-1041_G-XWBC_09-22.pdf): A350-1000, CONF FULL, flare and go-around at Heathrow, 2022. Flown by the A350-1000. The weight is not in the report: 230 t is where the attitude on the approach fits (**E**).
* [BEA report on F-HREV](https://www.bea.aero/fileadmin/user_upload/BEA2020-0065.en.pdf) and [on F-HTYO](https://bea.aero/fileadmin/user_upload/F-HTYO_EN.pdf): A350-900, used for single values.

What this changed (**D** from those recordings unless marked):
* **Flare law**: below 50 ft the stick moves the elevator almost directly, damped by the pitch rate; a centred stick holds the elevator of the trimmed approach. Before, the stick asked for a pitch rate. Gains `flare_stick` (18° of elevator for full stick), `flare_damping` (1.8° per °/s), fitted to Heathrow and Johannesburg together. The law stays through the touchdown and a bounce until the nose wheel is down; the next law (derotation) comes in slowly from 5 s after the touchdown (**D**: elevator of B-18307, Taipei 2016).
* **Ground effect**: the nose-down moment near the ground was 2.5 times too small, so the aircraft floated. Lift and induced drag come from a vortex lattice over a mirror image (`tools/vlm_ground.py` writes `ground.json`). The nose-down moment is Boeing's measurement on the 747 (−0.061 per unit of lift coefficient on the runway, NASA CR-114494), the same for all types: the lattice alone was up to twice as strong and grew with the angle of attack, which the recordings of B-18307 (A330) and G-XWBC (A350-1000) do not show. With it the nose no longer drops when the aircraft floats.
* **Spoilers on the ground**: extending all panels lifts the nose (0.06 to 0.13 in the pitching moment, from the 747's D6-30643, 4.0-23 to -25); it was 0.02 to 0.04.
* **Engine**: spool-up is slow below 40 % N1 and fast above 55 %; in thin air it is slower with the total pressure. Approach idle rises with height.
* **Landing drag** in CONF FULL lowered (CD0 .0765 to .0605): N1 on a 3° approach was 2 to 3.5 % too high. It now follows the manual's pitch and N1 table within about 1 % N1.
* **Rudder**: 34° travel; its effect weakens at large angles (`rudder_separation`, **E**). It rolls the aircraft to the side of its pull above the centre of gravity: trailing edge to the right, roll to the left (**D**, lattice -.018 per radian in body axes; the 747 has the same sign, NASA CR-2144, Cl .007 with Cn -.109); until 28 December the sign was wrong, +.021, and full pedal beat full stick in direct law. Its power (`RUD` in `gen_model.py`, 1.20 on the older value, 12 % above the lattice, 1.17 before the roll had its right sign; **D**) is fitted to VMCG: with an engine failure at the VMCG shown (124 kt; A350-1000 126 kt) the aircraft must stay within 9.1 m at every weight (CS-25.149(e)); before it went 22 m aside (A350-1000 21 m). No VMCG of the A350 is published; the light end of the take-off charts (AC 3-3-0) allows no more than about these values: with 130/131 kt the stop distances at 180 to 220 t become 4 to 6 % longer than the chart. VMCA of the model lies below the 131 kt of the study card, which stays the value for VR and V2. The pedals ask for sideslip in proportion, 15° with full pedal in CONF 3 and FULL at VAPP and 2° at VMO (**P**, Airbus Safety First, "Use of Rudder", April 2025; between these two speeds **E**). The demand moves at 1.5°/s (**D**: chosen from five speeds with the Johannesburg recording, the only one with pedals: root mean square difference of the rudder 2.0°, drift 1.1°, sideslip .84°; the old law had 2.4, 1.8 and .55, so the sideslip fits a little less well; at 2°/s it is 1.2°) and goes back at 4°/s (**E**). Until 28 December full pedal gave only 7°.
* **Speedbrakes**: 40° at most, extending at about 5°/s; VLS rises by 13 % with full speedbrakes. The lift they take away shrinks towards the stall (**D** from these 13 %: the angle-of-attack protection must come in at a speed that rises as much as VLS; before, it rose by 17 to 26 % and the autopilot dropped out in turns with speedbrakes). The other types use the same rule with their own panels (**E**).
* **Speeds of the approach**: VLS clean 1.23 VS1g (the 1.28 used before belongs to the A320 family), S 1.21 to 1.23 VS1g clean, F 1.38 to 1.47 VS1g with CONF 2 and 1.32 to 1.36 with CONF 3 (**P**, Airbus Safety First 21 and 24; used: 1.23, 1.42, 1.34 inside these ranges, **E**). Taking off and going around, until the flaps are in, F and S stay 1.24 and 1.25 (Safety First 20).
* **VLS at height**: clean VLS is 1.23 VS1g and, from 20,000 ft on, never less than the speed that leaves 0.2 g to the angle-of-attack protection (**S**, Airbus manual text quoted in a [pilots' forum](https://www.pprune.org/tech-log/629825-green-dot-vls-speed-airbus.html); another quotation there says 0.3 g). Before 24 December the factor fell to 1.14 above 30,000 ft, which put VLS *below* the protection: the autopilot dropped out at the lowest selectable speed. The upper bound of M 0.78 is **E**.
* **Speed protection of the autopilot**: V/S, FPA, ALT*, DES give way at VLS and at VMO/MMO - 1 kt, not in ALT and not after a level-off; the V/S or FPA window flashes in an amber box, with a triple click (**S**, manual text quoted in a [pilots' forum](https://www.pprune.org/7195696-post773.html)). With flaps the text gives VFE + 4 kt, where the overspeed warning also starts; here it is VFE (**E**). Flown by hand 2 kt below VLS with idle thrust, or 4 kt above VMAX with climb thrust: the flight-director bars go and the autothrust takes the speed (**S**; the first half also in the [AAIB report on G-EZTE](https://assets.publishing.service.gov.uk/media/578df05140f0b652dd00014c/Airbus_A320-214_G-EZTE_08-16.pdf), an A320).
* **Speedbrakes go in by themselves** when the angle-of-attack protection starts (**S**), with full thrust (**S**), and here also just before the autopilot would drop out (**E**). They stay in until the lever has been put back for 5 s (**E**).
* **Moving speedbrakes and flaps**: the control law knows how much lift they take or give, meets the change of the speedbrakes with the angle of attack at once, and takes both out of its load-factor estimate. Before 24 December it read 1.07 g while the aircraft was at 0.93 g with the speedbrakes moving: by hand they cost up to 700 ft/min, now 100 to 200; with the autopilot 40 ft of height, now 4 ft. That the real law holds 1 g with the stick free is published; how well it does so while panels move is **E**. Selecting flaps 2 by hand still lifts the aircraft (0.05 to 0.07 g, 300 to 850 ft/min for a moment, depending on the type): that follows from a C* law, which holds a mixture of load factor and pitch rate (**D**), and there is no term for the flaps.
* **Autopilot and protections, estimates (E)**: VLS with speedbrakes high up is at least 5 % above their protection speed; with the autopilot on, the angle-of-attack protection needs 1 degree more for 0.5 s and the high-speed protection 0.8 s (or 5 kt more), so that one gust does not throw the autopilot off; near VMAX climb thrust comes in slowly (0.018 of the lever range per second), otherwise at 0.045 to 0.10.
* **Roll**: bandwidth 2.6 to 2.1 rad/s. **Nose-wheel steering**: 14°/s ([iniBuilds, from A350 pilots](https://msfsaddons.com/2026/12/12/inibuilds-a350-v2-is-almost-here-with-a-rebuilt-cockpit-and-a380-level-systems/), second-hand).
* **Warnings**: low-energy "SPEED SPEED SPEED" also more than 10 kt below VLS; "PITCH PITCH" when the pitch expected one second ahead passes 10°.

## Damage model (`src/fdm/Damage.cpp`, `fdm.json` blocks `damage`, `damage_aero`)
Airbus does not publish breaking strengths. They follow from how such an aircraft must be certified:
* **Limit load** of every section = the largest load the model finds in the cases of CS-25 (**M**): +2.5 g and -1 g from VA to VD, the gust at VC, a rolling pull-out, 2 g with flaps, a hard landing, 2 g on bumpy ground; for the fuselage also full tailplane, fin and nose gear loads. They are worked out once at the start with the aircraft's own masses, fuel and air loads.
* **Breaking load** = 1.5 x limit (**M**, CS 25.303) times a margin of a few per cent drawn anew for every flight (**E**). An aircraft can therefore survive a little more than the rule, and does not break at the same figure twice.
* **Wing**: 20 strips a side; bending and torsion at each strip boundary from lift, structure, fuel, engine and nacelle, aileron, flap and spoiler loads, roll and gusts. It breaks where the load first exceeds the strength, so where depends on fuel, speed and controls.
* **Air loads without the lost part**: vortex lattice of the A350 outline with that part removed (`fdm/tools/vlm_damage.py`), **D**. Mass, inertia and fuel go with it.
* **Flutter** starts above VD: 432 kt / M 1.03 (**E**, CS 25.629 asks for 1.15 VD), about 3 Hz (**E**).
* **Overspeed of flaps, slats, gear and doors**: loads grow with the square of the speed from the published VFE / VLE (**P**, study cards); breaking near 1.5 x limit.
* **Structure mass** of wing, tail and engines: **E** except the engine's dry mass (TCDS E.111).
* `stab_ref` 2.4: the angle at which the tailplane carries no load in trimmed cruise, **D**. Checked against two accidents: with full nose-up trim the model stays in the stall as [Air France 447](https://avweb.com/news/air-france-flight-447-final-report/) did, and with the tailplane gone the nose drops within seconds and the wings break downward, the order found for [Lauda Air 004](https://www.faa.gov/sites/faa.gov/files/LaudaAccidentReport_0.pdf).

## Weather hazards (`src/fdm/Icing.cpp`, `src/fdm/Air.cpp`)
* **Ice growth**: droplet catch after Langmuir and Blodgett, freezing after Messinger's heat balance at the stagnation line (**M**). One factor (3.2) is set so that 45 minutes of holding give about 7 cm on an unprotected surface, near the 3 inch (7.6 cm) shape used in certification (**M**).
* **Effect of ice** on lift, drag and stall: **E**, shaped like published wind-tunnel results for swept wings: little ice costs much, more ice little more. Stall speed +3.8 % at 3 mm, +8.5 % at 20 mm in the model.
* **Engines** in ice crystals or hail: loss of thrust, vibration, flame-out and automatic relight: **E**. Speed probes blocked by crystals at high altitude, about two minutes: after the Air France 447 report.
* **Volcanic ash** (`src/fdm/Ash.cpp`): ash softens between 900 and 1300 °C, sticks to the nozzles of the high-pressure turbine and uses up the surge margin until the engine surges and flames out. Cold blades shed the glass and the engine can be lit again, as on [British Airways 9](https://en.wikipedia.org/wiki/British_Airways_Flight_009) and [KLM 867](https://en.wikipedia.org/wiki/KLM_Flight_867). Doses are set by the [Rolls-Royce guidance](https://old.wmo.int/aemp/sites/default/files/VA_Limits_Guidance_Rolls-Royce.pdf) (14.4 g s/m³ costs nothing) and [its ICAO talk of 2024](https://www.icao.int/sites/default/files/METP/Event%20and%20Workshop/QVA%20Workshop%202024/1-Jet-Engines-and-Volcanic-Ash-Rolls-Royce-Position-and-Guidance.pdf) (loss of thrust probable from about 45 to 324 g s/m³), **P**. How the dose divides into deposit and wear, how fast the glass flakes off, and the doses that block a pitot tube or blind the windshield are **E**.
* **Downburst**: the Oseguera-Bowles field, NASA TM-100632. The warning uses the F-factor; the thresholds follow FAA TSO-C117 in shape (**M**), averaged over 3 to 8 seconds.
* **Wake vortices**: Burnham-Hallock profile, strength from weight, span and speed (**D**), decay in turbulent air (**E**). The aircraft feels them at 11 points along the span, the tailplane and the fin.
* **Storm cells**: size 2.2 to 4.4 km, life 35 minutes, up to about 20 m/s of updraught: **E**, typical values of ordinary cells. Super-cells are not modelled.
* **Terrain warning**: closure-rate envelope as published for GPWS mode 2 (**M**), and a look ahead of 60 s (caution) and 30 s (warning) along the flight path (**E**).
