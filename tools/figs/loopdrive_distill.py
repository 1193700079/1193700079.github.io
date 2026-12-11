"""loopdrive-distill: DINOv2 12 layers -> 5 loop blocks -> driving LoRA; distill quality + encoder-usage panel."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="先蒸馏，再 LoRA", sub="DINOv2 的 12 层怎么变成 5 个循环块：直接抽层不够，先蒸馏再 LoRA 才行",
        accent="purple",
        footer="数据：LoopDrive 论文表 5(b) · 循环改造的难点不在结构，在把已有表示能力原样搬进循环骨架")

# ---- three stage cards ----
f.card(40, 150, 190, 210, "blue", title="DINOv2 ViT-S", lines=["预训练 · 12 层"], tsize=16, bsize=12.5)
for i in range(6):
    f.raw(f'<rect x="60" y="{232+i*18}" width="150" height="12" rx="3" fill="#DCEBF7" stroke="#3E7CB1" stroke-width="0.8"/>')
f.card(270, 150, 220, 210, "purple", title="5 个循环块", tsize=16, bsize=12.5,
       lines=["块1 · 层 1 · ×1", "块2 · 层 2-4 · ×2", "块3 · 层 5-8 · ×4", "块4 · 层 9-11 · ×2", "块5 · 层 12 · ×1"])
f.card(530, 150, 200, 210, "green", title="驾驶 LoRA", en="STAGE 2", tsize=16, bsize=12.5,
       lines=["编码器冻结，只训 LoRA", "解码器 / 评分器从头训"])
f.arrow(230, 255, 270, 255, INK, sw=2.4)
f.arrow(490, 255, 530, 255, INK, sw=2.4)

# ---- right panel: distill quality + stage-2 encoder usage ----
f.panel(760, 150, 400, 352, "amber", label="蒸馏质量 · 教师 DINOv2 为基准")
f.txt(784, 198, "ImageNet 分类", 13, BODY, anchor="start")
f.bar(920, 184, 150, 16, 77.1 / 79.7, "blue")
f.txt(1078, 198, "77.1%", 12.5, INK, bold=True, anchor="start")
f.txt(920, 222, "教师 79.7%", 11.5, MUTED, anchor="start")
f.txt(784, 254, "ADE20k 分割 mIoU", 12.5, BODY, anchor="start")
f.bar(930, 240, 140, 16, 39.7 / 43.1, "blue")
f.txt(1078, 254, "39.7", 12.5, INK, bold=True, anchor="start")
f.txt(930, 278, "教师 43.1", 11.5, MUTED, anchor="start")
f.raw('<line x1="784" y1="300" x2="1136" y2="300" stroke="#C9C2B0" stroke-width="1.4" stroke-dasharray="2 6"/>')
f.txt(784, 326, "第二阶段 · 编码器怎么用", 13, INK, bold=True, anchor="start")
for y, name, v, acc in [(352, "完全冻结", 86.3, "blue"), (380, "全量微调", 89.5, "blue"), (408, "LoRA", 91.5, "green")]:
    f.txt(784, y, name, 12.5, "#2A6B58" if acc == "green" else BODY, bold=(acc == "green"), anchor="start")
    f.bar(900, y - 12, 160, 16, (v - 84) / 8, acc)
    f.txt(1068, y, f"{v}", 12.5, "#2A6B58" if acc == "green" else INK, bold=True, anchor="start")
f.txt(784, 444, "全量微调破坏蒸馏特征，", 12, MUTED, anchor="start")
f.txt(784, 466, "完全冻结无法适应驾驶，LoRA 居中。", 12, MUTED, anchor="start")

# ---- bottom left: two paths into the loop ----
f.panel(40, 400, 690, 150, "green", label="把 12 层搬进循环的四种做法（navval PDMS）")
f.txt(60, 442, "直接抽 5 层 + LoRA 微调", 12.5, BODY, anchor="start")
f.bar(330, 428, 280, 18, (87.5 - 85) / 7, "red")
f.txt(620, 442, "87.5", 13, "#B0453A", bold=True, anchor="start")
f.txt(60, 494, "先蒸馏 ImageNet 特征，再 LoRA", 12.5, BODY, anchor="start")
f.bar(330, 480, 280, 18, (91.5 - 85) / 7, "green")
f.txt(620, 494, "91.5", 13, "#2A6B58", bold=True, anchor="start")
f.pill(660, 452, "+4.0 PDMS", accent="green", size=12, h=26, center=True)
f.arrow(200, 452, 200, 476, PAL["green"][0], sw=2.0, dash="4 4")

f.spark(1150, 130, 0.8)
f.spark(56, 624, 0.7, "#7C6BCB")
f.save("assets/blog/figures/loopdrive-distill.svg")