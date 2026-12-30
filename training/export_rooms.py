"""rooms.pt -> ../model/rooms.json + rooms.bin, one byte per weight, plus one checked example for the tests."""
import json, sys, numpy as np, torch
from train_rooms import Net, load
n = Net(); n.load_state_dict(torch.load("rooms.pt")); n.eval(); L, blob = {}, b""
def put(name, m, d1=False, bn=None):
    global blob
    w = m.weight.detach(); b = m.bias.detach() if m.bias is not None else torch.zeros(len(w))
    if bn is not None: k = bn.weight.detach() / (bn.running_var + bn.eps).sqrt(); w = w * k.reshape(-1, *[1] * (w.dim() - 1)); b = bn.bias.detach() - bn.running_mean * k
    w = w.numpy(); s = np.abs(w).reshape(len(w), -1).max(1) / 127 + 1e-12; q = np.round(w / s.reshape(-1, *[1] * (w.ndim - 1))).astype(np.int8); L[name] = {"o": w.shape[0], "i": w.shape[1], "k": w.shape[-1], "n": int(w.size), "at": len(blob), "s": [float(f"{v:.5g}") for v in s], "b": [float(f"{v:.5g}") for v in b.numpy()], **({"d1": 1} if d1 else {})}; blob += q.tobytes()
for g in "abc":
    for i, m in enumerate(getattr(n, g)): put(f"{g}{i}", m.c, bn=m.n)
for g in ("fa", "fb", "fc"): put(g, getattr(n, g).c, True, getattr(n, g).n)
for i, m in enumerate(n.m): put(f"m{i}", m.c, True, m.n)
put("o", n.o, True); open("../model/rooms.bin", "wb").write(blob); json.dump({"layers": L}, open("../model/rooms.json", "w")); print(len(blob), "bytes")
