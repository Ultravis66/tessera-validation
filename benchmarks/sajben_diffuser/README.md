# Sajben transonic diffuser, air, normal shock on turbulent wall layers (measured wall pressures)

Measurements: NASA Glenn NPARC Alliance Validation Archive, "Sajben Transonic Diffuser" (https://www.grc.nasa.gov/www/wind/valid/transdif/transdif.html; conditions Table 1; walls lower.pts, upper.pts) and its Study #2 (transdif02: sajwpres.data, sajspres.data, Bogar, Sajben and Kroutil, AIAA J. 21(9) 1983). Tolerances from the archive's own RANS results (Study #3, WIND SA and SST: shock within -0.04 to +0.18 h*, RMS p/p0 0.010 to 0.027) and Study #2 (SST shock three grid points, 0.24 h*, upstream on the strong case). Copies in tests/validation/data/sajben_diffuser.

| Flow | Mesh |
| --- | --- |
| ![Sajben transonic diffuser, weak shock: Mach number; the vertical scale is stretched 2.5 times](images/flow.png) | ![Sajben transonic diffuser, weak shock: the mesh](images/mesh.png) |

*Configuration `weak_h0009_bl_ausm`, final saved result. Left: Mach number; the vertical scale is stretched 2.5 times. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [strong_h00125_bl_ausm](results/strong_h00125_bl_ausm.json) | 139,395 | shock_x_bottom 2.2292, shock_x_top 2.0089, p_rms_bottom 0.016135, p_rms_top 0.023976 |
| [weak_h0009_bl_ausm](results/weak_h0009_bl_ausm.json) | 247,255 | shock_x_bottom 1.5345, shock_x_top 1.4862, p_rms_bottom 0.02172, p_rms_top 0.026244 |
| [weak_h00125_bl_ausm](results/weak_h00125_bl_ausm.json) | 139,395 | shock_x_bottom 1.519, shock_x_top 1.4822, p_rms_bottom 0.021486, p_rms_top 0.026236 |
| [weak_h00125_bl_ausm_cfl](results/weak_h00125_bl_ausm_cfl.json) | 139,395 | shock_x_bottom 1.5474, shock_x_top 1.5503, p_rms_bottom 0.02209, p_rms_top 0.024534 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py sajben_diffuser strong_h00125_bl_ausm --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/sajben_diffuser.py)
