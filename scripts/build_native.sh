#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p _build
CXX=${CXX:-g++}
"$CXX" -std=c++17 -O3 -DCOUNTED=1 saps_step18/native18.cpp -o _build/counted
"$CXX" -std=c++17 -O3 -DCOUNTED=0 saps_step18/native18.cpp -o _build/release
"$CXX" -std=c++17 -O3 -DCOUNTED=0 saps_step19/timing19.cpp -o _build/timing19
"$CXX" -std=c++17 -O3 saps_step21/adversary21.cpp -o _build/adversary21
"$CXX" -std=c++17 -O3 saps_step22/diagnostic22.cpp -o _build/diagnostic22
sha256sum _build/counted _build/release _build/timing19 _build/adversary21 _build/diagnostic22 > _build/rebuilt_SHA256SUMS.txt
