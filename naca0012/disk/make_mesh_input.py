"""Expand a named level of the 25 m disk mesh family in a new case directory."""

import argparse
import gzip
import hashlib
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGEST = "454cb00e81344d00a450c583bac7c531290ab546617a38119fafc01808f02f5c"


def prepare(destination, level):
    sizes = json.loads((HERE / "levels.json").read_text())[level]
    surface = gzip.decompress((HERE / "disk.fms.gz").read_bytes())
    if hashlib.sha256(surface).hexdigest() != DIGEST:
        raise ValueError("disk.fms source checksum mismatch")
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "constant").mkdir()
    (destination / "constant/disk.fms").write_bytes(surface)
    system = destination / "system"
    system.mkdir()
    for name in ("controlDict", "fvSchemes", "fvSolution"):
        shutil.copy2(HERE / "mesh-system" / name, system / name)
    dictionary = (HERE / "mesh-system/meshDict.in").read_text()
    for name, size in sizes.items():
        dictionary = dictionary.replace(f"@{name}@", str(size))
    (system / "meshDict").write_text(dictionary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level", choices=("coarse", "medium", "fine"))
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    prepare(args.case, args.level)
