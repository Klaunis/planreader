"""Teaches a third copy of the plan reader to find furniture on a plan, drawn by hand or by computer. Starts from rough.pt.
node rough.mjs furnished, then ROUGH_FONTS=folder python train_furn.py MINUTES [resume]  ->  furn.pt, furn.npz"""
import json, multiprocessing as mp, os, sys, time
import numpy as np
import rough
rough.SIZE, rough.SS = 1024, 1                            # drawings at twice the size, looked at in pieces, so small fittings can be told apart
from rough import render, HERE
from symbols import KIND
from train import normalise, network, export, BATCH
K = len(KIND); ALL = json.load(open(HERE + "/furnished.json")); SETS = {t: [p for p in ALL if p["test"] == (t == "test")] for t in ("train", "test")}

def one(rng, split): D = SETS[split]; p = D[rng.integers(len(D))]; return render(rng, split, plan=p, busy=rng.random() < .3)
def batch(rng, split="train"):
    X, Y = [], []
    while len(X) < BATCH:
        im, l = one(rng, split); l = l >> 2; f = np.argwhere(l > 0)
        for _ in range(4):
            y, x = f[rng.integers(len(f))] - rng.integers(60, 452, 2) if len(f) and rng.random() < .85 else rng.integers(0, 513, 2); y, x = int(np.clip(y, 0, 512)), int(np.clip(x, 0, 512)); X.append(normalise(im[y:y + 512, x:x + 512])); Y.append(l[y:y + 512:2, x:x + 512:2])
    return np.stack(X)[:, None], np.stack(Y).astype(np.int64)
def worker(seed, q):
    rng = np.random.default_rng(seed)
    old = []                                              # every drawing is used about three times, turned and mirrored
    while True:
        x, y = batch(rng); old += list(zip(x, y)); old = old[-1600:]; q.put((x, y))
        for _ in range(2):
            b = []
            for k in rng.integers(len(old), size=BATCH):
                i, l = old[k]; r = int(rng.integers(4)); i, l = np.rot90(i, r, (1, 2)), np.rot90(l, r)
                if rng.random() < .5: i, l = i[:, :, ::-1], l[:, ::-1]
                b.append((i, l))
            q.put((np.stack([i for i, _ in b]), np.stack([l for _, l in b])))
def net_():
    import torch.nn as nn
    n = network(); n.out = nn.Conv2d(n.out.in_channels, K, 1); nn.init.normal_(n.out.weight, 0, .02); import torch.nn.functional as F
    class Half(nn.Module):                                # answers at half size, which is plenty for furniture and four times cheaper
        def __init__(s): super().__init__(); s.L, s.out = n.L, n.out
        def forward(s, x):
            import torch
            L = s.L; h = L["e0"](L["in"](F.pixel_unshuffle(x, 2))); sk = [h]
            for i in range(1, 5): h = L[f"e{i}"](L[f"d{i}"](h)); sk.append(h)
            h = L["m"](h) + h
            for i in range(3, -1, -1): h = L[f"u{i}"](torch.cat([F.interpolate(h, scale_factor=2), sk[i]], 1))
            return s.out(L["f"](h))
    return Half()

if __name__ == "__main__":
    q = mp.Queue(6); mp.Process(target=worker, args=(int(time.time()) % 99991, q), daemon=True).start(); import torch, torch.nn.functional as F
    torch.manual_seed(0); torch.set_num_threads(2); mins = float(sys.argv[1]); net = net_()
    if len(sys.argv) > 2: net.load_state_dict(torch.load("furn.pt"))
    else: net.load_state_dict({k: v for k, v in torch.load("rough.pt").items() if not k.startswith("out")}, strict=False)
    net = net.to(memory_format=torch.channels_last); r = np.random.default_rng(77); val = [batch(r, "test") for _ in range(6)]
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4); W = torch.tensor([.6] + [2.] * (K - 1)); W[KIND.index("chair")] = 3; t0 = time.time(); i, L = 0, []
    def score():
        net.eval(); I, U = np.zeros(K), np.zeros(K)
        with torch.no_grad():
            for x, y in val:
                z = net(torch.from_numpy(x).to(memory_format=torch.channels_last)).argmax(1).numpy()
                for c in range(K): I[c] += ((z == c) & (y == c)).sum(); U[c] += ((z == c) | (y == c)).sum()
        net.train(); return " ".join(f"{k or 'none'} {a / max(1, b):.2f}" for k, a, b in zip(KIND, I, U))
    while (f := (time.time() - t0) / 60 / mins) < 1:
        for g in opt.param_groups: g["lr"] = 4e-3 * min(1, (i + 1) / 80) * (.5 + .5 * np.cos(np.pi * f)) + 1e-5
        x, y = q.get(); y = torch.from_numpy(y)
        z = net(torch.from_numpy(x).to(memory_format=torch.channels_last))
        p = z.softmax(1); o = F.one_hot(y, K).permute(0, 3, 1, 2); inter = (p * o).sum((0, 2, 3)); loss = F.cross_entropy(z, y, W) + .5 * (1 - (2 * inter + 20) / (p.sum((0, 2, 3)) + o.sum((0, 2, 3)) + 20))[1:].mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 2.); opt.step(); L.append(loss.item()); i += 1
        if i % 300 == 0: print(i, f"{(time.time()-t0)/60:.1f}m loss {np.mean(L[-200:]):.4f}", score(), flush=True); torch.save(net.state_dict(), "furn.pt")
    torch.save(net.state_dict(), "furn.pt"); net.eval(); export(net, "furn.npz"); z = dict(np.load("furn.npz")); z["out_w"], z["out_b"] = np.repeat(z["out_w"], 4, 0), np.repeat(z["out_b"], 4, 0); np.savez("furn.npz", **z); print("final", i, score(), flush=True)
