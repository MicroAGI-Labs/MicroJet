#!/bin/sh
# builds the exterior packages (meshes, distant versions, paint) of the A330/A340/A380 types at low priority:  tools/family_models.sh [type ...]
cd "$(dirname "$0")/.." || exit 1
for t in ${@:-a330-300 a340-300 a380-800 a340-600 a330-900 a330-200 a340-500 a330-800 a340-200}; do
  s=$(date +%s); AC_TYPE=$t taskpolicy -b nice .venv/bin/python aircraft/common/airbus/model/build.py --quality .8 --textures > logs/model_$t.txt 2>&1; echo "$t exit $? $(( $(date +%s) - s )) s"; done
