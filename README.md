# bboxy450 Grimoire

A collection of executable spells for [Singularity](https://github.com/bboxy450/bboxy450-singularity). Each spell keeps its steps, examples and code together. Read the guide first, then run the steps from the repository root.

| Spell | What you can do |
| --- | --- |
| [Talking head](grimoire/talking-head/) | Time a 15-second phone monologue and prepare a shot checklist. |
| [Video editing](grimoire/video-editing/video-editing.den) | Cut one take two ways and compare timestamped feedback. |
| [3D modeling](grimoire/3d-modeling/3d-modeling.den) | Compile a design, check its geometry and inspect the mesh in a WASM viewer. |
| [3D printing](grimoire/3d-printing/3d-printing.den) | Slice an existing STL and monitor a print. |
| [3D vibe manufacturing](grimoire/3d-vibe-manufacturing/3d-vibe-manufacturing.den) | Connect modeling to printing and check that the slicer receives the reviewed mesh. |
| [Company distillation](grimoire/company-distillation/) | Trace a repair promise to the mechanic, checkout software and payment evidence. |
| [Ontology redistillation](grimoire/ontology-redistillation/) | Compare two dated workshop records and trace a changed dependency to its source. |
| [Bootable Applications](grimoire/bootable-applications/) | Build an x86-64 Linux live USB image and boot directly into Singularity on Wayland. |

[Grimoire skill](SKILL.md) · [Share a spell](CONTRIBUTING.md) · [Browse the folders](grimoire/) · [Source credits](ATTRIBUTION.md) · [License](LICENSE)

## Try a spell

From a trusted checkout with Python 3.11+, uv and Make, run `make test` for unattended examples. The first run downloads dependencies. No printer or private media is required.

In Singularity, run this in `python_execute` from the checkout to check the video guide and generate two draft cuts in a fresh folder.

```python
from pathlib import Path
import tempfile
import shlex

guide = Path("grimoire/video-editing/video-editing.den")
assert den.check(str(guide.resolve()))["sound"]
out = Path(tempfile.mkdtemp()) / "drafts"
sh(shlex.join(["uv", "run", str(guide.with_name("video.py")), "--demo", str(out)]), check=True)
str(out)
```

For planning and review files, see the [video input examples](grimoire/video-editing/README.md). For compiler options and repeatability checks, see the [modeling notes](grimoire/3d-modeling/README.md).

## Repositories

In Singularity Settings open Grimoire. The last blank row adds a source. Press Enter to save an edit. Clear a row to remove it. The official collection is prefilled when the setting is absent. Clearing the list disables all sources, including this one.

From this checkout run `python3 sources.py` to list saved sources, `python3 sources.py 0` for the first collection and `python3 sources.py 0 video-editing.den` to read a guide. None of these commands executes downloaded files. The reader uses the local Settings file at `~/.config/bboxy/config.toml`.

| Address | How to read it |
| --- | --- |
| github://owner/repo | GitHub CLI with local access to the public or private repo |
| s3://bucket/prefix | AWS CLI with an authorized local profile |
| https://example.org/books/index.json | JSON array of paths relative to the index |
| ~/Documents/Books | Local directory, including a synced private checkout |

Keep secrets and signed URLs out of Settings. Use a local mirror for other providers. The reader lists relative paths. A bare filename works when unique. Use the full listed path for duplicates. Install companion scripts only from a reviewed revision. To restore the official source add `github://bboxy450/bboxy450-grimoire`.
