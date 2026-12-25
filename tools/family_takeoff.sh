#!/bin/sh
# take-off tables (FLEX temperature, heaviest weight) of the A330/A340/A380 types, coarser than the A350's; about 5 to 8 minutes each:  tools/family_takeoff.sh [type ...]
cd "$(dirname "$0")/.." || exit 1; export ALTS="0 4000 8000" ISAS="0 15 35"
for t in ${@:-a330-300 a340-300 a380-800 a340-600 a330-900 a330-200 a340-500 a330-800 a340-200}; do
  case $t in a330-[23]00) W="140 166 192 218 244";; a330-*) W="146 172 199 226 253";; a340-[23]00) W="150 182 214 246 278";; a340-600) W="200 243 286 329 372";; a340-500) W="196 240 284 328 372";; a380*) W="320 385 450 515 580";; esac
  s=$(date +%s); tools/takeoff_table.sh aircraft/$t "$W" > logs/tot_$t.txt 2>&1; echo "$t exit $? $(($(date +%s) - s)) s $(tail -1 logs/tot_$t.txt | cut -c1-160)"; done
