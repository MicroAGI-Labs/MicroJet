#!/bin/sh
# Pictures of every aircraft in flight with its paint (shots/fleet/<type>_{a,b}.jpg): tools/fleet.sh [type ...]
cd "$(dirname "$0")/.."; mkdir -p shots/fleet; for t in ${*:-$(cd aircraft; for a in */aircraft.json; do echo "${a%/*}"; done)}; do MICROJET_NO_AUDIO=1 ./build/main/microjet --aircraft $t --script tests/scripts/fleet.txt > logs/fleet_$t.log 2>&1; for k in a b; do sips -s format jpeg -s formatOptions 88 shots/fleet_$k.png --out shots/fleet/${t}_$k.jpg >/dev/null; done; tail -1 logs/fleet_$t.log; done
