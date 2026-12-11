"""Qwen4 v1.0 scorecard: 5 benchmark rows (3 bars each) + agentic/humaneval/macro cards."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY, tw

f = Fig(title="v1.0 成绩卡 · 8 套件 681 题", sub="STOCK T=1 VS LOOPED T=3 VS T=3+LOOPCD-HIDDEN (ω=0.15, FIRST-PASS REF)",
        accent="purple",
        footer="FP8 推理 · vLLM 0.19.1rc1 · 对称 stop-only 评分 · 数字为 v1.0 原始报告（12 月 7 日更新前的口径）")

# ---- legend ----
for x, acc, lab in [(60, None, "Stock T=1"), (220, "blue", "Looped T=3"), (390, "purple", "T=3 + LoopCD")]:
    fill = "#E7E1D2" if acc is None else PAL[acc][1]
    stroke = "#C9C2B0" if acc is None else PAL[acc][0]
    f.raw(f'<rect x="{x}" y="130" width="14" height="14" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
    f.txt(x + 22, 142, lab, 12, BODY, anchor="start")

rows = [
    ("LiveCodeBench v6 (60)", 48.3, 66.7, 65.0, "+18.3pp（+14 / −3）", "#2A6B58"),
    ("LCB Hard 33 (33)", 18.2, 30.3, 33.3, "+12.1pp", "#2A6B58"),
    ("AIME 2024 (30)", 86.7, 93.3, 90.0, "+6.7pp（+2 / −0）", "#2A6B58"),
    ("AIME 2025 (30)", 86.7, 90.0, 90.0, "+3.3pp · token −13.9%", "#2A5A86"),
    ("BFCL 工具调用 (120)", 90.0, 93.3, 92.5, "+3.3pp", "#2A6B58"),
]
y = 158
for name, a, b, c, delta, dcol in rows:
    f.txt(40, y + 14, name, 12.5, INK, bold=True, anchor="start")
    for i, (v, acc) in enumerate([(a, None), (b, "blue"), (c, "purple")]):
        by = y + 20 + i * 17
        w = v * 3.2
        fill = "#E7E1D2" if acc is None else PAL[acc][1]
        stroke = "#C9C2B0" if acc is None else PAL[acc][0]
        tc = BODY if acc is None else PAL[acc][2]
        f.raw(f'<rect x="195" y="{by}" width="{w:.0f}" height="13" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>')
        f.txt(201, by + 10.5, f"{v:.1f}%", 10.5, tc, bold=(acc is not None), anchor="start")
    f.txt(505, y + 40, delta, 11.5, dcol, bold=True, anchor="start")
    y += 86

# ---- right: agentic card ----
f.card(640, 158, 250, 120, "green", title="Agentic 状态规划 (80)", tsize=13,
       lines=["97.50% → 98.75% → 100.00%", "LoopCD 收尾推到满分"], bsize=11.5)
# ---- right: humaneval card ----
f.card(640, 290, 250, 120, "blue", title="HumanEval+ / Fix (164)", tsize=13,
       lines=["77.44% → 78.05%", "98.17% → 98.17%", "饱和基准纹丝不动 · 零回退"], bsize=11.5)
# ---- right: macro card ----
f.card(910, 158, 250, 252, "purple", title="8 套件宏平均", tsize=14)
f.txt(1035, 212, "75.37%", 20, MUTED)
f.txt(1035, 250, "81.08%", 27, "#2A5A86", bold=True)
f.txt(1035, 278, "80.88%（+LoopCD）", 14, "#4A3F8F")
f.txt(1035, 308, "+5.71pp 宏平均", 15, "#2A6B58", bold=True)
f.txt(1035, 332, "微平均 681 题：561 → 585", 11, BODY)
f.txt(1035, 354, "7 胜 1 平 0 回退 · 净 +24", 11.5, "#2A6B58", bold=True)
f.note(1035, 376, "只赢不输：循环在模型最犹豫处出手", 10)
f.spark(1150, 128, 0.8)
f.spark(56, 620, 0.7, "#7C6BCB")

f.save("assets/blog/figures/qwen4-scorecard.svg")