"""Write and run steady SST on a disk mesh with a rotated farfield velocity."""

import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from statistics import fmean

SPEED = 6e6 * 1.81e-5 / 1.225
DYNAMIC_FORCE = 0.5 * 1.225 * SPEED**2  # 1 m chord × 1 m simulated span


def prepare(mesh, case, angle, tessera, ranks, max_iterations):
    sys.path.insert(0, str(tessera / "tools/solver"))
    import setup

    audit = json.loads((mesh / "disk-audit.json").read_text())
    if not audit["passed"]:
        raise ValueError("disk mesh failed boundary qualification")
    case.mkdir(parents=True, exist_ok=False)
    (case / "constant").mkdir()
    # decomposePar writes cellProc into its mesh directory. Give every solve
    # its own directory, sharing only the five immutable topology/point files.
    pm = case / "constant/polyMesh"
    pm.mkdir()
    for name in ("points", "faces", "owner", "neighbour", "boundary"):
        (pm / name).symlink_to(mesh / "constant/polyMesh" / name)
    cfg = setup.defaults(case)
    a = math.radians(angle)
    co, si = math.cos(a), math.sin(a)
    vec = [SPEED * co, SPEED * si, 0.0]
    cfg["boundaries"] = {
        "upper": {"role": "wall"},
        "lower": {"role": "wall"},
        "Symmetry": {"role": "symmetry"},
        "Symmetry1": {"role": "symmetry"},
        "FarField": {
            "role": "farField",
            "velocity": vec,
            "p": 0.0,
            "intensity": 0.001,
            "viscosityRatio": 5.0,
        },
    }
    cfg["physics"].update(
        flow="incompressible", time="steady", turbulence="kOmegaSST", mu=1.81e-5, rho=1.225
    )
    cfg["initial"].update(U=vec, intensity=0.05, viscosityRatio=10.0)
    cfg["run"].update(
        cores=ranks, iterations=max_iterations, writeEvery=100, keepLast=2, writeFormat="binary"
    )
    cfg["numerics"].update(
        accuracy="balanced",
        pressureGradient="gaussLinear",
        nonOrthCorrectors=2,
        residualTarget=1e-5,
        relaxP=0.3,
        relaxU=0.7,
        relaxTurbulence=0.7,
    )
    cfg["monitors"].update(
        referenceArea=1.0,
        referenceLength=1.0,
        dragDirection=[co, si, 0.0],
        liftDirection=[-si, co, 0.0],
        forcePatches=["upper", "lower"],
        yPlus=True,
    )
    files = setup.generate(case, cfg)
    files["system/fvSchemes"] = files["system/fvSchemes"].replace(
        "limited corrected 0.5", "limited corrected 0.33"
    )
    for name in tuple(files):
        if name.startswith("0/"):
            # The supplied topology uses Foundation's planar constraint on both sides.
            files[name] = re.sub(r"(\btype\s+)symmetry;", r"\1symmetryPlane;", files[name])
    shear = 'wallShearStress { type wallShearStress; libs ("libfieldFunctionObjects.so"); patches (upper lower); executeControl writeTime; writeControl writeTime; }'
    wake = Path(__file__).with_name("wakeSets").read_text()
    files["system/controlDict"] = files["system/controlDict"].replace(
        "functions\n{", "functions\n{\n    " + shear + "\n" + wake, 1
    )
    if shear not in files["system/controlDict"]:
        raise ValueError("unexpected Tessera controlDict format")
    for name, data in files.items():
        path = case / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(data)
    (case / "system/solverSetup.json").write_text(json.dumps(cfg, indent=2) + "\n")
    meta = {
        "angle_deg": angle,
        "level": mesh.name.removeprefix("grid-"),
        "cells": audit["cells"],
        "speed_m_s": SPEED,
        "max_iterations": max_iterations,
        "ranks": ranks,
    }
    (case / "flow-input.json").write_text(json.dumps(meta, indent=2) + "\n")
    return meta


def forces(case, angle):
    co = math.cos(math.radians(angle))
    si = math.sin(math.radians(angle))
    out = {}
    for path in sorted(
        (case / "postProcessing/forces").glob("*/forces.dat"), key=lambda p: float(p.parent.name)
    ):
        for line in path.read_text().splitlines():
            if not line or line.startswith("#"):
                continue
            try:
                vals = list(map(float, line.replace("(", " ").replace(")", " ").split()))
            except ValueError:
                continue
            if len(vals) != 13:
                continue
            _, px, py, _, vx, vy, _ = vals[:7]
            dp = (co * px + si * py) / DYNAMIC_FORCE
            dv = (co * vx + si * vy) / DYNAMIC_FORCE
            lift = (-si * (px + vx) + co * (py + vy)) / DYNAMIC_FORCE
            out[int(vals[0])] = (lift, dp + dv, dp, dv)
    return sorted(out.items())


def measure(case, meta):
    data = forces(case, meta["angle_deg"])
    if len(data) < 2:
        return {}
    last = data[-75:]
    prev = data[-150:-75]
    means = [fmean(x[1][i] for x in last) for i in range(4)]
    result = dict(zip(("CL", "CD", "CD_pressure", "CD_viscous"), means))
    stable = len(prev) == 75
    for i, key in enumerate(("CL", "CD")):
        limit = max((0.0005, 0.000025)[i], 0.0025 * abs(means[i]))
        spread = max(row[i] for _, row in last) - min(row[i] for _, row in last)
        drift = abs(means[i] - fmean(row[i] for _, row in prev)) if prev else None
        result[key + "_window_shift"] = drift
        result[key + "_window_range"] = spread
        stable = stable and drift <= limit and spread <= 2 * limit
    log = (case / "log.foamRun").read_text(errors="replace")
    records = re.split(r"^Time = (\d+)s?\s*$", log, flags=re.M)
    residuals = {}
    for j in range(len(records) - 2, 0, -2):
        if "ExecutionTime" not in records[j + 1]:
            continue
        for k, v in re.findall(r"Solving for (\w+), Initial residual = (\S+?),", records[j + 1]):
            residuals.setdefault(k, float(v))
        break
    result.update(
        iterations=data[-1][0],
        force_stable=bool(stable),
        residuals=residuals,
        native_converged="solution converged in" in log,
        wall_seconds=(
            float(re.findall(r"ClockTime = ([\d.]+)", log)[-1]) if "ClockTime = " in log else 0.0
        ),
    )
    return result


def command(cmd, case, name, env):
    with (case / name).open("w") as log:
        subprocess.run(cmd, cwd=case, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)


def run(case, meta, resume=False):
    env = dict(
        os.environ,
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
        OMPI_ALLOW_RUN_AS_ROOT="1",
        OMPI_ALLOW_RUN_AS_ROOT_CONFIRM="1",
    )
    if not resume:
        command(["decomposePar"], case, "log.decomposePar", env)
    mpi = [
        "mpirun",
        "--bind-to",
        "core",
        "--map-by",
        "core",
        "-np",
        str(meta["ranks"]),
        "foamRun",
        "-solver",
        "incompressibleFluid",
        "-parallel",
    ]
    last_check = 0
    stable_since = None
    stop_requested = False
    with (case / "log.foamRun").open("w") as log:
        proc = subprocess.Popen(mpi, cwd=case, env=env, stdout=log, stderr=subprocess.STDOUT)
        while proc.poll() is None:
            time.sleep(10)
            r = measure(case, meta)
            if not r or r["iterations"] < last_check + 15:
                continue
            last_check = r["iterations"]
            if last_check >= 30 and (
                not all(math.isfinite(r[k]) for k in ("CL", "CD"))
                or max(abs(r["CL"]), abs(r["CD"])) > 100
            ):
                proc.terminate()
                proc.wait(timeout=60)
                raise RuntimeError("Diverged force history; retained solver log and checkpoints")
            rmax = max(r["residuals"].values(), default=1.0)
            if (
                last_check >= 300
                and r["force_stable"]
                and len(r["residuals"]) == 6
                and rmax <= 1.0e-4
            ):
                if stable_since is None:
                    stable_since = last_check
                if last_check - stable_since >= 75 and not stop_requested and proc.poll() is None:
                    subprocess.run(
                        [
                            "foamDictionary",
                            "system/controlDict",
                            "-entry",
                            "stopAt",
                            "-set",
                            "writeNow",
                        ],
                        cwd=case,
                        env=env,
                        check=True,
                        stdout=subprocess.DEVNULL,
                    )
                    stop_requested = True
            else:
                stable_since = None
            (case / "live.json").write_text(json.dumps(r, indent=2) + "\n")
        if proc.returncode:
            raise RuntimeError(f"foamRun exited {proc.returncode}")
    result = {**meta, **measure(case, meta), "force_stop_requested": stop_requested}
    if resume:
        result["continuation_wall_seconds"] = result["wall_seconds"]
        result["wall_seconds"] += meta["previous_wall_seconds"]
    result["status"] = (
        "converged"
        if result["force_stable"] and result["native_converged"]
        else "force-stable only" if result["force_stable"] else "unsettled"
    )
    (case / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    command(["reconstructPar", "-latestTime"], case, "log.reconstructPar", env)
    print(case.name, result["status"], result["iterations"], result["CL"], result["CD"])


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("mesh", type=Path)
    arg.add_argument("case", type=Path)
    arg.add_argument("angle", type=float)
    arg.add_argument("--tessera", type=Path, required=True)
    arg.add_argument("--ranks", type=int, default=16)
    arg.add_argument("--iterations", type=int, default=2000)
    ns = arg.parse_args()
    meta = prepare(
        ns.mesh.resolve(),
        ns.case.resolve(),
        ns.angle,
        ns.tessera.resolve(),
        ns.ranks,
        ns.iterations,
    )
    run(ns.case.resolve(), meta)
