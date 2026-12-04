# Turbulent flat plate, zero pressure gradient, Re 5 million per m (NASA TMR), k-omega SST

NASA Turbulence Modeling Resource, "2D Zero Pressure Gradient Flat Plate" (verification case pages flatplate.html and flatplate_sst.html, https://tmbwg.github.io/turbmodels/): CFL3D SST-Vm on the finest 545 x 385 grid, Cf 2.6909e-3 at x = 0.97 (FUN3D 2.6905e-3); skin friction along the plate (cf_plate_sstv.dat) and u+ at x = 0.97008 (flatplate_u+y+_sstv.dat). Tolerances from the same pages: the two codes' scatter, their grid convergence (cf_convergence_sstv.dat) and the incompressible codes' offset (cf_incomp_results_sstv.dat). Copies in tests/validation/data/tmr_flat_plate.

| Flow | Mesh |
| --- | --- |
| ![Turbulent flat plate (NASA TMR): streamwise velocity; the vertical scale is stretched 12 times](images/flow.png) | ![Turbulent flat plate (NASA TMR): the mesh](images/mesh.png) |

*Configuration `res_xfine_y02`, final saved result. Left: streamwise velocity; the vertical scale is stretched 12 times. Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [res_xfine_y02](results/res_xfine_y02.json) | 169,190 | Cf_x097 0.0027032, Cf_rms 0.023998, uplus_rms_x097 0.016044 |
| [wf_fine](results/wf_fine.json) | 36,260 | Cf_x097 0.00272, Cf_rms 0.046407, uplus_rms_x097 0.020527 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py tmr_flat_plate res_xfine_y02 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/tmr_flat_plate.py)
