"""Teaches a second copy of the plan reader to read hand drawings. Starts from model.pt.   python train_rough.py MINUTES [resume]  -> rough.pt, rough.npz"""
import multiprocessing as mp, os, sys, time
import numpy as np
from rough import render
from train import normalise, network, export, BATCH

def batch(rng, split="train"):
    b = [render(rng, split, busy=(k % 2 == 1) if split == "test" else None) for k in range(BATCH)]; return np.stack([normalise(i) for i, _ in b])[:, None], np.stack([l for _, l in b]).astype(np.int64)
def worker(seed, q):
    rng = np.random.default_rng(seed)
    while True: q.put(batch(rng))

if __name__ == "__main__":
    q = mp.Queue(6); mp.Process(target=worker, args=(int(time.time()) % 99991, q), daemon=True).start(); import torch, torch.nn.functional as F
    torch.manual_seed(0); torch.set_num_threads(2); mins = float(sys.argv[1]); net = network().to(memory_format=torch.channels_last); net.load_state_dict(torch.load("rough.pt" if len(sys.argv) > 2 else "model.pt")); r = np.random.default_rng(77); val = [batch(r, "test") for _ in range(6)]
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4); W = torch.tensor([1., 2., 4., 4.]); t0 = time.time(); i, L = 0, []
    def score():
        net.eval(); I, U = np.zeros(4), np.zeros(4)
        with torch.no_grad(), torch.autocast("cpu", torch.bfloat16):
            for x, y in val:
                z = net(torch.from_numpy(x).to(memory_format=torch.channels_last)).argmax(1).numpy()
                for c in range(4): I[c] += ((z == c) & (y == c)).sum(); U[c] += ((z == c) | (y == c)).sum()
        net.train(); return (I / U).round(3)
    print("before", score(), flush=True)
    while (f := (time.time() - t0) / 60 / mins) < 1:
        for g in opt.param_groups: g["lr"] = 3e-3 * min(1, (i + 1) / 80) * (.5 + .5 * np.cos(np.pi * f)) + 1e-5
        x, y = q.get(); y = torch.from_numpy(y)
        with torch.autocast("cpu", torch.bfloat16): z = net(torch.from_numpy(x).to(memory_format=torch.channels_last))
        z = z.float(); ce = F.cross_entropy(z, y, W); p = z.softmax(1); o = F.one_hot(y, 4).permute(0, 3, 1, 2); inter = (p * o).sum((0, 2, 3)); loss = ce + .5 * (1 - (2 * inter + 1) / (p.sum((0, 2, 3)) + o.sum((0, 2, 3)) + 1))[1:].mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 2.); opt.step(); L.append(loss.item()); i += 1
        if i % 250 == 0: print(i, f"{(time.time()-t0)/60:.1f}m loss {np.mean(L[-250:]):.4f}", score(), flush=True); torch.save(net.state_dict(), "rough.pt")
    torch.save(net.state_dict(), "rough.pt"); net.eval(); export(net, "rough.npz"); print("final", i, score(), flush=True)
