# Published figures for the A330, A340 and A380
**TC** = type certificate data sheets (UK CAA issue 1, 3 Feb 2026: `refs/airbus/tcds_a330|a340|a380`). **AC** = Airbus "Aircraft Characteristics" (Dec 2026: `refs/airbus/ac_*`), page of the PDF in brackets. Fuel at 0.8 kg/l. Speeds are not in the TC ("refer to AFM").

## Weights (t), highest variant first choice of the simulator
| type | MTOW | MLW | MZFW | engines | take-off thrust each | MCT each |
|---|---|---|---|---|---|---|
| A330-200 | 242 | 182 | 170 | Trent 772B-60 | 71,100 lbf | 63,650 lbf |
| A330-300 | 242 | 187 | 175 | Trent 772B-60 | 71,100 lbf | 63,650 lbf |
| A330-800 | 251 | 186 | 172 | Trent 7000-72 | 72,834 lbf | 65,005 lbf |
| A330-900 | 251 | 191 | 181 | Trent 7000-72 | 72,834 lbf | 65,005 lbf |
| A330-200F | 233 | 187 | 178 | Trent 772B-60 | 71,100 lbf | 63,650 lbf |
| A340-200 | 275 | see TC p. 13 | | CFM56-5C4 | 15,124 daN class | |
| A340-300 | 276.5 | 192 | 183 | CFM56-5C4 | see TC p. 22 | |
| A340-500 (-541/-542) | 372 / 380 | 243 / 246 | 230 / 232 | Trent 553-61 / 556A2-61 | 55,780 / 58,462 lbf | 44,359 lbf |
| A340-600 (-642/-643) | 368 / 380 | 259 / 265 | 245 / 251 | Trent 556-61 / 560A2-61 | 58,462 / 61,902 lbf | 44,359 lbf |
| A380-841/842 | 575 (WV008, 011) | 394 / 395 | 369 | Trent 970B-84 / 972B-84 | 348.31 / 356.81 kN, flat to 30 °C | |
| A380-861 | same | | | GP7270 | 332.44 kN, flat to 30 °C | |

MAC: A330 7.270 m, A340-200/300 7.290 m, A340-500/600 8.370 m. Datum 6.382 m ahead of the nose. Ceiling 41,450 ft (A330, A340-500/600). Crosswind A340-600: take-off 35 kt, landing 37 kt, gusts included; tail wind 10 kt.

## Fuel, usable litres (kg)
| type | wing | centre | trim | total |
|---|---|---|---|---|
| A330-200/800/900 | 91,300 | 41,560 | 6,230 | 139,090 |
| A340-300 (WV020 on) | 92,850 (74,280) | 42,420 (33,936) | 6,230 (4,984) | 141,500 (113,200) |
| A340-600 (-643) | inner 1/4 49,178 + inner 2/3 69,648 + outer 12,442 | 55,202 | 7,886 | 194,356 (155,484) |
| A340-500 (-542) | the same wing | 55,202 + rear centre 19,741 | 9,509 | 215,720 (172,576) |
| A380 | outer 2x10,340; feed 1/4 2x27,632; mid 2x36,461; inner 2x46,142; feed 2/3 2x29,349 | none | 23,698 | 324,339 (259,471) incl. 793 systems |

## Final approach speed at the maximum landing weight, full flaps, ISA (AC 3-5-0)
A330-200 136 kt (182 t), -200F 139 (187), -300 137 (187), -800 139.8 (186), -900 141.9 (191); A340-200 136 (185), -300 138 (192), -500 146 (246), -600 153 (265); A380 138 (395).
Take-off field length, landing field length and payload-range: `charts.json`, read from the vector paths of AC chapter 3 by `read_charts.py` (engine of each chart in that script).

## Landing gear (AC 7-2-0), m
| type | wheelbase main / centre | track | bogie: axle spacing, wheel spacing | nose wheel spacing | tyres main, bar | tyres nose, bar | load on main gear at MRW |
|---|---|---|---|---|---|---|---|
| A330-200, -800 | 22.180 | 10.684 | 1.981, 1.397 | .710 | 1400x530R23, 14.2 (-800 14.7) | 1050x395R16, 12.7 | 94.6 %, -800 92.6 % |
| A330-300, -900 | 25.375 | 10.684 | 1.981, 1.397 | .710 | 1400x530R23, 14.2 (-900 14.9) | 1050x395R16, 11.6 | 95.5 %, -900 93.8 % |
| A340-200 | 23.241 / 24.235 | 10.684 | 1.981, 1.397; centre 2 wheels .965 | .710 | 1400x530R23, 14.2; centre 10.9 | 1050x395R16, 13.1 | 93.6 % |
| A340-300 | 25.375 / 26.372 | 10.684 | the same | .710 | the same | 1050x395R16, 12.1 | 94.6 %, 277.4 t 93.8 % |
| A340-500 | 27.589 / 28.337 | 10.684 | 1.981, 1.397; centre 4 wheels 1.981, 1.176 | .814 | 1400x530R23, 16.1; centre 16.1 | 45x18.0R17, 14.1 | 92.1 to 92.7 % |
| A340-600 | 32.889 / 33.637 | 10.684 | the same | .814 | 1400x530R23, 16.1; centre 15 to 16.1 | 45x18.0R17, 13.9 | 92.3 to 93.5 % |
| A380 | wing gear 28.605, body gear 31.881 | wing 12.456, body 5.264 | wing 4 wheels 1.700, 1.350; body 6 wheels 1.700 + 1.700, 1.530 (1.550) | 1.050 | 1400x530R23 | 1270x455R22 | |
Ground clearances for several weights and centres of gravity: AC 2-3-0 (A330 p. 74-98, A340-200/300 p. 44-53, A340-500/600 p. 46-55, A380 p. 37-44). Turning radii with steering angles to 72 deg (A330) : AC 4-2-0, p. 318-322.

## Engines (P = published, D = derived, E = estimate)
| engine | take-off / continuous thrust | N1, N2, N3 at 100 % (rpm) | limits N1 / N2 / N3 | fan blades | source |
|---|---|---|---|---|---|
| Trent 772B-60 | 316.3 / 282.7 kN | 3900, 7000, 10611 | 99.0 / 103.3 / 100.0 | 26 | UK CAA sheet (`refs/engines/caa_3259`), blades: Aircraft Commerce |
| Trent 7000-72 | 324.0 / 289.2 kN | 2683, 8937, 13391 (Trent 1000) | 101.5 / 103.5 / 101.5 | 20 | `caa_3973` |
| CFM56-5C4 | 151.2 / 133.7 kN | 4784, 14460 | 104.2 / 105.0 | 36 (general knowledge) | `caa2/caa_3542`: 4985 rpm = 104.2 %, 15183 rpm = 105 % |
| Trent 556A2-61 | 260.1 / 197.3 kN | 3900, 9100, 13300 (E: one secondary source) | E: those of the Trent 700 | 26 | certificate not obtained |
| Trent 970B-84 | 348.3 / 319.6 kN | 2900, 8300, 12200 | 97.2 / 98.7 / 97.8 | 24 | `caa_4014` |
Fuel flows at 7, 30, 85, 100 % thrust and bypass ratio: ICAO databank (OpenAP copy). Loss of take-off thrust with speed: kept between two published formulas for the bypass ratio (`gen_engine.lapse_band`); a free fit had put the CFM56 8 % too strong at rotation speed.

## Take-off rotation
Airbus Safety First, "A focus on the takeoff rotation": 3 deg/s, lift-off 4 to 5 s after the start at about 10 deg; elevator moved directly by the stick on the A330ceo and A340-200/300 (rate limiter on the A330ceo and A340-200, tail protection on the A340-300 up to 3/4 stick), a commanded pitch rate on the A330neo, A340-500/600, A350 and A380.
Measured (BEA report on F-GLZU, A340-313E, 236.3 t, 8000 ft pressure altitude, about ISA+14, 4 kt tailwind, CONF 2, CG 32 %): V1/VR/V2 128/142/149; certified lift-off after 2989 m, 35 ft after 3318 m; with 2/3 stick lift-off 190 m later; certification rate 3.1 deg/s, in service 1.8 to 1.9 deg/s. This is the independent check of the A340-300, not used for tuning.
The A340-300 chart of the airport manual is about 7 % shorter than these distances and than the 3000 m Airbus quotes; the target for the A340-200/300 is therefore the chart x 1.07 (own decision). With the final values the model flies the BEA case with lift-off after 2993 m and 35 ft after 3342 m (+0.1 % and +0.7 %), and is still about 7 % longer than that target at heavy weights at sea level: between chart and flight manual the flight manual wins.

The landing chart of the A340-200 is 8 % (185 t) to 11 % (152 t) shorter than that of the A340-300 at the same weight. Both have the same wing, the same brakes and approach speeds within 1 kt, so one of the two charts belongs to another configuration. The A340-200 therefore uses the values found for the A340-300, and its landing test compares with the A340-300 chart (own decision); against its own chart the model needs 12 to 18 % more.

## Climb thrust
Published maximum climb thrust at 35,000 ft (Jenkinson, Civil Jet Aircraft Design, engine data table 3): CFM56-5C 33.7 kN at Mach .80 (deck: 33.6), Trent 772 68.4 kN at Mach .82 (set to it; the deck alone gave 71.1). For the other engines there is no figure; the ratio of climb to take-off thrust of the decks (.20 to .23) lies among those of the table (.20 to .24).

## Climb, cruise and descent speeds
Measured on many real flights (OpenAP, WRAP kinematic models, https://github.com/junzis/openap, file names a332, a333, a343, a388): climb at constant speed and then Mach A330-200 295 kt / .81, -300 298 / .80, A340-300 301 / .78, A380 317 / .84; descent 295 / .81, 292 / .81, 299 / .81, 300 / .83. The A330neo takes the values of the A330, the A340-500/-600 310 / .82 and 300 / .82 (E). Managed cruise: the Mach number of the payload-range charts (.82, .83, .85). The same data give the climb rates that type-climb compares: mean and 95 % range on the constant-speed part A330 1510 (1030 to 2060), A340-300 1300 (960 to 1980), A380 1480 (1020 to 1930) ft/min.
Range: the drag at zero lift is fitted to both ends of the payload-range chart; the estimate used for that flies 4.4 % and 2.4 % less far than the simulator and is corrected by these factors.

## Flare law
The A330, A340 and A380 change to the flare law at 100 ft (A350 of the simulator: 50 ft) and give a slight nose-down elevator order from 50 ft (flight manual wording quoted by pilots, https://www.pprune.org/1540676-post4.html); its size, 0.3 deg, is the most that fits the recording below.
Stick and elevator in the flare come from the flight recorder of the A330-302 B-18307, landed by hand at Taipei Taoyuan on 1 October 2016 (ASC-AOR-18-01-002, figures 1.11-2 and 1.11-3, digitised in `tests/fdm/recorded/tpe.json`): 13 deg of elevator for full stick (`flare_stick`; the elevator curve alone gives 10 to 12, height and attitude 13 to 15), damping 0.8 deg per deg/s. With the recorded stick the simulated A330-300 stays within 1.8 ft of the recorded height and 0.8 deg of the recorded attitude (root mean square, 90 ft to the runway). The A340-300 fits it (F-GLZC, Cayenne 2001: about half stick for 2 to 3 deg of attitude). A340-500/-600: the same numbers (E). A380: 15.5 and 1.3, between the A330 and the A350 (E).
Autothrust: only an automatic landing closes the thrust by itself (RETARD from 30 ft). Landed by hand, it holds the approach speed until the pilot pulls the levers to idle, also on the runway; the call RETARD comes at 20 ft, in an automatic landing at 10 ft. Nose wheel: 72 deg (A330, A340-200/-300), 75 (A340-500/-600), 70 (A380), the largest angles of the turning tables in AC 4-2-0.

## Turning on the ground
The turning radii of AC 4-2-0 (nose gear, wing tip, nose, tailplane tip at 20 to 75 deg nose wheel angle) are met within 5 % (test `type-turn`). For the A380 the side stiffness of the tyres (4.0 nose, 6.5 main and body gear, per radian) was fitted to that table. For the A330 and A340 the nose wheels' value (4.5 per radian) was fitted to the tables of all eight types; the largest remaining difference is the tailplane tip of the A340-200 (about 4.5 % too small).

## Speed limits after failures
Alternate law: 330 kt/M .82 for the A330 and A340, 310 kt/M .86 for the A380 (E). Direct law: 305 kt/M .80 and 310 kt/M .86 (E).

## Landing by hand
Test `type-hand`: a simulated pilot who holds the pitch attitude, corrects ten times a second, starts to pull at 48 ft and closes the levers at 25 ft, at 95 % of the maximum landing weight, in calm air and with 20 kt of wind 40 deg from the right plus turbulence. Expected: 0.5 to 5.5 ft/s (7 in turbulence), 200 to 900 m behind the threshold, clear of a tail strike.

## Automatic flap retraction
With the lever at 1 after take-off (1+F) the flaps retract by themselves before VFE is reached: 200 kt for the A330 and A340-200/-300 (VFE 215), 226 kt for the A340-500/-600 (VFE 233), 212 kt for the A380 (VFE 222). Pilot forums and study cards give 200 or 210 kt; it has to lie below the managed speed target of VFE - 5, otherwise a heavy aircraft, whose S speed is above that target, never leaves the configuration (E).

## Fuel system
Volumes: type certificates (UK CAA). A380 (l): outer 10 340, feed 1 and 4 27 632, mid 36 461, inner 46 142, feed 2 and 3 29 349, trim 23 698; the sum is the 323 546 l of the airport manual. A340-500/-600: outer 12 442 and inner 1+4 49 178, inner 2+3 69 648 per pair. A330, A340-200/-300: the certificate gives only the sum of the wing tanks; 3650 l for each outer tank from training notes.
Places: the part of the wing box between the spars that holds the share of each tank, counted from the root. For the A380 this gives 13.9, 21.5 and 29.2 m from the centre line for the mid, outboard feed and outer tanks; the FlyByWire A380X project (open source, https://github.com/flybywiresim/aircraft) has 14.0, 21.6 and 30.5 m.
A380 order of refuelling (feed 4.5 t, outer 4 t, feed 7 t, inner 5.5 t, feed full, mid, inner, outer), trim tank fuel by total fuel, and the levels at which transfers to the feed tanks start and stop (88 and 93 %; from the trim tank below 5.9 t, from the outer tanks below 4 t): figures of the same project, own code. Inner, then mid, then trim, then outer tanks. The trim tank only comes forward in flight.
A330 and A340: the centre tank refills the inner tanks when one is 2 t below full; the outer tanks drain into them below 3.5 t; trim tank aft above FL255 as before. A340-500/-600: with the centre tank empty, inner 2 and 3 help 1 and 4 until all are equal (E).
Jettison: A380 150 t/h, A340-200/-300 60 t/h down to 10 t, A340-500/-600 79 t/h down to 20 t (E). Transfer pumps 5 kg/s each, centre tank 7 kg/s per side (E). In-flight load relief transfers into the A380's outer tanks are not modelled.

## Minimum control speeds (estimates, supported by the take-off charts)
Below a certain weight V1, VR and V2 cannot become lower, and the curve of the take-off chart changes its slope from about 2 to 0.5..1.0. For the A380 this kink lies at 448, 418, 389 and 369 t (sea level, 2000, 4000, 6000 ft): the speeds there are in the ratio 1 : .966 : .932 : .907, exactly that of the square root of the thrust that is left at these heights, so the kink is the minimum control speed. V2 of the model at 448 t would be 137 kt, which gives VMCA = 137 / 1.1 = 124.5 kt (first estimate: 131; it made the take-off at 443 t 12 % too long). For the twins the charts are smoothed and the method gives only a direction (the kink of the A330-800 and -900 with equal engines lies 40 t apart): their values follow from thrust, engine arm, fin and tail arm, then moved within a few knots so that the lightest take-offs of the charts are met (A330-200 122 to 118 kt, A330-900 119 to 124 kt).

## Breaking strength
As on the A350 (see `aircraft/a350-900/fdm/SOURCES.md`, damage model): the limit loads are worked out at the start from the type's own masses, fuel, engines and air loads in the cases of CS-25; breaking comes at 1.5 times that, plus a few per cent. All types fly the same break-up tests (`fdm_test --dir=aircraft/<type> damage`). Differences that follow from the data, not from a setting: the A380 without its fin is almost neutral in yaw (long wing, short body) and drifts instead of swinging round; with the gear up the four-engined types rest on the inner nacelles. Load that bursts a tyre: 650 kN (nose) and 800 kN (main) as on the A350, for the larger nose tyres of A340-500/-600 and A380 in proportion to pressure and size, 950 and 1050 kN (E).

## Pilot's eye and view (AC 4-4-0)
A330/A340: 2.4 m behind the nose, 0.53 m from the centre line, 20 deg down and 25 deg up straight ahead. A380: 2.92 m, 0.53 m, 7.17 m over the ground; 19.5 deg down, 31 deg up. The nose outlines were corrected by 3 to 7 cm and the eye moved towards these angles. What is reached: A330/A340 15 deg down and 25 deg up from (2.30, 0.53, 1.05), A380 16 deg down and 28 deg up from (2.86, 0.53, 0.74): about 4 deg short downwards.

## Attitude on the approach (Airbus, "Aircraft data for visual aids calibration", October 2026)
Heights on a 3 deg glide path at the maximum landing weight, VREF + 5, CONF FULL, CG 30 %. H4 (m), height of the pilot's eye over the main wheels: A330-200 9.47, -300 9.77, -800 9.04, -900 9.19; A340-200 9.26, -300 9.35, -500 9.24, -600 9.60; A350-900 10.08, -1000 9.71; A380 9.52. With the geometry of the types this gives the pitch attitude, which fixes the lift at zero incidence (`att` in `specs.py`, shift `dcl0` in `gen_fdm.py`): A330-200/-300 4.2 deg, -800 3.2, -900 3.0; A340-200 3.8, -300 3.7, -500/-600 2.7; A380 1.2. Good to about 1 deg: 1.6 deg were taken off all of them, because the same calculation gives that much too much for the A350, whose attitude is known. `tools/attitudes.sh` compares the models with these values.

## Which wheels of a bogie touch first (photographs; the lever arms of the table above agree)
A330, A340: rear wheels hang lowest (+9 deg). A350-900: front wheels (-10 deg). A380: front wheels (wing gear -8, body gear -6). The angles are estimates.

## Autobrake, brake to vacate and overrun warnings (A380, A350)
Autobrake LO 1.7 and MED or 2 3.0 m/s2; LO starts 4 s and MED 2 s after the ground spoilers are out. A380: "3" 3.25 and HI 3.5 m/s2 (E). Brake to vacate and the runway overrun warnings follow the Skybrary article "Runway Overrun Prevention System (ROPS)"; 10 kt some 60 m before the chosen exit comes from pilots' reports, its deceleration of 2 m/s2 and the braking assumed for the predictions (3.15 m/s2 dry, 2.3 wet) are estimates fitted to what this simulator can do with full brakes. Not fitted to the A330 and A340. Test `type-rops`.

## Buffet boundary and the angle-of-attack protection at cruise Mach (26 December 2026)
Found by random flights: an A340-500 flown by hand at the highest altitude of its own flight computer could not hold 1 g without the protection coming in. The wing of the A340-500/-600 had been given the A330's lift limit at high Mach.
* Airbus Safety First 21 (January 2016), "Control your speed... in cruise": the recommended maximum altitude is the lowest of the service ceiling (300 ft/min), the 1.3 g buffet limit and the certified ceiling; only some heavy A340-500/-600 meet the buffet limit first. The angles for the protection and the maximum fall with the Mach number.
* Airbus flight test note, "Tuning AOA protections at high Mach number" (2023): the largest angle of normal law at high Mach is set where light buffeting begins.
* Flight International, 1 January 2002: A340-600 initial cruise altitude at maximum take-off weight clearly better than the target of FL330, buffet boundary better than predicted at all Mach numbers; 12 June 2001: wing area + 20 %, lifting ability + 40 %. FL330 at Mach .83 and about 360 t is a lift coefficient of .64.
* So `tune.json` "buffet" 1.15 for both: lift limit + 15 % from Mach .8 on (none below .5). Every type is now tested for 1.3 g with full stick at its highest altitude (`type-high`; all: `type-margin`).
* AAIB bulletin 6/2001 (A340-300 TC-JDN, 2 October 2000): the protection starts when the angle is reached, so the 0.2 deg by which the simulator starts it early now apply only below Mach .5 to .7. The flight itself is a test (`type-jdn`): height gained 2290 ft (2400), speed at the top 217 kt (205), nose-up 18 deg (15). Climb rate 9500 ft/min in still air against about 6000 recorded in severe turbulence; the weight is not given (204 t assumed).
* Not known: whether the protection of today's software still holds its angle with the stick neutral after a gust. The simulator leaves it after 0.6 s more than 1 deg below (E).
