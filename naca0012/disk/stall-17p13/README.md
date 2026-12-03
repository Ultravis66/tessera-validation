# NACA 0012 disk at 17.13°

This single incidence tests the section at the measured peak-lift region at Re = 6 million. In the tripped Ladson data, the 80- and 180-grit series have their highest sampled lift at 17.13°. The 120-grit series peaks at 17.24° and was linearly interpolated to 17.13° for both coefficients. The three-series reference is **CL = 1.62101 and CD = 0.025162**. [Measured polars](../../comparison/CLCD_Ladson_expdata.dat).

| Disk grid | Cells | Iterations | CL | Lift error | CD | Drag error | Force windows stable | Native residual target met |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Coarse | 485,477 | 2,000 | 0.75061 | -53.7% | 0.179194 | +612.2% | Yes | No |
| Fine | 14,114,199 | 1,436 | 1.78929 | +10.4% | 0.322159 | +1180.3% | No | No |

The fine run was stopped and saved at iteration 1,436 when the study was closed. Its last-window averages are an unsettled checkpoint.

Coefficients are the final 75 steady SIMPLE iterations. Stability also checks the preceding 75 iterations and the final range. The section comparison uses ±5% for lift and ±10% for drag. The tested incidence alone cannot locate the CFD maximum-lift angle. [Force history and convergence criteria](../criteria.md).

The case uses the archived 25 m disk, OpenFOAM Foundation 14, steady fully turbulent SST, 88.6531 m/s freestream, and 1 m² reference area. The velocity and force axes rotate together. The wall forces include both pressure and viscous contributions. [Mesh inputs and solver settings](../README.md).

The [16° flow visualization](../vortices/README.md) shows a separate medium-grid solution at the neighbouring incidence.

From the disk case directory, after building the chosen grid and sourcing OpenFOAM 14, run

```bash
python3 -B reproduce.py flow "$WORK/grid-fine" "$WORK/fine-stall-17p13" 17.13 --tessera "$TESSERA" --cores 16
```

[Numerical results](comparison.csv). Each grid has a compressed full force history and the reconstructed endpoint measurements in JSON.
