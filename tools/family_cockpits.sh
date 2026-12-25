#!/bin/sh
# Builds the flight decks of the A330 and A340: model/cockpit.glb, cockpit/cockpit.json, cockpit/textures of aircraft/a330-300 and aircraft/a340-300.
#   tools/family_cockpits.sh [a330] [a340] [--notex] [--tiles]      (no name: both; --notex: geometry and cockpit.json only; --tiles: surface textures anew)
# Low priority, one after the other, no GPU. Afterwards: tools/merge_aircraft.py aircraft/<type>
cd "$(dirname "$0")/.." || exit 1
V=""; F=""; for a in "$@"; do case "$a" in --*) F="$F $a";; *) V="$V $a";; esac; done
mkdir -p logs; r=0
for v in ${V:-a330 a340}; do
  L="logs/cockpit_$v.log"; echo "$v ..."
  if VARIANT=$v taskpolicy -b nice .venv/bin/python -B aircraft/common/airbus/cockpit330/build330.py $F > "$L" 2>&1; then grep -E "tris|skin check" "$L" | cut -c1-240; else r=1; echo "$v FAILED, see $L"; tail -5 "$L"; fi
done; exit $r
