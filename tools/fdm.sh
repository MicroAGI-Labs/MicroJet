#!/bin/sh
# flight-model test program for one aircraft: tools/fdm.sh <aircraft id> <arguments of fdm_test ...>
cd "$(dirname "$0")/.." && a=$1 && shift && exec ./build/fdm/fdm_test --dir=aircraft/$a "$@"
