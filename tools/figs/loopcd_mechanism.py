"""loopcd-mechanism: pass chain -> d = h_R - h_1 -> extrapolation -> shared head; two explanation panels."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY


def box(f, x, y, w, h, acc, title, sub, tsize=14, ssize=11.5, tcol=None):
    a, al, _ = PAL[acc]
    f.raw(f'<rect x="{x+3}" y="{y+4}" width="{w}" height="{h}" rx="10" fill="{al}" opacity="0.45"/>')
    f.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FFFDF8" stroke="{a}" stroke-width="2.2"/>')
    f.txt(x + w / 2, y + 27, title, tsize, tcol or INK, bold=True)
    f.txt(x + w / 2, y + 48, sub, ssize, MUTED)


f = Fig(title="沿修正方向再走半步", sub="LoopCD-Hidden · 同一前向轨迹内完成对比解码 · 几乎零额外 FLOPs · 不跑 coda · 不过两次 LM 头",
        accent="purple",
        footer="LoopCD 的定位：推理期预算旋钮，不是精度上限突破 —— 把「多跑几轮」兑换成「同样质量少跑几轮」")

# ---- pass chain ----
box(f, 40, 140, 170, 64, "blue", "pass 1", "h₁ · 低算力弱预测")
f.arrow(210, 172, 250, 172, INK, label="…×", ldy=-10, lsize=11.5)
box(f, 250, 140, 170, 64, "blue", "pass 2", "h₂")
f.arrow(420, 172, 460, 172, INK, label="…×", ldy=-10, lsize=11.5)
box(f, 460, 140, 180, 64, "blue", "pass R（末轮）", "h_R · 高算力强预测", tcol="#2A5580")
f.path_arrow("M 640,172 L 720,172", PAL["purple"][0], label="d = h_R − h₁", lx=682, ly=152,
             sw=2.4, dash="8 5", rough=False, lsize=12)
box(f, 720, 140, 220, 64, "purple", "h′ = h_R + ω·d", "ω = 0.15 · 外推半步", tcol="#5A4BB0")
f.arrow(830, 204, 830, 240, PAL["green"][0], sw=2.4)
box(f, 720, 240, 220, 56, "green", "统一输出头", "一次 logit · 不是两次", tsize=13, ssize=10.5, tcol="#2A6B58")

# ---- left panel: what it flips ----
f.panel(40, 330, 560, 272, "amber", label="它只动「犹豫题」")
f.txt(64, 372, "前两名 logit 差距 < 0.12 的 token 才可能翻转", 12.5, BODY, anchor="start")
f.txt(64, 396, "整体 5.8%–14.9% 的答案被重排，其余逐位不变", 12.5, BODY, anchor="start")
f.txt(64, 420, "已答对的题：前两名早已分离，引导无隙可乘", 12.5, BODY, anchor="start")
f.raw('<line x1="64" y1="440" x2="576" y2="440" stroke="#C9C2B0" stroke-width="1.4" stroke-dasharray="2 6"/>')
f.txt(64, 468, "净收益 +2.1–3.5pp（四家族一致）", 13, "#2A6B58", bold=True, anchor="start")
f.txt(64, 494, "Token 砍 14.5%（LCB v6）· 13.9%（AIME 25）", 13, "#2A5580", bold=True, anchor="start")
f.txt(64, 520, "Agentic 状态规划 98.75% → 100%（收尾题被救回）", 13, "#5A4BB0", bold=True, anchor="start")

# ---- right panel: why free ----
f.panel(640, 330, 520, 272, "green", label="为什么是「免费」的")
f.txt(664, 372, "弱预测不用另跑一个小模型 ——", 12.5, BODY, anchor="start")
f.txt(664, 396, "早循环的隐藏状态本身就是低算力版本", 12.5, BODY, anchor="start")
f.txt(664, 420, "两者来自同一条轨迹，天然对齐", 12.5, BODY, anchor="start")
f.raw('<line x1="664" y1="440" x2="1136" y2="440" stroke="#C9C2B0" stroke-width="1.4" stroke-dasharray="2 6"/>')
f.txt(664, 468, "对比：标准对比解码要挂一个弱模型前向，", 12.5, BODY, anchor="start")
f.txt(664, 492, "FLOPs 直接翻倍；LoopCD-Hidden 只加一次", 12.5, BODY, anchor="start")
f.txt(664, 520, "减法 + 缩放 —— 相对前向几乎为零", 13, "#2A6B58", bold=True, anchor="start")

f.spark(1150, 130, 0.8)
f.spark(56, 624, 0.7, "#7C6BCB")
f.save("assets/blog/figures/loopcd-mechanism.svg")