# Cylinder, air, Re 100 (laminar, vortex shedding, 2D)

Strouhal number 0.164-0.166 (Williamson 1996, measured; numerical 0.164-0.167). Mean drag Cd = 1.33-1.35 (Park et al. 1998: 1.33; Braza et al. 1986: 1.36).

| Flow | Mesh |
| --- | --- |
| ![Cylinder, Re 100: speed at one instant: the vortex street](images/flow.png) | ![Cylinder, Re 100: the mesh](images/mesh.png) |

*Configuration `d40`, final saved result. Left: speed at one instant: the vortex street. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [d20](results/d20.json) | 155,180 | strouhal 0.16675, Cd_mean 1.3677 |
| [d20_bl](results/d20_bl.json) | 254,490 | strouhal 0.16798, Cd_mean 1.369 |
| [d20_cut](results/d20_cut.json) | 224,387 | strouhal 0.16656, Cd_mean 1.3698 |
| [d40](results/d40.json) | 301,056 | strouhal 0.16635, Cd_mean 1.3576 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py cylinder_re100 d20 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/cylinder_re100.py)
