"""Vidu S3 inference stack: four co-designs (2x2 cards + summary band)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY, tw

f = Fig(title="把 130B+ 压进消费级 GPU", sub="VIDU S3 INFERENCE STACK · FOUR CO-DESIGNS (§2.3/§3.3)",
        accent="purple",
        footer="报告 Fig.7 · 四组件协同 · 软件-硬件 co-design · 延承 TurboDiffusion / TurboServe")


def pill_row(x, y, items, size=12.5, h=30, gap=12):
    for text, acc in items:
        w = f.pill(x, y, text, acc, size=size, h=h)
        x += w + gap
    return x


# ---- 1 hybrid attention (purple) ----
f.card(40, 140, 548, 212, "purple", num=1, title="逐层混合注意力", en="HYBRID ATTENTION",
       lines=["按层对量化/稀疏化敏感度选策略",
              "敏感层→高精度近似 · 不敏感层→稀疏化",
              "attention 延迟 ↓，画质不掉"], tsize=17, bsize=13)
pill_row(56, 272, [("SageAttention", "purple"), ("SpargeAttention", "purple"), ("SLA 稀疏线性", "purple")])

# ---- 2 W4A8 (green) ----
f.card(612, 140, 548, 212, "green", num=2, title="W4A8 量化 · MoE 线性层", en="W4A8",
       lines=["4-bit 权重 / 8-bit 激活，省显存省读带宽",
              "expert 权重占大头显存 → 量化后 70–150GB",
              "README 模型路径：*/quantized/*"], tsize=17, bsize=13)
pill_row(628, 272, [("SmoothQuant 校准 α", "green"), ("渐进分组量化 + packing", "green")])

# ---- 3 CUDA Graph (amber) ----
f.card(40, 368, 548, 212, "amber", num=3, title="整网 CUDA Graph", en="EDITING ONLY",
       lines=["去噪步少→固定开销占比高，需整图捕获",
              "不同空间尺寸/参考图数/caption 长度共享一张图",
              "KV 窗口满 → 单次 replay 出整个 chunk",
              "attention kernel 只算记录的序列长度"], tsize=17, bsize=13)
# mini flow: 预分配输入缓冲 → 一次捕获整图 → 回放算整 chunk
fx = 56
for i, t in enumerate(["预分配输入缓冲", "一次捕获整图", "回放算整 chunk"]):
    w = tw(t, 12) + 22
    f.raw(f'<rect x="{fx}" y="{512}" width="{w:.0f}" height="30" rx="8" fill="#FBEFD2" stroke="#D99A34" stroke-width="1.5"/>')
    f.txt(fx + w / 2, 531, t, 12, "#8A6220")
    if i < 2:
        f.arrow(fx + w + 2, 527, fx + w + 16, 527, PAL["amber"][0], sw=2)
    fx += w + 18

# ---- 4 parallelism (blue) ----
f.card(612, 368, 548, 212, "blue", num=4, title="多 GPU 并行 EP/TP/SP", en="MULTI-GPU",
       lines=["专家/张量/序列并行，通信与计算重叠",
              "8 卡跑 132.8B Avatar Pro（Studio 实时）",
              "4 卡跑离线 CLI 生成 MP4",
              "「消费级 GPU」= 工作站多卡，非单卡"], tsize=17, bsize=13)
pill_row(628, 512, [("GPU 0–7", "blue"), ("H.264 流编码", "blue")])

# ---- summary band ----
f.raw('<rect x="40" y="592" width="1120" height="42" rx="10" fill="#FFFDF8" stroke="#2B2B33" stroke-width="2"/>')
f.txt(600, 618, "四组件协同：1080p 实时 · 130B+ MoE · 软件-硬件 co-design · 延承 TurboDiffusion / TurboServe 技术",
      13.5, INK, bold=True)
f.spark(1150, 128, 0.8)
f.spark(56, 620, 0.7, "#7C6BCB")

f.save("assets/blog/figures/vidu-s3-infer.svg")