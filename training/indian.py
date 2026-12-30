"""indian.json -> indian.pkl, the form train.py reads."""
import json, pickle, numpy as np
R = json.load(open("indian.json"))
for p in R: p["wall"] = [[np.array(c, np.float32)] for c in p["wall"]]; p["ops"] = [tuple(o) + (False,) for o in p["ops"]]; p["rooms"] = [(k, b, a, np.array([[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]], np.float32)) for k, b, a in p["rooms"]]
pickle.dump(R, open("indian.pkl", "wb")); print(len(R))
