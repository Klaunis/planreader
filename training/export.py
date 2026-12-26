"""model.npz -> ../model/model.json + model.bin (one byte per weight), plus a check file for the tests."""
import json, sys, numpy as np
z = np.load("model.npz"); names = [k[:-2] for k in z.files if k.endswith("_w")]; blob = b""; L = {}
for n in names:
    w = z[n + "_w"]; s = np.abs(w).reshape(len(w), -1).max(1) / 127 + 1e-12; q = np.round(w / s[:, None, None, None]).astype(np.int8)
    L[n] = {"o": w.shape[0], "i": w.shape[1], "k": w.shape[2], "n": int(w.size), "at": len(blob), "s": [float(f"{v:.6g}") for v in s], "b": [float(f"{v:.6g}") for v in z[n + "_b"]]}; blob += q.tobytes()
open("../model/model.bin", "wb").write(blob); json.dump({"layers": L}, open("../model/model.json", "w")); print(len(blob), "bytes")
