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

## Start with the result of each step

A workbook breaks a job into steps that another person or machine can run and check. Decide what must be true at each boundary before choosing tools. The implementation can be Python, another language, a plugin, a command-line program or a remote system.

```sh
python3 workbook.py init my-workbook acquire transform verify
```

Replace those step names with your own. The command creates a draft and refuses overwrites. Fill in each input, output, implementation, check, broken example and evidence. Record the tool version and revision. Keep judgment calls such as visual approval separate from machine checks. A missing tool leaves a step unverified until you find another implementation.

For example, save two local files containing one JSON object each. Use `{"filename":"plate","state":"complete"}` in good.json and change complete to error in broken.json. Then run

```sh
python3 workbook.py verify good.json broken.json python3 check.py print '{input}'
```

The runner invokes the checker directly with each path. It requires exit 0 for the good input and 1 for the known defect. Reserve other exits for setup failures. Keep the printed commands and statuses with the outputs. Use a single controlled defect and inspect its diagnostic. This is a regression witness, not proof for every possible input. Never run a checker you have not reviewed.

## Video example inputs

For plan.json use this shape. Replace all paths with your own reference files and shots relative to the plan. Use separate reference sets for real comparisons.

```json
{
  "A":{"references":["a.mov","b.mov","c.mov","d.mov"],"recipe":"overlay","shots":[{"file":"take.mov","start":0,"end":4,"rights":"original"}]},
  "B":{"references":["e.mov","f.mov","g.mov","h.mov"],"recipe":"key","shots":[{"file":"take.mov","start":0,"end":4,"rights":"original"}]}
}
```

For batch.json use `{"01":{"A":"A-v1.mp4","B":"B-v1.mp4"}}`. Keep a review.csv per cut with the headers produced by video.py. Record the final decision as approved only after review.

## Contribute a workbook

Give it one .den spec with an intent, acceptance check and numbered steps. Put Python and an unattended example next to it. Optional plugins belong under plugins/<name>/ with source, build instructions, requested grants, checksums and removal instructions. Review plugins separately before granting access.

[License](LICENSE) and [credit](ATTRIBUTION.md)

## 02  [3D builds](3d-builds.den)

![Projected view of the sample plate with three square holes](plate.svg)

Start with a dimensioned plate, generate a solid and load its triangles into the Singularity WASM viewer. Run the following from the checkout with a fresh output path.

```sh
uv run --python 3.12 plate.py /tmp/plate-v1 --width 120 --holes 3
```

Inspect the STEP, STL, projected SVG and mid-plane section. The example uses square openings. The viewer uses the binary STL from CadQuery. Follow step 03 to build the viewer and check it with Node. The generated kit stays local. No strength or machine compatibility claim is implied.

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
