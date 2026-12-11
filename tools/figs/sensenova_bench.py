"""SenseNova bench: tok/s bars + first-token latency line (8K/64K/120K) + cost panel."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY, tw

f = Fig(title="上下文长度换走了吞吐", sub="SINGLE RTX 4090 24G · VLLM · TOK/S VS FIRST-TOKEN LATENCY",
        accent="blue",
        footer="数据：原文实测，单卡 RTX 4090 · vLLM 循环插件 · 左轴 tok/s，折线为首 token 秒数")

# ---- chart grid + y axis ----
BASE, TOP = 470, 150
for v in [0, 25, 50, 75, 100]:
    y = BASE - v * 3.2
    f.raw(f'<line x1="110" y1="{y:.0f}" x2="770" y2="{y:.0f}" stroke="#C9C2B0" stroke-width="1" stroke-opacity="0.6"/>')
    f.note(96, y + 4, str(v), 11.5, anchor="end")
f.note(96, 130, "tok/s", 12, anchor="end")

# ---- bars ----
bars = [(226, 94.24, "8K", "green"), (460, 35.86, "64K", "blue"), (693, 21.24, "120K", "purple")]
for cx, v, lab, acc in bars:
    a, al, ad = PAL[acc]
    h = v * 3.2
    y = BASE - h
    f.raw(f'<rect x="{cx-48:.0f}" y="{y:.1f}" width="96" height="{h:.1f}" rx="10" fill="{al}" stroke="{a}" stroke-width="2"/>')
    f.txt(cx, y + 30, f"{v:.2f}", 15, ad, bold=True)
    f.txt(cx, 496, lab, 13.5, INK, bold=True)

# ---- first-token latency line (schematic secondary series) ----
pts = [(226, 457, "1.99s"), (460, 347, "19.27s"), (693, 188, "44.12s")]
d = "M " + " L ".join(f"{x},{y}" for x, y, _ in pts)
f.raw(f'<path d="{d}" fill="none" stroke="#D99A34" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
for x, y, lab in pts:
    f.raw(f'<circle cx="{x}" cy="{y}" r="5" fill="#FDFAF2" stroke="#D99A34" stroke-width="2.2"/>')
    f.txt(x, y - 12, lab, 12.5, "#8A6220", bold=True)
f.txt(770, 130, "首 token 延迟", 12.5, "#8A6220", bold=True, anchor="end")

# ---- right cost panel ----
f.panel(800, 150, 360, 340, "amber", label="8K → 120K 的代价")
f.txt(824, 212, "吞吐降到 1/4.4", 17, "#2A6B58", bold=True, anchor="start")
f.txt(824, 246, "首 token 慢了 22 倍", 17, "#8A6220", bold=True, anchor="start")
f.raw('<line x1="824" y1="270" x2="1136" y2="270" stroke="#C9C2B0" stroke-width="1.4" stroke-dasharray="2 6"/>')
f.note(824, 296, "显存", 12, anchor="start")
f.txt(824, 320, "KV 与激活随上下文线性涨", 13.5, BODY, anchor="start")
f.note(824, 356, "结论", 12, anchor="start")
f.txt(824, 380, "长上下文先看首 token，", 13.5, BODY, anchor="start")
f.txt(824, 404, "再看稳态吞吐", 13.5, BODY, anchor="start")
f.spark(1150, 128, 0.8)
f.spark(56, 620, 0.7, "#3E7CB1")

f.save("assets/blog/figures/sensenova-bench.svg")