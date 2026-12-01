"""Reanalyse released viewer logs, pairing conditions within task and assistant model."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "materials/downloads/data/lost-viewer"
RESULTS = ROOT / "experiments/lost-viewer"
DOMAINS = ["actions", "code", "database", "math"]
MODES = ("full", "concat", "sharded")


def analyse(merge_alias=False):
    cells = defaultdict(lambda: defaultdict(list))
    counts, ids = Counter(), set()
    conflicts = 0
    for domain in DOMAINS:
        path = DATA / (domain + ".jsonl")
        for line in path.read_text().splitlines():
            row = json.loads(line)
            assert row["task"] == domain and row["conv_id"] not in ids
            ids.add(row["conv_id"])
            score, flag = row["score"], row["is_correct"]
            assert score in (None, 0, 1) and flag in (None, True, False)
            if score is not None and flag is not None and score != flag:
                conflicts += 1
            value = score if score is not None else flag
            assert value is not None
            model = row["assistant_model"]
            if merge_alias and model == "llama3.1-8b-inst":
                model = "llama3.1-8b-instruct"
            key = (domain, row["task_id"], model)
            cells[key][row["conv_type"]].append(float(value))
            counts[domain] += 1
    rows = []
    skipped = []
    for (domain, task, model), groups in sorted(cells.items()):
        if not all(groups[mode] for mode in MODES):
            skipped.append([domain, task, model])
            continue
        means = {mode: statistics.mean(groups[mode]) for mode in MODES}
        rows.append({"domain": domain, "task": task, "model": model, **means,
                     **{"n_" + m: len(groups[m]) for m in MODES}})
    return rows, counts, skipped, conflicts


def summarize(rows):
    tasks = defaultdict(list)
    for row in rows:
        tasks[(row["domain"],row["task"])].append(row)
    means = {m: statistics.mean(statistics.mean(x[m] for x in group) for group in tasks.values())
             for m in MODES}
    delta = [statistics.mean(x["sharded"] - x["full"] for x in group) for group in tasks.values()]
    rng = random.Random(20261202)
    samples = sorted(statistics.mean(rng.choices(delta, k=len(delta))) for _ in range(5000))
    return {"matched_task_model_cells": len(rows), "task_clusters": len(tasks),
            "means": means, "sharded_minus_full": statistics.mean(delta),
            "task_cluster_bootstrap_95pct": [samples[125], samples[4874]]}


if __name__ == "__main__":
    rows, counts, skipped, conflicts = analyse()
    with (RESULTS / "cells.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    result = {"source_revision": "b332e84b8abfb7ea337fb22c43e6896d53ef2767",
              "records_by_domain": counts, "unmatched_cells": skipped, "score_flag_disagreements": conflicts,
              "analysis": {d: summarize([r for r in rows if r["domain"] == d]) for d in DOMAINS},
              "all": summarize(rows),
              "alias_sensitivity": summarize(analyse(merge_alias=True)[0])}
    print(json.dumps(result, indent=2))
