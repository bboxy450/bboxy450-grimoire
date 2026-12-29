# Extract a workflow into a workbook

Start with a real example someone could repeat. A transcript, a screen recording, a lab notebook or a sequence of terminal commands can all work. Your job is to find what changes at each step and how another person could check it.

## 1. Choose one result

Write a sentence that names the input, the outcome and where the workbook stops. For example, “Given a printer event log, determine whether the printer reported completion for the requested job.” Checking the dimensions of the physical part is a separate task.

Save the source title, author, URL or revision and the relevant timestamp when available. If the original is private, describe the method in your own words and make a synthetic example. Keep raw transcripts, private files, paths, keys and account details out of Git. Read [the credit policy](ATTRIBUTION.md) and [license](LICENSE) before reusing material.

## 2. Turn observations into steps

Suppose a demonstration says “I wait for the printer to finish, then check the part.” Pause wherever the input, output or owner changes. Record the hidden assumptions, including units, file formats, permissions and failure states.

| Observation | What to produce | How to challenge it |
| --- | --- | --- |
| The printer sends updates | A log with a job name and state | Disconnect before the last update. The outcome stays unknown. |
| The printer says it finished | A completion event for the requested filename | Give the checker a completed event for a different job. It must reject it. |
| The part fits | A measured dimension and tolerance | A person measures the part. A completion event cannot establish fit. |

Keep a tool choice separate from the result it must produce. For example, [modeling](workbooks/3d-modeling/3d-modeling.den) can use OpenSCAD or CadQuery. Both have to pass the same geometry checks. When an existing workbook already produces the input you need, link to its step and name the exact file or value you consume. See [the manufacturing example](workbooks/3d-vibe-manufacturing/3d-vibe-manufacturing.den).

## 3. Generate a draft

From the repository root, use a short lowercase name and unique step names.

```sh
python3 workbook.py init print-confirmation capture match inspect
```

This creates `workbooks/print-confirmation/print-confirmation.den`. The initializer refuses existing folders. Replace every prompt in the draft, including intent and acceptance. Keep the draft status until the described checks work.

For each step, give the next reader enough information to run it independently.

- **Input** names a concrete starting state, required permissions and tools.
- **Produce** specifies the resulting file or observable change, including units.
- **Run** gives a working invocation from the repository root and identifies any side effects.
- **Check** reads the actual result. Name the command and the expected verdict.
- **Control** changes one thing that should cause rejection.
- **Evidence** records the revision, tool versions, exact commands, exit codes and useful measurements.
- **If unavailable** explains what remains unverified and how to resume safely.

Use any language or system. Python is the common way to drive tools in Singularity. Prefer existing commands to new dependencies. Inspect the code before running it. Keep device actions, publishing and spending out of automated tests.

## 4. Prove one step before expanding it

Here is a complete exercise for the **match** step. Save this as `workbooks/print-confirmation/match.py` after creating the draft.

```python
# bboxy450-workbooks. Please keep the credit attached.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
import json
import sys
from pathlib import Path

expected, filename = sys.argv[1:]
try:
    lines = Path(filename).read_text(encoding="utf-8").splitlines()
    last = json.loads(lines[-1])
except (OSError, ValueError, IndexError) as error:
    print("Cannot read evidence", error)
    raise SystemExit(2)

if not isinstance(last, dict) or last.get("filename") != expected or last.get("state") != "complete":
    print("No matching completion")
    raise SystemExit(1)
print("Completed", expected)
```

Create two synthetic logs in a temporary directory. Both report completion. Only one belongs to the requested job.

```sh
demo=$(mktemp -d)
printf '%s\n' '{"filename":"plate.gcode","state":"complete"}' > "$demo/good.jsonl"
printf '%s\n' '{"filename":"other.gcode","state":"complete"}' > "$demo/wrong.jsonl"
python3 workbook.py verify "$demo/good.jsonl" "$demo/wrong.jsonl" python3 workbooks/print-confirmation/match.py plate.gcode '{input}'
```

The runner replaces `{input}` with each file path. Expect exit 0 for the matching job and 1 for the other. The runner itself must exit 0. Reserve exit 2 for missing evidence or setup errors. Read the diagnostic to confirm the intended defect caused the failure. An always-successful checker must fail this exercise.

This example trusts the order of the supplied log and assumes unique job filenames. For repeated names, use a job identifier from the printer. Record those assumptions in the step.

## 5. Package and submit

Put the Den file, implementation, small examples and any viewer source in one `workbooks/<slug>/` folder. Keep tests in `tests/`. Put optional plugin source beside its workbook with build instructions, required grants, a checksum and removal steps. Leave generated kits, build outputs, device profiles and private logs outside the contribution.

1. Link the workbook in the [catalog](README.md). Use root-relative commands and links relative to the document containing them.
2. Add an unattended test with a passing example and a broken control. Run `make test`. For a change to the reference CAD geometry, run `make test-cad` too.
3. From the checkout in Singularity, run the following in `python_execute` with your own slug.

```python
import sources
from pathlib import Path

name = "workbooks/print-confirmation/print-confirmation.den"
assert name in sources.read(str(Path.cwd()))
assert den.check(str(Path(name).resolve()))["sound"]
```

4. Run the steps on fresh inputs. Den validation checks the document. Each step still needs its own evidence. Mark human decisions and any untested hardware explicitly.
5. Inspect `git diff --check` and the files you plan to publish. Submit a pull request with the outcome, source credit, test results, one failure the checks caught and anything left unverified.
