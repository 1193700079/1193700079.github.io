"""Vidu S3 streaming chunk mechanism: timeline + KV cache + condition swap + rectified-flow formulas."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY, tw

f = Fig(title="一个 caption，多个半秒 chunk", sub="STREAMING CHUNKS · KV CACHE · RECTIFIED-FLOW (§2.2)",
        accent="blue",
        footer="生成下一个 chunk 时历史进 KV cache · caption 换 → 新 segment 起 · 交互发生在生成过程中")

# ---- chunk timeline ----
chunks = [
    (40, "chunk 1", "0–0.5s", "idle"),
    (202, "chunk 2", "0.5–1.0s", "idle"),
    (364, "chunk 3", "生成中", "active"),
    (526, "chunk 4…", "待生成", "future"),
]
for x, name, span, kind in chunks:
    if kind == "active":
        fill, stroke, tc, sc = "#DCEBF7", "#3E7CB1", "#2A5A86", "#2A5A86"
        da = ""
    elif kind == "future":
        fill, stroke, tc, sc = "#FFFDF8", "#C9C2B0", MUTED, MUTED
        da = ' stroke-dasharray="6 5"'
    else:
        fill, stroke, tc, sc = "#FFFDF8", "#2B2B33", INK, MUTED
        da = ""
    f.raw(f'<rect x="{x}" y="150" width="150" height="66" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="2"{da}/>')
    f.txt(x + 75, 178, name, 14, tc, bold=(kind == "active"))
    f.txt(x + 75, 200, span, 11.5, sc)
# segment box
f.raw('<rect x="690" y="150" width="470" height="66" rx="10" fill="#DCF2E7" stroke="#3E9E84" stroke-width="2"/>')
f.txt(925, 178, "segment = caption + 连续 chunks", 14, "#2A6B58", bold=True)
f.txt(925, 200, "caption 换 → 新 segment 起", 11.5, "#2A6B58")

# ---- KV cache panel (left) ----
f.panel(40, 252, 640, 108, "blue", label="历史 KV cache · h < i")
f.note(60, 292, "只存已生成的前 i−1 个 chunk", 12.5, anchor="start")
for i, op in enumerate([0.4, 0.4, 0.4, 0.9]):
    f.raw(f'<rect x="{60+i*44}" y="306" width="34" height="28" rx="5" fill="#3E7CB1" opacity="{op}"/>')
f.note(250, 325, "已编辑 chunk 的历史 → 自回归预测器 fθ^ar 接收", 12.5, anchor="start")
# arrow chunk3 -> KV panel
f.arrow(439, 218, 439, 250, PAL["blue"][0], sw=2.4)

# ---- condition swap panel (right) ----
f.panel(700, 252, 460, 108, "amber", label="交互发生在生成过程中")
f.note(720, 296, "换指令 → 下一 segment 用新 caption", 13, anchor="start")
f.note(720, 322, "加参考图 → 从指定 0.5s chunk 起生效", 13, anchor="start")

# ---- formula panel ----
f.panel(40, 400, 1120, 202, "purple", label="rectified-flow 速度预测（报告 §2.2 公式 1–2）")
f.txt(60, 444, "v̂^i = fθ^ar( x_t_i^i,  t_i,  r_first,  r_ref,  a_i,  c_i,  h<i )", 15.5, "#4A3F8F", bold=True, anchor="start")
f.note(60, 470, "x_t_i^i 带噪 chunk latent · a_i 对齐 speech token · c_i segment 文本 · r_first 首帧 · r_ref 参考图 · h<i 历史 KV",
       12, anchor="start")
f.txt(60, 510, "v̂^{1:M} = fθ^bi( x_t^{1:M},  t,  r_first,  r_ref,  a^{1:M},  c^{1:M} )", 15.5, "#2A6B58", bold=True, anchor="start")
f.note(60, 536, "双向预测器（整段一次，离线/训练用）", 12, anchor="start")
f.spark(1150, 128, 0.8)
f.spark(56, 620, 0.7, "#7C6BCB")

f.save("assets/blog/figures/vidu-s3-stream.svg")