"""Check the actual written disk patches, symmetry footprints and physical zone sizing."""

import argparse
import json
from pathlib import Path
import re
import sys

import numpy as np
from shapely.geometry import LineString
from shapely.ops import polygonize


def projected_domain(points, offsets, labels):
    """Build the polygon bounded by the patch's exterior and airfoil rims."""
    nxt = np.arange(len(labels)) + 1
    nxt[offsets[1:] - 1] = offsets[:-1]
    edges = np.sort(np.stack((labels, labels[nxt]), axis=1), axis=1)
    edge, counts = np.unique(edges, axis=0, return_counts=True)
    if (counts > 2).any():
        raise ValueError("non-manifold symmetry patch")
    rims = edge[counts == 1]
    vertex, degree = np.unique(rims, return_counts=True)
    if np.any(degree != 2):
        raise ValueError("open or branching planar rim")
    polys = list(polygonize(LineString(x) for x in points[rims, :2]))
    # The intended disk has an outer circle and a single interior airfoil.
    domain = max(polys, key=lambda poly: poly.area)
    if len(polys) != 2 or len(domain.interiors) != 1:
        raise ValueError(
            f"unexpected disk or airfoil footprint, polygons={len(polys)}, holes={len(domain.interiors)}"
        )
    return domain


def evaluate(case, tessera):
    sys.path.insert(0, str(tessera / "tools/summary"))
    from boundary_audit import load_surface
    from layer_report import polygon_geometry, read_patches
    from surface_fidelity import read_list, read_faces_flat

    names, src, tris, regions = load_surface(case / "constant/disk.fms")
    pm = case / "constant/polyMesh"
    xyz = read_list(pm / "points", "points")
    off, ids = read_faces_flat(pm / "faces")
    patches = read_patches(pm / "boundary")
    expected = {
        "upper": "wall",
        "lower": "wall",
        "Symmetry": "symmetryPlane",
        "Symmetry1": "symmetryPlane",
        "FarField": "patch",
    }
    if {p["name"]: p["type"] for p in patches} != expected:
        raise ValueError(f"unexpected patch names/types: {patches}")
    out = {}
    failures = []
    sidepoints = []
    for p in patches:
        name = p["name"]
        start = p["start"]
        end = start + p["n"]
        if start == end:
            raise ValueError(f"empty patch: {name}")
        tri = tris[regions == names.index(name)]
        refArea = (
            0.5
            * np.linalg.norm(
                np.cross(src[tri[:, 1]] - src[tri[:, 0]], src[tri[:, 2]] - src[tri[:, 0]]), axis=1
            ).sum()
        )
        centers, area = polygon_geometry(xyz, off, ids, start, end, area_centres=True)
        a = np.linalg.norm(area, axis=1)
        verts = ids[off[start] : off[end]]
        r = out[name] = {
            "faces": int(end - start),
            "area_m2": float(a.sum()),
            "source_area_m2": float(refArea),
            "area_error_pct": float(100 * (a.sum() / refArea - 1)),
        }
        if name.startswith("Symmetry"):
            z = -0.5 if name == "Symmetry" else 0.5
            sidepoints.append(np.unique(verts))
            r["plane_error_m"] = float(np.max(np.abs(xyz[verts, 2] - z)))
            surface = projected_domain(src, np.arange(0, 3 * len(tri) + 1, 3), tri.ravel())
            written = projected_domain(xyz, off[start : end + 1] - off[start], verts)
            r["missing_pct"] = 100 * surface.difference(written).area / surface.area
            r["excess_pct"] = 100 * written.difference(surface).area / surface.area
            r["overlap_pct"] = 100 * abs(written.area - a.sum()) / surface.area
            r["rim_hausdorff_m"] = surface.boundary.hausdorff_distance(written.boundary)
            if (
                r["plane_error_m"] > 1e-7
                or max(r[k] for k in ["missing_pct", "excess_pct", "overlap_pct"]) > 0.05
            ):
                failures.append(f"{name} plane or projected footprint")
        elif name == "FarField":
            rr = np.linalg.norm(xyz[np.unique(verts), :2] - [1.0, 0.0], axis=1)
            r["minimum_radius_m"] = float(rr.min())
            r["maximum_radius_m"] = float(rr.max())
            if abs(r["area_error_pct"]) > 0.1 or np.max(np.abs(rr - 25)) > 0.05:
                failures.append("outer cylinder radius or area")
        else:
            for region, mask in {
                "nose": centers[:, 0] <= 0.035,
                "midchord": (centers[:, 0] >= 0.2) & (centers[:, 0] < 0.6),
                "aft": centers[:, 0] >= 0.7,
            }.items():
                r[f"{region}_median_sqrt_area_mm"] = float(1000 * np.median(np.sqrt(a[mask])))
        if abs(r["area_error_pct"]) > 2:
            failures.append(f"{name} area")
    shared = len(np.intersect1d(*sidepoints))
    if shared:
        failures.append("opposite planes share mesh points")
    txt = (case / "STATUS").read_text()
    hit = re.search(r"^PASS cells=(\d+)", txt)
    if not hit:
        failures.append("regular checkMesh")
    result = {
        "cells": int(hit[1]) if hit else None,
        "status": txt.strip(),
        "shared_symmetry_points": shared,
        "patches": out,
        "failures": failures,
        "passed": not failures,
    }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--tessera", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(args.case, args.tessera.resolve())
    (args.case / "disk-audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["status"], result["failures"])
    sys.exit(0 if result["passed"] else 1)
