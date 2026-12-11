"""loopdrive-modules: DrivoR three stages with loop arcs; ablation bars + scorer generalization panel."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="编码解码循环，评分被否", sub="DrivoR 三段：编码器与解码器循环成立，评分器循环被否决（navval PDMS）",
        accent="blue",
        footer="数据：LoopDrive 论文表 5(a) 消融 · 感知/规划迭代细化可共享，评分并行分工需独立参数")

# ---- three module cards with loop arcs ----
f.card(40, 190, 300, 150, "blue", title="感知编码器", en="LOOP ✓", tsize=17, bsize=13,
       lines=["12 层 ViT-S → 64 场景 token", "迭代细化 ✓"])
f.card(450, 190, 300, 150, "purple", title="轨迹解码器", en="LOOP ✓", tsize=17, bsize=13,
       lines=["4 层 → 64 条候选轨迹", "反复修正 ✓"])
f.card(860, 190, 300, 150, "red", title="评分器", en="NO LOOP ✗", tsize=17, bsize=13,
       lines=["4 层独立", "碰撞 / 可行驶 / 方向…", "并行分工 ✗"])
f.path_arrow("M 70,190 C 70,148 310,148 310,190", PAL["purple"][0], sw=2.2, rough=True)
f.txt(190, 146, "1/2/4/2/1 · 共 10 次", 12, MUTED)
f.path_arrow("M 480,190 C 480,148 720,148 720,190", PAL["purple"][0], sw=2.2, rough=True)
f.txt(600, 146, "单块 × 8", 12, MUTED)
f.arrow(340, 265, 450, 265, INK, sw=2.4)
f.arrow(750, 265, 860, 265, INK, sw=2.4)

# ---- bottom left: ablation ----
f.panel(40, 380, 640, 222, "green", label="消融 · 同一训练设置 · navval")
abl = [("只循环解码器 · 33M", 91.0, "blue", False),
       ("只循环编码器 · 29M", 91.0, "purple", False),
       ("编码器 + 解码器（LoopDrive）· 21M", 91.5, "green", True),
       ("三模块全循环 · 18M", 90.9, "red", False)]
y = 412
for name, v, acc, hi in abl:
    a = PAL[acc][0]
    f.txt(60, y, name, 12.5, "#2A6B58" if hi else BODY, bold=hi, anchor="start")
    f.bar(340, y - 12, 240, 16, (v - 88) / 4, acc)
    f.txt(592, y, f"{v}", 13, a, bold=True, anchor="start")
    y += 44

# ---- bottom right: scorer generalization ----
f.panel(720, 380, 440, 222, "red", label="同一批候选轨迹 · 两种评分器")
f.txt(740, 418, "训练场景", 12.5, INK, bold=True, anchor="start")
f.raw('<rect x="880" y="428" width="172" height="16" rx="8" fill="#FFFDF8" stroke="#2B2B33" stroke-width="1.4"/>')
f.txt(1060, 441, "94.9", 12.5, INK, bold=True, anchor="start")
f.raw('<rect x="880" y="450" width="170" height="16" rx="8" fill="#FBE1DA" stroke="#DE6A5C" stroke-width="1.4"/>')
f.txt(1058, 463, "94.8", 12.5, "#B0453A", bold=True, anchor="start")
f.txt(740, 492, "验证场景（未见）", 12.5, INK, bold=True, anchor="start")
f.raw('<rect x="880" y="502" width="88" height="16" rx="8" fill="#FFFDF8" stroke="#2B2B33" stroke-width="1.4"/>')
f.txt(976, 515, "91.5", 12.5, INK, bold=True, anchor="start")
f.raw('<rect x="880" y="524" width="70" height="16" rx="8" fill="#FBE1DA" stroke="#DE6A5C" stroke-width="1.4"/>')
f.txt(958, 537, "90.8", 12.5, "#B0453A", bold=True, anchor="start")
f.raw('<rect x="740" y="556" width="18" height="10" rx="5" fill="#FFFDF8" stroke="#2B2B33" stroke-width="1.2"/>')
f.txt(764, 566, "独立 4 块", 11.5, MUTED, anchor="start")
f.raw('<rect x="880" y="556" width="18" height="10" rx="5" fill="#FBE1DA" stroke="#DE6A5C" stroke-width="1.2"/>')
f.txt(904, 566, "共享 1 块循环", 11.5, MUTED, anchor="start")

f.spark(1150, 130, 0.8)
f.spark(56, 624, 0.7, "#3E7CB1")
f.save("assets/blog/figures/loopdrive-modules.svg")