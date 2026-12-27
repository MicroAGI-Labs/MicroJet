#!/bin/sh
# everything of a Boeing type that is made from its flight model and its model: package.json, effects, damage, ground equipment, checklists, sounds, merged aircraft.json:  tools/bo_package.sh [type ...]   (QUICK=1: no vehicles)
cd "$(dirname "$0")/.." || exit 1; P=.venv/bin/python
for t in ${@:-b737-800 b747-400 b757-200 b767-300er b777-300er b787-9 b727-200}; do
  [ -f aircraft/$t/model/exterior.glb ] || { echo "$t: no exterior yet"; continue; }
  AC_TYPE=$t nice $P aircraft/common/boeing/package.py || continue
  [ -n "$QUICK" ] || for g in tug bridge service; do nice $P aircraft/common/ground/$g.py aircraft/$t > /dev/null || echo "$t: $g failed"; done
  $P aircraft/common/boeing/gen_checklists.py $t; [ -f aircraft/common/boeing/gen_sounds.py ] && $P aircraft/common/boeing/gen_sounds.py $t; $P tools/merge_aircraft.py aircraft/$t | cut -c1-300; done
