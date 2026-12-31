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
SPELL = "grimoire/talking-head/talking-head.den"
HERE = (ROOT / SPELL).parent
DEN = os.getenv("E_DEN") or shutil.which("e-den")


class TalkingHead(unittest.TestCase):
    def test_catalog(self):
        self.assertIn(SPELL, sources.read(str(ROOT)))
        self.assertIn("talking-head/", (ROOT / "README.md").read_text())

    @unittest.skipUnless(DEN, "Set E_DEN for compilation")
    def test_graph(self):
        subprocess.run([DEN, "check", ROOT / SPELL], check=True)
        graph = json.loads(subprocess.check_output([DEN, "graph", ROOT / SPELL]))
        self.assertEqual([n["source"] for n in graph["nodes"]], [(ROOT / SPELL).read_text()])

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.out = self.base / "take"
        self.script = (HERE / "example.txt").read_text().splitlines()

    def build(self, lines, code):
        src = self.base / "lines.txt"
        src.write_text("\n".join(lines) + "\n")
        result = subprocess.run([sys.executable, HERE / "prompt.py", src, self.out],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stderr

    def test_take(self):
        self.script[-1] = "please,  send help!"
        self.build(self.script, 0)
        prompt = (self.out / "prompt.txt").read_text()
        review = (self.out / "review.txt").read_text()
        self.assertEqual([s[5:] for s in prompt.splitlines() if s.startswith("SAY  ")], self.script)
        times = "0.00 0.25 1.95 3.50 4.75 6.45 8.35 9.80 11.50 13.15 14.85 15.00".split()
        for start, end in zip(times, times[1:]):
            for sheet in (prompt, review):
                self.assertEqual(sheet.count(f"{start}–{end}"), 1)
        for cue in ("[IMAGE 1]", "720x1280", "450 frames", "6.30", "7.50–8.35", "chest-up", "Lips closed", "13.50–13.90",
                    "6.45–8.35", "SAY  With an app.\n8.35–9.80", "1.45 s"):
            self.assertIn(cue, prompt)
        for still in "0.8 3.2 5.2 7.6 9.0 14.6".split():
            self.assertIn(still, review)
        self.assertIn("exists", self.build(self.script, 2))
        self.assertEqual((self.out / "prompt.txt").read_text(), prompt)

    def test_reject_before_writing(self):
        for line, reason in [(" ", "dialogue"), ("[sigh]", "dialogue"), ("(pause)", "dialogue"),
                             ("...", "dialogue"), ("one two three four", "max 3")]:
            with self.subTest(line=line):
                self.script[2] = line
                self.assertIn(reason, self.build(self.script, 1))
                self.assertFalse(self.out.exists())
        self.assertIn("8 lines", self.build(self.script[:-1], 1))
        self.assertFalse(self.out.exists())
