#!/bin/bash
# From a fresh clone to a running game: tools/setup.sh [--small | --alps] [--raw]
# Needs the Command Line Tools of Xcode (xcode-select --install). Puts cmake, ninja and a few Python packages into .venv, builds the flight dynamics library and the game,
# and loads aircraft, pictures and scenery (5.5 GB; --small: 2.3 GB, enough for a phone; --alps: 31 GB) into this folder.
# --raw: the models and pictures of the aircraft as they are, for changing them (2.8 GB more; docs/ADD_AIRCRAFT.md)
set -euo pipefail; cd "$(dirname "$0")/.."
xcode-select -p >/dev/null 2>&1 || { echo "Please install the Command Line Tools first:  xcode-select --install"; exit 1; }
if [ ! -x .venv/bin/ninja ]; then
  if command -v uv >/dev/null; then uv venv -q --python 3.12 .venv; uv pip install -q --python .venv/bin/python cmake ninja numpy scipy pillow
  else python3 -m venv .venv; .venv/bin/pip install -q cmake ninja numpy scipy pillow; fi
fi
[ -f build/jsbsim/src/libJSBSim.a ] || { .venv/bin/cmake -S third_party/jsbsim -B build/jsbsim -G Ninja -DCMAKE_MAKE_PROGRAM="$PWD/.venv/bin/ninja" -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS="-O2 -fno-math-errno '-ffile-prefix-map=$PWD/='" -DCMAKE_OSX_DEPLOYMENT_TARGET=15.0 -DBUILD_SHARED_LIBS=OFF -DBUILD_PYTHON_MODULE=OFF -DBUILD_DOCS=OFF -DSYSTEM_EXPAT=OFF >/dev/null; .venv/bin/ninja -C build/jsbsim libJSBSim; }
[ -f build/main/build.ninja ] || .venv/bin/cmake -S . -B build/main -G Ninja -DCMAKE_MAKE_PROGRAM="$PWD/.venv/bin/ninja" >/dev/null
tools/make_app.sh
[ -n "${NO_ASSETS:-}" ] || ./install.sh --dir "$PWD" --assets-only "$@"
echo "Ready: open MicroJet.app"
