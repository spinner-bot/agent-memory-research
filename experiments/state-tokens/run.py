"""Recalculate StateComp Table A7 from its four domain totals, without model inference."""
import json

# Columns: domain, task count, baseline tokens, agent tokens, summary tokens.
ROWS = [
    ("Code", 80, 109624178, 66919305, 77381),
    ("Office", 50, 59924344, 26475291, 43653),
    ("Security", 60, 358590823, 159586199, 267966),
    ("Web", 70, 170027887, 79703907, 165664),
]


def summarize(rows):
    tasks = sum(row[1] for row in rows)
    baseline = sum(row[2] for row in rows)
    agent = sum(row[3] for row in rows)
    summary = sum(row[4] for row in rows)
    return {"tasks": tasks, "baseline": baseline, "agent": agent, "summary": summary,
            "total": agent + summary, "saving_pct": round(100 * (1 - (agent + summary) / baseline), 4)}


if __name__ == "__main__":
    print(json.dumps({"source": "arXiv:2609.27298v1, Table A7",
                      "all": summarize(ROWS),
                      "by_domain": {r[0]: summarize([r]) for r in ROWS}}, indent=2))
