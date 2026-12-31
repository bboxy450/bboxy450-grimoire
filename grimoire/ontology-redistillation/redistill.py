# bboxy450-grimoire · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-grimoire/blob/main/ATTRIBUTION.md
"""Compare two dated inventories of synthetic excerpts without replaying effects."""
import argparse
import csv
from datetime import date
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy

distill = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                             "company-distillation/distill.py"))["distill"]


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key}")
        result[key] = value
    return result


def snapshot(day, files, rows):
    if not isinstance(files, dict) or not isinstance(rows, list):
        raise ValueError("expected files object and rows array")
    if date.fromisoformat(day).isoformat() != day:
        raise ValueError("use YYYY-MM-DD")
    sheet = StringIO()
    writer = csv.writer(sheet)
    writer.writerow("source id kind status claim needs".split())
    ledger = {}
    owners = {}
    for row in rows:
        if not isinstance(row, list):
            raise ValueError("expected row array")
        name, source, quote, needs = row
        if not all(isinstance(x, str) and x for x in (name, source, quote)):
            raise ValueError("expected ID, source and quote")
        if name in ledger or source in owners:
            raise ValueError("conflicting identity or witness")
        if not isinstance(needs, list) or any(
                not isinstance(dep, str) or dep.split() != [dep] for dep in needs):
            raise ValueError("expected a list of dependency IDs")
        if not isinstance(files.get(source), str) or quote not in files[source]:
            raise ValueError(f"missing or stale evidence for {name}")
        owners[source] = name
        deps = sorted(set(needs))
        ledger[name] = dict(source=source, sha256=sha256(files[source].encode()).hexdigest(),
                            quote=quote, needs=deps)
        writer.writerow([day + "-" + source, name, "excerpt", "observed", quote, " ".join(deps)])
    if files.keys() != owners.keys():
        raise ValueError("uncovered evidence")
    sheet.seek(0)
    return ledger, owners, dict(distill(sheet))


def build(evidence, output):
    if not isinstance(evidence, dict) or len(evidence) != 2:
        raise ValueError("expected two dates")
    before, after = sorted(evidence)
    old, previous, first = snapshot(before, **evidence[before])
    new, current, last = snapshot(after, **evidence[after])
    for source in previous.keys() & current.keys():
        if previous[source] != current[source]:
            raise ValueError(f"reassigned source: {source}")

    changes = {}
    for name in sorted(old.keys() | new.keys()):
        if name not in old:
            fields = ["added"]
        elif name not in new:
            fields = ["removed"]
        else:
            fields = [key for key in old[name] if old[name][key] != new[name][key]]
        if fields:
            changes[name] = fields
    report = dict(history={before: old, after: new}, changes=changes)
    output.mkdir()
    for day, records in [(before, first), (after, last)]:
        (output / day).mkdir()
        for name, record in records.items():
            (output / day / f"{name}.den").write_text(record, encoding="utf-8")
    (output / "changes.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n",
                                         encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        build(json.loads(args.evidence.read_text(encoding="utf-8"), object_pairs_hook=unique),
              args.output)
    except (ValueError, TypeError, csv.Error) as error:
        parser.exit(1, f"{error}\n")
    except OSError as error:
        parser.exit(2, f"{error}\n")
