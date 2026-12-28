# MicroJet: the manual

A flight simulator for Apple-silicon Macs with the Airbus A350-900 and -1000, A330-200/-300/-800/-900, A340-200/-300/-500/-600 and A380-800 and the Boeing 727-200, 737-800, 747-400, 757-200, 767-300ER, 777-300ER and 787-9, set in Switzerland and the neighbouring Alps. Its renderer, flight-control laws, autopilot, cockpit displays and sound are written for this project; the equations of motion come from JSBSim.

## Start
Double-click `MicroJet.app`. It reads `data/`, `aircraft/` and `src/render/shaders/` from the folder it sits in, so keep them together. The first start takes a little longer while the shaders are compiled.

* **Easy or Realistic**, above *Fly now*, counts for every flight you start: *Easy* leaves you stick, thrust, flaps and gear and looks after the rest, *Realistic* gives you every switch. The aircraft and the air behave the same in both. **Esc** changes it during a flight, or lets the co-pilot fly.
* **Fly now** is the quickest way to fly: you stand on the runway with everything set. See the next section.
* **Quick flights** on the first page start at once; three of them are challenges (an engine fails after take-off, no engine at all, a strong crosswind). *Surprise me* picks one. **Plan a flight** lets you choose aircraft, airport, runway, time, month, weather (or the live report), fuel and payload. The month changes the sun, the snow line, the temperature and the colours of the forests.
* With all keys: *Plan a flight → Start flight*, then **P** (parking brake off), **T** (take-off thrust), pull **↓** gently at "Rotate", **G** (gear up).
* A flight plan to the chosen destination is loaded for you: once airborne, **Z** (autopilot) follows it.
* **Enter** hands the whole flight to the co-pilot, from wherever you are: take-off, climb, cruise, approach, landing and braking. Enter again, a firm pull on the stick, a hand on the thrust levers (**W**, **S**) or the autopilot button (**Z**) gives it back; a message says whether the autopilot is still on. *Plan a flight* has a "Co-pilot flies" switch too.
* **From stand to stand:** at Geneva, Zurich, Basel, Milan and Turin a flight can begin parked at a stand with cold engines (*Plan a flight → Parked at a stand*). **\\** starts and stops the pushback, **Shift \\** starts the engines, and green lights and the map on the left tablet show the way to the runway. After landing they lead to a free stand. The co-pilot can do all of it. Some of the other stands are taken by parked aircraft. Stands at a terminal have a boarding bridge that docks at the door and pulls back before pushback. Loaders, catering, fuel and baggage trains serve your aircraft; they clear the stand first when you ask for pushback (about 45 seconds) and come back after you park.
* **Autopilot for the mouse:** **0** opens a panel with speed, heading, altitude and climb rate. Change a number and it is flown; the thrust levers go where the autothrust needs them. **O**, **U** and **I** do the same with the keys.
* **Change where you are going:** **'** (on the iPad *FLY TO*, also in the pause menu) lists all airports the aircraft can land at, nearest first. One click plans the new route from where you are. Below the list you choose who flies there: you, the autopilot, or the co-pilot with the landing. *Esc → Skip to the landing* puts you ten miles before its runway. Or do it as the crew does: **-** brings the flight-plan screen closer (MFD on the A350 and A380, MCDU on the A330 and A340), **=** the tablet, whose *FLT OPS* page has a map and a search. Click any screen to come closer, click its buttons, type into its fields; **Esc** or a right click goes back.
* **Ground warnings on the approach** ("too low, terrain", "too low, gear", "too low, flaps") come as in the real aircraft when gear or flaps are missing, or when you are too near the ground for the distance to the runway. A line on the screen says which of them it is.
* **Too slow?** With autothrust available the aircraft gives full thrust by itself, whatever the levers say, as the real one does (A.FLOOR, then TOGA LK). Levers to idle (**S**) or autothrust off (**N**) end it, and the thrust follows the levers again.
* **Fast forward:** with the autopilot or the co-pilot flying, choose **2×**, **10×** or **100×** at the top left (move the mouse and the buttons appear), or press **.** for faster and **,** for slower. It is the same flight with the same physics, only sooner. Time goes back to normal by itself, with a falling two-tone sound and the reason in words, as soon as you are needed: stall or overspeed, an engine failure or any other damage, a warning, the autopilot letting go, the time to descend, the approach, the landing. By hand 2× is possible.
* **Cold and dark:** at a stand, *Cold and dark* leaves the aircraft without power. Start batteries, APU, fuel pumps and engines from the overhead panel (key **4**), or let **Shift \\** do it.
* **Take-off data:** flaps, thrust (FLEX or TOGA) and speeds fit the runway, weight, wind and temperature. The T.O page of the centre display shows the length needed and the heaviest weight allowed, and the game says so when the runway is too short.
* **Go back and try again:** **Backspace** goes back 20 seconds, at any time and after a crash. The pause menu and the crash report offer 10 seconds to 5 minutes. After damage the time counts from the first thing that broke. Everything returns as it was (speed, fuel, systems, broken parts), and 3, 2, 1 gives you time to take the controls.
* **Clips and replay:** the last five minutes of every flight are always recorded. **/** (on the iPad and iPhone *CLIP*) keeps the last 30 seconds as a clip; **Shift /** (hold *CLIP*, or the pause menu) opens the page with all clips. There, or from the landing card and the crash report, watch them in 3D: drag to go round the aircraft, choose cabin, tower or fly-by, jump along the time line, ¼ to 2 times the speed. The time line is red from where something broke. *Video* makes a film of it with sound: on the Mac in *Movies/MicroJet*, on the iPad and iPhone to share. A clip takes about 1 MB a minute and can be watched with any later version. Clips lie in *Library/Application Support/MicroJet/Clips*, on the iPad in *Files → MicroJet → Clips*; put one from a friend there and it appears in the list. Smoke and wreckage are drawn anew from the recorded forces, so single puffs look a little different each time.
* **Views:** **C** (on the iPad *VIEW*) goes from the cabin to straight ahead, the head-up display without the cockpit, outside, the wing, and back to the cabin; a row of buttons shows them for a few seconds. **Shift C**, or holding *VIEW*, returns to the cabin at once. **E** steps through all outside cameras.
* **How was the landing?** After every landing you get points out of 100 for sink rate, centre line, touchdown point, speed and bounces, and *Land again* goes back to one minute before the touchdown. The best landing by hand is kept.
* Hands-off landing: quick flight on final → **J** (approach mode), **Z** (autopilot). At "Retard" bring the levers back with **S**.
* The airports are alive: other aircraft stand where the aerial photo shows them, with boarding bridges, baggage trains, service vehicles and ground crew, and about 95,000 cars and lorries stand where they were photographed. Those parked vehicles do not move.
* The roads are in use (on the Mac; the iPad saves this for the aircraft): cars and lorries drive on about 40,000 mapped routes on the correct side, more at rush hour and few at night, with headlights and tail lights in the dark. About 28,000 road and railway bridges and 8,000 tunnel and underpass entrances stand in 3D. The traffic does not stop at junctions, and there are no trains.
* **It breaks where the load is too high.** Every part has the strength its certification asks for. Pull too hard, fly too fast, land too hard or drag a wing tip and the part that is overloaded bends or comes off, and the aircraft flies on (or not) without it. A report tells what broke, when and under which load.
* **Failures** (pause → *Failures*): engines, systems, flight controls, gear, structure and weather, one by one or at random. The cockpit reacts with the warnings and checklists of the real type.
* **Weather bites:** ice on wings and engines, a volcanic ash cloud (*Failures*) that chokes the engines until they have cooled outside it, thunderstorm cells with hail, lightning and downbursts, and the wakes of other aircraft. Weather radar, windshear and terrain warnings work. The co-pilot flies around storms, waits, or goes to another airport.
* Other airliners cross the sky with lights and contrails. They show on the map display (TCAS) and keep their distance; *Settings* can switch them off.
* Every switch in the cockpit can be clicked or turned with the mouse wheel, and does what it does on the real aircraft as far as public descriptions tell: radios with real frequencies and spoken replies, datalink clearances, electronic checklists, 36 computer reset buttons, oxygen, fire handles, taxi cameras and the rest. **H** shows all keys. **Esc** pauses.
* Joysticks and game controllers are picked up automatically.

The game needs about 5.5 GB on disk, 2.3 GB in the small version and about 31 GB with the whole scenery. What was tested used up to 15 GB of memory on a Mac with plenty of it.

**Computer getting hot, loud or slow?** *Settings → Graphics*:
* **Cool**: 40 pictures a second, trees and houses reach 60 % as far, simpler clouds, a little less sharp. The aircraft and the runways keep every detail.
* **Balanced** (as delivered): 60 pictures a second, the whole picture.
* **Full**: as many pictures as the screen can show, up to 120. The graphics chip then hardly ever rests.

| Whole MacBook Pro (M5 Max), same flight, 2904 x 1672 | Pictures a second | Power |
|---|---|---|
| Full | 116 | 97 W |
| Balanced | 60 | 56 W |
| Cool | 40 | 35 W |
| game not running | | 15 W |

The screens in the cockpit are drawn at the full size of your display in all three modes, so they stay sharp in Cool as well.

Below the three buttons every value can be set by itself. *Less when hot* follows the temperature state that macOS reports: when the Mac is hot, the game goes down to 40 pictures and simpler scenery (30 when it is very hot), and back a minute and a half after it has cooled down. In menus, during a pause and behind another window it draws 30 pictures a second.

Still too slow: *Sharpness → Fast*, and lower *Terrain and scenery detail* to 2. On a MacBook Pro with M5 Max (2904 x 1658, no limit from the screen) *High* gave between about 50 and 200 pictures a second: lowest in the cockpit on a runway, highest outside in flight. The same scene varied by a factor of two between runs, so close other heavy programs. At its best *Fast* gave about 150 to 230 and *Native* 65 to 135 (`tools/maxfps.sh`).

![Evening approach to Zurich](pictures/cockpit.jpg)

## Easy flying: runway, keyboard, nothing else to do
Press **Fly now**. The two rows below it change the airport and the weather (wind and gusts are shown). The runway is the longest one into the wind.

| Key | |
|---|---|
| **↑ ↓ ← →** | stick (**↓** = nose up; *Settings* can turn it round) |
| **W / S** | thrust up / down |
| **F / V** | flaps out / in |
| **G** | landing gear |
| **A / D** | rudder, steering on the ground; in the air about 60 % of the pedal, with **Shift** all of it |
| **Space**, **R** | wheel brakes, reverse thrust after landing |
| **C**, **1–9**, mouse | views |
| **'** | fly to another airport |
| **Backspace** | 20 seconds back and try again |
| **/** | keep the last seconds as a clip |
| **Enter** | the co-pilot flies; again: you fly |

* A line at the top tells the next step and its key: hold **W**, lift the nose at the right speed, gear up, flaps up, and later slow down, flaps, gear, flare. The strip below shows thrust, flaps, gear and the nearest runway.
* You start by hand. When you want help, **Z** switches the autopilot on, **N** the autothrust, and **0** opens a panel for both. The first officer looks after lights, altimeter, anti-ice, spoilers and autobrake.
* **Stalling it:** like the real A350 it does not stall while its flight computers work: with the stick held back it stops at the highest safe angle and lowers the nose by itself. To stall it, choose **Esc → Failures and damage → Control computers (direct law)**, close the throttle at 15,000 ft or higher and hold **↓**. To recover, press **↑** first, then add thrust.
* Nothing is simplified in the air. Wind, gusts, turbulence, engine, stall, flutter and damage are the same as in every other flight. The keys only move the stick more gently (hold **Shift** for full travel); in the flare of an Airbus a held **↓** pulls further while the ground still comes up fast, as a hand would.
* The key letters **P**, **Y**, **L** and **\\** are off in this way of flying. *Realistic* brings them back.

## Landing an Airbus by hand
* **Speed.** With the autothrust on, the aircraft holds the approach speed until *you* pull the thrust levers to idle. That is the meaning of the voice "RETARD" at 20 ft: levers to idle now. If you leave them forward, the aircraft keeps its speed, floats along the runway and may climb away again, as the real one does. In *Easy* flying the other pilot closes them for you. A Boeing closes its levers by itself.
* **Attitude.** In flight a released stick keeps the path. Close to the ground (below 50 ft on the A350, 100 ft on the A330, A340 and A380) it moves the nose directly, as on any other aircraft. At about 30 to 40 ft pull gently, a third of the way on the A350, a little less than half on the others, and hold it there; do not push. Without a pull it touches down hard.
* **After the touchdown** keep the stick a little back and let the nose come down slowly, then reverse thrust.
* **On the iPad** a small sign above the thrust lever tells what the thrust does ("AUTOTHRUST ON, holds 138 kt", "LEVER TO IDLE NOW"), one above the stick who moves the nose ("BY HAND", "FLARE", "TOO SLOW"). Amber means that the aircraft interferes or wants something from you.
* **An engine fails on an A330 or A340.** Flown by hand, the aircraft leans about 5 degrees to the dead engine, slips and turns slowly to that side; nothing worse happens. Press the pedal (**A** or **D**) on the side to which the blue mark under the bank pointer has moved until the mark is back in the middle, then turn the rudder trim on the pedestal, or switch the autopilot on: it holds the rudder and trims it. In *Easy* flying the other pilot does it. The A350 and A380 hold the rudder by themselves.

## Flying a Boeing
727-200, 737-800, 747-400, 757-200, 767-300ER, 777-300ER and 787-9 are flown differently from the Airbuses, as in reality:

* **The yoke is in the way?** *Settings → Control columns* (on the iPad *Yokes*) or **Shift + Y** hides both columns, so that the screens behind them are free. The controls work as before.
* **The yoke moves the elevator, no computer holds the attitude.** Every change of speed, flaps or thrust wants a new trim: **Page up / Page down** (on a MacBook **fn ↑ / fn ↓**) trim the nose up and down, *TRIM ▲ ▼* on the iPad. In *Easy* flying, and with the co-pilot, the other pilot trims for you; in *Realistic* you do. *Settings → Trim* changes that. It is the same on Mac, iPad and iPhone. The 777 and 787 hold their path by themselves and ask for trim only when the speed changes.
* **They stall.** Before that the stick shaker rattles. Lower the nose (**↑**), then add thrust. Nothing prevents a pull that is too hard either.
* **The thrust levers move** when the autothrottle works. Putting a hand on them (**W**, **S**) takes over. The 727 has no autothrottle: on it you, or the co-pilot, set the thrust.
* **Flaps have the numbers of the real lever**, for example 1, 5, 15, 30, and each has a speed at which the next one is due; the hints at the top name it.
* **The autopilot** has the buttons of its type: CMD, LNAV, VNAV, LVL CHG or FLCH, V/S, LOC, APP. The panel on key **0** and on the iPad shows the same names. The 727 has neither VNAV nor an autothrottle: there you choose heading or route, and climb or descend with a fixed speed (IAS) or a fixed vertical speed. The 737 lands by itself only when both autopilots are on; the 727 never does.
* **Locks and tests.** The fire switches of the 757, 767, 777 and 787 stay locked until there is a fire, the fuel control switch is at CUTOFF, or you press the small button beside them. LOCK OVRD of the 777 and 787 frees the gear lever on the ground. The cargo bottles need two steps: ARM the hold, then DISCH. Test buttons do what they do in reality: the radio altimeter runs to 100 ft, the command bars swing out, the weather radar shows its colour bands, COMM TEST lets you hear the empty channel.
* **Starting by hand** (AUTOSTART OFF, and always on the 727, 737, 757 and 767): wait for 25 % core speed before you move the fuel lever. Fuel below about 21 % means a hot start, and below about 18 % it costs the engine some thrust for good.
* **Instruments that can be wrong.** On the 727 a compass system set to FREE drifts by about 11 degrees an hour, and the other pilot's compass card shows you the difference. The alternate static source reads a little high. A standby horizon caged in a turn needs minutes to right itself.
* **The 727 is flown by three.** Its flight engineer's panel (fuel, electrics, hydraulics, cabin pressure) works; the engineer keeps the three fuel tanks level without being asked. When the generator behind the essential power fails, the captain's instruments go dark and the engineer needs about four seconds to turn the selector to another one. Ailerons, elevators, rudders and spoilers have a switch for each hydraulic system; without any of them the cables still move ailerons and elevators, heavily. The APU runs on the ground only. On long cold cruises ice builds up on the fuel filters: the ICING light comes on and the engineer uses fuel heat for a minute. Without any hydraulics the pneumatic brake handle on the main panel stops the aircraft with the air of a bottle, and one press on RAIN REPELLENT keeps that windshield clear for about a minute. With both yaw dampers off it swings from side to side at height, as the real one does.
* The head-up display is standard on the 787 and an option on the 737; in the other types the head-up view is there for the fun of it.

## Change it
* New aircraft or variants: [docs/ADD_AIRCRAFT.md](ADD_AIRCRAFT.md)
* How it is built: [docs/ARCHITECTURE.md](ARCHITECTURE.md)
* Data sources and licences: [docs/LICENCES.md](LICENCES.md)
* After code changes run `tools/make_app.sh`. Shader and aircraft-file changes only need a restart.

* How close the flight model is to published A350-900 figures: [docs/PHYSICS.md](PHYSICS.md), written by `tools/physics_report.py`
