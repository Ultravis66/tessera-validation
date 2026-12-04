# Compression ramp, air, Mach 2, 10 degrees (oblique shock, inviscid)

Exact oblique-shock relations (NACA Report 1135): Mach 2, 10 degrees -> shock angle 39.31 degrees, p2/p1 = 1.7066.

| Flow | Mesh |
| --- | --- |
| ![Mach 2 compression ramp, 10 degrees: Mach number: the oblique shock](images/flow.png) | ![Mach 2 compression ramp, 10 degrees: the mesh](images/mesh.png) |

*Configuration `h0075`, final saved result. Left: Mach number: the oblique shock. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [h0075](results/h0075.json) | 199,156 | p2_over_p1 1.7068, shock_angle 39.431 |
| [h010](results/h010.json) | 111,194 | p2_over_p1 1.7064, shock_angle 39.476 |
| [h010_bl_ausm](results/h010_bl_ausm.json) | 306,510 | p2_over_p1 1.7074, shock_angle 39.522 |
| [h010_bl_ausm_cfl](results/h010_bl_ausm_cfl.json) | 306,510 | p2_over_p1 1.7142, shock_angle 39.575 |
| [h010_bl_roe](results/h010_bl_roe.json) | 306,510 | p2_over_p1 1.7118, shock_angle 39.594 |
| [h010_bl_roe_cfl](results/h010_bl_roe_cfl.json) | 306,510 | p2_over_p1 1.714, shock_angle 39.588 |
| [h010_cut](results/h010_cut.json) | 284,226 | p2_over_p1 1.7064, shock_angle 39.351 |
| [h020](results/h020.json) | 27,364 | p2_over_p1 1.7064, shock_angle 39.515 |
| [h040](results/h040.json) | 6,712 | p2_over_p1 1.7082, shock_angle 39.543 |
| [h040_co02](results/h040_co02.json) | 6,712 | p2_over_p1 1.7079, shock_angle 39.519 |
| [h040_hllc](results/h040_hllc.json) | 6,712 | p2_over_p1 1.7077, shock_angle 39.485 |
| [h040_hllc_cfl](results/h040_hllc_cfl.json) | 6,712 | p2_over_p1 1.7077, shock_angle 39.432 |
| [h040_long](results/h040_long.json) | 8,506 | p2_over_p1 1.7081, shock_angle 39.595 |
| [h040_probe](results/h040_probe.json) | 6,712 | p2_over_p1 1.7001, shock_angle 39.57 |
| [h040_roe](results/h040_roe.json) | 6,712 | p2_over_p1 1.7078, shock_angle 39.489 |
| [h040_roe_cfl](results/h040_roe_cfl.json) | 6,712 | p2_over_p1 1.7078, shock_angle 39.436 |
| [h040_transient](results/h040_transient.json) | 6,712 | p2_over_p1 1.7083, shock_angle 39.563 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py ramp_mach2 h0075 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/ramp_mach2.py)
