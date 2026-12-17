"""Recompute the figures and tables in the S5000 post (Python 3.10+, standard library).
Run with measurements.json next to this file. No models or network access required.
The input is a frozen extract of development measurements, not a hardware benchmark.
"""
from collections import defaultdict
from hashlib import sha256
from math import isclose, isfinite, sqrt
from pathlib import Path
from statistics import geometric_mean as gm, mean, median
import json

DIGEST = "4da074d45f1cc5d2dca3744cbfc7c3178ce20caccd84e78b3ca599c19e6d5b36"
TASKS = ("A01", "A08", "G06")
MD_STEPS = (20000, 20000, 20000, 30000, 30000, 10000, 30000, 30000, 30000)
CASES = [f"{t}-{s}" for t in TASKS for s in "SML"]


def check(ok, name):
    if not ok:
        raise ValueError(name)


def windows(samples):
    check(len(samples) == 3 and all(0 < x and isfinite(x) for x in samples), "timing windows")
    return gm(samples)


def step_us(seconds):
    return 1e6 * windows(seconds) / 2000


def training(d):
    print("Steady state: us/update, then geometric means over the three tasks")
    check(d["full_window_steps"] == 2000 and d["full_window_ends"] == [8000, 10000, 12000], "windows")
    base = [step_us(d["train_s"]["R3"][t]) for t in TASKS]
    for name, run in d["train_s"].items():
        times = [step_us(run[t]) for t in TASKS]
        ratios = [a/b for a, b in zip(base, times)]
        print(name, *(f"{x:.4f}" for x in times), f"GM {gm(times):.4f} us, {gm(ratios):.4f}x")
        if name == "V16":
            print("V16 by task", dict(zip(TASKS, ratios)))
    print("Entry seconds, including setup and export", d["v16_entry_s"])
    print("Paired comparisons, V15 time / V16 time")
    for run in d["paired_v15_v16_us"]:
        records = run["records"]
        order = "".join("A" if r["build"] == "V15" else "B" for r in records)
        check(order in ("ABBA", "BAAB"), order)
        vals = [windows(r["us"]) for r in records]
        ratios = []
        for i in (0, 2):
            x, y = vals[i:i+2]
            ratios.append(x/y if order[i] == "A" else y/x)
        print(run["task"], run["card"], order, [round(v, 3) for v in vals],
              [f"{v-1:+.3%}" for v in ratios], f"GM {gm(ratios)-1:+.3%}")
    for name, variants in d["screen_v16_500step_us"].items():
        check(all(len(row) == 12 for row in variants.values()), name)
        print("screen", name, {k: round(windows([mean(v[i:i+4]) for i in (0,4,8)]), 3)
                                for k, v in variants.items()})


def profile(d):
    print("V14 A08 queue, steps, samples, median submit/wait/elapsed (ms per segment)")
    groups = defaultdict(list)
    for row in d["v14_queue_a08_us"]:
        check(isclose(row["submit_us"]+row["wait_us"], row["elapsed_us"]), "elapsed")
        groups[row["steps"]].append(row)
    for n, rows in sorted(groups.items()):
        print(n, len(rows), *(round(median(x[k] for x in rows)/1e3, 3)
                              for k in ("submit_us","wait_us","elapsed_us")))
    print("V15 trace medians, independent; zero-gap counterfactual")
    for t, r in d["v15_profile_us"].items():
        check(r["steps"] == 200, "profile sample count")
        print(t, *(round(r[k], 4) for k in ("interval","active","gap")),
              f'{r["interval"]/r["active"]:.5f}x', "bond_tile", r["stages"].get("bond_tile"))


def a08(d):
    # The common factor of 3 cancels in the RMSE and error-share ratios.
    names = ("prime4_lane", "scalar_prep_lane")
    base, other = (d["a08"][k] for k in names)
    print("A08: checkpoint results, by number of atoms")
    sums = []
    for name in names:
        r = d["a08"][name]
        groups = r["by_atoms"]
        count = {int(k): a["frames"] for k, a in groups.items()}
        check(sum(count.values()) == 63 and sum(n*k for n, k in count.items()) == 238, "validation")
        ss = {n: n*m*groups[str(n)]["F"]**2 for n, m in count.items()}
        e = sqrt(sum(m*groups[str(n)]["E"]**2 for n, m in count.items())/63)
        f = sqrt(sum(ss.values())/238)
        check(abs(e-r["E"]) <= 5.1e-5 and abs(f-r["F"]) <= 5.1e-5, "RMSE aggregation")
        print(name, f'{step_us(r["windows_s"]):.4f} us', f"E {e:.4f} F {f:.4f}",
              {n: f"{v/sum(ss.values()):.2%}" for n,v in ss.items()})
        sums.append(ss)
    check({n:a["frames"] for n,a in base["by_atoms"].items()} ==
          {n:a["frames"] for n,a in other["by_atoms"].items()}, "bin counts")
    a, b = sums
    tail = [n for n in a if n >= 5]
    print("N>=5 share of baseline force SSE", f"{sum(a[n] for n in tail)/sum(a.values()):.4%}")
    delta = sum(b.values())-sum(a.values())
    print("N>=5 share of net increase", f"{sum(b[n]-a[n] for n in tail)/delta:.4%}")
    print("Throughput delta", f'{step_us(base["windows_s"])/step_us(other["windows_s"])-1:+.3%}',
          "force RMSE delta", f'{other["F"]/base["F"]-1:+.3%}')


def md(d):
    results = d["s8_md_s"]
    check(set(results) == set(d["s8_profile_mean_us"]) == set(CASES), "MD cases")
    for key, n in zip(CASES, MD_STEPS):
        r = results[key]
        check(r["steps"] == n and r["frames"] == 6 and len(r["replay_max"]) == 4, key)
        check(all(0 <= x <= lim for x, lim in zip(r["replay_max"], (2e-5,4e-5,5e-4,4e-4))), key)
        p = d["s8_profile_mean_us"][key]
        check(isclose(sum(x for k, x in p.items() if k != "elapsed"), p["elapsed"]), key)
        fraction = p["fitting"]/p["elapsed"]
        print(key, f'full {r["R3"]/r["S8"]:.3f}x', f"fit fraction {fraction:.2%}",
              f"projected if fit 2x: {1/(1-fraction/2):.4f}x, limit {1/(1-fraction):.4f}x")
    print("MD full controller GM", f'{gm(r["R3"]/r["S8"] for r in results.values()):.5f}x',
          "steps",sum(MD_STEPS),"replay frames",sum(r["frames"] for r in results.values()))
    print("Replay maxima", [max(r["replay_max"][k] for r in results.values()) for k in range(4)])


if __name__ == "__main__":
    raw = Path(__file__).with_name("measurements.json").read_bytes()
    check(sha256(raw).hexdigest() == DIGEST, "Expected the published measurements.json")
    data = json.loads(raw)
    training(data)
    profile(data)
    for key, values in data["v16_vs_cpu_max"].items():
        print(key, "against PyTorch", values)
    g = data["a08_two_atom_A1"]
    check(isclose(g["abs_l2"]/(g["ref_l2"]+g["group_eps"]), g["group_rel_l2"], rel_tol=1e-6), "A1")
    print("A08 worst group A1", g)
    a08(data)
    md(data)
