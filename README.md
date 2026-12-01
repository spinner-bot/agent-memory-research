# 智能体记忆研究

智能体需要保存哪条证据，何时可以压缩，到了行动时又是否真的使用了它？这个仓库从七篇具名种子论文出发，整理中文技术讲义、带反证的领域综述，以及在工作站实际运行的复现与数据核查。资料检索截至 **2026-12-02**。

**直接阅读**　打开 [研究讲义首页](guide/index.html)，或在其他电脑上下载 [离线阅览包](exports/agent-memory-guide.zip)，解压后用浏览器打开 `guide/index.html`。字体、图表和交互均可离线使用。GitHub 文件视图中可直接阅读下列 Markdown 底稿。

| 研究者想解决的问题 | 阅读入口 |
|---|---|
| 快速区分八类方法、六条实证分歧 | [领域图谱](research/synthesis/landscape.md) |
| 设计一组能说明记忆有没有用的实验 | [方法、指标与术语](research/synthesis/methods.md) |
| 选择有价值且能被证伪的方向 | [方向比较](research/synthesis/directions.md) · [连续压缩后的回取](research/synthesis/recovery.md) · [旧事实与行动](research/synthesis/validity.md) · [跨任务经验拒用](research/synthesis/transfer.md) |
| 检查哪些数字在本机复现、哪里有偏差 | [复现证据](research/synthesis/evidence.md) |
| 引用文献、找到作者代码与公开数据 | [30 条 BibTeX](catalog/references.bib) · [核心来源](catalog/papers.json) · [扩展书目](catalog/field.json) |

## 七篇核心讲义

| 论文 | 可以从中学到什么 | 中文底稿 |
|---|---|---|
| Decision-Aware Memory Cards / CICL | 候选证据的决策效用与真实删除干预 | [CICL](research/notes/cicl.md) |
| Counterfactual Selective Imitation / CSI | 回到同一环境状态比较专家动作 | [CSI](research/notes/csi.md) |
| LLMs Get Lost In Multi-Turn Conversation | 控制同题信息的出现时机，测多轮不可靠性 | [多轮对话](research/notes/lost.md) |
| Scaling Long-Horizon Agent via Context Folding | 用分支和返回控制活跃上下文 | [FoldGRPO](research/notes/fold.md) |
| From Outcomes to Actions / HPO | 用成功轨迹的事后分布做逐步信用分配 | [HPO](research/notes/hpo.md) |
| Choosing Before Acting / CITA | 在执行前估计备选工具调用的价值差 | [CITA](research/notes/cita.md) |
| StateComp | 依据当前状态判断连续历史何时可替换 | [StateComp](research/notes/state.md) |

每份 HTML 包含译题、摘要中文释义、机制图、关键结果、反例或限制、可操作的实验入口。委托另有两处表述为九篇，未提供第 8、9 篇题名；扩展阅读单独编目。

## 已运行的工作

- CICL 合成 v3 表 4，250 题、750 条删减观测。三种 Context F1 均对齐到论文显示精度。表 6 默认入口另有 2,250 条轨迹，VanillaRAG 与 CICL 的相对排序一致，CICL 的绝对 F1 为 0.365667，原表为 0.425。[表 4 逐题数据](experiments/cicl-removal/paired.csv) · [表 6 归档与命令](experiments/cicl-ranking/README.md)
- 多轮对话公开指令集含 627 条。另从查看器归档四类各 900 段对话，严格按模型名与题目匹配后，40 道题上的 SHARDED−FULL 为 −36.70 个百分点。这是公开子集的重分析。[分片统计](experiments/lost-shards/result.json) · [对话分析](experiments/lost-viewer/result.json)
- HPO 成功训练库含 12,607 个训练项和 91,979 条成功轨迹；与 6,125 个测试 ID 字面不重合。StateComp 表 A7 合并主模型与摘要器后，累计 token 节省 52.2694%。这两项分别是数据审计和表格复算。[HPO](experiments/hpo-data/result.json) · [StateComp](experiments/state-tokens/result.json)

## 文件与恢复

| 目录 | 内容 |
|---|---|
| `guide/`、`exports/` | 浏览器讲义、字体和离线阅览包 |
| `catalog/` | 版本、下载地址、指纹、引用与教学图表数据 |
| `materials/downloads/` | 工作站缓存的七份 PDF、抽取文本、扩展原文、数据、运行日志和界面验证截图 |
| `research/notes/`、`research/synthesis/` | 每篇论文的中文底稿、领域图谱和逐方向深查 |
| `research/journal/` | 立项记录、检索命中与淘汰依据、阶段复核 |
| `experiments/` | 复跑脚本、逐项观测、对照数值及结果边界 |
| `tools/`、`specs/` | 获取、构建、验证工具与版本管理规范 |

新工作站使用 Python 3.10+。讲义已生成，浏览不需要 Python。恢复公开材料时，在仓库根目录运行：

```bash
python3 tools/fetch_papers.py
python3 tools/fetch_materials.py
```

下载器逐项核验原文与固定版本数据，动态 HTML 变更会打印新的摘要值。大体积外部文件保存在工作站缓存，远端保留来源、校验和与获取程序。CICL 作者代码由复跑脚本固定到提交。修改讲义底稿后可重新构建：

```bash
python3 -m pip install Markdown==3.10.3
python3 tools/build_guide.py
python3 tools/check_guide.py
python3 tools/package_guide.py
```

首轮材料的选择与局限见 [检索决策](research/journal/02-search-and-decisions.md)。新增论文时沿用具名条目与扩展阅读的编号，并把论文原报、本地复跑与待测设想分别写清楚。
