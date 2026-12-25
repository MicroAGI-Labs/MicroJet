#!/bin/sh
export PYTHONPATH="$PWD/aircraft/a350-900/model/src"
# meshes, wing paint and livery of the family types again
for t in ${@:-a330-300 a380-800 a340-600 a330-900 a340-300 a330-200 a340-500 a330-800 a340-200}; do s=$(date +%s)
 ( cd aircraft/common/airbus/model && AC_TYPE=$t nice -n 8 ../../../../.venv/bin/python build.py --quality .8 && AC_TYPE=$t nice -n 8 ../../../../.venv/bin/python textures.py wing && AC_TYPE=$t nice -n 8 ../../../../.venv/bin/python livery.py microjet ) > logs/model_$t.txt 2>&1 || { echo "$t FAILED"; tail -5 logs/model_$t.txt; continue; }
 .venv/bin/python tools/merge_aircraft.py aircraft/$t > /dev/null && echo "$t ok $(( $(date +%s)-s )) s"; done
