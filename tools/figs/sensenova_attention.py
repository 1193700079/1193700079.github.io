"""SenseNova 3:1 hybrid attention: 8 layer boxes (2 groups) + weight-share loop + mHC / legend panels."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY, tw

f = Fig(title="3 线性 + 1 全注意，循环 2 轮", sub="SENSENOVA · 3:1 HYBRID ATTENTION · WEIGHT-SHARED ×2 · DUAL-STREAM mHC",
        accent="green",
        footer="结构示意 · 依据原文对 3:1 混合注意力与双流 mHC 的描述绘制")

# ---- weight-share loop arrow over the top ----
f.path_arrow("M 1080,205 C 1150,140 50,140 120,205", PAL["amber"][0],
             label="循环 2 轮 · 权重共享，隐藏状态迭代", lx=600, ly=138, sw=2.2, dash="7 6", rough=True)

# ---- 8 layer boxes ----
g1 = [136, 240, 344, 448]
g2 = [656, 760, 864, 968]
layers = [(g1[0], 1, True), (g1[1], 2, True), (g1[2], 3, True), (g1[3], 4, False),
          (g2[0], 5, True), (g2[1], 6, True), (g2[2], 7, True), (g2[3], 8, False)]
for x, num, is_lin in layers:
    acc = "green" if is_lin else "purple"
    a, al, ad = PAL[acc]
    f.raw(f'<rect x="{x}" y="190" width="96" height="100" rx="12" fill="{al}" stroke="{a}" stroke-width="2"/>')
    f.txt(x + 48, 228, str(num), 17, ad, bold=True)
    f.txt(x + 48, 262, "线性" if is_lin else "全注意", 13.5, INK)
# group brackets
for x0, x1, cx, lab in [(136, 544, 340, "GROUP 1 · 4 LAYERS"), (656, 1064, 860, "GROUP 2 · 4 LAYERS")]:
    f.raw(f'<path d="M{x0},296 v10 H{x1} v-10" fill="none" stroke="{MUTED}" stroke-width="1.4"/>')
    f.note(cx, 326, lab, 12)

# ---- bottom-left: dual-stream mHC ----
f.panel(40, 356, 640, 190, "blue", label="双流 mHC / SINKHORN ×20")
for i, (op, ty) in enumerate([(0.35, 412), (0.55, 444), (0.8, 476)]):
    f.raw(f'<rect x="64" y="{ty}" width="210" height="18" rx="9" fill="#3E7CB1" opacity="{op}"/>')
    f.raw(f'<line x1="280" y1="{ty+9}" x2="330" y2="{ty+9}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="3 4"/>')
for ty, t in [(421, "多条残差信息流"), (453, "双随机矩阵约束"), (485, "保证能量守恒不发散")]:
    f.txt(340, ty, t, 13, BODY, anchor="start")

# ---- bottom-right: layer roles legend ----
f.panel(700, 356, 460, 190, "purple", label="两类注意力层分工")
f.raw('<rect x="724" y="398" width="16" height="16" rx="4" fill="#DCF2E7" stroke="#3E9E84" stroke-width="1.6"/>')
f.txt(750, 411, "线性注意力层", 14.5, "#2A6B58", bold=True, anchor="start")
f.note(750, 434, "KV 缓存用量被压下来，承担主体计算", 12.5, anchor="start")
f.raw('<rect x="724" y="462" width="16" height="16" rx="4" fill="#E9E4FA" stroke="#7C6BCB" stroke-width="1.6"/>')
f.txt(750, 475, "全注意力层", 14.5, "#4A3F8F", bold=True, anchor="start")
f.note(750, 498, "保留精确检索能力，是显存开销主项", 12.5, anchor="start")
f.spark(1150, 128, 0.8)
f.spark(56, 620, 0.7, "#3E9E84")

f.save("assets/blog/figures/sensenova-attention.svg")