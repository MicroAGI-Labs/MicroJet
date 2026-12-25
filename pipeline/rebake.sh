#!/bin/sh
# Rebuild everything outside the Swiss surveys into data/world_new (a copy-on-write clone of data/world); swap the folders when finished. CPU only, low priority.
cd "$(dirname "$0")/.."; set -e
export NP=${NP:-10} OMP_NUM_THREADS=1 SKY_OUT="$PWD/data/world_new"
[ -d data/world_new ] || cp -Rc data/world data/world_new
PY="nice -n 15 .venv/bin/python"
[ -f data/world_new/.cleaned ] || { $PY pipeline/outdated.py && touch data/world_new/.cleaned; }
$PY pipeline/bake_all.py paint blocks upper index
rm -f data/world_new/bld/base.json; cp -c data/world/bld/*.bin data/world_new/bld/ 2>/dev/null || true
$PY pipeline/bake_buildings2.py
$PY pipeline/bake_nav.py
$PY pipeline/bake_taxi.py data/world_new
$PY pipeline/mark_terminals.py data/world_new
echo ALL DONE
