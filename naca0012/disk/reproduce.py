#!/usr/bin/env python3
"""Rebuild one disk mesh or solve a selected angle from the tested inputs."""
import argparse
import os
from pathlib import Path
import platform
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def physical_affinity(n):
    """Respect process/cgroup allocation; take one logical CPU per physical core."""
    cpus = sorted(os.sched_getaffinity(0))
    groups = {}
    for cpu in cpus:
        path = Path(f"/sys/devices/system/cpu/cpu{cpu}/topology")
        try:
            key = tuple((path / f).read_text().strip() for f in ("physical_package_id", "core_id"))
        except FileNotFoundError:
            key = cpu
        groups.setdefault(key, cpu)
    if len(groups) < n:
        raise ValueError(f"{n} physical cores requested, available {len(groups)}")
    return list(groups.values())[:n]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    m = sub.add_parser(
        "mesh", help="Generate, run regular and extended checkMesh, and audit the disk boundary"
    )
    m.add_argument("level", choices=["coarse", "medium", "fine"])
    m.add_argument("case", type=Path)
    m.add_argument(
        "--prefix",
        type=Path,
        help="Tessera OpenFOAM 14 build prefix; defaults to <tessera>/build-of14",
    )
    f = sub.add_parser(
        "flow", help="Run one angle, reconstruct final fields and measure separation"
    )
    f.add_argument("mesh", type=Path)
    f.add_argument("case", type=Path)
    f.add_argument("angle", type=float)
    f.add_argument("--iterations", type=int, default=2000)
    for parser in (m, f):
        parser.add_argument("--tessera", type=Path, required=True)
        parser.add_argument("--cores", type=int, default=16)
    a = p.parse_args()
    tes = a.tessera.resolve()
    case = a.case.resolve()
    env = {**os.environ, "OMP_NUM_THREADS": str(a.cores), "OPENBLAS_NUM_THREADS": "1"}
    if platform.system() != "Linux":
        p.error("run inside Linux/WSL with OpenFOAM 14 sourced")
    if a.action == "mesh":
        from make_mesh_input import prepare

        prepare(case, a.level)
        prefix = a.prefix.resolve() if a.prefix else tes / "build-of14"
        cpus = ",".join(map(str, physical_affinity(a.cores)))
        subprocess.run(
            [
                "taskset",
                "-c",
                cpus,
                str(tes / "tests/tools/run_mesher.sh"),
                str(case),
                str(prefix),
                str(a.cores),
                "75",
                "12",
            ],
            env={**env, "LAYER_REPORT": "1", "EXTENDED": "1"},
            check=True,
        )
        subprocess.run(
            [sys.executable, "-B", str(HERE / "audit.py"), str(case), "--tessera", str(tes)],
            env=env,
            check=True,
        )
    else:
        if os.environ.get("WM_PROJECT_VERSION") != "14":
            p.error("source OpenFOAM Foundation 14 before starting the flow solver")
        subprocess.run(
            [
                sys.executable,
                "-B",
                str(HERE / "flow.py"),
                str(a.mesh.resolve()),
                str(case),
                str(a.angle),
                "--tessera",
                str(tes),
                "--ranks",
                str(a.cores),
                "--iterations",
                str(a.iterations),
            ],
            env=env,
            check=True,
        )
        subprocess.run(
            [sys.executable, "-B", str(HERE / "wall.py"), str(case), "--tessera", str(tes)],
            env=env,
            check=True,
        )


if __name__ == "__main__":
    main()
