# bboxy450 Workbooks

[Video editing](video-editing.den) is workbook 01. Make two cuts from one take, log timestamped notes and save a repeatable style.

In Singularity, clone a trusted revision, read the Den spec and the adjacent Python, then ask your seat to run the steps. The workbook is a guide with executable examples. Opening a file never needs to execute code.

```python
from pathlib import Path
import shlex
root = Path.home() / "mydev/bboxy450-workbooks"  # adjust to your checkout
assert den.check(str(root / "video-editing.den"))["sound"]
sh("cd " + shlex.quote(str(root)) + " && make test")
```

Local requirements are Python 3.11+, uv and Make. The first run downloads Python dependencies. Tests use temporary examples. Keep personal media, settings, tokens and generated output outside this repository.

## Contribute a workbook

Give it one .den spec with an intent, acceptance check and numbered steps. Put Python and an unattended example next to it. Optional plugins belong under plugins/<name>/ with source, build instructions, requested grants, checksums and removal instructions. Review plugins separately before granting access.

[License](LICENSE) and [credit](ATTRIBUTION.md)

## 02  [3D builds](3d-builds.den)

![Projected view of the sample plate with three square holes](plate.svg)

Start with a dimensioned plate, use the Singularity CAD servitor to explore sizes, then generate an actual solid. Run the following from the checkout with a fresh output path.

```sh
uv run --python 3.12 plate.py /tmp/plate-v1 --width 120 --holes 3
```

Inspect the STEP, STL, projected SVG and mid-plane section. The example uses square openings. The kit visualizes them, while CadQuery cuts them through the solid. No strength or machine compatibility claim is implied.

Use a trusted PrusaSlicer profile with the optional slicer arguments in the workbook. Print dispatch stays with the machine operator. The independent read-only subscriber uses [Moonraker subscriptions](https://moonraker.readthedocs.io/en/latest/external_api/printer/) and exits on a terminal state or timeout. Start it during an active print. Reconnect manually after a disconnect.

## Repositories

In Singularity Settings open Workbooks. The last blank row adds a source. Press Enter to save an edit. Clear a row to remove it. The official collection is prefilled when the setting is absent. Clearing the list disables all sources, including this one.

From this checkout run `python3 sources.py` to list saved sources, `python3 sources.py 0` for the first collection and `python3 sources.py 0 video-editing.den` to read a guide. None of these commands executes downloaded files. The reader uses the local Settings file at `~/.config/bboxy/config.toml`.

| Address | How to read it |
| --- | --- |
| github://owner/repo | GitHub CLI with local access to the public or private repo |
| s3://bucket/prefix | AWS CLI with an authorized local profile |
| https://example.org/books/index.json | JSON array of filenames, with the files alongside it |
| ~/Documents/Books | Local directory, including a synced private checkout |

Keep secrets and signed URLs out of Settings. Use a local mirror for other providers. A source supplies root-level .den files. Install companion scripts only from a reviewed revision. To restore the official source add `github://bboxy450/bboxy450-workbooks`.
