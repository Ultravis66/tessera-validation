# NACA 0012 airfoil, air, Re 1000, laminar

Drag coefficient about 0.120 at zero incidence and Re 1000 in several numerical studies (Kurtulus 2015: 0.1198; values of 0.1196 to 0.122 are quoted). Recalled, not re-read: treat the tolerance as loose. Lift is zero by symmetry.

| Flow | Mesh |
| --- | --- |
| ![NACA 0012, Re 1000: speed](images/flow.png) | ![NACA 0012, Re 1000: the mesh](images/mesh.png) |

*Configuration `c128`, final saved result. Left: speed. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

![3D view: the section with its surface mesh and the speed on one end plane](images/view3d.png)

*3D view: the section with its surface mesh and the speed on one end plane.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [c128](results/c128.json) | 553,135 | Cd 0.11972, Cl -4.9208e-05 |
| [c128_cut](results/c128_cut.json) | 675,484 | Cd 0.11963, Cl 0.00016766 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py naca0012_re1000 c128 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/naca0012_re1000.py)
