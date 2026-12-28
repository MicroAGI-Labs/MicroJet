#!/bin/bash
# Does the flight depend on the device? The same manoeuvres on Mac, tablet and phone, with 30 and 120 pictures a second and (if there) from the packed files must end at the same figures. No graphics.
# usage: tools/same.sh [types]      ends with "all the same" or lists the differences
cd "$(dirname "$0")/.."; [ $# = 0 ] && set -- $(ls aircraft | grep -v common | while read -r a; do [ -f "aircraft/$a/aircraft.json" ] && echo "$a"; done)
K=build/same; rm -rf $K; mkdir -p $K; for f in 30 120; do sed "s/^fps .*/fps $f/" tests/scripts/same.txt > $K/fps$f.txt; done; bad=0
# packed: the land away from the airports is up to a metre higher or lower there, which the wind over the hills notices a little
near() { .venv/bin/python - "$1" "$2" <<'P'
import re,sys
a,b=([float(x) for x in re.findall(r'=(-?[\d.e+-]+)',t)] for t in sys.argv[1:3]); sys.exit(0 if len(a)==len(b) and all(abs(x-y)<=.004*max(abs(x),1)+.05 for x,y in zip(a,b)) else 1)
P
}
fly() { AC=$1 tools/norun.sh "$2" 90 2>&1 | grep -E "^ +[36]0\.00"; }
[ -d build/ship/MicroJet/aircraft ] && { mkdir -p $K/root; for x in aircraft data; do ln -s "$PWD/build/ship/MicroJet/$x" $K/root/$x; done; ln -s "$PWD/src" $K/root/src; ln -s "$PWD/tests" $K/root/tests; }
for t in "$@"; do a=$(fly "$t" tests/scripts/same.txt); [ "$(echo "$a" | wc -l)" -eq 2 ] || { echo "$t: did not fly"; bad=1; continue; }
  for v in tablet phone fps30 fps120 packed; do case $v in tablet) b=$(MICROJET_TABLET=1 fly "$t" tests/scripts/same.txt) ;; phone) b=$(MICROJET_TABLET=1 MICROJET_PHONE=1 fly "$t" tests/scripts/same.txt) ;; packed) [ -d $K/root ] && [ -d "build/ship/MicroJet/aircraft/$t" ] || continue; b=$(MICROJET_ROOT="$PWD/$K/root" fly "$t" tests/scripts/same.txt) ;; *) b=$(fly "$t" $K/$v.txt) ;; esac
    [ "$a" = "$b" ] || { [ $v = packed ] && near "$a" "$b"; } || { echo "$t: different ($v)"; echo "$a"; echo "$b"; bad=1; }; done; echo "$t done"; done
[ $bad = 0 ] && echo "all the same" || { echo "DIFFERENT"; exit 1; }
