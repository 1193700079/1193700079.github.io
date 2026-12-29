"""Observation cutoffs in the illustrative wipe-the-table sequence."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, INK, MUTED, PAL, SEP

f = Fig(title="同一段录像，三次交卷", sub="VIDEO UNDERSTANDING    /    03", accent="green",
        footer="假想场景  ·  色条表示能用的画面，圆点表示输入截止时刻。在线识别和预判都可以用第 8 秒以前的历史。")


def x(second):
    return 300 + (second - 8) * 110


f.txt(x(12), 146, "抹布碰到桌面", 23, INK, bold=True)
for second in range(8, 16):
    start = x(second)
    f.txt(start, 196, f"{second} 秒", 19, INK if second == 12 else MUTED, bold=second == 12)
    f.raw(f'<path d="M{start} 213 V552" stroke="{SEP}" stroke-width="2" stroke-dasharray="4 7"/>')

rows = [
    ("离线识别", "整段做了什么", "blue", 12, 15),
    ("在线识别", "第 13 秒正在做什么", "green", 8, 13),
    ("提前一秒", "第 12 秒会开始做什么", "purple", 8, 11),
]
for i, (name, prompt, role, begin, end) in enumerate(rows):
    y = 265 + 125 * i
    a, light, dark = PAL[role]
    f.txt(56, y - 3, name, 26, dark, bold=True, anchor="start")
    f.txt(56, y + 29, prompt, 17, INK, anchor="start")
    f.raw(f'<path d="M{x(8)} {y} H{x(12 if end == 11 else 15)}" stroke="{SEP}" stroke-width="2"/>')
    f.raw(f'<rect x="{x(begin)}" y="{y - 23}" width="{x(end) - x(begin)}" height="46" '
          f'rx="10" fill="{light}" stroke="{a}" stroke-width="2.3"/>')
    f.txt((x(begin) + x(end)) / 2, y + 7, f"看到第 {end} 秒", 20, dark, bold=True)
    f.raw(f'<circle cx="{x(end)}" cy="{y}" r="8" fill="{a}"/>')

red = PAL["red"][0]
f.raw(f'<path d="M{x(12)} 208 V555" stroke="{red}" stroke-width="3" stroke-dasharray="8 6"/>')
f.raw(f'<path d="M{x(11) + 13} 515 H{x(12) - 8}" fill="none" stroke="{red}" stroke-width="2.5" '
      'marker-start="url(#ah-red)" marker-end="url(#ah-red)"/>')
f.txt((x(11) + x(12)) / 2, 490, "1 秒", 19, PAL["red"][2], bold=True)
f.txt(x(12) + 29, 523, "预判时看不到这一秒", 19, INK, anchor="start")
f.spark(1100, 113, 1.2)
f.save("assets/blog/figures/video-understanding-cutoff.svg")
