"""Measure upper-wall shear reversal on a common 2%-chord grid and mirrored span planes."""

import argparse
import csv
import json
from pathlib import Path
import re
import sys

import numpy as np


def patch_values(path, name, count, components):
    raw = path.read_bytes()
    typ = b"vector" if components == 3 else b"scalar"
    pattern = (
        rb"\b"
        + name.encode()
        + rb"\s*\{[^}]*?value\s+nonuniform\s+List<"
        + typ
        + rb">\s+(\d+)\s*\("
    )
    m = re.search(pattern, raw)
    if not m or int(m[1]) != count:
        raise ValueError(f"{path}: missing nonuniform {name} values")
    header = raw[:750]
    dtype = np.dtype(
        (">" if b"MSB;" in header else "<") + ("f4" if b"scalar=32" in header else "f8")
    )
    if b"binary;" not in header:
        raise ValueError("wall reader expects the binary fields specified by the case")
    n = count * components
    if raw[m.end() + n * dtype.itemsize : m.end() + n * dtype.itemsize + 1] != b")":
        raise ValueError("incompatible binary field header")
    return np.frombuffer(raw, dtype, count=n, offset=m.end()).reshape(count, components)


def spanwise_reversal(centres, area, usable, reverse):
    """Use equal span stripes to expose separated pockets hidden by a band mean."""
    x = centres[usable, 0]
    z = centres[usable, 2]
    x_edges = np.linspace(0.02, 1, 50)
    z_edges = np.linspace(-0.5, 0.5, 11)
    # Tiny projection differences at the two symmetry planes are roundoff.
    z = np.clip(z, -0.5, 0.5)
    weights = area[usable]
    measured, _, _ = np.histogram2d(z, x, bins=(z_edges, x_edges), weights=weights)
    reversed_area, _, _ = np.histogram2d(
        z, x, bins=(z_edges, x_edges), weights=weights * reverse[usable]
    )
    out = []
    for i, (total, rev) in enumerate(zip(measured, reversed_area)):
        fraction = np.divide(rev, total, out=np.zeros_like(rev), where=total > 0)
        onset = None
        for j in range(len(total) - 1, -1, -1):
            if total[j] == 0 or fraction[j] < 0.5:
                break
            onset = round(float(x_edges[j]), 4)
        out.append(
            {
                "z0_over_c": round(float(z_edges[i]), 3),
                "z1_over_c": round(float(z_edges[i + 1]), 3),
                "sampled_area_m2": float(total.sum()),
                "reversed_area_m2": float(rev.sum()),
                "reversed_area_pct": (
                    float(100 * rev.sum() / total.sum()) if total.sum() > 0 else None
                ),
                "trailing_reversal_start_xc": onset,
                "unpopulated_bins": int((total == 0).sum()),
            }
        )
    return out


def summarize(case, tessera):
    sys.path.insert(0, str(tessera / "tools/summary"))
    from surface_fidelity import read_faces_flat, read_list
    from layer_report import read_patches, polygon_geometry

    pm = case / "constant/polyMesh"
    result = json.loads((case / "result.json").read_text())
    t = str(result["iterations"])
    points = read_list(pm / "points", "points")
    off, ids = read_faces_flat(pm / "faces")
    upper = next(p for p in read_patches(pm / "boundary") if p["name"] == "upper")
    cen, sf = polygon_geometry(
        points, off, ids, upper["start"], upper["start"] + upper["n"], area_centres=True
    )
    area = np.linalg.norm(sf, axis=1)
    norm = sf / area[:, None]
    tangent = np.array([1.0, 0.0, 0.0]) - norm[:, 0, None] * norm
    mag = np.linalg.norm(tangent, axis=1)
    tangent[mag > 1.0e-8] /= mag[mag > 1.0e-8, None]
    stress = patch_values(case / t / "wallShearStress", "upper", len(area), 3)
    cf = -(stress * tangent).sum(1) / (0.5 * result["speed_m_s"] ** 2)
    yp = patch_values(case / t / "yPlus", "upper", len(area), 1).ravel()
    usable = (mag > 1.0e-8) & (cen[:, 0] >= 0.02) & (cen[:, 0] <= 1.0)
    mid = usable & (abs(cen[:, 2]) <= 0.15)
    calibration = mid & (cen[:, 0] >= 0.15) & (cen[:, 0] < 0.40)
    reverse = cf < 0.0

    def average(vals, q):
        return float(np.average(vals[q], weights=area[q])) if q.any() else None

    bins = []
    for i in range(1, 50):
        sel = (
            mid
            & (cen[:, 0] >= i / 50)
            & ((cen[:, 0] < (i + 1) / 50) if i < 49 else cen[:, 0] <= 1.0)
        )
        bins.append(
            dict(
                x0=i / 50,
                x1=(i + 1) / 50,
                sampled_area_m2=float(area[sel].sum()),
                signed_Cf=average(cf, sel),
                reversed_area_fraction=average(reverse, sel),
                yPlus=average(yp, sel),
            )
        )
    with (case / "upper-shear.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=bins[0], lineterminator="\n")
        w.writeheader()
        w.writerows(bins)
    # A full end bin must be measured. Report only contiguous bins connected to the trailing edge.
    onset = None
    for b in reversed(bins):
        if b["reversed_area_fraction"] is None or b["reversed_area_fraction"] < 0.5:
            break
        onset = b["x0"]
    if any(b["reversed_area_fraction"] is None for b in bins[-5:]):
        tail_state = "missing samples"
    else:
        tail_state = "no sustained trailing reversal" if onset is None else "resolved"
    result.update(
        upper_reversed_area_pct=100 * average(reverse, usable),
        midspan_reversed_area_pct=100 * average(reverse, mid),
        trailing_reversal_start_xc=onset,
        trailing_reversal_status=tail_state,
        upper_midspan_yp=average(yp, mid),
        fore_midspan_signed_Cf=average(cf, calibration),
        minimum_bin_area_m2=min(b["sampled_area_m2"] for b in bins),
    )
    result["spanwise_upper_reversal"] = spanwise_reversal(cen, area, usable, reverse)
    from pressure import regions

    result["endpoint_pressure_drag"] = regions(
        case,
        t,
        result["angle_deg"],
        result["speed_m_s"],
        (points, off, ids),
        read_patches(pm / "boundary"),
    )
    from wake import summarize as wake_profiles

    result["wake_profiles"] = wake_profiles(
        case, result["iterations"], result["speed_m_s"], result["angle_deg"]
    )
    # Identical upperFlow box in the three mesh dictionaries.
    upper_box = (
        (cen[:, 0] >= -0.02) & (cen[:, 0] <= 1.28) & (cen[:, 1] >= -0.035) & (cen[:, 1] <= 0.135)
    )
    reversed_mid = mid & reverse
    result["reversed_midspan_wall_area_in_upper_box_pct"] = (
        100 * average(upper_box, reversed_mid) if reversed_mid.any() else None
    )
    (case / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--tessera", required=True, type=Path)
    args = parser.parse_args()
    result = summarize(args.case, args.tessera.resolve())
    print(result["status"], result["upper_reversed_area_pct"], result["trailing_reversal_start_xc"])
