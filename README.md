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
