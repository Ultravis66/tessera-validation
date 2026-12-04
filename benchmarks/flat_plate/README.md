# Flat plate, laminar boundary layer, air (Blasius)

Blasius solution: Cf = 0.664 / sqrt(Re_x).

| Flow | Mesh |
| --- | --- |
| ![Laminar flat plate (Blasius): streamwise velocity; the vertical scale is stretched 12 times](images/flow.png) | ![Laminar flat plate (Blasius): the mesh](images/mesh.png) |

*Configuration `offset`, final saved result. Left: streamwise velocity; the vertical scale is stretched 12 times. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [legacy](results/legacy.json) | 59,410 | Cf_x04 0.0032263, Cf_x08 0.0024308 |
| [legacy_enhanced](results/legacy_enhanced.json) | 47,648 | Cf_x04 0.0031818, Cf_x08 0.0024027 |
| [legacy_enhanced_vec](results/legacy_enhanced_vec.json) | 47,648 | Cf_x04 0.0031818, Cf_x08 0.0024027 |
| [offset](results/offset.json) | 70,966 | Cf_x04 0.003305, Cf_x08 0.0024083 |
| [offset_bl_coarse_tall](results/offset_bl_coarse_tall.json) | 82,562 | Cf_x04 0.003312, Cf_x08 0.0023756 |
| [offset_bl_tall](results/offset_bl_tall.json) | 353,728 | Cf_x04 0.0033325, Cf_x08 0.0023964 |
| [planner](results/planner.json) | 47,648 | Cf_x04 0.0031891, Cf_x08 0.0023995 |
| [twod_fine](results/twod_fine.json) | 32,397 | Cf_x04 0.0033825, Cf_x08 0.0024133 |
| [twod_tall](results/twod_tall.json) | 12,025 | Cf_x04 0.0034124, Cf_x08 0.0024148 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py flat_plate legacy --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/flat_plate.py)
