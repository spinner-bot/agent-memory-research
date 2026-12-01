# 哪些结果在这台工作站上得到了验证？

两组 CICL 实验从作者代码启动；复算作者发布的多轮对话轨迹后，另对公开指令集、成功轨迹库和论文表格做了三项检查。下面的对照保留了复跑差异，便于判断哪种主张可作为新项目的起点。

## CICL 的删减消融复现到三位小数

固定作者仓库 14fa658、Python 3.10.12、合成 v3 生成种子 7、随机删减种子 11。50 条规则各派生 5 道评估题。每题在预算 400 下配对运行三个条件，共 750 条观测。

| 表 4 条件 | 原文 Context F1 | 本地 Context F1 |
|---|---:|---:|
| 保留选集 | 0.245 | 0.245000 |
| 随机删一个 | 0.205 | 0.204571 |
| 删效用最高者 | 0.000 | 0.000000 |

三个值在论文给出的精度内一致。按规则簇重抽样 5,000 次，保留减去删最高项的 95% 百分位区间是 [0.239, 0.250]。这是模拟器内的证据集合分数。[执行脚本](../../experiments/cicl-removal/run.py) · [750 条配对记录](../../experiments/cicl-removal/paired.csv) · [摘要 JSON](../../experiments/cicl-removal/result.json) · [原文表 4](https://arxiv.org/html/2606.08151v4)

## 更换为主实验入口后，表 6 只部分对齐

沿用生成的同一批 250 题，以作者默认 runner 串行执行九种选择器，预算改为 120。完整运行记录了 2,250 条轨迹。VanillaRAG 的 F1 仍高于 CICL，但若干绝对数值不符。

| 选择器 | 表 6 v3 | 本地 Context F1 | 本地减论文 |
|---|---:|---:|---:|
| CICL | 0.425 | 0.365667 | −0.059333 |
| VanillaRAG | 0.525 | 0.519724 | −0.005276 |
| AutoContextKG | 0.406 | 0.405695 | −0.000305 |
| OracleGold | 1.000 | 1.000000 | 0 |

差值以论文三位小数为参照。已核对预算、评估题数、版本与数据生成参数。作者的默认 runner 将之前多个选择器的运行作为后续历史，并在 CICL 步之后把运行记忆写回图；表 4 的删减入口有自己的历史构造。公开源码提交在 2026-06，采用的论文 v4 在 2026-09。未取得主表生成时的逐项输出，无法把偏差归因于种子、历史或实现差异中的某一个。保留原始运行供定位。[九种选择器结果](../../experiments/cicl-ranking/metrics.csv) · [原始日志归档](../../experiments/cicl-ranking/run-logs.tar.gz) · [重跑说明](../../experiments/cicl-ranking/README.md)

## 多轮对话的公开结果子集

从作者查看器读取四类、共 3,600 段日志，按原始模型名与题目匹配三种输入条件。逐域的 SHARDED−FULL 绝对差为动作 −42.00、代码 −17.00、数据库 −58.67、数学 −29.14 个百分点。先在题内平均模型，再等权汇总 40 道题，总差 −36.70 个百分点。每域仅十道可见样题，结论限定在该公开子集。两种读数均存在时 score 与 is_correct 无冲突。详细导读区分了精选样本、模型别名与论文原始口径。[对话导读](../../guide/lost.html) · [运行脚本](../../experiments/lost-viewer/run.py) · [配对结果](../../experiments/lost-viewer/result.json)

## 三项独立的低成本核查

| 检查对象 | 操作 | 结果 / 证据边界 |
|---|---|---|
| Lost in Conversation 指令集 | 固定 HF 版本，按任务逐条统计 shards | 627 条，六类；这些输入没有模型得分 |
| HPO 成功库 | 流式解压并解析训练数组、比对测试 ID | 12,607 个训练项、91,979 条成功轨迹；6,125 个测试 ID 与训练 ID 无字面交集 |
| StateComp 表 A7 | 从四个领域的 agent/summary 明细重算 | 698,167,232 → 333,239,366 tokens，节省 52.2694%；没有运行路由模型 |

公开指令集、HPO 训练包及二者的固定 SHA-256 均已归档。StateComp 算术依据附录的汇总值，无法从这些计数计算逐题区间。[Lost 数据统计](../../experiments/lost-shards/result.json) · [HPO 核查](../../experiments/hpo-data/result.json) · [StateComp 核查](../../experiments/state-tokens/result.json)

## 在仓库根目录重跑

```bash
python3 tools/fetch_papers.py
python3 tools/fetch_materials.py --group data
PYTHONHASHSEED=0 python3 experiments/cicl-removal/run.py
python3 experiments/lost-shards/run.py
python3 experiments/lost-viewer/run.py
python3 experiments/hpo-data/run.py
python3 experiments/state-tokens/run.py
```

HPO 核查另需系统命令 zstd。CICL 第一次运行会获取固定版本作者代码；已有对应缓存时可离线运行。表 6 的脚本入口与参数见上方“重跑说明”。每个实验的 stdout 可与仓库中的结果对照。

## 重训练的可行性

CSI 需要可还原的三种环境和离线专家；CITA 还需要配对语料与工具图。FoldGRPO 的公开重实现依赖搜索索引及执行环境，HPO 依赖 AgentGym 等服务。StateComp 完整标签、权重与作者运行轨迹本轮未核实。工作站检查时八张 GPU 均已有显存占用。本轮选择能用 CPU 验证的论文主张，保留公开入口与环境说明。[FoldAgent](https://github.com/sunnweiwei/FoldAgent) · [HPO](https://github.com/Jiangzs1028/hpo) · [StateComp](https://arxiv.org/abs/2609.27298v1)
