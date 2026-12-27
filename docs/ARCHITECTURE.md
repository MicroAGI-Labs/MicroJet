# MicroJet – architecture & contracts

Native macOS (Apple-silicon) flight simulator. C++20 / Objective-C++ (ARC), Metal, no Xcode required (Command Line Tools only,
Metal shaders are compiled at launch from source). Built with CMake+Ninja from `.venv/bin/{cmake,ninja}`.

    src/core      property bus, maths, json, asset loading (no Apple UI deps)
    src/fdm       JSBSim wrapper, control laws, autoflight, systems      -> static lib `skyfdm`   (headless, unit-testable)
    src/avionics  cockpit displays drawn with CoreGraphics/CoreText      -> static lib `skyavionics` (headless, PNG-testable)
    src/render    Metal renderer          src/audio  AVAudioEngine       src/app  window, input, menus
    aircraft/<id> self-contained aircraft package (see below)
    data/world    baked terrain           pipeline/  python bakers       tools/ dev tools     tests/

## Frames & units  (EVERYTHING metric unless the property name says otherwise)
* **Aircraft frame** (all aircraft geometry, GLB vertices, contact points, eye points, JSBSim structural frame but in METRES):
  X aft from nose tip, Y to starboard (right), Z up. Z=0 is the centre of the constant fuselage section. Right-handed.
  GLB files store vertices directly in this frame (no Y-up conversion).
* **World frame**: Swiss LV95 (EPSG:2056) metres. x=east, y=north, z=up (MSL). Right-handed.
* Attitude: heading clockwise from true north, pitch + nose up, roll + right wing down (degrees on the bus).

## Property bus  (`src/core/PropertyBus.h`)
Name -> double (and name -> string) store; the ONLY coupling between modules. Animations, displays, audio and HUD read it; the FDM and
systems write it; inputs write `controls/*`. Resolve names once to an integer handle, then access is an array read. Unknown names read 0 / "".

### Inputs (written by app/input, read by FDM)
| property | meaning |
|---|---|
| controls/pitch, controls/roll, controls/yaw | -1..1 (+ pull/nose-up, + right, + right pedal) |
| controls/tla-1, controls/tla-2 | thrust lever: -1 full reverse, 0 idle, 0.70 CLB detent, 0.85 FLX/MCT, 1.0 TOGA |
| controls/flaps | lever 0,1,2,3,4 (= 0,1,2,3,FULL) |
| controls/gear | 1 down, 0 up |
| controls/speedbrake 0..1, controls/spoilers-armed 0/1 | |
| controls/autobrake 0 off, 1 LO, 2 MED, 3 RTO or HI, 1.25 BTV (A350, A380), 2.25 "3" (A380) | |
| controls/brake-left, controls/brake-right 0..1, controls/parking-brake 0/1 | |
| controls/autobrake | 0 off, 1 LO, 2 MED, 3 MAX (RTO) |
| controls/tiller -1..1 | nose-wheel tiller |
| controls/engine-master-1, -2 | 0/1; controls/engine-start (selector 1 = IGN/START) |
| controls/light-{landing,taxi,strobe,beacon,nav,logo,wing} 0/1, controls/light-dome, controls/light-panel 0..1 | |
| ap/cmd/... | momentary buttons, FDM side consumes & resets to 0: ap1, ap2, fd, athr, loc, appr, exped, spd-push, spd-pull, hdg-push, hdg-pull, alt-push, alt-pull, vs-push, vs-pull, disconnect, athr-disconnect, toga |
| ap/target-spd-kt, ap/target-mach, ap/target-hdg-deg, ap/target-alt-ft, ap/target-vs-fpm | FCU windows |
| nav/ils/* , nav/active/* | supplied by the nav database module (below) |

### Outputs
`pos/`: lat-deg lon-deg alt-msl-m alt-msl-ft alt-ind-ft(QNH corrected) agl-m ra-ft ground-elev-m world-x world-y
`att/`: pitch-deg roll-deg hdg-true-deg hdg-mag-deg track-true-deg track-mag-deg fpa-deg p-dps q-dps r-dps turn-rate
`vel/`: ias-kt cas-kt tas-kt gs-kt mach vs-fpm u-mps v-mps w-mps wx-mps wy-mps wz-mps (world) accel-kt-per-s
`air/`: alpha-deg beta-deg alpha-prot-deg alpha-floor-deg alpha-max-deg sat-c tat-c isa-dev-c qnh-hpa density wind-dir-deg wind-kt wind-e-mps wind-n-mps wind-u-mps turb qbar-pa cl cd
`acc/`: nx ny nz  (g, nz=1 level)
`surf/` (deg, + = trailing edge DOWN; spoilers + = up): aileron-l-in aileron-l-out aileron-r-in aileron-r-out elevator-l elevator-r rudder(+ TE right) stab(+ nose-up trim i.e. LE down)
  flap-deg flap-pos(0..1) flap-fowler(0..1 extension) slat-deg slat-pos(0..1) droop-nose-deg spoiler-l1..l7 spoiler-r1..r7
`eng/1|2/`: n1 n2 n3 (%), thr(%) egt-c ff-kgph thrust-kn epr oil-press-psi oil-temp-c oil-qty vib rev-pos(0..1) fan-rpm fan-angle-deg running(0/1) starting fuel-used-kg
`gear/nose|left|right/`: pos(0 up..1 down&locked) door(0..1) compression-m wow wheel-speed-radps wheel-angle-deg steer-deg(nose) bogie-pitch-deg(left/right) brake-temp-c slip load-n
`gear/ground-type` 0 paved 1 grass 2 water
`fuel/`: total-kg left-kg right-kg centre-kg     `mass/`: gross-kg cg-pct-mac cg-x-m
`spd/`: vls vmax vfe-next vapp f-speed s-speed green-dot v1 vr v2 vsw(alpha-max speed) valpha-prot vref ; `spd/target-kt` active managed/selected target
`ap/`: ap1 ap2 fd athr(engaged) athr-active spd-managed hdg-managed alt-managed fd-pitch-deg(bar) fd-roll-deg(bar)
   strings: ap/fma/thrust ap/fma/vert ap/fma/vert-armed ap/fma/lat ap/fma/lat-armed ap/fma/land ap/fma/app-cat ap/fma/appr ap/fma/msg
`fbw/`: string fbw/law ("NORMAL","ALTN","DIRECT"), string fbw/phase ("GROUND","FLIGHT","FLARE"); high-aoa-prot high-speed-prot bank-prot
`warn/`: stall overspeed gear-not-down config master-warn master-caut pull-up sink-rate bank-angle terrain windshear ws-ahead(1 caution 2 warning) ; strings `ecam/line/0..9` ("COLOR|TEXT"; colour in RED,AMBER,GREEN,CYAN,WHITE)
`ice/`: slat-mm wing-mm tail-mm fan-1|2-mm lip-1|2-mm detected(0/1/2) ; `air/`: lwc(g/m3) hail shear-f(F-factor) wake-roll ; `wx/shear-ahead`(0..3) `wx/shear-ahead-nm` `nav/terrain-ahead-s`(0 = clear for a minute)
`dmg/`: any, wing-cut-l|r (m from the centre line, 99 = whole), eng-1|2-on, tyre-N, scrape-*, fuel-leak-*, hail, radar, load ratios, strings with the report; counters `dmg/snd/*` and `dmg/*-seq` start a sound each time they grow
`fail/<id>` = 1 causes a failure (list: `Damage::catalog()`, the *Failures* page shows the same one); `fail/random` = chance of random failures
`callout/`: string callout/last + callout/seq (increments) e.g. "V1","ROTATE","2500","50","RETARD". RETARD: at 20 ft (10 ft in LAND) once, then until the levers are at idle. "BANK ANGLE" only with `systems.bank_callout` (no Airbus has it).
Autopilot off: `ap/disc-seq` (one cavalry charge each: three bursts, repeated every 1.2 s when it goes on), `ap/disc-cut` (silenced: second press, MASTER WARN; a sound event with `"cut": group` ends that group), `ap/off-warn` 1 = by the stick button (one charge, AP OFF 9 s), 2 = any other way (repeats until `ap/off-ack`, X or MASTER WARN), `ap/athr-off-warn` the same for autothrust; `warn/crc` = the repeated chime (not for the autopilot); `ui/voice-male`
`sys/`: elec, hyd (green-psi yellow-psi), bleed, press (cabin-alt-ft diff-psi cabin-vs-fpm), apu (running n egt) , doors…
`sim/`: time-utc-s(day seconds) paused crash(0/1) crash-reason(string) touchdown-seq touchdown-fpm
`nav/ils/`: tuned dist-nm loc-dev(-1..1 full scale, + fly right) gs-dev(+ fly up) course-deg freq ident(string) loc-valid gs-valid
`nav/active/`: ident(string) dist-nm brg-deg xtk-nm eta-s ; route waypoints: nav/route/count, nav/route/i/{lat,lon,ident,alt-ft}, nav/route/active

## Aircraft package  `aircraft/<id>/aircraft.json`
```jsonc
{
 "id":"a350-900", "name":"Airbus A350-941", "engines":"2 x RR Trent XWB-84",
 "fdm": {"model":"fdm/a350-900.xml", "control_laws":"airbus-fbw", "autoflight":"airbus", "limits":{...}, "gains":{...}},
 "models":[ {"file":"model/exterior.glb","where":"exterior"}, {"file":"model/cockpit.glb","where":"interior"} ],
 "animations":[ // applied to GLB nodes by name; several per node compose in order
   {"node":"FlapInboardL","type":"rotate","axis":[0,1,0],"pivot":[x,y,z],"prop":"surf/flap-deg","table":[[0,0],[40,38]]},
   {"node":"...","type":"translate","axis":[..],"prop":"..","factor":1.0,"offset":0},
   {"node":"...","type":"visible","prop":"eng/1/n1","min":20,"max":1e9},
   {"node":"...","type":"spin","axis":[..],"pivot":[..],"prop":"eng/1/fan-angle-deg","factor":1} ],
 "materials": { "<glTF material name>": {"kind":"paint|glass|display:<screen-id>|emissive|metal|rubber", ... } },
 "displays": { "suite":"a350", "screens":[ {"id":"PFD_L","size":[1024,768]} ... ] },
 "views":[ {"name":"Captain","type":"cockpit","eye":[x,y,z],"yaw":0,"pitch":-8,"fov":60}, {"name":"Chase","type":"external","distance":90} ...],
 "lights":[ {"name":"nav-left","type":"nav","pos":[..],"dir":[..],"cone":110,"color":[1,0,0],"intensity":..,"prop":"controls/light-nav","pattern":"steady|strobe|beacon"} ],
 "sounds":[ {"file":"sounds/x.wav","loop":true,"gain":{"prop":"eng/1/n1","table":[[..]]},"pitch":{...},"where":"exterior|interior|both","pos":[..]} ],
 "exhaust":[...], "wingtips":[[..],[..]] }
```
`"prop"` may be an expression list `{"sum":[["a",1.0],["b",-1.0]]}`. Tables are piecewise linear & clamped. Rotations are right-handed about axis (degrees).
Adding an aircraft = adding a folder (`docs/ADD_AIRCRAFT.md`); a variant names a `"base"` package and lists only what differs (`src/core/AircraftPackage.h`). Code changes are needed only for a new control-law family or display suite (both are registries keyed by the string).
GLB: glTF 2.0 metallic-roughness PBR, textures embedded or alongside (PNG/JPG), KHR_materials_emissive_strength allowed, node names stable.

## C++ interfaces
```cpp
// src/core/PropertyBus.h
class PropertyBus { public: int id(const std::string&); double get(int) const; void set(int,double);
  double get(const std::string&) const; void set(const std::string&,double);
  std::string str(const std::string&) const; void setStr(const std::string&, const std::string&); };
// src/fdm/FlightModel.h
struct GroundSample { double elevation_m; double nx,ny,nz; int type; };                 // normal in ENU
struct WindSample  { double e,n,u; double turb; };                                      // m/s ENU, turbulence 0..1
struct EnvCallbacks { std::function<GroundSample(double latDeg,double lonDeg)> ground; std::function<WindSample(double latDeg,double lonDeg,double altM)> wind;
                      double qnh_hPa=1013.25, isa_dev_C=0; };
struct InitState { double latDeg,lonDeg,altM,hdgTrueDeg,iasKt; bool onGround; bool enginesRunning; double fuelKg,payloadKg; int flaps; bool gearDown; };
class FlightModel { public: static std::unique_ptr<FlightModel> create(const std::string& aircraftDir, PropertyBus&, EnvCallbacks, const std::string& overridesJson="");
  virtual bool reset(const InitState&)=0; virtual void step(double dt)=0; };             // fixed internal 1/120 s or finer sub-steps
// src/avionics/DisplaySuite.h
class DisplaySuite { public: static std::unique_ptr<DisplaySuite> create(const std::string& suite, PropertyBus&, const std::string& aircraftDir);
  virtual std::vector<std::string> screens() const=0; virtual void draw(const std::string& screenId, CGContextRef, int w,int h,double t)=0; };
```

## Checks against real recordings
`tests/fdm/recorded/*.json` holds curves read off the plots in accident reports. `fdm_test --replay <file>` flies the recorded stick, `tools/replay.py [jnb lhr] --png <out>` draws both together, `fdm_test recorded` runs the pass/fail checks (allowed deviations stand under `check` in each file). `fdm_test --pitch-n1` prints pitch and N1 on a 3° approach.

## Renderer in short (`src/render`)
Reverse-Z G-buffer -> ray-traced sun shadows, ambient light and reflections of the aircraft (Metal ray tracing, temporal + a-trous filter) -> `lighting.metal` -> volumetric clouds, haze -> glass, rain, vapour (`vapor.metal`) -> own temporal upscaler (`taau.metal`) -> head-up displays (`fs_hud`, at full size, after the upscaler: before it their symbols were moved with the landscape and smeared) -> bloom, tone curve, UI.
* Exposure is automatic (histogram). Colours are pre-exposed.
* Terrain: quadtree of 256x256 height tiles and ASTC images streamed from `data/world` (`Terrain.mm`); `HeightQuery` is the CPU copy used by physics and cameras.
* `src/app/Effects.*`: contrails (Schmidt-Appleman), flap and tip vortices, tyre smoke, spray, earth and mud beside the runway, water blown up behind the engines, vortices from the ground into the intakes, heat haze, wipers. Positions come from the aircraft package (`effects.json`, `exhaust`, `wingtips`, `vortex`).
* `src/app/Traffic.*`: 13 other airliners within 66 nm. They fly straight at semicircular levels (some climb or descend), change level when they would come within 6 nm and 1000 ft of the player, and are drawn with the outside model of the player's aircraft (nearest three within 24 km), lights and contrails. Output: `tcas/count`, `tcas/<i>/x-nm|y-nm|rel-ft|vs-fpm|level` (1 proximate, 2 traffic advisory), `tcas/ta`. There are no resolution advisories. Script: `traffic <nm> <bearing from track> <ft above> [<turn from own track>]` places one, `traffic -1` switches all off. A module outside `src/fdm` asks for a voice call with `callout/request` + `callout/request-now`.
* Automatic resolution (`autoRes` in `main.mm`): steps the internal resolution 100/90/80/70 % when the GPU time stays above the frame time and back when there is room. The output size never changes, the histories are kept.
* White balance (`wb` in `Renderer.mm`): partial adaptation to the colour of the sky and sun light, stronger inside the flight deck. `SKY_WB=1` prints it. At a low sun the camera adapts a little more, so white paint stays white and the sky keeps its blue.
* Storm towers (`stormfn.h`): the cells of `src/fdm/Air.cpp` drawn as clouds with anvil and rain curtain (`Frame.storm*`); the same cells drive turbulence, radar and the co-pilot.
* External cameras (`Renderer::external`): the taxi and tail cameras on the displays are small renders of the same scene. `eyeOff.w = 1` marks them: no temporal history, full instead of checkerboard ray tracing.
* Runway glow at night: `Frame.rwy[8]` holds the nearest runways, `litGround` (`common.h`) lights the ground next to them; aprons get flood light from the ground class.
* Bright clouds and snow: the brightest tenth of the picture limits the exposure (`Lh`), but never below what sunlit white paper needs.
* Clouds (`cloudfn.h`, `clouds.metal`): `cs_weather` prepares a coverage map (32 m cells) when the cover changes. Below about 60 % cover the patches break up into single cumulus, dome-shaped, 1-2 km wide; above that they are layers. The cloud base follows the terrain averaged over 15 km (`Terrain::buildRelief`, `liftAt`), so cumulus forms above the Alps and not inside them; `Terrain::cloudLift` gives the same number to the flight physics (turbulence in cloud). At a low sun `odFar` takes the light lost in distant clouds from the shadow map.
* Colourless grey ground that no map marks as paved gets asphalt detail instead of grass (`fs_terrain`, `vs_grass` in `terrain.metal`).
* Cloud light at low sun (`cloudfn.h`): `skyAbove` lights cloud tops with the clear sky above them, not with the sky measured below the deck; `grazing` weakens the diffuse sunlight through a deck when the sun is low; `odFar` adds the shadow of clouds farther away.
* Seasons (`Sim::setDate`, `seasonSnowLine`, `seasonPlants`, `inSeason`): the month sets the sun's path, the height of lying snow (lower on north faces, less on steep rock), the temperature, dull meadows, autumn colours and bare broadleaf trees and larches. Script command: `month 1..12`. The aerial photos themselves are from summer.
* `controls` in the package can have `"alt": {"when": <prop>, "prop", "step", "range"}`: the knob turns another property while `when` is on (V/S or FPA, speed or Mach).
* Colours: aerial photos are display pictures, not reflectance; `orthoAlb` (`common.h`) turns them into albedo (darker mid-tones, limited saturation). Water takes its colour from the photo (`bake.py` `deep_water` only replaces lakes more than 125 m from the shore), so rivers and glacier lakes keep theirs. Forest pixels take their sun shadow at crown height (`crown` in `lighting.metal`), otherwise the canopy in the height map shades itself. Night windows are sparse points (`scenery.metal`). `post.metal` adds contrast around middle grey in daylight only (strength set in `Renderer.mm`, less under overcast and in the cockpit). The references were free photos from Wikimedia Commons with a known viewpoint.

* Props (`Props.mm`, `vs_prop` in `model.metal`): about 95,000 vehicles, parked aircraft and bridge parts from `data/world/props.bin`, drawn instanced per 24-byte item with four levels of detail; aircraft are drawn from further away and cast shadows in all cascades. Models: `aircraft/common/ground/props.py` (vehicles, bridges) and `planes.py` (aircraft: emblems and lettering are removed there, on both sides). `ONLY=<name>` builds a part into `props/test.glb` for a quick look.
* Road traffic (`Roads.mm`): every vehicle's position is a function of the clock, so there is no simulation state and nothing to save. Vehicles are drawn up to 3.6 km away, their lights up to 16 km at night. `SKY_ROADS=1` prints the counts. Script command for a free camera at Swiss coordinates: `geo e n z azimuth pitch fov`.
* Ground crew (`aircraft/common/ground/crew.py`): every frame of a movement is a mesh with the same vertex order; the vertex shader blends two neighbouring frames.
* Ambient occlusion outside (`cs_ao`): half resolution, horizon based. A sample must use the position of the pixel that was read, otherwise slanted surfaces shade themselves.

* Small package (iPhone, `install.sh --small`): any model or packed picture may lie there as `<file>.lz` (LZMA in blocks of 4 MB, format in `Common.mm` above `unpackFile`); read files through `mapFile`, ask for sizes with `fileBytes` (pictures that were left out are in `data/cache/sizes.txt`), otherwise a new reader does not find them.
* Memory (budget for the iPad about 5.5 GB for the whole program): aircraft pictures as ASTC files made ahead (`TexCache`, `tools/bake_textures.sh` after a change of pictures), terrain tiles and houses in small vertex formats, scenery in one packed file per kind (`PackedWorld`, `tools/pack_world.sh`). `SKY_MEM=1` prints what the graphics chip holds, `tools/mem.sh tablet` the total. Changing the aircraft releases the old one first (`loadAircraft` in `Game.h`).
* Computer only (`Game.h`): `Settings::gfx/fps/ease`, `macPace()` (pictures per second: setting, heat, menu, another program in front), `macTick()` (reads `thermalState`, up at once, down after 90 s; `SKY_HEAT=0..3` tries it), `Renderer::lightClouds`, `Scenery::relieve`. Measured by `tools/power.sh` in watts of the whole computer; milliseconds say little, because the graphics chip lowers its clock when it has less to do.
* Screens of the flight deck (`fs_screen`, `Frame::lateScr`): `cs_light` draws only their dark glass and reflections; their light is added to the finished picture at full size, after the upscaler, like the head-up display. So they are as sharp as the monitor allows at every sharpness setting, and moving numbers leave no trail. `cs_lum` still counts them, or the flight deck would get brighter at night. `SKY_OLDSCREENS=1` shows the old way.
* Lettering on the panels: the scene is drawn smaller than it is shown, so `fs_model` picks the texture level for the shown size (`bias`), and 0.7 levels finer (`Frame::sharpIn`); that equals a picture drawn at full size (`tests/scripts/sharp.txt`).
* Glitter in the distance: roofs, trees, field edges and town lights smaller than a picture point are hit only by some of the shifted samples of the upscaler. `cs_taau` threw them away each time a sample missed them, and at night a lamp jumped by up to 222 of 255 from one picture to the next with the camera standing still. Now what was seen is kept (`calm`, computer only) for land, trees and houses more than 250 m away, unless something nearer was in front of the point a picture ago (`pdepth`, copied after the upscaler). `SKY_CALM=0` shows the old picture; `tests/scripts/flicker.txt` with `tools/flicker.py` finds such places, `flicker on` / `flicker report` in a `--uitest` script does it in the real game loop.
* Size and settings change only between two pictures (`A.wantSize` in `Game.h`): inside a picture the program would wait for itself.

## Where the time goes (`Renderer.mm`)
* `tools/prof.sh <script>` prints the time of every step (each in its own command buffer), `tools/maxfps.sh` the highest frame rate of the real game loop. The graphics chip lowers its clock when it has little to do, so compare steps with one that did not change (for example "upscale"), not milliseconds between two runs.
* Compare two versions only in alternate runs (`tools/maxfps.sh`, `tools/maxfps.sh old`, and again): on 24 December both versions ran at about half the rate of the evening before, for a reason not found (a 60 W charger was connected while the Mac drew 90 W, and another program was busy). In alternate runs the new version was 1.35 to 1.7 times as fast.
* `tools/cmp_render.sh new` and `tools/cmp_pics.py a b` compare pictures of the same scenes. For a reference set the number of rays `n` in `cs_rt` to 24.
* Nothing is redone without need: ground maps only when their tiles changed (`clipHave`), sun horizons when map or sun moved, sky tables when height, haze or sun changed, cloud shadows every third picture, shadow cascades every 2nd to 8th, wings in the ray-tracing scene only when they have bent by more than 1 mm (3 cm from the flight deck).
* Ray tracing: the scene is kept in the axes of the aircraft (`acRay` turns the rays into them) and built again only when a part has moved; in world axes it was built for every picture and the slanted boxes made every ray slower. One bounce ray for every second pixel; `cs_rttemporal` keeps a mean over up to 40 pictures (`rtN` = how many so far). Inside, the kept value must not be clamped to what the neighbours see now: that made the flight deck 7 % too dark. Colours are 16 bit in units of the exposure; `rtG` holds normal, distance and material together.
* `AircraftModel::drawList` leaves out parts outside the picture or below about a third of a pixel, and `buildLods` makes simpler versions for a distance. Houses: faces sorted by width (`sortFaces`), thin ones are left out far away.

## Flight planner and co-pilot (`src/app`)
* `Route.mm`: `planRoute` builds the flight plan (departure, radio beacons, arrival) and chooses the landing runway by wind, length, ILS and terrain (`approachClear`). Every leg gets a safe altitude from the terrain tiles. If the straight departure does not clear the mountains, a search looks for a way out along the valley; `planUnsafe` is set when there is none (e.g. Sion 07).
* Runways without an ILS get a satellite approach (`nav/ils/rnav`=1): same guidance, shown as F-LOC / F-G/S / F-APP, but no autoland. The autopilot lets go at 160 ft.
* `Copilot.mm`: `Sim::copilot` is a state machine (`cp.phase`: 1 where are we, 2 line up, 3 take-off, 4 initial climb, 5 climb/cruise/descent, 6 approach, 7 landing, 8 roll-out, 9 go-around). It only uses the controls a pilot has (`controls/*`, `ap/*`). An unstable approach leads to a go-around, a second one to a diversion. It gives control back only after two approaches each at four airports. It refuses flights with more than 13 kt tailwind on the landing runway.
* Hand-flown landing (steep or satellite approaches, `Copilot.mm` phase 7): the sink rate to fly decays with height, becomes a pitch attitude (trim angle of attack for the speed plus lead), and the side-stick flies that attitude. Runways shorter than 2.7 km get a firmer touchdown. Autoland: `AirbusAutoflight.cpp`, `FLARE`; thrust goes to idle at 30 ft.
* Turbulence strength (`env.wind`): the wind-driven part is 0.1 x surface wind near the ground (MIL-F-8785C), the convective part of the weather preset grows with height^(1/3) up to 300 m.
* Test commands in a script: `flight APT RWY DEST [v]` (whole trip, prints PASS/FAIL), `flight APT final RWY NM [v]`, `plan APT RWY DEST`, `copilot 1`. `v` prints a log; `SKY_FLARE=1` adds the landing in half-second steps, `SKY_PLAN=1` the departure search.

* Holds: `src/fdm/Holding.h` is the pattern (direct, offset and parallel entry, circuits fixed to the ground, radius for TAS + wind at 22 degrees of bank), `navLeg()` in `AirbusAutoflight.cpp` flies it and publishes `nav/hold/state, idx, laps, r-nm, l-nm, exit`. A waypoint carries `spd-kt, hold (1 right, -1 left), hold-crs (true), hold-min`; the pages (`FmsUi.mm` + `MfdPages.mm`, `Mcdu330.mm`) send them with the order `SET` (`Fms.mm`). Speed limits: on the way up until the point is passed, on the way down from the point on, with the way needed to slow down (`ap/speed-limit-kt`).
* `State::vdot` is the acceleration in the air mass (ground: along the runway). Do not go back to the ground speed: in a turn in strong wind the autothrust then let the airspeed swing by up to 50 kt.
* **Air mass and ground**: laws that work with the angle of attack or the energy (pitch law, vertical modes, thrust) use `State::gamA` and `State::uvwA` (relative to the mean wind); only what is really about the ground (selected FPA, glide path, displays of ground speed and drift) uses `gamma`, `uvw`, `gs`. With ground values a side wind looked like angle of attack in a turn and a selected vertical speed was flown at half its value in a strong headwind. Test: `fdm_test "wind makes no difference in the air"`, `"selected path in wind"`.
* **Changed library**: `third_party/jsbsim/src/models/FGAuxiliary.cpp` counts the turning of a steady wind through the body axes in the acceleration in the air (`vAeroUVWdot`). JSBSim is an archive of its own: after a change there run `ninja libJSBSim` in `build/jsbsim` **and** `build/pad/jsbsim`, then build the programs.
* **Load factor seen by the control law** (`AirbusFbw`, `nzF1_`): angle of attack times lift slope for the fast part, the accelerometer for the slow part. Everything that changes lift at a constant angle of attack must be in `nzM` (speedbrakes `sbCl_`, flaps `flLift`, from `cl_spoiler` and `cl_zero` in `fdm.json`), on the ground as well, or its movement is taken for a change of load factor and the nose is moved the wrong way. Test: "speed protections", last lines.
* **Speeds of the angle-of-attack protection** (`SpeedModel::step`): the strip on the speed scale comes from the measured lift and angle of attack, so it rises in turns, gusts and with the speedbrakes. VLS: 1.13 VS1g from take-off until the first step of flaps is retracted, then 1.23, clean 1.28; with speedbrakes it rises with the lift they take away (`cl_spoiler`, `spoiler_alpha` in `fdm.json`, written by the generators). With the autopilot on, the protection comes in 1 degree later (estimate). Test: `fdm_test "speedbrake margins"`. The low-speed guard of the vertical modes starts 3 kt **below** VLS while the autothrust holds the speed (at VLS + 2 kt the two chased each other and even altitude hold sank at 1450 ft/min), and at VLS + 2 kt with idle or manual thrust. It acts in V/S, FPA, ALT* and DES, not in ALT and not after a level-off (`vProt_`, `ap/vs-prot`: amber box and triple click); the same block keeps those modes below VMAX. Without flight director and autopilot there are no guidance modes (`guided_`): the first one back on starts in V/S and HDG. Speedbrakes that went in by themselves stay in until the lever is put back (`sbIn_`). After a go-around the approach phase cannot come back until the flaps are in (`gaPh_`). Tests: `"at the lowest selectable speed"`, `"speed protections"`, and random flights (`tools/fuzz.sh`, rules in `tests/fdm/fuzz.inc`), which found most of these faults.
* **Ground proximity warnings** (`Systems::gpws`): limits of all five modes and of the two clearance floors read from the graphs of the maker's guide (Honeywell EGPWS pilot's guide 060-4241-000 rev. H). Estimates: the shift for steep approaches and the 300 ft/min allowed above the glide slope. With landing flaps the closure warning ends 200 ft above the ground (600 ft from 1000 ft/min down), as in US patent 4 792 799: banks before a runway (Geneva 22) give no TERRAIN. `Hazards.mm` sets `nav/gpws/rwy-nm`, `rwy-ft`, `steep-deg`. Test: `fdm_test GPWS`, `tests/scripts/gpws.txt`.
* `StormRoute.mm`: `avoidWeather` looks for storm cells on the flight plan every 12 seconds, puts waypoints `LLnn` around them (shortest way over the points of a circle around each cell, checked against the terrain), holds (`HP1..4`) while a cell sits on the approach, and `divert` picks another airport when it stays. `terrainAhead` is the look ahead of the terrain warning (60 seconds; along a turn for a quarter circle at most, on the beams of an approach only up to the course of the runway; `SKY_TERRLOG=1` prints what it sees); `routeSafe` tells whether a new route can be climbed.
* Without the autopilot the co-pilot flies by hand along the flight director; it first gets out of a steep bank, a stall or an overspeed. Windshear and "PULL UP" have their own escape manoeuvres (`Copilot.mm`, top).
* Test storms: `SKY_T0=<s>` shifts the time of the storm cells, `SKY_FDT=<s>` sets the step of the printed log of `flight ... v`.

* `Rewind.mm`: `Sim::remember()` keeps a `Moment` every second (flight model, engines, control laws, autopilot, property bus, route, co-pilot), older than a minute every fifth; `Sim::rewind(s)` returns to one. New classes with a state in the flight model need `clone()` or an entry in `SNAP_VALUES` (`JsbFlightModel.cpp`); a new member of `Sim` that belongs to a flight goes into `KEEP`. After a loss the time counts from the first damage. Then `readyIn` holds the flight for three seconds, or longer until the ground there is loaded.
* `Sim::showView`, `nextView`: the round of views. `CamMode::HeadUp` draws the A350 head-up display ("HUD_V", for the other types by a second display suite) over the picture (`psHudV` in `Renderer::render`), aligned with the world.
* `Easy.mm`: easy flying (`StartState::simple`; the choice on the first page is `Settings::simple`). `background()` does what a second pilot does (altimeter setting, lights, anti-ice, spoilers, autobrake) and is also used while the co-pilot flies; `easyUpdate()` writes the hint line, the nearest runway and holds the brakes until the engines have spooled up. Autothrust and alpha floor stay off (`ap/athr-inhibit` = 2) until the pilot asks for them with N, Z or the panel; 1 is the state a real crew gets by holding the disconnect button for 15 s. `Input.mm` only changes how fast the keys move the stick and lets the levers run past a detent; the flight model knows nothing of the mode.
* `TakeoffPerf.h/.mm`: flaps and FLEX temperature from `fdm/takeoff.json` (balanced field length and engine-out climb of every flap setting, height, temperature and weight, flown by the flight model itself with `tools/takeoff_table.sh`). Half of the headwind and 1.5 x the tailwind count; the factors for a wet runway (1.15), snow (1.3, no FLEX) and slope are estimates. Results: `perf/*`, `ap/flex-temp-c`, `fms/flex`; the co-pilot uses them. Checked with an engine failure at V1 at Zurich 28 (2455 m, 212 t, FLEX 51): 35 ft after 1995 m.

* `Autopilot.mm`: the pilot's side of the autopilot. `apSelect` sets and takes a target, `apSwitch` switches things on and off, `apUpdate` moves the thrust levers that belong to a request and explains a refusal. Keys, cockpit knobs and the panel (key 0, `Ui::drawAp`) all end here. The panel's second strip changes the destination on every type.

## Working the screens
* Every display suite (`src/avionics/a350|a330|a380/*Suite*.mm`) collects the buttons it draws as `Spot`s (rectangle and action text). `AircraftModel::pick` gives the place on the screen under the mouse; `main.mm` (`screenClick`, `screenKey`) turns clicks, wheel and typing into actions, `src/avionics/FmsUi.mm` carries them out (`pick`, `send`, `tmpy ins`, `mkey` for the MCDU, ...). `Sim::lookAt(screen)` is the close-up.
* Pages: `Mfd.mm`, `MfdPages.mm` (A350), `Mfd380.mm`, `Mcdu330.mm`, `Tablet.mm` (flight log, charts, FLT OPS, PERF, logbook). `Fmplan` keeps the draft plan and the active one.
* Tests: script commands `tap SCREEN action`, `touch action`, `is PROP text`, `spots SCREEN`; in UI scripts `press SCREEN action` is a real click. `tests/scripts/touch_*.txt`, `ui_touch.txt`, `ui_dest.txt`.

## Cockpit systems and controls
* `aircraft.json` `controls`: node, property, action. `Sim::ctlPress` works them; every operation also counts up `count/<prop>`, so a push-button can be pressed twice with the same value. `Sim::switches` puts all of them back for a new flight (lighting, brightness and display choices are kept, except in keyboard-only flights).
* `src/fdm/Overhead.cpp`: overhead panel logic (electrics, hydraulics, fuel, bleed, cabin pressure, oxygen, fire, lights, inertial alignment, windshield moisture) and the 36 reset buttons with the time each computer needs to start again. Boot times and moisture are estimates.
* `src/app/Panels.mm`: radio panels, audio panels, transponder, datalink, clocks, electronic checklists (`checklists.json` of the package: item, action, and optionally properties that tick it by themselves), recorders, cabin calls.
* Lamps and panel lighting are properties `cockpit/*` computed from the electrical state.
* Audit: script command `ctlaudit` presses every control in a fresh start and lists what changes; `tests/controls/audit.sh all` runs it in all situations that matter (parked, take-off, cruise, approach, fires, storms) and `report.py` sorts the results. State on 2026-12-22: 416 controls, 402 change the aircraft or a display, 13 only light, sound or view, `Knob_FcuAltRing` only sets the step of the altitude knob.
* `src/audio/Speech.mm`: replies on the radio, co-pilot and ground crew. `Sim::talk(text, kind, seconds)` shows and speaks a line (0 radio, 1 interphone, 2 cockpit) through `radio/speech`, `radio/speech-kind`, `radio/speech-seq`; the system voice is rendered into memory, filtered and mixed by the engine, never played directly.

## Damage and hazards
* `src/fdm/Damage.cpp`: loads against strength for wing (20 strips a side), fuselage, tail, fin, flaps, slats, gear, doors, pylons, tyres; what breaks changes the air loads, the mass and the systems of the running flight. Numbers: `damage` and `damage_aero` in `fdm.json`; reasons in `SOURCES.md`.
* `src/app/Wreck.mm` and `damage.json` (`"wreck"`): which model nodes go with which part, where they burn, leak, spark and scrape. Lost parts fly on by themselves until they hit the ground.
* `src/fdm/Icing.cpp` (ice on slats, wing, tail, intake lips and fans), `src/fdm/Air.cpp` (downbursts, wakes, storm cells), `src/app/Hazards.mm` (places them into the world and the weather). `WindSample` carries cloud water, hail and storm strength to the flight model; the callback `vortex` gives the wake wind at single points of the aircraft.
* Displays get the radar picture through `DisplaySuite::setRadar`.

## On the ground (`src/app/Taxi.mm`)
* `data/world/taxi.json` (from `bake_taxi.py`, OpenStreetMap): per airport nodes, directed taxiway edges with names, stands with lead-in lines, terminal outlines. `USE` in that script lists the stands offered for departure, `BAD` those never used. Edit the lists there.
* `Sim::planTaxiOut` / `planTaxiIn` search a route (shortest way with a penalty for turning), smooth it, and look for another when a turn is tighter than 32 m (24 m as a last resort). `Sim::groundStep` steers the tug and draws the green lights; co-pilot phases 20 (pushback, engine start), 21 (taxi out), 22 (taxi in, park).
* The tug pulls at the nose gear in the physics (`ground/tug`, `ground/tug-steer-deg`, `ground/tug-mps`). Its model is `aircraft/common/ground/tug.py <aircraft folder>`, which writes `model/tug.glb` + `model/tug.json` for any package.
* What the wheels feel (`env.ground` in `Sim.mm`): on paved ground the elevation is a plane fitted to 12 x 12 m of the terrain plus a fixed unevenness of a few millimetres. The raw survey has centimetres of noise, which used to change the measured touchdown rate by up to 200 ft/min and shook the gear. Script command `profile APT RWY` prints the roughness of a runway.
* On top of that the gear itself adds what is too fine for the terrain (`src/fdm/Surface.h`, on with `env.rough = 1`; the tests fly without unless `FDMT_ROUGH=1`): waves of 1 to 45 m with the spectrum measured on good runways (ISO 8608 class A), 1.6 times that on taxiways, 6 times on grass. `env.strip` tells the gear where on a runway it is: the centre-line lights stand 0.6 m beside the line and a nose wheel that rolls over them feels and hears each one (`gear/nose/on-lights`).
* `BodyBend` in the same file is the first bending mode of the fuselage. `acc/nz-cockpit` is what the pilots feel (it moves their heads), `acc/nz` stays the value at the centre of gravity. Frequency and damping are estimates.
* Standing water (`env/water-mm`, from heavy rain): tyres push it aside (drag, AMC 25.1591) and ride up on it near 9 x root(pressure in psi) kt (`gear/hydroplaning`). Checks: `fdm_test surface`.
* The ground counts as paved wherever a taxiway or stand is (`TaxiNet::paved`), whatever the terrain attributes say.
* The tablet map (`airportMap` in `Mfd.mm`) gets its data through `DisplaySuite::setGroundChart`.
* Parked aircraft (`placeParked` in `Taxi.mm`): at every airport up to half of the usable stands are taken by the same model in the pose `"poses"."parked"` of `package.json` (gear down, engines still); airborne traffic uses `"flying"`. Same places for the same departure time. They keep 3 m from each other and from your stand, `clearPath` removes any that would be in the way of a planned route, and `planTaxiIn` never chooses an occupied stand. The six nearest within 9 km are drawn (about 1 ms on the GPU) and cast shadows through the sun shadow maps. `taxitest` and `flight` fail when the clearance (`parkedGap`) falls below 2 m; `SKY_PARK=1` lists them. The *Other traffic* switch hides them.
* Boarding bridges (`placeBridges`, `bridgeStep`, `drawOthers` in `Taxi.mm`; model from `aircraft/common/ground/bridge.py`): every usable stand with a terminal wall 20 to 48 m from the left door gets one. It is docked while an aircraft is parked there, swings away in 22 s when pushback or engine start is asked for or the parking brake is released (the tug waits), and docks again in 30 s after shutdown. `ground/bridge-docked` is 1 when it is at the player's door. `bake_buildings.py` leaves out the surveyed roofs of the real bridges at these stands and gives the other narrow roofs at airports walls.
* Ground service (`src/app/Service.mm`; models and crew from `aircraft/common/ground/service.py`; layout in `package.json` `"service"`): container loaders, dolly trains, catering, fuel, belt loader, toilet truck, ground power, van, cones, chocks and people at the player's stand (`gse[0]`) and at the parked aircraft. The stairs truck comes only where there is no boarding bridge. Pushback, engine start or a released parking brake sends everything away (about 45 s, `serviceLeft()`; the tug waits), after shutdown it returns. Paths that would run into a terminal end before it. `SKY_PARK=1` lists what is accepted at each stand.
* Other aircraft and bridges are `SceneIn::Other` entries with an `AircraftModel::Pose` (fixed world matrix and visibility per node). With `shadow` they are drawn into the sun shadow maps, which also fall on the player's aircraft; its own shadow stays ray traced.
* Script: `start gate APT RWY STAND [DEST]`, `taxi push|engines|off`, `taxitest APT [STAND]` (every stand to every long runway), `flight APT gate STAND RWY DEST`; `SKY_TAXI=<s>` lets `flight` tests taxi in and logs every s seconds.

## Terrain pipeline (`pipeline/`)
`fetch_*.py` download open data into `data/raw`; `bake*.py` write `data/world` (`*.pak` + `index`, `nav.json`, lights, buildings). `SKY_OUT=<folder>` bakes into another folder and `SKY_WORLD=/data/<folder>` starts the game with it. `data/raw` is only needed to bake again. `rebake.sh` makes everything outside the Swiss surveys again in `data/world_new`; swap the folders when it prints ALL DONE.
* Outside Switzerland: 10 m satellite pictures sharpened along mapped forests, water and roads, with mapped car parks, tree rows and single trees, and gardens around houses (`extract_land.py`, `extract_extra.py`, `land.py`; tiles seen from close by have the photographed roofs removed, because the buildings stand there in 3D), buildings extruded from footprints (`fetch_bld2.py`, `bake_buildings2.py`; heights are mapped where known, otherwise estimated from the type), runways, taxiways and aprons painted (`runway_paint.py`).
* Aprons without the photographed objects: `clean_aprons.py [ICAO...]` finds everything that stands on the aprons in the photo (what differs from the local ground colour, outlines from the vehicle detector, open roofs of the building survey, lattice-frame dollies by their texture) and writes a mask and the ground colour to `data/raw/aprons/<ICAO>.npz`; `bake.py` paints it out. At Zurich, Geneva and Basel this includes the paved yards within 45 m of the mapped apron (`YARD`). After a change: `apron_tiles.py ICAO...` removes the affected tiles of `SKY_OUT`, `bake_all.py blocks fine`, then `upper index` makes them again.
* Things that stand around: `find_vehicles.py` detects cars, lorries and aircraft in the 10 cm photos, `place_props.py [file]` turns them into `props.bin`: 3D vehicles on the photographed ones (right-hand traffic on roads), parked aircraft matched to the closest type by outline and size, baggage trains, and boarding bridges from the surveyed or mapped arm (otherwise from the terminal wall) to the aircraft's door. Runways, taxi routes and the player's stands are kept clear. Run it again after a change of `props.json`, because the file refers to kinds by number.
* Canopies at terminals: `bake_buildings.py` gives surveyed roofs without walls a proper thickness and posts, and leaves out the arms of boarding bridges.
* Bridges and road traffic: `extract_roads.py` reads OpenStreetMap roads, `bake_roads.py bridges|traffic` joins them with swissTLM3D. Output: `brg/x_y.bin` (same vertex format and tiles as `bld`: deck, girder, piers, parapets), `bridges.seg` (keeps trees below decks) and `traffic.bin` (routes with heights, speeds and traffic volume; also the photographed vehicles that moving ones replace). `portals()` adds a concrete entrance (same `brg` tiles) wherever the surveyed road or railway goes below the terrain; abroad only for clear tunnels, because the terrain there is coarser. Routes stay hidden within 45 m of taxiways and stands and 75 m of runways. Set `SKY_OUT=<absolute folder>` to try a bake without touching `data/world`.
* `mark_terminals.py` marks airport buildings for the terminal facade.
* One block: 6.5 km. `bake_all.py paint blocks fine upper index` skips files that exist, so deleting a `.pak` makes it again. `NP` = number of processes.
* Outside the Swiss surveys `land.py` `groves()` finds woods and hedges missing from OpenStreetMap in the 10 m satellite picture; `canopy()` plants trees there and `paint()` gives the ground below the colour of the field, so that no dark blobs remain.

## GPU safety
`src/core/GpuGuard.h`: one lock file (`.gpu.lock`), a watchdog that ends a process whose GPU work stops making progress, and pacing. Reason: on 2026-12-22 the Mac restarted with a GPU kernel panic during development.

## Tests
* `tools/monkey.sh <seconds> [seed] [1]`: random fingers (`MOUSE=1`: mouse and keys), failures, new flights and, with `1`, other aircraft, in the build with checks (`build/chk`: undefined behaviour, library bounds, graphics errors stop it). `monkey done: ... 0 problems` is the good ending. The same seed repeats the same run.
* `build/fdm/fdm_test`: 650 automated checks, most of them against published A350-900 figures (sources: `aircraft/a350-900/fdm/SOURCES.md`); all pass. A single check: `fdm_test <part of its name> -v`. The climb statistics (OpenAP) are those of the 787-9, because none are published for the A350
* `--script <file>`: scripted flights, pictures, `expect` checks, `bench`, `gputimes`. `norender` runs only the physics.
* `tests/scripts/flights.txt`, `flights_wind.txt`: the co-pilot flies 24 trips and approaches from take-off or final to a stop. All pass (needs about 2 minutes). `gate_full.txt`: four trips from stand to stand; `gate2.txt`: landings with taxi-in. `tools/norun.sh <script> [max s]` runs such scripts without graphics; several can run side by side.
* `--uitest <file>`: replays clicks and keys in the real menus without a window (`tools/uitest.sh`); `ctltest` works every cockpit control. `ui_easy.txt`: menu, take-off and hints of the keyboard-only mode.
* `easy_to.txt`, `easy_ld.txt`: take-off and landing with key presses only (`simple`, `key CODE down|up|tap`, `keybot fly`: a pilot with nothing but the arrow keys, W S, V F, G, R and Space). `ctlreset.txt`: every control is back in place in a new flight.
* More script commands: `disp SCREEN file.png` (one cockpit display), `press NODE [alt]`, `turn NODE n`; the full list is at the top of `src/app/main.mm`.
* `tests/audio`: `audiotest` renders the sound scenarios into files without playing them, `verify.py` measures levels, spectra and the audibility of every cockpit sound.
* `hqscan`: looks for spikes in the height data along a line. `tools/flicker.py`: frame-to-frame flicker of a `seq`.

## The Boeings
* Code: `src/fdm/BoeingControls.cpp` (yoke, trim, stick shaker, C*U of the 777 and 787), `BoeingAutoflight.cpp` (modes of the 727, 737, 757/767/747 and 777/787 panels), `BoeingSystems.cpp` (EICAS lists, lamps, horns, bells), `src/avionics/boeing/` (screens and round dials). Every property they share is in `aircraft/common/boeing/INTERFACES.md`; how a type is made: `docs/ADD_AIRCRAFT.md`.
* Flap positions: `controls/flaps` is the number of the detent, not the angle. Hand and feet: `src/app/Handling.h` (yoke that springs back, trim keys).
* Failures: `Damage::has()` decides which entries of the catalogue a type can have (`cfg/no-fail/<id>`), `cfg/hyd-leak-<n>` is the name of its hydraulic systems.
* Tests: `tools/bo.sh <type> [parts]` (own build folder `build/fdmb`), `tests/fdm/boeing.inc`.
* Control audit (`tests/controls/audit.sh base|boeing`): one copy of the program for every control, compared value by value and screen by screen with a copy in which nothing was touched. In the copies all lettering is drawn as bars whose colour depends on the wording (`Canvas::textBars`), because CoreGraphics draws letters with helper threads that a copied process does not have.

## Runway overrun protection and brake to vacate (A350, A380)
`src/fdm/Rops.cpp`, switched on by `rops` in `fdm.json`. The simulator (`Sim::updateRunway`) puts the runway ahead on the bus (`nav/rwy/valid to-thr-m len-m height-m exit exit-m`); its exits come from the taxiway data of the six large airports. In the air below 500 ft the predicted stopping points for a dry and a wet runway are compared with the runway (`rops/dry-m`, `rops/wet-m`, `rops/pfd`), on the ground the remaining distance with full braking. Texts and calls follow https://skybrary.aero/articles/runway-overrun-prevention-system-rops. Brake to vacate lets the aircraft roll, then brakes once and steadily (2 m/s2, E) down to 10 kt 60 m before the exit (pilots' reports). The A350 warns for the runway state in force, the A380 separately for a wet runway. Test: `type-rops`. LO starts to brake 4 s and MED 2 s after the ground spoilers are out (values of the A321).
