"""Qwen4 four model families: 4-row before/after LiveCodeBench comparison table."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY, tw

f = Fig(title="四个家族 · 20 倍参数跨度", sub="OPEN-CHANNEL JACKBOX · ZERO BASE-WEIGHT DELTA · LIVECODEBENCH V6",
        accent="blue",
        footer="稠密、混合 MoE、前沿 MoE · 有 LoRA 无 LoRA · 27B 到 552B —— 每一行都是 +9 到 +23pp，循环改造不挑架构")
f.note(600, 138, "同一套 Open-Channel 接线盒 · 全部零底座权重增量 · LiveCodeBench v6（各行评测上限不同，只看行内）", 12)

rows = [
    ("Qwen3.8-27B", "稠密 27B · 64 层 · 核 L24–39", 60.0, 80.0, "+20.0pp", ["AIME 25: 70 → 90"], False),
    ("Qwen4-35B-A3B", "混合 MoE 35B-A3B · 40 层 · 核 L12–27 · 0 LoRA", 48.3, 66.7, "+18.3pp（v1.0 口径）",
     ["AIME 24: 86.7 → 93.3", "Dec 7 重测后见上一图"], True),
    ("Qwen3.8-Flash-Next", "混合 MoE 180B-A6B · 48 层 · 核 L16–31", 57.5, 80.0, "+22.5pp", ["AIME 25: 63.3 → 86.7"], False),
    ("DeepSeek-V4.1-Flash", "前沿 MoE 552B · 40 层 · 核 L24–35", 75.8, 84.8, "+9.1pp", ["13 最难题: 61.5 → 84.6"], False),
]
y = 152
for name, spec, before, after, delta, notes, hi in rows:
    if hi:
        f.raw(f'<rect x="40" y="{y-6}" width="1120" height="118" rx="12" fill="#DCEBF7" fill-opacity="0.4" stroke="#3E7CB1" stroke-width="2"/>')
    nc = "#2A5A86" if hi else INK
    f.txt(60, y + 28, name, 16, nc, bold=True, anchor="start")
    f.note(60, y + 48, spec, 11, anchor="start")
    # before bar (gray)
    bw = before * 4
    f.raw(f'<rect x="420" y="{y+14}" width="{bw:.0f}" height="20" rx="5" fill="#E7E1D2" stroke="#C9C2B0" stroke-width="1.4"/>')
    f.txt(432, y + 28, f"{before:.1f}%", 12, BODY, anchor="start")
    # after bar (blue)
    aw = after * 4
    f.raw(f'<rect x="420" y="{y+42}" width="{aw:.0f}" height="20" rx="5" fill="#DCEBF7" stroke="#3E7CB1" stroke-width="1.6"/>')
    f.txt(432, y + 56, f"{after:.1f}%", 12, "#2A5A86", bold=True, anchor="start")
    f.txt(790, y + 56, delta, 13.5, "#2A6B58", bold=True, anchor="start")
    for i, n in enumerate(notes):
        col = "#8A6220" if (hi and i == 1) else MUTED
        f.txt(980, y + 34 + i * 18, n, 11, col, anchor="start")
    y += 112
f.spark(1150, 128, 0.8)
f.spark(56, 620, 0.7, "#3E7CB1")

f.save("assets/blog/figures/qwen4-four-families.svg")