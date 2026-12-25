#!/bin/sh
# package.json, effects.json, damage.json, ground equipment and the merged aircraft.json of the A330/A340/A380 types (after tools/family_models.sh):  tools/family_packages.sh [type ...]
cd "$(dirname "$0")/.." || exit 1; P=.venv/bin/python
for t in ${@:-a330-300 a330-200 a330-900 a330-800 a340-300 a340-200 a340-600 a340-500 a380-800}; do
  [ -f aircraft/$t/model/exterior.glb ] || { echo "$t: no exterior yet"; continue; }
  AC_TYPE=$t nice $P aircraft/common/airbus/package.py || continue
  for g in tug bridge service; do nice $P aircraft/common/ground/$g.py aircraft/$t > /dev/null || echo "$t: $g failed"; done
  $P aircraft/common/airbus/gen_checklists.py $t > /dev/null; $P aircraft/common/airbus/gen_sounds.py $t > /dev/null; $P tools/merge_aircraft.py aircraft/$t > /dev/null; done
