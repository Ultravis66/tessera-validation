# Backward-facing step, Re_H 36 000, k-omega SST (NASA TMR, Driver and Seegmiller)

NASA Turbulence Modeling Resource, "2DBFS: 2D Backward Facing Step" (tmbwg.github.io/turbmodels/backstep_val.html, SST and SA results pages, grids page): geometry and boundaries from its grid and map files, Re_H 36 000, CFL3D SST and SA results (second-finest grid), measurements of Driver and Seegmiller (AIAA J. 23(2) 1985; reattachment x/H 6.26 +- 0.10). Graded against CFL3D SST: reattachment 6.54 H (its Cf file; the page says "near 6.50") within 0.35 H; RMS Cf within 2.5e-4 and RMS Cp within 0.02 at the measured stations (CFL3D SST itself against the measurements: 2.3e-4 and 0.018). Copies in tests/validation/data/backward_step.

| Flow | Mesh |
| --- | --- |
| ![Backward-facing step, Re_H 36,000: streamwise velocity and streamlines: the recirculation behind the step](images/flow.png) | ![Backward-facing step, Re_H 36,000: the mesh](images/mesh.png) |

*Configuration `res_fine`, final saved result. Left: streamwise velocity and streamlines: the recirculation behind the step. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [res_coarse](results/res_coarse.json) | 149,850 | reattach_x 6.4527, cf_rms 0.00015277, cp_rms 0.013297 |
| [res_fine](results/res_fine.json) | 237,370 | reattach_x 6.5102, cf_rms 0.00013228, cp_rms 0.012111 |
| [res_fine_sa](results/res_fine_sa.json) | 237,370 | reattach_x 6.351, cf_rms 0.00019916, cp_rms 0.015555 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py backward_step res_coarse --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/backward_step.py)
