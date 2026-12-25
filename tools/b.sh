#!/bin/zsh
# build; prints errors and ends with one line, "BUILD OK" or "BUILD FAILED":  tools/b.sh [targets]
cd "$(dirname "$0")/.."; o=$(.venv/bin/ninja -C build/main -j4 ${@:-microjet} 2>&1); r=$?
if [ $r = 0 ]; then echo "BUILD OK"; else print -r -- "$o" | grep -E "error|FAILED|undefined|Undefined|referenced from|^  \"|symbol" | grep -v "ld: warning" | cut -c1-400; echo "BUILD FAILED"; fi; exit $r
