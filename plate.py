# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = ["cadquery==2.6.1"]
# ///
# bboxy450-workbooks · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
"""Adapted from the bboxy450-servitor-kit CAD example (square through holes).
https://github.com/bboxy450/bboxy450-singularity/tree/main/crates/bboxy450-servitor-kit
"""
import argparse
import math
from pathlib import Path
import subprocess
import cadquery as cq

def plate(width=120, depth=60, thick=6, holes=3, hole=8):
    if not (20 <= width <= 300 and 20 <= depth <= 200 and 1 <= thick <= 50
            and 1 <= holes <= 8 and 1 <= hole < min(depth, width / (holes + 1))):
        raise ValueError("Check dimensions and spacing. Openings must be separate and inside the plate.")
    centers = [(width * (i / (holes + 1) - 0.5), 0) for i in range(1, holes + 1)]
    part = (cq.Workplane("XY").box(width, depth, thick, centered=(True, True, False))
            .faces(">Z").workplane().pushPoints(centers).rect(hole, hole).cutThruAll())
    expected = (width * depth - holes * hole**2) * thick
    if len(part.solids().vals()) != 1 or not part.val().isValid() or not math.isclose(part.val().Volume(), expected):
        raise ValueError("Geometry did not match the requested solid")
    return part

def export(folder, model, thick, holes):
    folder.mkdir(parents=True, exist_ok=False)
    for ext in ("step", "stl", "svg"):
        cq.exporters.export(model, str(folder / ("plate." + ext)))
    solid = cq.importers.importStep(str(folder / "plate.step"))
    if not math.isclose(solid.val().Volume(), model.val().Volume()):
        raise ValueError("STEP volume mismatch")
    section = cq.Workplane("XY").add(solid.val()).section(thick / 2)
    if len(section.wires().vals()) != holes + 1:
        raise ValueError("Wrong opening count at mid-height")
    cq.exporters.export(section, str(folder / "section.svg"), opt={"projectionDir": (0, 0, 1)})
    print(f"{holes} openings, {solid.val().Volume():.2f} mm³")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    for key, default in dict(width=120, depth=60, thick=6, hole=8, holes=3).items():
        p.add_argument("--" + key, type=int if key == "holes" else float, default=default)
    p.add_argument("--profile", type=Path, help="Trusted local PrusaSlicer INI for this printer and material")
    p.add_argument("--slicer", default="prusa-slicer")
    a = p.parse_args()
    model = plate(a.width, a.depth, a.thick, a.holes, a.hole)
    export(a.folder, model, a.thick, a.holes)
    if a.profile:
        output = a.folder / "plate.gcode"
        subprocess.run([a.slicer, "--load", a.profile.resolve(strict=True), "--export-gcode",
                        "--output", output.resolve(), (a.folder / "plate.stl").resolve()], check=True)
        if not output.stat().st_size:
            raise ValueError("Empty toolpath")
