"""Plans the model never trained on: 150 invented, then 150 real layouts from ResPlan's own test split, then 150 from Swiss buildings kept aside, then 150 stretched versions of two Indian homes kept aside."""
import sys, os, pickle; D = __file__.rsplit("/", 2)[0] + "/training"; sys.path.insert(0, D)
import numpy as np
from plangen import render
r = np.random.default_rng(424242); out = [render(r) for _ in range(150)]
for f in ("resplan.pkl", "swiss.pkl", "indian.pkl"):
    if os.path.exists(D + "/" + f): R = [p for p in pickle.load(open(D + "/" + f, "rb")) if p["split"] == "test"]; out += [render(r, plan=R[r.integers(len(R))]) for _ in range(150)]
open("/tmp/plans.bin", "wb").write(b"".join(a.tobytes() + l.tobytes() for a, l in out)); print(len(out))
