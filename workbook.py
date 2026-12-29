# bboxy450-workbooks · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
"""Initialize a Den workbook. The scaffold has no permission to execute anything."""
import argparse
from pathlib import Path
import re

def init(name, steps):
    if not steps or len(set(steps)) != len(steps):
        raise ValueError("Choose at least one step and give each a unique name")
    if any(not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", s) for s in [name, *steps]):
        raise ValueError("Use lowercase names with digits or hyphens")
    title = name.replace("-", " ").title()
    blocks = []
    for i, step in enumerate(steps, 1):
        blocks.append(f"""    {i:02} / {step}
    Input — specify an observable starting state and required capabilities.
    Produce — name the output and its units or format.
    Run — choose an available implementation. Record its version and invocation.
    Check — supply a program that reads the output and rejects a named defect.
    Control — change one valid input or output to trigger that defect. Require a failing check.
    Evidence — retain the result, both exit codes and the exact revision.
    If unavailable — mark this step unverified. List any decision that needs human judgment.""")
    record = (f"module workbooks.`{name}`\n\nspec Workbook{title.replace(' ', '')} {{\n"
              f'  title "{title}"\n'
              '  intent "Replace this with the observable outcome"\n'
              '  status draft\n'
              '  acceptance "Every step passes its check and rejects its broken control"\n'
              '  body """\n' + "\n\n".join(blocks) + '\n  """\n}\n')
    folder = Path("workbooks") / name
    folder.mkdir(parents=True)
    path = folder / (name + ".den")
    with path.open("x", encoding="utf-8") as f:
        f.write(record)
    return path

def verify(command, good, broken):
    """Run a reviewed checker twice. Exit 1 means a recognized defect."""
    import subprocess
    import json
    if command.count("{input}") != 1 or not good.exists() or not broken.exists() or good.samefile(broken):
        raise ValueError("Supply distinct existing fixtures and one {input} argument")
    for path, expected in [(good,0),(broken,1)]:
        argv = [str(path.resolve()) if x == "{input}" else x for x in command]
        result = subprocess.run(argv, timeout=120, stdin=subprocess.DEVNULL)
        print(json.dumps(dict(argv=argv, expected=expected, actual=result.returncode)),flush=True)
        if result.returncode != expected:
            raise SystemExit("Check did not distinguish good and broken output")

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    create = sub.add_parser("init")
    create.add_argument("name")
    create.add_argument("steps", nargs="+")
    proof = sub.add_parser("verify")
    proof.add_argument("good",type=Path)
    proof.add_argument("broken",type=Path)
    proof.add_argument("checker", nargs=argparse.REMAINDER)
    args = cli.parse_args()
    if args.command == "init":
        print(init(args.name, args.steps))
    else:
        verify(args.checker, args.good, args.broken)
