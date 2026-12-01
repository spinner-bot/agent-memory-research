# CICL 合成 v3 · 表 6 默认入口

先在项目根目录执行 `PYTHONHASHSEED=0 python3 experiments/cicl-removal/run.py`，得到固定作者 checkout 和 50×5 合成评估集。下面在同一个作者 checkout 内运行预算 120 的默认比较，不载入另训的蒸馏权重。每次使用新的输出目录，避免作者日志追加。

```bash
cd materials/downloads/code/CICL
out=$(mktemp -d ../../runs/cicl-v3/main120-rerun.XXXXXX)
PYTHONHASHSEED=0 python3 -m cicl_agent.runners.runner \
  --repo ../../runs/cicl-v3/data/repo \
  --tasks ../../runs/cicl-v3/data/tasks.jsonl \
  --output "$out" --budget 120
cat "$out/metrics.csv"
```

本机首次运行目录为 `materials/downloads/runs/cicl-v3/main120/`。提交的 `metrics.csv` 是官方 runner 直接生成的汇总，`run-logs.tar.gz` 保留其全部五份输出及标准输出。平均运行时间为机器测量，重跑时自然会波动。数据切片、结果对照、尚未对齐的绝对值见 [复现核查](../../guide/evidence.html)。作者未随公开仓库发布其所有生成结果。[固定源代码](https://github.com/stephen-guan-researcher/CICL/tree/14fa65840b84e5a816baeac5e80b2076f12c950f)
