# bboxy450-grimoire · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-grimoire/blob/main/ATTRIBUTION.md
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
SPELL = "grimoire/company-distillation/company-distillation.den"
HERE = (ROOT / SPELL).parent
DEN = os.getenv("E_DEN") or shutil.which("e-den")


class Company(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "graph"
        self.rows = (HERE / "evidence.csv").read_text()

    def build(self, rows, error=None):
        evidence = self.out.with_suffix(".csv")
        evidence.write_text(rows)
        result = subprocess.run([sys.executable, HERE / "distill.py", evidence, self.out],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, int(error is not None), result.stderr)
        if error:
            self.assertIn(error, result.stderr)
            self.assertFalse(self.out.exists())

    def test_catalog(self):
        self.assertIn(SPELL, sources.read(str(ROOT)))
        self.assertIn("company-distillation/", (ROOT / "README.md").read_text())

    def test_trace(self):
        self.build(self.rows)
        self.assertEqual(len(list(self.out.glob("*.den"))), 11)
        for node, targets in dict(company=["promise"], promise=["riders", "repair"],
                                  repair=["mechanic", "pump", "checkout"], checkout=["orders"],
                                  orders=["receipt", "inspection"], inspection=["calibration"]).items():
            record = (self.out / f"{node}.den").read_text()
            for target in targets:
                self.assertIn(f'include den"{target}"', record)
        for node, status in dict(receipt="observed", riders="inferred", calibration="unknown").items():
            self.assertIn(f'status "{status}"', (self.out / f"{node}.den").read_text())

    def test_conflicting_receipts(self):
        self.build(self.rows + "audit-2,receipt,transaction,observed,Rider paid 15 USD,\n")
        record = (self.out / "receipt.den").read_text()
        for item in ['status "conflict"', "ledger-9", "audit-2", "20 USD", "15 USD"]:
            self.assertIn(item, record)

    def test_new_company(self):
        self.build(self.rows.splitlines()[0] + "\nplan,company,purpose,observed,Grow tea,\n")
        self.assertIn("Grow tea", (self.out / "company.den").read_text())

    def test_broken_evidence(self):
        self.build(self.rows.replace("pump checkout", "checkout"), "unreachable")
        self.build(self.rows.replace("Shift mechanic owns the repair", ""), "claim")
        self.build(self.rows.replace("rota-5", ""), "source")
        self.build(self.rows.replace("pump checkout", "pump absent"), "absent")
        self.build(self.rows.replace("pump checkout", "../pump checkout"), "identifier")
        self.build(self.rows.replace("pump checkout", "company checkout"), "cycle")

    @unittest.skipUnless(DEN, "Set E_DEN or install e-den for offline compilation")
    def test_den(self):
        self.build(self.rows)
        subprocess.run([DEN, "check", ROOT / SPELL, self.out], check=True)
        args = [DEN, "graph", self.out / "company.den"]
        for path in self.out.glob("*.den"):
            if path.stem != "company":
                args.extend(["--bind", path.stem, path])
        graph = json.loads(subprocess.check_output(args))
        self.assertEqual(len(graph["nodes"]), 11)
        for node in graph["nodes"]:
            for field in ("kind", "locator", "operations", "source", "status"):
                self.assertIn(f'  {field} "', node["source"])
        self.assertIn(("orders", "receipt"), [(e["from"], e["to"]) for e in graph["edges"]])
