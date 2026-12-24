#!/bin/bash
# Rebuilds and checks everything from cad/params.py. Needs Blender 5.3 and Bambu Studio in /Applications.
set -eo pipefail; cd "$(dirname "$0")/.."; T=${1:-build/slices}; mkdir -p build "$T"
BL="/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python"; PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
q(){ grep -v "^Blender \|^$\|Read prefs\|Blender quit" || true; }
echo "== parts"; $BL cad/build.py 2>&1 | q
echo "== checks (in parallel)"; pids=()
$BL cad/check_assembly.py > "$T/c_1move.txt" 2>&1 & pids+=($!)
$BL cad/check_limits.py > "$T/c_2size.txt" 2>&1 & pids+=($!)
$PY cad/check_print.py wing_R > "$T/c_3print.txt" 2>&1 & pids+=($!)
$PY cad/check_print.py shell canopy nose core elevon_R fin_R joiner cam_clip cover_R horn_R > "$T/c_4print.txt" 2>&1 & pids+=($!)
bad=0; for p in "${pids[@]}"; do wait "$p" || bad=1; done; cat "$T"/c_*.txt | q; [ $bad = 0 ] || { echo "A CHECK FAILED"; exit 1; }
echo "== print projects"; $PY scripts/make_projects.py; $PY scripts/make_projects.py --single "$T/single" > /dev/null
echo "== slicing"; bash scripts/slice_check.sh "$T" print/*.3mf "$T"/single/*.3mf
$PY scripts/weights.py "$T" > /dev/null; $PY scripts/slices.py "$T"
echo "== analysis"; $PY analysis/flutter.py; $PY scripts/make_docs.py
