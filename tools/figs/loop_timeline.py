"""loop-timeline: vertical spine, ten nodes 2018 -> 2026, side note on the 2026 cluster."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="2018 → 2026 循环路线", sub="FIG. C · 循环这条路线上被反复回答的十个节点", accent="amber",
        footer="按发表时间排列 · 2018 起点，2025 两条分支，2026 收束到成本与训练稳定性")

nodes = [
    ("2018", "Universal Transformers", "把循环写进 Transformer 的起点", "blue"),
    ("2025", "Huginn / Ouro", "中间层循环，全网络循环两条分支成形", "blue"),
    ("2026", "Iso-Depth Scaling Laws", "一次循环值多少参数", "amber"),
    ("2026", "Parcae", "用谱范数约束多轮迭代", "amber"),
    ("2026", "Looped Models Done Right", "只循环中间层 / 每轮重注入", "amber"),
    ("2026", "SMELT", "算力预算对齐后再比一次", "amber"),
    ("2026", "Dory1.0-4B", "一套权重，弹性深度", "amber"),
    ("2026", "LoopRes", "已训好的模型也能改造成循环", "amber"),
    ("2026", "Mixture-of-Loops", "把 KV 当循环记忆", "amber"),
    ("2026", "LoopCD / Recirculation", "中间结果与深层表示的再利用", "amber"),
]
f.raw(f'<line x1="150" y1="140" x2="150" y2="600" stroke="{INK}" stroke-opacity="0.35" stroke-width="1.6"/>')
y = 152
for year, name, desc, acc in nodes:
    a = PAL[acc][0]
    f.txt(118, y, year, 13, a, bold=True, anchor="end")
    f.raw(f'<circle cx="150" cy="{y-4}" r="5.5" fill="#FDFAF2" stroke="{a}" stroke-width="2.2"/>')
    f.txt(172, y, name, 14.5, INK, bold=True, anchor="start")
    f.txt(470, y, desc, 12.5, MUTED, anchor="start")
    y += 46

# ---- side note: the 2026 cluster ----
f.raw('<rect x="860" y="150" width="300" height="150" rx="12" fill="#FBEFD2" stroke="#D99A34" stroke-width="1.8"/>')
f.txt(1010, 186, "2026 · 八篇集中出现", 15, INK, bold=True)
f.txt(1010, 216, "问题从「能不能循环」", 12.5, BODY)
f.txt(1010, 238, "变成「循环几次、怎么算得过账」", 12.5, BODY)
f.path_arrow("M 720,262 Q 790,262 856,240", PAL["amber"][0], sw=2.0, dash="6 5", rough=True)

f.spark(1150, 130, 0.8)
f.spark(56, 624, 0.7, "#3E7CB1")
f.save("assets/blog/figures/loop-timeline.svg")