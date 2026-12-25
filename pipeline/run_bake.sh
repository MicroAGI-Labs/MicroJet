#!/bin/sh
cd "$(dirname "$0")/.."
export NP=15
.venv/bin/python pipeline/bake_all.py gva > logs/bake_1.log 2>&1
.venv/bin/python pipeline/bake_all.py upper index > logs/bake_2.log 2>&1
.venv/bin/python pipeline/bake_all.py blocks fine upper index > logs/bake_3.log 2>&1
