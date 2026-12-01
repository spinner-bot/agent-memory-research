"""Re-run the synthetic-v3 removal experiment in Table 4 of CICL v4 on CPU."""
import csv
import json
import os
from pathlib import Path
import random
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "materials/downloads/code/CICL"
RAW = ROOT / "materials/downloads/runs/cicl-v3"
REVISION = "14fa65840b84e5a816baeac5e80b2076f12c950f"
URL = "https://github.com/stephen-guan-researcher/CICL.git"


def main():
    if not SOURCE.exists():
        SOURCE.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", URL, str(SOURCE)], check=True)
        subprocess.run(["git", "-C", str(SOURCE), "checkout", "--detach", REVISION], check=True)
    head = subprocess.check_output(["git", "-C", str(SOURCE), "rev-parse", "HEAD"], text=True).strip()
    if head != REVISION:
        raise RuntimeError(f"Expected {REVISION}, found {head}")
    subprocess.run(["git", "-C", str(SOURCE), "diff", "--quiet", "HEAD"], check=True)
    sys.path.insert(0, str(SOURCE))
    from cicl_agent.benchmarks.synthetic_v3 import generate_synthetic_benchmark_v3
    from cicl_agent.runners.experiment_suite import causal_removal

    repo, tasks = generate_synthetic_benchmark_v3(RAW / "data", 50, 5, 7)
    rows = causal_removal(repo, tasks, RAW / "output", 400, seed=11)
    by_rule = {}
    items = {t["id"]: t for t in map(json.loads, tasks.read_text().splitlines())}
    for row in rows:
        rule = items[row["task_id"]]["metadata"]["rule_index"]
        by_rule.setdefault(rule, {}).setdefault(row["condition"], []).append(row["context_f1"])
    assert len(by_rule) == 50 and len(rows) == 750
    rng = random.Random(20261202)
    deltas = [statistics.mean(x["full"]) - statistics.mean(x["remove_top"]) for x in by_rule.values()]
    bootstrap = sorted(statistics.mean(rng.choices(deltas, k=len(deltas))) for _ in range(5000))
    with (RAW / "output/causal_removal_summary.csv").open() as f:
        observed = {row["method"]: float(row["context_f1"]) for row in csv.DictReader(f)}
    published = {"CICL_full": 0.245, "CICL_remove_random": 0.205, "CICL_remove_top": 0.0}
    result = {"revision": head, "python": sys.version.split()[0], "hash_seed": os.getenv("PYTHONHASHSEED"),
              "generator_seed": 7, "removal_seed": 11, "budget": 400, "rules": 50, "tasks": 250,
              "local_context_f1": observed, "paper_table_4": published,
              "full_minus_top_cluster_bootstrap_95pct": [bootstrap[125], bootstrap[4874]],
              "bootstrap_unit": "rule, 5000 paired resamples, seed 20261202"}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
