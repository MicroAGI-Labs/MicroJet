# Flight dynamics of the 737-800 and 727-200 against published figures (28 December)

Names of the sources as in `data/<type>.md`.

## 737-800
FCOM D6-27370-866 (737-800, CFM56-7B26, short-field version; pages of the PDF): p.341 V speeds, p.314 one-engine go-around gradient, p.385-388 climb, N1, p.389 buffet, p.390 and 397 long range cruise and holding, p.399-401 landing distances, p.436-439 one engine out. Checked by `type-run` (`figures` in `specs.py`). D = fitted to these tables, E = judgement.
* V2 and V2 - VR against weight (`v2_k`, `v2_vr`): VR/V2 114/130 kt at 48.8 t, 137/147 at 66.4 t, 151/158 at 79 t with flaps 5 (D). V1 is .987 to .99 of VR.
* Cruise fuel: friction drag follows the Reynolds number with the exponent .15 (`re` in `tune.json`, skin friction law), then every height fits; the drag rise begins .012 later (D). Long range fuel 60 to 80 t within 4 %; at 40 t the model still burns 4 to 10 % less than the table.
* Engine out: windmilling engine .40 m2, rudder 4e-5 per deg2, flaps 1/5/15 .003/.006/.010 more drag (D). A bigger windmilling area (1.6 m2) fits the go-around alone but costs 7,000 ft of engine-out ceiling (p.436) and too much fuel on one engine (p.437, 439): not used.
* Idle descent: 280 kt from 29,000 to 15,000 ft takes 38/43/48 nm at 50/60/70 t (p.396). With the lower friction drag that needs an idle thrust that is gone at about 250 kt (`idle_ram_loss` .5, D); standing and fuel unchanged.
* Climb thrust: `clb_n1c` from the rates of climb at 280 kt (D). N1 gauge: `n1_droop`, in flight and at high power the real fan turns up to 6 % slower than this deck for the same thrust; standing still G-JZHL (70 % = 50.7 kN, 89 % = 95.2 kN) stays right (D).
* Buffet: highest lift at Mach .75 and above x 1.12, shaking from .91 of that angle (D: CL .79 at 1.3 g, .80 at 1.5 g).
* Autobrake: waits and then builds up 1.27 m/s2 per second (D: fits 1, 2, 3 and MAX together). All Boeings use it.
* Lift near the ground half of the lattice value (`ge_gain`): lift-off at 7.4 deg, training manual 8 (E). Trim of flaps 1 and 5 so that running the flaps out needs little trim (E: no figure found).

## 727-200
Checked by `type-run` (`figures` in `specs.py`). D = fitted, E = judgement.
* Take-off speeds: each flap setting has its own again (flaps 15 had those of flaps 5); field length flaps 15 1,801/2,139/2,555 m at 72.6/79.4/86.2 t, AC 150/5325-4A 1,787/2,140/2,542. 131/145 kt at 71.5 t (dl1141), 138/151 at 77.6 t (pa759). V1 = VR from 71 t up, as in both reports.
* Drag: flaps 5 +.012, 15 +.008 (D: climb-limit weights of FAA AC 150/5325-4A with the 2.7 % of 14 CFR 25.121(b)), 30 +.021, 40 +.050 (D: drag/lift .142 and .174, NASA CR-114678). Windmilling engine .50 m2 (E; the engine face has .8 m2). Flaps 5 is still .5 to .7 % too good at the climb limit: more drag there makes the 95 t take-off longer than the chart.
* Idle thrust: `idle_ram_loss`; standing 3.74 kN, 1.56 kN at 143 kt (NASA). At 250 kt almost nothing is left.
* Speedbrakes: 45 deg with every flap setting (sys p.30). Blow-down (sys: at high speed, no figure) from 300 kt with the dynamic pressure (`spoiler_blowdown_kt`, E): 27 deg at VMO.
* Buffet at height: 1.37 g at 59 t, FL390, M .80 (twa841 p.23) by an early start of the shaking (`buffet_start` .45 of the stall angle); the highest lift stays, because the same aircraft reached CL 1.08 (on 144.9 m2) near M .73 in its pull-out. Low speed buffet there at 175 kt.
* Manoeuvring speeds: VREF + 65, 55, 25, 15 kt with flaps UP, 2, 5, 15 (NTSB AAR-04/02 p. 2: a crew announces 137 and 152, 162, 192, 202 kt at 159,000 lb; before 62, 52, 22, 12). Above 80 t up to 10 kt more (`man_heavy`, D): without them the bug lies in the amber band at 95.1 t (222 against 224 kt); two tables made for simulators, weak, give 210 kt up to 176,000, 220 up to 191,000 lb and 235 above. Now 232 kt at 95.1 t.

## 747-400
* V2 - VR: 13 kt at 250 t (TAIC 03-003: VR 130, V2 143, flaps 20), 9 kt at 370 t, straight line between (`v2_vr` in `specs.py`).
