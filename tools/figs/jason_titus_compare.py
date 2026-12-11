"""jason-titus-compare: route A (Titus training-side adapter) vs route B (Apple LoopCD), stackable."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="两条路，可叠加", sub="TITUS TRAINING-SIDE ADAPTER × APPLE LOOPCD INFERENCE-SIDE CONTRASTIVE DECODING",
        accent="amber",
        footer="Titus 22.8MB 零 LoRA · Apple LoopCD 零新权重 ω=0.15 · 增益不冲突，可叠加")


def bench(f, px, y, name, before, after, badge, acc, blabel=None, alabel=None):
    a, al, ad = PAL[acc]
    f.txt(px + 20, y, name, 14, INK, bold=True, anchor="start")
    wb = 380 * before / 100
    f.raw(f'<rect x="{px+20}" y="{y+10}" width="{wb:.0f}" height="16" rx="8" fill="#E4DED0" stroke="#C9C2B0" stroke-width="1.2"/>')
    f.txt(px + 20 + wb - 6, y + 22, blabel or f"{before}%", 11.5, INK, anchor="end")
    wa = 380 * after / 100
    f.raw(f'<rect x="{px+20}" y="{y+32}" width="{wa:.0f}" height="16" rx="8" fill="{a}" opacity="0.85"/>')
    f.txt(px + 20 + wa - 6, y + 44, alabel or f"{after}%", 11.5, "#FFFFFF", bold=True, anchor="end")
    f.pill(px + 412, y + 18, badge, accent="green" if acc == "blue" else "amber", size=13, h=26)


# ---- route A ----
f.panel(40, 150, 540, 420, "blue", label="路 A · Titus 外挂适配器")
f.txt(60, 190, "训练侧 · 零 LoRA · 22.8MB · Qwen4-35B-A3B", 12.5, MUTED, anchor="start")
bench(f, 40, 214, "LiveCodeBench v6", 48.3, 66.7, "+18.3pp", "blue")
bench(f, 40, 306, "AIME 2024", 86.7, 93.3, "+6.7pp", "blue")
bench(f, 40, 398, "AIME 2025", 86.7, 90.0, "+3.3pp", "blue")
f.raw('<rect x="60" y="486" width="500" height="64" rx="10" fill="#DCF2E7" stroke="#3E9E84" stroke-width="1.6"/>')
f.txt(310, 512, "tokens −55%（Agent 规划 2569→1159）", 14, "#2A6B58", bold=True)
f.txt(310, 534, "训练侧「给循环接线」：22.8MB 适配器，零 LoRA", 12, MUTED)

# ---- route B ----
f.panel(620, 150, 540, 420, "green", label="路 B · Apple LoopCD 对比解码")
f.txt(640, 190, "推理侧 · 零新权重 · ω=0.15 · 额外 FLOPs≈0", 12.5, MUTED, anchor="start")
bench(f, 620, 214, "Ouro · AIME 2024", 61.9, 73.3, "+11.4pp", "green")
bench(f, 620, 306, "Huginn · HumanEval", 22.6, 31.7, "+9.1pp", "green")
bench(f, 620, 398, "Qwen4 · LoopCD 省 token", 85.7, 73.3, "ω=0.15", "green",
      blabel="T=3 无 LoopCD", alabel="再砍 14.5% token")
f.raw('<rect x="640" y="486" width="500" height="64" rx="10" fill="#E9E4FA" stroke="#7C6BCB" stroke-width="1.6"/>')
f.txt(890, 512, "h' = h(R) + ω·(h(R) − h(1))", 14, "#5A4BB0", bold=True)
f.txt(890, 534, "推理侧「解码外推」：零新权重，额外 FLOPs≈0", 12, MUTED)

# ---- stackable connector ----
f.path_arrow("M 580,360 L 620,360", PAL["amber"][0], label="可叠加", lx=600, ly=344,
             sw=2.4, dash="6 5", rough=False, lsize=12.5)

# ---- conclusion band ----
f.raw('<rect x="40" y="586" width="1120" height="52" rx="10" fill="#FBEFD2" stroke="#D99A34" stroke-width="1.6"/>')
f.txt(600, 607, "路 A 是训练侧「给循环接线」（Titus 22.8MB，零 LoRA）；路 B 是推理侧「解码外推」（Apple LoopCD，零新权重）。", 12.5, BODY)
f.txt(600, 627, "两条路增益不冲突，Titus 包把 ω=0.15 直接挂上即可——训练循环深度 + 解码 LoopCD = 完整循环栈。", 12.5, BODY)

f.spark(1150, 130, 0.8)
f.save("assets/blog/figures/jason-titus-compare.svg")