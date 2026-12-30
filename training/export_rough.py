"""rough.npz or furn.npz (python export_rough.py furn) -> ../model/NAME.json + NAME.bin, one byte per weight."""
import json, sys, numpy as np
NAME = sys.argv[1] if len(sys.argv) > 1 else "rough"; z = np.load(sys.argv[1] + ".npz" if len(sys.argv) > 1 else "rough.npz"); names = [k[:-2] for k in z.files if k.endswith("_w")]; blob = b""; L = {}
for n in names:
    w = z[n + "_w"]; s = np.abs(w).reshape(len(w), -1).max(1) / 127 + 1e-12; q = np.round(w / s[:, None, None, None]).astype(np.int8)
    L[n] = {"o": w.shape[0], "i": w.shape[1], "k": w.shape[2], "n": int(w.size), "at": len(blob), "s": [float(f"{v:.6g}") for v in s], "b": [float(f"{v:.6g}") for v in z[n + "_b"]]}; blob += q.tobytes()
open(f"../model/{NAME}.bin", "wb").write(blob); json.dump({"layers": L}, open(f"../model/{NAME}.json", "w")); print(len(blob), "bytes")
