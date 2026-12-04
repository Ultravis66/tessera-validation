# Converging-diverging nozzle with a normal shock, air (inviscid)

Quasi-one-dimensional isentropic flow with a normal shock (Anderson, Modern Compressible Flow, ch. 5): choked mass flow 0.04042 p0 A*/sqrt(T0) = 14.67 kg/s; shock at A/A* = 1.5 for pb/p0 = 0.7057. The real (axisymmetric) flow differs from quasi-1D by curvature effects of about 1 %.

| Flow | Mesh |
| --- | --- |
| ![Nozzle with a normal shock: Mach number on the mid-plane](images/flow.png) | ![Nozzle with a normal shock: the mesh](images/mesh.png) |

*Configuration `h005`, final saved result. Left: Mach number on the mid-plane. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

![3D view: the lower half of the wall with its surface mesh and the Mach number on the mid-plane](images/view3d.png)

*3D view: the lower half of the wall with its surface mesh and the Mach number on the mid-plane.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [h005](results/h005.json) | 404,768 | mass_flow 14.62, shock_area_ratio 1.4923, exit_p_over_p0 0.7057 |
| [h010](results/h010.json) | 47,004 | mass_flow 14.59, shock_area_ratio 1.4941, exit_p_over_p0 0.7057 |
| [h010_cut](results/h010_cut.json) | 57,902 | mass_flow 14.612, shock_area_ratio 1.4992, exit_p_over_p0 0.7057 |
| [h010_cut_default](results/h010_cut_default.json) | 57,902 | mass_flow 14.624, shock_area_ratio 1.4992, exit_p_over_p0 0.7057 |
| [h010_cut_m20](results/h010_cut_m20.json) | 57,902 | mass_flow 14.624, shock_area_ratio 1.4992, exit_p_over_p0 0.7057 |
| [h020](results/h020.json) | 5,040 | mass_flow 14.457, shock_area_ratio 1.4712, exit_p_over_p0 0.7057 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py nozzle_shock h005 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/nozzle_shock.py)

[Nozzle study and figures](../../nozzle_shock/)
