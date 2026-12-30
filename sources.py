# bboxy450-grimoire · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-grimoire/blob/main/ATTRIBUTION.md
"""Read grimoire sources selected in Settings. Never import remote code."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tomllib
from urllib.parse import urlsplit
from urllib.request import urlopen

DEFAULT = "github://bboxy450/bboxy450-grimoire"

def sources(path=None):
    path = path or Path.home() / ".config/bboxy/config.toml"
    doc = tomllib.loads(path.read_text()) if path.exists() else {}
    return doc.get("grimoire", doc.get("workbooks", {})).get("repositories", [DEFAULT])

def command(*args):
    return subprocess.check_output(args, timeout=30, stdin=subprocess.DEVNULL)

GRIMOIRE = re.compile(r"(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.den")

def read(source, name=None):
    """List relative paths. A unique short filename also works for existing callers."""
    if name is not None:
        if not GRIMOIRE.fullmatch(name):
            raise ValueError("Use a relative grimoire path")
        if "/" not in name:
            paths = read(source)
            if name not in paths:
                matches = [p for p in paths if p.endswith("/" + name)]
                if len(matches) > 1:
                    raise ValueError("Ambiguous filename. Use the full path.")
                if not matches:
                    raise FileNotFoundError(name)
                name = matches[0]
    u = urlsplit(source)
    if source.startswith(("/", "~/")):
        root = Path(source).expanduser().resolve(strict=True)
        if name:
            path = root / name
            if path.resolve() != path or not path.is_file():
                raise ValueError("Choose a regular file inside the source")
            return path.read_text(encoding="utf8")
        names = [p.relative_to(root).as_posix() for p in root.rglob("*.den")
                 if p.is_file() and not p.is_symlink()]
    elif not u.hostname or u.username or u.password or u.query or u.fragment:
        raise ValueError("Provide a repository without credentials or query parameters")
    elif u.scheme == "github" or (u.scheme == "https" and u.hostname == "github.com"):
        repo = (u.netloc if u.scheme == "github" else "") + u.path.rstrip("/")
        repo = repo.strip("/")
        if not re.fullmatch(r"[\w-]+/[\w.-]+", repo) or repo.endswith(("/.", "/..")):
            raise ValueError("Expected owner/repo")
        endpoint = f"repos/{repo}/contents/" + (name or "")
        if name:
            return command("gh", "api", "--hostname", "github.com", "-H",
                           "Accept: application/vnd.github.raw+json", endpoint).decode()
        tree = json.loads(command("gh", "api", "--hostname", "github.com",
                                  f"repos/{repo}/git/trees/HEAD?recursive=1"))
        if tree.get("truncated"):
            raise ValueError("GitHub tree truncated. Use a local checkout.")
        names = [x["path"] for x in tree["tree"] if x["type"] == "blob"
                 and x["mode"] in ("100644", "100755")]
    elif u.scheme == "s3":
        prefix = u.path.strip("/")
        if prefix:
            prefix += "/"
        if name:
            return command("aws", "s3", "cp", source.rstrip("/") + "/" + name, "-").decode()
        result = command("aws", "s3api", "list-objects-v2", "--bucket", u.netloc,
                         "--prefix", prefix, "--output", "json")
        names = [x["Key"][len(prefix):] for x in json.loads(result).get("Contents", [])]
    elif u.scheme == "https":
        url = source.rsplit("/", 1)[0] + "/" + name if name else source
        if urlsplit(url).netloc != u.netloc:
            raise ValueError("Expected HTTPS index path")
        with urlopen(url, timeout=15) as response:
            data = response.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError("Index or grimoire exceeds 2 MB")
        if name:
            return data.decode()
        names = json.loads(data)
        if not isinstance(names, list):
            raise ValueError("Expected a JSON array of filenames")
    else:
        raise ValueError("Unsupported source")
    return sorted(n for n in names if isinstance(n, str) and GRIMOIRE.fullmatch(n))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("index", nargs="?", type=int)
    p.add_argument("name", nargs="?")
    a = p.parse_args()
    available = sources()
    if a.index is None:
        for i, source in enumerate(available):
            print(i, source)
    else:
        answer = read(available[a.index], a.name)
        print(answer if a.name else "\n".join(answer))
