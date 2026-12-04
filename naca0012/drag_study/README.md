# NACA 0012 section: what the drag error is made of

A study of 4 December 2026 on a two-dimensional NACA 0012 section at Reynolds number 6 million, fully
turbulent (k-omega SST with wall functions), OpenFOAM Foundation 14, incompressible steady solver. It asks why
a cut-cell mesh with offset layers gave too much drag, measures each possible cause one at a time, and ends
with a set-up that brings drag at 10° from 57 % too high to 4 % too high. The limits of that set-up, stall
above all, are listed at the end.

![Lift and drag against angle of attack: measured, NASA's grid, the baseline recipe and the recommended set-up.](images/polar.png)

*Lift (left) and drag (right) against angle of attack. Grey symbols: Ladson's tripped wind-tunnel data. Black
squares: the same OpenFOAM set-up on NASA's 897 × 257 structured grid. Red: the baseline Tessera recipe with
the GUI's default ("balanced") schemes. Green: the recommended set-up.*

## Result

| Angle | Measured (Ladson, tripped) | Same solver on NASA's grid | Baseline recipe | Recommended set-up |
|---:|---|---|---|---|
| 0° | C<sub>D</sub> 0.00808 | – | C<sub>D</sub> 0.00916 (+13 %) | C<sub>D</sub> 0.00770 (−4.7 %) |
| 10° | C<sub>L</sub> 1.063, C<sub>D</sub> 0.01169 | 1.073, 0.01136 | 1.077, 0.01833 (+57 %) | 1.071, 0.01220 (+4.4 %) |
| 15° | C<sub>L</sub> 1.500, C<sub>D</sub> 0.0179 | 1.486, 0.0203 (not settled) | 1.521, 0.0330 (+84 %) | 1.488, 0.0230 (+28 %) |
| 17° | C<sub>L</sub> 1.615, C<sub>D</sub> 0.0246 | not settled | 1.646, 0.0437 (+77 %) | 1.593, 0.0335 (+36 %) |

Percentages are drag against Ladson. Lift is within 2 % of the measurement up to 17° with either set-up; the
whole change is in the drag. All runs are in [results.csv](results.csv).

## The test

* **Geometry.** The section between two symmetry planes one chord apart, in a disk of radius 25 chords.
  Tessera meshes it in 3D; a plane cut through every cell is then extruded to a one-cell 2D mesh, so the
  in-plane mesh is exactly the mesher's and a flow run takes 1 to 8 minutes on 4 cores.
* **Baseline recipe.** Cut cells with offset layers: 14 layers, first cell 0.1 mm, target stack 10 mm, wall
  cells 0.01 chord, smallest cell 0.001, a nose box of 0.0025 cells and a wake box of 0.01. 41,195 cells in 2D.
* **Far field.** Free stream plus a point vortex of the computed lift at the quarter chord, updated during the
  run. With it, far fields of 25 and 100 chords agree within 0.0003 of drag. Without it, a 25-chord far
  field adds 0.0042 of drag at 10°.
* **Convergence.** A run stops when lift and drag each stay within 0.1 % over 300 iterations; the values are
  the mean of the last 200. "Not settled" marks runs that reached the iteration limit instead.
* **References at 10°.** Ladson's tripped data, three grits averaged: C<sub>L</sub> 1.0628, C<sub>D</sub>
  0.01169. NASA's Turbulence Modeling Resource, SST: 1.0778 and 0.01236 (CFL3D). The same OpenFOAM set-up on
  NASA's grid gives 1.0729 and 0.01136, which separates the mesh's error from the solver's and the model's.

## Where the extra drag comes from

On the baseline mesh the drag at 10° is 0.01833: pressure drag 0.01255 and friction 0.00578. On NASA's grid
the same solver gives pressure drag 0.00536 and friction 0.00601. So the excess is all pressure drag (2.3
times too much), and friction is 4 % low.

![Total-pressure loss on the baseline mesh: whole section, leading edge and trailing edge.](images/loss-baseline.png)

*Baseline: total-pressure loss divided by the dynamic pressure, drawn cell by cell. Loss is made outside the
boundary layer round the leading edge (middle), where the coarse cartesian cells meet the layer stack under
the suction peak, and is carried over the upper surface into the wake.*

![The same pictures for the recommended set-up.](images/loss-recommended.png)

*Recommended set-up: the loss outside the boundary layer is gone.*

Two things make that loss: the convection scheme for velocity (`linearUpwind` with a cell-limited gradient)
and too few fine cells outside the layers round the nose.

## Each change, one at a time (10°)

Drag is given in counts (1 count = 0.0001). The baseline is 183.3 counts; the target is 113.6 (same solver,
NASA's grid) or 116.9 (Ladson).

| Change | Drag change (counts) | Note |
|---|---:|---|
| **Leading edge and cells outside the layers** | | |
| Nose box enlarged to 0.2 chord, same cell size | −49 | 4.7 times the 3D cells |
| Nose box cells halved, box 0.05 chord | −22 | |
| Wall cell size kept to 0.03 / 0.05 / 0.10 chord from the wall (`refinementThickness`) | −17 / −38 / −42 | 6 / 12 / 29 % more 3D cells |
| **Discretisation, same mesh** | | |
| `div(phi,U)`: LUST in place of linearUpwind | −43 | 1.3 times the iterations; no change at all on NASA's grid |
| First-order upwind for velocity | +629 | |
| Second-order k and omega | 0 | |
| Other limiters for linearUpwind (Venkatakrishnan, face) | +42, +16 | worse |
| Limited Gauss gradients in place of least squares | +27 | not settled |
| Unlimited or half-limited gradients | – | diverge within 60 iterations, also on NASA's grid |
| **Wall treatment and layers** | | |
| Layers resolved to y+ 1.3 (32 layers) | −1 | |
| First cell 0.4 mm (y+ 50), 8 layers | +13 | not settled |
| Layer stack 20 mm (18 layers) | −6 | not settled |
| **Trailing edge, surface, wake, inflow** | | |
| Trailing-edge box | −1 | |
| Wall cells halved | +4 | |
| Wake box along the flow direction | 0 | |
| Inflow turbulence 1 % in place of NASA's values | 0 | |
| **Far field** | | |
| Free stream at 25 chords with no vortex correction | +42 | |

Mesh refinement alone stops at about 134 counts and LUST alone at 140. Together they reach 120 to 124, and
more cells or wall-resolved layers do not move it further.

![Surface pressure and skin friction: baseline, recommended, and NASA's grid.](images/cp-cf.png)

*Surface pressure (top) and skin friction (bottom) for the baseline, the recommended set-up and the same
solver on NASA's grid.*

## Recommended set-up, in order of benefit for cost

1. **`div(phi,U) bounded Gauss LUST limited;`** in `system/fvSchemes`. No more cells, 1.3 to 2 times the
   iterations. −43 counts at 10°, −78 at 15°. It changes nothing on a body-fitted grid.
2. **`refinementThickness` 0.05 chord (to 0.1) on the wing's patches**, which keeps the wall cell size out to
   that distance. 12 to 29 % more cells, −38 to −42 counts.
3. **A nose box of 0.2 chord in place of 0.025, same cell size.** With 1 and 2 it gives C<sub>D</sub> 0.0122
   at 10°. On a 3D wing this is the expensive step: about 5.4 million cells per metre of span at 1 m chord.

Steps 1 and 2 alone, with 12 % more cells, bring the drag at 10° within 10 % of the measurement.

Not worth their cost for drag: layers resolved to y+ 1, a trailing-edge box, wake boxes, finer wall cells on
their own, second-order k and omega.

Cost on the section: the mesher takes 2 min 23 s and 8.8 GB for the one-chord slab (6.99 million cells;
baseline 33 s, 2.0 GB, 1.47 million). The 2D flow run takes 4,500 iterations, 200 s on 4 cores (baseline
2,400 iterations, 110 s).

## Limitations

* **Stall is not predicted reliably.** The steady solver settles with attached flow up to 17° and is stalled
  at 19°, which puts the stall between 17° and 19°; the experiment has it between 17.2° and 18.0°. The 18° run
  did not settle, so the stall angle is not established more closely than that. A trustworthy stall needs a
  better physics set-up than steady SST with wall functions: at the least an unsteady run, and probably a
  transition model or a scale-resolving model (DDES) for the loads after stall.
* **After stall the steady run oscillates** (19°: lift 0.85 ± 0.15, drag 0.22, against 1.07 to 1.19 and 0.27
  to 0.43 measured). The unsteady run started at 19° was stopped early; it needs about 1.5 hours on 4 cores
  for 0.25 s of flow. No post-stall force here is validated.
* **Near stall the drag error stays large**: +28 % at 15° and +36 % at 17°. About half of the excess at 15°
  is the SST model itself: the same solver on NASA's grid gives 0.0203 against 0.0179 measured, and NASA's own
  codes give 0.0219 to 0.0228.
* **The remaining error at 10°** (6 to 9 counts against NASA's grid) is pressure drag from the mesh. Friction
  is 4 to 5 % low, and the wall shear is saw-toothed along the chord where the layer columns change with the
  octree level.
* **Refinement outside the layers is only available as boxes that refine in all three directions**, so the
  leading-edge fix costs cells along the whole span. One level finer than the recommended mesh did not fit in
  46 GB, so there is no grid-convergence series of the recommended mesh.
* **The first cartesian cell is 1.8 to 2.0 times the last layer cell** with these settings. That step, under
  the suction peak, is where the baseline's loss is made.
* **Fully turbulent only.** The transition model (kOmegaSSTLM) stopped with a floating-point exception at
  start-up, and the Spalart-Allmaras result was not trusted (friction 22 % low). Neither was pursued.
* **Incompressible.** The references are at Mach 0.15, which puts about 1 % on lift.
* **One section, one Reynolds number, OpenFOAM 14 only.** The recommended mesh was not run on a 3D wing.

## The finite wing is a different case

The [wing in the sphere](../finite_wing/README.md) has a span of 1.2 chords with two free tips. At 10° its drag
coefficient is 0.0437, and about 0.036 of that is induced drag (C<sub>L</sub>²/(π·AR) with the computed lift
0.367): physics, not error. A 2D reference does not apply to it at any angle with lift. Continuing its saved
10° solution with only the scheme changed to LUST lowers the drag from 0.04367 to 0.04310 (−1.3 %), so the
section's excess is a small part of the wing's drag. Coefficients for the wing need the planform area
1.2 m² and the lift axis normal to the span.
