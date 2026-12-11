"""drex-decision-models hero: 中心决策节点向选项扇形展开概率分布（装饰性 hero, 1200x630）."""
import math
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(w=1200, h=630, title="决策", sub="DREX · POINTER OUTPUTS A PROBABILITY FAN OVER OPTIONS", accent="purple",
        footer="光点大小与连线粗细 = 选项概率 · 一个决策节点扇形展开多个选项")

CX, CY, R = 300, 330, 64
# hand-drawn decision node: wobbly double circle + chip
f.raw(f'<g filter="url(#rough)"><circle cx="{CX}" cy="{CY}" r="{R}" fill="#FFFDF8" stroke="{INK}" stroke-width="3"/></g>')
f.raw(f'<circle cx="{CX}" cy="{CY}" r="{R-9}" fill="none" stroke="#7C6BCB" stroke-width="1.6" stroke-dasharray="5 6"/>')
f.raw(f'<rect x="{CX-26}" y="{CY-19}" width="52" height="38" rx="7" fill="#E9E4FA" stroke="#7C6BCB" stroke-width="2.2"/>')
for dy in (-10, 0, 10):
    f.raw(f'<line x1="{CX-34}" y1="{CY+dy}" x2="{CX-26}" y2="{CY+dy}" stroke="#7C6BCB" stroke-width="2"/>')
    f.raw(f'<line x1="{CX+26}" y1="{CY+dy}" x2="{CX+34}" y2="{CY+dy}" stroke="#7C6BCB" stroke-width="2"/>')
f.raw(f'<circle cx="{CX}" cy="{CY}" r="6" fill="#7C6BCB"/>')

# probability fan: (x, y, p, accent)
opts = [
    (980, 330, 0.32, "purple"),
    (930, 214, 0.22, "blue"),
    (930, 446, 0.16, "green"),
    (830, 128, 0.12, "amber"),
    (830, 532, 0.09, "red"),
    (680, 86, 0.06, "blue"),
    (680, 574, 0.03, "purple"),
]
for (nx, ny, p, acc) in opts:
    a, al, ad = PAL[acc]
    r = 9 + p * 72
    sw = 1.4 + p * 14
    ang = math.atan2(ny - CY, nx - CX)
    sx, sy = CX + math.cos(ang) * (R + 4), CY + math.sin(ang) * (R + 4)
    ex, ey = nx - math.cos(ang) * (r + 3), ny - math.sin(ang) * (r + 3)
    mx, my = (sx + ex) / 2 - math.sin(ang) * 26, (sy + ey) / 2 + math.cos(ang) * 26
    cname = acc
    f.raw(f'<path d="M{sx:.0f},{sy:.0f} Q{mx:.0f},{my:.0f} {ex:.0f},{ey:.0f}" fill="none" stroke="{a}" '
          f'stroke-width="{sw:.1f}" opacity="0.8" stroke-linecap="round" filter="url(#rough)"/>')
    f.raw(f'<circle cx="{nx}" cy="{ny}" r="{r:.0f}" fill="{al}" stroke="{a}" stroke-width="2.4"/>')
    f.raw(f'<circle cx="{nx}" cy="{ny}" r="{max(3.5, r*0.42):.0f}" fill="{a}" opacity="0.9"/>')
    f.txt(nx + r + 12, ny + 5, f"{int(p*100)}%", 13, ad, bold=True, anchor="start")

f.spark(1120, 110, 0.9)
f.spark(520, 90, 0.7, "#7C6BCB")
f.spark(150, 560, 0.8, "#D99A34")

f.save("assets/drex-decision-models/hero.svg")