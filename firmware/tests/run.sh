#!/bin/sh
# Tests that run on a PC, no ESP32 needed.
set -e
cd "$(dirname "$0")"
out=$(mktemp -d)
C="g++ -std=c++17 -O2 -Wall -Wextra"
$C test_motion.cpp ../components/automask/motion.cpp -o "$out/motion"
$C test_lines.cpp ../components/automask/motion.cpp -o "$out/lines"
$C test_tmc.cpp ../components/automask/tmc2209.cpp -o "$out/tmc"
"$out/motion"
"$out/lines"
"$out/tmc"
