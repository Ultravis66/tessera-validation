# NACA 0012 section in the supplied 25 m disk

This stationary section has a 1 m chord and spans two symmetry planes at z = −0.5 m and +0.5 m. The supplied NACA surface uses the upper and lower patches, ties into both planes and sits inside a cylinder of radius 25 m centered at (1, 0). The gzip file contains its original FMS bytes. The generator checks the uncompressed SHA-256. The separate 50 m disk used in earlier experiments has a different outer boundary.

## Mesh qualification

| Grid | Cells | Upper nose spacing, mm | Upper midchord, mm | Upper aft, mm | Median first layer, mm | Median stack, mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coarse | 485,477 | 3.21 | 15.60 | 14.81 | 0.0998 | 10.01 |
| Medium | 2,308,131 | 1.64 | 7.77 | 7.40 | 0.0997 | 9.82 |
| Fine | 14,114,199 | 0.84 | 3.84 | 3.70 | 0.1000 | 10.00 |

Spacing is the median square root of upper-wall face area within fixed chord regions. The layer medians are measured wall-normal distances. At fine-grid midspan near x/c = 0.005, the first layer measures 0.100 mm on both walls, but the 14-layer stack reaches just 2.89 mm on the upper wall and 1.44 mm on the lower against a 10 mm target. Native generation used 15 s, 137 s and 611 s respectively. All three passed regular OpenFOAM 14 `checkMesh`. All three flagged five categories in `-allGeometry -allTopology`: low face-tet quality, low cell determinant, concave cells, small face interpolation weights and low face volume ratio. The fine mesh had maximum non-orthogonality 77.33° and skewness 3.325.

The two planes have disjoint vertex sets, with maximum out-of-plane errors below 4 × 10⁻¹³ m. The cylinder radius lies between 24.9957 and 25.0000 m on all grids. Local airfoil-rim discrepancies are larger than the plane error. The maximum symmetry-rim Hausdorff distances across the pair are 8.24, 2.86 and 2.19 mm. The mesh image, source-overlay, and measured spacing show where this matters. [Grid detail](../comparison/grid/README.md) and [machine-readable checks](mesh-results.json).

## Matched-incidence CFD

The table contains 5 completed native runs. Coefficients are means over the final 75 iterations. The drag difference uses the tripped section measurement at the same incidence. A dash in the x/c column means the trailing-edge reversal criterion was unresolved.

| Incidence | Grid | Steps | CL | CD | Pressure CD | Viscous CD | CD vs tunnel | Midspan reversal x/c | Force window |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 8° | Coarse | 660 | 0.86311 | 0.018319 | 0.012321 | 0.005998 | +83.4% | — | Stable |
| 12° | Coarse | 1,309 | 1.25473 | 0.030950 | 0.025452 | 0.005498 | +138.6% | 0.98 | Stable |
| 12° | Medium | 1,527 | 1.26282 | 0.023747 | 0.018200 | 0.005547 | +83.1% | — | Stable |
| 16° | Coarse | 1,077 | 0.88949 | 0.144635 | 0.140455 | 0.004180 | +593.7% | — | Stable |
| 16° | Medium | 2,000 | 0.78590 | 0.164725 | 0.161374 | 0.003351 | +690.0% | 0.06 | Unsettled |

The [coefficient table](results.csv) includes the force-window shifts and ranges, initial equation residuals, measured y⁺, and native solver stop verdict. The [run records](records/) include complete force histories and endpoint shear, wake and pressure-drag measurements. The [wind-tunnel reference](../comparison/README.md) gives the sources and comparison conditions.

### Where the 12° pressure drag changes

Each entry integrates the signed pressure force along the freestream over both airfoil walls at the reconstructed endpoint. The forward region produces thrust and largely cancels the downstream pressure drag. The summed pressure force agrees with the native endpoint monitor.

| Grid | x/c < 0.05 | 0.05–0.40 | 0.40–0.80 | x/c ≥ 0.80 | Total pressure CD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coarse | -0.147409 | +0.111763 | +0.057537 | +0.003556 | +0.025447 |
| Medium | -0.154709 | +0.110820 | +0.059940 | +0.002139 | +0.018189 |

### Spanwise separation at 16°

The supplied section and its two end conditions permit a spanwise-uniform solution. The table compares the area in chordwise reverse shear on each span half and on the central ±0.15 m band. A strongly one-sided state requires the full span to interpret its integrated loads.

| Grid | Negative half | Positive half | Midspan band |
| --- | ---: | ---: | ---: |
| Coarse | 82.81% | 0.41% | 32.75% |
| Medium | 77.82% | 49.10% | 94.04% |

The [Q-criterion and pressure views](vortices/README.md) show the reconstructed medium 16° endpoint. The force and shear records identify its steady-iteration status.

### How much of the separated flow is locally refined

The wall column gives the area fraction of measured reversed upper-wall shear inside the upper-wall refinement box in the central ±0.15 m span band. The wake columns give the fraction of sampled points with a streamwise velocity deficit of at least 10% that lie inside the indicated box. They use a single span station, z/c = 0.0123. The inner wake box ends at x/c = 2.13. The outer wake box extends to y/c = 0.76. A clipped profile still exceeded the threshold at the end of the sampled line, so the measured extent is a lower bound.

| Incidence | Grid | Reversed wall area in upper box | Inner wake at 1.10c | Inner wake at 1.50c | Outer wake at 2.50c | Measured deficit y/c at 2.50c |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 12° | Coarse | 100% | 100% | 100% | 100% | 0.190 to 0.250 |
| 12° | Medium | 100% | 100% | 100% | 100% | 0.205 to 0.233 |
| 16° | Coarse | 100% | 45% | 0% | 89% | 0.282 to 0.820 |
| 16° | Medium | 100% | 28% | 8% | 78% | 0.440 to 0.850 (profile clipped) |

## Reproduce

Use OpenFOAM Foundation 14, a matching [Tessera](https://github.com/Ultravis66/tessera) checkout with its OF14 build, Python 3.10 or newer, NumPy, VTK and Shapely. The mesh runner also uses the Python dependencies described by Tessera. Use a scratch path on a Linux filesystem. Each command makes a new directory and an existing case is protected from overwrite. Run one case at a time.

```bash
source /opt/openfoam14/etc/bashrc
TESSERA=/path/to/tessera
WORK=/path/to/scratch/disk-study
mkdir -p "$WORK"
for level in coarse medium fine; do
    python3 -B reproduce.py mesh "$level" "$WORK/grid-$level" --tessera "$TESSERA" --cores 16
    for angle in 8 12 16; do
        printf -v point '%s-a%02d' "$level" "$angle"
        python3 -B reproduce.py flow "$WORK/grid-$level" "$WORK/$point" "$angle" --tessera "$TESSERA" --cores 16
    done
done
python3 -B tabulate.py "$WORK" "$WORK/results.csv"
```

The `mesh` action writes a complete expanded mesh dictionary, runs the native mesher and both regular and extended `checkMesh`, and checks the two distinct symmetry footprints and the cylindrical farfield against the supplied FMS. A regular mesh failure, incomplete disk, missing farfield or nonplanar side blocks the flow step. The aperture check projects the complete exterior and airfoil rim on each plane and also checks its summed polygon area. Each grid's log.layerReport records actual layers and depths. The published measures concern the geometry and sampling used here.

The `flow` action uses an incompressible steady k–ω SST model and no-slip, wall-function upper and lower surfaces. The velocity and force axes rotate by the angle supplied on the command line. Density is 1.225 kg/m³ and viscosity is 1.81×10⁻⁵ Pa s, giving 88.6530612 m/s at Re = 6 million. Incoming freestream turbulence intensity is 0.1% with eddy-to-molecular viscosity ratio 5. The uniform interior starts at intensity 5% and viscosity ratio 10, matching the earlier disk startup. Both interior fields are solved thereafter. The pressure gradient is Gauss linear. The pressure equation uses two non-orthogonal correctors and the normal-gradient and Laplacian corrections are limited to 0.33. Relaxation is 0.3 for pressure and 0.7 for velocity and turbulence. The reference area is 1 m². The pressure and shear forces over both walls are retained separately. The solver reconstructs the last time, including U, p, k, omega, yPlus and wallShearStress. The separation measurement uses the reconstructed upper-wall field.

The three levels retain the 0.25 m farfield size and the same physical clipping planes. Near-wall settings request 14 layers, a 0.1 mm first-layer cap, 10 mm total thickness and nominal ratio 1.2. The near-nose, upper and immediate wake boxes use the extents in mesh-system/meshDict.in. The archived settings and source geometry are sufficient to regenerate the cases. See [numerical comparison criteria](criteria.md) for force stability, mesh sensitivity and the definition of trailing-edge reversal.

The measured workstation run used Tessera revision `0eee44914e1239471f799d1dce754a86ad581662` and OpenFOAM Foundation build `14-a4867fc914c1`. One MPI rank was bound to each of 16 physical cores. The disk's faceted farfield and fitted wall/symmetry seams are part of the geometry approximation. The force comparisons hold farfield extent and nominal near-wall spacing fixed while refining selected regions. They address this same geometry, flow model and local refinement family.

To continue a bounded run from its retained endpoint with the same equations, use `python3 -B continue_flow.py "$WORK/medium-a16" --end 3000 --tessera "$TESSERA"` before re-exporting the records. The checkpoint directory keeps the previous fields, monitoring log and result.

For an individual completed run, `python3 -B export_records.py "$WORK/coarse-a12" "$WORK/records"` writes the complete coefficient history, upper-wall shear bins, downstream velocity samples and endpoint metadata. `python3 -B mesh_results.py "$WORK" "$WORK/mesh-results.json"` collects grid-level qualification and measured layer statistics.

The [startup investigation](solver-startup.md) records which setups diverged and how the production initial state was selected.
