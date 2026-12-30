"""Trains PlanReader's small network on invented plans and on real layouts from ResPlan and Swiss Dwellings, if resplan.pkl and swiss.pkl are here.
A laptop CPU is enough.

python train.py MINUTES [resume]   ->  model.pt, model.npz (plain convolution weights for the app)
"""
import multiprocessing as mp, os, pickle, sys, time
import numpy as np
from plangen import render

CH, BATCH = [16, 24, 40, 64, 80], 8


def normalise(im):
    lo, hi = np.percentile(im, 1), np.percentile(im, 99)
    return np.clip(1 - (im.astype(np.float32) - lo) / max(hi - lo, 20), 0, 1).astype(np.float32)


REAL = {}
def real(split):
    """Both open collections, kept apart so each gets a fair share."""
    if not REAL:
        for f in ("resplan.pkl", "swiss.pkl", "indian.pkl"):
            if os.path.exists(f):
                d = {}
                for p in pickle.load(open(f, "rb")): d.setdefault(p["split"], []).append(p)
                REAL[f] = d
    return [d[split] for f, d in REAL.items() if d.get(split) for _ in range(2 if f == "indian.pkl" and split == "train" else 1)]      # Indian homes count twice


def batch(rng, n=BATCH, split="train", share=.72):
    R = real(split); pick = lambda: (lambda C: C[rng.integers(len(C))])(R[rng.integers(len(R))]); b = [render(rng, plan=pick() if R and rng.random() < share else None) for _ in range(n)]
    return np.stack([normalise(i) for i, _ in b])[:, None], np.stack([l for _, l in b]).astype(np.int64)


def worker(seed, q):
    rng = np.random.default_rng(seed)
    while True: q.put(batch(rng))


def network():
    import torch, torch.nn as nn, torch.nn.functional as F
    c = lambda a, b, k=3, s=1: nn.Sequential(nn.Conv2d(a, b, k, s, k // 2, bias=False), nn.BatchNorm2d(b, momentum=.05), nn.ReLU(inplace=True))
    class Net(nn.Module):
        def __init__(s):
            super().__init__(); s.L = nn.ModuleDict({"in": c(4, CH[0], 5), "e0": c(CH[0], CH[0])})
            for i in range(1, 5): s.L[f"d{i}"] = c(CH[i - 1], CH[i], 3, 2); s.L[f"e{i}"] = c(CH[i], CH[i])
            s.L["m"] = c(CH[4], CH[4])
            for i in range(3, -1, -1): s.L[f"u{i}"] = c(CH[i + 1] + CH[i], CH[i])
            s.L["f"] = c(CH[0], CH[0]); s.out = nn.Conv2d(CH[0], 16, 1); nn.init.normal_(s.out.weight, 0, .02)
        def forward(s, x):
            L = s.L; h = L["e0"](L["in"](F.pixel_unshuffle(x, 2))); sk = [h]
            for i in range(1, 5): h = L[f"e{i}"](L[f"d{i}"](h)); sk.append(h)
            h = L["m"](h) + h
            for i in range(3, -1, -1): h = L[f"u{i}"](torch.cat([F.interpolate(h, scale_factor=2), sk[i]], 1))
            return F.pixel_shuffle(s.out(L["f"](h)), 2)
    return Net()


def export(net, path):
    """Folds normalisation into the weights so the app only needs plain convolutions."""
    o = {}
    for n, m in net.L.items():
        w, b = m[0].weight.detach(), m[1]; k = b.weight.detach() / (b.running_var + b.eps).sqrt()
        o[n + "_w"] = (w * k[:, None, None, None]).numpy(); o[n + "_b"] = (b.bias.detach() - b.running_mean * k).numpy()
    o["out_w"], o["out_b"] = net.out.weight.detach().numpy(), net.out.bias.detach().numpy(); np.savez(path, **o)


if __name__ == "__main__":
    q = mp.Queue(8); mp.Process(target=worker, args=(int(time.time()) % 99991, q), daemon=True).start()
    import torch, torch.nn.functional as F
    torch.manual_seed(0); torch.set_num_threads(2); mins = float(sys.argv[1]); net = network().to(memory_format=torch.channels_last)
    if len(sys.argv) > 2 and os.path.exists("model.pt"): net.load_state_dict(torch.load("model.pt"))
    r = np.random.default_rng(999_999); val = [batch(r, share=0) for _ in range(5)] + [batch(r, split="val", share=1) for _ in range(5)]
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4); W = torch.tensor([1., 2., 4., 4.]); t0 = time.time(); i, L = 0, []; peak = 2e-3 if len(sys.argv) > 2 else 5e-3
    def score():
        return "invented", part(val[:5]), "real layouts", part(val[5:])
    def part(some):
        net.eval(); I, U = np.zeros(4), np.zeros(4)
        with torch.no_grad(), torch.autocast("cpu", torch.bfloat16):
            for x, y in some:
                z = net(torch.from_numpy(x).to(memory_format=torch.channels_last)).argmax(1).numpy()
                for c in range(4): I[c] += ((z == c) & (y == c)).sum(); U[c] += ((z == c) | (y == c)).sum()
        net.train(); return (I / U).round(3)
    if len(sys.argv) > 2: print("before", score(), flush=True)
    while (f := (time.time() - t0) / 60 / mins) < 1:
        for g in opt.param_groups: g["lr"] = peak * min(1, (i + 1) / 80) * (.5 + .5 * np.cos(np.pi * f)) + 1e-5
        x, y = q.get(); y = torch.from_numpy(y)
        with torch.autocast("cpu", torch.bfloat16): z = net(torch.from_numpy(x).to(memory_format=torch.channels_last))
        z = z.float(); ce = F.cross_entropy(z, y, W); p = z.softmax(1); o = F.one_hot(y, 4).permute(0, 3, 1, 2); inter = (p * o).sum((0, 2, 3))
        loss = ce + .5 * (1 - (2 * inter + 1) / (p.sum((0, 2, 3)) + o.sum((0, 2, 3)) + 1))[1:].mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 2.); opt.step(); L.append(loss.item()); i += 1
        if i % 250 == 0: print(i, f"{(time.time()-t0)/60:.1f}m loss {np.mean(L[-250:]):.4f} overlap bg/wall/door/window", score(), flush=True); torch.save(net.state_dict(), "model.pt")
    torch.save(net.state_dict(), "model.pt"); net.eval(); export(net, "model.npz"); print("final", i, score(), "numbers in model:", sum(p.numel() for p in net.parameters()), flush=True)
