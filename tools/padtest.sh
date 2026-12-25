#!/bin/sh
# Runs the iPad app (Catalyst build) with a script of fingers: tools/padtest.sh <script> [max seconds]   MICROJET_VIEW=1210x834: an 11 inch iPad; SKY_STAY=1: fly on when the window is covered (else the game pauses, as on an iPad)
cd "$(dirname "$0")/.."; L=logs/padapp_$(basename "$1" .txt).log; export MICROJET_VIEW=${MICROJET_VIEW:-1376x1032} MICROJET_NO_AUDIO=1
"build/pad/MicroJet iPad.app/Contents/MacOS/microjet" --root "${ROOT:-$PWD}" --uitest "$PWD/$1" > "$L" 2>&1 & P=$!; i=0
while kill -0 $P 2>/dev/null; do sleep 1; i=$((i+1)); if [ $i -ge "${2:-90}" ]; then echo "stopped after $i s"; kill $P; break; fi; done; wait $P; echo "exit $?"; cat "$L"
