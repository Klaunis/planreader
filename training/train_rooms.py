"""Teaches a small network to find where the walls meet the floor and ceiling, and the corners, in a full-round room photo.
python train_rooms.py MINUTES SYN_DIR [REAL.json]   -> rooms.pt"""
import json, glob, math, os, sys, time
import numpy as np, cv2, torch, torch.nn as nn, torch.nn.functional as F
W, H, C = 512, 256, 256
class Cv(nn.Module):
    """Convolution that wraps round sideways, because the left edge of the photo continues at the right."""
    def __init__(s, a, b, k=3, st=1): super().__init__(); s.p = k // 2; s.c = nn.Conv2d(a, b, k, st, 0, bias=False); s.n = nn.BatchNorm2d(b, momentum=.05)
    def forward(s, x): x = F.pad(x, (s.p, s.p, 0, 0), "circular"); return F.relu(s.n(s.c(F.pad(x, (0, 0, s.p, s.p)))))
class C1(nn.Module):
    def __init__(s, a, b, k=3, d=1): super().__init__(); s.p = d * (k // 2); s.c = nn.Conv1d(a, b, k, 1, 0, d, bias=False); s.n = nn.BatchNorm1d(b, momentum=.05)
    def forward(s, x): return F.relu(s.n(s.c(F.pad(x, (s.p, s.p), "circular"))))
class Net(nn.Module):
    def __init__(s):
        super().__init__(); s.a = nn.Sequential(Cv(3, 16, 5, 2), Cv(16, 32, 3, 2), Cv(32, 32)); s.b = nn.Sequential(Cv(32, 64, 3, 2), Cv(64, 64)); s.c = nn.Sequential(Cv(64, 96, 3, 2), Cv(96, 96), Cv(96, 32))
        s.fa, s.fb, s.fc = C1(32 * 64 // 4, 32, 1), C1(64 * 32 // 2, 48, 1), C1(32 * 16, 96, 1); s.m = nn.ModuleList([C1(176, 128), *[C1(128, 128, 3, d) for d in (1, 2, 4, 8, 16, 32)]]); s.o = nn.Conv1d(128, 12, 1)
    def forward(s, x):
        a = s.a(x); b = s.b(a); c = s.c(b); f = lambda t, g: (lambda u: u.reshape(u.shape[0], -1, u.shape[3]))(F.avg_pool2d(t, (g, 1))) if g > 1 else t.reshape(t.shape[0], -1, t.shape[3])
        # flatten each column; coarser ones are stretched to 128 columns
        A, B, D = s.fa(f(a, 4)), s.fb(f(b, 2)), s.fc(f(c, 1)); z = torch.cat([A, B.repeat_interleave(2, 2), D.repeat_interleave(4, 2)], 1); z = s.m[0](z)
        for m in s.m[1:]: z = z + m(z)
        o = s.o(z).reshape(z.shape[0], 3, 4, 128)[:, :, :2].permute(0, 1, 3, 2).reshape(z.shape[0], 3, 256); return o      # floor angle, ceiling angle (both over pi/2), corner
def corners(d):
    a = ((np.arange(C) + .5) / C - .5) * 2 * np.pi; P = np.stack([np.sin(a) * d, -np.cos(a) * d], 1); t = np.roll(P, -2, 0) - P; g = np.arctan2(t[:, 1], t[:, 0]); e = np.angle(np.exp(1j * (np.roll(g, -1) - np.roll(g, 3)))); k = np.abs(e) > .6; j = np.abs(np.roll(d, -1) - d) > .35 * np.minimum(d, 1.5); s = np.abs(e) * k + j; out = [i for i in range(C) if s[i] > .6 and s[i] >= max(s[(i + q) % C] for q in range(-4, 5))]
    h = np.zeros(C)
    for i in out: r = np.abs((np.arange(C) - i + C // 2) % C - C // 2); h = np.maximum(h, .75 ** r)
    return h
class Data:
    def __init__(s, L): s.L = L; s.im = [cv2.imread(r["path"]) for r in L]; s.fl = [np.arctan(r["h"] / np.array(r["d"])) / (np.pi / 2) for r in L]; s.ce = [np.arctan((r["H"] - r["h"]) / np.array(r["d"])) / (np.pi / 2) for r in L]; s.co = [corners(np.array(r["d"])) for r in L]
    def get(s, rng, i, aug=True):
        im, f, c, k = s.im[i], s.fl[i], s.ce[i], s.co[i]
        if aug:
            q = rng.integers(C); im, f, c, k = np.roll(im, q * 2, 1), np.roll(f, q), np.roll(c, q), np.roll(k, q)
            if rng.random() < .5: im, f, c, k = im[:, ::-1], f[::-1], c[::-1], k[::-1]
            if rng.random() < .6:                      # pull the room longer or wider: new directions, same corners
                kx = rng.uniform(.65, 1.55); a = ((np.arange(W) + .5) / W - .5) * 2 * np.pi; e = (.5 - (np.arange(H) + .5) / H) * np.pi; A, E = np.meshgrid(a, e); x, y, z = np.sin(A) * np.cos(E) / kx, np.cos(A) * np.cos(E), np.sin(E); u, v = (np.arctan2(x, y) / 2 / np.pi + .5) * W - .5, (.5 - np.arctan2(z, np.hypot(x, y)) / np.pi) * H - .5; im = cv2.remap(np.concatenate([im, im[:, :2]], 1), np.float32(u % W), np.float32(v), 1, borderMode=cv2.BORDER_REPLICATE)
                b = ((np.arange(C) + .5) / C - .5) * 2 * np.pi; o = np.arctan2(np.sin(b) / kx, np.cos(b)); idx = ((o / 2 / np.pi + .5) * C - .5) % C; I = np.arange(C + 1); g = lambda t: np.interp(idx, I, np.r_[t, t[0]]); m = 1 / np.hypot(np.sin(b) / kx, np.cos(b)); D = lambda t: np.arctan(np.tan(g(t) * np.pi / 2) / m) / (np.pi / 2); f, c, k = D(f), D(c), g(k)
            t = im.astype(np.float32); t = t * rng.uniform(.6, 1.45) * rng.uniform(.85, 1.15, 3) + rng.uniform(-18, 18)
            if rng.random() < .3: t = t * .4 + t.mean(2, keepdims=True) * .6
            if rng.random() < .4: g = cv2.resize(rng.uniform(.6, 1.3, (3, 5)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); t = t * g[..., None]
            if rng.random() < .35: t = t + rng.normal(0, rng.uniform(2, 14), t.shape)
            if rng.random() < .3: t = cv2.GaussianBlur(t, (0, 0), rng.uniform(.5, 1.6))
            for _ in range(int(rng.integers(0, 5))): x, y, w, h = rng.integers(0, W), rng.integers(H // 3, H), rng.integers(10, 90), rng.integers(10, 60); t[y:y + h, x:x + w] = rng.uniform(0, 255, 3)       # things in the way
            if rng.random() < .55: b = int(rng.uniform(.15, .39) * H); t[:b] = 119; t[H - b:] = 119                       # a phone strip has no top or bottom
            im = np.clip(t, 0, 255)
        return np.transpose(np.ascontiguousarray(im), (2, 0, 1)).astype(np.float32) / 127.5 - 1, np.stack([f, c, k]).astype(np.float32)
def load(d):
    L = []
    for j in glob.glob(d + "/*.json"):
        for r in json.load(open(j)): r["path"] = d + "/" + r["f"]; L.append(r)
    return [r for r in L if os.path.exists(r["path"])]
def error(net, D, n=None):
    net.eval(); E = []
    with torch.no_grad():
        for i in range(n or len(D.L)): x, y = D.get(None, i, False); o = net(torch.from_numpy(x)[None])[0].numpy(); d0, d1 = 1 / np.tan(y[0] * np.pi / 2), 1 / np.tan(np.clip(o[0], .03, .97) * np.pi / 2); E.append(np.median(np.abs(d1 - d0) / d0))
    net.train(); return float(np.median(E)), float(np.mean(E))
if __name__ == "__main__":
    torch.manual_seed(0); torch.set_num_threads(int(os.environ.get("THREADS", 2))); mins = float(sys.argv[1]); L = load(sys.argv[2]); T = Data([r for r in L if r["home"] not in (3, 9, 16)]); V = Data([r for r in L if r["home"] in (3, 9, 16)][:150]); R = Data(json.load(open(sys.argv[3]))) if len(sys.argv) > 3 else None
    net = Net(); print(len(T.L), "to learn from,", len(V.L), "kept aside, numbers in model", sum(p.numel() for p in net.parameters()), flush=True)
    if os.path.exists("rooms.pt"): net.load_state_dict(torch.load("rooms.pt")); print("start", error(net, V), flush=True)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-3); ema = {k: v.clone() for k, v in net.state_dict().items()}; avg = Net(); rng = np.random.default_rng(int(time.time())); t0 = time.time(); i = 0; S = []
    while (f := (time.time() - t0) / 60 / mins) < 1:
        for g in opt.param_groups: g["lr"] = 1.6e-3 * min(1, (i + 1) / 200) * (.5 + .5 * math.cos(math.pi * f)) + 1e-5
        b = [(R if R and rng.random() < .3 else T) for _ in range(12)]; b = [d.get(rng, int(rng.integers(len(d.L)))) for d in b]; x, y = (torch.from_numpy(np.stack(q)) for q in zip(*b)); o = net(x); l = F.l1_loss(o[:, 0], y[:, 0]) * 10 + F.l1_loss(o[:, 1], y[:, 1]) * 8 + F.binary_cross_entropy_with_logits(o[:, 2], y[:, 2], pos_weight=torch.tensor(2.)) * 1.6
        opt.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(net.parameters(), 3.); opt.step(); S.append(l.item()); i += 1
        with torch.no_grad():
            for k, v in net.state_dict().items(): ema[k] = ema[k] * .995 + v * .005 if v.is_floating_point() else v.clone()

        if i % 250 == 0: avg.load_state_dict(ema); print(i, f"{(time.time()-t0)/60:.1f}m", round(np.mean(S[-250:]), 3), "distance off by (middle, mean)", error(avg, V, 80), flush=True); torch.save(ema, "rooms.pt")
    avg.load_state_dict(ema); torch.save(ema, "rooms.pt"); print("final", i, error(avg, V), flush=True)
