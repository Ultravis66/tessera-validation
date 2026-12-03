"""Continue a finished disk solve, retaining its original logs and parallel endpoint."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from flow import run
from wall import summarize


def continue_case(case, tessera, end):
    old = json.loads((case / "result.json").read_text())
    previous = old["iterations"]
    if end < previous + 150:
        raise ValueError("Allow at least two additional force windows")
    partitions = sorted(case.glob("processor[0-9]*"))
    if len(partitions) != old["ranks"]:
        raise ValueError("Expected all original processor directories")
    if any(not (folder / str(previous) / "U").is_file() for folder in [case, *partitions]):
        raise ValueError("Missing reconstructed or parallel endpoint")

    archive = case / f"checkpoint-{previous}"
    archive.mkdir(exist_ok=False)
    for name in (
        "log.foamRun",
        "log.reconstructPar",
        "result.json",
        "upper-shear.csv",
        "system/controlDict",
        "flow-input.json",
    ):
        path = case / name
        if path.is_file():
            shutil.copyfile(path, archive / path.name)
    for folder in [case, *partitions]:
        name = "reconstructed" if folder == case else folder.name
        shutil.copytree(folder / str(previous), archive / name, copy_function=os.link)

    control = case / "system/controlDict"
    with tempfile.TemporaryDirectory(dir=control.parent) as temp:
        updated = Path(temp) / "controlDict"
        shutil.copyfile(control, updated)
        for key, value in (("endTime", str(end)), ("stopAt", "endTime")):
            subprocess.run(
                ["foamDictionary", str(updated), "-entry", key, "-set", value], check=True
            )
        os.replace(updated, control)
    meta = json.loads((case / "flow-input.json").read_text())
    meta.update(
        max_iterations=end, restart_iteration=previous, previous_wall_seconds=old["wall_seconds"]
    )
    (case / "flow-input.json").write_text(json.dumps(meta, indent=2) + "\n")
    run(case, meta, resume=True)
    return summarize(case, tessera)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--end", type=int, required=True)
    parser.add_argument("--tessera", type=Path, required=True)
    args = parser.parse_args()
    continue_case(args.case.resolve(), args.tessera.resolve(), args.end)
