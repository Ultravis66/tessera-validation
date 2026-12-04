# Lid-driven square cavity, laminar, Re 100, 400 and 1000 (2D)

Ghia, Ghia and Shin, J. Comput. Phys. 48 (1982) 387-411, Tables I and II, as reproduced in two independent files that agree to one value (I. Pribec, GitHub gists ghiau.txt and ghiav.txt; Oceananigans.jl validation script); copies and checksums in tests/validation/data/lid_cavity. Tolerances from the difference between Ghia and Erturk, Corke and Gokcol (2005) at Re 1000 (u on the vertical centreline, from the Lethe CFD code's examples): RMS 0.0039, largest 0.0056 of the lid speed; allowed: RMS 0.01, largest 0.02. The primary vortex centre (Ghia Table V) could not be fetched from a source and is not compared.

| Flow | Mesh |
| --- | --- |
| ![Lid-driven cavity, Re 1000: speed and streamlines (the lid moves to the right)](images/flow.png) | ![Lid-driven cavity, Re 1000: the mesh](images/mesh.png) |

*Configuration `re1000_twod128`, final saved result. Left: speed and streamlines (the lid moves to the right). Right: a cut through the mesh near the wall. Each cell is drawn with its own value, so the cell sizes show in the flow picture too.*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [re1000_twod128](results/re1000_twod128.json) | 15,876 | u_rms 0.0050202, u_max 0.0087589, v_rms 0.0015393, v_max 0.0026034 |
| [re1000_twod256](results/re1000_twod256.json) | 64,516 | u_rms 0.0023824, u_max 0.0042004, v_rms 0.0067241, v_max 0.012742 |
| [re1000_twod64_bl](results/re1000_twod64_bl.json) | 4,900 | u_rms 0.0075249, u_max 0.018425, v_rms 0.0074956, v_max 0.016127 |
| [re100_slab64](results/re100_slab64.json) | 7,688 | u_rms 0.0024223, u_max 0.0049066, v_rms 0.0037401, v_max 0.0073843 |
| [re100_twod128](results/re100_twod128.json) | 15,876 | u_rms 0.0024324, u_max 0.0037884, v_rms 0.0034027, v_max 0.0066874 |
| [re100_twod64](results/re100_twod64.json) | 3,844 | u_rms 0.0034101, u_max 0.0064343, v_rms 0.0036377, v_max 0.0073985 |
| [re100_twod64_bl](results/re100_twod64_bl.json) | 4,900 | u_rms 0.0023348, u_max 0.0054528, v_rms 0.0044978, v_max 0.0083846 |
| [re400_slab64](results/re400_slab64.json) | 7,688 | u_rms 0.0052781, u_max 0.0099868, v_rms 0.0053222, v_max 0.0083224 |
| [re400_twod128](results/re400_twod128.json) | 15,876 | u_rms 0.0021986, u_max 0.0040602, v_rms 0.0010478, v_max 0.0022948 |
| [re400_twod64](results/re400_twod64.json) | 3,844 | u_rms 0.0068926, u_max 0.012794, v_rms 0.0075382, v_max 0.010911 |
| [re400_twod64_bl](results/re400_twod64_bl.json) | 4,900 | u_rms 0.0027607, u_max 0.008011, v_rms 0.0031496, v_max 0.0061061 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py lid_cavity re1000_twod128 --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/lid_cavity.py)
