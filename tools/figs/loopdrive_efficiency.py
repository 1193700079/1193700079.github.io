"""loopdrive-efficiency: paired baseline/loop bars for params, FLOPs, memory, latency + delta panel."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="参数减半，延迟只降 4.5%", sub="循环省的是存储与显存，计算仍逐次执行 · LoopDrive 论文表 4",
        accent="green",
        footer="数据：LoopDrive 论文表 4 · 延迟降幅远小于参数降幅，循环是空间换存储，不是空间换时间")

groups = [
    ("参数量 (M)", 41, 21, "green"),
    ("单样本计算 (GFLOPs)", 350, 292, "green"),
    ("峰值显存 (MiB)", 480, 403, "green"),
    ("推理延迟 (ms)", 117.8, 112.5, "amber"),
]
g = 150
for name, base, loop, acc in groups:
    a, al, _ = PAL[acc]
    f.txt(60, g, name, 13.5, INK, bold=True, anchor="start")
    f.raw(f'<rect x="200" y="{g+10}" width="440" height="18" rx="9" fill="#DCEBF7" stroke="#3E7CB1" stroke-width="1.2"/>')
    f.txt(648, g + 24, f"{base:g}", 12.5, INK, bold=True, anchor="start")
    w = 440 * loop / base
    f.raw(f'<rect x="200" y="{g+34}" width="{w:.0f}" height="18" rx="9" fill="{a}" opacity="0.8"/>')
    f.txt(200 + w + 8, g + 48, f"{loop:g}", 12.5, a, bold=True, anchor="start")
    g += 112

# ---- right panel: deltas ----
f.panel(760, 150, 400, 452, "amber", label="变化幅度 · LoopDrive vs 基线")
deltas = [("参数量", "−48%", "#2A6B58"), ("计算量", "−16.5%", "#2A6B58"),
          ("峰值显存", "−16%", "#2A6B58"), ("推理延迟", "−4.5%", "#B0700F")]
y = 200
for name, d, col in deltas:
    f.txt(784, y, name, 13.5, BODY, anchor="start")
    f.txt(1136, y + 2, d, 20, col, bold=True, anchor="end")
    y += 46
f.raw('<line x1="784" y1="368" x2="1136" y2="368" stroke="#C9C2B0" stroke-width="1.4" stroke-dasharray="2 6"/>')
f.txt(784, 396, "单 PPU · FP32 · batch 1", 12.5, BODY, anchor="start")
f.txt(784, 420, "PDMS 93.8 / 93.7（持平）", 13, "#2A6B58", bold=True, anchor="start")
f.raw('<rect x="784" y="452" width="26" height="12" rx="6" fill="#DCEBF7" stroke="#3E7CB1" stroke-width="1.2"/>')
f.txt(820, 463, "非循环基线", 12, MUTED, anchor="start")
f.raw('<rect x="784" y="476" width="26" height="12" rx="6" fill="#3E9E84" opacity="0.8"/>')
f.txt(820, 487, "LoopDrive（延迟行为琥珀）", 12, MUTED, anchor="start")
f.txt(784, 522, "参数近乎减半，算力与显存只省一成多，", 12, MUTED, anchor="start")
f.txt(784, 544, "延迟几乎不动：每轮循环仍要真实算一遍。", 12, MUTED, anchor="start")

f.spark(1150, 130, 0.8)
f.spark(56, 624, 0.7, "#3E9E84")
f.save("assets/blog/figures/loopdrive-efficiency.svg")