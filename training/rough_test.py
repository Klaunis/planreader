"""Writes 242 hand-drawn plans the model never saw, for test/rough.mjs."""
import json, numpy as np
from rough import render, data
rng = np.random.default_rng(4242); o = []
for p in data("test"): a, l = render(rng, "test", p); o += [a.tobytes(), l.tobytes()]
open("/tmp/rough.bin", "wb").write(b"".join(o)); print(len(o) // 2)
# 60 messy ones: hollow walls, size lines, arrows, stairs and scribbles
rng = np.random.default_rng(77); o = []
for p in data("test")[:60]: a, l = render(rng, "test", p, busy=True); o += [a.tobytes(), l.tobytes()]
open("/tmp/roughb.bin", "wb").write(b"".join(o))
# 60 furnished homes at twice the size, by hand and by computer, for test/symbols.mjs
import rough; rough.SIZE, rough.SS = 1024, 1
from symbols import OF
rng = np.random.default_rng(91); D = [p for p in json.load(open("furnished.json")) if p["test"]]; o = []
for k in range(60): a, l = render(rng, "test", plan=D[rng.integers(len(D))], busy=False); o += [a.tobytes(), (l >> 2)[::2, ::2].tobytes()]
open("/tmp/furnb.bin", "wb").write(b"".join(o))
