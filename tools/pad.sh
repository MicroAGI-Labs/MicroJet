#!/bin/sh
# Frame times at the size of a 13 inch iPad Pro with its settings: tools/pad.sh [scripts]  (PROF=1: every step; V=old: the version kept in logs/sw/oldroot). Its graphics chip has a quarter of the cores of an M5 Max: count on 4 times these numbers.
cd "$(dirname "$0")/.."; [ $# = 0 ] && set -- pad1 pad2; export MICROJET_TABLET=1 MICROJET_NO_AUDIO=1; [ -n "$PROF" ] && export SKY_PROF=1
B=./build/main/microjet; [ "$V" = old ] && { B=./logs/sw/oldroot/build/main/microjet; export MICROJET_ROOT="$PWD/logs/sw/oldroot"; }
for s in "$@"; do perl -e 'alarm 150; exec @ARGV' $B ${AC:+--aircraft "$AC"} --script "$PWD/tests/scripts/$s.txt" 2>&1 | grep -E " ms|over 8|ERROR|bench"; done
