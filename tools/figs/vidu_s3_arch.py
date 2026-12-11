"""Golden example 2: Vidu S3 three-component architecture + task routing band."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="Vidu S3 三组件", sub="SHENGSHU-AI/VIDU-S3 · README MODEL COMPONENTS", accent="purple",
        footer="S3-Bench 500 case（147+229+124）· Studio 8 卡评测 · CLI 4 卡离线 MP4 · 磁盘 70–150GB")

# ---- three component cards ----
f.card(40, 150, 330, 210, "blue", title="S3-Director", en="NO GPU", tsize=20,
       lines=["实时导演 + 媒体中继",
              "Avatar 分支 → 音频模型（语音→动作）",
              "Editing 分支 → VLM 导演",
              "指令/时间轴下发 · 参考图路由",
              "首帧/驱动视频接入"], bsize=13.5)
f.card(435, 150, 330, 210, "purple", title="S3-Engine", en="GPU", tsize=20,
       lines=["视频推理 + H.264 流式编码",
              "MoE DiT 推理 · refiner + VAE",
              "EP/TP/SP 多卡 · 混合注意力",
              "W4A8 量化 · CUDA Graph（Editing）",
              "按需拉 checkpoint（HF/ModelScope）"], bsize=13.5)
f.card(830, 150, 330, 210, "green", title="S3-Studio", en="BROWSER", tsize=20,
       lines=["浏览器端 · 零安装",
              "指令输入 / 参考图上传",
              "流式解码播放 · 交互回传",
              "在线 demo: vidu.cn/vidu-stream"], bsize=13.5)

# ---- arrows between components ----
f.arrow(372, 255, 433, 255, PAL["blue"][0], label="指令/音频", ldy=-10, lsize=12)
f.arrow(767, 255, 828, 255, PAL["purple"][0], label="H.264 流", ldy=-10, lsize=12)
f.path_arrow("M 995,362 Q 995,420 600,420 Q 205,420 205,362", PAL["green"][0],
             label="交互回传", lx=600, ly=414, sw=2.2, dash="7 6")

# ---- task routing band ----
f.panel(40, 452, 1120, 150, "amber", label="三任务在 Director 里的分流（§2.4 运行时分工）")
tasks = [
    ("Avatar", "blue", ["音频模型 → 驱动语音进 DiT", "观众语音 + 指令时间轴 + 参考图"]),
    ("Editing", "purple", ["VLM 导演 → 源视频流进 DiT", "保留源音频 · ≤2 参考图 · 指令编辑"]),
    ("Game", "green", ["coding agent + 引擎 + 渲染器", "代码世界 → 低保真 RGB → 风格化输出"]),
]
x = 62
for name, acc, lines in tasks:
    f.card(x, 486, 352, 96, acc, title=name, lines=lines, tsize=17, bsize=12.8)
    x += 374
f.spark(1150, 130, 0.8)
f.spark(56, 620, 0.7, "#7C6BCB")

f.save("assets/blog/figures/vidu-s3-arch.svg")