"""Audit the released Lost in Conversation shard dataset without running a model."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import statistics
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "materials/downloads/data/lost.json"
REVISION = "b6b71f418423c61cef0f439c610a4a655cc0e2d5"
URL = f"https://huggingface.co/datasets/microsoft/lost_in_conversation/resolve/{REVISION}/lost_in_conversation.json"
SHA = "692d588c17c878dce1593c816e0d755582b6e73ae0f6c2fb5148defab2082b9f"


def main():
    raw = DATA.read_bytes() if DATA.exists() else urllib.request.urlopen(URL, timeout=120).read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Dataset digest mismatch")
    if not DATA.exists():
        DATA.parent.mkdir(parents=True, exist_ok=True)
        DATA.write_bytes(raw)
    groups = defaultdict(list)
    for row in json.loads(raw):
        groups[row["task"]].append(len(row["shards"]))
    result = {}
    for task, counts in sorted(groups.items()):
        result[task] = {"n": len(counts), "median": statistics.median(counts),
                        "shards": dict(sorted(Counter(counts).items()))}
    print(json.dumps({"url": URL, "sha256": SHA, "records": sum(map(len, groups.values())),
                      "by_task": result}, indent=2))


if __name__ == "__main__":
    main()
