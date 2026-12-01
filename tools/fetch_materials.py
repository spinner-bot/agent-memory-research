"""Fetch source snapshots, data and author READMEs listed in catalog/materials.json."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def acquire(item):
    path = ROOT / "materials/downloads" / item["path"]
    existed = path.exists()
    if existed:
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(item["url"], timeout=180) as response:
            data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    matches = digest == item["sha256"]
    if not matches:
        if not item["dynamic_html"] or b"<html" not in data[:8192].lower():
            raise ValueError(f"Content changed or incomplete: {path.name} ({digest})")
    if not existed:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp.write(data)
        staged = Path(tmp.name)
        staged.chmod(0o644)
        staged.replace(path)
    return f'{item["path"]}: ' + ("matches archive" if matches else f"updated HTML, sha256={digest}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--group", choices=["all", "data", "code", "field"], default="all")
    args = p.parse_args()
    items = json.loads((ROOT / "catalog/materials.json").read_text())
    subset = [i for i in items if args.group == "all" or i["group"] == args.group]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for message in pool.map(acquire, subset):
            print(message)


if __name__ == "__main__":
    main()
