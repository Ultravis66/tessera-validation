"""Collect one family of qualified disk results without rerunning the mesher or solver."""

import argparse
import csv
import json
from pathlib import Path

# Same tripped Ladson interpolation and mean across grit datasets as the parent NACA study.
LADSON = {8: (0.8589, 0.00999), 12: (1.2546, 0.01297), 16: (1.5649, 0.02085)}
COLUMNS = (
    "level",
    "angle_deg",
    "cells",
    "iterations",
    "status",
    "CL",
    "CD",
    "CD_pressure",
    "CD_viscous",
    "CL_window_shift",
    "CD_window_shift",
    "CL_window_range",
    "CD_window_range",
    "abs_CL_error_pct",
    "abs_CD_error_pct",
    "upper_reversed_area_pct",
    "midspan_reversed_area_pct",
    "trailing_reversal_start_xc",
    "trailing_reversal_status",
    "upper_midspan_yp",
    "fore_midspan_signed_Cf",
    "max_initial_residual",
    "native_converged",
    "force_stable",
    "wall_seconds",
)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    rows = []
    for angle, (cl, cd) in LADSON.items():
        for level in ("coarse", "medium", "fine"):
            file = args.root / f"{level}-a{angle:02d}/result.json"
            if not file.is_file():
                continue
            r = json.loads(file.read_text())
            if "upper_reversed_area_pct" not in r:
                raise ValueError(f"missing surface flow measurements: {file.parent}")
            r.update(
                level=level,
                abs_CL_error_pct=100 * abs(r["CL"] / cl - 1),
                abs_CD_error_pct=100 * abs(r["CD"] / cd - 1),
                max_initial_residual=max(r["residuals"].values()),
            )
            rows.append(r)
    with args.output.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
