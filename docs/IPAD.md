# MicroJet on the iPad
The same game as on the Mac: same physics, same aircraft files, same cockpit logic. Only the picture outside the aircraft is simplified: airports and runways keep every detail, the land gets coarser the further away the next airport is, small houses disappear a few kilometres from airports, and no cars drive on the roads. Tested on a 13-inch iPad Pro (M5) with iPadOS 27.2. Other iPads with an M-series chip and iPadOS 18 or newer should work, but nobody has tried them yet.

## Put it on your iPad
You need a Mac with Apple silicon, Xcode from the App Store in a version that knows your iPadOS, an Apple ID (a free one is enough), a USB cable, about 20 GB free on the Mac besides Xcode, and 8 GB on the iPad (the game takes 5.5 GB there).

1. Get the source, the aircraft and the scenery:
   ```bash
   git clone https://github.com/MicroAGI-Labs/MicroJet.git && cd MicroJet && tools/setup.sh
   ```
2. Open Xcode once, let it install iOS support, and sign in under *Settings > Accounts* with your Apple ID.
3. Connect the iPad, tap *Trust*, and turn on *Settings > Privacy & Security > Developer Mode* (the iPad restarts).
4. See whether anything is missing. This changes nothing:
   ```bash
   tools/install_pad.sh check
   ```
5. Install. This makes a signing certificate and an app entry in your Apple account:
   ```bash
   tools/install_pad.sh
   ```
6. The first time, the iPad asks you to trust the developer: *Settings > General > VPN & Device Management*. It has to be online for that.

With a free Apple ID the app opens for seven days. `tools/install_pad.sh app` renews it in under a minute; scenery and aircraft stay. If copying the scenery fails, drag the folder `build/ship/MicroJet` onto the app in *Finder > iPad > Files*.

Everything is packed without loss: the aircraft are the same files as before, down to the last digit of the flight models, and the game unpacks them while it loads. With the whole scenery on the Mac (`--alps`, 31 GB) the size for the iPad is cut out of it before step 5:
   ```bash
   tools/phone_world.py -m data/world data/world_mid
   ```

## On an iPhone (experimental)
The same app also runs in an iPhone layout, with the interface drawn smaller, pages arranged for a low screen and the land simpler still. It has only been tried on a Mac, at the size of an iPhone Air, and not yet on a phone. There it used about 4.5 GB of memory, so expect to need a phone with 12 GB. 

It takes 2.3 GB on the phone. The aircraft are the same files as on the Mac, only packed (nothing is lost, the game unpacks them while it loads); runways, taxiways and stands stay sharp, and the land gets coarse quickly beyond them. Get the source and the small package, then do steps 2 to 4 above with the iPhone:
   ```bash
   git clone https://github.com/MicroAGI-Labs/MicroJet.git && cd MicroJet && tools/setup.sh --small
   ```
   ```bash
   KIND=iphone tools/install_pad.sh
   ```
With `PLANES="a350-900 b737-800"` in front of the second command only these aircraft go onto the phone (the A350 alone: 1.1 GB).

## Flying with fingers
Thrust lever on the left, stick on the right, rudder and buttons below. The stick follows the finger directly, so it reacts faster than the keyboard of the Mac, which moves the stick step by step. The aircraft behind it is the same.

**Reverse thrust** after landing: slide the lever below IDLE, or press *REVERSE*. It stays where you leave it, also when you lift the finger: first stop idle reverse, bottom end full reverse. *REVERSE* again, or the lever at IDLE, ends it. Pulled to the bottom shortly before the wheels touch, it opens at the touchdown.

The signs above the lever and the stick say what the aircraft does by itself at this moment (autothrust, flare, protections). See *Landing an Airbus by hand* in the [manual](MANUAL.md).

You always have the last word: a finger on the thrust lever or the stick, or the AUTO button, takes over from the co-pilot. If the aircraft gets too slow it gives full thrust by itself, as the real one does (A.FLOOR); one touch of the thrust lever, or pulling it to idle, ends that.

*1× 2× 10× 100×* at the top left let time run faster while the autopilot or the co-pilot flies; it returns to normal by itself, with a sound, when something happens or when you are needed. *CLIP* keeps the last seconds of the flight; held down it opens the clips, to watch them in 3D or to make a video, which can then be shared. *VIEW* goes round the views and back into the cabin, held down it returns there at once. *FLY TO* lists the airports. *MENU* goes back in time, changes between easy, realistic and co-pilot, and jumps to the landing.

Elsewhere: tap = click, hold = press or turn, slide = look around, two fingers = zoom, two-finger tap = pull a knob. A tap on a display brings it closer, BACK returns.

## How it is built
* `src/app/Game.h` is the whole game without its window. `src/app/main.mm` is the Mac window, `src/pad/main.mm` the iPad app (UIKit). Both include Game.h.
* `src/app/TouchPad.*`: controls for the fingers.
* `src/render/TexCache.*`: aircraft pictures packed as ASTC (`tools/bake_textures.sh`). `src/render/PackedWorld.*`: scenery in the small format (`tools/pack_world.sh`), cut to size by `tools/phone_world.py` (`-m`: iPad and Mac, without it: iPhone). `tools/squeeze.py` packs the aircraft without loss (`<file>.lz`, read by `mapFile` in `src/render/Common.mm`).
* Shaders lie in the app bundle; scenery and aircraft in the documents of the app (`tools/ship_pad.sh` collects them in `build/ship/MicroJet`, `tools/sync_pad.sh` copies only what changed).

## Working on it without an iPad
* `tools/make_pad.sh` builds the iPad app as a Catalyst app that runs on the Mac: same UIKit code, same shaders. No Xcode needed.
* `[MICROJET_VIEW=1210x834] tools/padtest.sh tests/scripts/padapp_fly.txt 90` flies it with fingers from a script (commands: top of `src/pad/main.mm`).
* `MICROJET_TABLET=1` gives the Mac app the memory, size and touch controls of the iPad. `MICROJET_SLOW=4` imitates a slower graphics chip; it turned out too optimistic. `tools/pad.sh` measures frame times, `tools/mem.sh tablet` the memory.
* Every control with fingers: `MICROJET_AIRCRAFT=<type> SKY_SCALE=.4 SKY_STAY=1 SKY_WORLD=/data/world_ipad tools/padtest.sh tests/scripts/pad_fingers.txt 900`. Buttons with a spring stay down for 0.12 s, or a quick tap would be missed (`ctlUp`).
* Cockpit screens: `SKY_SLOWDISP=4 ... tests/scripts/pad_screens.txt` prints the pictures a second of each. The one that has waited longest is drawn next (`Sim::encodeDisplays`).

## Working on it with an iPad
`tools/ipad_run.sh tests/scripts/ipad_bench.txt` runs a script on the device and prints its figures, `PROF=1` the time of every drawing step. `SKY_STAT=1`: a line every 5 s, also in Documents/stat.log.

Measured on a 13-inch iPad Pro M5 (25 December 2026, `ipad_bench.txt`: approach to Zurich, then low over houses): 40 pictures a second nearly all the time, with the resolution between 80 and 100 % of 1600 x 1200 points; once 30 a second for ten seconds. 3.4 to 3.9 GB of memory, about 8 GB left, no warning about heat. The game sets resolution and pace by itself.

## Memory
* An app may use about 5 GB, with the entitlement `com.apple.developer.kernel.increased-memory-limit` more. The game used 3.6 GB on the 16 GB iPad and up to 5.6 GB on the Mac, where ray tracing alone takes 13 MB for each graphics core.
* On a memory warning woods and houses are shown less far away and spare tree memory is given back. When the iPad gets hot the game goes to 30 pictures a second. The aircraft, its physics and the airports never change. Test: `tests/scripts/padapp_relief.txt` (commands `memlow`, `heat 0..3`).

## Smooth pictures
* `SKY_HITCH=36 tools/padtest.sh <script> <max s>` reports every picture that came more than 36 ms after the one before, with the step that took the time.
* The main thread must not read finest ground tiles far away (a few ms each). `HeightQuery::want` reads ahead in the background; for looking far ahead use a coarser level (last argument of `sample`: 6 = a point every 13 m, 7 = every 26 m).
* The labels of the finger controls are drawn again only when they change (`Ui::hudSig`): whatever is added to the overlay must be added there too.
