# Sphere, air, Re 100 (laminar, steady)

Drag: Schiller-Naumann correlation Cd = 24/Re (1 + 0.15 Re^0.687) = 1.093, within 2-3 % of experiments (Roos & Willmarth 1971) and of resolved simulations (Johnson & Patel 1999: 1.08). Wake length L/D = 0.88 (Johnson & Patel 1999; Taneda 1956: 0.86).

| Flow | Mesh |
| --- | --- |
| ![Sphere, Re 100: streamwise velocity and streamlines on the mid-plane: the ring eddy](images/flow.png) | ![Sphere, Re 100: the mesh](images/mesh.png) |

*Configuration `d64_bl`, final saved result. Left: streamwise velocity and streamlines on the mid-plane: the ring eddy. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

![3D view: the sphere with its surface mesh and the streamwise velocity on the mid-plane](images/view3d.png)

*3D view: the sphere with its surface mesh and the streamwise velocity on the mid-plane.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [d32](results/d32.json) | 54,552 | Cd 1.0837, wake_L_over_D 0.80035 |
| [d32_nolayers](results/d32_nolayers.json) | 39,000 | Cd 1.1181, wake_L_over_D 0.81618 |
| [d32_planner](results/d32_planner.json) | 54,552 | Cd 1.0837, wake_L_over_D 0.80035 |
| [d40_bl_wake](results/d40_bl_wake.json) | 644,911 | Cd 1.1142, wake_L_over_D 0.86399 |
| [d40_bl_wake64](results/d40_bl_wake64.json) | 1,937,809 | Cd 1.1081, wake_L_over_D 0.8584 |
| [d64](results/d64.json) | 203,600 | Cd 1.0691, wake_L_over_D 0.8774 |
| [d64_bl](results/d64_bl.json) | 162,686 | Cd 1.1343, wake_L_over_D 0.86983 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py sphere_re100 d32 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/sphere_re100.py)
