# Converging-diverging nozzle with a normal shock, air (inviscid)

An axisymmetric nozzle running choked, with a normal shock standing in the diverging part. Inviscid flow,
OpenFOAM's density-based shock-capturing solver (`shockFluid`), compared with the quasi-one-dimensional exact
solution.

**The inviscid case passes.** Every snapped mesh passes (a refinement series of 20, 10 and 5 mm cells), and
so do the cut-cell meshes with the default small-cell merging:

| Mesh | Cells | Mass flow | Shock position (A/A*) | Status |
|---|---|---|---|---|
| Snapped, 20 mm | 5 040 | −1.4 % | −1.9 % | **PASS** |
| Snapped, 10 mm | 47 004 | −0.5 % | −0.4 % | **PASS** |
| Snapped, 5 mm | 404 768 | −0.3 % | −0.5 % | **PASS** |
| Cut cells, 10 mm, default merging | 57 902 | −0.3 % | −0.1 % | **PASS** |
| Cut cells, 10 mm, merging at 0.1 | 58 971 | +6.3 % | −1.4 % | MISS |

Tolerances, fixed before the runs: mass flow 1.5 %, shock position 4 % (as the area ratio A/A*), exit
pressure 1 %. The one miss is a cut-cell mesh that keeps smaller cells than the default: the merge
setting for small cut cells matters (more below).

Runs with no-slip walls and a turbulence model are shown further down **for information only, without a
verdict**: the reference is inviscid, and the boundary layer moves the shock.

![Mach number in the nozzle](images/mach.png)

*Mach number on the plane through the axis, 5 mm mesh. The flow speeds up through the throat (x = 0) to
Mach 1.84 and drops to Mach 0.6 across the shock. Dashed: where the quasi-1D solution puts the shock.*

## The case

| | |
|---|---|
| Geometry | axisymmetric nozzle, throat radius 0.1 m; area 3 A* at the inlet (x = −0.4 m) and 2 A* at the exit (x = 0.8 m), parabolic area laws on each side of the throat; a full 3D model (no wedge) |
| Gas | air, perfect gas, γ = 1.4 |
| Inlet | total pressure p0 = 200 kPa, total temperature T0 = 300 K |
| Outlet | static pressure 0.7057 p0 = 141.1 kPa |
| Walls | slip (inviscid) |
| Solver | OpenFOAM `shockFluid` (Kurganov central flux), steady state by local time stepping (`localEuler`), Courant number 0.5 |
| Meshes | Tessera's 3D mesher: snapped hexahedral meshes with 20, 10 and 5 mm cells; cut-cell meshes with 10 mm cells |
| Compared | mass flow (the mean through the outlet over the last 100 steps); the area ratio where the pressure on the axis rises fastest (the shock); the mean exit pressure |

## Reference

**Quasi-one-dimensional flow with a normal shock** (Anderson, *Modern Compressible Flow*, chapter 5): isentropic
flow up to the shock, the normal-shock relations across it, isentropic again behind it with the total pressure
the shock leaves.

| Quantity | Reference | Tolerance |
|---|---|---|
| Mass flow, choked: 0.04042 p0 A*/√T0 | 14.66 kg/s | 1.5 % |
| Shock position, as the area ratio there | A/A* = 1.5 (x = 0.566 m, Mach 1.854 ahead of it, 0.605 behind) | 4 % |
| Exit pressure / p0 | 0.7057 | 1 % |

Notes on the reference:

- The real flow is axisymmetric, not one-dimensional; the curvature of the walls changes the answer by
  about 1 %.
- The back pressure 0.7057 p0 was chosen to put the shock at A/A* = 1.5. By our own evaluation of the same
  relations, 0.7057 p0 puts it at A/A* = 1.497 (x = 0.564 m), and A/A* = 1.5 needs 0.7045 p0. The difference,
  0.2 %, is far inside the 4 % tolerance.
- The exit pressure is the outlet's boundary condition, so it matches by construction. It is kept in the
  tables as a check of the set-up, not as a result.

## Results

### Inviscid runs (judged)

| Run | Mesh | Cells | Steps | Mass flow, outlet (kg/s) | Mass flow, inlet (kg/s) | Shock A/A* | Exit p/p0 | Status |
|---|---|---|---|---|---|---|---|---|
| *reference* | | | | 14.66 | 14.66 | 1.5 | 0.7057 | |
| `h020` | snapped, 20 mm | 5 040 | 4 203 | 14.46 (−1.4 %) | 14.46 | 1.471 (−1.9 %) | 0.7057 | **PASS** |
| `h010` | snapped, 10 mm | 47 004 | 5 000 | 14.59 (−0.5 %) | 14.60 | 1.494 (−0.4 %) | 0.7057 | **PASS** |
| `h005` | snapped, 5 mm | 404 768 | 15 000 | 14.62 (−0.3 %) | 14.62 | 1.492 (−0.5 %) | 0.7057 | **PASS** |
| `h010_cut` | cut cells, 10 mm | 57 902 | 20 000 | 14.61 (−0.3 %) | 14.61 | 1.499 (−0.1 %) | 0.7057 | **PASS** |
| `h010_cut_default` | cut cells, 10 mm | 57 902 | 5 000 | 14.62 (−0.3 %) | 14.61 | 1.499 (−0.1 %) | 0.7057 | **PASS** |
| `h010_cut_m20` | cut cells, 10 mm, merge at 0.2 | 57 902 | 5 000 | 14.62 (−0.3 %) | 14.61 | 1.499 (−0.1 %) | 0.7057 | **PASS** |
| `h010_cut_m10` | cut cells, 10 mm, merge at 0.1 | 58 971 | 5 000 | 15.59 (+6.3 %) | 14.59 | 1.480 (−1.4 %) | 0.7057 | MISS |

The inlet column is the mean over the last tenth of each run, from the same flow-rate records; it is not judged,
but it shows whether the flow had settled (in a settled run the two columns agree).

**Read these results with care:**

- **Refinement.** The mass flow moves −1.4, −0.5, −0.3 % and the shock −1.9, −0.4, −0.5 % from 20 to 10 to 5 mm.
  The shock is captured over about two cells, so its position is uncertain by about a cell: ±10 mm at 10 mm, about
  ±0.02 in A/A*.
- **Not fully settled.** Only `h020` reached the residual target. In the others the mass flow at the inlet stayed
  within ±0.4 % over the last tenth of the run, but the outlet's swung by up to ±2 % (`h005`: between 14.31 and
  14.93 kg/s). The judged value is the mean over the last 100 steps, as the case definition fixes; the steady inlet
  value gives the same answer.
- **`h005` near the inlet.** The finest run still carries a pressure ripple in the converging part (on the axis
  up to 0.1 p0 below the exact curve near x = −0.3 m; see the axis plot and the pressure picture). It has no visible
  effect on the throat or the shock. We read it as a pressure wave not yet damped out when the run stopped.
- **Cut cells and the small-cell merge.** Cut cells leave small slivers where the wall crosses the grid; the mesher
  merges each cell smaller than a fraction of its grid cell with a neighbour. With the default fraction, 0.2
  (`h010_cut`, `h010_cut_default` and `h010_cut_m20` are the same mesh), the run passes. With 0.1 (`h010_cut_m10`,
  1 069 more cells kept) the shock is still in place (−1.4 %) and the inlet mass flow right (14.59 kg/s, −0.5 %),
  but the outlet's swung between 15.4 and 16.1 kg/s at the end and is judged at +6.3 %: the flow had not settled.
  Smaller cells take smaller local time steps, which probably slows the convergence; the default is the setting
  to use.
- **Mesh quality.** The snapped meshes have a largest non-orthogonality of 36 to 38 degrees and skewness 1.6 to
  1.7. The cut-cell mesh is rougher at the wall: largest non-orthogonality 73 degrees (11 faces above 70),
  skewness 3.2; it passed the mesh check.
- An earlier cut-cell run (before the small-cell merge became the default) had the mass flow swinging between 2
  and 20 kg/s after 5 000 steps; that is why `h010_cut` was given 20 000. With the current default, 5 000 steps
  give the same result as 20 000.

### Along the axis

![Mach number and pressure on the axis against the quasi-1D solution](images/centreline.png)

*Mach number (top) and pressure (bottom) on the axis, against the quasi-one-dimensional exact solution (grey with
a dashed core). Right: the shock enlarged. The 20 mm mesh spreads the shock over about three cells (60 mm), starting
ahead of the exact position; at 10 and 5 mm it is two to three cells wide and centred on the exact position, and
the cut-cell mesh at 10 mm matches the snapped one.*

The axis is not the one-dimensional average: the speed varies across each section (the sonic line and the shock
in the Mach picture are curved), so the computed curves are not expected to lie exactly on the exact line.

![Pressure in the nozzle](images/pressure.png)

*Static pressure over the reservoir pressure, 5 mm mesh. Across the shock the pressure jumps from about 0.17 to 0.62 p0
(exact: 0.16 to 0.62). The
blotches in the converging part are the ripple described above.*

### With no-slip walls (for information, no verdict)

The same nozzle with no-slip walls, k-omega SST with wall functions and 12 offset layers (first cell 0.2 mm, or 0.15 mm
at 7.5 mm cells), run with three face fluxes: OpenFOAM's central flux, and the AUSM+-up and Roe fluxes of the
project's density-based add-on (`densityFluid`), each also with implicit steps and an automatic Courant number
(`_cfl`, from 2, between 1 and 20).

There is no reference for these: the boundary layer thickens behind the shock and moves it, and the quasi-1D
solution does not know about it. They are shown with what was measured, and we do not consider any of them a
validated result.

| Run | Face flux | Cells | Steps | Mass flow, outlet (kg/s) | Mass flow, inlet (kg/s) | Steepest pressure rise at A/A* | Fastest flow on the axis | What we see |
|---|---|---|---|---|---|---|---|---|
| `h010_bl` | central | 172 959 | 8 000 | 11.56 (−21 %) | 11.13 | 1.429 | Mach 0.80 | **not choked**: subsonic everywhere, no shock |
| `h0075_bl` | central | 347 793 | 12 000 | 12.61 (−14 %) | 10.67 | 1.297 | Mach 0.95 | **not choked**: subsonic everywhere, no shock |
| `h010_bl_ausm` | AUSM+-up | 172 959 | 8 000 | 14.16 (−3.4 %) | 13.95 | 1.057 | Mach 1.15 | choked; short supersonic region, shock at x ≈ 0.19 m |
| `h010_bl_roe` | Roe | 172 959 | 7 413 | 15.00 (+2.3 %) | 14.49 | 1.154 | Mach 1.41 | choked; shock at x ≈ 0.32 m; stopped as steady, but inlet and outlet differ by 3 % |
| `h010_bl_ausm_cfl` | AUSM+-up, implicit | 172 959 | 8 000 | 15.52 (+5.9 %) | 14.52 | 1.225 | Mach 1.20 | choked; shock at x ≈ 0.38 m; outlet flow swinging 13.0 to 16.1 kg/s |
| `h010_bl_roe_cfl` | Roe, implicit | 172 959 | 8 000 | 0.31 (−98 %) | 0.04 to 16.6 | 1.628 | Mach 0.54 | **did not settle**: the inlet mass flow oscillates over the whole range |

"Steepest pressure rise" is what the case's post-processing reports as the shock position; in the two central-flux
runs there is no shock and the number only marks where the pressure recovers fastest.

![Mach number with no-slip walls](images/mach_viscous.png)

*Mach number on the same scale: the inviscid 5 mm run for comparison, then the 10 mm viscous runs with the central,
AUSM+-up and Roe fluxes. White line: Mach 1. With the central flux the nozzle never chokes. With the upwind fluxes
it chokes, the shock sits far upstream of the inviscid one, and the flow leaves the walls behind it (dark bands at
the walls).*

What we take from these:

- The central flux of `shockFluid` does not handle this boundary layer: the nozzle does not choke at all, which is
  wrong for a back pressure this low. On a laminar plate at Mach 0.3 the same flux gave a skin friction 51 % high
  (against 1 % with AUSM+-up); the upwind fluxes were added to the project for this reason.
- With the upwind fluxes the mass flow is within a few per cent of the inviscid value (we estimate that the boundary
  layer's displacement should take off about a per cent) and the shock moves upstream with separated flow behind it. Whether a real nozzle at this
  pressure ratio would do the same is not judged here; none of these runs is settled well enough to say so.
- The implicit Roe run (`h010_bl_roe_cfl`) did not settle: its inlet mass flow was still oscillating between nearly
  zero and 16.6 kg/s at the end. The explicit Roe run of the same set-up stopped as steady.

## The mesh

![Mesh on the plane through the axis](images/mesh_overview.png)

*The snapped 10 mm mesh cut by the plane through the axis: a Cartesian core with the cells next to the wall moved
onto it. Red: the wall.*

![Snapped wall against cut-cell wall](images/mesh_wall.png)

*The upper wall at the throat (top) and on the converging part (bottom), snapped (left) and cut cells (right). The
snapped mesh bends the outer cells onto the wall; the cut-cell mesh keeps the grid straight up to the wall and cuts
the cells there, merging the smallest pieces with a neighbour.*

![Cross-section at the throat](images/mesh_section.png)

*Cross-section at the throat. Left: the whole snapped section, the round wall on a Cartesian grid. Middle and
right: the same corner, snapped and cut cells.*

## Download and view

[`download/nozzle_shock_cases.zip`](download/nozzle_shock_cases.zip) (61 MB) holds three finished OpenFOAM cases:
`h005` (snapped, 5 mm), `h010` (snapped, 10 mm) and `h010_cut` (cut cells, 10 mm). Each has the mesh
(`constant/polyMesh`), the start fields (`0/`), the final solution (the highest-numbered folder), all dictionaries,
the flow-rate records (`postProcessing/`), the logs and `result.json`. `VIEW.md` inside the zip explains each step.

**View in ParaView** (5.6 or newer, nothing else needed):

1. Unzip, then open `nozzle_shock/h010/h010.foam`.
2. Press Apply, then go to the last time (the "Last Frame" button).
3. Filters > Slice with normal z for the plane through the axis; colour by `p`, `T` or `U`.
   Use the representation "Surface With Edges" to see the cells.
4. Mach number: Filters > Calculator, `mag(U)/sqrt(1.4*287*T)`.

The pressure is in pascals (the reservoir pressure is 200 000 Pa).

**Run it again with OpenFOAM 13 or 14** (from the unzipped case):

```
cd nozzle_shock/h010
rm -rf 5000 processor*            # keep 0/, constant/ and system/
foamRun                           # one core; roughly 15 minutes
```

For the 5 mm case remove `15000` instead and run it in parallel (`decomposePar`, then
`mpirun -np 16 foamRun -parallel`, then `reconstructPar`): it took 36 minutes on 16 cores.

**Build the mesh yourself with Tessera** (from this folder, with a checkout of the
[Tessera](https://github.com/Ultravis66/tessera) project and its build):

```
./rebuild.sh h010 --project <tessera checkout> --build <tessera build folder>             # the mesh
./rebuild.sh h010 --project <tessera checkout> --build <tessera build folder> --solve      # and the flow
```

`variants/<run>/` holds, for every run in the tables, the mesher settings (`system/meshDict`), the solver setup
(`system/solverSetup.json`) and the OpenFOAM dictionaries; `geometry/` the surface the mesher was given;
`definition.py` the full case definition as Tessera's validation runner uses it. The viscous runs with the AUSM+-up
and Roe fluxes need the project's OpenFOAM add-ons (`tools/solver/openfoam/build.sh`; `rebuild.sh --addons`).

## All runs of this case

![Every run against the reference](images/all_runs.png)

*Every run of this case against the reference. Grey band: the tolerance. Green: within it; red cross: outside;
grey diamond: shown without a verdict (the no-slip runs). The exit pressure is the outlet's boundary condition and
matches by construction.*
