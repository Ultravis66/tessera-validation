# NACA 0012 disk grid at midspan

![Exact midspan section of the fine grid, showing the whole airfoil and details of the leading edge, upper surface and trailing edge.](fine-midspan.png)

The four panels show the **same cut through the middle of the fine disk**, at
z = 0 m, halfway between the two symmetry planes. Blue lines are the
intersections of the written grid with the plane. The orange line is the
boundary of the airfoil hole in that cut. All panels use equal horizontal
and vertical scales. The geometric chord is 1 m.

The wall reaches x/c = 0 and 1 to roundoff on all three midspan cuts. There
is no forward-projecting nose spike on this plane. The leading-edge layers
do thin appreciably, especially on the lower wall.

## Wall-normal spacing on the fine grid

The request was 14 layers, a 0.100 mm first-cell cap and a 10 mm total stack.
These probes follow a ray normal to the wall, starting at the midpoint of
the nearest cut wall edge on each side. Each depth covers 14 consecutive
native cut polygons. The algorithm verifies that the ray enters and
leaves each polygon across disjoint edges and that each crossed interface
lies within 30° of the local wall tangent. A ray crossing a column side
can end early. Those probes have no verified 14-row depth.

| Approximate x/c | Upper first interval (mm) | Lower first interval (mm) | Upper 14-row depth (mm) | Lower 14-row depth (mm) |
|---:|---:|---:|---:|---:|
| 0.005 | 0.100 | 0.100 | 2.890 | 1.444 |
| 0.015 | 0.100 | 0.098 | 6.882 | 3.037 |
| 0.500 | 0.100 | 0.100 | Unresolved after 11 rows | 10.000 |
| 0.970 | 0.100 | 0.099 | 10.000 | 7.470 |

These are individual wall-face measurements at midspan. The cut lies along
some grid vertices and can produce small sliver polygons. The records include
the actual starting coordinates, first geometric intercept and every verified
row depth. This distinguishes a ray which left its column from a measured
short stack. [Fine-grid measurements](fine-midspan.json)

| Grid | Native polygons on the entire z = 0 disk | View | Measurements |
|---|---:|---|---|
| Coarse | 52,707 | [Midspan cut](coarse-midspan.png) | [JSON](coarse-midspan.json) |
| Medium | 67,759 | [Midspan cut](medium-midspan.png) | [JSON](medium-midspan.json) |
| Fine | 122,551 | [Midspan cut](fine-midspan.png) | [JSON](fine-midspan.json) |

The earlier grid-refinement comparison is on the negative symmetry end
plane at z = −0.5 m. It records a separate end-wall junction defect.
[End-plane grids and refinement measurements](end-plane.md)

## Reproduce the cut and figure

Use the original generated 25 m disk case, Foundation OpenFOAM 14, Python 3,
NumPy and Matplotlib. The extraction creates a new scratch directory, reads
the original mesh, and invokes the native OpenFOAM cutPlane sampler. The
uniform dummy pressure field lets the sampler write geometry without a CFD
solution. The fine extraction took 15 s and peaked at 4.6 GiB here on one
CPU. The plotting script reads only the resulting surface points and polygon
labels.

```bash
source /opt/openfoam14/etc/bashrc
./cut_midspan.sh /path/to/grid-fine /new/scratch/midspan-fine
python3 center_sections.py /new/scratch/midspan-fine/postProcessing/section/0/section \
    --level fine --output /path/to/figures
```
