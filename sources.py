# bboxy450-workbooks · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
"""Read workbook sources selected in Settings. Never import remote code."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tomllib
from urllib.parse import urlsplit
from urllib.request import urlopen

DEFAULT = "github://bboxy450/bboxy450-workbooks"

def sources(path=None):
    path = path or Path.home() / ".config/bboxy/config.toml"
    doc = tomllib.loads(path.read_text()) if path.exists() else {}
    return doc.get("workbooks", {}).get("repositories", [DEFAULT])

def command(*args):
    return subprocess.check_output(args, timeout=30, stdin=subprocess.DEVNULL)

def read(source, name=None):
    """Return a list of root .den names, or the UTF-8 text of one file."""
    if name is not None and not re.fullmatch(r"[A-Za-z0-9_-]+\.den", name):
        raise ValueError("Use a root workbook filename")
    u = urlsplit(source)
    if source.startswith(("/", "~/")):
        root = Path(source).expanduser().resolve(strict=True)
        if name:
            path = root / name
            if path.is_symlink():
                raise ValueError("Choose a regular file")
            return path.read_text(encoding="utf8")
        names = [p.name for p in root.glob("*.den") if p.is_file() and not p.is_symlink()]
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
        names = [x["name"] for x in json.loads(command("gh", "api", "--hostname", "github.com", endpoint)) if x["type"] == "file"]
    elif u.scheme == "s3":
        prefix = u.path.strip("/")
        if prefix:
            prefix += "/"
        if name:
            return command("aws", "s3", "cp", source.rstrip("/") + "/" + name, "-").decode()
        result = command("aws", "s3api", "list-objects-v2", "--bucket", u.netloc,
                         "--prefix", prefix, "--delimiter", "/", "--output", "json")
        names = [x["Key"][len(prefix):] for x in json.loads(result).get("Contents", [])]
    elif u.scheme == "https":
        url = source.rsplit("/", 1)[0] + "/" + name if name else source
        if urlsplit(url).netloc != u.netloc:
            raise ValueError("Expected HTTPS index path")
        with urlopen(url, timeout=15) as response:
            data = response.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError("Index or workbook exceeds 2 MB")
        if name:
            return data.decode()
        names = json.loads(data)
        if not isinstance(names, list):
            raise ValueError("Expected a JSON array of filenames")
    else:
        raise ValueError("Unsupported source")
    return sorted(n for n in names if re.fullmatch(r"[A-Za-z0-9_-]+\.den", n))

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
