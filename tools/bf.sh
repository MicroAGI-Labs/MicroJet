#!/bin/sh
# builds the flight-model test program; prints the first errors and ends with "BUILD OK" or "BUILD FAILED"
cd "$(dirname "$0")/.." && o=$(taskpolicy -b nice .venv/bin/ninja -C build/fdm fdm_test 2>&1); r=$?
if [ $r = 0 ]; then echo "BUILD OK"; else echo "$o" | grep -E "error:|FAILED|Undefined|undefined" | sed 's/.*scratch-[^/]*\///' | cut -c1-300 | head -${1:-5}; echo "BUILD FAILED"; fi; exit $r
