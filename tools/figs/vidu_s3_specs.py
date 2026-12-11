"""Vidu S3 three-task model specs: three row cards with pipeline pills + footer band."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY, tw

f = Fig(title="三任务 · 同一 MoE DiT 骨架", sub="README MODEL COMPONENTS + PAPER FIG.1 · PRO/MINI DUAL BACKBONE",
        accent="blue",
        footer="Pro/Mini 双骨干 + 任务专用 refiner —— 消费级 GPU 上跑 1080p 实时的关键参数选择")


def pipeline(x, y, items, size=12, h=30, agap=22):
    """items: list of (text, accent). Draws pills joined by arrows. Returns end x."""
    for i, (t, acc) in enumerate(items):
        w = f.pill(x, y, t, acc, size=size, h=h)
        if i < len(items) - 1:
            f.arrow(x + w + 3, y + h / 2, x + w + agap - 3, y + h / 2, PAL[acc][0], sw=2)
        x += w + agap
    return x


rows = [
    # (y, accent, title, en, input_line, pipeline_items, note)
    (140, "blue", "AVATAR · 角色流式生成", "STREAMING AVATAR",
     "输入：首帧 portrait + 驱动语音 + 指令/时间轴 + 参考图",
     [("Pro 骨干 MoE 132.8B/23.6B 激活", "blue"), ("Refiner 12.9B dense", "green"),
      ("VAE 解码", "blue"), ("Mini 19.2B dense", "amber")],
     "音频模型处理观众语音 + VLM 导演 + 状态机（§2.4）"),
    (284, "green", "EDITING · 流式视频编辑", "STREAMING EDITING",
     "输入：源视频流 + 编辑指令 + ≤2 参考图（保留源音频）",
     [("Pro 骨干 MoE 125.0B/15.8B 激活", "green"), ("Refiner 6.5B dense", "green"),
      ("VAE 解码", "green"), ("Mini 12.8B dense", "amber")],
     "ICL 注入源+参考到同一 DiT context，M-RoPE 对齐（§3.2）"),
    (428, "purple", "GAME · 代码驱动可玩世界", "PLAYABLE WORLD",
     "两段式：agent 写游戏代码 → 引擎渲低保真 RGB → 渲染器上风格",
     [("Coding Agent（narrative/NPC/code 三智能体）", "purple"), ("游戏引擎 · 低保真 RGB", "purple"),
      ("流式渲染器 fθ^game,ar + 风格参考", "purple"), ("1080p 风格画面", "purple")],
     "WASD 控制 · 头追踪 VR"),
]

for y, acc, title, en, inp, items, note in rows:
    f.card(40, y, 1120, 132, acc, title=title, en=en, lines=[inp], tsize=17, bsize=13)
    endx = pipeline(56, y + 80, items)
    f.note(endx + 14, y + 99, note, 12, anchor="start")

# ---- footer band: shared spatial pipeline ----
f.raw('<rect x="40" y="572" width="1120" height="56" rx="10" fill="#DCEBF7" stroke="#3E7CB1" stroke-width="1.8"/>')
f.txt(600, 594, "三任务共用空间立体管线（§5）：左右眼 RGB 帧联合处理，输出同步空间视图", 13.5, "#2A5A86", bold=True)
f.txt(600, 615, "Pro/Mini 双骨干 + 任务专用 refiner —— 消费级 GPU 上跑 1080p 实时的关键参数选择", 12, "#2A5A86")
f.spark(1150, 128, 0.8)
f.spark(56, 620, 0.7, "#3E7CB1")

f.save("assets/blog/figures/vidu-s3-specs.svg")