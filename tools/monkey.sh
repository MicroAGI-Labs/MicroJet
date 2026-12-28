#!/bin/sh
# Random clicks, fingers, keys, failures and flights: tools/monkey.sh <seconds> [seed] [1 = also other aircraft]   MOUSE=1: mouse and keyboard of the Mac instead of fingers
# B=chk (default: checks bounds and undefined behaviour, freed memory is overwritten) or B=main. The log ends with "monkey done: … 0 problems".
cd "$(dirname "$0")/.."; S=${1:-60}; N=${2:-1}; B=${B:-chk}; L=logs/monkey_$N.log; C=logs/sw/monkey_$N.txt; mkdir -p logs/sw logs/monkey_clips
printf '1 monkey %s %s %s\n%s quit\n' "$S" "$N" "${3:-0}" "$((S+15))" > $C
[ -n "$MOUSE" ] || export MICROJET_TABLET=1
export MICROJET_CLIPS="${MICROJET_CLIPS:-$PWD/logs/monkey_clips}" MICROJET_NO_AUDIO=1 MallocScribble=1 MallocPreScribble=1 UBSAN_OPTIONS=print_stacktrace=1
nice -n 8 ./build/$B/microjet --uitest "$PWD/$C" > "$L" 2>&1 & P=$!; i=0
while kill -0 $P 2>/dev/null; do sleep 1; i=$((i+1)); if [ $i -ge $((S+120)) ]; then echo "stopped after $i s"; kill $P; break; fi; done; wait $P; echo "exit $?"
grep -nE "BAD|STUCK|runtime error|Hardening|assertion|GPU error|GPU ERROR|WATCHDOG|monkey done|terminating|exception" "$L" | cut -c1-260 | sort -t: -k2 -u | head -30
