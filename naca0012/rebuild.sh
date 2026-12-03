#!/bin/bash
# Rebuild one variant of this case with the mesher project's tools: the mesh, and with --solve the flow.
#
#   ./rebuild.sh <variant> --project <mesher checkout> --build <mesher build folder> [--threads N] [--out DIR]
#                [--solve [--cores N] [--addons DIR]]
#
# --project   a checkout of the mesher project (tests/tools/run_mesher.sh runs the mesher and checkMesh)
# --build     the mesher's build folder (bin/cartesianMesh; its openfoam_bashrc names the OpenFOAM it was built for)
# --threads   threads for the mesher (default 4)
# --out       where the case is made (default run/<variant> beside this script; choose a new or empty folder)
# --solve     also run the solver with the published dictionaries (decomposePar, foamRun, reconstructPar)
# --cores     processes for the solver (default 4)
# --addons    the folder the project's OpenFOAM add-ons were built into (tools/solver/openfoam/build.sh <folder>);
#             default <project>/work/of_models. Needed only by the variants whose controlDict names one.
set -eo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
VARIANT=${1:-}; shift || true
PROJECT=""; BUILD=""; THREADS=4; OUT=""; SOLVE=0; CORES=4; ADDONS=""
while [ $# -gt 0 ]; do
    case "$1" in
        --project) PROJECT=$2; shift 2 ;;
        --build) BUILD=$2; shift 2 ;;
        --threads) THREADS=$2; shift 2 ;;
        --out) OUT=$2; shift 2 ;;
        --solve) SOLVE=1; shift ;;
        --cores) CORES=$2; shift 2 ;;
        --addons) ADDONS=$2; shift 2 ;;
        *) echo "unknown argument $1"; exit 2 ;;
    esac
done
SRC="$HERE/variants/$VARIANT"
if [ -z "$VARIANT" ] || [ ! -d "$SRC" ]; then
    echo "usage: ./rebuild.sh <variant> --project <mesher checkout> --build <mesher build folder> [--solve]"
    echo "variants: $(ls "$HERE/variants" | tr '\n' ' ')"; exit 2
fi
[ -x "$PROJECT/tests/tools/run_mesher.sh" ] || { echo "--project: no tests/tools/run_mesher.sh in '$PROJECT'"; exit 2; }
[ -x "$BUILD/bin/cartesianMesh" ] || { echo "--build: no bin/cartesianMesh in '$BUILD'"; exit 2; }
PROJECT=$(cd "$PROJECT" && pwd); BUILD=$(cd "$BUILD" && pwd)
OUT=${OUT:-$HERE/run/$VARIANT}
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
if [ -n "$(find "$OUT" -mindepth 1 -maxdepth 1 -print -quit)" ]; then
    echo "Output directory contains files. Choose a new --out directory: $OUT" >&2
    exit 2
fi
cp -r "$SRC/system" "$SRC/constant" "$SRC/0" "$OUT/"
GEOM=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["geometry"])' "$SRC/variant.json")
gunzip -c "$HERE/geometry/$GEOM" > "$OUT/constant/geometry.fms"
TWOD=$(python3 -c 'import json,sys; print(1 if json.load(open(sys.argv[1])).get("twoD") else 0)' "$SRC/variant.json")
CELLS=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("cells"))' "$SRC/result.json")
# the mesher runs with a mesh-only controlDict; the solver's comes back afterwards
mv "$OUT/system/controlDict" "$OUT/system/controlDict.solver"
cat > "$OUT/system/controlDict" <<'EOF'
FoamFile { format ascii; class dictionary; object controlDict; }
application cartesianMesh; startFrom latestTime; startTime 0; stopAt endTime; endTime 1;
deltaT 1; writeControl timeStep; writeInterval 1; writeFormat ascii; writePrecision 8;
writeCompression off; timeFormat general; timePrecision 8; runTimeModifiable true;
EOF
echo "meshing $VARIANT in $OUT ($THREADS threads)"
if [ "$TWOD" = 1 ]; then export MESHER_EXE=cartesian2DMesh; fi
mesh_exit=0
EXTENDED=0 "$PROJECT/tests/tools/run_mesher.sh" "$OUT" "$BUILD" "$THREADS" 60 10 > "$OUT/log.runner" 2>&1 || mesh_exit=$?
mv "$OUT/system/controlDict.solver" "$OUT/system/controlDict"
STATUS=$(cat "$OUT/STATUS" 2>/dev/null || echo "NO STATUS")
echo "mesher: $STATUS"
GOT=$(echo "$STATUS" | sed -n 's/.*cells=\([0-9]*\).*/\1/p')
echo "cells: $GOT (published: $CELLS)"
if [ "$mesh_exit" -ne 0 ]; then
    tail -15 "$OUT/log.runner" >&2
    exit "$mesh_exit"
fi
case "$STATUS" in PASS\ cells=*|PASS) ;; *) echo "the mesh did not pass checkMesh; not solved"; exit 1 ;; esac
# Apply the symmetry/empty roles to the new mesh before reading the archived fields.
PYTHONPATH="$PROJECT/tools/solver" python3 -B - "$OUT" <<'PYSETUP'
from pathlib import Path
import sys
import setup
case = Path(sys.argv[1])
changes = setup.patch_type_changes(case, setup.load(case))
setup.set_patch_types(case, changes)
PYSETUP
[ "$SOLVE" = 1 ] || exit 0
BASHRC=$(cat "$BUILD/openfoam_bashrc" 2>/dev/null || echo /opt/openfoam13/etc/bashrc)
ADDONS=${ADDONS:-$PROJECT/work/of_models}
cd "$OUT"
bash -c '
source "$0" > /dev/null 2>&1 || exit 1
set -eo pipefail
export LD_LIBRARY_PATH="$1/lib-of$WM_PROJECT_VERSION:$LD_LIBRARY_PATH"
CORES=$2
POT=$(python3 -c "import json; print(1 if json.load(open(\"system/solverSetup.json\")).get(\"initial\", {}).get(\"potentialFlow\") else 0)")
sed -i "s/^\(\s*numberOfSubdomains\s\+\)[0-9]\+;/\1$CORES;/" system/decomposeParDict
if [ "$CORES" -gt 1 ]; then
    decomposePar -force > log.decomposePar 2>&1
    MPI="mpirun -np $CORES"; [ "$(id -u)" = 0 ] && MPI="mpirun --allow-run-as-root -np $CORES"
    [ "$POT" = 1 ] && $MPI potentialFoam -writep -parallel > log.potentialFoam 2>&1
    $MPI foamRun -parallel > log.foamRun 2>&1
    reconstructPar -latestTime > log.reconstructPar 2>&1
else
    [ "$POT" = 1 ] && potentialFoam -writep > log.potentialFoam 2>&1
    foamRun > log.foamRun 2>&1
fi
' "$BASHRC" "$ADDONS" "$CORES"
echo "solved; the latest time folder holds the result (compare with result.json)"
python3 -B "$HERE/section_result.py" "$OUT" --project "$PROJECT" | tee "$OUT/section-forces.json"
