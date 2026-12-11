"""realtime-streaming-survey fig_pipeline: 双向扩散→实时流式的三道关卡与代表配方."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="三道关卡，才算实时", sub="BIDIRECTIONAL DIFFUSION → REAL-TIME STREAMING · THREE GATES", accent="purple",
        footer="流式生成 = 因果化 + 少步化 + 长程记忆 · 三者必须同时成立（主线一小结）")

gates = [
    (40, "blue", 1, "因果化", ["逐块自回归 + block-causal", "曝光偏差是核心矛盾"],
     ["Self/Rolling/Wave/Ms Forcing"]),
    (435, "purple", 2, "少步化", ["把多步教师蒸馏成少步学生", "DMD / rCM / 自蒸馏"],
     ["Causal Forcing++ · TriTD ·", "Mass/Elastic/Mask Forcing · UnStep"]),
    (830, "amber", 3, "长程一致", ["分钟级漂移与记忆消退", "记忆检索 / 场所持久性"],
     ["Nostos · Agentic LongLive ·", "GOCS · Matrix-Game 3.5"]),
]
for x, acc, num, title, lines, reps in gates:
    f.card(x, 150, 330, 118, acc, num=num, title=title, lines=lines, tsize=19, bsize=13)
    a, al, _ = PAL[acc]
    f.raw(f'<rect x="{x}" y="284" width="330" height="76" rx="10" fill="{al}" fill-opacity="0.5" stroke="{a}" stroke-width="1.4" stroke-dasharray="8 6"/>')
    f.txt(x + 165, 306, "代表配方", 12, MUTED, bold=True)
    for i, r in enumerate(reps):
        f.txt(x + 165, 328 + i * 20, r, 12.5, BODY)
f.arrow(372, 209, 433, 209, PAL["blue"][0], sw=2.4)
f.arrow(767, 209, 828, 209, PAL["purple"][0], sw=2.4)

# ---- insight band ----
f.card(40, 396, 1120, 120, "green", title="洞察：三者必须同时成立才算“实时”", tsize=18,
       lines=["只因果化不少步会超时 · 只少步不自展开会漂移 · 只流式不记忆会“忘了自己是谁”",
              "参数侧记忆（self-forcing/GOCS）省显存但容量有限 · 记忆侧检索容量大但引入墙钟开销"], bsize=13.5)
f.raw('<rect x="40" y="548" width="1120" height="50" rx="10" fill="#E9E4FA" stroke="#7C6BCB" stroke-width="1.6" stroke-dasharray="10 7"/>')
f.txt(600, 578, "三个可复用旋钮：重放窗口长度 · 单窗口可微步数 · 是否引入感知损失（LPIPS/DINOv2）", 13, "#4A3F8F")
f.spark(1150, 130, 0.8)
f.spark(1150, 532, 0.7, "#3E9E84")

f.save("assets/blog/realtime-streaming-survey/fig_pipeline.svg")