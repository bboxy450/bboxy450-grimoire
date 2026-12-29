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

    def test_sources(self):
        import sources
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "config.toml"
            self.assertEqual(sources.sources(config), ["github://bboxy450/bboxy450-workbooks"])
            config.write_text("[workbooks]\nrepositories=[]\n")
            self.assertEqual(sources.sources(config), [])
            path = Path(tmp) / "hello.den"
            path.write_text("example")
            self.assertEqual(sources.read(tmp), ["hello.den"])
            self.assertEqual(sources.read(tmp, path.name), "example")
            with self.assertRaises(ValueError):
                sources.read(tmp, "../hello.den")
            with patch("sources.command", return_value=b'{"Contents":[{"Key":"team/a.den"}]}'):
                self.assertEqual(sources.read("s3://bucket/team"), ["a.den"])
            with patch("sources.command", return_value=b'[{"type":"file","name":"private.den"}]'):
                self.assertEqual(sources.read("github://team/books"), ["private.den"])
            with patch("sources.urlopen") as opener:
                opener.return_value.__enter__.return_value.read.return_value = b'["a.den","../b.den"]'
                self.assertEqual(sources.read("https://example.org/index.json"), ["a.den"])

    def test_solid(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "plate"
            cmd = ["uv", "run", "--python", "3.12", "plate.py", d]
            self.assertIn(b"42048.00", subprocess.check_output(cmd))
            for file in ["plate.stl","plate.step","plate.svg","section.svg"]:
                self.assertGreater((d / file).stat().st_size, 100)
            invalid = subprocess.run(cmd[:-1] + [d.parent / "bad", "--holes","8","--width","20"], capture_output=True)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertIn(b"spacing", invalid.stderr)

    def test_events(self):
        import monitor
        import json
        from unittest.mock import Mock
        def run(final):
            client = Mock()
            client.recv.side_effect = map(json.dumps, [
                {"id":1,"result":{"eventtime":5,"status":{"print_stats":{"filename":"a","state":"printing"}}}},
                {"method":"notify_status_update","params":[{"print_stats":{"state":"complete"}},4]},
                {"method":"notify_status_update","params":[{"virtual_sdcard":{"progress":0.6}},6]},
                {"method":"notify_status_update","params":[{"print_stats":final},7]}])
            received = []
            monitor.observe(client, received.append)
            self.assertEqual(client.send.call_count, 1)
            self.assertEqual(json.loads(client.send.call_args.args[0])["method"],"printer.objects.subscribe")
            self.assertEqual(len(received), 3)
            self.assertEqual(received[1]["progress"], 0.6)
            return received[-1]["state"]
        for state in ("complete","cancelled","error"):
            self.assertEqual(run({"state":state}),state)
        with self.assertRaises(RuntimeError):
            run({"filename":"b"})
