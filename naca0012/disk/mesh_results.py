"""Summarize native regular and extended checks and the independent disk audit."""

import argparse
import json
from pathlib import Path


def summarize(directory):
    native = json.loads((directory / "run_summary.json").read_text())
    audit = json.loads((directory / "disk-audit.json").read_text())
    regular = native["checkMesh"]["regular"]
    extended = native["checkMesh"]["extended"]
    layers = native["layerReport"]
    return {
        "cells": regular["cells"],
        "meshing_seconds": native["clockTime_s"],
        "regular": regular,
        "extended": extended,
        "boundary_audit": audit,
        "layers": {
            patch: {
                key: layers[patch][key]
                for key in (
                    "sampled",
                    "layersMedian",
                    "areaWithLayersPct",
                    "areaWithAllLayersPct",
                    "firstLayer",
                    "firstLayerP5",
                    "firstLayerP95",
                    "stack",
                    "jumpToNextCell",
                )
            }
            for patch in ("upper", "lower")
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    study = {}
    for level in ("coarse", "medium", "fine"):
        study[level] = summarize(args.root / f"grid-{level}")
    args.output.write_text(json.dumps(study, indent=2) + "\n")
