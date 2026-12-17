"""Isolate the FP32 clip scalar in an augmented H96 weight gradient.

Use python check_clip.py (PyTorch CPU). This synthetic intervention holds the
materialized gradient and Adam state fixed. It does not simulate MUSA rounding.
"""
from collections import Counter
import torch


def count_changed(a, b):
    return not torch.equal(a.view(torch.int32), b.view(torch.int32))


def update(p, m, v, g, clip):
    h = g * clip
    m1 = .9*m + .1*h
    v1 = .999*v + .001*h.square()
    step = 501
    p1 = p - 0.0004*(m1/(1-.9**step))/((v1/(1-.999**step)).sqrt()+1e-8)
    return p1, m1, v1


def run():
    torch.set_num_threads(1)
    torch.set_default_dtype(torch.float32)
    torch.manual_seed(20261217)
    counts = {"active": Counter(), "inactive": Counter()}
    errors = []
    for n in (1, 2, 3, 4, 5, 6, 7, 8, 12):
        for _ in range(64):
            u = torch.randn(2*n, 97)
            u[:n, -1] = 1
            u[n:, -1] = 0
            q = torch.randn(2*n, 96)
            p = torch.randn(97, 96)*.02
            m = torch.randn_like(p)*.01
            v = torch.rand_like(p)*.03 + .0001
            # Common source, two exact-in-real-arithmetic norm formulae.
            # Power-of-two rescaling keeps examples far from the clip boundary.
            for arm, scale in (("active", 1.), ("inactive", 2.**-13)):
                stats = counts[arm]
                right = q * scale
                g = u.T @ right
                norm_explicit = g.square().sum()
                norm_gram = ((u @ u.T) * (right @ right.T)).sum()
                def clip(z):
                    return (1/(z.sqrt()+1e-6)).clamp(max=1.)
                ca, cb = clip(norm_explicit), clip(norm_gram)
                if not all(torch.isfinite(y) and bool(y < 1) == (arm == "active") for y in (ca, cb)):
                    raise ValueError("unexpected clipping regime")
                ga = update(p, m, v, g, ca)
                gb = update(p, m, v, g, cb)
                if not all(torch.isfinite(y).all() for y in (*ga, *gb)):
                    raise ValueError("non-finite state")
                stats["cases"] += 1
                stats["different_norm_sq"] += count_changed(norm_explicit, norm_gram)
                stats["different_clip"] += count_changed(ca, cb)
                stats["different_p"] += count_changed(ga[0], gb[0])
                stats["different_state"] += any(count_changed(x,y) for x,y in zip(ga,gb))
                if not count_changed(ca, cb) and any(count_changed(x,y) for x,y in zip(ga,gb)):
                    raise ValueError("state changed with fixed scale")
                if arm == "active":
                    errors.append(float((ga[0]-gb[0]).abs().max()))
    print("PyTorch", torch.__version__, "CPU float32, 1 thread")
    for arm, hist in counts.items():
        print(arm, dict(hist))
    print("max |parameter difference|", max(errors))
    if counts["inactive"]["different_state"] or not counts["active"]["different_p"]:
        raise ValueError("unexpected controls on this backend")


if __name__ == "__main__":
    run()
