#!/bin/bash
# Every failure of the catalogue, one at a time, in cruise and on approach; writes the range of every value:  [AC=<type>] tests/controls/failures.sh <ranges file>  then lamps.py <type> <ranges file>
cd "$(dirname "$0")/../.." || exit 1; export AC=${AC:-a350-900}; case $1 in /*) export SKY_RANGES=$1;; *) export SKY_RANGES="$PWD/$1";; esac; D=logs/fail_$AC; mkdir -p "$D"
IDS=$(sed -n '/Damage::catalog()/,/^}/p' src/fdm/Damage.cpp | grep -oE '\{"[a-z0-9-]+", *"(Engines|Systems|Flight controls|Gear|Structure|Weather)"' | cut -d'"' -f2)
for f in $IDS; do
    printf 'norender\ncalm\nwx Fair\nstart air 46.9 7.4 25000 240 290\n4 set ap/cmd/ap1 1\n5 set controls/tla-1 0.7\n5 set controls/tla-2 0.7\n5 set controls/tla-3 0.7\n5 set controls/tla-4 0.7\n8 set fail/%s 1\n100 end\n' "$f" > "$D/$f.txt"
    (tools/norun.sh "$D/$f.txt" 120 > "$D/$f.log" 2>&1; tail -1 "$D/$f.log" | grep -q "^done" || echo "$AC $f: $(tail -1 "$D/$f.log")") & while [ "$(jobs -r | wc -l)" -ge 5 ]; do sleep .3; done
done; wait; echo "$AC: $(echo "$IDS" | wc -l) failures tried"
