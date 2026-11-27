# NACA 0012 airfoil, Re 6 million, k-omega SST

A NACA 0012 section at a Reynolds number of 6 million, fully turbulent, steady, k-omega SST, with the boundary
layer resolved down to the wall. The mesh is Tessera's 2D mesher; the flow is OpenFOAM 14
(`incompressibleFluid`), set up by Tessera's solver setup with its defaults.

**Result at 10 degrees: lift +4.3 %, drag +1.0 % against the wind-tunnel measurements. Within the tolerances
(lift 5 %, drag 10 %).** At 8 degrees the same set-up misses: lift +8.4 %, drag −14.2 % (see *Results*).

![Pressure around the section at 10 degrees](images/pressure.png)

## The case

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

## Reference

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

## Results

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

![Surface pressure at 10 degrees](images/surface_cp.png)

*Surface pressure at 10 degrees against CFL3D SST and two sets of measurements. Right: the difference to CFL3D.
The spikes are single wall faces; we think they come from steps in the 2D mesher's wall layers.*

![Skin friction at 10 degrees](images/surface_cf.png)

*Skin friction at 10 degrees. Upper side close to the reference; lower side about half of it.*

More detail: [nose](images/surface_cp_nose.png), [trailing edge](images/surface_cp_te.png).

## The mesh

![Mesh around the section](images/mesh_overview.png)

![Leading edge](images/mesh_leading_edge.png)

![Trailing edge](images/mesh_trailing_edge.png)

## The flow

![Velocity magnitude](images/velocity.png)

## Download and view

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
