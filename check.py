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

def check(step, path):
    path = Path(path)
    if step == "plan":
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
    p.add_argument("step", choices=["plan","review","batch","mesh","slice","print"])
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
