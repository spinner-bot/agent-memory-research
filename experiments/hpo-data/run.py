"""Inspect HPO's downloadable success bank and evaluation IDs. Requires zstd."""
from collections import Counter
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "materials/downloads/data/hpo"


def array_items(stream):
    decoder = json.JSONDecoder()
    buffer = ""
    while True:
        block = stream.read(65536)
        buffer += block
        while True:
            buffer = buffer.lstrip()
            if buffer.startswith(("[", ",")):
                buffer = buffer[1:]
                continue
            if buffer.startswith("]"):
                if buffer[1:].strip() or stream.read().strip():
                    raise ValueError("Unexpected data after JSON array")
                return
            if not buffer:
                break
            try:
                item, end = decoder.raw_decode(buffer)
            except json.JSONDecodeError:
                if not block:
                    raise
                break
            yield item
            buffer = buffer[end:]
        if not block:
            raise ValueError("Incomplete JSON array")


def main():
    test = json.loads((DATA / "test_data.json").read_text())
    test_ids = {x["item_id"] for x in test}
    ids, bank_sizes, rewards = set(), Counter(), Counter()
    n = 0
    with subprocess.Popen(["zstd", "-dc", str(DATA / "train_data.jsonl.zst")],
                          stdout=subprocess.PIPE, text=True, encoding="utf-8") as proc:
        for item in array_items(proc.stdout):
            ids.add(item["item_id"])
            n += 1
            successes = item.get("success", [])
            bank_sizes[len(successes)] += 1
            rewards.update(s.get("reward") for s in successes)
        if proc.wait():
            raise RuntimeError("zstd decompression failed")
    print(json.dumps({"archive_format": "single JSON array", "training_records": n,
                      "unique_training_ids": len(ids), "test_records": len(test),
                      "unique_test_ids": len(test_ids), "overlapping_item_ids": len(ids & test_ids),
                      "success_bank_size_histogram": dict(sorted(bank_sizes.items())),
                      "success_bank_reward_counts": rewards}, indent=2))


if __name__ == "__main__":
    main()
