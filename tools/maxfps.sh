#!/bin/sh
# highest frame rate of the real game loop, with no limit from the screen: in flight (cockpit, outside), then on the runway (cockpit, outside). usage: tools/maxfps.sh [old]
cd "$(dirname "$0")/.."; B=./build/main/microjet; [ "$1" = old ] && { B=./logs/sw/oldroot/build/main/microjet; export MICROJET_ROOT="$PWD/logs/sw/oldroot"; }
for s in ui_free ui_free2; do SKY_FREE=1 MICROJET_NO_AUDIO=1 perl -e 'alarm 60; exec @ARGV' $B --uitest "$PWD/tests/scripts/$s.txt" 2>&1 | grep fps | awk -v s=$s 'NR==1||NR==3{print s, (NR==1?"cockpit ":"outside "), $0}'; sleep 5; done
