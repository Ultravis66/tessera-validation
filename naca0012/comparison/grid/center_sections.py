"""Plot the written OpenFOAM disk grid cut exactly at z=0 and measure wall-normal intercepts."""

import argparse
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.ticker import MaxNLocator
import numpy as np


def read_section(path):
    """Read Foundation's ASCII 'foam' surface-format polygons, retaining shared vertices."""

    def body(name):
        lines = (path / name).read_text().splitlines()
        start = lines.index("(")
        last = len(lines) - 1 - lines[::-1].index(")")
        rows = lines[start + 1 : last]
        if name == "faces":
            rows = [
                f"{n}({labels})"
                for n, labels in re.findall(r"(\d+)\s*\(([\d\s]+)\)", "\n".join(rows))
            ]
        if len(rows) != int(lines[start - 1]):
            raise ValueError(f"Unexpected native {name} list length")
        return rows

    pts = np.array([line.strip("()").split() for line in body("points")], dtype=float)
    if abs(pts[:, 2]).max() > 1e-10:
        raise ValueError("This figure requires a native cut at z = 0 m")
    faces = []
    for row in body("faces"):
        n, labels = row.rstrip(")").split("(")
        face = list(map(int, labels.split()))
        if len(face) != int(n) or len(face) < 3:
            raise ValueError("Invalid cut polygon")
        faces.append(face)
    # Labels preserve the native contour even at nearly coincident vertices.
    edges = np.array([(a, b) for f in faces for a, b in zip(f, f[1:] + f[:1])])
    pair, inverse, incidence = np.unique(
        np.sort(edges, axis=1), axis=0, return_inverse=True, return_counts=True
    )
    edge_cells = np.full((len(pair), 2), -1, dtype=int)
    parents = np.repeat(np.arange(len(faces)), [len(f) for f in faces])[
        np.argsort(inverse, kind="stable")
    ]
    starts = np.r_[0, np.cumsum(incidence[:-1])]
    edge_cells[:, 0] = parents[starts]
    shared = incidence == 2
    edge_cells[shared, 1] = parents[starts[shared] + 1]
    if incidence.max() > 2:
        raise ValueError("Non-manifold cut")
    segments = pts[pair, :2]
    c = segments.mean(axis=1)
    wall = np.flatnonzero(
        (incidence == 1) & (np.abs(c[:, 0] - 0.5) < 0.65) & (np.abs(c[:, 1]) < 0.25)
    )
    if not len(wall):
        raise ValueError("Airfoil contour is missing from the native cut")
    return segments, wall, len(faces), pair, edge_cells


def cross(u, v):
    return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]


def normal_probe(segments, wall, labels, cells, x, upper):
    """Measure consecutive intersections of the wall-normal ray with actual cut-face edges."""
    centres = segments[wall].mean(axis=1)
    side = wall[(centres[:, 1] > 0) == upper]
    # Prefer an edge of measurable length if the cut passes through near-coincident vertices.
    side = side[np.linalg.norm(segments[side, 1] - segments[side, 0], axis=1) > 1e-8]
    entry = side[np.argmin(abs(segments[side, :, 0].mean(axis=1) - x))]
    a, b = segments[entry]
    origin = (a + b) / 2
    tangent = (b - a) / np.linalg.norm(b - a)
    normal = np.array([-tangent[1], tangent[0]])
    if (normal[1] > 0) != upper:
        normal = -normal
    length = 0.025
    bounds = np.sort([origin, origin + normal * length], axis=0)
    indices = np.flatnonzero(
        np.all(
            (segments.max(axis=1) >= bounds[0] - 1e-9)
            & (segments.min(axis=1) <= bounds[1] + 1e-9),
            axis=1,
        )
    )
    local = segments[indices]
    delta = local[:, 1] - local[:, 0]
    den = cross(normal, delta)
    keep = abs(den) > 1e-15
    indices, delta, den, rel = (
        indices[keep],
        delta[keep],
        den[keep],
        (local[:, 0] - origin)[keep],
    )
    distance, frac = cross(rel, delta) / den, cross(rel, normal) / den
    keep = (
        (distance > 1e-8) & (distance < length) & (frac >= -1e-9) & (frac <= 1 + 1e-9)
    )
    hits = sorted(
        zip(
            distance[keep],
            indices[keep],
            abs(delta[keep] @ tangent) / np.linalg.norm(delta[keep], axis=1),
        )
    )
    # One verified row lies in a single native slice polygon; entry and exit edges
    # must be disjoint and the exit edge must remain within 30 degrees of the wall.
    aligned = []
    current = cells[entry, 0]
    previous = entry
    for d, edge, alignment in hits:
        if d * 1000 - (aligned[-1] if aligned else 0) < 1e-5:
            continue
        if current not in cells[edge]:
            break
        if np.intersect1d(labels[previous], labels[edge]).size or alignment < np.cos(
            np.deg2rad(30)
        ):
            break
        aligned.append(d * 1000)
        current = next((c for c in cells[edge] if c != current), -1)
        previous = edge
        if current < 0 or len(aligned) == 14:
            break
    return {
        "wall_xy_m": origin.tolist(),
        "normal_xy": normal.tolist(),
        "first_intercept_mm": 1000 * hits[0][0] if hits else None,
        "consecutive_parallel_intercepts_mm": aligned[:14],
        "fourteenth_parallel_intercept_mm": aligned[13] if len(aligned) >= 14 else None,
    }


VIEWS = [
    ("Leading edge", (-0.011, 0.020, -0.015, 0.015)),
    ("Upper wall", (0.485, 0.515, 0.045, 0.066)),
    ("Trailing edge", (0.974, 1.005, -0.012, 0.012)),
]


def draw(ax, segments, wall, bounds, title, linewidth):
    lo = np.array([bounds[0], bounds[2]])
    hi = np.array([bounds[1], bounds[3]])
    for ls, line, color, z in [
        (segments, linewidth, "#57758b", 1),
        (wall, 1.3, "#9b3d18", 3),
    ]:
        local = ls[np.all((ls.max(axis=1) >= lo) & (ls.min(axis=1) <= hi), axis=1)]
        ax.add_collection(
            LineCollection(local, colors=color, linewidths=line, zorder=z)
        )
    ax.set(xlim=bounds[:2], ylim=bounds[2:], aspect="equal", facecolor="white")
    ax.set_title(title, loc="left", fontsize=12, weight="bold", pad=6)
    ax.set_xlabel("x/c", fontsize=9)
    ax.set_ylabel("y/c", fontsize=9)
    ax.tick_params(labelsize=8, width=0.6)
    ax.xaxis.set_major_locator(MaxNLocator(4))
    ax.yaxis.set_major_locator(MaxNLocator(4))
    for spine in ax.spines.values():
        spine.set_color("#a7b1b8")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "section", type=Path, help="native z=0 cut with foam-format points and faces"
    )
    cli.add_argument("--level", required=True, choices=("fine", "medium", "coarse"))
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    seg, wall_ids, n, labels, cells = read_section(args.section)
    wall = seg[wall_ids]
    report = {
        "level": args.level,
        "z_m": 0,
        "native_cut_polygons": n,
        "wall_segments": len(wall),
        "wall_x_bounds_m": [float(wall[:, :, 0].min()), float(wall[:, :, 0].max())],
        "normal_probes": {},
    }
    for x in (0.005, 0.015, 0.05, 0.5, 0.97):
        for side in ("upper", "lower"):
            report["normal_probes"][f"{side}_{x}"] = normal_probe(
                seg, wall_ids, labels, cells, x, side == "upper"
            )
    args.output.mkdir(parents=True, exist_ok=True)
    name = f"{args.level}-midspan"
    (args.output / (name + ".json")).write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "text.color": "#1e3444",
            "axes.labelcolor": "#334d5c",
        }
    )
    fig = plt.figure(figsize=(12, 6.6), layout="constrained", facecolor="white")
    gs = fig.add_gridspec(2, 3, height_ratios=[0.82, 1.18], hspace=0.03, wspace=0.04)
    ax = fig.add_subplot(gs[0, :])
    draw(ax, seg, wall, (-0.04, 1.055, -0.093, 0.093), "Whole section", 0.20)
    for i, (title, bounds) in enumerate(VIEWS):
        draw(fig.add_subplot(gs[1, i]), seg, wall, bounds, title, 0.47)
    fig.suptitle(
        f"NACA 0012   |   {args.level.capitalize()} disk grid at midspan (z = 0 m)",
        fontsize=18,
        weight="bold",
    )
    fig.savefig(args.output / (name + ".png"), dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    main()
