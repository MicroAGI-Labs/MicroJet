<p align="center"><img src="docs/pictures/hero.jpg" alt="MicroJet: an A350 of the microagi fleet above the Alps" width="100%"></p>

<h1 align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/microjet-logo-white.svg"><img src="assets/brand/microjet-logo-dark.svg" alt="microjet" height="64"></picture></h1>

<p align="center"><b>An open-source flight simulator for the Mac and the iPad.</b><br>
Nineteen airliners, the real Alps, and a cockpit where the switches do something.<br>
Made over the Christmas holidays by one person giving short directions and Claude doing the building.</p>

<p align="center"><a href="#play-it-on-a-mac">Play it</a> · <a href="https://github.com/MicroAGI-Labs/MicroJet/releases/latest/download/making-of.mp4">Watch the making-of</a> · <a href="docs/MANUAL.md">Manual</a> · <a href="#on-the-ipad">iPad</a> · <a href="#how-it-was-made">How it was made</a></p>

## Play it on a Mac
You need a Mac with Apple silicon (M1 or newer), macOS 15 or newer and about 9 GB of free space. Open *Terminal*, paste this line and press Return:

```bash
curl -fsSL https://raw.githubusercontent.com/MicroAGI-Labs/MicroJet/main/install.sh | bash
```

It downloads 5.5 GB into the folder `MicroJet` in your home folder and starts the game. An interrupted download continues when you run the line again. To remove the game, delete the folder.

**Short of space?** The small version loads 2.3 GB: all 18 aircraft in the same quality and sharp runways and taxiways at every airport, with simple land everywhere else:

```bash
curl -fsSL https://raw.githubusercontent.com/MicroAGI-Labs/MicroJet/main/install.sh | bash -s -- --small
```

In the normal version every aircraft is complete and runways, taxiways and stands are sharp at all 11 airports; the land gets simpler with the distance from them. For full detail everywhere, with Mont Blanc and the Matterhorn from close up, take the whole scenery (31 GB to load, about 36 GB of free space):

```bash
curl -fsSL https://raw.githubusercontent.com/MicroAGI-Labs/MicroJet/main/install.sh | bash -s -- --alps
```

> The game is not signed with a paid Apple developer account. The line above avoids macOS's warning. If you load the files with a browser instead, macOS blocks the first start: open *System Settings → Privacy & Security* and choose *Open Anyway*.

## The first flight
Press **Fly now**. You stand on the runway with everything set. *Easy* (stick, thrust, flaps and gear, the rest is looked after) or *Realistic* (every switch is yours) is chosen above it and counts for every flight; the physics are the same.

| Key | |
|---|---|
| **W / S** | thrust up / down |
| **↓ / ↑**, **← / →** | nose up / down, roll |
| **G**, **F / V** | landing gear, flaps out / in |
| **Space**, **R** | wheel brakes, reverse thrust |
| **Z**, **0** | autopilot, panel for speed, heading and altitude |
| **Enter** | the co-pilot takes over, from take-off to landing |
| **C**, **1–9**, mouse | views: cabin, straight ahead, head-up display, outside, and back |
| **'** | fly to another airport: a list, nearest first |
| **Backspace** | 20 seconds back and try again, also after a crash |
| **.**, **,** | fast forward: 2, 10, 100 times, and back |
| **/**, **Shift /** | keep the last 30 seconds as a clip, watch clips in 3D |

A line at the top always tells the next step. Everything else is in the [manual](docs/MANUAL.md): flight plans, cold and dark starts, failures, weather, game controllers.

## What is in it
<p align="center"><img src="docs/pictures/fleet.jpg" alt="The nineteen aircraft and their paint schemes" width="100%"></p>

* **Aircraft:** Airbus A350-900 and -1000, A330-200, -300, -800 and -900, A340-200, -300, -500 and -600, A380-800; Boeing 727-200, 737-800, 747-400, 757-200, 767-300ER, 777-300ER and 787-9. Each has its own numbers, cockpit and paint. The nineteenth is the Shift jet.
* **Two ways of flying:** an Airbus has a sidestick and computers that keep it inside its limits. A Boeing has a yoke, moving thrust levers, trim and a stick shaker, and it stalls when you ask for it. The 727 has round dials and a third seat with the flight engineer's panel.
* **Physics:** flight dynamics on top of [JSBSim](https://github.com/JSBSim-Team/jsbsim), with flight computers, engines, hydraulics, electrics, fuel, brakes, ice, ground effect and wake turbulence written for this project. 811 automatic checks; [how close it comes to published A350 figures](docs/PHYSICS.md).
* **Damage:** every main part has the strength that certification asks for. Overload it and that part bends or comes off, there, at that load, and the aircraft flies on without it, or does not.
* **Cockpit:** displays, overhead, flight computer, checklists, radios, warnings and 71 failures. Buttons are clicked with the mouse or tapped with a finger.
* **Another try:** after a crash, or at any time, go back 10 seconds to 5 minutes and fly it again. Every landing gets points. Three quick flights are challenges, the co-pilot can take over at any moment, and any airport within reach is one click away.
* **Fast forward:** 2, 10 or 100 times faster through the quiet parts while the autopilot or the co-pilot flies, with the full physics. When something happens or you are needed, time returns to normal by itself with a sound and says why.
* **Clips:** the last five minutes are always recorded. Watch them again in 3D from any side, in slow motion, keep the best seconds, and make a video of them. The same on Mac, iPad and iPhone.
* **World:** Switzerland and its neighbours from open aerial photos and elevation data, with buildings, forests, airports, traffic, volumetric clouds, storms, snow and night. Live weather if you want it.
* **Renderer:** its own, in Metal, with ray-traced reflections and shadows.

<p align="center"><img src="docs/pictures/cockpit.jpg" alt="Evening approach to Zurich" width="49%"> <img src="docs/pictures/breakup.jpg" alt="Pulling up too hard at 465 knots" width="49%"></p>
<p align="center"><img src="docs/pictures/headup.jpg" alt="Head-up view without the cockpit, on approach to Zurich" width="49%"> <img src="docs/pictures/again.jpg" alt="After a crash: go back and try again" width="49%"></p>

## On the iPad
<p align="center"><img src="docs/pictures/ipad.jpg" alt="The iPad app near the Matterhorn" width="70%"></p>

The same game, the same physics and the same cockpit, with a stick, thrust lever and rudder for your fingers. Made for an iPad Pro with M-series chip and iPadOS 18 or newer; tested on a 13-inch iPad Pro M5.

Apple only allows apps from outside the App Store if you sign them yourself. For that you need a Mac with Xcode, your own (free) Apple ID and a cable:

```bash
git clone https://github.com/MicroAGI-Labs/MicroJet.git && cd MicroJet && tools/setup.sh
```

```bash
tools/install_pad.sh
```

With a free Apple ID the app opens for seven days; then run `tools/install_pad.sh app` again. Details: [docs/IPAD.md](docs/IPAD.md).

There is also an **iPhone layout** (experimental, meant for phones with 12 GB of memory such as the iPhone Air): `KIND=iphone tools/install_pad.sh`. It takes 2.3 GB on the phone with all 18 aircraft, 1.1 GB with only the A350, and it also has to be installed with a cable from a Mac with Xcode. So far it has only been tested on a Mac at the size of that phone, not on a phone itself.

## Build it yourself
With the Command Line Tools (`xcode-select --install`), Xcode is not needed:

```bash
git clone https://github.com/MicroAGI-Labs/MicroJet.git && cd MicroJet && tools/setup.sh
```

This sets up the build tools in the folder, compiles everything, loads the aircraft and scenery and makes `MicroJet.app`. Shaders and aircraft files can be changed without compiling. Good places to start:

* [How it is built](docs/ARCHITECTURE.md) · [Add an aircraft](docs/ADD_AIRCRAFT.md) · [How the cockpits work](docs/COCKPITS.md) · [Open work](docs/NEXT.md)
* Paint your own livery: `aircraft/common/liveries/schemes.py`, then `tools/bake_liveries.sh`
* Tests: `tools/all.sh` (flight model, all aircraft, whole flights between the airports)

Pull requests are welcome.

## How it was made
MicroJet is a holiday project. One person at [MicroAGI](https://www.micro-agi.com) wrote to Claude (Anthropic's AI model, in Claude Code), and Claude planned, wrote, drew, measured and tested everything on one MacBook Pro.

Three messages set the direction, and a fourth, on 26 December, asked for the Boeings:

1. *Create the most realistic flight simulator you can, running locally on this computer.*
2. *The plane and its physics come first: at real loads, real parts come off in the right places.*
3. *Bring it to the iPad Pro.*
4. *Add the Boeings from the 727 on, with the same physics and looks.*

In total it took about 60 short messages, some of them only "continue", plus some test flights and feedback, from the evening of 21 December to 27 December 2026. In that time Claude took about 15,000 steps: a little over three million characters of C++, Objective-C++ and Metal, and 2.7 million of Python for models, scenery and tests. The aircraft you fly, their cockpits, their sounds and the renderer were made from nothing for this project. Flight dynamics build on JSBSim, vehicles and parked aircraft are open 3D models, and the scenery comes from open map data.

<p align="center"><img src="docs/pictures/making.jpg" alt="Test pictures from the first two days" width="100%"></p>

## What it is not
* Not for training or navigation. Systems follow public documents; where those say nothing, behaviour is estimated. Several such places are listed in the documents.
* Not a whole Earth. It ends outside the Alps.
* Not compared side by side with Microsoft Flight Simulator, so we claim nothing about that.
* Tested on two devices only: a MacBook Pro with M5 Max and an iPad Pro M5. On smaller Macs, or when yours gets hot, choose *Settings → Graphics → Cool*. Please [tell us](https://github.com/MicroAGI-Labs/MicroJet/issues) how it runs on yours.

## Licence
Code, aircraft and sounds: [MIT](LICENSE). Names, logos and liveries, map data and works of others have their own terms: [NOTICE](NOTICE.md) and [sources and licences](docs/LICENCES.md).

Scenery: © swisstopo · © OpenStreetMap contributors (ODbL) · IGN France (Licence Ouverte 2.0) · contains modified Copernicus Sentinel data · Copernicus DEM © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH, provided under COPERNICUS by the European Union and ESA · Sentinel-2 cloudless 2016 by EOX (CC BY 4.0).

Not connected with Airbus, Boeing, Rolls-Royce, GE Aerospace, CFM International, Pratt & Whitney, Apple or Microsoft. Their names are trademarks of their owners.
