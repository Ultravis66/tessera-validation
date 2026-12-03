#!/usr/bin/env python3
"""Compare the same native off-wall Q contour at three interior span stations."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
import vtk
from vtk.util.numpy_support import vtk_to_numpy
sys.path.insert(0,str(Path(__file__).resolve().parents[2] / "finite_wing/vortices"))
from render import polydata


def section(data, z, spacing):
    plane=vtk.vtkPlane()
    plane.SetOrigin(0., 0., z)
    plane.SetNormal(0., 0., 1.)
    cutter=vtk.vtkCutter()
    cutter.SetInputData(data)
    cutter.SetCutFunction(plane)
    cutter.Update()
    lines=cutter.GetOutput()
    if lines.GetNumberOfLines()==0:
        raise ValueError(f"No off-wall Q curves at z = {z:g} m")
    pts=vtk_to_numpy(lines.GetPoints().GetData())[:, :2]
    polys=lines.GetLines()
    off=vtk_to_numpy(polys.GetOffsetsArray())
    ids=vtk_to_numpy(polys.GetConnectivityArray())
    segments=np.vstack([np.column_stack((ids[a:b-1],ids[a+1:b])) for a,b in zip(off[:-1],off[1:])])
    ends=pts[segments]
    lengths=np.linalg.norm(ends[:,1]-ends[:,0],axis=1)
    samples=[]
    weights=[]
    for (a,b),length in zip(ends,lengths):
        if length<=0: continue
        count=max(1,int(np.ceil(length/spacing)))
        f=(np.arange(count)+.5)/count
        samples.append(a+(b-a)*f[:,None])
        weights.append(np.full(count,length/count))
    return np.vstack(samples),np.concatenate(weights)


def compare(a,b):
    """Symmetric length-weighted nearest-contour distances in the chord/normal plane."""
    d1=cKDTree(b[0]).query(a[0],workers=1)[0]
    d2=cKDTree(a[0]).query(b[0],workers=1)[0]
    d=np.r_[d1,d2]
    w=np.r_[a[1],b[1]]
    sort=np.argsort(d)
    cw=np.cumsum(w[sort])
    pct=lambda q:float(d[sort[np.searchsorted(cw,cw[-1]*q)]])
    return {"p50_m":pct(.5),"p95_m":pct(.95),"max_m":float(d.max())}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("surface",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    spacing=.001
    data=polydata(args.surface)
    sampled={z:section(data,z,spacing) for z in (-.25,0.,.25)}
    results={"sample_spacing_max_m":spacing,
             "curve_length_m":{str(z):float(s[1].sum()) for z,s in sampled.items()},
             "paired_projected_distance":{f"{a:g}_vs_{b:g}":compare(sampled[a],sampled[b])
                 for a,b in ((-.25,0.),(0.,.25),(-.25,.25))}}
    args.output.write_text(json.dumps(results,indent=2)+"\n")

if __name__=="__main__":
    main()
