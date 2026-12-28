#!/bin/zsh
# take-off tables of all types (or those named) flown again with the heights, temperatures and weights they already have, then merged into aircraft.json; about 2 min a type:  tools/all_takeoff.sh [types...]
cd "${0:h}/.."; mkdir -p logs; L=($*); [[ ${#L} = 0 ]] && L=(aircraft/*/fdm/takeoff.json(:h:h:t))
for t in $L; do eval $(.venv/bin/python -c "
import json;j=json.load(open('aircraft/$t/fdm/takeoff.json'));g=lambda k:' '.join('%g'%x for x in j[k]);print('export ALTS=\"%s\" ISAS=\"%s\"; W=\"%s\"'%(g('alt_ft'),g('isa'),g('mass_t')))")
  s=$(date +%s); tools/takeoff_table.sh aircraft/$t "$W" > logs/tot_$t.txt 2>&1; echo "$t exit $? $(($(date +%s) - s)) s $(tail -1 logs/tot_$t.txt | cut -c1-120)"; .venv/bin/python tools/merge_aircraft.py aircraft/$t > /dev/null || echo "merge $t FAILED"; done
