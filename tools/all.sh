#!/bin/bash
# Whole regression with the present programs, without pictures and sound; one line per result (logs in logs/sw).  tools/all.sh > logs/sw/all.txt
cd "$(dirname "$0")/.." || exit 1; mkdir -p logs/sw; T="a350-900 a350-1000 a330-200 a330-300 a330-800 a330-900 a340-200 a340-300 a340-500 a340-600 a380-800"
B="b727-200 b737-800 b747-400 b757-200 b767-300er b777-300er b787-9"
bo() { local a=$1; nice -n 12 tools/ty.sh "$a" stance turn fuel engine speeds climbout landing climb autoland hand flare range tofl stall trim modes extra switches small auto run break share rewind rotate refs mach ceil sar > logs/sw/ty_$a.log 2>&1; echo "type $a: $(grep -c '^PASS' logs/sw/ty_$a.log) passed $(grep -v 'type-break\|type-share' logs/sw/ty_$a.log | grep 'FAIL\|UNEXP\|CRASH\|cannot' | cut -c1-150 | tr '\n' '|')"; }
one() { # everything of one type in the flight model test
    local a=$1; nice -n 12 tools/ty.sh "$a" > logs/sw/ty_$a.log 2>&1; echo "type $a: $(grep -c '^PASS' logs/sw/ty_$a.log) passed $(grep 'FAIL\|UNEXP\|CRASH\|cannot' logs/sw/ty_$a.log | cut -c1-150 | tr '\n' '|')"
    for s in "wind makes no difference in the air" GPWS "selected path in wind" "at the lowest selectable speed" "go-around phase" "speed protections" "speedbrake margins"; do nice -n 12 ./build/fdm/fdm_test --dir=aircraft/$a "$s" > logs/sw/x_$a.log 2>&1; r=$(grep 'FAIL' logs/sw/x_$a.log | cut -c1-150 | tr '\n' '|'); [ -n "$r" ] && echo "   $a $s: $r"; done; }
(nice -n 12 ./build/fdm/fdm_test > logs/sw/fdm_all.log 2>&1; echo "suite: $(grep 'FAIL\|checks' logs/sw/fdm_all.log | cut -c1-170 | tr '\n' '|')") &
(for a in $T; do [ $a = a350-900 ] && continue; one $a & while [ $(jobs -r | wc -l) -ge 4 ]; do sleep 1; done; done; for a in $B; do bo $a & while [ $(jobs -r | wc -l) -ge 3 ]; do sleep 1; done; done; wait; echo "types done") &
(for a in $T $B; do SKY_SOUNDLOG=1 AC=$a nice -n 12 tools/norun.sh tests/scripts/flights.txt 580 > logs/sw/gz_$a.log 2>&1 & while [ $(jobs -r | wc -l) -ge 4 ]; do sleep 1; done; done; wait
 for a in $T $B; do echo "flights $a: $(tail -1 logs/sw/gz_$a.log | cut -c1-70) $(grep 'sound.*\(TERRAIN\|PULL\|SINK\|SPEED\|STALL\)' logs/sw/gz_$a.log | cut -c1-60 | head -3 | tr '\n' '|') $(grep '^FAIL' logs/sw/gz_$a.log | grep -v ': 0 min' | cut -c1-90 | tr '\n' '|')"; done
 for a in $T $B; do AC=$a nice -n 12 tools/norun.sh tests/scripts/hold.txt 400 > logs/sw/h_$a.log 2>&1 & while [ $(jobs -r | wc -l) -ge 4 ]; do sleep 1; done; done; wait; for a in $T $B; do echo "hold $a: $(tail -1 logs/sw/h_$a.log | cut -c1-90)"; done
 for q in "727 b727-200" "757 b757-200" "757 b767-300er" "777 b777-300er" "777 b787-9"; do set -- $q; AC=$2 nice -n 12 tools/norun.sh tests/scripts/bo_ins$1.txt 60 > logs/sw/r_ins_$2.log 2>&1; echo "instruments $2: $(tail -1 logs/sw/r_ins_$2.log | cut -c1-100)"; done
 for s in terrain shortfinal flights_wind apoff ctlreset callouts gpws; do SKY_SOUNDLOG=1 nice -n 12 tools/norun.sh tests/scripts/$s.txt 580 > logs/sw/r_$s.log 2>&1; echo "$s: $(tail -1 logs/sw/r_$s.log | cut -c1-100)"; done) &
wait; echo ALL DONE
