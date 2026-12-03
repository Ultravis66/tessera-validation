# Vortical structures on the finite wing at 24°

![Oblique and plan views of a translucent Q isosurface over the NACA 0012 wing, coloured by local pressure coefficient.](q24.png)

The positive-Q surface rises above the upper surface and extends downstream
on both sides of this aspect-ratio-1.2 wing. The grey body is the actual
mesh boundary. Colour shows the pressure coefficient sampled on the
translucent surface, with dark blue at lower pressure. The arrows show the
inflow projected into each view.

This is a reconstruction from the velocity field at steady SIMPLE iteration
1000. The 24° forces were still changing. These shapes locate rotational
regions of that SST solution. Establishing a vortex shedding period or the
motion of these structures would require time-resolved flow. For independent
evidence of separation, compare the [midspan velocity and pressure fields](../contours/midspan_16_24.png)
and the [force history and wall-shear measurements](../README.md).

## What the surface measures

OpenFOAM Foundation 14 computed the second invariant of the velocity gradient
on the original full-volume mesh. For incompressible flow, positive Q marks
regions where local rotation exceeds strain. The plotted level is
**Qc²/U∞² = 2**, or **15,717.645 s⁻²**, using the 1 m chord and 88.65 m/s
freestream. Pressure is the zero-referenced kinematic gauge pressure and
Cp = 2p/U∞². Both views use the same pressure limits (−1.3 to 0) and the
same surface opacity (0.48).

The native surface includes densely resolved sheets along the walls. Half
its vertices are within 0.65 mm of the wing. To make the off-wall structures
visible, the main picture clips the contour at a shortest distance of
0.01 chord (10 mm) from the actual wing polygons. The
[full Q surface](q24_full.png) shows the same field, cameras and colour scale
with the entire wall-adjacent sheet included.

At non-dimensional levels 0.5, 2 and 8, the furthest downstream points of
the full Q surfaces were x/c = 1.669, 1.476 and 1.254, respectively. The
trailing edge is at x/c = 1. Level 2 gives a view of the near wake between
the weaker outer envelope and the stronger core. The faceted contours
retain the resolution of the solver mesh.

## Reproduce the image

The two compressed rendering inputs retain the original sampled coordinates
and pressure. The off-wall surface includes the intersections introduced
by the stated distance clip. Python 3, NumPy, Matplotlib and VTK with an
OpenGL display supporting depth peeling are required. A software display
supporting depth peeling also works. The native runs used OpenFOAM Foundation
14 (`14-a4867fc914c1`).

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VTK_SMP_MAX_THREADS=1 LP_NUM_THREADS=1
python3 render.py render-data --output q24.png
```

To regenerate from the reconstructed OpenFOAM case, first source its
Foundation 14 environment. The extraction uses a scratch case, the original
gradient scheme for U, the mesh wall patches `upper`, `lower`, and `tip`,
and interpolated pressure on each native Q isosurface.

```bash
./extract "$CASE" 1000 raw
python3 pack.py raw render-data
python3 render.py raw --output q24.png
python3 render.py raw --full --output q24_full.png
```

[Figure metadata](q24.json) records the input checksums, contour bounds,
pressure range and polygon counts. [Source fingerprints](sources.sha256)
identify the reconstructed velocity and pressure and the native surface files.
Two independent serial extractions produced identical native surfaces at all
three thresholds. Rendering the packed geometry reproduced the primary PNG
byte for byte on the reference machine.
