// bboxy450-workbooks. Please keep credit with the model.
// https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
// Same millimetre dimensions as plate.py and the Singularity CAD kit.
width = 120;
depth = 60;
thick = 6;
holes = 3;
hole = 8;

assert(width >= 20 && width <= 300 && depth >= 20 && depth <= 200);
assert(thick >= 1 && thick <= 50 && holes >= 1 && holes <= 8 && floor(holes) == holes);
assert(hole >= 1 && hole < min(depth, width / (holes + 1)), "Check opening spacing");

difference() {
    translate([-width / 2, -depth / 2, 0]) cube([width, depth, thick]);
    for (i = [1:holes]) {
        x = width * (i / (holes + 1) - 0.5);
        translate([x - hole / 2, -hole / 2, -1]) cube([hole, hole, thick + 2]);
    }
}
