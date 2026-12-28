#!/bin/sh
# First start without any compiled shader:  tools/first.sh [program]   prints how long it takes until the first flight is ready, and hitches after it
cd "$(dirname "$0")/.."; N="mj_first_$$"; cp "${1:-build/main/microjet}" "build/main/$N"; D="$(getconf DARWIN_USER_CACHE_DIR)"
for i in 1 2; do echo "start $i"; T=$(date +%s); MICROJET_ROOT="${MICROJET_ROOT:-$PWD}" SKY_HITCH=60 MICROJET_NO_AUDIO=1 nice -n 0 "build/main/$N" --uitest tests/scripts/first_start.txt 2>&1 | grep -iE "fps|HITCH|error|fail|start" | cut -c1-170 | head -12; echo "$(( $(date +%s) - T )) s in all"; done
rm -f "build/main/$N"; rm -rf "$D/$N"
