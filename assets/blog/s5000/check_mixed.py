"""CPU/FP64 check of paired radial edges and a residual 70-96-96-96-1 fit.

Run: python check_mixed.py    (PyTorch only, no downloads or accelerator)
This synthetic model deliberately omits the production descriptor, cutoff,
normalization, trainable pair MLP and optimizer. It tests the chain rule,
not the DPA implementation or its performance.
"""
import math
import torch
from torch.nn.functional import silu

PE, PF = 0.37, 1.6


def sample(n):
    # Ring, a periodic self-image pair, and one unpaired edge for n > 1.
    R = torch.randn(n, 3) * 0.18
    R[:, 0] += torch.arange(n) * 0.7
    bonds = [(0, 0, (0., 1.8, 0.), True)]
    if n > 1:
        bonds += [(i, i+1, (0., 0., 0.), True) for i in range(n-1)]
        bonds += [(n-1, 0, (0.7*n, 0., 0.), True), (0, 1, (0., 2., 0.), False)]
    directed, owner = [], []
    for k, (i, j, shift, paired) in enumerate(bonds):
        directed.append((i, j, shift))
        owner.append(k)
        if paired:
            directed.append((j, i, tuple(-v for v in shift)))
            owner.append(k)
    def pack(edges):
        i, j, shifts = zip(*[e[:3] for e in edges])
        return torch.tensor(i), torch.tensor(j), torch.tensor(shifts)
    src, dst, _ = pack(directed)
    pair_id = (src % 2)*2 + dst % 2
    graph = pack(bonds), pack(directed), torch.tensor(owner), pair_id
    weights = [torch.linspace(0.3, 2.2, 70), torch.randn(4, 70)*0.09, torch.randn(4, 70)*0.02]
    for k in (70, 96, 96):
        weights += [torch.randn(k, 96)/math.sqrt(k), torch.randn(96)*0.02]
    weights += [torch.randn(96)*0.1, torch.randn(())*0.01]
    target = torch.randn(())*0.2, torch.randn_like(R)*0.3
    return R, graph, weights, target


def scatter(x, ids, count):
    return x.new_zeros((count, x.size(1))).index_add_(0, ids, x)


def reference(R, graph, ps, target, gradients=True):
    """Independent directed-edge evaluation. Autograd differentiates through forces."""
    n = len(R)
    _, (src, dst, shifts), _, t = graph
    p = [x.detach().requires_grad_(gradients) for x in ps]
    xyz = R.detach().requires_grad_()
    r = torch.linalg.vector_norm(xyz[dst] + shifts - xyz[src], dim=1, keepdim=True)
    msg = p[1][t] * torch.sin(r * p[0])/r + p[2][t]
    x = scatter(msg, src, n)
    for i in (3, 5, 7):
        y = silu(x @ p[i] + p[i+1])
        x = y if i == 3 else x + y
    energy = (x @ p[-2] + p[-1]).sum()
    force = -torch.autograd.grad(energy, xyz, create_graph=gradients)[0]
    loss = PE*(energy-target[0]).square()/n + PF*(force-target[1]).square().mean()
    if gradients:
        return energy.detach(), force.detach(), torch.autograd.grad(loss, p)
    return float(loss.detach())


@torch.no_grad()
def manual(R, graph, ps, target, omit=None):
    """One radial forward per bond. Two sweep pairs, no autograd and no Hessian."""
    n = len(R)
    (i, j, shift), (src, _, _), owner, t = graph
    omega, scale, bias = ps[:3]
    vec = R[j] + shift - R[i]
    r = torch.linalg.vector_norm(vec, dim=1, keepdim=True)
    unit = vec/r
    phi = torch.sin(r*omega)/r
    dr_phi = (omega*torch.cos(r*omega) - phi)/r
    x = scatter(scale[t]*phi[owner] + bias[t], src, n)
    tape = {}
    for k in (3, 5, 7):
        z = x @ ps[k] + ps[k+1]
        s = torch.sigmoid(z)
        d = s*(1-s)
        tape[k] = [x, s+z*d, d*(2+z*(1-2*s))]
        x = z*s if k == 3 else x + z*s
    energy = (x @ ps[-2] + ps[-1]).sum()
    q = ps[-2].expand(n, -1)
    for k in (7, 5, 3):
        _, first, second = tape[k]
        g = q*first
        tape[k].extend([g, q*second])
        q = g @ ps[k].T + (q if k != 3 else 0.)
    # dE/dphi is accumulated across the two ordered edges before radial VJP.
    gphi = scatter(scale[t]*q[src], owner, len(i))
    radial = (dr_phi*gphi).sum(1, keepdim=True)
    force = scatter(unit*radial, i, n) - scatter(unit*radial, j, n)
    lam = 2*PE*(energy-target[0])/n
    v = -2*PF*(force-target[1])/(3*n)
    if omit == "sign":
        v = -v
    dr = ((v[j]-v[i])*unit).sum(1, keepdim=True)
    dphi = dr_phi*dr
    tangent = scatter(scale[t]*dphi[owner], src, n)
    for k in (3, 5, 7):
        dz = tangent @ ps[k]
        tape[k].extend([tangent, dz])
        tangent = dz*tape[k][1] + (tangent if k != 3 else 0.)
    dp = [None]*len(ps)
    dp[-2] = (lam*x+tangent).sum(0)
    dp[-1] = n*lam
    a = lam*ps[-2].expand(n, -1)
    for k in (7, 5, 3):
        inp, first, _, g, curvature, dx, dz = tape[k]
        b = a*first + (0. if omit == "curvature" else curvature*dz)
        dp[k] = inp.T @ b + (0. if omit == "outer" else dx.T @ g)
        dp[k+1] = b.sum(0)
        a = b @ ps[k].T + (a if k != 3 else 0.)
    aphi = scatter(scale[t]*a[src], owner, len(i))
    dp[0] = (aphi*torch.cos(r*omega) - gphi*dr*omega*torch.sin(r*omega)).sum(0)
    dp[1] = scatter(a[src]*phi[owner]+q[src]*dphi[owner], t, 4)
    dp[2] = scatter(a[src], t, 4)
    return energy, force, dp


def flat(items):
    return torch.cat([v.flatten() for v in items])


def run():
    torch.set_default_dtype(torch.float64)
    torch.set_num_threads(1)
    torch.manual_seed(17)
    print("PyTorch", torch.__version__, "CPU float64")
    for n in (1, 5, 12, 108):
        args = sample(n)
        eref, fref, gref = reference(*args)
        e, f, g = manual(*args)
        torch.testing.assert_close(e, eref, rtol=1e-11, atol=1e-12)
        torch.testing.assert_close(f, fref, rtol=1e-11, atol=1e-12)
        for test, ref in zip(g, gref, strict=True):
            torch.testing.assert_close(test, ref, rtol=1e-10, atol=1e-11)
        def error(grad):
            return float((flat(grad)-flat(gref)).norm()/flat(gref).norm().clamp_min(1e-14))
        v = [torch.randn_like(x) for x in args[2]]
        norm = flat(v).norm()
        v = [x/norm for x in v]
        step = 1e-5
        def evaluate(delta):
            pp = [p+delta*d for p, d in zip(args[2], v)]
            return reference(args[0], args[1], pp, args[3], gradients=False)
        fd = (evaluate(step)-evaluate(-step))/(2*step)
        diff = abs(fd - float(flat(g) @ flat(v)))
        if not diff < 1e-8:
            raise ValueError(("finite difference mismatch", n, diff))
        print(f"N={n:3d} max|dF|={float((f-fref).abs().max()):.3e} "
              f"gradient_rel_L2={error(g):.3e} FD_abs={diff:.3e}")
        if n == 5:
            for case in ("sign", "curvature", "outer"):
                err = error(manual(*args, omit=case)[2])
                if not err > 1e-6:
                    raise ValueError(("negative control not detected", case))
                print(f"  negative control {case}: {err:.6e}")


if __name__ == "__main__":
    run()
