#!/bin/sh
# same pictures with the kept old version and the present one: tools/cmp_render.sh old|new [air gate night]
cd "$(dirname "$0")/.."; V=$1; shift; [ $# = 0 ] && set -- air gate night
B=./build/main/microjet; [ "$V" = old ] && { B=./logs/sw/oldroot/build/main/microjet; export MICROJET_ROOT="$PWD/logs/sw/oldroot"; }
for s in "$@"; do sed "s/VER/$V/" tests/scripts/cmp_$s.txt > logs/sw/cmp_$V$s.txt; MICROJET_NO_AUDIO=1 perl -e 'alarm 120; exec @ARGV' $B ${AC:+--aircraft "$AC"} --script "$PWD/logs/sw/cmp_$V$s.txt" 2>&1 | grep -iE "error|fail" ; done; ls -la shots/cmp | grep $V
