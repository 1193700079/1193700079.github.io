"""Vidu S3 three tasks: three entry cards (Avatar/Editing/Game) + shared-infra footer band."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY, SEP, tw

f = Fig(title="一个模型，三种「陪你」", sub="ONE MODEL · THREE OFFICIAL ENTRIES · SHARED 130B+ MOE BACKBONE",
        accent="purple",
        footer="在线 vidu.cn/vidu-stream · API platform.vidu.cn · 权重 HF / ModelScope 全免费")


def task_card(x, letter, name, acc, tagline, inp, out_lines, notes, two_out=False):
    a, al, ad = PAL[acc]
    y, w, h = 150, 360, 350
    rot = 0.25 if (int(x) % 2 == 0) else -0.25
    f.raw(f'<g transform="rotate({rot} {x+w/2} {y+h/2})">')
    f.raw(f'<rect x="{x+4}" y="{y+6}" width="{w}" height="{h}" rx="14" fill="{al}" opacity="0.45"/>')
    f.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#FFFDF8" stroke="{INK}" stroke-width="2.3"/>')
    cx = x + w / 2
    # letter badge
    f.raw(f'<circle cx="{cx}" cy="{y+42}" r="24" fill="{al}" stroke="{a}" stroke-width="2"/>')
    f.txt(cx, y + 49, letter, 20, ad, bold=True)
    f.txt(cx, y + 92, name, 19, ad, bold=True, ls=2)
    f.txt(cx, y + 116, tagline, 13, BODY)
    # input pill
    iw = tw(inp, 12.5) + 30
    f.raw(f'<rect x="{cx-iw/2:.0f}" y="{y+132}" width="{iw:.0f}" height="32" rx="9" fill="#FFFDF8" stroke="{SEP}" stroke-width="1.6"/>')
    f.txt(cx, y + 153, inp, 12.5, BODY)
    f.arrow(cx, y + 166, cx, y + 184, a, sw=2.2)
    # output pill(s)
    if two_out:
        ow = 150
        for i, ot in enumerate(out_lines):
            ox = cx - ow - 6 + i * (ow + 12)
            f.raw(f'<rect x="{ox:.0f}" y="{y+186}" width="{ow}" height="32" rx="9" fill="{al}" stroke="{a}" stroke-width="1.8"/>')
            f.txt(ox + ow / 2, y + 207, ot, 12, ad, bold=True)
        f.arrow(cx - 6, y + 202, cx + 6, y + 202, a, sw=2)
    else:
        ow = tw(out_lines[0], 12.5) + 30
        f.raw(f'<rect x="{cx-ow/2:.0f}" y="{y+186}" width="{ow:.0f}" height="32" rx="9" fill="#DCF2E7" stroke="#3E9E84" stroke-width="1.8"/>')
        f.txt(cx, y + 207, out_lines[0], 12.5, "#2A6B58", bold=True)
    # notes
    for i, n in enumerate(notes):
        f.txt(cx, y + 252 + i * 24, n, 12, MUTED)
    f.raw('</g>')


task_card(40, "A", "AVATAR", "purple", "你说什么，它就动什么",
          "照片 + 你的实时语音", ["会听会说的视频角色（实时）"],
          ["中途换指令 · 递参考图改画面", "下一个半秒就接上", "VLM 当导演 · 状态机管切换"])
task_card(420, "E", "EDITING", "green", "对着正在播的视频，实时下指令",
          "正在播的视频流", ["边播边改 · 原声音节奏不动"],
          ["「换海边」「加雪」「卡通化」", "一句自然语言 = 一个剪辑操作", "不用剪辑软件 · 消费级显卡实时"])
task_card(800, "G", "GAME", "blue", "它写游戏，也画游戏",
          "你描述想要的游戏", ["代码 → 引擎", "→ 风格化画面"],
          ["描述 → 代码 → 可玩画面", "整条链同一个模型闭环", "WASD 操作 · 头追踪 VR"], two_out=True)

# ---- footer band ----
f.raw('<rect x="40" y="524" width="1120" height="86" rx="12" fill="#FFFDF8" stroke="#2B2B33" stroke-width="2"/>')
f.txt(600, 550, "三件事共用一套 130B+ MoE 骨架 · 不是三个独立 demo", 14.5, INK, bold=True)
f.txt(600, 574, "你拿到手是一套「实时视频生成」基础设施——能立刻搭自己的产品", 12.5, BODY)
f.txt(600, 596, "在线 vidu.cn/vidu-stream · API platform.vidu.cn · 权重 HF / ModelScope 全免费", 12, MUTED)
f.spark(1150, 128, 0.8)
f.spark(56, 620, 0.7, "#7C6BCB")

f.save("assets/blog/figures/vidu-s3-three-tasks.svg")