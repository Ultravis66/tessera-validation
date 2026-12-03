"""Compare one or more completed 17.13 degree section solutions to Ladson's data."""
import argparse
import csv
import json
from pathlib import Path
import re
from statistics import fmean

def interpolate(rows, angle, column):
    for (a0, *v0), (a1, *v1) in zip(rows, rows[1:]):
        if a0 <= angle <= a1:
            w = (angle - a0) / (a1 - a0)
            return (1 - w) * v0[column] + w * v1[column]
    raise ValueError(f"{angle} is outside the recorded data")

def experiment(path, angle):
    sections = {}
    for line in path.read_text().splitlines():
        match = re.match(r'zone, t="([^"]+)"', line)
        if match:
            rows = sections[match[1]] = []
        elif line.strip() and line.strip()[0] in '-+.0123456789':
            rows.append(tuple(map(float, line.split())))
    return {trip: [interpolate(rows, angle, j) for j in (0, 1)] for trip, rows in sections.items()}

def rows_for(reference, inputs):
    lift, drag = (fmean(v[i] for v in reference.values()) for i in (0, 1))
    for path in inputs:
        r = json.loads(path.read_text())
        if abs(r['angle_deg'] - 17.13) > 1.e-6:
            raise ValueError(f"{path} has a different incidence")
        cl_error = 100 * (r['CL'] / lift - 1)
        cd_error = 100 * (r['CD'] / drag - 1)
        yield dict(grid=r['level'], cells=r['cells'], alpha_deg=17.13, iterations=r['iterations'],
                   force_stable=r['force_stable'], residual_converged=r['native_converged'],
                   CL=r['CL'], CD=r['CD'], experimental_CL=lift, experimental_CD=drag,
                   CL_error_pct=cl_error, CD_error_pct=cd_error,
                   meets_force_and_error_criteria=bool(r['force_stable'] and abs(cl_error)<=5 and abs(cd_error)<=10),
                   pressure_CD=r['CD_pressure'], viscous_CD=r['CD_viscous'],
                   CL_final_window_range=r['CL_window_range'], CD_final_window_range=r['CD_window_range'])

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('ladson_data',type=Path)
    ap.add_argument('result',type=Path,nargs='+')
    args = ap.parse_args()
    import sys
    records = list(rows_for(experiment(args.ladson_data,17.13),args.result))
    writer = csv.DictWriter(sys.stdout,fieldnames=records[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
