"""Archive the force history and endpoint surface/velocity measurements as portable files."""

import argparse
import csv
import gzip
import io
import json
from pathlib import Path
import shutil

from flow import forces


def write_gzip_csv(path, columns, rows):
    with path.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
        with io.TextIOWrapper(gz, newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(columns)
            writer.writerows(rows)


def export(case, destination):
    metadata = json.loads((case / "result.json").read_text())
    if "wake_profiles" not in metadata:
        raise ValueError(f"Run postprocessing on {case} before export")
    destination.mkdir(parents=True, exist_ok=True)
    prefix = f"{metadata['level']}-a{metadata['angle_deg']:02.0f}"
    shutil.copyfile(case / "result.json", destination / f"{prefix}.json")
    shutil.copyfile(case / "upper-shear.csv", destination / f"{prefix}-upper-shear.csv")
    goal = destination / f"{prefix}-forces.csv.gz"
    history = [
        (iteration, *coefficients)
        for iteration, coefficients in forces(case, metadata["angle_deg"])
    ]
    write_gzip_csv(goal, ("iteration", "CL", "CD", "CD_pressure", "CD_viscous"), history)
    lines = []
    latest = case / "postProcessing/wakeProfiles" / str(metadata["iterations"])
    for x in (1.1, 1.5, 2.5):
        profile = latest / f"x{round(100 * x):03d}.xy"
        for line in profile.read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                lines.append((x, *map(float, line.split())))
    write_gzip_csv(
        destination / f"{prefix}-wake.csv.gz", ("x_over_c", "y_over_c", "Ux", "Uy", "Uz"), lines
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    export(args.case, args.destination)
