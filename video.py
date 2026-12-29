# /// script
# dependencies = ["imageio-ffmpeg>=0.6,<1"]
# ///
# bboxy450-workbooks · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
import argparse
import csv
from pathlib import Path
import subprocess
from imageio_ffmpeg import get_ffmpeg_exe

def ff(*args):
    return subprocess.run([get_ffmpeg_exe(), "-nostdin", "-v", "error", "-xerror", "-n", *args],
                          check=True, capture_output=True)

def edit(source, folder, start, seconds):
    folder.mkdir(parents=True, exist_ok=False)
    if source is None:
        source = folder / "source.mp4"
        ff("-f", "lavfi", "-i", "testsrc2=size=360x640:rate=24:duration=6", source)
    for label, effect in [("A", "null"), ("B", "crop=trunc(iw*0.45)*2:trunc(ih*0.45)*2")]:
        out = folder / (label + "-v1.mp4")
        ff("-ss", str(start), "-i", source.resolve(), "-t", str(seconds),
           "-map", "0:v:0", "-map", "0:a:0?", "-vf", effect + ",scale=720:-2",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", out)
        result = ff("-i", out, "-progress", "pipe:1", "-f", "null", "-")
        frames = int(result.stdout.split(b"frame=")[-1].splitlines()[0])
        if frames < 1:
            raise ValueError("No decoded video")
        ff("-i", out, "-vf", "fps=1,scale=180:-2,tile=4x1", "-frames:v", "1", folder / (label + ".jpg"))
        print(out, frames, "frames")
    with (folder / "review.csv").open("x", newline="") as f:
        csv.writer(f).writerow(["edit", "version", "seconds", "issue", "change", "reviewer", "decision", "time"])

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--demo", action="store_true")
    g.add_argument("source", nargs="?", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--seconds", type=float, default=6)
    a = p.parse_args()
    edit(a.source, a.folder, a.start, a.seconds)
