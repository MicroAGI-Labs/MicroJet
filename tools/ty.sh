#!/bin/sh
# tools/ty.sh <aircraft id> [test ...]: flies the type tests of an aircraft on the low-power cores, a few at a time, and prints the results (tests: stance turn fuel engine speeds vspeeds climbout landing climb autoland hand range sar tofl surface high jdn rewind)
id=$1; shift; [ $# -eq 0 ] && set -- stance turn fuel engine speeds vspeeds order pedals engineout direct alpha climbout landing climb autoland hand flare range sar tofl surface high jdn rewind rops
for t in "$@"; do taskpolicy -b ${FDMT:-./build/fdm/fdm_test} --dir=aircraft/$id type-$t > "logs/ty_${id}_$t.txt" 2>&1 & done; wait
for t in "$@"; do grep -E "^PASS|^FAIL|UNEXP|CRASH|cannot" "logs/ty_${id}_$t.txt" | cut -c1-150; done
