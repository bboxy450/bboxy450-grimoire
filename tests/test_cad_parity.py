# bboxy450-workbooks · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
"""Run with make test-cad. The normal suite needs no OpenSCAD installation."""
import os
from pathlib import Path
import subprocess
import tempfile
from check import check, require


def main():
    scad = os.getenv("OPENSCAD", "openscad")
    subprocess.run([scad, "--version"], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        previous = {}
        for n in range(2):
            stl = root / f"plate{n}.stl"
            folder = root / f"cad{n}"
            subprocess.run([scad, "--export-format", "binstl", "-o", stl, "workbooks/3d-modeling/plate.scad"], check=True)
            subprocess.run(["uv", "run", "--python", "3.12", "workbooks/3d-modeling/plate.py", folder], check=True)
            for tool, mesh in [("OpenSCAD", stl), ("CadQuery", folder/"plate.stl")]:
                check("sample-plate", mesh)
                data = mesh.read_bytes()
                require(previous.setdefault(tool, data) == data, tool + " STL bytes changed")
                print(tool, n+1, "geometry checked,", len(data), "bytes")
        changed = root / "shift.stl"
        subprocess.run([scad, "--export-format", "binstl", "-D", "width=125",
                        "-o", changed, "workbooks/3d-modeling/plate.scad"], check=True)
        check("mesh", changed)
        try:
            check("sample-plate", changed)
        except ValueError:
            print("Rejected the wider plate as expected")
        else:
            raise AssertionError("Wrong dimensions accepted")


if __name__ == "__main__":
    main()
