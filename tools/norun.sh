#!/bin/sh
# Physics-only script run (no graphics, no sound) with a time limit: [AC=a340-300] tools/norun.sh <script> [max s]
cd "$(dirname "$0")/.."; MICROJET_NO_AUDIO=1 nice -n 5 "${MICROJET_BIN:-./build/main/microjet}" ${AC:+--aircraft "$AC"} --script "$1" & P=$!; (sleep "${2:-400}"; kill $P 2>/dev/null) > /dev/null 2>&1 & W=$!; wait $P; r=$?; pkill -P $W 2>/dev/null; kill $W 2>/dev/null; exit $r
