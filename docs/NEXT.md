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

## Pictures, later
Landing light beams and strobe flashes in fog and cloud; nose wheel shimmy; a voice for air traffic control outside the replies that exist.

## Physics
* Most published figures exist for the A350-900 (`docs/PHYSICS.md`). The other types are fitted to fewer, and the A340-200 and A330-800 to the fewest.
* Three departures from Sion 25 are refused by the co-pilot in the A330 and A340 (high ground ahead). That is on purpose.

## Where the work stands (25 December, 23:00)
* All eleven aircraft types and the Shift jet were gone over up close (outside views, wing window, gear, cockpits): slat edges, fairing crease, gear parts through the skin, bay lining, stray paint lines are fixed. 586 physics checks pass.
* Flashing on the iPad after every change of the internal resolution: found and fixed (`Renderer::resize`, `cs_carry` in `taau.metal`; calmer control in `Game.h autoRes`). Measured on the Mac with `tests/render/rescale.py`; a slowed Mac made one change in three minutes. Still to be installed and checked on the iPad (`AUTORES=1 tools/ipad_run.sh tests/scripts/ipad_steady.txt 230`).
* The tablet and phone draw no moving cars (`Roads(world,still)`, `tools/still_cars.py`).
* iPhone: `Budget.phone` (Game.h), `viewK`, `pad.inset`, `Plat.inset` (src/pad/main.mm): the interface is laid out in a view of 567 points height and drawn smaller, clear of the camera edge. Looks right on the Mac at the size of an iPhone Air (`MICROJET_PHONE=1 MICROJET_VIEW=1231x567 MICROJET_INSET=78 tools/padtest.sh tests/scripts/phone_look.txt 80`). Not yet on a phone; `tools/install_pad.sh` and `ipad_sign.py device` still look for an iPad only.
* Then: iPad build and test, random tests, publish, iPhone.
