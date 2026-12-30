"""Writes the hand-marked real photos and unseen made-up rooms as raw pixels for test/rooms.mjs.  python rooms_test.py PHOTOS_DIR SYN_DIR"""
import json, sys, cv2, numpy as np
from train_rooms import load
R = json.load(open("rooms_real.json"))["rooms"]; o, m = [], []
def put(p, **k): im = cv2.imread(p); im = cv2.resize(im, (512, 256), interpolation=cv2.INTER_AREA); o.append(im.transpose(2, 0, 1).tobytes()); m.append(k)
for n, c in R.items(): put(f"{sys.argv[1]}/{n}.jpg", set="real", name=n, corners=c)
for r in [r for r in load(sys.argv[2]) if r["home"] in (3, 9, 16)][:150]: put(r["path"], set="made", name=r["f"], d=r["d"], h=r["h"])
open("/tmp/rooms.bin", "wb").write(b"".join(o)); json.dump(m, open("/tmp/rooms.json", "w")); print(len(m))
