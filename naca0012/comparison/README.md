# Lift and drag over the incidence sweep

The rectangular symmetry slab and the disk with symmetry end planes model a
section. The sphere contains a finite wing with two exposed tips and aspect
ratio 1.2. Each coefficient uses the projected planform area of the modelled
span. At positive incidence, the finite wing also develops induced drag.

The figure reads the rectangular section's five archived triangle-cut results
from `variants/a*_cut_tri/result.json`. It uses the finite-wing force table
and the [disk result table](../disk/results.csv). Each orange symbol identifies a
grid level and appears only where the final force windows met the published
stability criteria. The two open
markers on the finite-wing series show the original 1,000-iteration
high-angle solutions. Their vertical bars span the final 50 steady iterations.

`CLCD_Ladson_expdata.dat` contains the tripped wind-tunnel measurements at
Reynolds number 6 million and Mach 0.15, distributed by the Turbulence
Modeling Resource. The plotted section reference averages the 80-, 120- and
180-grit series after interpolating each at the same angle between 0° and
19.08°, the highest incidence shared by all three series. The drag detail panel zooms in through 16°. The plot retains the measured small lift offset at zero incidence. The
symmetric section's separate pass/fail test takes zero as its lift target.
[Ladson, NASA TM 4074](https://ntrs.nasa.gov/citations/19880019495) ·
[Source data and test conditions](https://tmbwg.github.io/turbmodels/naca0012_val.html).

From the validation checkout, run `python3 naca0012/comparison/plot.py`
with NumPy and Matplotlib to regenerate the plot from the included tables.
