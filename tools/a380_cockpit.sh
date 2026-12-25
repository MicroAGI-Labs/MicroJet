#!/bin/sh
# Builds the A380 flight deck: aircraft/a380-800/model/cockpit.glb, cockpit/cockpit.json, cockpit/textures  (options: --tiles rebuilds the detail tiles, --notex keeps the textures)
cd "$(dirname "$0")/.." && exec nice -n 15 .venv/bin/python -B aircraft/common/airbus/cockpit380/build.py "$@"
