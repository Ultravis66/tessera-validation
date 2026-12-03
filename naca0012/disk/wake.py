"""Quantify wake velocity deficits in the prescribed inner and outer wake boxes."""

import math
from pathlib import Path

import numpy as np


def summarize(case: Path, iteration: int, speed: float, degrees: float):
    folder = case / "postProcessing" / "wakeProfiles" / str(iteration)
    angle = math.radians(degrees)
    downstream = np.array([math.cos(angle), math.sin(angle), 0.0])
    results = {}
    for station, x in (("x110", 1.1), ("x150", 1.5), ("x250", 2.5)):
        files = list(folder.glob(f"{station}.*")) or list(folder.glob(f"{station}_U.*"))
        if len(files) != 1:
            raise ValueError(f"Expected one wake velocity profile at {station} in {folder}")
        data = np.loadtxt(files[0])
        if data.shape != (461, 4) or not np.allclose(data[:, 0], np.linspace(-0.30, 0.85, 461)):
            raise ValueError(f"Incomplete vertical wake sample in {files[0]}")
        y = data[:, 0]
        fraction = 1.0 - data[:, 1:] @ downstream / speed
        strong = fraction >= 0.10
        inner = (x >= 0.97) & (x <= 2.13) & (y >= -0.01) & (y <= 0.15)
        outer = (x >= 0.4) & (x <= 3.8) & (y >= -0.12) & (y <= 0.76)
        weights = np.maximum(fraction, 0.0)
        results[station] = {
            "x_over_c": x,
            "span_z_over_c": 0.0123,
            "maximum_deficit": float(fraction.max()),
            "maximum_deficit_y_over_c": float(y[fraction.argmax()]),
            "strong_deficit_samples": int(strong.sum()),
            "strong_deficit_y_min": float(y[strong].min()) if strong.any() else None,
            "strong_deficit_y_max": float(y[strong].max()) if strong.any() else None,
            "fraction_strong_samples_in_inner_box": (
                float(inner[strong].mean()) if strong.any() else None
            ),
            "fraction_strong_samples_in_outer_box": (
                float(outer[strong].mean()) if strong.any() else None
            ),
            "positive_deficit_integral_c": float(np.trapz(weights, y)),
            "sample_touches_limit": bool(strong[0] or strong[-1]),
        }
    return results
