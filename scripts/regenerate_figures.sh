#!/usr/bin/env bash
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
W="${1:?Provide a NEW disposable output directory}"
if [ -e "$W" ]; then echo 'Output directory must not exist'; exit 1; fi
mkdir -p "$W"; W="$(cd "$W" && pwd)"
for d in saps_step13 saps_step19 saps_step20_complete saps_step21 saps_step22 scripts; do cp -a "$R/$d" "$W/"; done
python "$W/saps_step13/make_figures.py"
python "$W/saps_step19/analyze19.py"
python "$W/saps_step20_complete/analyze20.py"
(cd "$W/saps_step21" && python analyze21.py)
python "$W/scripts/plot_diagnostics.py"
echo "Regenerated figures and supporting tables in $W; original observations untouched."
