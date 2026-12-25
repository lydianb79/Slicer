#!/bin/bash
# rebuild.sh wing|puller [OUTDIR]   rebuilds and checks one plane from its params.py. Needs Blender 5.3 and Bambu Studio in /Applications.
set -eo pipefail; cd "$(dirname "$0")/.."; export PLANE=${1:?wing or puller}; T=${2:-$PLANE/build/slices}; mkdir -p "$PLANE/build" "$T"
BL="/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python"; PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
q(){ grep -v "^Blender \|^$\|Read prefs\|Blender quit" || true; }
echo "== parts"; $BL tools/build.py 2>&1 | q
echo "== checks (in parallel)"; pids=(); small=$($PY -c "import sys; sys.path.insert(0, 'tools'); import projects as M; print(*[k for k in M.G if not k.endswith('_L') and k != 'wing_R'])")
$BL $PLANE/check_assembly.py > "$T/c_1move.txt" 2>&1 & pids+=($!)
$BL $PLANE/check_limits.py > "$T/c_2size.txt" 2>&1 & pids+=($!)
$BL tools/check_hinges.py > "$T/c_1swing.txt" 2>&1 & pids+=($!)
$BL tools/check_glue.py > "$T/c_1glue.txt" 2>&1 & pids+=($!)
$PY tools/check_print.py wing_R > "$T/c_3print.txt" 2>&1 & pids+=($!)
$PY tools/check_print.py $small > "$T/c_4print.txt" 2>&1 & pids+=($!)
bad=0; for p in "${pids[@]}"; do wait "$p" || bad=1; done; cat "$T"/c_*.txt | q; [ $bad = 0 ] || { echo "A CHECK FAILED"; exit 1; }
echo "== print projects"; $PY tools/projects.py; $PY tools/projects.py --single "$T/single" > /dev/null
echo "== slicing"; bash tools/slice_check.sh "$T" $PLANE/print/*.3mf "$T"/single/*.3mf
echo "== settings and analysis (in parallel)"; pids=()
$PY tools/check_projects.py "$T" > "$T/a_1settings.txt" 2>&1 & pids+=($!)
$PY tools/flutter.py > "$T/a_2flutter.txt" 2>&1 & pids+=($!)
$PY $PLANE/fin.py > "$T/a_3tail.txt" 2>&1 & pids+=($!)
{ $PY tools/weights.py "$T" > /dev/null && $PY tools/slices.py "$T" > /dev/null && $PY tools/docs.py && $PY tools/overview.py; } > "$T/a_4docs.txt" 2>&1 & pids+=($!)
bad=0; for p in "${pids[@]}"; do wait "$p" || bad=1; done; cat "$T"/a_*.txt; [ $bad = 0 ] || { echo "SETTINGS OR ANALYSIS FAILED"; exit 1; }
