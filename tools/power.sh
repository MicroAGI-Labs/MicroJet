#!/bin/sh
# What the whole Mac draws on average (its own meter, without charging the battery) while the game runs in each graphics mode; 4 minutes each. The meter is read about once a minute, so the running totals are used.
# usage: tools/power.sh [modes, default "2 1 0"]   (0 cool, 1 balanced, 2 full = as many pictures as a 120 Hz screen shows; x = game not running)
cd "$(dirname "$0")/.."; w(){ ioreg -rn AppleSmartBattery | tr ',{' '\n\n' | awk -F= '/^"AccumulatedSystemLoad"/{a=$2}/^"SystemLoadAccumulatorCount"/{n=$2}END{printf "%.0f %.0f",a,n}'; }
for m in ${1:-2 1 0}; do if [ $m = x ]; then sleep 216 & p=$!; else MICROJET_GFX=$m MICROJET_NO_AUDIO=1 tools/uitest.sh tests/scripts/power.txt 260 > logs/power_$m.txt 2>&1 & p=$!; fi
  sleep 75; a=$(w); sleep 135; b=$(w); echo "$a $b" | awk -v m=$m '{printf "mode %s: %.1f W (%d readings)",m,($3-$1)/($4-$2)/1000,$4-$2}'; wait $p; [ $m = x ] && echo || grep ' fps ' logs/power_$m.txt | tail -1 | awk '{printf "  %s fps %s ms\n",$3,$5}'; done
