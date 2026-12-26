"""Real layouts for the start screen. Paints ResPlan homes as pixels, then plans.mjs turns them into editable walls."""
import pickle, cv2, numpy as np
R = [r for r in pickle.load(open("resplan.pkl", "rb")) if r["area"] > 25 and r["split"] != "test"]; rng = np.random.default_rng(3); rng.shuffle(R); out = open("/tmp/plans.bin", "wb"); meta = []; K = {"living": 0, "bedroom": 1, "kitchen": 2, "bathroom": 3, "balcony": 4, "storage": 5}
for r in R[:2600]:
    if max(r["W"], r["H"]) > 24 or not any(q[0] == "kitchen" for q in r["rooms"]) or len(r["ops"]) < 5: continue
    m = max(r["W"], r["H"]) * 1.1 / 512; o = np.array([512 * m - r["W"], 512 * m - r["H"]]) / 2; L = np.zeros((512, 512), np.uint8); q = lambda c: np.round((np.asarray(c) + o) / m).astype(np.int32)
    for w in r["wall"]: cv2.fillPoly(L, [q(c) for c in w], 1)
    for cls, v, p, a, b, t, _ in r["ops"]:
        A, B = ((p - t / 2, a), (p + t / 2, b)) if v else ((a, p - t / 2), (b, p + t / 2)); (x0, y0), (x1, y1) = q(A), q(B); L[y0:y1, x0:x1] = cls
    out.write(L.tobytes()); tags = []
    for k, b, a, poly in r["rooms"]:
        if k in K:
            M = np.zeros((512, 512), np.uint8); cv2.fillPoly(M, [q(poly)], 1); D = cv2.distanceTransform(M, cv2.DIST_L2, 3); y, x = np.unravel_index(D.argmax(), D.shape); tags.append([float(x * m), float(y * m), K[k]])
    meta.append({"m": float(m), "a": r["area"], "b": sum(q[0] == "bedroom" for q in r["rooms"]), "r": tags, "n": len(r["rooms"])})
import json; json.dump(meta, open("/tmp/plans.json", "w")); print(len(meta))
