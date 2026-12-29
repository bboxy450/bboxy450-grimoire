# bboxy450-workbooks · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
"""Slice a checked binary STL. No CAD runtime or printer connection required."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from check import check


def slice_mesh(mesh, output, profile, slicer="prusa-slicer", reviewed=None):
    data = mesh.read_bytes()
    if reviewed is not None and data != reviewed.read_bytes():
        raise ValueError("Mesh differs from the viewer copy. Review this revision first.")
    if output.exists():
        raise FileExistsError(output)
    # Run the checker and slicer on the same snapshot even if CAD exports again.
    with tempfile.TemporaryDirectory() as folder:
        snapshot = Path(folder) / "part.stl"
        snapshot.write_bytes(data)
        check("mesh", snapshot)
        job = Path(folder) / "part.gcode"
        subprocess.run([slicer, "--load", profile.resolve(strict=True), "--export-gcode",
                        "--output", job, snapshot], check=True)
        check("slice", job)
        toolpath = job.read_bytes()
        with output.open("xb") as f:
            f.write(toolpath)
    print("STL SHA256", sha256(data).hexdigest())
    print("G-code SHA256", sha256(toolpath).hexdigest(), output)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mesh", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--profile", type=Path, required=True)
    p.add_argument("--slicer", default="prusa-slicer")
    p.add_argument("--reviewed", type=Path, help="Compare with the STL embedded in the reviewed viewer")
    args = p.parse_args()
    slice_mesh(args.mesh, args.output, args.profile, args.slicer, args.reviewed)
