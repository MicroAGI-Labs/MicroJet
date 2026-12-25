#!/bin/sh
# Frame times at the size of a 13 inch iPad Pro with its settings: tools/pad.sh [scripts]  (PROF=1: every step). Its graphics chip has a quarter of the cores of an M5 Max: count on 4 times these numbers.
cd "$(dirname "$0")/.."; [ $# = 0 ] && set -- pad1 pad2; export MICROJET_TABLET=1 MICROJET_NO_AUDIO=1; [ -n "$PROF" ] && export SKY_PROF=1
for s in "$@"; do perl -e 'alarm 150; exec @ARGV' ./build/main/microjet ${AC:+--aircraft "$AC"} --script "tests/scripts/$s.txt" 2>&1 | grep -E " ms|over 8|ERROR|bench"; done
