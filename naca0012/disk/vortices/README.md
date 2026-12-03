# Q surface on the 16° NACA 0012 symmetry disk

![Translucent Q isosurface over the airfoil and wake on the medium disk grid at 16 degrees; colours indicate local pressure and labels identify both symmetry planes.](disk_q.png)

This is the velocity field of the 2,308,131-cell disk mesh at steady SIMPLE
iteration 2000. A broad region of rotation appears over the airfoil, with
separate patches of the same Q level farther downstream. In the matching
wall-shear field 63.46% of the upper-surface area and 94.04% of the centre
band had reversed chordwise shear. The final 75-iteration means were
C<sub>L</sub> = 0.78590 and C<sub>D</sub> = 0.16473. Forces and residuals
were still changing. [Original iteration-2000 record](../records/medium-a16-cap2000.json).

The chord is 1 m, the spanwise ends are symmetry planes at z/c = ±0.5,
and the freestream is 88.6531 m/s at Re = 6 million. The computed Q surface
varies along this finite mesh depth. Projected into the chord–normal plane,
the median distance between the midspan Q curves and the curves at z/c = +0.25
was 0.087 chord. The corresponding 95th percentile was 0.265 chord. On the
negative side, these distances were 0.033 and 0.243 chord. These are properties
of one unconverged steady field. The symmetry boundaries allow spanwise
variation in the interior. A physical vortex-shedding frequency requires a
time-resolved solution.

## Surface and sampling

OpenFOAM Foundation 14 computed the second invariant Q of the native velocity
gradient. The isosurface level is **Qc²/U∞² = 2**, or **15,718.73 s⁻²**.
A 10 mm distance clip excludes the wall-adjacent sheet. The grey polygon
surface follows the mesh wall, and the colours show the pressure coefficient
Cp = 2p/U∞² for kinematic pressure relative to the freestream. The same
threshold, clip and colour scale were used for the
[24° finite-wing figure](../../finite_wing/vortices/README.md).

The [spanwise comparison](spanwise.json) intersects the displayed Q surface
with three planes at z/c = −0.25, 0 and +0.25. Each resulting curve is
sampled at no more than 1 mm spacing. The reported distances combine
nearest-curve sampled distances in both directions, weighted by segment
length; they describe the positions of the Q contours in the two planes.

## Reproduce this snapshot

From this directory, use the shared renderer with the local case metadata
and the two compressed VTK rendering inputs. Rendering requires Python 3,
NumPy, Matplotlib, VTK and an OpenGL display supporting depth peeling. The
optional spanwise check also uses SciPy.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VTK_SMP_MAX_THREADS=1 LP_NUM_THREADS=1
viewer=../../finite_wing/vortices
python3 "$viewer/render.py" render-data --disk-case case.json --output disk_q.png
python3 spanwise.py render-data/q2_offwall.vtk.xz spanwise.json
```

To sample the original reconstructed velocity and pressure, source the
Foundation 14 environment and use the iteration-2000 checkpoint of the
medium 16° case. The disk option selects its two airfoil wall patches and
exact freestream speed.

```bash
"$viewer/extract" "$CASE" 2000 raw disk
python3 "$viewer/pack.py" raw render-data
```

[Figure metadata](disk_q.json) records the surface bounds, pressure range
and render input checksums. [Source fingerprints](sources.sha256) identify
the reconstructed fields and native Q and wall surfaces used for this image.
