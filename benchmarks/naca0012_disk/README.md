# NACA 0012 section in the 50 m disk

Ladson, NASA TM 4074: NACA 0012 at Re 6 million, tripped, 80, 120 and 180 grit averaged (tests/validation/data/naca0012/CLCD_Ladson_expdata.dat); as naca0012_sweep.

| Flow | Mesh |
| --- | --- |
| ![Vortices over the section in the disk](../../naca0012/disk/vortices/disk_q.png) | ![The fine disk mesh at midspan](../../naca0012/comparison/grid/fine-midspan.png) |

*From the [NACA 0012 study](../../naca0012/README.md): vortex surfaces over the section (left) and the fine disk mesh at midspan (right).*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [a00](results/a00.json) | 2,501,882 | Cl 0.0005906, Cd 0.0080155 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py naca0012_disk a00 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/naca0012_disk.py)

[Companion Re 6 million study](../../naca0012/)
