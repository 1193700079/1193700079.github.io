"""kw-store: memory store directory tree + entity file example with provenance / CONFLICT."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY, esc

f = Fig(title="212 条记忆，条条带出处", sub="MEMORY STORE · PROVENANCE [SOURCE | AS-OF]", accent="blue",
        footer="memory store/ · 212 memories · 1,227,185 bytes · 1096 versions · 被取代的数字带日期保留，不删除")

# ---- left: directory tree ----
f.panel(40, 150, 430, 452, "blue", label="memory store/ 目录")
f.txt(64, 186, "212 memories · 1,227,185 bytes · 1096 versions", 12, MUTED, anchor="start")
tree = [
    ("├── _index.md", None, None),
    ("├── _schema.md", None, None),
    ("├── SKILL.md", None, None),
    ("├── escalations.md", None, None),
    ("├── entities/", "121 files", "#3E7CB1"),
    ("├── relations/", "29 files", "#3E9E84"),
    ("├── metrics/", "29 files", "#D99A34"),
    ("└── open_questions/", "29 files", "#DE6A5C"),
]
y = 216
for name, cnt, col in tree:
    f.txt(64, y, name, 13.5, col or BODY, anchor="start")
    if cnt:
        f.txt(446, y, cnt, 12, col, anchor="end")
    y += 30
f.raw('<rect x="60" y="470" width="390" height="112" rx="10" fill="#FBEFD2" stroke="#D99A34" stroke-width="1.6"/>')
f.txt(255, 498, "provenance: [source | as-of]", 14, INK, bold=True)
f.txt(255, 522, "每条 fact 带来源文档与 as-of 日期", 12.5, BODY)
f.txt(255, 544, "被取代的数字带日期保留，不删除", 12.5, BODY)
f.txt(255, 566, "两源分歧 → CONFLICT: 标记保留", 12.5, BODY)

# ---- right: entity file example ----
f.panel(510, 150, 650, 452, "green", label="entities/acquisition-consideration.md（示意）")
f.txt(534, 192, "Current picture", 14, INK, bold=True, anchor="start")
f.raw(f'<text x="534" y="224" font-family="LXGW WenKai" font-size="12.5" fill="{BODY}">- Final consideration: $46.50 per share '
      f'<tspan fill="#2A6B58">[8k-merger-announcement | as-of 2024-05-13]</tspan></text>')
f.raw(f'<text x="534" y="256" font-family="LXGW WenKai" font-size="12.5" fill="{BODY}">- Was $44.00 per share until 2024-05-13, per '
      f'<tspan fill="#2A6B58">[proxy-defm14a | as-of 2024-08-22]</tspan></text>')
f.raw(f'<text x="534" y="288" font-family="LXGW WenKai" font-size="12.5" fill="{BODY}">- <tspan fill="#B0700F" font-weight="bold">CONFLICT:</tspan> '
      f'centerview-letter says $46.50 final;</text>')
f.txt(546, 310, "two sources still show $44.00 current (superseded)", 12.5, BODY, anchor="start")
f.txt(534, 342, "- Superseded figures are kept with dates, not deleted", 12.5, MUTED, anchor="start")
f.raw('<line x1="534" y1="368" x2="1136" y2="368" stroke="#C9C2B0" stroke-width="1.4" stroke-dasharray="2 6"/>')
f.txt(534, 396, "每个 fact = 数值 + [source | as-of] 出处", 13, BODY, anchor="start")
f.txt(534, 422, "旧值不删：带日期保留，标 superseded", 13, BODY, anchor="start")
f.txt(534, 448, "两源分歧 → CONFLICT: 标记保留", 13, BODY, anchor="start")
f.pill(534, 480, "provenance: [source | as-of]", accent="amber", size=13, h=30)
f.txt(534, 540, "查询 agent 读实体文件即拿到出处，不必重读原始文档", 12.5, MUTED, anchor="start")
f.txt(534, 564, "1096 versions 全部带来源与 as-of 日期", 12.5, MUTED, anchor="start")

f.spark(1150, 130, 0.8)
f.spark(56, 624, 0.7, "#3E9E84")
f.save("assets/blog/figures/kw-store.svg")