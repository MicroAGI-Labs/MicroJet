#!/bin/sh
# Continue the terrain bake after an interruption (finished blocks are skipped). CPU only, low priority.
cd "$(dirname "$0")/.."
export NP=${NP:-10}
exec nice -n 15 .venv/bin/python pipeline/bake_all.py fine index blocks upper index > logs/bake_5.log 2>&1
