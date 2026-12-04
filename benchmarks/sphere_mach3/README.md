# Sphere, air, Mach 3 (bow shock, inviscid)

Stand-off: Billig (1967) correlation for spheres, delta/R = 0.143 exp(3.24/M^2) -> delta/D = 0.1026 at Mach 3 (experiments scatter about 5 %). Stagnation pressure: normal shock + isentropic compression (Rayleigh pitot formula), p0_2/p_inf = 12.06.

| Flow | Mesh |
| --- | --- |
| ![Sphere at Mach 3: Mach number on the mid-plane: the bow shock](images/flow.png) | ![Sphere at Mach 3: the mesh](images/mesh.png) |

*Configuration `d35_full_second`, final saved result. Left: Mach number on the mid-plane: the bow shock. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

![3D view: the sphere with its surface mesh and the Mach number on the mid-plane](images/view3d.png)

*3D view: the sphere with its surface mesh and the Mach number on the mid-plane.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [d25_full](results/d25_full.json) | 300,796 | standoff_over_D 0.10813, p_stag_over_p_inf 11.951 |
| [d25_full_accurate](results/d25_full_accurate.json) | 300,796 | standoff_over_D 0.10837, p_stag_over_p_inf 11.951 |
| [d25_full_bl_ausm](results/d25_full_bl_ausm.json) | 385,480 | standoff_over_D 0.10502, p_stag_over_p_inf 12.067 |
| [d25_full_cut](results/d25_full_cut.json) | 295,905 | standoff_over_D 0.096219, p_stag_over_p_inf 12.067 |
| [d25_full_second](results/d25_full_second.json) | 300,796 | standoff_over_D 0.10813, p_stag_over_p_inf 11.951 |
| [d35_full_second](results/d35_full_second.json) | 300,796 | standoff_over_D 0.10813, p_stag_over_p_inf 11.951 |
| [d50_second](results/d50_second.json) | 452,450 | standoff_over_D 0.10707, p_stag_over_p_inf 11.832 |
| [d50_transient](results/d50_transient.json) | 452,450 | standoff_over_D 0.10707, p_stag_over_p_inf 11.832 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py sphere_mach3 d25_full --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/sphere_mach3.py)
