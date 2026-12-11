"""Qwen4 Open-Channel jackbox: frozen stacks + loop core + HCWorkspaceEntry + ledger + d=1 control."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY, SEP, tw

f = Fig(title="22.8MB 接线盒", sub="QWEN4-35B-A3B · 40-LAYER HYBRID MOE · ZERO BASE CHANGE · ZERO LORA · T=3",
        accent="blue",
        footer="循环关掉是比特级原生 Qwen4-35B-A3B，循环打开的全部增益来自轮次间信息流通 —— 优化器没有捷径可走。")

# ---- frozen head L1–L11 ----
f.card(40, 160, 180, 190, "blue", title="L1–L11", tsize=16,
       lines=["冻结 · 只走一次", "4 路 HyperConnection", "残差高速路", "L2 挂 10.2B PLE 表", "(3-gram)"], bsize=11.5)
# ---- loop core L12–L27 ----
f.panel(250, 150, 280, 250, "blue", label="循环核 L12–L27 · T=3")
f.note(390, 188, "16 层 · 执行 T=3 遍", 12)
core_layers = ["L12", "L15", "L19", "L23", "L27", "…"]
for i, lab in enumerate(core_layers):
    by = 200 + i * 28
    f.raw(f'<rect x="270" y="{by}" width="240" height="24" rx="5" fill="#FFFDF8" stroke="#3E7CB1" stroke-width="1.5"/>')
    f.txt(390, by + 16, lab, 11, BODY)
    if lab in ("L15", "L19", "L23", "L27"):
        f.raw(f'<circle cx="280" cy="{by+12}" r="5" fill="#D99A34"/>')
# ---- frozen tail L28–L40 ----
f.card(620, 160, 160, 190, "blue", title="L28–L40", tsize=16,
       lines=["冻结 · 只走一次", "输出头 + PLE 采样"], bsize=11.5)
# ---- flow arrows ----
f.arrow(220, 275, 250, 275, PAL["blue"][0], sw=2.2)
f.arrow(530, 300, 620, 300, PAL["blue"][0], sw=2.2)
# ---- T=3 loop arrow + pass labels ----
f.path_arrow("M 530,230 C 592,230 592,172 530,170", PAL["blue"][0], sw=2.4, rough=True)
for i, p in enumerate(["pass 1", "pass 2", "pass 3"]):
    f.txt(596, 196 + i * 18, p, 10.5, "#2A5A86", bold=True)

# ---- ledger panel ----
f.panel(800, 150, 360, 250, "purple", label="接线盒账本")
f.txt(980, 205, "22.8 MB", 30, "#4A3F8F", bold=True)
f.note(980, 228, "11.4M BF16 参数 · 占底座 0.03%", 11)
f.raw('<line x1="824" y1="242" x2="1136" y2="242" stroke="#C9C2B0" stroke-width="1.4" stroke-dasharray="2 6"/>')
for ty, t, col in [(264, "5 个桥接件全部在冻结层之间", BODY), (286, "1 × HCWorkspaceEntry", BODY),
                   (308, "4 × HCCrossPassMixer", BODY), (330, "LoRA 权重 = 0", "#8A6220")]:
    f.txt(824, ty, t, 11.5, col, anchor="start", bold=(col == "#8A6220"))
f.raw('<line x1="824" y1="344" x2="1136" y2="344" stroke="#C9C2B0" stroke-width="1.4" stroke-dasharray="2 6"/>')
f.txt(824, 366, "有效深度 40 → 56 层", 12.5, INK, bold=True, anchor="start")
f.note(824, 386, "存储参数只多一个接线盒", 10.5, anchor="start")

# ---- HCWorkspaceEntry box + dashed loop-close curve ----
f.path_arrow("M 390,400 C 380,418 240,418 205,430", PAL["amber"][0], sw=2.2, dash="7 5", rough=True)
f.raw('<rect x="40" y="430" width="330" height="48" rx="10" fill="#FBEFD2" stroke="#D99A34" stroke-width="1.8"/>')
f.txt(205, 450, "HCWorkspaceEntry（L27 → L12）", 12.5, "#8A6220", bold=True)
f.txt(205, 468, "跨轮工作区入口 · 闭合循环的唯一通道", 10.5, BODY)
# ---- mixer legend ----
f.txt(400, 448, "● = 4 个 HCCrossPassMixers（L15 / L19 / L23 / L27）", 11.5, "#8A6220", anchor="start")
f.note(400, 468, "每轮循环在边界层做当前轮 × 上一轮 RMS 匹配融合", 11.5, anchor="start")

# ---- d=1 control strip ----
f.raw('<rect x="800" y="430" width="360" height="80" rx="10" fill="#DCF2E7" stroke="#3E9E84" stroke-width="1.8"/>')
f.txt(980, 452, "d=1 对照：T=1 即原生", 12.5, "#2A6B58", bold=True)
f.txt(980, 474, "BFCL 108/120 逐位一致", 11, BODY)
f.txt(980, 494, "681 题微平均 561/681 逐位一致", 11, BODY)
f.spark(1150, 128, 0.8)
f.spark(56, 620, 0.7, "#3E7CB1")

f.save("assets/blog/figures/qwen4-jackbox.svg")