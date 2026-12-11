"""kw-cost: build cost breakdown bars + query cost comparison + breakeven band."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="构建一次，查询便宜", sub="BUILD COST VS QUERY COST · KNOWLEDGE WIKI", accent="green",
        footer="总计 list $16.03 · priced $4.39（tokens only）· budget $60 · 回本点约 240 次查询")

# ---- left: build cost ----
f.panel(40, 150, 620, 310, "amber", label="构建 wiki 一次 · core 档 · 23 分钟")
rows = [("extractor × 25", 3.50), ("resolver × 1", 0.28), ("analyzer × 25（最贵）", 11.50),
        ("organizer × 1", 0.54), ("lead agent", 0.21)]
y = 190
for name, v in rows:
    f.txt(60, y + 14, name, 12.5, BODY, anchor="start")
    f.bar(230, y, 330, 18, v / 11.50, "blue")
    f.txt(568, y + 14, f"list ${v:.2f}", 12.5, INK, bold=True, anchor="start")
    y += 44
f.txt(350, 440, "总计 list $16.03 · priced $4.39（tokens only）· budget $60", 12.5, MUTED)

# ---- right: query cost ----
f.panel(700, 150, 460, 310, "green", label="单次回答成本 · wiki vs 原始文档")
f.txt(720, 204, "查询 knowledge wiki", 12.5, BODY, anchor="start")
f.bar(720, 214, 400, 18, 0.06, "green")
f.txt(752, 228, "$0.003–0.006", 12.5, "#2A6B58", bold=True, anchor="start")
f.txt(720, 274, "查询原始文档（baseline）", 12.5, BODY, anchor="start")
f.bar(720, 284, 400, 18, 1.0, "amber")
f.txt(1112, 298, "$0.086", 12.5, "#FFFFFF", bold=True, anchor="end")
f.txt(930, 344, "约 1/15 价差", 14.5, "#2A6B58", bold=True)
f.txt(930, 368, "README 基准：Haiku 5.5 on wiki 91.9 ± 0.7", 12.5, MUTED)
f.txt(930, 388, "vs Sonnet 5.5 raw 92.8 ± 0.5", 12.5, MUTED)

# ---- breakeven band ----
f.raw('<rect x="40" y="486" width="1120" height="116" rx="12" fill="#DCEBF7" stroke="#3E7CB1" stroke-width="1.8"/>')
f.txt(600, 516, "回本点约 240 次查询", 16, "#2A5580", bold=True)
f.txt(600, 542, "$16.03 构建成本 ÷ $0.068 单次节省（$0.086 raw − $0.018 wiki）≈ 235 次", 12.5, BODY)
f.txt(600, 564, "README 基准：构建平均 $19，240 问回本；超过 240 次查询后每次省约 $0.08", 12.5, BODY)

f.spark(1150, 130, 0.8)
f.spark(56, 624, 0.7, "#3E9E84")
f.save("assets/blog/figures/kw-cost.svg")