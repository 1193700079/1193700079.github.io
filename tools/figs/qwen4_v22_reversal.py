"""Qwen4 v2.2 reversal: v1.0 myth panel + 3 comparison cards + token-compression panel + jackbox strip."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY, tw

f = Fig(title="4,305 次受控重测之后", sub="DEC 7 · 5 ARMS × 8 SUITES · 28,672 BUDGET FORCED + 4,096 ANSWER RESERVED · AVG@3 · ZERO-LORA V2.2",
        accent="red",
        footer="Tilta 的教训：循环改造的收益真实，但不是无条件 —— 追平满预算底座、显著赢低投入底座")

# ---- left: v1.0 myth panel ----
f.panel(40, 160, 300, 250, "red", label="v1.0 · 单种子神话")
f.txt(190, 212, "+18.3pp", 28, "#B4453A", bold=True)
f.note(190, 238, "LiveCodeBench v6 · n=60", 11)
f.raw('<line x1="64" y1="252" x2="316" y2="252" stroke="#C9C2B0" stroke-width="1.4" stroke-dasharray="2 6"/>')
f.txt(64, 276, "单样本方差主导", 11.5, "#B4453A", anchor="start")
f.txt(64, 298, "28,672-token 上限未强制截断", 11.5, "#B4453A", anchor="start")
f.note(64, 320, "@chenjiel 复现 454 题：71.67 vs 70.87", 10.5, anchor="start")
f.note(64, 340, "—— 没有 18 个百分点的跃升", 10.5, anchor="start")
f.txt(190, 372, "被 4,305 rollouts 拆掉", 12, "#B4453A", bold=True)

# ---- middle: three comparison cards ----
mids = [
    (160, "amber", "vs 满预算 xhigh 原生", "82.57% vs 81.98%（+0.59pp，p=0.795）", "统计追平，不是超越 —— 通用精度上限没被抬高", "#8A6220"),
    (260, "green", "vs 低投入原生", "82.57% vs 79.82%（+2.75pp，p=0.0088）", "显著赢 —— 底座没被榨干时循环价值最大", "#2A6B58"),
    (360, "green", "vs T=2", "82.57% vs 81.03%（p=0.0334）", "LCB v6 +10pp（p=0.0154）—— 多跑一轮确实有用", "#2A6B58"),
]
for y, acc, title, line, note, ncol in mids:
    f.card(360, y, 380, 96, acc, title=title, tsize=14, lines=[line], bsize=12.5)
    f.txt(376, y + 80, note, 11, ncol, anchor="start")

# ---- right: token compression panel ----
f.panel(760, 160, 400, 296, "blue", label="思考 token 压缩 · 真实且因果")
f.txt(784, 202, "Agentic 状态规划", 11.5, BODY, anchor="start")
f.txt(784, 228, "−48.9% 平均 / −58.0% 中位", 18, "#2A5A86", bold=True, anchor="start")
f.note(784, 248, "p = 0.0011", 10.5, anchor="start")
f.txt(784, 280, "HumanEvalFix Think", 11.5, BODY, anchor="start")
f.txt(784, 306, "−45.8%", 18, "#2A5A86", bold=True, anchor="start")
f.note(784, 326, "p = 0.00018 · 墙钟快约 9% · KV 减半", 10.5, anchor="start")
f.raw('<line x1="784" y1="344" x2="1136" y2="344" stroke="#C9C2B0" stroke-width="1.4" stroke-dasharray="2 6"/>')
f.txt(784, 368, "开放数学 / 竞赛编程：token 不变，", 11.5, "#8A6220", anchor="start")
f.txt(784, 390, "墙钟反而 1.79 倍 —— 压缩不是全局红利", 11.5, "#8A6220", anchor="start")

# ---- bottom: v2.2 jackbox strip ----
f.raw('<rect x="40" y="470" width="1120" height="120" rx="12" fill="#E9E4FA" fill-opacity="0.5" stroke="#7C6BCB" stroke-width="1.8"/>')
f.txt(600, 496, "v2.2 重训的纯零 LoRA 桥接（lora_rank=0）—— 循环门被打开 13 倍宽", 13.5, "#4A3F8F", bold=True)
cols = [
    (80, "参数 12.8M", "（比 v1.0 的 11.4M 还小）", BODY),
    (300, "Qwen4 循环门 1.89% → 24.69%", "（打开 13 倍宽）", BODY),
    (640, "held-out NLL 降 5.49%", "", BODY),
    (880, "T=1 漂移 0.000000", "（关闭循环仍是原生）", "#2A6B58"),
]
for x, t1, t2, col in cols:
    f.txt(x, 528, t1, 12, col, bold=(col == "#2A6B58"), anchor="start")
    if t2:
        f.note(x, 550, t2, 10.5, anchor="start")
f.txt(600, 578, "Tilta 的教训：循环改造的收益真实，但不是无条件 —— 追平满预算底座、显著赢低投入底座", 11.5, "#4A3F8F")
f.spark(1150, 128, 0.8)
f.spark(56, 620, 0.7, "#DE6A5C")

f.save("assets/blog/figures/qwen4-v22-reversal.svg")