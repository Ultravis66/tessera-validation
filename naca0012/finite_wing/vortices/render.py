#!/usr/bin/env python3
"""Render a native OpenFOAM finite-wing Q surface with an opaque wall as a depth reference."""
import argparse
import hashlib
import json
import lzma
import tempfile
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy

UINF = 88.65
CHORD = 1.
CP_LIMITS = (-1.3, 0.)
LEVELS = {"q05": .5, "q2": 2., "q8": 8.}


def polydata(path):
    if path.suffix == ".xz":
        with tempfile.NamedTemporaryFile(suffix=".vtk") as tmp:
            tmp.write(lzma.decompress(path.read_bytes()))
            tmp.flush()
            return polydata(Path(tmp.name))
    reader = vtk.vtkPolyDataReader()
    reader.SetFileName(str(path))
    reader.ReadAllFieldsOn()
    reader.Update()
    data = reader.GetOutput()
    if not data.GetNumberOfCells() or not data.GetPointData().HasArray("p"):
        raise ValueError(f"{path} requires surface polygons and point pressure")
    return data


def prepare(data, opacity, palette=None, speed=UINF):
    # Use converter normals for diffuse lighting; contours keep their native vertices.
    norm = vtk.vtkPolyDataNormals()
    norm.SetInputData(data)
    norm.SplittingOff()
    norm.ConsistencyOn()
    norm.AutoOrientNormalsOff()
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(norm.GetOutputPort())
    if palette is None:
        mapper.ScalarVisibilityOff()
    else:
        pressure = data.GetPointData().GetArray("p")
        pressure.SetName("kinematic pressure")
        data.GetPointData().SetActiveScalars("kinematic pressure")
        mapper.SetLookupTable(palette)
        mapper.SetScalarRange(*(cp * .5 * speed**2 for cp in CP_LIMITS))
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    prop=actor.GetProperty()
    prop.SetOpacity(opacity)
    prop.SetColor(.77,.78,.79)
    prop.SetAmbient(.70 if palette else .38)
    prop.SetDiffuse(.30 if palette else .62)
    prop.SetSpecular(.07)
    prop.SetSpecularPower(15)
    prop.SetInterpolationToPhong()
    return actor


def rgb_view(renderer, window, position, focus, up, scale, angle):
    camera=renderer.GetActiveCamera()
    camera.SetPosition(*position)
    camera.SetFocalPoint(*focus)
    camera.SetViewUp(*up)
    camera.ParallelProjectionOn()
    camera.SetParallelScale(scale)
    renderer.ResetCameraClippingRange()
    window.Render()
    if not renderer.GetLastRenderingUsedDepthPeeling():
        raise RuntimeError("OpenGL depth peeling is required for overlap of translucent Q surfaces")
    capture=vtk.vtkWindowToImageFilter()
    capture.SetInput(window)
    capture.SetInputBufferTypeToRGB()
    capture.ReadFrontBufferOff()
    capture.Update()
    w,h,_=capture.GetOutput().GetDimensions()
    rgb=vtk_to_numpy(capture.GetOutput().GetPointData().GetScalars()).reshape(h,w,3)[::-1].copy()

    # Convert the actual freestream direction to this camera's page coordinates.
    def project(p):
        renderer.SetWorldPoint(*p,1)
        renderer.WorldToDisplay()
        return np.asarray(renderer.GetDisplayPoint()[:2])
    alpha=np.deg2rad(angle)
    vector = project(np.array(focus) + [np.cos(alpha),np.sin(alpha),0.])-project(focus)
    vector/=np.linalg.norm(vector)
    return rgb,vector


def away_from_wall(iso,wing,wall_cut):
    dist=vtk.vtkDistancePolyDataFilter()
    dist.SetInputData(0,iso)
    dist.SetInputData(1,wing)
    dist.ComputeCellCenterDistanceOff()
    dist.ComputeSecondDistanceOff()
    dist.SignedDistanceOff()
    dist.Update()
    clip=vtk.vtkClipPolyData()
    clip.SetInputData(dist.GetOutput())
    clip.SetValue(wall_cut)
    clip.Update()
    return clip.GetOutput()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    p.add_argument("--disk-case",type=Path,help="Disk case metadata with angle_deg, iteration and U_inf_m_s")
    p.add_argument("--surface",choices=list(LEVELS),default="q2")
    p.add_argument("--full",action="store_true",help="Include the wall-adjacent Q sheet")
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    root=args.directory
    disk=bool(args.disk_case)
    info=(json.loads(args.disk_case.read_text()) if disk else
          {"angle_deg":24,"iteration":1000,"U_inf_m_s":UINF})
    speed=float(info["U_inf_m_s"])
    angle=float(info["angle_deg"])
    iteration=int(info["iteration"])
    if not (0 < speed and np.isfinite(speed) and np.isfinite(angle) and iteration > 0):
        p.error("Expected finite positive speed, iteration and a finite angle")
    figure_title = ("Q over the NACA 0012 section in the symmetry disk" if disk else
             "Vortical structures over the finite NACA 0012 wing")
    geometry = "symmetry planes at z/c = ±0.5" if disk else "aspect ratio 1.2"
    packed=(root/"wing.vtk.xz").is_file()
    if packed and (args.full or args.surface != "q2"):
        p.error("Use the native raw files for alternative surface settings")
    wing_file=root/("wing.vtk.xz" if packed else "wing.vtk")
    iso_file=root/("q2_offwall.vtk.xz" if packed else (args.surface+".vtk"))
    wing=polydata(wing_file)
    iso=polydata(iso_file)
    wall_cut=0. if args.full else .01
    if wall_cut and not packed:
        iso=away_from_wall(iso,wing,wall_cut)
    cp=2*vtk_to_numpy(iso.GetPointData().GetArray("p"))/speed**2
    level=LEVELS[args.surface]
    lut=vtk.vtkLookupTable()
    colours=plt.get_cmap("viridis")
    lut.SetNumberOfTableValues(256)
    lut.SetTableRange(*(cp * .5 * speed**2 for cp in CP_LIMITS))
    for i in range(256):
        lut.SetTableValue(i,*colours(i/255))
    lut.Build()
    r=vtk.vtkRenderer()
    r.SetBackground(.978,.981,.984)
    r.AddActor(prepare(wing,1.))
    r.AddActor(prepare(iso,.48,lut,speed))
    silhouette=vtk.vtkPolyDataSilhouette()
    silhouette.SetInputData(wing)
    silhouette.SetCamera(r.GetActiveCamera())
    silhouette.SetEnableFeatureAngle(0)
    line=vtk.vtkPolyDataMapper()
    line.SetInputConnection(silhouette.GetOutputPort())
    line.ScalarVisibilityOff()
    outline=vtk.vtkActor()
    outline.SetMapper(line)
    outline.GetProperty().SetColor(.16,.21,.24)
    outline.GetProperty().SetOpacity(.60)
    outline.GetProperty().SetLineWidth(1.15)
    r.AddActor(outline)
    win=vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetAlphaBitPlanes(1)
    win.SetMultiSamples(0)
    win.SetSize(1200,920)
    win.AddRenderer(r)
    r.UseDepthPeelingOn()
    r.SetMaximumNumberOfPeels(80)
    r.SetOcclusionRatio(0.)
    fig=plt.figure(figsize=(12,6.5),dpi=170,facecolor="white")
    pos=(.69,.09,0.)
    panels=[((1.37,.99,2.65),pos,(0,1,0),.68,"Oblique view"),
            ((.69,3.6,0.),pos,(0,0,-1),.82,"Plan view")]
    if disk:
        pos=(1.06,.15,0.)
        panels=[((1.74,1.05,2.65),pos,(0,1,0),.98,"Oblique view"),
                ((1.06,3.66,0.),pos,(0,0,-1),1.01,"Plan view")]
    for i,(cam,focus,up,scale,title) in enumerate(panels):
        rgb,vector=rgb_view(r,win,cam,focus,up,scale,angle)
        ax=fig.add_axes([.045+i*.467,.198,.446,.582])
        ax.imshow(rgb)
        ax.axis("off")
        if disk and i==1:
            w,h=win.GetSize()
            for z in [-.5,.5]:
                r.SetWorldPoint(-.015,0,z,1)
                r.WorldToDisplay()
                px,py,_=r.GetDisplayPoint()
                ax.text(px/w,py/h,f"z/c = {z:+g}",transform=ax.transAxes,
                        ha="right",va="center",size=7,color="#405b6c")
        ax.set_title(title,loc="left",fontsize=11,color="#1e3545",pad=6)
        start=np.array([.075,.09]); stop=start+vector*np.array([.105,.105*1.3])
        ax.annotate("",xy=stop,xytext=start,xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>",color="#233743",lw=1.75))
        ax.text(start[0],start[1]-.038,"Freestream",transform=ax.transAxes,
                fontsize=7.7,color="#233743",ha="left",va="top")
    win.Finalize()
    fig.suptitle(figure_title,x=.045,y=.972,
                 ha="left",fontsize=19.5,color="#142b38",fontweight="bold")
    fig.text(.045,.874,f"{angle:g}° incidence  ·  steady SST iteration {iteration}  ·  Re = 6.0 million  ·  {geometry}",
             fontsize=11.2,color="#405b6c")
    cax=fig.add_axes([.065,.115,.30,.024])
    bar=fig.colorbar(plt.cm.ScalarMappable(norm=Normalize(*CP_LIMITS),cmap=colours),
                     cax=cax,orientation="horizontal",extend="both",ticks=[-1.3,-1,-.5,0])
    bar.ax.tick_params(labelsize=8)
    fig.text(.065,.153,"Pressure coefficient on the Q surface",fontsize=9.5,color="#233743")
    fig.text(.44,.135,f"Q c²/U∞² = {level:g}   ·   {level*speed**2/CHORD**2:,.0f} s⁻²",
             fontsize=11,color="#233743")
    caption = "Full Q surface shown." if args.full else "Q surface shown ≥ 0.01 chord from the wing wall."
    fig.text(.44,.086,caption,
             fontsize=8.7,color="#405b6c")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(args.output)
    plt.close(fig)
    inputs=[wing_file,iso_file]
    meta={"angle_deg":angle,"iteration":iteration,"Qstar":level,"Q_s-2":level*speed**2/CHORD**2,
          "U_inf_m_s":speed,"chord_m":CHORD,"Cp_limits":CP_LIMITS,
          "surface_Cp_percentiles_0_1_50_99_100":np.percentile(cp,[0,1,50,99,100]).tolist(),
          "wing_polygons":wing.GetNumberOfCells(),"iso_polygons":iso.GetNumberOfCells(),
          "iso_bounds_m":iso.GetBounds(),"opacity":.48,"wall_distance_cutoff_m":wall_cut,
          "input_sha256":{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs}}
    args.output.with_suffix(".json").write_text(json.dumps(meta,indent=2)+"\n")


if __name__=="__main__":
    main()
