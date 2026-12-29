# bboxy450-workbooks · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
"""Small independent output checks. Deliberately does not launch workbook code."""
import argparse
import csv
import json
import math
from pathlib import Path
import struct

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def check_sample_plate(path):
    """Independent checks for the reference design, regardless of triangulation."""
    check("mesh", path)
    data = Path(path).read_bytes()
    points = set()
    volumes = []
    for face in struct.iter_unpack("<12x9f2x", data[84:]):
        a, b, c = face[:3], face[3:6], face[6:]
        points.update((a,b,c))
        volumes.append(sum(a[i]*(b[(i+1)%3]*c[(i+2)%3] - b[(i+2)%3]*c[(i+1)%3])
                           for i in range(3)) / 6)
    corners = {(x,y,z) for x in (-60,60) for y in (-30,30) for z in (0,6)}
    corners.update((x+dx,y,z) for x in (-30,0,30) for dx in (-4,4)
                   for y in (-4,4) for z in (0,6))
    require(corners <= points, "Missing expected plate or opening corners")
    require(all(abs(x)<=60 and abs(y)<=30 and 0<=z<=6 for x,y,z in points),
            "Vertex outside plate bounds")
    require(math.isclose(math.fsum(volumes),42048,abs_tol=0.001), "Wrong signed volume")


def check(step, path):
    path = Path(path)
    if step == "sample-plate":
        check_sample_plate(path)
    elif step == "plan":
        plan = json.loads(path.read_text())
        for style in ("A","B"):
            row = plan[style]
            require(len(set(row["references"])) >= 4, "Need four distinct references per style")
            for filename in row["references"]:
                require((path.parent / filename).is_file(), "Missing reference")
            require(row["recipe"].strip(), "Missing recipe")
            last = 0
            for shot in row["shots"]:
                require(last <= shot["start"] < shot["end"] and math.isfinite(shot["end"]), "Invalid shot timing")
                require(shot["rights"].strip() and (path.parent / shot["file"]).is_file(), "Missing source or rights note")
                last = shot["end"]
            require(last > 0, "Empty timeline")
        require(plan["A"]["recipe"] != plan["B"]["recipe"], "Identical recipes")
    elif step == "review":
        with path.open(newline="") as f:
            rows = list(csv.DictReader(f))
        require(rows, "Empty review")
        for row in rows:
            require(all(row[key].strip() for key in ("edit","version","reviewer","decision","time")), "Incomplete review")
            seconds = float(row["seconds"])
            require(math.isfinite(seconds) and seconds >= 0, "Invalid timestamp")
        require(rows[-1]["decision"] == "approved", "Last decision is not approved")
    elif step == "batch":
        jobs = json.loads(path.read_text())
        require(bool(jobs), "No takes")
        seen = set()
        for take, pair in jobs.items():
            for style in ("A","B"):
                movie = (path.parent / pair[style]).resolve(strict=True)
                require(movie.is_file() and movie.stat().st_size > 0 and movie not in seen, "Missing or reused output")
                seen.add(movie)
    elif step == "mesh":
        data = path.read_bytes()
        count, = struct.unpack_from("<I",data,80)
        require(count > 0 and 84 + count * 50 == len(data), "Invalid binary STL length")
        from collections import Counter
        edges = Counter()
        for face in struct.iter_unpack("<12x9f2x",data[84:]):
            require(all(map(math.isfinite,face)), "Non-finite vertex")
            a,b,c = face[:3],face[3:6],face[6:]
            require(len({a,b,c}) == 3, "Repeated vertex")
            edges.update([(a,b),(b,c),(c,a)])
        require(all(n == 1 and edges[b,a] == 1 for (a,b),n in edges.items()), "Open or inconsistent edge")
    elif step == "slice":
        lines = path.read_text().splitlines()
        require(any(line.startswith("G1 ") and " E" in line and (" X" in line or " Y" in line) for line in lines), "No extrusion move")
        require(any(line.startswith("G1 ") and " Z" in line for line in lines), "No Z motion")
    elif step == "print":
        state = json.loads(path.read_text().splitlines()[-1])
        require(state.get("filename") and state.get("state") == "complete", "No confirmed completion")
    else:
        raise ValueError("Unknown step")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("step", choices=["sample-plate","plan","review","batch","mesh","slice","print"])
    p.add_argument("path")
    a = p.parse_args()
    try:
        check(a.step, a.path)
    except (ValueError, KeyError, IndexError, TypeError, struct.error) as error:
        print("Rejected", error)
        raise SystemExit(1)
    except OSError as error:
        p.error(str(error))
    print("Checked", a.step, a.path)
