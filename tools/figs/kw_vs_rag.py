"""Golden example 1: knowledge-wiki vs traditional RAG (two-panel comparison)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="先蒸馏，后只读", sub="KNOWLEDGE WIKI VS TRADITIONAL RAG", accent="green",
        footer="knowledge wiki · 2.8MB SEC 文件 → 212 memories · 查询成本 1/15")

# ---- left panel: traditional RAG (amber) ----
f.panel(40, 150, 530, 452, "amber", label="传统 RAG · 每次提问都搜")
steps_l = [
    ("嵌入原始文档建向量库", ["2.8MB SEC 文件 → 向量 → 存"]),
    ("每次提问嵌入并检索 top-k", ["召回「最相似的片段」，不是事实关系"]),
    ("LLM 用 top-k passage 回答", ["跨文档事实关系拼不出来 → 强行硬编"]),
    ("找不到时返回最相似的", ["「FY2025 营收」→ 硬编一个 FY2023 的数"]),
]
y = 172
for i, (t, lines) in enumerate(steps_l, 1):
    f.card(60, y, 490, 78, "amber", num=i, title=t, lines=lines, tsize=16, bsize=13)
    y += 90
f.raw(f'<rect x="60" y="536" width="490" height="48" rx="10" fill="#FBE1DA" stroke="#DE6A5C" stroke-width="1.8" stroke-dasharray="10 7"/>')
f.txt(305, 556, "四个痛点", 14.5, "#8A3F34", bold=True)
f.txt(305, 575, "跨文档事实丢失 · 答案编造 · 找不到硬答 · 无 audit trail", 12.5, "#8A3F34")

# ---- right panel: knowledge wiki (green) ----
f.panel(630, 150, 530, 452, "green", label="Knowledge Wiki · 先蒸馏后只查")
steps_r = [
    ("五类 agent 一次性蒸馏", ["212 memories · provenance · 冲突保留"]),
    ("构建时整理跨文档事实关系", ["extractor 写 fact → analyzer 核对 → organizer 合并"]),
    ("查询 agent 只读结构化数据", ["_index.md 地图 → 实体文件头 → grep"]),
    ("找不到直说 Not in the wiki", ["点名需要哪份文件，绝不编造"]),
]
y = 172
for i, (t, lines) in enumerate(steps_r, 1):
    f.card(650, y, 490, 78, "green", num=i, title=t, lines=lines, tsize=16, bsize=13)
    y += 90
f.raw(f'<rect x="650" y="536" width="490" height="48" rx="10" fill="#DCF2E7" stroke="#3E9E84" stroke-width="1.8"/>')
f.txt(895, 556, "四个优势", 14.5, "#2A6B58", bold=True)
f.txt(895, 575, "provenance · 冲突保留 · audit trail · 查询成本 1/15", 12.5, "#2A6B58")

# ---- center VS badge ----
f.raw(f'<line x1="570" y1="360" x2="630" y2="360" stroke="{INK}" stroke-width="2" stroke-dasharray="3 5"/>')
f.raw('<g filter="url(#rough)"><circle cx="600" cy="360" r="26" fill="#FFFDF8" stroke="#2B2B33" stroke-width="2.4"/></g>')
f.txt(600, 367, "VS", 19, INK, bold=True)
f.spark(600, 130, 0.8)
f.spark(1146, 620, 0.7, "#3E9E84")

f.save("assets/blog/figures/kw-vs-rag.svg")