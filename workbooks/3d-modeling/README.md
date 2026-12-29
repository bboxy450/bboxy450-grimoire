# [3D modeling](3d-modeling.den)

![Projected view of the sample plate with three square holes](plate.svg)

Choose one source per design. Python coordinates the compiler, checks and WASM viewer.

| Source | When to use it | Compile the sample into a fresh path |
| --- | --- | --- |
| [OpenSCAD](https://openscad.org/) | Simple dimensioned parts, cutouts and repeated features | `openscad --export-format binstl -o sample.stl workbooks/3d-modeling/plate.scad` |
| [CadQuery](https://cadquery.readthedocs.io/en/latest/intro.html) | Python calculations, STEP exchange or sections | `uv run --python 3.12 workbooks/3d-modeling/plate.py plate-v1` |

Run `python3 check.py sample-plate sample.stl` on the default OpenSCAD output. For CadQuery use `plate-v1/plate.stl`. Follow modeling step 03 to build the WASM viewer. Drag to orbit, zoom with plus or minus and press R to reset.

Record the source revision, exact tool versions, parameters and flags. Use `make test-cad` with both compilers available. Override the executable with `OPENSCAD=/path/to/openscad`. This checks the reference geometry and repeat STL bytes within each toolchain. Triangle order can vary between compilers. STEP headers can carry timestamps. Review the new bytes after changing tools.
