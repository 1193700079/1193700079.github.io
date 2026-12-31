"""Four worked examples for the Jeff Dean reading series, on the blog's paper grid."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, INK, MUTED, PAL, SEP


def sheet(title, accent):
    f = Fig(accent=accent)
    f.txt(57, 86, title, 62, INK, anchor="start", fam="MaShanZheng")
    f.raw('<path d="M58 113 Q361 128 722 111" stroke="#DE6A5C" stroke-width="7" '
          'opacity=".54" filter="url(#rough)" stroke-linecap="round" fill="none"/>')
    f.spark(1110, 78, 1.65, PAL[accent][0])
    return f


def strip(f, x, y, w, h, role=None, radius=12):
    stroke, fill = (SEP, "#FFFDF8") if role is None else PAL[role][:2]
    dash = ' stroke-dasharray="8 8"' if role is None else ''
    f.raw(f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" rx="{radius}" '
          f'fill="{fill}" stroke="{stroke}" stroke-width="3"{dash}/>')


def fanout():
    f = sheet("等齐时，整页有多容易迟到？", "blue")
    f.txt(600, 196, "每路各有 1% 的机会迟到，彼此独立", 42, INK)
    for i, (n, role) in enumerate([(1, "blue"), (30, "green"), (100, "red")]):
        y = 249 + i * 128
        risk = 1 - .99 ** n
        f.txt(206, y + 53, f"{n} 路", 50, INK, True, anchor="end")
        strip(f, 256, y, 650, 72)
        strip(f, 256, y, 650 * risk, 72, role, 3 if n == 1 else 11)
        f.txt(1031, y + 55, f"{risk:.1%}", 56, PAL[role][2], True)
    f.txt(256, 641, "0%", 38, MUTED)
    f.txt(906, 641, "100%", 38, MUTED)
    f.save("assets/blog/figures/jeff-dean-fanout.svg")


def wire():
    f = sheet("经过旧网关，还剩哪几个字段？", "green")
    columns = [(304, 326, "查询号", "08 96 01", "blue"),
               (650, 240, "操作号", "10 07", "green"),
               (910, 235, "保存", "18 01", "purple")]
    for x, width, name, _, role in columns:
        f.txt(x + width / 2, 187, name, 43, PAL[role][2], True)
    for i, label in enumerate(["输入", "二进制", "转 JSON", "只抄旧字段"]):
        y = 218 + i * 108
        f.txt(274, y + 55, label, 43, INK, True, anchor="end")
        for j, (x, width, _, data, role) in enumerate(columns):
            keep = i < 2 or j == 0
            strip(f, x, y, width, 78, role if keep else None)
            f.txt(x + width / 2, y + 57, data if keep else "缺失",
                  51 if keep else 39, PAL[role][2] if keep else MUTED, keep)
    f.save("assets/blog/figures/jeff-dean-wire.svg")


def errors():
    f = sheet("抬高 3 的偏置，谁多错了？", "purple")
    for x, text, role in [(96, "真值为 3", "purple"), (584, "其余九类", "amber")]:
        strip(f, x, 165, 51, 45, role)
        f.txt(x + 78, 204, text, 44, INK, True, anchor="start")
    for i, (total, threes) in enumerate([(206, 133), (109, 14)]):
        y = 267 + i * 157
        f.txt(140, y + 60, ["原来", "调整后"][i], 46, INK, True)
        x = 268
        for n, role in [(threes, "purple"), (total - threes, "amber")]:
            width = n * 3.45
            strip(f, x, y, width, 87, role, 5)
            center = x + width / 2
            if width < 65:
                f.txt(center, y - 23, str(n), 46, PAL[role][2], True)
                f.raw(f'<path d="M{center} {y-14} v49" stroke="{PAL[role][0]}" stroke-width="3"/>')
            else:
                f.txt(center, y + 58, str(n), 50, PAL[role][2], True)
            x += width
        f.txt(1070, y + 60, str(total), 53, INK, True)
    f.txt(1070, 204, "总错题", 42, INK)
    f.txt(600, 614, "3 少错 119 张，其他数字多错 22 张", 48, INK, True)
    f.save("assets/blog/figures/jeff-dean-errors.svg")


def rounds():
    f = sheet("同样写完 700 个 token", "amber")
    for i, (ms, kept, role) in enumerate([(25, 5, "blue"), (20, 3.5, "red")]):
        y = 162 + 213 * i
        n = int(700 / kept)
        elapsed = ms * n / 1000
        color = PAL[role][2]
        f.txt(60, y + 40, f"每轮 {ms} ms，平均留 {kept} 个", 46, INK, True, anchor="start")
        f.txt(1135, y + 40, f"{kept * 1000 / ms:.0f} token/s", 47, color, True, anchor="end")
        strip(f, 63, y + 71, elapsed * 212, 87, role)
        f.txt(93, y + 131, f"{n} 轮", 50, color, True, anchor="start")
        f.txt(1030, y + 131, f"{elapsed:.1f} 秒", 53, INK, True)
    f.txt(600, 625, "每轮省 5 ms，多跑 60 轮", 46, INK, True)
    f.save("assets/blog/figures/jeff-dean-rounds.svg")


if __name__ == "__main__":
    fanout()
    wire()
    errors()
    rounds()
