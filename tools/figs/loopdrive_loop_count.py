"""loopdrive-loop-count: two mini line charts (encoder / decoder loop count) + three-state panel."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="欠循环 · 平台 · 过循环", sub="编码器与解码器是同一张曲线 · LoopDrive 论文图 3 / 表 5(c)",
        accent="purple",
        footer="数据：LoopDrive 论文图 3 与表 5(c) · 琥珀点为默认设置，红点为过循环，色带为训练时随机抽取的覆盖范围")

BLUE, PURPLE, AMBER, RED = PAL["blue"][0], PAL["purple"][0], PAL["amber"][0], PAL["red"][0]

# ---- encoder chart ----
f.raw('<rect x="60" y="150" width="620" height="190" rx="12" fill="#FFFDF6" fill-opacity="0.7" stroke="#3E7CB1" stroke-opacity="0.5" stroke-width="1.6" stroke-dasharray="9 8"/>')
f.txt(70, 172, "编码器 · PDMS (navval)", 13.5, "#2A5580", bold=True, anchor="start")
ey = lambda v: 300 - (v - 90.5) * (110 / 1.5)
ex = {5: 110, 8: 170, 10: 230, 12: 290, 15: 350, 20: 470}
for v in (90.5, 91.0, 91.5, 92.0):
    f.raw(f'<line x1="100" y1="{ey(v):.0f}" x2="560" y2="{ey(v):.0f}" stroke="#C9C2B0" stroke-width="1" stroke-dasharray="3 5"/>')
    f.txt(92, ey(v) + 4, f"{v:.1f}", 10.5, MUTED, anchor="end")
f.raw(f'<rect x="{ex[8]}" y="190" width="{ex[15]-ex[8]}" height="110" fill="{BLUE}" opacity="0.08"/>')
pts = [(5, 90.7), (8, 91.0), (10, 91.5), (12, 91.5), (15, 91.4), (20, 91.1)]
f.raw('<polyline points="' + " ".join(f"{ex[k]},{ey(v):.1f}" for k, v in pts) + f'" fill="none" stroke="{BLUE}" stroke-width="2.4" stroke-linejoin="round"/>')
for k, v in pts:
    if k == 10:
        f.raw(f'<circle cx="{ex[k]}" cy="{ey(v):.1f}" r="5.5" fill="{AMBER}"/>')
    elif k == 20:
        f.raw(f'<circle cx="{ex[k]}" cy="{ey(v):.1f}" r="4" fill="#FDFAF2" stroke="{RED}" stroke-width="2"/>')
    else:
        f.raw(f'<circle cx="{ex[k]}" cy="{ey(v):.1f}" r="4" fill="#FDFAF2" stroke="{BLUE}" stroke-width="2"/>')
f.txt(110, 272, "90.7", 11, BODY)
f.txt(230, 212, "91.5 · 默认", 11, "#B0700F", bold=True)
f.txt(290, 212, "91.5", 11, BODY)
f.txt(470, 278, "20 次 · 特征图模糊", 11, "#B0453A")
for k in ex:
    f.txt(ex[k], 316, str(k), 10.5, MUTED)
f.txt(260, 332, "训练时覆盖 8–15 次", 10.5, MUTED)

# ---- decoder chart ----
f.raw('<rect x="60" y="360" width="620" height="200" rx="12" fill="#FFFDF6" fill-opacity="0.7" stroke="#7C6BCB" stroke-opacity="0.5" stroke-width="1.6" stroke-dasharray="9 8"/>')
f.txt(70, 382, "解码器 · 测试场景得分（第一行）", 13.5, "#5A4BB0", bold=True, anchor="start")
dy = lambda v: 520 - (v - 74) * 5
dx = {1: 110, 2: 150, 4: 210, 6: 270, 8: 330, 10: 390, 14: 510}
for v in (74, 82, 90):
    f.raw(f'<line x1="100" y1="{dy(v):.0f}" x2="560" y2="{dy(v):.0f}" stroke="#C9C2B0" stroke-width="1" stroke-dasharray="3 5"/>')
    f.txt(92, dy(v) + 4, str(v), 10.5, MUTED, anchor="end")
f.raw(f'<rect x="{dx[2]}" y="400" width="{dx[8]-dx[2]}" height="120" fill="{PURPLE}" opacity="0.08"/>')
dpts = [(1, 74.9), (2, 82.0), (4, 88.5), (6, 91.0), (8, 91.3), (10, 90.3), (14, 89.4)]
f.raw('<polyline points="' + " ".join(f"{dx[k]},{dy(v):.1f}" for k, v in dpts) + f'" fill="none" stroke="{PURPLE}" stroke-width="2.4" stroke-linejoin="round"/>')
for k, v in dpts:
    if k == 8:
        f.raw(f'<circle cx="{dx[k]}" cy="{dy(v):.1f}" r="5.5" fill="{AMBER}"/>')
    elif k in (10, 14):
        f.raw(f'<circle cx="{dx[k]}" cy="{dy(v):.1f}" r="4" fill="#FDFAF2" stroke="{RED}" stroke-width="2"/>')
    else:
        f.raw(f'<circle cx="{dx[k]}" cy="{dy(v):.1f}" r="4" fill="#FDFAF2" stroke="{PURPLE}" stroke-width="2"/>')
f.txt(112, 502, "1 次 · 74.9", 11, BODY, anchor="start")
f.txt(330, 420, "8 次 · 91.3 默认", 11, "#B0700F", bold=True)
f.txt(390, 458, "10 次 · 90.3", 11, "#B0453A")
f.txt(510, 463, "14 次 · 89.4", 11, "#B0453A")
for k in dx:
    f.txt(dx[k], 536, str(k), 10.5, MUTED)
f.txt(240, 552, "训练时覆盖 2–8 次（偏向大值）", 10.5, MUTED)

# ---- right panel: three states ----
f.panel(700, 150, 460, 452, "amber", label="同一个规律，三种状态")
f.card(720, 172, 420, 88, "red", num=1, title="欠循环 · 细化不足", tsize=15.5, bsize=12.5,
       lines=["编码器特征图一片均匀色；", "解码器轨迹偏离人类驾驶"])
f.card(720, 270, 420, 88, "green", num=2, title="最优平台 · 10 次 / 8 次", tsize=15.5, bsize=12.5,
       lines=["再循环 2 次不加 PDMS，却要多付", "57.5 GFLOPs，所以停手"])
f.card(720, 368, 420, 88, "purple", num=3, title="过循环 · 语义层面的磨平", tsize=15.5, bsize=12.5,
       lines=["20 次时与 DINOv2 一致性 R² 掉到 0.27，", "解码器 14 次开始回落"])
f.raw('<rect x="720" y="470" width="420" height="112" rx="10" fill="#FBE1DA" stroke="#DE6A5C" stroke-width="1.6"/>')
f.txt(740, 494, "过循环 ≠ 数值发散：没有多轮自迭代", 12, BODY, anchor="start")
f.txt(740, 514, "的信号放大，是共享权重把已收敛的", 12, BODY, anchor="start")
f.txt(740, 534, "表示反复作用，区分度被磨掉。", 12, BODY, anchor="start")
f.txt(740, 560, "R²（8–15 次）: 0.62 – 0.81", 12.5, "#8A3F34", bold=True, anchor="start")

f.spark(1150, 130, 0.8)
f.spark(56, 624, 0.7, "#7C6BCB")
f.save("assets/blog/figures/loopdrive-loop-count.svg")