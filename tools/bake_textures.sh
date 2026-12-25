#!/bin/sh
# Packs the pictures of the aircraft for the graphics chip (data/cache/tex). Run it after changing a picture or a livery; pictures that are packed already are skipped.
# usage: tools/bake_textures.sh [aircraft ...]
cd "$(dirname "$0")/.."; A=third_party/astc-encoder/build/Source
[ build/libastcwrap.dylib -nt tools/astcwrap.cpp ] || clang++ -std=c++17 -O2 -shared -o build/libastcwrap.dylib tools/astcwrap.cpp $A/libastcenc-neon-shared.dylib -Wl,-rpath,"$PWD/$A" || exit 1
ALL=; [ $# -gt 0 ] || ALL=1; [ $# -gt 0 ] || set -- $(cd aircraft; for a in */aircraft.json; do echo "${a%/*}"; done)
printf 'size 640 400\nstart air 46.9 7.4 9000 240 250\n0.2 end\n' > logs/bake.txt; rm -f logs/texlist.txt
for a in "$@"; do echo "== $a"; SKY_TEXLIST="$PWD/logs/texlist.txt" SKY_BAKE=1 MICROJET_NO_AUDIO=1 nice -n 10 ./build/main/microjet --aircraft "$a" --script logs/bake.txt 2>&1 | grep -E "packed|cannot|missing texture"; done
# after a run over all types: packed pictures of earlier paint go to build/old/tex
[ -z "$ALL" ] || { mkdir -p build/old/tex; for f in data/cache/tex/*basecolor* data/cache/tex/decals*; do grep -qF "${f##*/}" logs/texlist.txt || mv "$f" build/old/tex/; done; }
du -sh data/cache/tex
