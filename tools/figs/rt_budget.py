"""realtime-streaming-survey fig_budget: 160ms 流单元预算分配（示意配比，非实测）."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="160ms 流单元预算", sub="LATENCY BUDGET PER STREAM UNIT · ILLUSTRATIVE, NOT MEASURED", accent="red",
        footer="t(performer) + t(KV/latent 传输) + t(Ulysses 通信) ≤ 160ms · 配比为示意，非实测")

X0, SCALE, BY, BH = 60, 6.75, 210, 100   # 6.75 px/ms -> 160ms = 1080px
segs = [
    ("感知/语言状态", 25, "blue", False),
    ("KV/latent 传输", 20, "blue", True),
    ("performer 去噪", 70, "purple", False),
    ("通信", 25, "amber", False),
    ("解码", 15, "green", False),
]
x = X0
for name, ms, acc, light in segs:
    a, al, ad = PAL[acc]
    w = ms * SCALE
    if light:
        f.raw(f'<rect x="{x:.1f}" y="{BY}" width="{w:.1f}" height="{BH}" fill="{al}" stroke="{a}" stroke-width="1.6"/>')
        tc = ad
    else:
        f.raw(f'<rect x="{x:.1f}" y="{BY}" width="{w:.1f}" height="{BH}" fill="{a}" opacity="0.88"/>')
        tc = "#FFFFFF"
    f.txt(x + w / 2, BY + 45, name, 13.5, tc, bold=True)
    f.txt(x + w / 2, BY + 68, f"{ms}ms", 12.5, tc)
    x += w
# outer hand-drawn frame around the stacked bar
f.raw(f'<rect x="{X0}" y="{BY}" width="{155*SCALE:.1f}" height="{BH}" rx="6" fill="none" stroke="{INK}" stroke-width="2.2"/>')

# ---- 160ms wall clock ----
wx = X0 + 160 * SCALE
f.raw(f'<line x1="{wx:.0f}" y1="168" x2="{wx:.0f}" y2="392" stroke="#DE6A5C" stroke-width="2.6" stroke-dasharray="8 6"/>')
f.txt(wx - 4, 158, "160ms 墙钟", 14, "#C24838", bold=True, anchor="end")

# ---- axis ----
f.raw(f'<line x1="{X0}" y1="360" x2="{X0+166*SCALE:.0f}" y2="360" stroke="{INK}" stroke-width="1.8"/>')
for ms in range(0, 161, 20):
    tx = X0 + ms * SCALE
    f.raw(f'<line x1="{tx:.0f}" y1="360" x2="{tx:.0f}" y2="368" stroke="{INK}" stroke-width="1.6"/>')
    f.txt(tx, 386, str(ms), 12, MUTED)
f.txt(600, 414, "每流单元时间（ms，示意配比，非实测）", 13, MUTED)

# ---- insight card ----
f.card(60, 450, 1080, 120, "red", title="任何一段超标都会破窗", tsize=18,
       lines=["去噪不是唯一开销：感知/传输/通信/解码四段“尾延迟”同样能破窗",
              "文献几乎没给这四段在同一硬件上的完整延迟分解 —— 恰是部署选型最需要的数据"], bsize=13.5)
f.spark(1150, 130, 0.8)
f.spark(56, 600, 0.7, "#DE6A5C")

f.save("assets/blog/realtime-streaming-survey/fig_budget.svg")