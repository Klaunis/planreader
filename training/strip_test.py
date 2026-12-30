"""Cuts phone-like strips, with no floor or ceiling in sight, out of real all-round photos with hand-marked corners. For test/strips.mjs.  python strip_test.py PHOTOS_DIR"""
import json, sys, cv2, numpy as np
R = json.load(open("rooms_real.json"))["rooms"]; o, m = [], []
for n, c in R.items():
    im = cv2.resize(cv2.imread(f"{sys.argv[1]}/{n}.jpg"), (512, 256), interpolation=cv2.INTER_AREA)
    for deg in (24, 30):
        for roll in (0, 131, 260): b = np.roll(im, roll, 1).copy(); y = (0.5 - (np.arange(256) + .5) / 256) * 180; b[np.abs(y) > deg] = 119; o.append(b.transpose(2, 0, 1).tobytes()); m.append(dict(name=n, deg=deg, x=[((q[0] / 2 + roll) % 512) / 512 for q in c], c=c))
open("/tmp/strips.bin", "wb").write(b"".join(o)); json.dump(m, open("/tmp/strips.json", "w")); print(len(m))
