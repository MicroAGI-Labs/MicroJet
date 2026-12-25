#!/bin/sh
# Replays a UI script in the real game window code. usage: tools/uitest.sh <script> [max seconds]
cd "$(dirname "$0")/.."; mkdir -p logs; L=logs/$(basename "$1" .txt).log
MICROJET_NO_AUDIO=1 ./build/main/microjet --uitest "$1" > "$L" 2>&1 & P=$!; i=0
while kill -0 $P 2>/dev/null; do sleep 1; i=$((i+1)); if [ $i -ge "${2:-90}" ]; then echo "stopped after $i s"; kill $P; break; fi; done
wait $P; echo "exit $?"; cat "$L"
