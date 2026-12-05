#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -Wall -Wextra -pedantic -DCOUNTED=1 native18.cpp -o counted
g++ -std=c++17 -O3 -Wall -Wextra -pedantic -DCOUNTED=0 native18.cpp -o release
g++ -std=c++17 -O1 -g -fno-omit-frame-pointer -fno-pie -no-pie -fsanitize=address,undefined -DCOUNTED=1 native18.cpp -o sanitized
