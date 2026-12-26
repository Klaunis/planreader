"""Saves the sample plan and the training library's own answer, so the JavaScript version can be compared with it."""
import cv2, numpy as np, torch, train
z = np.load("model.npz"); im = cv2.imread("../samples/sample-2bhk.png", 0); h, w = im.shape; s = int(max(h, w) * 1.02); c = np.full((s, s), 255, np.uint8); y, x = (s - h) // 2, (s - w) // 2; c[y:y + h, x:x + w] = im
g = cv2.resize(c, (512, 512), interpolation=cv2.INTER_AREA); n = train.network(); n.load_state_dict(torch.load("model.pt")); n.eval()
with torch.no_grad(): a = n(torch.from_numpy(train.normalise(g))[None, None]).argmax(1)[0].numpy().astype(np.uint8)
open("../test/sample.bin", "wb").write(g.tobytes() + a.tobytes()); print("pixels per metre", 120 * 512 / s)
open("../test/sample.json", "w").write(f'{{"mpp": {s / 512 / 120}}}')
