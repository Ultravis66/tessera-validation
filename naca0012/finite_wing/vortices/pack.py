#!/usr/bin/env python3
"""Store exact topology, coordinates and sampled pressure in a compact render input."""
import argparse
import lzma
import tempfile
from pathlib import Path
import vtk
from render import away_from_wall, polydata

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("destination",type=Path)
    args=parser.parse_args()
    args.destination.mkdir(parents=True,exist_ok=True)
    wing=polydata(args.source/"wing.vtk")
    for tag in ("wing","q2"):
        data=wing if tag == "wing" else away_from_wall(polydata(args.source/"q2.vtk"),wing,.01)
        filename="wing.vtk.xz" if tag=="wing" else "q2_offwall.vtk.xz"
        data.GetPointData().RemoveArray("U")
        data.GetPointData().RemoveArray("Distance")
        with tempfile.NamedTemporaryFile(suffix=".vtk") as tmp:
            writer=vtk.vtkPolyDataWriter()
            writer.SetFileName(tmp.name)
            writer.SetInputData(data)
            writer.SetFileTypeToBinary()
            if not writer.Write():
                raise RuntimeError(f"Could not write {tag}")
            (args.destination/filename).write_bytes(lzma.compress(Path(tmp.name).read_bytes()))
if __name__=="__main__":
    main()
