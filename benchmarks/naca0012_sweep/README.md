# NACA 0012 airfoil, air, Re 6 million, 0 to 16 degrees

NASA Turbulence Modeling Resource (TMR), 2D NACA 0012 validation case, SST: CFL3D, FUN3D and NTS on the same 897 x 257 grid, far field 500 chords, M 0.15, fully turbulent, inflow turbulence 0.052 % with an eddy viscosity 0.009 of the molecular one. CFL3D: Cd 0.00809 at 0 degrees; Cl 1.0778, Cd 0.01236 at 10; Cl 1.5068, Cd 0.02219 at 15 (the three codes within 1 % in lift and 5 % in drag). Between those angles interpolated: Cl linear (0.1078 per degree to 10), Cd quadratic in the angle to 10. Grid-converged split at 10 degrees (TMR verification case, SA, which gives the same total drag as SST there): pressure 0.00607, friction 0.00621. The TMR names the tripped data of Ladson (NASA TM 4074) as the measurements to compare fully turbulent forces with. Lift at M 0.15 is about 1 % above the incompressible value. 16 degrees is at stall, where steady RANS with wall functions is not expected to be exact. (Until 2026-11-25 this text quoted the SA numbers as SST ones and the lift values followed SA: 1.2 % higher.)

| Flow | Mesh |
| --- | --- |
| ![NACA 0012, Re 6 million, 8 degrees: speed](images/flow.png) | ![NACA 0012, Re 6 million, 8 degrees: the mesh](images/mesh.png) |

*Configuration `a08_cut_tri`, final saved result. Left: speed. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

![3D view: the section with its surface mesh and the speed on one end plane](images/view3d.png)

*3D view: the section with its surface mesh and the speed on one end plane.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [a00](results/a00.json) | 367,558 | Cl 0.00013754, Cd 0.0080575 |
| [a00_cut_tri](results/a00_cut_tri.json) | 423,299 | Cl 0.00696, Cd 0.0077695 |
| [a08_blunt](results/a08_blunt.json) | 371,824 | Cl 0.86623, Cd 0.013965 |
| [a08_cut_tri](results/a08_cut_tri.json) | 424,438 | Cl 0.87096, Cd 0.010069 |
| [a08_twod_res](results/a08_twod_res.json) | 48,245 | Cl 0.89984, Cd 0.012747 |
| [a08_twod_res_far](results/a08_twod_res_far.json) | 57,273 | Cl 0.90426, Cd 0.011932 |
| [a10_twod_res_far_tu](results/a10_twod_res_far_tu.json) | 57,559 | Cl 1.1089, Cd 0.011812 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py naca0012_sweep a00 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/naca0012_sweep.py)

[Companion Re 6 million study](../../naca0012/)
