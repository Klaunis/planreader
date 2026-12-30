"""Teaches the small DeepLabV3+ to see what stands in a home: 32 indoor kinds, from ADE20K's own labels. python train_eye.py MINUTES
prep.py makes d.pkl. Starts from ../model/eye.json (the Google weights), writes eye.pt, then export: python train_eye.py export"""
import io, json, multiprocessing as mp, pickle, sys, time, os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
MODEL = os.environ.get("EYE", "../model/eye"); S = 448; BATCH = 8
KIND = "other wall floor ceiling window curtain door bed sofa armchair chair table coffee desk cabinet wardrobe shelf counter painting mirror tv lamp light fan plant fridge washer stove sink toilet bath rug".split()
WAS = [0, 1, 4, 6, 9, 19, 15, 8, 24, 31, 20, 16, 16, 16, 11, 11, 25, 11, 23, 28, 28, 0, 0, 0, 18, 11, 11, 11, 0, 0, 0, 29]
def crop(rng, r, val=False):
    im, a = Image.open(io.BytesIO(r[2])), Image.open(io.BytesIO(r[3])); W, H = im.size
    if val: x0, y0, w, h = 0, 0, W, H
    elif r[1] == "pano": w, h = W * rng.uniform(.6, 1), H * rng.uniform(.75, 1); x0, y0 = rng.uniform(0, W - w), rng.uniform(0, H - h)
    else:
        h = H * (1 if rng.random() < .3 else rng.uniform(.4, 1)); w = min(W, h * rng.uniform(.7, 1.9)); x0 = rng.uniform(0, W - w); y0 = rng.uniform(0, H - h) * rng.uniform(.3, 1)
    b = (x0, y0, x0 + w, y0 + h); im = im.resize((S, S), Image.BILINEAR, box=b); a = np.asarray(a.resize((S // 4, S // 4), 0, box=(b[0] / 2, b[1] / 2, min(b[2] / 2, a.width), min(b[3] / 2, a.height))))
    if not val:
        if rng.random() < .5: im = im.transpose(0); a = a[:, ::-1]
        for E in (ImageEnhance.Brightness, ImageEnhance.Contrast, ImageEnhance.Color): im = E(im).enhance(rng.uniform(.65, 1.4))
        if rng.random() < .35: k = int(rng.uniform(100, 260)); im = im.resize((k, k), Image.BILINEAR).resize((S, S), Image.BILINEAR)
        if rng.random() < .3: z = np.asarray(im).astype(np.float32) * rng.uniform(.85, 1.15, 3); im = Image.fromarray(np.uint8(np.clip(z, 0, 255)))
    return np.asarray(im).transpose(2, 0, 1), np.ascontiguousarray(a)
def worker(seed, q):
    D = [r for r in pickle.load(open("d.pkl", "rb"))[1] if not r[0]]; pano = [r for r in pickle.load(open("p.pkl", "rb")) if not r[0]]; rng = np.random.default_rng(seed); rare = [r for r in D if r[1] in ("living_room", "kitchen", "bathroom", "dining_room", "television_room", "home_office", "laundromat", "utility_room")]
    while True: B = [crop(rng, (lambda X: X[rng.integers(len(X))])(pano if rng.random() < .55 else rare if rng.random() < .4 else D)) for _ in range(BATCH)]; q.put((np.stack([b[0] for b in B]), np.stack([b[1] for b in B])))
import torch, torch.nn as nn, torch.nn.functional as F
class Eye(nn.Module):
    def __init__(s, path=MODEL, fresh=True):
        super().__init__(); s.m = json.load(open(path + ".json")); q = np.fromfile(path + ".bin", np.int8); s.w, s.b = nn.ParameterList(), nn.ParameterList()
        for l in s.m["layers"]:
            w = q[l["at"]:l["at"] + l["n"]].reshape(l["o"], l["i"], l["k"], l["k"]).astype(np.float32) * np.array(l["s"], np.float32)[:, None, None, None]; b = np.array(l["b"], np.float32)
            if fresh and l is s.m["layers"][-1]: w, b = w[WAS], b[WAS]
            s.w.append(nn.Parameter(torch.tensor(w))); s.b.append(nn.Parameter(torch.tensor(b)))
        s.cut = 30
    def forward(s, x):
        T = {0: x, "n": x.shape[-1]}; last = {}
        for i, o in enumerate(s.m["ops"]):
            for k in (o[1] if isinstance(o[1], list) else [o[1]]): last[k] = i
        for i, o in enumerate(s.m["ops"]):
            with torch.set_grad_enabled(torch.is_grad_enabled() and i >= s.cut):
                x = T[o[1][0] if isinstance(o[1], list) else o[1]]
                if o[0] == "c":
                    l = s.m["layers"][o[3]]; k, st, dl = l["k"], o[4], o[5] if l["k"] > 1 else 1; n = x.shape[-1]
                    if k > 1: t = max(0, (-(-n // st) - 1) * st + (k - 1) * dl + 1 - n); x = F.pad(x, (t // 2, t - t // 2) * 2)
                    x = F.conv2d(x, s.w[o[3]], s.b[o[3]], st, 0, dl, l["o"] if l["d"] else 1); x = F.relu(x) if o[6] else x
                elif o[0] == "s":
                    for k, v in zip(o[2], x.chunk(len(o[2]), 1)): T[k] = v
                    continue
                elif o[0] == "j": x = torch.cat([T[k] for k in o[1]], 1)
                elif o[0] == "a": x = x + T[o[1][1]]
                elif o[0] == "m": x = x.mean((2, 3), keepdim=True)
                elif o[0] == "r": x = F.interpolate(x, (max(1, T["n"] * o[3] // 512),) * 2, mode="bilinear", align_corners=False)
                T[o[2]] = x
            for k, v in last.items():
                if v == i: T.pop(k, None)
        return T[s.m["out"]]
if __name__ == "__main__" and sys.argv[1] != "export":
    q = mp.Queue(8); mp.Process(target=worker, args=(int(time.time()) % 9999, q), daemon=True).start(); torch.set_num_threads(2); net = Eye(); mins = float(sys.argv[1]); C = len(KIND)
    if len(sys.argv) > 2: net.load_state_dict(torch.load("eye.pt"))
    V = [r for r in pickle.load(open("d.pkl", "rb"))[1] if r[0]][::4]; V = [crop(None, r, True) for r in V]; V2 = [crop(None, r, True) for r in pickle.load(open("p.pkl", "rb")) if r[0]]; print(len(V), "photos and", len(V2), "pieces of panoramas to test on", flush=True); head = [net.w[-1], net.b[-1]]; body = [p for i, p in enumerate(net.parameters()) if not any(p is h for h in head)]
    opt = torch.optim.AdamW([{"params": body, "k": 1}, {"params": head, "k": 8}], 1e-4, weight_decay=1e-4); t0 = time.time(); i, L = 0, []; ema = None
    W = torch.ones(C); [W.__setitem__(KIND.index(k), v) for k, v in dict(sofa=1.5, armchair=1.5, coffee=2, desk=1.5, wardrobe=1.5, tv=2.5, lamp=2, light=1.5, fan=2.5, fridge=2, washer=2.5, stove=2, sink=2, toilet=2, bath=1.5, door=1.5, mirror=1.5).items()]
    def score(): return part(V2) + "\n      photos: " + part(V)[:12]
    def part(V):
        I, U = np.zeros(C), np.zeros(C); old = {k: v.clone() for k, v in net.state_dict().items()}
        if ema: net.load_state_dict(ema)
        with torch.no_grad():
            for k in range(0, len(V), 8):
                x = torch.tensor(np.stack([v[0] for v in V[k:k + 8]])).float() / 127.5 - 1; y = np.stack([v[1] for v in V[k:k + 8]]); z = F.interpolate(net(x), (S // 4,) * 2, mode="bilinear").argmax(1).numpy(); g = y != 255
                for c in range(C): I[c] += ((z == c) & (y == c)).sum(); U[c] += (((z == c) & g) | (y == c)).sum()
        net.load_state_dict(old); r = I / np.maximum(U, 1); return f"mean {r[1:].mean():.3f} | " + " ".join(f"{k} {v:.2f}" for k, v in zip(KIND, r))
    print("before", score(), flush=True)
    while (f := (time.time() - t0) / 60 / mins) < 1:
        for g in opt.param_groups: g["lr"] = 2.5e-4 * g["k"] * min(1, (i + 1) / 100) * (.5 + .5 * np.cos(np.pi * f)) + 1e-6
        x, y = q.get(); x = torch.tensor(x).float() / 127.5 - 1; y = torch.tensor(y).long(); z = F.interpolate(net(x), (S // 4,) * 2, mode="bilinear"); loss = F.cross_entropy(z, y, W, ignore_index=255)
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.); opt.step(); L.append(loss.item()); i += 1
        with torch.no_grad():
            s = net.state_dict(); ema = {k: v.clone() for k, v in s.items()} if ema is None else ema; d = min(.99, i / (i + 10)); [ema[k].lerp_(v, 1 - d) for k, v in s.items()]
        if i % 100 == 0: print(i, f"{(time.time()-t0)/60:.1f}m {np.mean(L[-100:]):.3f}", score() if i % 300 == 0 else "", flush=True); torch.save(ema, "eye.pt")
    torch.save(ema, "eye.pt"); print("final", i, score(), flush=True)
elif __name__ == "__main__":
    net = Eye(); net.load_state_dict(torch.load("eye.pt")); m = net.m; blob = b""
    for l, w, b in zip(m["layers"], net.w, net.b):
        w = w.detach().numpy(); s = np.abs(w).reshape(len(w), -1).max(1) / 127 + 1e-12; l["at"] = len(blob); l["s"] = [float(f"{v:.5g}") for v in s]; l["b"] = [float(f"{v:.5g}") for v in b.detach().numpy()]; blob += np.round(w / s[:, None, None, None]).astype(np.int8).tobytes()
    m["see"] = KIND; open(MODEL + ".bin", "wb").write(blob); json.dump(m, open(MODEL + ".json", "w"), separators=(",", ":")); print(len(blob))
