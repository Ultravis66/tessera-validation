#!/usr/bin/env python3
"""Plot paired cell-centred OpenFOAM midspan cuts for the finite NACA 0012 (c=1 m)."""
import argparse
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.path import Path as PolygonPath
from matplotlib.colors import Normalize, TwoSlopeNorm
from matplotlib.ticker import MultipleLocator
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy

X = (-.18, 1.50)
Y = (-.24, .43)
BLUE = "#162b3a"
REVERSE = "#ff7a51"


def read_cut(path):
    reader = vtk.vtkPolyDataReader()
    reader.SetFileName(str(path))
    reader.ReadAllFieldsOn()
    reader.ReadAllScalarsOn()
    reader.ReadAllVectorsOn()
    reader.Update()
    data = reader.GetOutput()
    if not data.GetCellData().HasArray("U") or not data.GetCellData().HasArray("p"):
        raise ValueError(f"{path} requires cell fields U and p")
    if max(abs(value) for value in data.GetBounds()[4:]) > 1.e-6:
        raise ValueError("Expected a z=0 midspan cut")
    return data


def render(axes, path, angle, iteration, label_text, speed, speed_norm, cp_norm):
    data = read_cut(path)
    pts=vtk_to_numpy(data.GetPoints().GetData())[:, :2]
    polys=data.GetPolys()
    off=vtk_to_numpy(polys.GetOffsetsArray())
    vertices=vtk_to_numpy(polys.GetConnectivityArray())
    uv=vtk_to_numpy(data.GetCellData().GetArray("U"))
    cp=2 * vtk_to_numpy(data.GetCellData().GetArray("p")) / speed**2
    mag=np.linalg.norm(uv,axis=1)/speed
    outlines=[]
    indices=[]
    for i in range(data.GetNumberOfCells()):
        xy=pts[vertices[off[i]:off[i+1]]]
        lo,hi=xy.min(axis=0),xy.max(axis=0)
        if lo[0] < X[1] and hi[0] > X[0] and lo[1] < Y[1] and hi[1] > Y[0]:
            indices.append(i)
            outlines.append(xy)
    which=np.asarray(indices)
    for ax, values, cmap, norm in zip(axes, (mag, cp), ("viridis", "RdBu_r"), (speed_norm, cp_norm)):
        # Draw each actual cut polygon. Tessellating concave polyhedra a second time
        # can drop valid parts of their cross-section with some VTK triangle filters.
        colours=PolyCollection(outlines,array=values[which],cmap=cmap,norm=norm,
                               edgecolors="none",antialiaseds=False,rasterized=True)
        ax.add_collection(colours)
        ax.set(xlim=X, ylim=Y, aspect="equal", facecolor="#fcfcfa")
        ax.tick_params(labelsize=8, colors=BLUE, length=3)
        ax.xaxis.set_major_locator(MultipleLocator(.25))
        ax.yaxis.set_major_locator(MultipleLocator(.2))
        ax.spines[:].set_edgecolor("#9dafb3")

    edges = vtk.vtkFeatureEdges()
    edges.SetInputData(data)
    edges.BoundaryEdgesOn()
    edges.FeatureEdgesOff()
    edges.ManifoldEdgesOff()
    edges.NonManifoldEdgesOff()
    edges.Update()
    boundary = edges.GetOutput()
    lines = vtk_to_numpy(boundary.GetLines().GetConnectivityArray()).reshape(-1, 2)
    wall = vtk_to_numpy(boundary.GetPoints().GetData())[lines, :2]
    for ax in axes:
        ax.add_collection(LineCollection(wall, colors=BLUE, linewidths=.55))
        ax.text(.32,0,"NACA 0012",fontsize=8,color=BLUE,ha="center",va="center")

    # Sample only fluid polygons; the unstructured cut is never re-triangulated across holes.
    x = np.linspace(*X, 510)
    y = np.linspace(*Y, 205)
    pixel = np.full((len(y),len(x)), -1)
    for i,xy in zip(indices,outlines):
        lo,hi=xy.min(axis=0),xy.max(axis=0)
        ix0,ix1=np.searchsorted(x,[lo[0],hi[0]])
        iy0,iy1=np.searchsorted(y,[lo[1],hi[1]])
        if ix0==ix1 or iy0==iy1:
            continue
        xx,yy=np.meshgrid(x[ix0:ix1],y[iy0:iy1])
        inside=PolygonPath(xy).contains_points(np.column_stack((xx.ravel(),yy.ravel()))).reshape(xx.shape)
        pixel[iy0:iy1,ix0:ix1][inside]=i
    valid = pixel >= 0
    if valid[np.argmin(abs(y)), np.argmin(abs(x-.3))] or not valid[0,0] or not valid[-1,-1]:
        raise ValueError("Expected a solid wing interior and fluid at the frame corners")
    from scipy.ndimage import label
    if label(~valid)[1] != 1:
        raise ValueError("The drawing window must contain one blank wing and no other holes")
    velocity = uv[pixel]
    u = np.ma.masked_where(~valid, velocity[:,:,0])
    v = np.ma.masked_where(~valid, velocity[:,:,1])
    a = np.radians(angle)
    along = (u*np.cos(a) + v*np.sin(a))/speed
    axes[0].streamplot(x, y, u, v, color="#fafbfa", density=(1.12, .8),
                       linewidth=.42, arrowsize=.52, minlength=.12, zorder=3)
    if along.min() < 0 < along.max():
        axes[0].contour(x,y,along,levels=[0],colors=[REVERSE],linewidths=1.15,zorder=4)
    axes[0].set_title(f"{angle:g}°   ·   {label_text}   ·   iteration {iteration}", loc="left",
                      size=11, color=BLUE, pad=6)
    axes[0].tick_params(labelbottom=False)
    axes[1].set_xlabel("x/c", size=9, labelpad=1)
    return {"angle_deg":angle, "description":label_text, "steady_iteration":iteration, "slice_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
            "cut_polygons":data.GetNumberOfCells(),"fluid_fraction_in_frame":round(float(valid.mean()),6),
            "speed_ratio_range_in_frame":[float(mag[which].min()),float(mag[which].max())],
            "Cp_range_in_frame":[float(cp[which].min()),float(cp[which].max())],
            "minimum_streamwise_velocity_ratio_in_sample":float(along.min())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case", nargs=3, action="append", metavar=("VTK","ANGLE","ITERATION"), required=True)
    p.add_argument("--label",action="append",required=True,help="Short flow description in column order")
    p.add_argument("--speed", type=float, default=88.65)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--speed-max", type=float, default=2.2)
    p.add_argument("--cp-min", type=float, default=-4.)
    args = p.parse_args()
    if len(args.case)!=2 or len(args.label)!=2 or args.speed<=0:
        p.error("Specify two --case triplets, two labels and a positive inflow speed")
    speed_norm=Normalize(0, args.speed_max)
    cp_norm=TwoSlopeNorm(vmin=args.cp_min,vcenter=0.,vmax=1.1)
    fig,ax=plt.subplots(2,2,figsize=(13.2,6.45), dpi=170)
    fig.subplots_adjust(left=.06,right=.88,top=.81,bottom=.13,wspace=.06,hspace=.29)
    fig.suptitle("Midspan flow over the finite NACA 0012 wing", x=.06,y=.965,ha="left",
                 fontsize=20,fontweight="bold",color=BLUE)
    fig.text(.06,.883,"OpenFOAM 14   ·   steady SST   ·   Re = 6.0 million   ·   aspect ratio 1.2   ·   z/b = 0",
             color="#3c5469",fontsize=11)
    reports=[]
    for j,(path,angle,step) in enumerate(args.case):
        reports.append(render(ax[:,j],Path(path),float(angle),step,args.label[j],args.speed,speed_norm,cp_norm))
    for i in (0,1):
        ax[i,0].set_ylabel("y/c",fontsize=9)
        ax[i,1].tick_params(labelleft=False)
    for a,norm,cmap,title,ticks,ext in (
            (ax[0,1],speed_norm,"viridis","Speed\n|U| / U∞",None,"max"),
            (ax[1,1],cp_norm,"RdBu_r","Pressure\n$C_p$",[args.cp_min,-1,0,1],"both")):
        pos=a.get_position()
        cax=fig.add_axes([.904,pos.y0,.013,pos.height])
        bar=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),cax=cax,ticks=ticks,extend=ext)
        cax.set_title(title,fontsize=10,pad=8,color=BLUE)
        bar.ax.tick_params(labelsize=8)
    fig.text(.06,.034,"White lines follow the in-plane velocity. Orange bounds flow directed against the freestream.",
             size=9,color="#3c5469")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(args.output,facecolor="white")
    args.output.with_suffix(".json").write_text(json.dumps({"U_inf_m_s":args.speed,"gauge_p_inf_m2_s2":0,
        "x_over_c":X,"y_over_c":Y,"z_m":0,"speed_colour_range":[0,args.speed_max],
        "Cp_colour_range":[args.cp_min,1.1],"panels":reports}, indent=2)+"\n")
    plt.close(fig)


if __name__=="__main__":
    main()
