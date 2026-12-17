"""Two illustrations for the S5000 field notes, using the existing blog palette."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, INK, MUTED, PAL


def bond():
    f = Fig(title="一对原子，两个方向", sub="Cr / Ni    ·    DPA4C NANO", accent="green")
    green, light, dark = PAL["green"]
    f.pill(1030, 48, "同一训练步", "green", 22, 44, center=True)
    f.raw(f'<path d="M276 206 H924 M276 193 v26 M924 193 v26" stroke="{INK}" '
          'stroke-width="2.5" fill="none"/>')
    f.txt(600, 185, "距离 r", 30, INK, bold=True)
    f.arrow(600, 207, 600, 264, green, sw=3)
    f.raw(f'<rect x="347" y="277" width="516" height="93" rx="24" fill="{green}" opacity=".22"/>')
    f.raw(f'<rect x="342" y="271" width="516" height="93" rx="24" fill="{light}" '
          f'stroke="{INK}" stroke-width="2.8"/>')
    f.txt(600, 330, "径向网络 R(r) 只算一次", 34, dark, bold=True)
    for x, atom, role, center, heading, caption in (
        (205, "Cr", "blue", 318, "铬看镍    Cr → Ni", "铬、镍的有序元素对    ·    方向 +u"),
        (995, "Ni", "purple", 882, "镍看铬    Ni → Cr", "镍、铬的有序元素对    ·    方向 −u"),
    ):
        ink, pale, deep = PAL[role]
        f.raw(f'<circle cx="{x+5}" cy="212" r="59" fill="{pale}"/>'
              f'<circle cx="{x}" cy="206" r="58" fill="{pale}" stroke="{INK}" stroke-width="3"/>'
              f'<circle cx="{x-27}" cy="176" r="8" fill="white" opacity=".88"/>')
        f.txt(x, 223, atom, 52, deep, bold=True)
        start = 489 if x < 600 else 711
        f.raw(f'<path d="M{start} 365 C{start} 405 {center} 383 {center} 430" fill="none" '
              f'stroke="{ink}" stroke-width="3.2" marker-end="url(#ah-{role})"/>')
        f.raw(f'<rect x="{center-253}" y="441" width="506" height="116" rx="19" '
              f'fill="{pale}" stroke="{ink}" stroke-width="2.5"/>')
        f.txt(center, 488, heading, 32, deep, bold=True)
        f.txt(center, 532, caption, 23, INK)
    f.txt(600, 625, "反向传播时，把两个方向传回的梯度相加，再传入径向网络。", 26, INK)
    f.spark(90, 350, 1.2)
    f.spark(1100, 350, 1.0, green)
    f.save("assets/blog/figures/s5000-bond.svg")


def checkpoints():
    # Overall training ratios are geometric means over all three tasks, not A08 alone.
    runs = [("V12", 148.98), ("V13", 166.16), ("V13b", 174.62),
            ("V14", 175.83), ("V15", 179.48), ("V16", 183.69)]
    f = Fig(title="训练更快了，银钯模型没变", accent="green")
    f.pill(1018, 43, "S5000 开发卡实测", "green", 21, 44, center=True)
    f.txt(64, 143, "三题训练加速比的几何平均", 24, INK, anchor="start")
    bottom, scale = 468, 1.4
    for value in range(0, 201, 50):
        y = bottom - scale*value
        f.txt(114, y+7, f"{value}×" if value else "0", 20, MUTED, anchor="end")
        f.raw(f'<path d="M134 {y} H1144" stroke="#C9C2B0" stroke-dasharray="5 7" stroke-width="1.6"/>')
    for i, (version, ratio) in enumerate(runs):
        x, h = 216+i*167, scale*ratio
        ink, pale, deep = PAL["green" if version == "V16" else "blue"]
        y = bottom-h
        f.raw(f'<path d="M{x-56} {bottom} V{y+12:.2f} q0 -12 12 -12 h88 q12 0 12 12 V{bottom} Z" '
              f'fill="{pale}" stroke="{ink}" stroke-width="2.6"/>')
        f.txt(x, y-16, f"{ratio:.2f}×", 25, deep, bold=True)
        f.txt(x, 505, version, 25, INK, bold=True)
    f.raw(f'<path d="M134 {bottom} H1144" stroke="{INK}" stroke-width="2.4"/>')
    f.raw('<path d="M216 525 v12 H1051 v-12 M634 537 v23" fill="none" stroke="#D99A34" stroke-width="3"/>')
    f.pill(634, 560, "六次 A08 开发集训练，检查点的 SHA-256 完全相同", "amber", 25, 58, center=True)
    f.spark(66, 587, 1.15)
    f.save("assets/blog/figures/s5000-checkpoint.svg")


if __name__ == "__main__":
    bond()
    checkpoints()
