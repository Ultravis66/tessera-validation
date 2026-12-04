# Laminar pipe flow, water, Re 100

Hagen-Poiseuille (exact): dp/dx = 32 mu U / D^2, u_max = 2 U.

| Flow | Mesh |
| --- | --- |
| ![Laminar pipe flow, Re 100: axial velocity on the mid-plane; the radial scale is stretched 6 times](images/flow.png) | ![Laminar pipe flow, Re 100: the mesh](images/mesh.png) |

*Configuration `h16`, final saved result. Left: axial velocity on the mid-plane; the radial scale is stretched 6 times. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

![3D view: the lower half of the first 80 mm of pipe wall with its surface mesh and the axial velocity on the mid-plane](images/view3d.png)

*3D view: the lower half of the first 80 mm of pipe wall with its surface mesh and the axial velocity on the mid-plane.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [h12](results/h12.json) | 61,984 | dpdx 0.39812, u_max 0.0098113, u_bulk 0.0049949 |
| [h12_legacy](results/h12_legacy.json) | 62,424 | dpdx 0.39812, u_max 0.0098113, u_bulk 0.0049949 |
| [h12_planner](results/h12_planner.json) | 61,984 | dpdx 0.39812, u_max 0.0098113, u_bulk 0.0049949 |
| [h16](results/h16.json) | 132,136 | dpdx 0.39973, u_max 0.0098981, u_bulk 0.005005 |
| [h16_cut](results/h16_cut.json) | 170,826 | dpdx 0.40003, u_max 0.0098372, u_bulk 0.0050022 |
| [h16_cut_m20](results/h16_cut_m20.json) | 141,769 | dpdx 0.39945, u_max 0.0098297, u_bulk 0.0049974 |
| [h16_cut_nolayers](results/h16_cut_nolayers.json) | 86,560 | dpdx 0.39989, u_max 0.0098196, u_bulk 0.0050011 |
| [h20_bl](results/h20_bl.json) | 309,101 | dpdx 0.40167, u_max 0.0099149, u_bulk 0.0049994 |
| [h24_bl](results/h24_bl.json) | 521,648 | dpdx 0.40195, u_max 0.009949, u_bulk 0.0050018 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py pipe_laminar h12 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/pipe_laminar.py)
