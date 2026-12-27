#!/bin/bash
# type tests of a Boeing with the separate test program build/fdmb: [J=<at the same time>] tools/bo.sh <type> [tests...]; results logs/bo_<type>_<test>.txt
cd "$(dirname "$0")/.."; export T=$1; shift; [ $# = 0 ] && set -- stance turn fuel engine speeds climbout landing climb autoland hand range tofl
printf '%s\n' "$@" | xargs -P "${J:-12}" -I{} sh -c 'nice -n 8 ${LOWPOWER:+taskpolicy -b} ./build/fdmb/fdm_test --dir=aircraft/$T type-{} -v > logs/bo_${T}_{}.txt 2>&1; echo "{}: $(grep -a "checks," logs/bo_${T}_{}.txt)"; grep -a "^FAIL" logs/bo_${T}_{}.txt | cut -c1-150'
