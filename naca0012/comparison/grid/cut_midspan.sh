#!/usr/bin/env bash
# Sample the mesh geometry once. No flow solve or pre-existing flow fields are needed.
set -euo pipefail
if [[ $# != 2 ]]; then
    echo "Usage: cut_midspan.sh /path/to/written/disk /new/scratch/directory" >&2
    exit 2
fi
mesh=$(realpath "$1")
out=$(realpath -m "$2")
command -v foamPostProcess >/dev/null || { echo "Source OpenFOAM Foundation 14 first" >&2; exit 2; }
[[ -f "$mesh/constant/polyMesh/faces" ]] || { echo "Missing input polyMesh" >&2; exit 2; }
mkdir "$out"
mkdir -p "$out"/{0,constant,system}
ln -s "$mesh/constant/polyMesh" "$out/constant/polyMesh"
cp "$mesh/system/"{fvSolution,fvSchemes} "$out/system/"
cat > "$out/system/controlDict" <<'EOF'
FoamFile { version 2.0; format ascii; class dictionary; object controlDict; }
application foamPostProcess;
startFrom startTime;
startTime 0;
stopAt endTime;
endTime 1;
deltaT 1;
writeControl timeStep;
writeInterval 1;
writePrecision 17;
writeFormat ascii;
EOF
cat > "$out/0/p" <<'EOF'
FoamFile { version 2.0; format ascii; class volScalarField; object p; }
dimensions [0 2 -2 0 0 0 0];
internalField uniform 0;
boundaryField
{
    "(upper|lower|FarField)" { type zeroGradient; }
    "(Symmetry|Symmetry1)" { type symmetryPlane; }
}
EOF
cat > "$out/system/section" <<'EOF'
type surfaces;
libs ("libsampling.so");
writeControl writeTime;
surfaceFormat foam;
fields (p);
interpolationScheme cell;
surfaces
{
    section
    {
        type cutPlane;
        point (0 0 0);
        normal (0 0 1);
        interpolate false;
    }
}
EOF
foamPostProcess -case "$out" -time 0 -func section > "$out/log.cutPlane" 2>&1
test -s "$out/postProcessing/section/0/section/faces"
