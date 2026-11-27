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
- [NACA 0012, Re 6 million, k-omega SST](naca0012/): 3D and 2D against the wind-tunnel measurements; passes at some angles, within about 4-8 % lift and 1-13 % drag up to 10 degrees
- [Nozzle with a normal shock, inviscid](nozzle_shock/): passes; mass flow −0.3 %, shock position −0.5 % against the quasi-1D solution on the finest mesh
- Venturi, subsonic
- Mach 2 compression ramp
- Sphere, Mach 3
- Sajben transonic diffuser
- Dam break, VOF
