#!/bin/sh
# Paints all types again after a change of aircraft/common/liveries: tools/bake_liveries.sh [type ...]   (then tools/bake_textures.sh <type>)
cd "$(dirname "$0")/.."; R=$PWD; P=$R/.venv/bin/python
for t in ${*:-a350-900 shift a350-1000 a330-200 a330-300 a330-800 a330-900 a340-200 a340-300 a340-500 a340-600 a380-800}; do case $t in
 shift) (cd aircraft/a350-900/model/src && nice -n 10 "$P" livery.py shift);;
 a350-900) (cd aircraft/a350-900/model/src && nice -n 10 "$P" livery.py microjet);;
 a350-1000) (cd aircraft/a350-900/model/src && A350_VARIANT=1000 nice -n 10 "$P" livery.py microjet);;
 *) (cd aircraft/common/airbus/model && AC_TYPE=$t nice -n 10 "$P" livery.py microjet);; esac || { echo "FAILED $t"; exit 1; }; echo "$t painted"; done
