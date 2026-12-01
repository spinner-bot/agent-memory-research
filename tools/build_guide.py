"""Build the offline Chinese research guide. Requires Python-Markdown 3.10.3."""
from html import escape
import json
import os
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

import markdown
from markdown.extensions.toc import slugify_unicode

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "guide"
PAPERS = json.loads((ROOT / "catalog/papers.json").read_text())
TEACHING = json.loads((ROOT / "catalog/teaching.json").read_text())
SYNTHESIS = {
    "landscape": ("领域图谱", "研究分支与测量"),
    "directions": ("选题评估", "优先级与反证"),
    "recovery": ("连续压缩与回取", "研究方向"),
    "validity": ("旧事实的行动资格", "研究方向"),
    "transfer": ("跨任务经验拒用", "研究方向"),
    "methods": ("实验方法", "指标与双语术语"),
    "evidence": ("工作站核查", "复现与数据"),
}


def link(href, label, current=False):
    selected = ' aria-current="page"' if current else ""
    return f'<a href="{escape(href, quote=True)}"{selected}>{escape(label)}</a>'


def frame(slug, title, hero, body):
    nav = " ".join(link(f"{key}.html", label, key == slug) for key, label in
                   [("index", "研读入口"), ("landscape", "领域图谱"), ("directions", "选题评估"), ("sources", "资料索引")])
    (OUT / f"{slug}.html").write_text(f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · 智能体记忆研究</title><link rel="stylesheet" href="assets/guide.css">
<script src="assets/guide.js" defer></script></head><body>
<a class="skip" href="#main">跳至正文</a><header class="top"><div class="wrap"><a class="brand" href="index.html">智能体记忆研究</a><nav class="nav" aria-label="主导航">{nav}</nav></div></header>
{hero}<main id="main" class="wrap">{body}</main>
<footer class="foot"><div class="wrap">{link('index.html','返回研读入口')} {link('methods.html','实验方法与术语')} {link('sources.html','原文与数据')} · 2026-12-02</div></footer></body></html>
""", encoding="utf-8")


def hero(title, lead, label, actions=""):
    return (f'<section class="hero"><div class="wrap"><div class="meta">{escape(label)}</div>'
            f'<h1>{escape(title)}</h1><p class="intro">{escape(lead)}</p>'
            f'<div class="actions">{actions}</div></div></section>')


def parse_article(path):
    title, lead, rest = path.read_text().strip().split("\n\n", 2)
    md = markdown.Markdown(extensions=["tables", "toc", "fenced_code"],
                           extension_configs={"toc": {"slugify": slugify_unicode}})
    body = md.convert(rest)
    def rebase(m):
        url = m.group(1)
        parsed = urlsplit(url)
        if parsed.scheme or url.startswith("#"):
            return m.group(0)
        target = path.parent / unquote(parsed.path)
        rel = os.path.relpath(target.resolve(), OUT)
        return f'href="{escape(rel)}"'
    body = re.sub(r'href="([^"]+)"', rebase, body)
    body = body.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
    toc = "".join(link("#" + s["id"], s["name"]) for s in md.toc_tokens)
    return title.removeprefix("# "), lead.replace("**", ""), body, toc


def chart(spec):
    title, caption, *pairs, limit = spec
    bars = []
    for label, value in zip(pairs[::2], pairs[1::2]):
        width = 100 * float(value) / limit
        bars.append(f'<div class="bar"><span>{escape(label)}</span><span aria-hidden="true" class="track">'
                    f'<i style="width:{width:.2f}%"></i></span><output>{escape(value)}</output></div>')
    return f'<figure class="chart"><h2>{escape(title)}</h2><p>{escape(caption)}</p>{"".join(bars)}</figure>'


def article(slug, paper=None):
    kind = "notes" if paper else "synthesis"
    path = ROOT / "research" / kind / f"{slug}.md"
    title, lead, text, toc = parse_article(path)
    extra = ""
    actions = ""
    panel = ""
    if paper:
        data = TEACHING[slug]
        label = f'{paper["id"]} · {data["short"]} · {paper["edition"]}'
        actions = link(paper["source"], "原始出版记录") + link(paper["pdf"], "官方 PDF")
        if paper["code"]:
            actions += link(paper["code"], "作者代码")
        steps = "".join(f"<li>{escape(step)}</li>" for step in data["steps"])
        panel = (f'<section class="panel"><h2>{escape(data["title"])}</h2><p class="muted" lang="en">'
                 f'{escape(paper["title"])}</p><p><strong>中文摘要释义</strong>　{escape(data["abstract"])}</p>'
                 f'<ol class="flow" aria-label="方法流程">{steps}</ol></section>')
        extra = chart(data["plot"])
        if slug == "cicl":
            extra += """<section class="exercise"><h2>改变预算，比较证据 F1</h2>
<p>论文表 5 的合成 v3，仅四个已测预算点。</p>
<label for="budget">证据预算 · <output id="budget-value">120 tokens</output></label>
<input type="range" id="budget" min="0" max="3" value="1" aria-label="四档已测预算">
<p id="budget-result" aria-live="polite">CICL 0.425 · VanillaRAG 0.525 · 差 -0.100</p></section>"""
    else:
        label = "研究综述 · " + SYNTHESIS[slug][1]
        if slug == "landscape":
            panel = """<section class="panel"><h2>一条记忆要经过的四个位置</h2>
<ol class="flow"><li>写入来源与时间</li><li>更新或压缩</li><li>召回并交给策略</li><li>动作与后果</li></ol>
<p>在每个位置固定其余环节，才能区分丢失、漏检索和未使用。</p></section>"""
        elif slug == "methods":
            extra = """<section class="exercise"><h2>错误动作有多贵？</h2>
<p>沿用正文的虚构配对样本：每百题救回 12 题、伤害 9 题。</p>
<label for="loss-weight">一次伤害相当于几次获益 · <output id="loss-value">2</output></label>
<input id="loss-weight" type="range" min="0" max="4" value="2" step="0.25">
<p id="net-value" aria-live="polite">每百题净效用 −6.00</p></section>"""
    aside = (f'<aside class="aside" aria-label="本页索引"><b>本页内容</b>{toc}<hr>'
             f'{link(os.path.relpath(path, OUT), "查看研读底稿")}{link("sources.html","查看资料索引")}</aside>')
    body = f'<div class="reading"><article>{panel}<div class="prose">{text}</div>{extra}</article>{aside}</div>'
    frame(slug, title, hero(title, lead, label, actions), body)


def card(href, label, title, desc, group=None):
    attr = f' data-group="{escape(group)}"' if group else ""
    return (f'<a class="card" href="{escape(href)}"{attr}><small>{escape(label)}</small>'
            f'<strong>{escape(title)}</strong><p>{escape(desc)}</p></a>')


def home():
    header = """<section class="hero homehero"><div class="wrap"><div><div class="meta">研究导读 · 2026 年 12 月</div>
<h1>智能体如何<br>使用记忆？</h1><p class="intro">从七篇核心论文出发，沿着证据的写入、取舍与使用，追踪记忆怎样改变下一步动作。</p>
<div class="actions"><a href="landscape.html">阅读领域图谱 →</a><a href="directions.html">比较研究方向 →</a></div></div>
<div class="heroMap"><div><strong>留什么</strong><span>证据单元、压缩时机与工作窗口</span></div>
<div><strong>怎样用</strong><span>多轮决策、候选工具与跨题经验</span></div>
<div><strong>如何测</strong><span>同状态干预、任务回报与累计成本</span></div></div></div></section>"""
    pathways = [
        ("landscape", "领域图谱", "八种记忆机制", "按载体和读写方式理解路线，比较六处分歧。"),
        ("methods", "实验方法", "从召回到行动", "用一个配对计算例拆分获益、受害与净回报。"),
        ("directions", "选题评估", "三个可证伪的方向", "对照最接近的工作、负面结果及下一项实验。"),
    ]
    cards = "".join(card(s + ".html", l, t, desc) for s, l, t, desc in pathways)
    filters = "".join(f'<button type="button" data-filter="{g}" aria-pressed="{str(g=="全部").lower()}">{g}</button>'
                      for g in ["全部", "工作记忆", "训练信号", "行为诊断"])
    papers = []
    for p in PAPERS:
        d = TEACHING[p["slug"]]
        title, *_ = parse_article(ROOT / "research/notes" / (p["slug"] + ".md"))
        papers.append(card(p["slug"] + ".html", p["id"] + " · " + d["group"], d["short"], title, d["group"]))
    research = card("evidence.html", "工作站结果", "复现与数据核查", "逐任务消融、未对齐的指标、原始数据及重跑方法。")
    sources = card("sources.html", "原始资料", "书目与下载", "七篇核心和扩展研究的固定版本、PDF 与公开实现。")
    frame("index", "研读入口", header,
          f'<section class="section"><h2>阅读路径</h2><div class="shelf">{cards}</div></section>'
          f'<section class="section"><h2>核心论文</h2><div class="filter" aria-label="按研究分支筛选">{filters}</div>'
          f'<div class="shelf">{"".join(papers)}</div></section><section class="section"><h2>可复核材料</h2>'
          f'<div class="shelf">{research}{sources}</div></section>')


def sources():
    paperlist = []
    for p in PAPERS:
        row = link(p["source"], p["title"]) + " · " + link(p["pdf"], "PDF") + " · " + link(p["slug"] + ".html", "中文讲义")
        if p["code"]:
            row += " · " + link(p["code"], "代码")
        paperlist.append(f'<li>{row}<small>{escape(p["authors"])} · {escape(p["edition"])}</small></li>')
    other = []
    fields = json.loads((ROOT / "catalog/field.json").read_text())
    for row in fields:
        refs = link(row["source"], row["title"])
        if row["fulltext"]:
            refs += " · " + link(row["fulltext"], "研读全文")
        other.append(f'<li>{refs}<small>{escape(row["authors"][0])} 等 · {escape(row["source"].split("/")[-1])}</small></li>')
    body = (f'<h2>核心论文</h2><ol class="source-list">{"".join(paperlist)}</ol>'
            f'<h2>扩展阅读</h2><ol class="source-list">{"".join(other)}</ol>'
            '<h2>恢复本地资料</h2><p>在仓库根目录运行以下命令。PDF、数据与外部快照保存在 '
            '<code>materials/downloads/</code>。</p><pre><code>python3 tools/fetch_papers.py\npython3 tools/fetch_materials.py</code></pre>'
            + link("../catalog/references.bib", "导出 BibTeX") + " · " + link("../catalog/pdf-digests.json", "原文指纹") + " · " + link("../catalog/materials.json", "补充材料指纹")
            + " · " + link("../research/journal/search-results.json", "检索记录"))
    lead = f"七篇具名种子与 {len(fields)} 篇扩展研究。委托中另提两篇，未给出题名。扩展阅读独立编目。"
    frame("sources", "书目与下载", hero("书目与下载", lead, "研究资料"), body)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for p in PAPERS:
        article(p["slug"], p)
    for slug in SYNTHESIS:
        article(slug)
    sources()
    home()
