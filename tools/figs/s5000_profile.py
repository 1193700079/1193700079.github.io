"""Rebuild the profiler, dataflow and error-budget figures from the published data."""
import json
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from figkit import Fig, INK, MUTED, PAL, ROOT

data = json.loads((Path(ROOT) / "assets/blog/s5000/measurements.json").read_text())


def line(f, x, y, u, v, color=INK, dashed=False, width=2):
    dash = 'stroke-dasharray="6 7"' if dashed else ''
    f.raw(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{color}" stroke-width="{width}" {dash}/>')


def queue():
    f = Fig(title="提交时间变长，队尾等待趋于稳定", accent="green")
    f.pill(998, 46, "A08  /  V14  /  分段同步", "green", 19, 40, center=True)
    obs = data["v14_queue_a08_us"]
    sizes = sorted({s["steps"] for s in obs})
    def series(key):
        return [(n, median(s[key] for s in obs if s["steps"] == n)/1000) for n in sizes]
    # Split the y scales to keep the plateau legible. Both axes start at zero.
    for left, key, title, accent, cap, step in [
        (48, "submit_us", "主机提交耗时", "blue", 90, 15),
        (634, "wait_us", "提交后等待设备完成", "green", 15, 3),
    ]:
        ink, pale, dark = PAL[accent]
        x = lambda k: left+60+437*k/500
        y = lambda v: 514-274*v/cap
        f.panel(left, 148, 520, 449, accent)
        f.txt(left+25, 193, title, 27, INK, bold=True, anchor="start")
        f.txt(left+493, 193, "ms / 段", 19, MUTED, anchor="end")
        for a in range(0, cap+1, step):
            line(f, x(0), y(a), x(500), y(a), "#CCC6B9", True, 1.4)
            f.txt(x(0)-13, y(a)+6, str(a), 18, MUTED, anchor="end")
        for n in range(0, 501, 100):
            f.txt(x(n), 542, str(n), 18, MUTED)
        line(f, x(0), y(cap), x(0), 514)
        line(f, x(0), 514, x(500), 514)
        pts = series(key)
        poly = " ".join(f"{x(k):.1f},{y(v):.1f}" for k,v in pts)
        f.raw(f'<polyline points="{poly}" stroke="{ink}" stroke-width="3" fill="none"/>')
        for k, v in pts:
            f.raw(f'<circle cx="{x(k)}" cy="{y(v)}" r="4.1" fill="{pale}" stroke="{ink}" stroke-width="2.2"/>')
        for k in [96, 500]:
            v = dict(pts)[k]
            f.txt(x(k)+(-9 if k==500 else 7 if key=="wait_us" else -3), y(v)+(37 if key=="wait_us" else -26 if k==96 else -15),
                  f"{v:.2f}", 22, dark, bold=True, anchor="start" if k==96 and key=="wait_us" else "end")
        f.txt(left+270, 576, "每段的真实更新步数", 20, INK)
    f.txt(600, 644, "同一条 6,000 步序列分成 44 段，按段长取中位数。左右纵轴刻度不同。", 21, MUTED)
    f.save("assets/blog/figures/s5000-queue.svg")


def schedule():
    f = Fig(title="一次完整的能量与力训练更新", accent="blue")
    f.pill(975, 44, "V16   /   A01 · G06   /   同一流", "blue", 20, 42, center=True)
    # Row-major, one box per actual launch in the measured, non-empty path.
    stages = [
        ("prep", "有序元素对、径向网络"), ("local_forward", "邻域聚合、拟合及一阶反传"),
        ("readout_back", "反传至原子矩"), ("edge_force", "按有向边写力贡献"),
        ("forces", "按入边、出边汇总原子力"), ("residual", "计算能量与力损失的伴随"),
        ("tangent_row", "方向归约、混合反传"), ("readout_back", "描述符二阶反传"),
        ("bond_tile", "合并反向边的径向梯度"), ("finish_radial", "径向归约、元素对反传"),
        ("finish_grad", "拟合梯度、描述符归约"), ("update", "全局范数裁剪与 Adam"),
    ]
    for j, (title, desc) in enumerate(stages):
        r, c = divmod(j, 4)
        x, y = 46+c*282, 145+r*144
        key = ("blue", "purple", "green")[r]
        if j in (5,11):
            key = "amber"
        ink, pale, dark = PAL[key]
        f.raw(f'<rect x="{x+3}" y="{y+4}" width="258" height="111" rx="15" fill="{ink}" opacity=".13"/>')
        f.raw(f'<rect x="{x}" y="{y}" width="258" height="111" rx="15" fill="{pale}" stroke="{ink}" stroke-width="2"/>')
        f.txt(x+18, y+36, f"{j+1:02d}", 19, dark, bold=True, anchor="start")
        f.txt(x+52, y+37, title, 21.5, INK, bold=True, anchor="start")
        line(f, x+18, y+54, x+240, y+54, ink, True, 1.2)
        f.txt(x+129, y+86, desc, 17.5, INK)
        if c < 3:
            f.arrow(x+260, y+54, x+277, y+54, INK, sw=1.9)
    f.txt(600, 590, "按序号逐行读取。每个框是一次发射，框内可以有多组线程块并行。", 22, INK)
    f.txt(600, 633, "第 06 步需要所有原子力。第 12 步需要全部参数梯度。", 24, PAL["amber"][2], bold=True)
    f.save("assets/blog/figures/s5000-schedule.svg")


def bins():
    f = Fig(title="9 个构象贡献了多少力误差？", accent="purple")
    f.pill(985, 45, "A08  /  63 个验证构象", "purple", 21, 42, center=True)
    a, b = [data["a08"][name]["by_atoms"] for name in ("prime4_lane", "scalar_prep_lane")]
    def part(src, n):
        return n*src[str(n)]["frames"]*src[str(n)]["F"]**2
    edges = sorted(map(int, a))
    n0 = [a[str(n)]["frames"] for n in edges]
    masses = [[n0[k] for k in range(len(edges))], [n*a[str(n)]["frames"] for n in edges],
              [part(a,n) for n in edges], [part(b,n)-part(a,n) for n in edges]]
    for x, name, role in [(325,"每帧 1 至 4 个原子","blue"), (731,"每帧至少 5 个原子","purple")]:
        f.raw(f'<rect x="{x}" y="150" width="26" height="23" rx="5" fill="{PAL[role][0]}"/>')
        f.txt(x+38, 170, name, 22, INK, anchor="start")
    for i, (label, values) in enumerate(zip(("构象数", "力分量数", "入选版的力 SSE", "两版力 SSE 净增量"), masses)):
        y = 218+95*i
        frac = sum(x for k,x in zip(edges, values) if k>=5)/sum(values)
        f.txt(274, y+34, label, 23, INK, bold=True, anchor="end")
        x = 304
        for v, color in [(1-frac,"blue"),(frac,"purple")]:
            w = 838*v
            ink,pale,dark=PAL[color]
            f.raw(f'<rect x="{x}" y="{y}" width="{w}" height="52" rx="7" fill="{pale}" stroke="{ink}" stroke-width="2"/>')
            if w>=85:
                f.txt(x+w/2, y+34, f"{100*v:.2f}%", 22, dark, bold=True)
            x+=w
    f.txt(600, 610, "SSE 为所有笛卡尔力分量的残差平方和。最后一行按更快版减去入选版计算。", 21, INK)
    f.txt(600, 649, "按公开验证集分组，不能外推隐藏集分布。", 19, MUTED)
    f.save("assets/blog/figures/s5000-errors.svg")


if __name__ == "__main__":
    queue()
    schedule()
    bins()
