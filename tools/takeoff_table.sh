#!/bin/sh
# Take-off table of an aircraft for the game (about 4 minutes): every flap setting, airport height, temperature and weight flown by the full flight model.
# Run it after a change of thrust, drag, lift, brakes or speeds:  tools/takeoff_table.sh aircraft/a350-900 "150 176 202 228 254 280"
A=${1:-aircraft/a350-900}; W=${2:-150 176 202 228 254 280}; T=$(mktemp -d); set -- $W; S=$(($2-$1)); F=$1; for x in $W; do L=$x; done
for h in ${ALTS:-0 2000 4000 6000 8000}; do for i in ${ISAS:-0 15 27 39}; do echo "$h $i"; done; done | xargs -P 6 -L 1 sh -c "nice -n 10 ${FDMT:-./build/fdm/fdm_test} --dir=$A --tofl-raw \$0 \$1 $F $L $S > $T/\$0_\$1.txt"
.venv/bin/python tools/takeoff_table.py "$A" "$T"
