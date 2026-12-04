# Venturi, air, subsonic compressible (pressure-based solver)

Quasi-one-dimensional isentropic flow (Anderson, Modern Compressible Flow, ch. 5), computed from pb/p0 and the area ratios.

| Flow | Mesh |
| --- | --- |
| ![Venturi, subsonic: Mach number on the mid-plane](images/flow.png) | ![Venturi, subsonic: the mesh](images/mesh.png) |

*Configuration `h010`, final saved result. Left: Mach number on the mid-plane. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

![3D view: the lower half of the wall with its surface mesh and the Mach number on the mid-plane](images/view3d.png)

*3D view: the lower half of the wall with its surface mesh and the Mach number on the mid-plane.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [h010](results/h010.json) | 47,004 | mass_flow 8.4016, throat_mach 0.3588, throat_p_over_p0 0.91465 |
| [h010_cut](results/h010_cut.json) | 57,902 | mass_flow 8.426, throat_mach 0.36015, throat_p_over_p0 0.91411 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py nozzle_subsonic h010 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/nozzle_subsonic.py)
