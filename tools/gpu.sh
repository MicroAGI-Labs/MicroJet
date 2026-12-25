#!/bin/sh
# Run a GPU program that does NOT take the lock itself (OpenGL / python bakers): tools/gpu.sh <seconds> cmd args...
# One GPU job at a time, killed after <seconds>. Programs that include src/core/GpuGuard.h lock on their own; do not wrap those.
R="$(cd "$(dirname "$0")/.." && pwd)"; T="$1"; shift
exec /usr/bin/lockf -k "$R/.gpu.lock" /usr/bin/perl -e 'alarm shift; exec @ARGV' "$T" "$@"
