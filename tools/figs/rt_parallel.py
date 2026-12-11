"""realtime-streaming-survey fig_parallel: Ulysses all-to-all vs TP all-reduce 通信模式对照."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="通信模式决定实时上限", sub="ULYSSES ALL-TO-ALL VS TP ALL-REDUCE · PCIE, NO NVLINK", accent="purple",
        footer="8× RTX PRO 6000 · PCIe 互联、无 NVLink · 跨卡通信的实测数据仍是空白")

def ranks(x0, step, w=95):
    for i in range(4):
        x = x0 + i * step
        f.raw(f'<g transform="rotate({0.25 if i%2==0 else -0.25} {x+w/2} 262)">'
              f'<rect x="{x+3}" y="236" width="{w}" height="60" rx="9" fill="#E9E4FA" opacity="0.5"/>'
              f'<rect x="{x}" y="230" width="{w}" height="60" rx="9" fill="#FFFDF8" stroke="{INK}" stroke-width="2.1"/></g>')
        f.txt(x + w / 2, 265, f"rank{i}", 14, INK, bold=True)

def double_arrow(x1, x2, y, color, cname, sw=2.4):
    f.raw(f'<path d="M{x1},{y} L{x2},{y}" fill="none" stroke="{color}" stroke-width="{sw}" '
          f'marker-start="url(#ah-{cname})" marker-end="url(#ah-{cname})" stroke-linecap="round"/>')

# ---- left: Ulysses ----
f.panel(40, 150, 530, 330, "purple", label="Ulysses 上下文并行（Wan-Streamer v0.2）")
ranks(62, 122)
double_arrow(70, 512, 322, PAL["amber"][0], "amber", sw=3.0)
f.txt(305, 360, "长 latent 序列 all-to-all / gather", 14.5, "#B0700F", bold=True)
f.txt(305, 388, "单次通信量大 · 频次低", 13, BODY)
f.txt(305, 428, "PCIe 上风险：单个大块传输可能吃掉 160ms 预算", 12.5, "#C24838", bold=True)

# ---- right: TP ----
f.panel(630, 150, 530, 330, "green", label="张量并行 + token 分片（Vidu S3）")
ranks(652, 122)
for i in range(3):
    gx = 652 + 95 + i * 122
    double_arrow(gx + 3, gx + 24, 260, PAL["green"][0], "green", sw=1.8)
f.txt(895, 360, "每层小量 all-reduce（head 维）", 14.5, "#2A6B58", bold=True)
f.txt(895, 388, "单次通信量小 · 频次高", 13, BODY)
f.txt(895, 428, "PCIe 上更友好，但 MoE 路由频率需实测", 12.5, "#2A6B58", bold=True)

# ---- conclusion band ----
f.card(40, 510, 1120, 96, "amber", title="结论：无 NVLink 工作站上，TP 对 160ms 预算更友好", tsize=17,
       lines=["Ulysses（路线 A/B）单次大量、低频 · TP（路线 C）单次小量、高频 —— 第 8 节部署分析的关键论据"], bsize=13)
f.spark(1150, 130, 0.8)
f.spark(56, 495, 0.7, "#3E9E84")

f.save("assets/blog/realtime-streaming-survey/fig_parallel.svg")