# Finite NACA 0012 wing in a spherical farfield

The rectangular wing has a 1 m chord, 1.2 m span and two exposed tips.
All eight runs used the same saved 3,568,606-cell Constraint Planner mesh.
OpenFOAM Foundation 14 solved the steady incompressible equations with
fully turbulent k–ω SST on 16 MPI ranks. Rotating the farfield velocity
changed incidence. Each run started with a uniform velocity field.

The freestream speed was 88.65 m/s, density 1.225 kg/m³ and dynamic
viscosity 1.81 × 10⁻⁵ Pa·s, giving a chord Reynolds number of 6.0 million.
Forces include both airfoil surfaces and the tips. The reference area is
1.2 m². Drag follows the incoming flow and lift is perpendicular to it in
the chord plane. The components in that plane are (cos α, sin α) for drag
and (−sin α, cos α) for lift.

| Incidence | Mean lift coefficient | Mean drag coefficient | Iterations | Convergence |
| ---: | ---: | ---: | ---: | --- |
| 0° | −0.00044 | 0.00967 | 1,000 | Forces stable |
| 4° | 0.13904 | 0.01467 | 470 | Forces and residuals settled |
| 8° | 0.28657 | 0.03062 | 449 | Forces and residuals settled |
| 10° | 0.36679 | 0.04367 | 1,000 | Forces stable |
| 12° | 0.45042 | 0.06048 | 1,000 | Forces stable |
| 16° | 0.62515 | 0.10633 | 734 | Forces and residuals settled |
| 20° | 0.63076 | 0.16257 | 1,000 | Unsettled |
| 24° | 0.59734 | 0.28203 | 1,000 | Unsettled |

Each row averages the final 50 steady iterations. For stable forces, the
means of two consecutive 50-iteration windows had to agree within 0.5%,
with absolute allowances of 0.002 in lift and 0.0001 in drag. The final
window's range also had to stay within twice those allowances. The 0°,
10° and 12° runs met the force criteria but reached the iteration limit
before all residuals met the 10⁻⁵ target. The CSV includes the final-window
extrema and pressure and viscous drag contributions.
[Download the force data](finite-wing-forces.csv).

## Comparison with measurements

The computed lift slope from 0° to 4° is 0.0349 per degree. Jones measured
0.029 and 0.044 per degree for square-tipped rectangular NACA 0012 wings
of aspect ratios 1 and 2 at Reynolds number 3 million. The computed slope
lies between those measurements. The aspect ratio and Reynolds number
differ. An experimental drag polar for the simulated wing at Reynolds
number 6 million is still needed to validate its drag. The archived
Ladson comparison applies to the separate airfoil section.
[Jones, NACA RM L52G18](https://ntrs.nasa.gov/citations/19930087204) ·
[NACA 0012 section benchmark](https://tmbwg.github.io/turbmodels/naca0012_val.html).

## Separation and force uncertainty

The midspan upper surface stayed attached at 16°. At 20° the separated
region changed substantially as the steady solver iterated. Reversed flow
covered 88.24% of the upper wall in the central quarter of the span behind
5% chord at iteration 1,000, then 11.52% at iteration 1,600. Over this
continuation, the last-50 mean lift rose from 0.63076 to 0.76138 and drag
changed from 0.16257 to 0.15663. Both forces remained unsettled. At 24° the
reversed midspan fraction was 96.57% at iteration 900 and 95.95% at 1,000,
with separation extending into the tip regions. Lift ranged from 0.616 to
0.647 at 20° and 0.528 to 0.689 at 24° in their final 50 iterations.
Those ranges overlap, leaving the maximum-lift angle unresolved. Steady
solver iterations carry no physical time scale for averaging fluctuating
loads. The plots show individual saved solutions and share the same colour
scales across angles. [View the contours and source slices](contours/README.md).

A separate momentum balance at the last saved iteration compared drag from
wall tractions with drag inferred at the farfield. The absolute differences
were below 0.000081 through 16°, then increased to 0.00985 at 20° and
0.03023 at 24°. These larger discrepancies are another reason to treat
the two high-angle force estimates as provisional.
