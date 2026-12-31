# bboxy450-grimoire · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-grimoire/blob/main/ATTRIBUTION.md
"""Turn one redacted evidence sheet into a fresh directory of Den records."""
import argparse
import csv
from graphlib import TopologicalSorter, CycleError
import json
from pathlib import Path
import re


def distill(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, []) != "source id kind status claim needs".split():
        raise ValueError("expected source,id,kind,status,claim,needs")
    facts = {}
    links = {}
    for source, name, kind, status, claim, needs in rows:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", source):
            raise ValueError(f"invalid source at line {rows.line_num}")
        targets = sorted(set(needs.split()))
        if not all(re.fullmatch("[a-z][a-z0-9_]{0,47}", x) for x in [name, kind, *targets]):
            raise ValueError(f"invalid identifier at line {rows.line_num}")
        if status not in ("observed", "inferred", "unknown"):
            raise ValueError(f"missing or invalid status for {name}")
        if not claim.strip() or not claim.isprintable():
            raise ValueError(f"expected a single printable claim or question for {name}")
        facts.setdefault(name, []).append((source, kind, status, claim, targets))
        links.setdefault(name, set()).update(targets)

    missing = {"company"}.union(*links.values()) - facts.keys()
    if missing:
        raise ValueError(f"missing records: {sorted(missing)}")
    try:
        order = list(TopologicalSorter(links).static_order())
    except CycleError as error:
        raise ValueError(f"dependency cycle: {error.args[1]}") from error
    reached = {"company"}
    for name in reversed(order):
        if name in reached:
            reached.update(links[name])
    if facts.keys() - reached:
        raise ValueError(f"unreachable records: {sorted(facts.keys() - reached)}")

    for name, entries in facts.items():
        _, kind, status, claim, _ = entries[0]
        if any(row[1:] != entries[0][1:] for row in entries):
            status = "conflict"
        if any(row[1] != kind for row in entries):
            kind = "disputed"
        sources = ", ".join(sorted({row[0] for row in entries}))
        if status == "conflict":
            title = "Conflict: " + name.replace("_", " ").title()
            intent = f"Compare {sources} before relying on this {kind}."
        elif status == "unknown":
            title = f"Unknown: {claim}"
            intent = f"Investigate the gap in {sources}: {claim}"
        elif status == "inferred":
            title = f"Inferred: {claim}"
            intent = f"Test this inference against {sources}: {claim}"
        else:
            title = claim
            intent = f"Trace this {kind} to {sources}: {claim}"
        body = " | ".join(f"{src} [{state} {typ}] {text} (needs: {' '.join(deps)})"
                          for src, typ, state, text, deps in entries)
        yield name, "\n".join([
            f"module company.{name}", f"recipe {name} {{",
            f'  title {json.dumps(title, ensure_ascii=False)}',
            f'  intent {json.dumps(intent, ensure_ascii=False)}',
            f'  kind "{kind}"', f'  locator "{name}"', '  operations "read, compare"',
            f'  status "{status}"', f'  source "{sources}"',
            *(f'  include den"{target}"' for target in sorted(links[name])),
            f'  body {json.dumps(body, ensure_ascii=False)}', "}", ""
        ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        with args.sheet.open(encoding="utf-8", newline="") as stream:
            records = dict(distill(stream))
        args.output.mkdir()
        for name, record in records.items():
            (args.output / f"{name}.den").write_text(record, encoding="utf-8")
    except (ValueError, csv.Error) as error:
        parser.exit(1, f"{error}\n")
    except OSError as error:
        parser.exit(2, f"{error}\n")
