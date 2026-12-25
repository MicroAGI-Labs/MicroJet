#!/bin/sh
# The small scenery for a tablet: tools/pack_world.sh [target folder] [options of build/packworld, e.g. -around 2684290,1257708,60 for 60 km around Zurich]
# For the iPad afterwards: tools/still_cars.py data/world_pad (no moving cars there)
# Needs about 40 minutes for everything (125 GB -> 30 GB). Try it on the Mac with SKY_WORLD=/data/world_pad
cd "$(dirname "$0")/.."; D=${1:-data/world_pad}; [ $# -gt 0 ] && shift
[ build/packworld -nt tools/packworld.mm ] && [ build/packworld -nt src/render/PackedWorld.mm ] || clang++ -std=c++20 -O3 -fobjc-arc -framework Foundation -framework ImageIO -framework CoreGraphics -lcompression -o build/packworld tools/packworld.mm src/render/PackedWorld.mm third_party/astc-encoder/build/Source/libastcenc-neon-static.a || exit 1
mkdir -p "$D" && nice -n 15 ./build/packworld data/world "$D" "$@" || exit 1
for f in nav.json taxi.json props.bin traffic.bin bridges.seg; do cp -c "data/world/$f" "$D/$f"; done; rm -rf "$D/tex"; cp -Rc data/world/tex "$D/tex"; du -sh "$D"
