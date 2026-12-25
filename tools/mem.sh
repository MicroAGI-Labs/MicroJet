#!/bin/sh
# What the game's memory is used for, at a stand in Zurich: tools/mem.sh [tablet]   (SCRIPT=<file> for another scene, AC=<aircraft>)
cd "$(dirname "$0")/.."; D=tests/scripts/mem.txt; [ "$1" = tablet ] && { export MICROJET_TABLET=1; D=tests/scripts/mempad.txt; }; S=${SCRIPT:-$D}; O=logs/mem.log; : > $O
SKY_MEM=1 MICROJET_NO_AUDIO=1 perl -e 'alarm 200; exec @ARGV' ./build/main/microjet ${AC:+--aircraft "$AC"} --script "$S" > $O 2>&1 & P=$!
i=0; while ! grep -q "graphics memory" $O && [ $i -lt 180 ]; do sleep 1; i=$((i+1)); done
footprint $P | sed -n '2p;5,14p'; vmmap $P > logs/mem_vmmap.txt 2>/dev/null; wait $P; grep -A${LINES_:-25} "graphics memory" $O
