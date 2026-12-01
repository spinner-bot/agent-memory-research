"""Fetch core PDFs and verify the archived bytes. Run from any directory."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog"
DEST = ROOT / "materials/downloads/papers"


def fetch(paper, expected):
    name = paper["slug"] + ".pdf"
    target = DEST / name
    if not target.exists():
        with urllib.request.urlopen(paper["pdf"], timeout=90) as response:
            data = response.read()
        if not data.startswith(b"%PDF-") or b"%%EOF" not in data[-2048:]:
            raise ValueError(f"Invalid PDF: {name}")
    else:
        data = target.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if expected and digest != expected[name]["sha256"]:
        raise ValueError(f"Digest differs from archive: {name}")
    if not target.exists():
        with tempfile.NamedTemporaryFile(dir=DEST, delete=False) as out:
            out.write(data)
        staged = Path(out.name)
        staged.chmod(0o644)
        staged.replace(target)
    return name, {"bytes": len(data), "sha256": digest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true", help="create the initial digest manifest")
    args = parser.parse_args()
    manifest = CATALOG / "pdf-digests.json"
    if args.record and manifest.exists():
        parser.error("manifest already exists")
    expected = {} if args.record else json.loads(manifest.read_text())
    papers = json.loads((CATALOG / "papers.json").read_text())
    DEST.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        results = dict(pool.map(lambda paper: fetch(paper, expected), papers))
    if args.record:
        manifest.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    for name, details in results.items():
        print(name, details["bytes"], details["sha256"])


if __name__ == "__main__":
    main()
