# Open work
Good places to help. Everything here is known and not hidden: where the game simplifies, it should say so.

## Hardware
* Tried on two devices only: MacBook Pro (M5 Max, macOS 27.3) and iPad Pro 13 inch (M5, iPadOS 27.2). Reports from smaller Macs and other iPads are the most useful thing you can send.
* If memory gets tight: the ground tiles keep their properties (trees, water, ground kind) at 4 bytes a point (294 MB, `geoA` in `Terrain.mm`), the aerial pictures take 268 MB.
* If time gets tight: distance of houses and trees first (`SKY_TREES`, `SKY_HOUSES` to try it out), never anything of the aircraft.

## World
* The scenery ends outside the Alps. `pipeline/` makes new regions from open data; every country needs its own source of aerial photos.

## Flight computer
Missing: airways, departure and arrival routes, drift of the inertial systems. Holds: size and entry sectors follow ICAO and the wind; how the real computers shape them in detail (Honeywell and Thales differ) is not public, so the exact path is an estimate. A330 and A340: predictions use fixed climb and descent rates.

## Controls without any effect
* A350: the ring of the altitude knob has its effect only while turning (100 or 1000 ft steps), the audit lists it as dead.
* A330 and A340, maintenance panel: APU AUTO EXTING RESET, OVHT COND FANS RESET and TMR RESET light up and do nothing: what they would reset never trips here. The other entries of `report.py dead` work, but only in situations the audit does not play (a failed air data computer, manual cabin pressure, speaking on the radio, fuel jettison with ARM and ACTIVE together).
* A380: gatelink, cabin and avionics network servers, cabin satellite phone, landscape camera and the maintenance ground supply have no effect in the cockpit. The two tables move.

* Boeings: switches that move and are read by nothing, and lamps that never light, are listed type by type by `aircraft/common/boeing/cockpit/check.py <type>`. Most of them belong to radios (HF, selcal, the third audio panel), door lights, oxygen tests and maintenance panels.

## Pictures, later
Landing light beams and strobe flashes in fog and cloud; nose wheel shimmy; a voice for air traffic control outside the replies that exist.

## Physics
* Most published figures exist for the A350-900 (`docs/PHYSICS.md`). The other types are fitted to fewer, and the A340-200 and A330-800 to the fewest.
* Three departures from Sion 25 are refused by the co-pilot in the A330, A340 and 727 (high ground ahead). That is on purpose.
* Still off or a judgement: A380 climb to FL350 38 min at 575 t (indicative figure 28); lowest control speed in the air of the A340-300 107 kt (124.5) and 747 105 kt (118); 747 stall with flaps 5 3.5 % fast; 727 climb with an engine out and flaps 5 0.4 to 0.7 % too good; how far the nose drops in a stall is published only for the 747; control speeds of the A330neo have no published source; the wing tip of the 737 turns 2 cm outside the published circle (the only failing check of `type-turn`); the A350-900 passes 35 ft 2.8 kt below V2 with an engine out in CONF 3 at 283 t; A380 and A350-900 drift 26 to 34 m from the centre line after an engine failure at V1 (limit of the test 60 m); in direct law with full flaps the stick of the A350-900 does not quite hold the wings level against a fully held pedal; no partial lift dumping after the first main leg on all Boeings, but the source is only the 777 (check 737, 747, 727), and the 777 skips once more after some touchdowns at Sion; the A340-600 very rarely says TERRAIN AHEAD once while turning in for Milan; the drawn tails of the A330-200/-800 keep the older outline.
* Boeings: what is published and what is estimated is marked in `aircraft/common/boeing/data/<type>.md`, known deviations are at the end of `aircraft/common/boeing/PLAN.md`. The largest gaps: angles of flaps, slats and Krueger flaps, stability figures of the 757 and 767, positions of many small panels, the wording of rare messages.

## Where the work stands (28 December 2026)
* Flight dynamics of all 18 types gone over twice, over their whole range (`fdm_test --sweep`, `tools/sweep_all.sh`), against published figures; corrections and sources: `aircraft/common/boeing/FIGURES.md` and `PLAN.md`, `aircraft/common/airbus/DATA.md`, `aircraft/a350-900/fdm/SOURCES.md`. What is still off is listed below under "Physics".
* Fast forward 1, 2, 10, 100 times (`src/app/FastTime.mm`), back to normal by itself when something happens; on all devices.
* Clips (`src/app/Clip.mm`): the last five minutes are always recorded, kept clips can be watched in 3D and made into a video, on all devices.
* Small versions: 5.5 GB for Mac and iPad (`tools/ship_pad.sh`, `tools/squeeze.py`), 2.3 GB for the iPhone.
* All eighteen aircraft types and the Shift jet were gone over up close (outside views, wing window, gear, cockpits). 811 physics checks pass for the A350-900, between 180 and 345 more for each other type.
* Going back in time (`src/app/Rewind.mm`, `FlightModel::save/load`): once a second the whole state is kept for five minutes. A second flight from the same moment is the same to the last digit in calm air (`tests/fdm/rewind.inc`, all types). Views without a cockpit (`CamMode::Ahead`, `HeadUp`), destination page, landing points, challenges: `tests/scripts/play_*.txt`, `pad_play.txt`, `ipad_play.txt`.
* The pilot always has the last word (`Sim::leverHand`, `Sim::yourControls` in `Autopilot.mm`): a hand on levers, stick or autopilot buttons takes over from the co-pilot; levers to idle end A.FLOOR and TOGA LK, and the levers never jump. Test: `tests/scripts/pad_takeover.txt`, `easy_idle.txt`, `scProtect` in the physics tests.
* A340-500/-600: wing lift limit at high Mach corrected (`tune.json` "buffet", `DATA.md` last section); every type is tested at its highest altitude (`type-high`), and a recorded A340 incident is flown again (`type-jdn`).
* iPad: no flashing after a change of the internal resolution (`Renderer::resize`, `cs_carry`; measured with `tests/render/rescale.py`), light scenery (`tools/light_world.py`, airports in `TileStore::airport` stay sharp), no moving cars (`tools/still_cars.py`).
* iPhone: `Budget.phone` (Game.h), `viewK`, `pad.inset` (src/pad/main.mm). Looks right on the Mac at the size of an iPhone Air (`MICROJET_PHONE=1 MICROJET_VIEW=1231x567 MICROJET_INSET=78 tools/padtest.sh tests/scripts/phone_look.txt 80`). Every page without the graphics chip, also while somebody plays: `MICROJET_TABLET=1 MICROJET_PHONE=1 tools/norun.sh tests/scripts/phone_ui.txt 120` and `phone_fly.txt` (script command `touch`, main.mm). `KIND=iphone tools/install_pad.sh` installs it (2.3 GB: `tools/phone_world.py`, `tools/squeeze.py`). Not yet tried on a phone.
