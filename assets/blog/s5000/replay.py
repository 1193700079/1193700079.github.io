"""Re-score the archived S5000 experiments. Standard Python 3.10+.
No remote access or packages. Reads screen.json next to this file.
Outputs count task-candidate pairs, excluding the 13 controls.
"""
import hashlib
import json
import math
from pathlib import Path
from statistics import geometric_mean, mean

DIGEST = "5deb5a41d2fd1925af2d552fa1b49e8a9e5ed7fa941c280aa86b57555fcb1776"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def timing(row):
    w = row["windows"]
    require(len(w) == 12 and all(0 < x and math.isfinite(x) for x in w), "windows")
    return geometric_mean(mean(w[i:i+4]) for i in (0, 4, 8))


def replay(data):
    rows = []
    winners = {}
    gates = ("time", "E", "EF", "EFG", "EFG6", "EFG6+12")
    for group, variants in data["groups"].items():
        base = variants["base"]
        table = []
        for name, r in variants.items():
            require(len(r["diffs"]) == 3 and all(0 <= x and math.isfinite(x) for x in r["diffs"]), name)
            require(0 < r["min_change"] and math.isfinite(r["min_change"]), name)
            for field in ("warm", "sha"):
                require(len(bytes.fromhex(r[field])) == 32, field)
            checks = [d == 0 for d in r["diffs"]] + [r["warm"] == base["warm"], r["sha"] == base["sha"]]
            row = (timing(r), name, checks)
            table.append(row)
            if name != "base":
                rows.append(row)
        # Keep base as an option. Hash comparisons always use the same task and suite.
        winners[group] = {gate: min((time, name) for time, name, c in table if all(c[:k]))
                          for k, gate in enumerate(gates)}
    require(len(winners) == 13 and len(rows) == 63, "unexpected coverage")
    print("gate   survivors   different_at_12000    winners_different_from_full_filter")
    for i, gate in enumerate(gates):
        ok = [r for r in rows if all(r[2][:i])]
        changed = sum(w[gate] != w[gates[-1]] for w in winners.values())
        print(f"{gate:<10}{len(ok):5} {sum(not c[-1] for _, _, c in ok):16} {changed:24}")
    print("suite     timing winner       state-matched winner     latency overhead")
    for key, w in winners.items():
        (t, a), (s, b) = w["time"], w[gates[-1]]
        if a != b:
            print(f"{key:12} {a:18} {b:18} {s/t-1:+.3%}")
    print("A08 align: ratios vs base and signed window comparisons")
    align = data["groups"]["A08-align"]
    a = align["base"]
    for name, x in align.items():
        if name == "base":
            continue
        wins = sum(t < b for t, b in zip(x["windows"], a["windows"]))
        print(f"{name:24} {timing(x):7.3f} us  {timing(a)/timing(x)-1:+.3%}  {wins}/12")
    pair, ref = align["prime4_lane"], align["prime4"]
    wins = sum(x < y for x, y in zip(pair["windows"], ref["windows"], strict=True))
    print("prime4_lane vs prime4:", f"{timing(ref)/timing(pair)-1:+.3%} on throughput, {wins}/12 blocks")
    print("Gram update controls: eligible sizes, gradient discrepancies, update discrepancies")
    for tag, tests in data["gram_update_checks"].items():
        on = [r for r in tests if r["enabled"]]
        fail = [r for r in tests if r["abs_max"]["grad"] > 0]
        changed = [r["n"] for r in tests if r["abs_max"]["p"] > 0]
        print(tag, len(on), len(fail), changed, max(r["abs_max"]["p"] for r in tests))
    return winners


if __name__ == "__main__":
    buf = Path(__file__).with_name("screen.json").read_bytes()
    require(hashlib.sha256(buf).hexdigest() == DIGEST, "screen.json checksum mismatch")
    replay(json.loads(buf))
