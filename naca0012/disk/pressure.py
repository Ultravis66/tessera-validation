"""Integrate pressure drag over chord segments on both written airfoil walls."""

import math
import re

import numpy as np


def internal_pressure(path):
    with path.open("rb") as stream:
        header = stream.read(4096)
    match = re.search(rb"internalField\s+nonuniform\s+List<scalar>\s+(\d+)\s*\(", header)
    if not match or b"binary;" not in header:
        raise ValueError(f"Expected a binary nonuniform pressure field at {path}")
    dtype = (">" if b"MSB;" in header else "<") + ("f4" if b"scalar=32" in header else "f8")
    return np.memmap(path, mode="r", dtype=dtype, offset=match.end(), shape=(int(match[1]),))


def regions(case, time_name, degrees, speed, mesh_geometry, patches):
    from layer_report import polygon_geometry, read_labels
    from flow import forces

    xyz, offsets, labels = mesh_geometry
    owner = read_labels(case / "constant/polyMesh/owner")
    pressure = internal_pressure(case / time_name / "p")
    angle = math.radians(degrees)
    drag = np.array([math.cos(angle), math.sin(angle), 0.0])
    bins = {"nose": (-np.inf, 0.05), "fore": (0.05, 0.4), "mid": (0.4, 0.8), "aft": (0.8, np.inf)}
    per_patch = {}
    for patch in patches:
        if patch["name"] not in ("upper", "lower"):
            continue
        lo = patch["start"]
        hi = lo + patch["n"]
        xy, sf = polygon_geometry(xyz, offsets, labels, lo, hi, area_centres=True)
        # Both study walls have zeroGradient pressure. The patch value is
        # exactly its owner-cell value. Reference area and chord are 1.
        cp = pressure[owner[lo:hi]] / (0.5 * speed**2)
        cd = cp * (sf @ drag)
        per_patch[patch["name"]] = {
            region: float(cd[(xy[:, 0] >= begin) & (xy[:, 0] < end)].sum())
            for region, (begin, end) in bins.items()
        }
    summed = sum(sum(values.values()) for values in per_patch.values())
    endpoint = dict(forces(case, degrees))[int(time_name)][2]
    if abs(summed - endpoint) > max(1.0e-6, 1.0e-4 * abs(endpoint)):
        raise ValueError(f"Surface pressure drag {summed} does not match native forces {endpoint}")
    return {"wall_segments": per_patch, "sum_CD_pressure": summed, "native_CD_pressure": endpoint}
