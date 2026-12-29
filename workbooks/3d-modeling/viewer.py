# bboxy450-workbooks · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
"""Load from a trusted checkout in python_execute. No external dependencies."""
import math
from pathlib import Path
import struct

def prepare(stl, kit):
    src = Path(kit) / "src"
    model = Path(stl)
    size = model.stat().st_size
    if size < 134 or size > 84 + 50 * 20000:
        raise ValueError("Expected a binary STL with 1 to 20,000 triangles")
    data = model.read_bytes()
    count, = struct.unpack_from("<I", data, 80)
    if len(data) != 84 + 50 * count:
        raise ValueError("STL triangle count mismatch")
    lo, hi = [math.inf]*3, [-math.inf]*3
    for face in struct.iter_unpack("<12x9f2x", data[84:]):
        for j, v in enumerate(face):
            if not math.isfinite(v) or abs(v) > 1e9:
                raise ValueError("Invalid vertex")
            axis = j % 3
            lo[axis] = min(v, lo[axis])
            hi[axis] = max(v, hi[axis])
    lengths = [b-a for a,b in zip(lo,hi)]
    if max(lengths) < 1e-6:
        raise ValueError("Empty bounds")
    center = [(a+b)/2 for a,b in zip(lo,hi)]
    scale = min(450 / max(lengths), 270 / max(lengths[1], lengths[2], max(lengths)*0.4))
    label = " X ".join(f"{v:.1f}" for v in lengths) + f" MM   {count} TRI"
    code = Path(__file__).with_name("viewer.rs").read_text()
    code += f'\nconst CENTER:V={center!r};\nconst SCALE:f32={scale!r};\nconst LABEL:&str="{label}";\n'
    (src / "model.stl").write_bytes(data)
    (src / "lib.rs").write_text(code)
    return label

def build(servitor, stl, name="mesh-view"):
    path = servitor.new(name, kit="cad")
    prepare(stl, path)
    return servitor.build(path)
