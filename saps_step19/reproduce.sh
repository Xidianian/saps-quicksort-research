#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
# Run in a COPY of the package, not the archival directory.
# The exact recorded schedule is retained in *_input.txt.
# CPU 0 must be accessible; otherwise document a protocol amendment.
taskset -c 0 true
# Same source and flags as archived run.
g++ -std=c++17 -O3 -Wall -Wextra -pedantic -DCOUNTED=0 timing19.cpp -o timing19 2>build.log
g++ -std=c++17 -O3 -Wall -Wextra -pedantic -DCOUNTED=1 native18.cpp -o counted19 2>>build.log
taskset -c 0 ./timing19 overhead > timer_overhead_ns.txt
taskset -c 0 ./timing19 < pilot_input.txt > pilot_raw.csv
taskset -c 0 ./timing19 < main_input.txt > main_raw.csv
python count19.py
python analyze19.py
python audit19.py
