# Reproduce the finite-wing mesh and flow

This package contains the wing and spherical fluid surface in Tessera FMS
format, the saved mesh dictionaries, and the solver input for the published
eight-angle comparison. The surface has all four named regions. No geometry
generation or CAD conversion is required.

## Build Tessera

Use Linux with OpenFOAM Foundation 14, an MPI launcher, Python 3, a C++17
compiler, rsync and the NumPy, SciPy, PyYAML and VTK Python packages required
by Tessera. The original runs used Ubuntu 22.04 and Foundation build
`14-a4867fc914c1`. From a directory outside this checkout, build the matching
mesher revision. The GitHub account needs read access to Tessera.

```bash
git clone https://github.com/Ultravis66/tessera.git
git -C tessera checkout f17442c1f2d5c4dd6d1e0dfdf0fb4c3e9fa927a6
export TESSERA="$(realpath tessera)"
(cd "$TESSERA" && OPENFOAM_VERSION=14 ./build.sh)
source /opt/openfoam14/etc/bashrc
```

For a custom installation, use Tessera's `OPENFOAM_BASHRC` build variable,
source that same file, and give the meshing command `--build PATH` if the
build prefix differs from `$TESSERA/build-of14`.

## Mesh and run

In this package directory, choose a fresh work directory on a disk with
room for the volume mesh, its decomposition, and the retained flow fields
for each angle. The two commands below perform the complete primary run.

```bash
WORK="$HOME/runs/naca0012-finite-wing"
python3 reproduce.py mesh "$WORK" --tessera "$TESSERA"
python3 reproduce.py solve "$WORK"
```

The first command decompresses the input surface, verifies its SHA-256,
and invokes Tessera's managed mesher with 16 OpenMP workers. The standard
and extended `checkMesh` logs and the retained mesh are in `$WORK/mesh`.
The case uses snapped Cartesian cells (`cutCell.enabled false`), Constraint
Planner, 14 requested layers, a 0.1 mm maximum first-layer thickness and a
10 mm target stack. All region sizes, patch assignments and refinement
boxes are in [meshDict](mesh/system/meshDict).

The second command makes one Scotch decomposition, then runs separate
angles sequentially on 16 MPI ranks. Each angle starts with its own
uniform velocity. The flow direction is `(cos α, sin α, 0)` and lift acts
along `(−sin α, cos α, 0)`. All three wing patches contribute to forces.
The solver uses 88.65 m/s, density 1.225 kg/m³, kinematic viscosity
1.4775510204081632 × 10⁻⁵ m²/s, and a projected reference area of 1.2 m².
The retained polyMesh is shared across 0°, 4°, 8°, 10°, 12°, 16°, 20° and 24°.

To run a subset in the same work directory, supply only angles that have
no existing output directories. For example, `python3 reproduce.py solve
"$WORK" --angles 8 16 20`. To continue the 20° case from its retained
iteration-1000 checkpoint, run the following command. This writes a
separate case and preserves the original force history.

```bash
python3 reproduce.py continue20 "$WORK"
```

For a short installation test, use `--angles 0 --iterations 3` with
`solve`. A new work directory keeps smoke-test inputs separate from
the full sweep. Both `mesh` and `solve` support `--cores` (default 16).
MPI rank count, OpenFOAM version, hardware and parallel mesh decisions
can affect the result.

## Compare a run

Read the native `log.foamRun` and `postProcessing/forces/*/forces.dat` in
each angle directory. `coefficients.json` reports mean lift, drag, and
pressure and viscous drag over the last 50 iterations. Its `force_stable`
flag compares the last two 50-iteration windows and the range in the final
window, using the published absolute and relative tolerances. Native SIMPLE
convergence is reported separately. The 20° and 24° force histories are
sensitive to continued iteration. See the [measured sweep](../README.md).

[Recorded mesh hashes](measured-polyMesh.sha256) identify the archived
3,568,606-cell mesh used for the published CFD. Compare hashes from the
generated `constant/polyMesh` directory using `sha256sum -c` and the absolute
path to that file. Check cell count, regular mesh quality, patch geometry
and layer coverage alongside hashes when a parallel rebuild differs.

### Clean rebuild results

A 16-worker rebuild took 2 min 59 s and passed regular `checkMesh`. Both
the archived mesh and the rebuild had 3,568,606 cells, 91 faces over 70°
non-orthogonality, maximum non-orthogonality 87.052° and maximum skewness
3.7951. Both reported five failing categories with the extended checks.

All polygons on the farfield, upper, lower and tip patches were identical
in coordinates and edge order up to cyclic starting point and orientation.
The airfoil formed one closed wall shell. The largest wall-triangle centroid
distances to the corresponding input surfaces were 0.245 mm on the upper
wall, 0.346 mm on the lower wall and 0.123 mm on the tips, equal in both meshes.
Each mesh had 3,877,737 distinct point coordinates, of which 3,873,318 were
identical across the two. The rebuild had two extra interior faces. These
differences explain why the five raw mesh-file hashes changed.

The generated initial fields, physical properties, numerical dictionaries
and GUI settings matched the eight original angle directories byte for byte.
The coefficients reader reproduced all eight archived lift/drag means,
drag splits and convergence flags exactly from the original histories.
A 16-rank test on the rebuilt mesh advanced 8° through three iterations;
the largest differences from the original first three iterations were
0.00014 in lift and 0.000049 in drag. The long angle sweep is the recorded
experiment; the clean rebuild check covered solver startup.
