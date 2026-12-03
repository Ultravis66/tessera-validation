"""Draw disk symmetry-plane faces and measure the meshes used for the grid study."""
import argparse
import json
import mmap
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
import numpy as np

LEVELS = ("coarse", "medium", "fine")
# Bounds in metres; for this one-metre chord they also give x/c and y/c.
VIEWS = {"nose": (-.022, .045, -.017, .017),
         "wake": (.94, 1.16, -.045, .065)}
PROBES = {"nose": (-.0075, -.001, -.010, .010),
          "wake": (1.08, 1.15, .020, .065),
          "outer": (-4, -2, -1, 1)}
SIZES = re.compile(rb"\)\n\n(\d+)\n\(")


def header(data, name):
    """Read the Foundation binary header plus the top-level list length."""
    h = data[:4096]
    found = re.search(rb"FoamFile\s*\{[^}]*\}", h, re.S)
    if found is None or b"binary;" not in found[0] or name not in found[0]:
        raise ValueError(f"Expected Foundation binary {name.decode()}")
    count = re.search(rb"\n(\d+)\s*\(", h[found.end():])
    if count is None:
        raise ValueError("Missing list length")
    return int(count[1]), found.end() + count.end()


class Boundary:
    """Read only the boundary tail of the Foundation binary faceList and its referenced points."""
    def __init__(self, case):
        self.case = Path(case)
        pm = self.case/"constant/polyMesh"
        blocks = re.findall(r"(\w+)\s*\{([^{}]+)\}", (pm/"boundary").read_text())
        self.patches = {name: (int(re.search(r"startFace\s+(\d+)", text)[1]),
                               int(re.search(r"nFaces\s+(\d+)", text)[1]))
                        for name, text in blocks if "startFace" in text}
        self.first = min(start for start, _ in self.patches.values())
        last = max(start + n for start, n in self.patches.values())
        count = last - self.first
        with (pm/"points").open("rb") as stream:
            n, pos = header(stream.read(4096), b"vectorField;")
            stream.seek(pos + 24 * n)
            if stream.read(1) != b")":
                raise ValueError("Expected 64-bit point coordinates")
        self.points = np.memmap(pm/"points", dtype="<f8", mode="r", offset=pos, shape=(n, 3))
        with (pm/"faces").open("rb") as stream:
            self.raw = mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)
        total, _ = header(self.raw, b"faceList;")
        if total != last or "label=64" in self.raw[:1024].decode(errors="ignore"):
            raise ValueError("Expected 32-bit Foundation faceList covering the named patches")
        # Foundation writes N, newline, then a parenthesized binary label list for
        # each face. Seek near EOF and verify *every* boundary record's end and
        # contiguity. No volume face/owner/neighbour arrays enter memory.
        window = min(len(self.raw), 32 * count + 1024)
        while True:
            self.records = np.fromiter(((m.end(),int(m[1])) for m in SIZES.finditer(
                self.raw, len(self.raw)-window)), dtype=[("pos", "<i8"), ("n", "<i4")])
            if len(self.records) >= count:
                break
            if window == len(self.raw):
                raise ValueError("Unexpected binary face delimiters")
            window = min(2*window,len(self.raw))
        self.records = self.records[-count:]
        starts, sizes = self.records["pos"], self.records["n"]
        ends = starts + 4*sizes
        bytes_ = np.frombuffer(self.raw, dtype=np.uint8)
        if (sizes < 3).any() or not (bytes_[ends] == ord(")")).all():
            raise ValueError("Invalid face record or unsupported label width")
        digits = np.floor(np.log10(sizes[1:])).astype(int)+1
        if (starts[1:] - ends[:-1] != digits + 5).any():
            raise ValueError("Face count does not match the continuous boundary list")

    def polygons(self, patch):
        """Yield chunks of same-size polygons with their physical vertices."""
        start, count = self.patches[patch]
        records = self.records[start-self.first : start-self.first+count]
        for sides in np.unique(records["n"]):
            starts = records["pos"][records["n"] == sides]
            for p in range(0,len(starts),16384):
                offsets = starts[p:p+16384]
                labels = np.empty((len(offsets), sides), dtype=np.int32)
                for phase in np.unique(offsets%4):
                    chunk = (offsets%4 == phase)
                    words = np.frombuffer(self.raw, dtype="<i4",
                                          count=(len(self.raw)-int(phase))//4, offset=int(phase))
                    labels[chunk] = words[(offsets[chunk,None]-phase)//4 + np.arange(sides)]
                if labels.min()<0 or labels.max()>=len(self.points):
                    raise ValueError("Face contains an invalid point identifier")
                yield self.points[labels]

    def close(self):
        self.raw.close()


def reference_outline(case):
    """Read the section rim from the supplied ASCII FMS, on the plotted plane."""
    src = (case/"constant/disk.fms").read_text()
    # FMS stores named patches, points, and region-labelled triangles in order.
    parts = re.split(r"(?m)^\d+\s*\n\(\s*\n", src, maxsplit=3)
    names = re.findall(r"(?m)^([A-Za-z]\w*)\n[A-Za-z]\w*\s*$",parts[1])
    if names[:2] != ["upper","lower"]:
        raise ValueError("Unexpected source FMS patch order")
    pts = np.asarray([v.split() for v in re.findall(r"\(([^()\n]+)\)",parts[2])],dtype=float)
    triangles = np.array(re.findall(r"\(\((\d+) (\d+) (\d+)\) (\d+)\)",parts[3]),dtype=int)
    if not len(triangles):
        raise ValueError("Could not read source FMS triangles")
    pts3 = pts[triangles[triangles[:,3]<2,:3]]
    edges = []
    for i in range(3):
        a = pts3[:,[i,(i+1)%3]]
        edges.extend(a[np.max(np.abs(a[:,:,2]+.5),axis=1)<1e-8,:,:2])
    return np.array(edges)


def inside(xy, rect):
    xmin,xmax,ymin,ymax = rect
    return ((xy[:,0]>=xmin) & (xy[:,0]<=xmax) & (xy[:,1]>=ymin) & (xy[:,1]<=ymax))


def nose_wall(mesh):
    values = {}
    for patch in ("upper", "lower"):
        samples=[]
        for xyz in mesh.polygons(patch):
            centre = xyz.mean(axis=1)
            polys = xyz[centre[:,0]<=.035]
            if len(polys):
                vectors = .5*np.cross(polys,np.roll(polys,-1,axis=1)).sum(axis=1)
                samples.append(np.sqrt(np.linalg.norm(vectors,axis=1)))
        values[patch] = 1000*float(np.median(np.concatenate(samples)))
    return values


def disk(case):
    mesh = Boundary(case)
    views = {name:[] for name in VIEWS}
    probes = {name:[] for name in PROBES}
    zmin, zmax = np.inf, -np.inf
    for xyz in mesh.polygons("Symmetry"):
        zmin, zmax = min(zmin,xyz[:,:,2].min()), max(zmax,xyz[:,:,2].max())
        xy = xyz[:,:,:2]
        centre = xy.mean(axis=1)
        lo, hi = xy.min(axis=1),xy.max(axis=1)
        nxt = np.roll(xy,-1,axis=1)
        area = .5*np.abs((xy[:,:,0]*nxt[:,:,1]-xy[:,:,1]*nxt[:,:,0]).sum(axis=1))
        for name,rect in PROBES.items():
            m = inside(centre,rect)
            probes[name].extend(np.column_stack((hi-lo,np.sqrt(area)))[m])
        for name,(xmin,xmax,ymin,ymax) in VIEWS.items():
            overlap = (lo[:,0]<=xmax) & (hi[:,0]>=xmin) & (lo[:,1]<=ymax) & (hi[:,1]>=ymin)
            views[name].extend(xy[overlap])
    if abs(zmax-zmin)>1.e-7 or abs(abs(zmin)-.5)>1.e-7:
        raise ValueError(f"{case}: unexpected symmetry plane {zmin:.8g} to {zmax:.8g}")
    measurements = {"z":round(.5*(zmin+zmax),6),"nose_wall_mm":nose_wall(mesh),"probes":{}}
    for name, samples in probes.items():
        if not samples:
            raise ValueError(f"No written faces in {name} probe")
        dx,dy,h = np.median(samples,axis=0)*1000
        measurements["probes"][name] = dict(count=len(samples),dx_mm=float(dx),
                                            dy_mm=float(dy),sqrt_area_mm=float(h))
    xyz = np.concatenate([v.reshape(-1,3) for v in mesh.polygons("FarField")])
    radius = np.linalg.norm(xyz[:,:2]-[1.,0.],axis=1)
    measurements["farfield_radius_m"] = [float(radius.min()),float(radius.max())]
    check = (mesh.case/"log.checkMesh").read_text()
    if "Mesh OK." not in check:
        raise ValueError(f"{case}: regular checkMesh did not pass")
    measurements["cells"] = int(re.search(r"^\s*cells:\s*(\d+)\s*$",check,re.M)[1])
    rim=[]
    center_min,center_max = np.inf,-np.inf
    for side in ("upper","lower"):
        for polys in mesh.polygons(side):
            points=polys.reshape(-1,3)
            rim.extend(points[np.abs(points[:,2]-zmin)<1e-7,:2])
            strip=points[np.abs(points[:,2])<.005,0]
            if len(strip):
                center_min=min(center_min,strip.min())
                center_max=max(center_max,strip.max())
    rim=np.asarray(rim)
    measurements["foremost_rim_xy_m"]=rim[np.argmin(rim[:,0])].tolist()
    measurements["aftmost_rim_xy_m"]=rim[np.argmax(rim[:,0])].tolist()
    measurements["midspan_strip_minmax_x_m"]=[float(center_min),float(center_max)]
    views["reference"]=reference_outline(mesh.case)
    source=views["reference"].reshape(-1,2)
    measurements["source_foremost_xy_m"]=source[np.argmin(source[:,0])].tolist()
    measurements["source_aftmost_xy_m"]=source[np.argmax(source[:,0])].tolist()
    mesh.close()
    return views,measurements

def draw(ax, polys, rect, reference):
    # The warm background is the airfoil; all fluid faces are drawn in white.
    ax.set_facecolor("#ddccb2")
    ax.add_collection(PolyCollection(polys,facecolors="white",edgecolors="none"))
    # Draw each shared edge once, and emphasize the actual wall outline. The
    # edge count uses the original coordinates without resampling or rounding.
    counts={}
    for poly in polys:
        for a,b in zip(poly,np.roll(poly,-1,axis=0)):
            edge=tuple(sorted((tuple(a),tuple(b))))
            counts[edge]=counts.get(edge,0)+1
    ax.add_collection(LineCollection(list(counts),colors="#536c7b",linewidths=.36))
    ax.add_collection(LineCollection([k for k,n in counts.items() if n==1],
                                     colors="#3f3529",linewidths=.85))
    ax.add_collection(LineCollection(reference, colors="#b84b18", linewidths=1.05,
                                     linestyles=(0,(2.3,2.1)), zorder=3))
    ax.set_xlim(rect[:2]); ax.set_ylim(rect[2:])
    ax.set_aspect("equal",adjustable="box")
    ax.tick_params(labelsize=8.5,color="#6b797d",length=3,pad=3)
    for s in ax.spines.values():
        s.set_color("#839299");s.set_linewidth(.6)


def figure(data, measurements, output):
    plt.rcParams.update({"font.family":"DejaVu Sans","axes.unicode_minus":True,
                         "text.color":"#263139","axes.labelcolor":"#263139"})
    fig=plt.figure(figsize=(11.7,6.9),facecolor="white")
    fig.text(.065,.946,"Where the disk grid gets finer",fontsize=23,weight="bold")
    fig.text(.067,.899,
             f"Written symmetry-plane faces at z/c = {measurements['coarse']['z']:.1f}. "
             "Each row uses the same view on all three meshes.",fontsize=11)
    x0,xw,gap=.065,.282,.034
    for j,name in enumerate(LEVELS):
        x=x0+j*(xw+gap)
        fig.text(x,.826,name.capitalize(),weight='bold',fontsize=15)
        fig.text(x,.792,f"{measurements[name]['cells']:,} cells",fontsize=10,color="#475961")
        ax=fig.add_axes([x,.518,xw,.235])
        draw(ax,data[name]["nose"],VIEWS["nose"],data[name]["reference"])
        ax.set_xticks([-.02,0,.02,.04]);ax.set_yticks([-.015,0,.015])
        if j==0: ax.set_ylabel("y/c",fontsize=9)
        else: ax.tick_params(labelleft=False)
        metric=measurements[name]["probes"]["nose"]["sqrt_area_mm"]
        fig.text(x,.458,f"Nose   {metric:.2f} mm",fontsize=10.5,weight="bold")
        ax=fig.add_axes([x,.179,xw,.235])
        draw(ax,data[name]["wake"],VIEWS["wake"],data[name]["reference"])
        ax.set_xticks([.95,1,1.05,1.10,1.15]);ax.set_yticks([-.04,0,.04])
        if j==0: ax.set_ylabel("y/c",fontsize=9)
        else: ax.tick_params(labelleft=False)
        ax.set_xlabel("x/c",fontsize=9,labelpad=1)
        probes=measurements[name]["probes"]
        fig.text(x,.102,f"Wake   {probes['wake']['sqrt_area_mm']:.2f} mm",fontsize=10.5,weight="bold")
        fig.text(x,.075,f"Outer grid   {probes['outer']['sqrt_area_mm']:.1f} mm",fontsize=9.5)
    fig.text(.065,.014,"Reported spacing is the median square root of face area in fixed probes. "
             "Dashed orange shows the supplied section outline.",fontsize=9,color="#475961")
    fig.savefig(output/"disk-grids.png",dpi=220)
    plt.close(fig)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    for name in LEVELS:
        cli.add_argument("--"+name,type=Path,required=True,help=f"written {name} disk case")
    cli.add_argument("--sphere",type=Path,help="optional finite-wing case for the same nose metric")
    cli.add_argument("--output",type=Path,default=Path("."),help="figure and JSON output directory")
    a=cli.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    data,measures={},{}
    for name in LEVELS:
        data[name],measures[name]=disk(getattr(a,name))
    if a.sphere:
        mesh=Boundary(a.sphere)
        measures["finite_wing_nose_wall_mm"]=nose_wall(mesh)
        mesh.close()
    (a.output/"spacing.json").write_text(json.dumps(measures,indent=2,allow_nan=False)+"\n")
    figure(data,measures,a.output)

if __name__=="__main__":
    main()
