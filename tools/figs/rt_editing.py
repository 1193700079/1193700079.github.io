"""realtime-streaming-survey fig_editing: 流式编辑约束结构（输入逐块/指令或参考图/跨块一致不漂移）."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="流式编辑：自由度与一致性的拉锯", sub="REAL-TIME STREAMING VIDEO EDITING · FREEDOM VS CONSISTENCY", accent="purple",
        footer="局部编辑 × 全局自回归：每块只看得到历史、看不到未来 · 用结构先验替代未来信息")

f.card(40, 160, 330, 120, "blue", title="输入视频流", en="INPUT", tsize=19,
       lines=["逐块到达，不能看未来", "编辑必须跟上输入流"], bsize=13.5)
f.card(435, 160, 330, 120, "purple", title="编辑目标", en="EDIT", tsize=19,
       lines=["换主体/换背景/风格化/新视角", "（指令或参考图）"], bsize=13.5)
f.card(830, 160, 330, 120, "green", title="输出流", en="OUTPUT", tsize=19,
       lines=["非编辑区域不漂移", "唇/身份/背景跨块一致"], bsize=13.5)
f.arrow(372, 220, 433, 220, PAL["blue"][0], sw=2.4)
f.arrow(767, 220, 828, 220, PAL["purple"][0], sw=2.4)

# ---- key designs panel with pills ----
f.panel(40, 332, 1120, 118, "amber", label="关键设计 · 用结构先验替代未来信息")
pills = [("frame-aligned attention", "blue"), ("in-context reference injection", "purple"),
         ("单向+双向 caption", "green"), ("滑窗 KV cache", "amber")]
x = 62
for text, acc in pills:
    w = f.pill(x, 380, text, acc, size=14, h=36)
    x += w + 24

# ---- tension band + representatives ----
f.raw('<rect x="40" y="480" width="1120" height="52" rx="10" fill="#FBE1DA" stroke="#DE6A5C" stroke-width="1.8" stroke-dasharray="10 7"/>')
f.txt(600, 511, "本质难点：“非编辑区域不漂移” 与 “编辑区域及时生效” 直接拉扯", 13.5, "#8A3F34", bold=True)
f.txt(600, 566, "代表：Streaming Video Diffusion · SVEET · SANA-Streaming · LiveEdit · EditStream · Vidu S3-Editing", 12.5, MUTED)
f.spark(1150, 130, 0.8)
f.spark(56, 296, 0.7, "#7C6BCB")
f.spark(1150, 466, 0.7, "#DE6A5C")

f.save("assets/blog/realtime-streaming-survey/fig_editing.svg")