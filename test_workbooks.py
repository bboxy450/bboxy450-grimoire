# bboxy450-workbooks · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
import subprocess
import tempfile
import unittest
from pathlib import Path

class Workbooks(unittest.TestCase):
    def test_video(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "drafts"
            result = subprocess.check_output(["uv", "run", "video.py", "--demo", out])
            self.assertEqual(result.count(b"144 frames"), 2)
            a, b = [(out / (x + ".jpg")).read_bytes() for x in "AB"]
            self.assertNotEqual(a, b)
            self.assertIn("seconds", (out / "review.csv").read_text())
