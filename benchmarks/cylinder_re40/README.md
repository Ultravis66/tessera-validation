# Cylinder, air, Re 40 (laminar, steady, 2D)

Drag Cd = 1.52 (Dennis & Chang 1970: 1.522; Fornberg 1980: 1.498; Tritton 1959 measured 1.59). Eddy length L/D = 2.25 (Dennis & Chang 2.345, Coutanceau & Bouard 1977 measured 2.13).

| Flow | Mesh |
| --- | --- |
| ![Cylinder, Re 40: streamwise velocity and streamlines: the steady pair of eddies](images/flow.png) | ![Cylinder, Re 40: the mesh](images/mesh.png) |

*Configuration `d40`, final saved result. Left: streamwise velocity and streamlines: the steady pair of eddies. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [d20](results/d20.json) | 101,196 | Cd 1.5392, eddy_L_over_D 2.3359 |
| [d40](results/d40.json) | 283,936 | Cd 1.5317, eddy_L_over_D 2.3443 |
| [d40_cut](results/d40_cut.json) | 360,484 | Cd 1.5724, eddy_L_over_D 2.3149 |
| [d40_far](results/d40_far.json) | 604,736 | Cd 1.4531, eddy_L_over_D 2.3013 |
| [d40_mid](results/d40_mid.json) | 358,256 | Cd 1.4729, eddy_L_over_D 2.3115 |
| [d40_nolayers](results/d40_nolayers.json) | 234,832 | Cd 1.58, eddy_L_over_D 2.3533 |
| [d40_offset](results/d40_offset.json) | 380,974 | Cd 1.5745, eddy_L_over_D 2.2414 |
| [d40_wide](results/d40_wide.json) | 331,136 | Cd 1.5258, eddy_L_over_D 2.3565 |
| [twod_d128_far](results/twod_d128_far.json) | 58,548 | Cd 1.5649, eddy_L_over_D 2.2903 |
| [twod_d64](results/twod_d64.json) | 17,348 | Cd 1.5359, eddy_L_over_D 2.2472 |
| [twod_d64_far](results/twod_d64_far.json) | 30,524 | Cd 1.5129, eddy_L_over_D 2.2346 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py cylinder_re40 d20 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/cylinder_re40.py)
