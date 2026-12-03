# Written disk meshes

![Written symmetry-plane grids at the leading edge and in the wake](disk-grids.png)

The upper row shows the leading edge and the lower row shows the trailing
edge and near wake. The linework is every written polygon edge intersecting
the view on the lower symmetry plane, `z/c = −0.5`. Aspect ratio and axes
are fixed across each row. The orange dashed line follows the supplied FMS
section at that same plane. Fluid faces are white and the section interior
is tan. The geometric chord is 1 m.

## What changed between grids

| Measured size (mm) | Coarse | Medium | Fine |
|---|---:|---:|---:|
| Nose probe, symmetry plane | 2.780 | 1.824 | 0.964 |
| Near-wake probe, symmetry plane | 15.739 | 7.812 | 3.906 |
| Outer probe, symmetry plane | 249.603 | 249.603 | 249.603 |
| Upper-wall nose face | 3.205 | 1.642 | 0.840 |
| Lower-wall nose face | 3.226 | 1.646 | 0.841 |

The input boxes target the same physical regions on the three grids.
The written 25 m outer-radius disk has the same farfield dimensions at
every level (vertex radii 24.9957 to 25.0000 m). Compared with the finite
wing in the sphere, the **medium disk** closely matches the measured
upper/lower nose-wall spacing (sphere 1.642/1.645 mm). The finite wing has
two exposed tips and the disk has symmetry end planes, so the flow
problems have different spanwise boundary conditions.

The study varies local Cartesian spacing around the nose, the wall and
the wake. Its three-dimensional refinement boxes span the slab and can
also change spanwise spacing. The farfield size and physical box extents
stay fixed. All levels request 14 wall-normal layers, a 0.1 mm first-cell
cap and a 10 mm total; the planner fits the stack locally. The medium and
fine runs also selected a second quality pass with additional local
refinements. A single global refinement factor inferred from cell counts
would therefore misrepresent this family.

The orange overlay exposes a geometry change at the plotted end plane.
The written leading edge extends upstream of the input by **3.906, 1.953
and 0.977 mm**, respectively. The trailing-edge x position differs from
the input by **−8.157, +0.766 and +0.061 mm**. Within the 10 mm wide central
span strip the extreme wall vertices reach x/c = 0 and 1 on all three grids
to roundoff. The images document an end-plane seam effect. Differences
between force predictions can include a contribution from the changing
surface shape as well as the changing flow resolution. This comparison
supports a local grid-sensitivity study; an order-of-accuracy or
grid-independence claim needs additional evidence.

## How spacing is measured

The face size in the figure is the median of **√(projected face area)**.
The [measurements](spacing.json) also give the separate median x and y
extents and number of faces in each probe. Selection uses face vertex-average
coordinates in these fixed boxes.

| Symmetry-plane probe | x/c | y/c |
|---|---|---|
| Upstream of the nose | −0.0075 to −0.001 | −0.010 to 0.010 |
| Near wake | 1.08 to 1.15 | 0.020 to 0.065 |
| Outer grid | −4 to −2 | −1 to 1 |

The wall-face comparison uses the median square root of **3-D wall-face
area** for face centres with x/c ≤ 0.035, separately on each wall. It measures
surface spacing and includes the spanwise dimension. It has a different
meaning from wall-normal first-cell height and from the plane-probe area.
The stored farfield radius is measured at every vertex of the outer patch,
relative to its centre (x/c, y/c) = (1, 0).

## Regenerate the evidence

Use the written OpenFOAM 14 binary meshes with their `log.checkMesh`,
`constant/polyMesh` and `constant/disk.fms`. The script uses Python 3,
NumPy and Matplotlib. Point coordinates are memory-mapped and the reader
accesses face labels from the boundary portion of the native face list.
It checks the declared face count, binary record sizes and symmetry-plane
coordinate. Regular `checkMesh` must have passed for each plotted disk.

```bash
python3 plot.py --coarse /path/to/grid-coarse --medium /path/to/grid-medium \
    --fine /path/to/grid-fine --sphere /path/to/finite-wing/mesh --output .
```

Omit `--sphere` to produce the disk figure without the optional finite-wing
wall-spacing comparison. The figure and `spacing.json` are generated
directly from the supplied meshes.
