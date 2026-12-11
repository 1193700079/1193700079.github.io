"""realtime-streaming-survey fig_routes: 8×RTX PRO 6000 三条部署路线与风险."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from figkit import Fig, PAL, INK, MUTED, BODY

f = Fig(title="8×RTX PRO 6000 的三条路线", sub="THREE DEPLOYMENT ROUTES · PCIE WORKSTATION, NO NVLINK", accent="green",
        footer="路线 C 最有希望跑满实时预算：TP 通信量小、频次高（Vidu S3 配方）")

f.card(40, 160, 350, 150, "purple", num="A", title="路线 A：1+7 Ulysses", en="复刻 WAN V0.2", tsize=17,
       lines=["1卡 thinker + 7卡 CP performer", "单路最高规格", "风险：长 latent all-to-all"], bsize=13)
f.card(425, 160, 350, 150, "blue", num="B", title="路线 B：4+4 双路", en="复刻 WAN V0.2 ×2", tsize=17,
       lines=["两路独立会话（各 1+4 或 4+4）", "吞吐 ×2", "风险：PCIe 带宽竞争"], bsize=13)
f.card(810, 160, 350, 150, "green", num="C", title="路线 C：TP=8（推荐）", en="复刻 VIDU S3", tsize=17,
       lines=["8卡张量并行 + W4A8", "单路 1080p MoE", "PCIe 最友好，需实测 MoE 路由"], bsize=13)

# ---- common prerequisite band ----
f.card(40, 360, 1120, 110, "amber", title="共同前提：sm120a 工具链 + CUDA Graph + 通信/计算重叠", tsize=17.5,
       lines=["任何 kernel 回退都会线性抬延迟 —— 实时预算逐段破窗",
              "真正的约束不是显存，而是墙钟与跨卡通信"], bsize=13.5)

f.txt(600, 528, "路线 A/B 复刻 thinker--performer + Ulysses 拓扑 · 路线 C 复刻张量并行 + token 分片 + W4A8 拓扑", 13, MUTED)
f.raw('<rect x="40" y="552" width="1120" height="50" rx="10" fill="#DCF2E7" stroke="#3E9E84" stroke-width="1.6" stroke-dasharray="10 7"/>')
f.txt(600, 582, "单卡 96GB GDDR7 · 8 卡 768GB · PCIe 互联、无 NVLink —— 显存富余，墙钟才是约束", 13, "#2A6B58")
f.spark(1150, 130, 0.8)
f.spark(56, 528, 0.7, "#3E9E84")

f.save("assets/blog/realtime-streaming-survey/fig_routes.svg")