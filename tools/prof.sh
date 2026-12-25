#!/bin/sh
# times of every step of the picture. usage: tools/prof.sh <script with "bench" lines>   (slower as a whole than the real game; for comparing steps)
cd "$(dirname "$0")/.."; SKY_PROF=1 MICROJET_NO_AUDIO=1 perl -e 'alarm 200; exec @ARGV' ./build/main/microjet --script "$1" 2>&1 | grep -E " ms |ERROR"
