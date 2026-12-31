# bboxy450-grimoire · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-grimoire/blob/main/ATTRIBUTION.md
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import sources

ROOT = Path(__file__).resolve().parents[1]
SPELL = "grimoire/ontology-redistillation/ontology-redistillation.den"
HERE = (ROOT / SPELL).parent
DEN = os.getenv("E_DEN") or shutil.which("e-den")
A, B = "2026-03-02", "2026-03-09"


class Redistillation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.data = json.loads((HERE / "evidence.json").read_text())
        self.latest = self.data[B]

    def build(self, name="package", error=None, code=1):
        evidence = self.base / "input.json"
        evidence.write_text(json.dumps(self.data))
        out = self.base / name
        result = subprocess.run([sys.executable, HERE / "redistill.py", evidence, out],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code if error else 0, result.stderr)
        if error:
            self.assertIn(error, result.stderr)
            if code == 1:
                self.assertFalse(out.exists())
        return out

    def test_catalog(self):
        self.assertIn(SPELL, sources.read(str(ROOT)))
        self.assertIn("ontology-redistillation/", (ROOT / "README.md").read_text())

    def test_history_and_replay(self):
        def files(out):
            return {p.relative_to(out): p.read_bytes() for p in out.rglob("*") if p.is_file()}

        out = self.build()
        report = json.loads((out / "changes.json").read_text())
        self.assertEqual(report["changes"], {"paper": ["removed"], "ticket": ["added"],
                                             "loans": ["source", "sha256", "quote", "needs"]})
        for day, snapshot in self.data.items():
            for key, source, quote, needs in snapshot["rows"]:
                digest = hashlib.sha256(snapshot["files"][source].encode()).hexdigest()
                self.assertEqual(report["history"][day][key],
                                 dict(source=source, sha256=digest, quote=quote, needs=needs))
                record = (out / day / (key + ".den")).read_text()
                self.assertIn(day + "-" + source, record)
                self.assertIn(quote, record)
        original = files(out)
        self.latest["rows"].reverse()
        self.assertEqual(original, files(self.build("again")))
        self.latest["files"]["counter"] += " Correction pending."
        self.build(error="File exists", code=2)
        self.assertEqual(original, files(out))
        changed = json.loads((self.build("updated") / "changes.json").read_text())
        self.assertNotEqual(changed["history"][B]["loans"], report["history"][B]["loans"])

    def test_unchanged_and_dependency_only(self):
        self.data[B] = self.data[A]
        self.assertEqual(json.loads((self.build() / "changes.json").read_text())["changes"], {})
        self.data[B] = json.loads(json.dumps(self.data[A]))
        self.data[B]["rows"][0][3].append("paper")
        report = json.loads((self.build("shared") / "changes.json").read_text())
        self.assertEqual(report["changes"], {"company": ["needs"]})

    def test_stale_quote(self):
        self.latest["files"]["counter"] = "The desk is closed."
        self.build(error="stale evidence")

    def test_coverage(self):
        self.latest["files"]["extra"] = "Unclaimed"
        self.build(error="uncovered evidence")

    def test_conflict(self):
        self.latest["rows"].append(["loans", "counter", "Returns are manual.", []])
        self.build(error="conflicting identity")

    def test_reassignment(self):
        self.latest["rows"][0][3] = ["other"]
        self.latest["rows"][1][0] = "other"
        self.latest["files"]["desk"] = self.latest["files"].pop("counter")
        self.latest["rows"][1][1] = "desk"
        self.build(error="reassigned source")

    def test_missing_dependency(self):
        self.latest["rows"][1][3] = ["paper"]
        self.build(error="missing records")

    def test_cycle(self):
        self.latest["rows"][2][3] = ["loans"]
        self.build(error="dependency cycle")

    @unittest.skipUnless(DEN, "Set E_DEN for compilation")
    def test_compiled_graphs(self):
        out = self.build()
        for day, leaf in [(A, "paper"), (B, "ticket")]:
            path = out / day
            subprocess.run([DEN, "check", ROOT / SPELL, path], check=True)
            args = [DEN, "graph", path / "company.den"]
            for key in ["loans", leaf]:
                args.extend(["--bind", key, path / (key + ".den")])
            graph = json.loads(subprocess.check_output(args))
            self.assertEqual({Path(n["id"]).stem for n in graph["nodes"]}, {"company", "loans", leaf})
            self.assertEqual({(Path(e["from"]).stem, e["to"]) for e in graph["edges"]},
                             {("company", "loans"), ("loans", leaf)})
            for node in graph["nodes"]:
                self.assertEqual(node["source"], (path / (Path(node["id"]).stem + ".den")).read_text())
