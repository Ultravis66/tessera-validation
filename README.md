# Tessera validation

[**NASA Rotor 37**](https://github.com/Ultravis66/NASA-Rotor37-turbomachinery-tessera) · [Design-speed measurements and case inputs](benchmarks/rotor37/) · [Download the 1.297M-cell mesh and settled flow](https://github.com/Ultravis66/tessera-validation/releases/download/rotor37-tip-layers-v1/rotor37-tip-layers-4693.zip)

[![Measured and computed design-speed characteristics](benchmarks/rotor37/speedline.png)](https://github.com/Ultravis66/NASA-Rotor37-turbomachinery-tessera/tree/main/tessera)

Browse the [passing benchmark cases](benchmarks/) for results, archived inputs, criteria and commands to reproduce each run. The [NACA 0012](naca0012/) and [normal-shock nozzle](nozzle_shock/) have additional detailed studies. A passing family has at least one configuration that met all of its criteria.

| Benchmark family | Quantities checked on passing configurations |
| --- | --- |
| Laminar flat plate and pipe | Blasius wall friction, pipe pressure gradient and velocity profile |
| Lid-driven cavity | Centreline velocity profiles |
| Cylinder at Re 40 and Re 100 | Steady drag and wake length at 40, mean drag and shedding frequency at 100 |
| Sphere at Re 100 | Drag and recirculation length |
| NACA 0012 at Re 1,000 | Zero-incidence drag and near-zero lift, against a loose numerical reference |
| NACA 0012 at Re 6 million | Lift and drag at selected incidences and settings. [Detailed scope](naca0012/) |
| Turbulent flat plate and backward-facing step | Skin friction and velocity profile on the plate, reattachment and wall distributions on the step |
| Subsonic Venturi and inviscid shock nozzle | Mass flow and throat conditions in the Venturi, mass flow, shock and exit pressure in the nozzle |
| Mach 2 ramp and Mach 3 sphere | Shock angle and pressure rise on the ramp, bow-shock standoff and stagnation pressure on the sphere |
| Sajben transonic diffuser | Shock positions and wall pressures |
| Dam break | Front speed and water volume |
| NASA Rotor 37 at design speed | Choking mass flow, pressure ratio and efficiency near choke on the recorded passing setup |

Three benchmark families missed at least one required target on every scored variant in that campaign. The turbulent pipe at Re 100,000 missed the centreline-to-bulk velocity ratio. The NASA TMR channel bump missed skin-friction targets. The marine propeller missed the combined thrust and torque targets against independent CFD results.

The physical references, setup and criteria for the broader suite are in the [Tessera case definitions](https://github.com/Ultravis66/tessera/tree/main/tests/validation/cases). The [benchmark archive](benchmarks/) contains the historical passing records. Mesh-quality and surface-fidelity checks are reported in [mesher qualification](https://github.com/Ultravis66/tessera/blob/main/docs/MESHER_QUALIFICATION.md).
