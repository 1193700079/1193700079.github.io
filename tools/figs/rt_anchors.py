"""realtime-streaming-survey fig_anchors: Wan-Streamer vs Vidu S3 两锚点建模与服务栈对照."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="两个锚点，两套配方", sub="WAN-STREAMER VS VIDU S3 · MODELING & SERVING STACK", accent="blue",
        footer="二者互补：Wan-Streamer 给出最完整的端到端延迟账本 · Vidu S3 给出最适合消费级/工作站硬件的并行与量化配方")

# ---- left panel: Wan-Streamer ----
f.panel(40, 150, 530, 452, "blue", label="Wan-Streamer（阿里 Wan）")
f.card(60, 172, 490, 96, "blue", title="单一 Transformer", en="END-TO-END",
       lines=["语言+音频+视频 token 交错", "block-causal attention · 160ms 流单元@25fps"], tsize=17, bsize=13)
f.arrow(177, 270, 177, 288, PAL["blue"][0], sw=2.2)
f.arrow(432, 270, 432, 288, PAL["blue"][0], sw=2.2)
f.card(60, 292, 225, 104, "blue", title="thinker（1卡）", tsize=15.5,
       lines=["感知/语言状态", "KV构建 · 最终解码"], bsize=12.5)
f.card(325, 292, 225, 104, "purple", title="performer（N卡）", tsize=15.5,
       lines=["Ulysses 上下文并行", "隐变量去噪"], bsize=12.5)
f.arrow(287, 344, 323, 344, INK, sw=2.2)
f.raw('<rect x="60" y="416" width="490" height="80" rx="10" fill="#DCF2E7" stroke="#3E9E84" stroke-width="1.8"/>')
f.txt(305, 444, "蒸馏：CFG+多步flow-matching → 少步学生", 13.5, "#2A6B58", bold=True)
f.txt(305, 468, "rolling distillation + self-forcing 抗长程退化", 12.5, "#2A6B58")
f.raw('<rect x="60" y="520" width="490" height="48" rx="10" fill="#DCEBF7" stroke="#3E7CB1" stroke-width="1.6" stroke-dasharray="10 7"/>')
f.txt(305, 549, "模型侧≈200ms · 含网络≈550ms · 192×336→640×368", 12.5, "#2A5578")

# ---- right panel: Vidu S3 ----
f.panel(630, 150, 530, 452, "purple", label="Vidu S3（清华 / 生数）")
f.card(650, 172, 490, 96, "purple", title="统一 MoE DiT 骨干", en="ONE BACKBONE",
       lines=["S3-Avatar / S3-Editing / S3-Game", "一族流式生成器共享骨干"], tsize=17, bsize=13)
f.arrow(762, 270, 762, 288, PAL["purple"][0], sw=2.2)
f.arrow(1027, 270, 1027, 288, PAL["purple"][0], sw=2.2)
f.card(650, 292, 225, 104, "purple", title="张量并行+token分片", tsize=14.5,
       lines=["QKV按head切", "expert权重分片"], bsize=12.5)
f.card(915, 292, 225, 104, "amber", title="逐层混合注意力", tsize=15.5,
       lines=["Sage/Sparge/SLA", "W4A8 + grouped GEMM"], bsize=12.5)
f.raw('<rect x="650" y="416" width="490" height="80" rx="10" fill="#DCF2E7" stroke="#3E9E84" stroke-width="1.8"/>')
f.txt(895, 444, "Self-Replay Forcing：无梯度AR展开→窗口重噪", 13.5, "#2A6B58", bold=True)
f.txt(895, 468, "单次可微重放 · DMD+LPIPS+DINOv2 · FastVS2R", 12.5, "#2A6B58")
f.raw('<rect x="650" y="520" width="490" height="48" rx="10" fill="#E9E4FA" stroke="#7C6BCB" stroke-width="1.6" stroke-dasharray="10 7"/>')
f.txt(895, 549, "消费级GPU 实时 1080p · 支持 VR 左右眼", 12.5, "#4A3F8F")

# ---- center VS badge ----
f.raw(f'<line x1="570" y1="360" x2="630" y2="360" stroke="{INK}" stroke-width="2" stroke-dasharray="3 5"/>')
f.raw('<g filter="url(#rough)"><circle cx="600" cy="360" r="26" fill="#FFFDF8" stroke="#2B2B33" stroke-width="2.4"/></g>')
f.txt(600, 367, "VS", 19, INK, bold=True)
f.spark(600, 130, 0.8)
f.spark(1146, 620, 0.7, "#7C6BCB")

f.save("assets/blog/realtime-streaming-survey/fig_anchors.svg")