# tessera-validation
Validation cases for Tessera: meshes, OpenFOAM setups and results compared with reference data.

## Cases

- Flat plate, laminar boundary layer
- Laminar pipe flow
- Turbulent pipe flow (not run yet)
- Cylinder, Re 40
- Cylinder, Re 100 (vortex shedding)
- Sphere, Re 100
- NACA 0012, Re 1000 (not run yet)
- [NACA 0012 at Reynolds number 6 million](naca0012/) — section forces against wind-tunnel data, a finite wing in a sphere, and a locally refined disk. The case packages include the geometry, OpenFOAM inputs and commands to mesh and solve.
- [Nozzle with a normal shock, inviscid](nozzle_shock/): passes; mass flow −0.3 %, shock position −0.5 % against the quasi-1D solution on the finest mesh
- Venturi, subsonic
- Mach 2 compression ramp
- Sphere, Mach 3
- Sajben transonic diffuser
- Dam break, VOF
