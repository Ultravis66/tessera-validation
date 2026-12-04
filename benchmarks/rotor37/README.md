# NASA Rotor 37, design speed: speed line against the isolated-rotor measurements

Isolated rotor, 100 % speed: NASA "rotor 37 exp data.xlsx" (r37_map.dat, Turbulence Modeling Resource, from Suder NASA TM-107310); choking flow 20.93 kg/s (Suder TM-107310 p. 59); stations 4.19 cm upstream and 10.67 cm downstream of the hub leading edge (Chima NASA/TM-2009-215520 p. 2); tolerances from the measurement uncertainty (Suder TM-107310 pp. 28-29) and the blind-test scatter (Chima p. 3: pressure ratio nearly 10 %, efficiency about 6 points). Files and checksums: tests/validation/data/rotor37/SOURCES.txt.

| Flow | Mesh |
| --- | --- |
| ![Relative Mach number on blade-to-blade surfaces](images/flow.png) | ![The mesh in the tip gap](images/mesh.png) |

*Relative Mach number at 10, 50 and 90 % span (left) and the mesh across the 0.356 mm tip gap (right). The mesh, the flow pictures and the full comparison are in the [Rotor 37 repository](https://github.com/Ultravis66/NASA-Rotor37-turbomachinery-tessera/tree/main/tessera).*

| Passing configuration | Cells | Measured quantities in the archived run |
| --- | ---: | --- |
| [layers_edges](results/layers_edges.json) | 1,296,963 | chokeMassFlow 20.922, PR98 2.0633, eta98 0.84912 |

Each record gives the reference values, tolerances, measured values and solver status. The pass applies to the listed comparison quantities.

[Archived OpenFOAM inputs](case-inputs.zip) include the initial fields, mesh and solver dictionaries, and supplied geometry for each listed configuration. The solver dictionaries in a staged run describe the last stage. Use the validation runner to recreate the full sequence.

From a built [Tessera checkout](https://github.com/Ultravis66/tessera/tree/0eee44914e1239471f799d1dce754a86ad581662), run the following in a fresh results folder. Substitute any configuration from the table to reproduce that case.

```bash
python3 -B tools/validation/runner.py rotor37 layers_edges --root "$HOME/tessera-benchmark-runs" --jobs 1
```

[Case definition and comparison method](https://github.com/Ultravis66/tessera/blob/0eee44914e1239471f799d1dce754a86ad581662/tests/validation/cases/rotor37.py)

[Rotor 37 mesh, flow fields and speed line](https://github.com/Ultravis66/NASA-Rotor37-turbomachinery-tessera/tree/main/tessera)

## Inspect the mesh and flow

[Download the mesh and settled 110 kPa field](https://github.com/Ultravis66/tessera-validation/releases/download/rotor37-tip-layers-v1/rotor37-tip-layers-4693.zip), extract the folder, and open `rotor37.foam` in ParaView. Select time **4693**. For the mesh select **Surface With Edges**. For the solution select pressure `p`, velocity magnitude `U` or temperature `T`. The five native mesh files match the speed-line mesh byte for byte. This viewing field is from the companion choke-only calculation.

[Detailed speed line, all ten attempted points and the convergence limits](https://github.com/Ultravis66/NASA-Rotor37-turbomachinery-tessera/tree/main/tessera).

Download integrity (SHA-256) `3cf7a2adb3e11a83bc88167040d4e725eac1d12e19858f838a7bff96a129f3ed`.
