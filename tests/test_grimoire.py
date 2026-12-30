# bboxy450-grimoire · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-grimoire/blob/main/ATTRIBUTION.md
import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

for folder in ("3d-modeling", "3d-printing"):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "grimoire" / folder))

class Grimoire(unittest.TestCase):
    def test_video(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "drafts"
            result = subprocess.check_output(["uv", "run", "grimoire/video-editing/video.py", "--demo", out])
            self.assertEqual(result.count(b"144 frames"), 2)
            a, b = [(out / (x + ".jpg")).read_bytes() for x in "AB"]
            self.assertNotEqual(a, b)
            self.assertIn("seconds", (out / "review.csv").read_text())

    def test_sources(self):
        import sources
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "config.toml"
            self.assertEqual(sources.sources(config), ["github://bboxy450/bboxy450-grimoire"])
            config.write_text("[grimoire]\nrepositories=[]\n")
            self.assertEqual(sources.sources(config), [])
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
            with patch("sources.command", return_value=b'{"tree":[{"type":"blob","mode":"100644","path":"private.den"}]}'):
                self.assertEqual(sources.read("github://team/books"), ["private.den"])
            with patch("sources.urlopen") as opener:
                opener.return_value.__enter__.return_value.read.return_value = b'["a.den","../b.den"]'
                self.assertEqual(sources.read("https://example.org/index.json"), ["a.den"])

    def test_nested_sources(self):
        import sources
        from unittest.mock import patch
        name = "grimoire/example/example.den"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root/name
            p.parent.mkdir(parents=True)
            p.write_text("sample")
            self.assertEqual(sources.read(tmp), [name])
            self.assertEqual(sources.read(tmp, name), "sample")
            self.assertEqual(sources.read(tmp, p.name), "sample")
            (root/"grimoire/link").symlink_to(p.parent, target_is_directory=True)
            for bad in ["grimoire/link/example.den", "/abs.den", "grimoire/../x.den", "a//x.den"]:
                with self.assertRaises(ValueError):
                    sources.read(tmp, bad)
            (root/"grimoire/other").mkdir()
            (root/"grimoire/other/example.den").write_text("other")
            with self.assertRaisesRegex(ValueError,"Ambiguous"):
                sources.read(tmp, "example.den")
        with patch("sources.command",return_value=b'{"tree":[{"type":"blob","mode":"100644","path":"grimoire/example/example.den"}]}'):
            self.assertEqual(sources.read("github://team/books"),[name])
        with patch("sources.command",return_value=b'{"Contents":[{"Key":"team/grimoire/example/example.den"}]}') as cli:
            self.assertEqual(sources.read("s3://bucket/team"),[name])
            self.assertNotIn("--delimiter", cli.call_args.args)
        with patch("sources.urlopen") as opener:
            opener.return_value.__enter__.return_value.read.return_value = b'["grimoire/example/example.den","../bad.den"]'
            self.assertEqual(sources.read("https://example.org/index.json"),[name])

    def test_solid(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "plate"
            cmd = ["uv", "run", "--python", "3.12", "grimoire/3d-modeling/plate.py", d]
            self.assertIn(b"42048.00", subprocess.check_output(cmd))
            for file in ["plate.stl","plate.step","plate.svg","section.svg"]:
                self.assertGreater((d / file).stat().st_size, 100)
            from check import check
            from viewer import prepare
            (d/"src").mkdir()
            model = d/"plate.stl"
            check("mesh", model)
            check("sample-plate", model)
            self.assertIn(" TRI",prepare(model,d))
            from printing import slice_mesh
            from unittest.mock import patch
            reviewed = d/"src/model.stl"
            profile = d/"test.ini"
            profile.write_text("layer_height = 0.2")
            job = d/"test.gcode"
            def fake(argv, **kwargs):
                self.assertEqual(Path(argv[-1]).read_bytes(), reviewed.read_bytes())
                Path(argv[-2]).write_text("G1 Z0.2\nG1 X2 E1\n")
            with patch("printing.subprocess.run", side_effect=fake) as run:
                slice_mesh(model, job, profile, reviewed=reviewed)
                self.assertTrue(job.exists())
                with self.assertRaises(FileExistsError):
                    slice_mesh(model, job, profile)
                original = model.read_bytes()
                model.write_bytes(b"X" + original[1:])
                with self.assertRaisesRegex(ValueError, "differs"):
                    slice_mesh(model, d/"changed.gcode", profile, reviewed=reviewed)
                run.assert_called_once()
                with patch("printing.subprocess.run") as empty:
                    def incomplete(argv, **kwargs):
                        Path(argv[-2]).write_text("G1 Z0.2")
                    empty.side_effect = incomplete
                    with self.assertRaisesRegex(ValueError, "extrusion"):
                        slice_mesh(model, d/"incomplete.gcode", profile)
                    self.assertFalse((d/"incomplete.gcode").exists())
            model.write_bytes(model.read_bytes()[:-1])
            for func in (lambda:check("mesh",model),lambda:prepare(model,d)):
                with self.assertRaises(ValueError):
                    func()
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

    def test_init(self):
        with tempfile.TemporaryDirectory() as tmp:
            cmd = ["python3", str(Path("grimoire.py").resolve()), "init", "sample", "collect", "build"]
            subprocess.check_output(cmd,cwd=tmp)
            path = Path(tmp)/"grimoire/sample/sample.den"
            self.assertEqual(path.read_text().count("Control —"), 2)
            self.assertNotEqual(subprocess.run(cmd,cwd=tmp,capture_output=True).returncode, 0)

    def test_evidence(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for letter in "abcd":
                (folder/letter).write_text(letter)
            row = dict(references=list("abcd"),recipe="crop",shots=[dict(start=0,end=1,file="a",rights="original")])
            plan = dict(A=row,B=dict(row,recipe="key"))
            review = "edit,version,seconds,reviewer,decision,time\n01A,v1,1,editor,approved,10:30\n"
            for step, good, bad in [
                ("plan",json.dumps(plan),json.dumps(dict(A=row,B=row))),
                ("batch",'{"01":{"A":"a","B":"b"}}','{"01":{"A":"a","B":"a"}}'),
                ("review",review,review.replace("approved","revise")),
                ("slice","G1 Z0.2\nG1 X2 E1","G1 Z0.2"),
                ("print",'{"filename":"plate","state":"complete"}','{"filename":"plate","state":"error"}')]:
                path = folder/step
                for data, expected in [(good,0),(bad,1)]:
                    path.write_text(data)
                    result = subprocess.run(["python3","check.py",step,path],capture_output=True)
                    self.assertEqual(result.returncode, expected, result.stderr)

    def test_portable_checker(self):
        with tempfile.TemporaryDirectory() as tmp:
            good, bad = [Path(tmp)/name for name in ("good", "bad")]
            good.write_text('{"filename":"demo","state":"complete"}')
            bad.write_text('{"filename":"demo","state":"error"}')
            cmd = ["python3","grimoire.py","verify",good,bad]
            log = subprocess.check_output(cmd + ["python3","check.py","print","{input}"])
            self.assertIn(b'"actual": 1',log)
            for always in ("0","1","2"):
                result = subprocess.run(cmd + ["python3","-c","exit("+always+")","{input}"],capture_output=True)
                self.assertNotEqual(result.returncode,0)
