# Sources and licences
What comes from elsewhere, and under which terms. The code of MicroJet itself is under the [MIT licence](../LICENSE); names, logos and liveries: [NOTICE](../NOTICE.md).

| What | Source | Terms |
|---|---|---|
| Swiss terrain, aerial images, surface model, buildings, trees, roads | Federal Office of Topography swisstopo (swissALTI3D, SWISSIMAGE, swissSURFACE3D, swissTLM3D/swissBUILDINGS3D) | open data, source must be named: "© swisstopo" |
| French terrain images, buildings, vegetation, roads | IGN France (BD ORTHO, RGE ALTI, BD TOPO) | Licence Ouverte 2.0, source must be named |
| Elevation outside Switzerland | Copernicus DEM GLO-30 | free with attribution: "© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH, provided under COPERNICUS by the European Union and ESA" |
| Images outside Switzerland and France | Copernicus Sentinel-2 L2A | free with attribution: "contains modified Copernicus Sentinel data" |
| Far horizon images | EOX Sentinel-2 cloudless 2016 | CC BY 4.0: "Sentinel-2 cloudless by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2016)" |
| Far horizon elevation | Terrain Tiles on AWS | attribution as listed by the provider |
| Airports, runways, navaids | OurAirports | public domain. **Not for real navigation** |
| Taxiways, stands and terminals; road classes, lanes and directions; bridges, forests, water and roads outside Switzerland; buildings in Germany, Italy, Austria and parts of France | OpenStreetMap contributors (Geofabrik extracts and Overpass) | ODbL 1.0: "© OpenStreetMap contributors"; a derived database that is passed on must stay under ODbL |
| Ground textures | Poly Haven | CC0 |
| Live weather | aviationweather.gov (METAR), only when you press the button | public domain |
| Flight dynamics library | [JSBSim](https://github.com/JSBSim-Team/jsbsim); one change of our own in `src/models/FGAuxiliary.cpp` (marked there), the changed source is in `third_party/jsbsim` | LGPL 2.1; linked into the game, which you can build again with a changed library (`tools/setup.sh`) |
| Texture compressor (build tool only) | astc-encoder | Apache 2.0 |
| Single-header libraries in `third_party/single` | see the head of each file | MIT / public domain |
| A350 model, cockpit, textures, flight model, displays, sounds | made for this project from published dimensions and data | sources in `aircraft/a350-900/fdm/SOURCES.md` and `aircraft/a350-900/sounds/SOURCES.md` |
| Boeing models, cockpits, flight models, displays, sounds | made for this project from published dimensions, type certificates, airport planning documents and accident reports | every number with its source in `aircraft/common/boeing/data/<type>.md` |
| Ground crew (people and their movements) | Microsoft Rocketbox avatar library | MIT |
| Boarding bridges at Geneva | OpenStreetMap contributors (Overpass) | ODbL 1.0, as above |
| Positions of vehicles and parked aircraft | read from the aerial photos above with an Ultralytics YOLO detector | the detector is AGPL 3.0; it is neither part of the game nor of this repository |
| Spoken call-outs | made with the open speech model Kokoro-82M (hexgrad) | Apache 2.0 |
| Radio and co-pilot voices | the system voices of macOS and iPadOS, spoken by your own device while you play; nothing of them is distributed | |
| Fonts of the displays | drawn for this project (`src/avionics/font`) | MIT, as the code |
| Names "Airbus", "A350", "Boeing", "727" to "787", "Dreamliner", "Rolls-Royce", "Trent", "GE Aerospace", "GEnx", "CFM", "Pratt & Whitney" | trademarks of their owners | no connection with or approval by them |

A FlightGear A350 package (GPL) was opened as a reference for the cockpit layout and engine data. No geometry, texture, sound or code from it is used.

## 3D models of vehicles and parked aircraft (CC BY 4.0)
From the Objaverse collection (https://huggingface.co/datasets/allenai/objaverse), originally published on Sketchfab. The licence asks for the author to be named and for changes to be stated: all models were simplified and recoloured; airline names, logos and emblems were removed; windows, doors, fins and landing gear were partly made new; some were lengthened, shortened or scaled to make related types.

| Model | Author | Link |
|---|---|---|
| Generic sedan 2010 | Daniel Zhabotinsky | https://sketchfab.com/3d-models/7fd6e15785fa4aa9bfd6e31eb7c97ba6 |
| Modern Hatchback | Daniel Zhabotinsky | https://sketchfab.com/3d-models/055ff8a21b8d4d279debca089e2fafcd |
| Generic SUV | Daniel Zhabotinsky | https://sketchfab.com/3d-models/2866efdfa943484391ef8313768e074d |
| '07 Generic Coupe | Daniel Zhabotinsky | https://sketchfab.com/3d-models/22abe5284d4c4b55920b8462eb24a8c1 |
| Smart ForTwo w451 | Daniel Zhabotinsky | https://sketchfab.com/3d-models/25c6874d173a4f6ca63e150bbd505686 |
| Fiat Punto mk2 | Daniel Zhabotinsky | https://sketchfab.com/3d-models/f57b9138ff96450e8d359304b15fc3de |
| City Compact '95 | Daniel Zhabotinsky | https://sketchfab.com/3d-models/122a22d210234596ad23623588d0d166 |
| Cadillac CTS 2003 | Daniel Zhabotinsky | https://sketchfab.com/3d-models/1b3c8d3f862e46608773c50aef1fea7e |
| Light Commercial Truck '07 | Daniel Zhabotinsky | https://sketchfab.com/3d-models/3be03b6a43aa41898c9ca806b8787052 |
| 2014 Fiat Ducato | razor24 | https://sketchfab.com/3d-models/8a651ad182414bb0a8b6c6d8d5bd7c01 |
| Mercedes Benz Sprinter 2006 | Max | https://sketchfab.com/3d-models/f69de1315bb049c8946d57f6006acd73 |
| Generic Town Bus | own.guest | https://sketchfab.com/3d-models/14fe03d792914d51b6c6250b393c44fd |
| Airport Catering Truck | spot1studios | https://sketchfab.com/3d-models/289f4e2cfa3f4722b0476b1fc37681d8 |
| Aircraft tractor lowpoly model | propmaker1 | https://sketchfab.com/3d-models/2e9a078c365243c888f4c70f85be7b85 |
| Airport baggage equipment (cart) lowpoly | propmaker1 | https://sketchfab.com/3d-models/7ae8444bb5044376a04ee7bb0664ff39 |
| AIRPORT GROUND LEVEL SUPPORT DOLLIES | killer456 | https://sketchfab.com/3d-models/a8f78d2c15044ea38c5a8fd26a8428fa |
| Aircraft Towbar for B737 | Astrocyclone71 | https://sketchfab.com/3d-models/243b9d405282432cb0aab53eeec2a93a |
| Private Jet (UNTEXTURED) | Am BORED | https://sketchfab.com/3d-models/c199ee8389f94f90a561b50f3cdbf48e |
| A321-200 | Yo Boy | https://sketchfab.com/3d-models/82e03e41cbfd457591b541e8451f693e |
| A330-300 | Yo Boy | https://sketchfab.com/3d-models/1e0c6c5cd9fd450ea166a94a1e46ee37 |
| Boeing 737-800 | Yo Boy | https://sketchfab.com/3d-models/44892d3760284d51a4849dd322b610a1 |
| Boeing 787-9 | Yo Boy | https://sketchfab.com/3d-models/c9a83c761e42408a91299f256c90a055 |
| Air New Zealand Boeing 777 219 ER updated livery | A Random Modeler | https://sketchfab.com/3d-models/17050ee33dfb4fe1981cac462893c158 |
| A340-300 | Yo Boy | https://sketchfab.com/3d-models/cf63ac12b21e42f184ebf096b6b3f45d |
| ATR 72-600 | Isidor Goo | https://sketchfab.com/3d-models/c3be63d009f546b697f542cfc4d6f56b |
| falcon50.zip | helijah | https://sketchfab.com/3d-models/zl1ZHdqCY5bYbwbWNypasS7VT6N |
| Learjet-55 | aarohan.das | https://sketchfab.com/3d-models/ee63b26a22bd496d9b6fbb53fb43908d |
| Cirrus SR 22 | helijah | https://sketchfab.com/3d-models/f0f1089f374f4d398f0483403fe6af7a |
| Pc12 | manilov.ap | https://sketchfab.com/3d-models/796b6de21be54e4995fc102ea0b09d05 |
| Cessna Final Textured | Mysticmojo | https://sketchfab.com/3d-models/dea10ede1b4d42289bb36aceebdbf288 |
