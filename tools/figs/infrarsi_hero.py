"""InfraRSI hero: central AI decision node + 3-stage RSI closed loop + GPU cluster doodles."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(w=1200, h=630, title="基础设施自进化", sub="INFRA RSI · ONE COMMAND → CLOSED LOOP",
        accent="blue", footer="概念示意：一条命令触发「假设生成 → 16 项校验 → 经验沉淀」的闭环", blobs=True)

# ---- central decision chip ----
f.raw('<g filter="url(#rough)"><rect x="525" y="290" width="150" height="100" rx="14" fill="#FFFDF8" stroke="#2B2B33" stroke-width="2.6"/></g>')
for i in range(4):
    y = 306 + i * 22
    f.raw(f'<line x1="513" y1="{y}" x2="525" y2="{y}" stroke="{INK}" stroke-width="2.2"/>')
    f.raw(f'<line x1="675" y1="{y}" x2="687" y2="{y}" stroke="{INK}" stroke-width="2.2"/>')
f.txt(600, 330, "AI 决策", 20, INK, bold=True)
f.txt(600, 356, "InfraRSI Agent", 12.5, MUTED)
f.txt(600, 412, "一条命令触发", 13, MUTED)

# ---- three stage cards on the ring ----
f.card(500, 108, 200, 66, "blue", title="假设生成", lines=["启动参数 + 源码补丁"], tsize=17, bsize=12.5)
f.card(740, 438, 200, 66, "green", title="16 项校验", lines=["正确性复验 · 噪声标定"], tsize=17, bsize=12.5)
f.card(260, 438, 200, 66, "amber", title="经验沉淀", lines=["蒸馏回经验库 · 跨硬件迁移"], tsize=17, bsize=12.5)

# ---- clockwise ring arrows ----
f.path_arrow("M 705,160 A 240,240 0 0 1 852,400", PAL["blue"][0], label="送复验", lx=830, ly=270, sw=2.6)
f.path_arrow("M 740,512 A 240,240 0 0 1 460,512", PAL["green"][0], label="复验后的发现", lx=600, ly=560, sw=2.6)
f.path_arrow("M 348,400 A 240,240 0 0 1 495,160", PAL["amber"][0], label="先验回注", lx=370, ly=270, sw=2.6)

# ---- four GPU cluster rack doodles ----
def rack(x, y, label):
    f.raw(f'<g transform="rotate(-1 {x+22} {y+28})"><rect x="{x}" y="{y}" width="44" height="56" rx="6" fill="#FFFDF8" stroke="{INK}" stroke-width="2"/>'
          + "".join(f'<line x1="{x+7}" y1="{y+14+i*14}" x2="{x+37}" y2="{y+14+i*14}" stroke="{MUTED}" stroke-width="1.6"/>'
                    f'<circle cx="{x+33}" cy="{y+14+i*14}" r="2" fill="#3E9E84"/>' for i in range(3))
          + "</g>")
    f.txt(x + 22, y + 74, label, 12, MUTED)
rack(120, 190, "集群 ①")
rack(1036, 190, "集群 ②")
rack(120, 440, "集群 ③")
rack(1036, 440, "集群 ④")

f.spark(600, 86, 0.8)
f.spark(1120, 560, 0.7, "#3E7CB1")
f.spark(80, 560, 0.7, "#D99A34")

f.save("assets/infrarsi/hero.svg")