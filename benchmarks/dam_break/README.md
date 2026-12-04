# Dam break, water column collapsing on a dry bed (VOF, laminar, 2D)

Mean front speed for t* > 1: 1.69 sqrt(gH) (Martin and Moyce 1952, H = 114 mm, as tabulated by Lobovsky, Botia-Vera, Castellana, Mas-Soler and Souto-Iglesias 2014, J. Fluids Struct. 48, 407-434, Table 1; arXiv 1308.0115). Upper bound of any dam-break front: 2 sqrt(gH) (Ritter's shallow-water solution). Volume of water: constant (to 1e-5 of itself).

| Flow | Mesh |
| --- | --- |
| ![Dam break: water fraction at 0.3 s](images/flow.png) | ![Dam break: the mesh](images/mesh.png) |

*Configuration `a40`, final saved result. Left: water fraction at 0.3 s. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [a10](results/a10.json) | 2,652 | front_speed 1.4838, volume_change 8.4162e-07 |
| [a20](results/a20.json) | 10,744 | front_speed 1.5342, volume_change 4.1487e-07 |
| [a40](results/a40.json) | 43,884 | front_speed 1.5442, volume_change 7.1645e-07 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py dam_break a10 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/dam_break.py)
