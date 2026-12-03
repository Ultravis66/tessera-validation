# Midspan fields on the finite NACA 0012 wing

The VTK files contain the native cell-centred velocity and pressure on a
plane through the centre of the wing (z = 0). Each field comes from one
reconstructed steady SIMPLE iteration on the same Tessera mesh, with the
farfield velocity rotated to impose incidence. The span is 1.2 m, the
chord is 1 m, and the freestream speed is 88.65 m/s. The solver was
OpenFOAM Foundation 14, build `14-a4867fc914c1`, using incompressible SST.

| Field | Solver iteration | Final 50 iterations, mean lift coefficient | Upper midspan area with reversed wall shear |
| --- | ---: | ---: | ---: |
| [16° native slice](a16_i734.vtk) | 734, converged | 0.6252 | 0.00% |
| [20° native slice](a20_i1000.vtk) | 1000, unsettled | 0.6308 | 88.24% |

The wall measurement uses the area of the upper surface in the central
quarter of the span (|z| ≤ 0.15 m), from x/c = 0.05 to the trailing edge.
A negative chordwise component of wall shear, oriented positive downstream,
identifies reversal. A second 20° sample at iteration 900 gave 90.15%.
The orange contour in the figure measures a different quantity: the zero
crossing of fluid velocity projected onto the freestream direction.

## Reproduce the figure

Run this from the folder containing the two slices with Python 3, NumPy,
SciPy, Matplotlib and VTK. The renderer checks that the near-wing view
contains exactly one blank region, the wing interior. It colours each native
cut polygon directly. White streamlines use the two in-plane components.
Speed uses all three components. Pressure is the kinematic gauge pressure
with zero freestream reference, giving Cp = 2p/U∞². Both panels use the
same bounds and colour limits.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VTK_SMP_MAX_THREADS=1 \
python3 plot_midspan.py \
    --case a16_i734.vtk 16 734 --case a20_i1000.vtk 20 1000 \
    --label 'Attached at midspan' --label 'Separated at midspan' \
    --output midspan_16_20.png
```

The [figure metadata](midspan_16_20.json) records iteration numbers, SHA-256
checksums of the two slices, field ranges and colour limits.

To extract the same section from a reconstructed OpenFOAM case, source its
Foundation 14 environment and run `./sample-midspan CASE ITERATION OUTPUT_DIR`.
The sampler uses `foamPostProcess` with the stored fields U and p.
