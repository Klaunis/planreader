"""Learns where furniture likes to stand from real choices against other possible spots. python place.py train.bin val.bin"""
import json, sys, numpy as np, torch
KEYS = "bed robe side sofa arm tv table dine counter fridge wc basin desk shelf plant".split(); K, D = 16, 13
load = lambda p: (lambda a: (a[:, 0].astype(int), torch.from_numpy(a[:, 1:].reshape(-1, K, D).copy())))(np.fromfile(p, np.float32).reshape(-1, 1 + K * D))
(tk, tx), (vk, vx) = load(sys.argv[1]), load(sys.argv[2]); torch.manual_seed(1); torch.set_num_threads(1); out, report = {}, {}
for i, name in enumerate(KEYS):
    a, b = tx[tk == i], vx[vk == i]
    if len(a) < 200 or len(b) < 20: continue
    net = torch.nn.Sequential(torch.nn.Linear(D, 12), torch.nn.Tanh(), torch.nn.Linear(12, 1, bias=False)); opt = torch.optim.AdamW(net.parameters(), 4e-3, weight_decay=1e-2)
    for step in range(1200):
        x = a[torch.randint(len(a), (256,))]; loss = torch.nn.functional.cross_entropy(net(x)[..., 0], torch.zeros(256, dtype=torch.long)); opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad(): z = net(b)[..., 0]; report[name] = [len(a), round(float((z.argmax(1) == 0).float().mean()), 3), round(float((z[:, :1] < z[:, 1:]).float().sum(1).mean()), 2)]
    r = lambda t: np.round(t.detach().numpy(), 3).tolist(); out[name] = dict(w1=r(net[0].weight), b1=r(net[0].bias), w2=r(net[2].weight[0]))
json.dump(out, open("../model/place.json", "w"), separators=(",", ":"))
print("piece: [lessons, picked the real spot out of 16, better spots on average (chance is 7.5)]"); [print(k, v) for k, v in report.items()]
