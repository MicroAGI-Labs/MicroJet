# Flight model against published A350-900 figures

Written by `tools/physics_report.py` from the physics tests (598 of 598 pass).

* **check**: nothing in the model was adjusted to this figure. Those at high airports come from the same Airbus charts as the tuned sea-level ones, so they test the effect of altitude only.
* **tuned**: an uncertain parameter (drag, the slip the anti-skid holds, thrust gain with speed) was chosen so that this group of figures fits.
* **input**: the figure, or the geometry that decides it, went into the model.

| quantity | published | this simulator | difference | relation | source |
|---|---|---|---|---|---|
| Take-off thrust per engine, sea level | 374.5 kN | 374.7 kN | +0.0 % | input | EASA TCDS E.111 |
| Fuel flow per engine, take-off | 2.819 kg/s | 2.889 kg/s | +2.5 % | check | ICAO databank 18RR079 |
| Fuel flow per engine, 85 % thrust | 2.306 kg/s | 2.383 kg/s | +3.3 % | check | ICAO databank 18RR079 |
| Fuel flow per engine, 30 % thrust | 0.801 kg/s | 0.826 kg/s | +3.1 % | check | ICAO databank 18RR079 |
| Final approach speed at 207 t | 140.0 kt | 140.0 kt | -0.0 % | input | Airbus Airport Planning 1-1 |
| Take-off field length, 170 t, ISA+15 | 1671 m | 1617 m | -3.2 % | tuned | Airbus Airport Planning 3-3-0 |
| Take-off field length, 220 t | 1824 m | 1840 m | +0.9 % | tuned | Airbus Airport Planning 3-3-0 |
| Take-off field length, 240 t | 1988 m | 2013 m | +1.3 % | tuned | Airbus Airport Planning 3-3-0 |
| Take-off field length, 260 t | 2353 m | 2328 m | -1.1 % | tuned | Airbus Airport Planning 3-3-0 |
| Take-off field length, 280 t | 2836 m | 2825 m | -0.4 % | tuned | Airbus Airport Planning 3-3-0 |
| Take-off field length, 250 t, ISA+15 | 2267 m | 2272 m | +0.2 % | tuned | Airbus Airport Planning 3-3-0 |
| Take-off field length, 220 t, 4000 ft | 1996 m | 2066 m | +3.5 % | check | Airbus Airport Planning 3-3-0 |
| Take-off field length, 245 t, 4000 ft | 2501 m | 2501 m | +0.0 % | check | Airbus Airport Planning 3-3-0 |
| Take-off field length, 190 t, 6000 ft | 1831 m | 1888 m | +3.1 % | check | Airbus Airport Planning 3-3-0 |
| Take-off field length, 230 t, 6000 ft | 2459 m | 2457 m | -0.1 % | check | Airbus Airport Planning 3-3-0 |
| Take-off field length, 215 t, 8000 ft | 2427 m | 2418 m | -0.4 % | check | Airbus Airport Planning 3-3-0 |
| Range, 53.7 t payload | 5800 nm | 5758 nm | -0.7 % | tuned | Airbus Airport Planning 3-2-1 |
| Range, 325 passengers | 8000 nm | 7949 nm | -0.6 % | tuned | Airbus Airport Planning 3-2-1 |
| Range, 25 t payload | 8550 nm | 8253 nm | -3.5 % | tuned | Airbus Airport Planning 3-2-1 |
| Fuel per km, mean of three weights | 6.486 kg/km | 6.337 kg/km | -2.3 % | tuned | EASA CO2 database, 1.650 at 283 t, floor area 300 m2 (E) |
| Landing field length, 157.5 t | 1615 m | 1683 m | +4.2 % | tuned | Airbus Airport Planning 3-4 |
| Landing field length, 185.7 t | 1825 m | 1859 m | +1.9 % | tuned | Airbus Airport Planning 3-4 |
| Landing field length, 205 t | 1974 m | 1988 m | +0.7 % | tuned | Airbus Airport Planning 3-4 |
| Landing field length, 205 t, 2000 ft | 2076 m | 2061 m | -0.7 % | check | Airbus Airport Planning 3-4 |
| Nose gear turn radius, 20° steering | 86.0 m | 84.9 m | -1.3 % | input | Airbus Airport Planning 4-2 |
| Nose gear turn radius, 72° steering | 31.6 m | 31.9 m | +1.0 % | input | Airbus Airport Planning 4-2 |
| Wing tip radius, full steering | 47.0 m | 46.9 m | -0.3 % | input | Airbus Airport Planning 4-2 |
| Load on the main gear, 283 t, CG 29.5 % | 92.5 % | 92.5 % | -0.1 % | input | Airbus Airport Planning 7-2 |
| Roll rate, full sidestick | 15.0 °/s | 14.9 °/s | -1.0 % | input | Airbus normal law |

The 9 checks differ by 1.9 % on average, 3.5 % at most.

## The other aircraft
Difference from the charts of the Airbus airport manuals, mean / largest (number of figures). Four uncertain numbers of each type (drag clean and with flaps, tyre slip under the anti-skid, thrust loss with speed) were chosen so that take-off, landing and range fit; approach speed and turn radii follow from figures that went into the model. So this shows how well one set of numbers fits all weights, heights and temperatures; it is not an independent proof. A340-200 and -300: the take-off chart was raised by 7 %, because it is that much shorter than the flight-manual distances in the BEA report on F-GLZU; the simulator flies that case with +0.1 % (lift-off) and +0.7 % (35 ft), and is longer than the raised chart at heavy weights.

| aircraft | take-off length | landing length | range | approach speed | turn radii | certified fuel per km | all tests passed |
|---|---|---|---|---|---|---|---|
| A350-1000 | 3.0 % / 7.8 % (8) | 3.4 % / 3.4 % (1) | 0.8 % / 0.9 % (2) | 0.0 % / 0.0 % (1) | 1.9 % / 2.9 % (9) | 0.2 % / 0.2 % (1) | 91 of 91 |
| A330-200 | 2.4 % / 5.3 % (8) | 0.1 % / 0.1 % (2) | 3.2 % / 3.3 % (2) | 0.0 % / 0.0 % (1) | 1.1 % / 2.4 % (7) | - | 104 of 104 |
| A330-300 | 2.5 % / 5.3 % (8) | 0.5 % / 0.5 % (1) | 3.7 % / 3.8 % (2) | 0.0 % / 0.0 % (1) | 1.0 % / 2.0 % (7) | - | 103 of 103 |
| A330-800 | 3.0 % / 6.6 % (8) | 2.1 % / 4.0 % (2) | 3.0 % / 4.5 % (2) | 0.0 % / 0.0 % (1) | 1.1 % / 2.8 % (7) | 1.5 % / 1.5 % (1) | 105 of 105 |
| A330-900 | 2.4 % / 6.4 % (8) | 0.8 % / 1.4 % (2) | 4.1 % / 5.1 % (2) | 0.0 % / 0.0 % (1) | 0.8 % / 1.8 % (7) | 1.0 % / 1.0 % (1) | 105 of 105 |
| A340-200 | 8.2 % / 10.9 % (8) | 5.6 % / 6.8 % (2) | 0.0 % / 0.0 % (2) | 0.0 % / 0.0 % (1) | 1.7 % / 4.5 % (7) | - | 111 of 111 |
| A340-300 | 8.0 % / 10.5 % (8) | 4.7 % / 5.0 % (2) | 1.0 % / 1.0 % (2) | 0.0 % / 0.0 % (1) | 0.8 % / 2.7 % (7) | - | 114 of 114 |
| A340-500 | 2.1 % / 4.4 % (8) | 0.5 % / 0.7 % (2) | 1.2 % / 1.2 % (2) | 0.0 % / 0.0 % (1) | 0.8 % / 2.1 % (7) | - | 111 of 111 |
| A340-600 | 1.9 % / 2.5 % (7) | 0.6 % / 0.6 % (2) | 0.0 % / 0.0 % (2) | 0.0 % / 0.0 % (1) | 0.8 % / 1.7 % (7) | - | 110 of 110 |
| A380-800 | 2.4 % / 7.7 % (8) | 0.5 % / 0.9 % (2) | 0.3 % / 0.4 % (2) | 0.0 % / 0.0 % (1) | 1.5 % / 2.5 % (6) | - | 110 of 110 |

## A second check, reported by others
Pitch angle at the moment of lift-off, flown by the co-pilot in calm air at Geneva: 7.3° at 212 t, 7.8° at 250 t, 8.5° at 280 t (4.0° at 170 t, where flaps 2 are used). iniBuilds, the maker of an A350 for Microsoft Flight Simulator, [reports](https://msfsaddons.com/2026/12/12/inibuilds-a350-v2-welcome-video-control-response-msfs-2024/) roughly 7° at medium weight from a full-flight simulator. Nothing here was adjusted to it. It is a second-hand figure without weight or flap setting, so it is only a rough check.

## A recorded incident, flown again (26 December)
British investigators described what an A340-300 (TC-JDN) did at 36,000 ft on 2 October 2000 after turbulence had taken its angle of attack to the protection and nobody touched the stick (AAIB bulletin 6/2001). The simulator's A340-300, with the protection rule of that time, does nearly the same by itself:

| | flight recorder | simulator |
|---|---|---|
| Height gained | 2,400 ft | 2,290 ft |
| Speed at the top | 205 kt, Mach 0.67 | 217 kt, Mach 0.68 |
| Highest nose attitude | 15° | 18° |
| Highest climb rate | about 6,000 ft/min | 9,500 ft/min |

The climb rate does not fit. The report does not give the weight (204 t assumed: the one whose highest altitude is the reported 37,000 ft), and the real flight was in severe turbulence, the simulated one in still air. The same work showed that the A340-500 and -600 reached the protection far too early at high Mach; their wing is corrected, and every type is now tested for the 1.3 g it needs at its highest altitude. Sources: `aircraft/common/airbus/DATA.md`.

## Fuel economy: an error found on 25 December
The [EASA CO2 database](https://www.easa.europa.eu/en/domains/environment/easa-aeroplane-co2-emissions-database-0) gives the certified fuel per km of the A350-900, A350-1000, A330-800 and A330-900 (ICAO Annex 16 Volume III: three weights, best level and speed). It had not been used before, and against it the A350-900 used 8 % too little fuel in the cruise, the A350-1000 5 % and the A330neo 3 %. The range test had hidden this: it flew the 200 nm diversion at Mach 0.85 at FL250 and so kept too much fuel in reserve. Lift-dependent drag and the drag rise were raised for all types and the clean drag fitted again; flap drag was left alone. The certificate divides by a power (0.24) of the cabin floor area, which is not published: 300, 341, 250 and 280 m2 are estimates, and 3 % in the area changes the result by 0.7 %. After this the figure is an input for the A350-900 and A330neo; for the A350-1000 it is nearly a free check, because its drag hardly had to be changed.

## What this does not show
* Handling (control feel, Dutch roll, flare, ground effect) rests on general wide-body data (NASA CR-2144 for the 747, DATCOM-type estimates). Airbus does not publish the A350 derivatives or control-law gains.
* No comparison with Microsoft Flight Simulator: there is no Mac version (it can only be streamed with a subscription), and no measured performance figures for its A350 were found. Whether this model is more accurate than that one is open.

Origin of every parameter: `aircraft/a350-900/fdm/SOURCES.md`.
