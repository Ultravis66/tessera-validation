#!/usr/bin/env python3
"""Reproduce the finite-wing mesh and run its fixed-mesh angle sweep."""
import argparse
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
from statistics import fmean

HERE = Path(__file__).resolve().parent
ANGLES = (0, 4, 8, 10, 12, 16, 20, 24)
SPEED, DENSITY, AREA = 88.65, 1.225, 1.2
SURFACE = 'constant/triSurface/naca0012_wing_solid.fms'

def mesh(args):
    """Unpack the saved mesh input and run the Tessera mesher and its native checks."""
    repo = args.tessera.resolve()
    out = args.work / 'mesh'
    if out.exists():
        raise ValueError(f'{out} exists. Choose a new work directory for a fresh mesh.')
    build = (args.build or repo/'build-of14').resolve()
    runner = repo/'tests/tools/run_mesher.sh'
    if not runner.is_file() or not (build/'bin/cartesianMesh').is_file():
        raise ValueError('Provide the Tessera checkout and a compiled Foundation 14 build.')
    shutil.copytree(HERE/'mesh', out)
    surface = out/SURFACE
    packed = surface.with_suffix('.fms.gz')
    with gzip.open(packed, 'rb') as src, surface.open('wb') as dst:
        shutil.copyfileobj(src, dst)
    packed.unlink()
    if hashlib.sha256(surface.read_bytes()).hexdigest() != '3d0f23f9777b107493c35c8f2aa2d94eb445a4c8a5e002fe058e5dfa1f52f843':
        raise ValueError('The unpacked wing surface differs from the measured input.')
    subprocess.run([str(runner), str(out), str(build), str(args.cores)],
                   env={**os.environ, 'EXTENDED':'1', 'LAYER_REPORT':'1'}, check=True)
    print((out/'STATUS').read_text().strip())


def native(command, case, log):
    env = {**os.environ, 'OMP_NUM_THREADS':'1', 'OPENBLAS_NUM_THREADS':'1'}
    if os.geteuid() == 0:
        env.update(OMPI_ALLOW_RUN_AS_ROOT='1', OMPI_ALLOW_RUN_AS_ROOT_CONFIRM='1')
    path = case / log
    # Keep the native log even if the command stops during the run.
    with path.open('w') as output:
        status = subprocess.run(command, cwd=case, stdout=output, stderr=subprocess.STDOUT, env=env)
    if status.returncode:
        raise ValueError(f'{command[0]} exited with {status.returncode}, see {path}')


def point_to(link, target):
    link.symlink_to(os.path.relpath(target, link.parent), target_is_directory=True)


def settings(work, case, angle, cores, iterations):
    mesh_dir = work/'mesh/constant/polyMesh'
    if not (mesh_dir/'boundary').is_file():
        raise ValueError(f'Missing mesh at {mesh_dir}. Run the mesh command first.')
    shutil.copytree(HERE/'flow', case)
    point_to(case/'constant/polyMesh', mesh_dir)

    a = math.radians(angle)
    axis = [math.cos(a), math.sin(a), 0.0]
    u = [SPEED*v for v in axis]
    vec = '(' + ' '.join(map(str,u)) + ')'
    # The same vector initializes the field and the two freestreamVelocity entries.
    uf = case/'0/U'
    u0 = uf.read_text()
    if u0.count('(88.65 0.0 0.0)') != 3:
        raise ValueError('Unexpected velocity template')
    uf.write_text(u0.replace('(88.65 0.0 0.0)', vec))
    model = case/'system/solverSetup.json'
    cfg = json.loads(model.read_text())
    cfg['boundaries']['farfield']['velocity'] = cfg['initial']['U'] = u
    cfg['monitors'].update(dragDirection=axis,liftDirection=[-axis[1],axis[0],0.0])
    cfg['run'].update(cores=cores,iterations=iterations)
    model.write_text(json.dumps(cfg,indent=2))
    decomp = case/'system/decomposeParDict'
    decomp.write_text(decomp.read_text().replace('numberOfSubdomains 16;',f'numberOfSubdomains {cores};'))
    ctrl = case/'system/controlDict'
    ctrl.write_text(ctrl.read_text().replace('endTime           1000;',f'endTime           {iterations};'))


def require_foam():
    if os.environ.get('WM_PROJECT_VERSION') != '14':
        raise ValueError('Source the OpenFOAM Foundation 14 environment before running the solver.')


def decompose(work, cores):
    # Use the same Scotch partition for every angle. Store generated partition
    # metadata in a private mesh directory rather than altering the base mesh.
    part = work/f'decomposition-{cores}'
    marker = part/'complete'
    if marker.is_file():
        return part
    settings(work, part, 0, cores, 1000)
    mesh_link = part/'constant/polyMesh'
    target = mesh_link.resolve()
    mesh_link.unlink()
    mesh_link.mkdir()
    for name in ('points','faces','owner','neighbour','boundary'):
        (mesh_link/name).symlink_to(os.path.relpath(target/name,mesh_link))
    native(['decomposePar'],part,'log.decompose')
    marker.touch()
    return part


def coefficients(case, angle):
    data = {}
    axes = math.radians(angle)
    co,si = math.cos(axes),math.sin(axes)
    scale = .5*DENSITY*SPEED**2*AREA
    paths = sorted((case/'postProcessing/forces').glob('*/forces.dat'),key=lambda f: float(f.parent.name))
    for f in paths:
        for line in f.read_text().splitlines():
            if not line.strip() or line.startswith('#'):
                continue
            v = [float(x) for x in line.replace('(',' ').replace(')',' ').split()]
            if len(v)!=13:
                raise ValueError(f'Unexpected force-column count in {f}')
            p,visc = v[1:4],v[4:7]
            dp,dv = [(x*co+y*si)/scale for x,y,z in (p,visc)]
            lp,lv = [(-x*si+y*co)/scale for x,y,z in (p,visc)]
            data[int(v[0])] = dict(CL=lp+lv,CD=dp+dv,CDpressure=dp,CDviscous=dv)
    if not data:
        raise ValueError(f'No forces found in {case}')
    steps = sorted(data)
    last = steps[-50:]
    mean = {k:fmean(data[i][k] for i in last) for k in data[last[-1]]}
    record = dict(angle=angle,first_averaged_iteration=last[0],last_iteration=last[-1],
                  samples=len(last),**mean)
    if len(steps)>=100:
        prev = steps[-100:-50]
        limits = {'CL':max(.002,.005*abs(mean['CL'])), 'CD':max(.0001,.005*abs(mean['CD']))}
        record['force_stable'] = all(
            abs(mean[k]-fmean(data[i][k] for i in prev)) <= limit
            and max(data[i][k] for i in last)-min(data[i][k] for i in last) <= 2*limit
            for k,limit in limits.items())
    else:
        record['force_stable'] = False
    record['solver_converged'] = 'solution converged' in (case/'log.foamRun').read_text().lower()
    (case/'coefficients.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record),flush=True)


def solve(args):
    """Use one mesh and one decomposition for all requested angles."""
    require_foam()
    if args.iterations < 1 or len(set(args.angles)) != len(args.angles):
        raise ValueError('Use a positive iteration count and distinct angles.')
    part = decompose(args.work, args.cores) if args.cores>1 else None
    for angle in args.angles:
        case = args.work/f'a{angle:02d}'
        settings(args.work,case,angle,args.cores,args.iterations)
        cmd = ['foamRun','-solver','incompressibleFluid']
        if part:
            for i in range(args.cores):
                dest = case/f'processor{i}/constant'
                dest.mkdir(parents=True)
                point_to(dest/'polyMesh',part/f'processor{i}/constant/polyMesh')
            native(['decomposePar','-fields'],case,'log.decompose')
            cmd = ['mpirun','--bind-to','core','--map-by','core','-np',str(args.cores),*cmd,'-parallel']
        native(cmd,case,'log.foamRun')
        coefficients(case,angle)


def continuation(args):
    """Continue the 20-degree, 1000-iteration case to iteration 1600."""
    require_foam()
    orig = args.work/'a20'
    cfg = json.loads((orig/'system/solverSetup.json').read_text())
    cores = cfg['run']['cores']
    checkpoint = '1000'
    subdirs = [Path(f'processor{i}') for i in range(cores)] if cores>1 else [Path('.')]
    if not all((orig/d/checkpoint/'U').is_file() for d in subdirs):
        raise ValueError('The 20-degree run must have a retained iteration-1000 checkpoint.')
    out = args.work/'continuation-a20-1600'
    settings(args.work,out,20,cores,1600)
    for d in subdirs:
        if cores>1:
            dest = out/d/'constant'
            dest.mkdir(parents=True)
            point_to(dest/'polyMesh',(orig/d/'constant/polyMesh').resolve())
        shutil.copytree(orig/d/checkpoint,out/d/checkpoint)
    cmd = ['foamRun','-solver','incompressibleFluid']
    if cores>1:
        cmd = ['mpirun','--bind-to','core','--map-by','core','-np',str(cores),*cmd,'-parallel']
    native(cmd,out,'log.foamRun')
    coefficients(out,20)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(required=True)
    m = sub.add_parser('mesh',help=mesh.__doc__)
    m.add_argument('work',type=Path)
    m.add_argument('--tessera',required=True,type=Path,help='compiled Tessera checkout')
    m.add_argument('--build',type=Path,help='custom Tessera build prefix')
    m.add_argument('--cores',type=int,default=16)
    m.set_defaults(action=mesh)
    s = sub.add_parser('solve',help=solve.__doc__)
    s.add_argument('work',type=Path)
    s.add_argument('--angles',nargs='+',choices=ANGLES,type=int,default=ANGLES)
    s.add_argument('--cores',type=int,default=16)
    s.add_argument('--iterations',type=int,default=1000)
    s.set_defaults(action=solve)
    c = sub.add_parser('continue20',help=continuation.__doc__)
    c.add_argument('work',type=Path)
    c.set_defaults(action=continuation)
    args = cli.parse_args()
    args.work = args.work.resolve()
    if getattr(args,'cores',1)<1:
        cli.error('--cores must be positive')
    try:
        args.action(args)
    except (ValueError, OSError) as err:
        cli.exit(1, str(err)+'\n')

if __name__=='__main__':
    main()
