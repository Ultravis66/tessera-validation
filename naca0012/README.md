# NACA 0012 airfoil, Re 6 million, k-omega SST

A NACA 0012 section at a Reynolds number of 6 million, fully turbulent, steady, k-omega SST, against the
wind-tunnel measurements of Ladson (NASA TM 4074). Two set-ups:

- **3D mesher** (Tessera's main path), a thin slab with symmetry faces, wall functions: an angle sweep from 0 to
  12 degrees with two layer methods, and every layer method compared at 8 degrees.
- **2D mesher** with the boundary layer resolved down to the wall, at 8 and 10 degrees.

Tolerances, fixed before the runs: lift 5 %, drag 10 % (at 0 degrees the lift is compared absolutely, within 0.03).

| Set-up | 0° | 4° | 8° | 10° | 12° |
|---|---|---|---|---|---|
| 3D, cut cells, legacy-enhanced layers | **pass** | lift +7.8 %, drag +5.1 % | **pass**: lift +1.4 %, drag +0.8 % | lift +3.6 %, drag +12.4 % | lift −0.9 %, drag +36 % |
| 3D, offset layers | **pass**: lift 0.000, drag −0.3 % | lift +8.2 %, drag +7.0 % | lift +6.0 %, drag +10.9 % | lift +7.0 %, drag +12.7 % | lift +11.8 %, drag +15.3 % |
| 2D, wall-resolved | | | lift +8.4 %, drag −14.2 % | **pass**: lift +4.3 %, drag +1.0 % | |

## Campaign conclusion

This campaign is complete. For the symmetry slab with cut cells and Legacy
Enhanced layers, drag was within the ±10% experimental target at 0°, 4° and
8°. Lift and drag both met their targets at 0° and 8°. At 10° and 12°, drag
was 12.4% and 36% high, respectively. The 8° section case provides a
regression reference with measured lift and drag.

For the separate finite wing of aspect ratio 1.2, the 0–4° lift slope fell
between measurements on two similar wings. Its 0° drag coefficient of
0.00967 was about 20% above the section measurement of 0.00808. Assigning
a drag accuracy to the finite wing requires measurements on a comparable
wing at the same Reynolds number. The saved fields show attached flow at
midspan at 16° and widespread separation at 24°. Unsettled high-angle
forces leave the precise stall angle open.
[Finite-wing results and contours](finite_wing/README.md).

## 3D mesher: the angle sweep

The 3D cases are a slab 0.4 chords thick with symmetry faces, the domain 8 chords upstream and to each side and
12 downstream (small: expect a few per cent on lift from that alone), sharp trailing edge, surface cells 1/64 of
the chord (1/128 round the nose), wall functions with the first cell about 0.1 to 0.4 mm from the wall.
About 370 000 to 440 000 cells; each angle takes 5 to 20 minutes on 16 cores.

| Angle | Lift measured | Drag measured | Cut cells, legacy enhanced: lift / drag | Offset layers: lift / drag |
|---|---|---|---|---|
| 0° | 0.000 | 0.00808 | 0.007 / 0.00777 (−3.8 %) **pass** | 0.0001 / 0.00806 (−0.3 %) **pass** |
| 4° | 0.4283 | 0.00838 | 0.4618 (+7.8 %) / 0.00881 (+5.1 %) | 0.4634 (+8.2 %) / 0.00897 (+7.0 %) |
| 8° | 0.8589 | 0.00999 | 0.8710 (+1.4 %) / 0.01007 (+0.8 %) **pass** | 0.9106 (+6.0 %) / 0.01108 (+10.9 %) |
| 10° | 1.0628 | 0.01169 | 1.1011 (+3.6 %) / 0.01314 (+12.4 %) | 1.137 (+7.0 %) / 0.01317 (+12.7 %) |
| 12° | 1.2546 | 0.01297 | 1.2433 (−0.9 %) / 0.01768 (+36 %) | 1.403 (+11.8 %) / 0.01496 (+15.3 %) |

At 12 degrees the cut-cell run's drag rises sharply while its lift stays close; the measured drag starts to rise
there as well (the flow approaches stall near 16 degrees), and steady wall-function runs are not expected to be
exact in that range.

### The two meshes at 8 degrees

**Cut cells with legacy-enhanced layers** (the default layer method). The sharp trailing edge is exact; the layer
stack is a part of the wall cell (here 2.7 mm, first cell about 0.12 mm) and thins towards the trailing edge.

![Cut cells: mesh around the section](images/3d_cut/mesh_overview.png)
![Cut cells: trailing edge](images/3d_cut/mesh_trailing_edge.png)

**Offset layers.** The layers are grown from an offset copy of the surface: exactly the asked stack (8 layers,
first cell 0.4 mm, ratio 1.3, 9.5 mm in all) right up to the sharp trailing edge, with a fan of cells round it.

![Offset layers: mesh around the section](images/3d/mesh_overview.png)
![Offset layers: leading edge](images/3d/mesh_leading_edge.png)
![Offset layers: trailing edge](images/3d/mesh_trailing_edge.png)

The offset layers give the cleaner mesh (best quality numbers: largest non-orthogonality 73 degrees against 80), but
on this case not the better forces. Why the thinner, tapering layers of the cut-cell mesh get closer to the
measured lift is not settled yet; the first-cell height differs by a factor of three between the two, which moves
the wall functions' working point.

### Every layer method at 8 degrees

The same section, sizes and layer request (8 layers, first cell 0.4 mm, ratio 1.3), each layer method with and
without cut cells. Compare the mid-span cuts at the [leading edge](images/layer_methods/leading_edge.png)
and [upper surface at mid-chord](images/layer_methods/mid_chord_upper.png).

| Layer method | Snapped mesh | Cut cells |
|---|---|---|
| Legacy (original cfMesh) | fails the mesh check (inverted cells at the trailing edge) | not offered with cut cells |
| Legacy enhanced (default) | fails the mesh check | passes: lift +1.4 %, drag +0.8 % (cut against the triangles); lift −4.3 %, drag +24 % (plain cut) |
| Constraint planner | fails the mesh check | passes; the same mesh as legacy enhanced on this case |
| Offset layers | passes: lift +6.0 %, drag +10.9 % | the same mesh: offset layers already use the cut-cell machinery |

On a snapped mesh the three legacy-family methods round off the sharp trailing edge, and the layers fold where
upper and lower side meet: the mesh check fails, and the flow is not run. "Cut against the triangles" (settings
`cutThinParts` and `recoverSharpEdges`) keeps the trailing edge exact; the plain cut does not, and its drag is
24 % high.

### Constraint Planner on a finite NACA 0012 wing

These screenshots show the cut-cell mesh of a finite wing in a spherical domain.
The force comparisons above use a separate airfoil section with symmetry planes.

![Trailing-edge mesh on the finite wing](images/layer_methods/NACA_0012_naca0012_1.png)

![Constraint Planner layers around the leading edge](images/layer_methods/NACA_0012_naca0012_2.png)

![Wing tip and surrounding cut-cell mesh](images/layer_methods/NACA_0012_naca0012_3.png)

### Finite-wing flow at 16° and 24°

![Midspan speed, streamlines and pressure at 16 and 24 degrees. The 24-degree field has a large upper-surface recirculation region extending into the wake.](finite_wing/contours/midspan_16_24.png)

At Re = 6 million and aspect ratio 1.2, the converged 16° solution stayed
attached along the upper surface at midspan. At 24°, **96.57%** and **95.95%**
of the upper midspan area had reversed chordwise wall shear at steady iterations
900 and 1000. Across the full upper span the corresponding areas were 82.75%
and 86.05%. These measurements cover x/c = 0.05 to the trailing edge. Midspan
denotes the central quarter of the span. The 24° forces still fluctuated.
Mean lift coefficients over the last 50 iterations were 0.6252 at 16° and
0.5973 at 24°. The snapshots show extensive separation at 24°; a precise
stall angle or time-averaged post-stall lift remains unresolved.

[Native fields and contour reproduction](finite_wing/contours/README.md).

### Finite-wing flow at 16° and 20°

![Midspan speed, streamlines and pressure coefficient at 16 and 20 degrees. At 20 degrees a broad recirculation region covers the upper surface.](finite_wing/contours/midspan_16_20.png)

At Re = 6 million and aspect ratio 1.2, the upper surface at midspan stayed
attached in the converged 16° solution. At 20°, the solver predicted a broad
region of separated flow. Reversed chordwise wall shear covered **0%** and
**88.24%**, respectively, of the upper surface in the central quarter-span
from x/c = 0.05 to the trailing edge. Mean lift coefficients over the final
50 steady iterations were **0.6252** and **0.6308**. The 20° forces were
still changing at iteration 1000. Continuing that same 20° solve to iteration
1600 reduced the reversed midspan area to **11.52%** and raised the last-50
mean lift coefficient to **0.7614**. The force history remained unsettled.
The 20° image captures the strongly separated state at iteration 1000.

[Download both native slices and reproduce the figure](finite_wing/contours/README.md).

[Eight-angle force sweep and convergence checks](finite_wing/README.md).

## 2D mesher, wall-resolved

### The case

| | |
|---|---|
| Section | NACA 0012, chord 1 m, standard blunt trailing edge (0.25 % of the chord) |
| Flow | air, Re = 6 × 10⁶ on the chord, incompressible, fully turbulent |
| Angles | 10 degrees (judged) and 8 degrees |
| Turbulence | k-omega SST, inflow turbulence of NASA's TMR case (intensity 0.052 %, eddy-viscosity ratio 0.009) |
| Wall | resolved: 20 layers, first cell about 7 µm (y+ below 1) |
| Domain | 60 chords upstream, 80 downstream, 60 to each side |
| Mesh | 2D mesher (one cell deep), 57 559 cells at 10 degrees |
| Numerics | second order, least-squares gradients, pressure gradient cell-limited |

### Reference

- **Measurements:** Ladson, NASA TM 4074 (1988): NACA 0012 in the Langley low-turbulence pressure tunnel at
  Re 6 million, boundary layer tripped. The three trip sets (80, 120 and 180 grit) are interpolated at each
  angle and averaged; they differ by up to 3 % in drag and 0.7 % in lift.
- **Simulations, for the surface curves:** NASA Turbulence Modeling Resource, 2D NACA 0012 validation case
  (CFL3D with SST on an 897 × 257 grid; SA on a 7169 × 2049 grid). Surface pressures also against the
  measurements of Gregory and O'Reilly (1970).

| Angle | Lift (measured) | Drag (measured) |
|---|---|---|
| 8° | 0.8589 | 0.00999 |
| 10° | 1.0628 | 0.01169 |

Tolerances: lift 5 %, drag 10 %, fixed before the runs.

### Results

| Run | Angle | Cells | Lift | Drag | Status |
|---|---|---|---|---|---|
| `a10_twod_res_far_tu` | 10° | 57 559 | 1.1089 (+4.3 %) | 0.01181 (+1.0 %) | **PASS** |
| `a08_twod_res_far_tu` | 8° | 57 273 | 0.9310 (+8.4 %) | 0.00858 (−14.2 %) | MISS |

The 10-degree run reached the residual target after 1 669 iterations. The 8-degree run did not reach it in 5 000;
its forces stopped changing after about 1 500 iterations, wavering by about 1 %.

**Read these results with care:**

- At 10 degrees the total drag matches, but partly because errors cancel. Friction drag on the lower side is
  about half the reference (see the skin-friction plot), and pressure drag is higher.
- At 8 degrees the same set-up gives too much lift and too little drag. The two angles together say the 2D
  wall-resolved mesh is not yet converged for this flow.
- In an earlier refinement study with the 2D mesher (made with a previous pressure-gradient setting), lift
  moved 1.14, 1.07, 1.03 over three surface refinements. We attribute that to how the 2D mesher builds its wall
  layers. Improving them is planned.
- Runs with the 3D mesher and wall functions (offset layers, sharp trailing edge) are in the project's
  validation tables. In a test at 8 degrees with the current settings: lift +6.0 %, drag +10.6 %. The full set
  from 0 to 12 degrees is being run again with these settings.

![Surface pressure at 10 degrees](images/2d/surface_cp.png)

*Surface pressure at 10 degrees against CFL3D SST and two sets of measurements. Right: the difference to CFL3D.
The spikes are single wall faces; we think they come from steps in the 2D mesher's wall layers.*

![Skin friction at 10 degrees](images/2d/surface_cf.png)

*Skin friction at 10 degrees. Upper side close to the reference; lower side about half of it.*

More detail: [nose](images/2d/surface_cp_nose.png), [trailing edge](images/2d/surface_cp_te.png).

### The mesh

![Mesh around the section](images/2d/mesh_overview.png)

![Leading edge](images/2d/mesh_leading_edge.png)

![Trailing edge](images/2d/mesh_trailing_edge.png)

### The flow

![Velocity magnitude](images/2d/velocity.png)

## Download and view

The download holds the two 2D wall-resolved cases. The 3D cases (with their flow fields) follow; their mesh and
solver settings are in the project's case definition (`definition.py`, variants `a00`..`a12` and `a*_cut_tri`).

[`download/naca0012_cases.zip`](download/naca0012_cases.zip) (14 MB) holds both finished OpenFOAM cases:
the mesh (`constant/polyMesh`), the start fields (`0/`), the final solution (the highest-numbered folder), all
dictionaries, the logs and `result.json`. `VIEW.md` inside the zip explains each step.

**View in ParaView** (5.6 or newer, nothing else needed):

1. Unzip, then open `a10_twod_res_far_tu/a10_twod_res_far_tu.foam`.
2. Press Apply, then go to the last time (the "Last Frame" button).
3. Colour by `p` or `U`. Use the representation "Surface With Edges" to see the cells.

The pressure is stored divided by the density (m²/s²): multiply by 1.225 for pascals.

**Run it again with OpenFOAM 13 or 14** (from the unzipped case):

```
cd a10_twod_res_far_tu
rm -rf 1669 processor*            # keep 0/, constant/ and system/
foamRun                           # one core; about 20 minutes
```

**Build the mesh yourself with Tessera** (from this folder, with a checkout of the
[Tessera](https://github.com/Ultravis66/tessera) project and its build):

```
./rebuild.sh a10_twod_res_far_tu --project <tessera checkout> --build <tessera build folder>             # the mesh
./rebuild.sh a10_twod_res_far_tu --project <tessera checkout> --build <tessera build folder> --solve      # and the flow
```

`variants/<run>/` holds the mesher settings (`system/meshDict`), the solver setup (`system/solverSetup.json`) and
the OpenFOAM dictionaries; `geometry/` the surface the mesher was given; `definition.py` the full case definition
as Tessera's validation runner uses it.

## All runs of this case

![Every run against the reference](images/all_runs.png)

*Every run of this case in the project's validation set, including the 3D-mesher runs and the refinement study.
Grey band: the tolerance. Several 3D runs shown here used the earlier pressure-gradient setting and are being
run again.*
