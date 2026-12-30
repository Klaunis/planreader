"""How people draw furniture on a plan, seen from above. Each symbol is a list of lines in metres, with the back of the piece at y = 0.
Several ways of drawing each piece, because no two people do it alike."""
import numpy as np
KIND = ["", "bed", "sofa", "dine", "table", "chair", "wc", "basin", "counter", "robe", "desk", "stairs", "shower", "fridge", "tv", "car"]
OF = {"king": "bed", "bed": "bed", "queen": "bed", "single": "bed", "sofa": "sofa", "sofaS": "sofa", "sofaL": "sofa", "arm": "sofa", "diwan": "sofa", "dine": "dine", "dine6": "dine", "dineR": "dine", "table": "table", "roundT": "table", "side": "table", "chair": "chair", "wc": "wc", "basin": "basin", "vanity": "basin", "counter": "counter", "counterS": "counter", "robe": "robe", "robeS": "robe", "almirah": "robe", "book": "robe", "shelf": "robe", "desk": "desk", "dress": "desk", "stairs": "stairs", "shower": "shower", "tub": "shower", "fridge": "fridge", "wash": "fridge", "tv": "tv", "car": "car"}


def box(x0, y0, x1, y1): return [[(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]]
def oval(cx, cy, a, b, n=18, t0=0, t1=2 * np.pi): t = np.linspace(t0, t1, n); return [list(zip(cx + a * np.cos(t), cy + b * np.sin(t)))]
def soft(x0, y0, x1, y1, r):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2); o = []
    for cx, cy, a in ((x1 - r, y0 + r, -np.pi / 2), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, np.pi / 2), (x0 + r, y0 + r, np.pi)): o += [(cx + r * np.cos(t), cy + r * np.sin(t)) for t in np.linspace(a, a + np.pi / 2, 5)]
    return [o + o[:1]]


def symbol(rng, c, w, d, k=""):
    R = rng.random; out = box(0, 0, w, d); u = rng.uniform
    if c == "bed":
        n = 1 if w < 1.25 else 2; p = u(.28, .45); g = u(.06, .16); pil = soft if R() < .5 else (lambda a, b, e, f, r: box(a, b, e, f)); y = u(.05, .2)
        for i in range(n): out += pil(w / n * i + g, y, w / n * (i + 1) - g, y + p, .08)
        m = R(); f = u(.3, .5) * d
        if m < .4: out += [[(0, f), (w, f)]] + ([[(0, f + .15), (w, f + .15)]] if R() < .4 else [])
        elif m < .75: q = u(.4, .9) * w; out += [[(0, f), (w, f)], [(w - q, f), (w, f + q * u(.6, 1.1))]] if f + q < d else [[(0, f), (w, d * .8)]]
        if R() < .3: out += [[(0, .06), (w, .06)]]
    elif c == "sofa":
        if d > 1.3:                                      # corner sofa
            e = u(.75, .95); a = u(.15, .25); out = [[(0, 0), (w, 0), (w, e), (e, e), (e, d), (0, d), (0, 0)], [(w, a), (a, a), (a, d)]]
            if R() < .7: out += [[(e, a), (e, e)], [(a, e), (e, e)]]; m = int(max(1, round((w - e) / .7))); out += [[(e + (w - e) / m * i, a), (e + (w - e) / m * i, e)] for i in range(1, m)]
        else:
            a = u(.12, .26); b = u(.1, .2); n = max(1, int(round(w / .7))); m = R()
            if m < .8: out += [[(b, d), (b, a), (w - b, a), (w - b, d)]] if R() < .8 else [[(0, a), (w, a)]]
            if m < .7: out += [[(b + (w - 2 * b) / n * i, a), (b + (w - 2 * b) / n * i, d)] for i in range(1, n)]
            if R() < .3: out[0] = soft(0, 0, w, d, .15)[0]
    elif c == "dine":
        ro = k == "dineR" or (abs(w - d) < .2 and R() < .3); s = u(.36, .46); gap = u(-.12, .05); e = s * .8; x0, x1, y0, y1 = (e if w > 2 else .05), w - (e if w > 2 else .05), .35, d - .35
        if ro: out = oval(w / 2, d / 2, w * .3, d * .3)
        else: out = box(x0, y0, x1, y1) if R() < .85 else oval(w / 2, d / 2, (x1 - x0) / 2, (y1 - y0) / 2)
        def ch(cx, cy, up): h = s / 2; q = box(cx - h, cy - h, cx + h, cy + h) if R() < .75 else soft(cx - h, cy - h, cx + h, cy + h, .14); return q + ([[(cx - h, cy + up * h * .75), (cx + h, cy + up * h * .75)]] if detail else [])
        detail = R() < .4; n = max(1, int(round((x1 - x0) / .72)))
        if ro: [out.extend(ch(x, y, 0)) for x, y in ((w / 2, s / 2), (w / 2, d - s / 2), (s / 2, d / 2), (w - s / 2, d / 2))]
        elif R() < .93:
            for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; out += ch(x, y0 - gap - s / 2 + .1, -1) + ch(x, y1 + gap + s / 2 - .1, 1)
            if w > 2: out += ch(s / 2, d / 2, 0) + ch(w - s / 2, d / 2, 0)
    elif c == "table":
        if k == "roundT" or R() < .2: out = oval(w / 2, d / 2, w / 2, d / 2)
        elif k == "side" and R() < .5: out += oval(w / 2, d / 2, w * .28, w * .28, 12) + ([[(w / 2, .02), (w / 2, d - .02)], [(.02, d / 2), (w - .02, d / 2)]] if R() < .4 else [])
        elif R() < .3: out += box(.06, .06, w - .06, d - .06)
    elif c == "chair":
        out = box(0, 0, w, d) if R() < .6 else soft(0, 0, w, d, .15); out += [[(0, .07), (w, .07)]] if R() < .7 else []
    elif c == "wc":
        t = u(.14, .22); m = R(); e = d - t
        out = (box(0 if R() < .6 else w * .1, 0, w, t)) + (oval(w / 2, t + e * .5, w * .42, e * .5) if m < .7 else [[(w * .1, t), (w * .08, t + e * .55)] + [(w / 2 - w * .42 * np.cos(z), t + e * .55 + e * .45 * np.sin(z)) for z in np.linspace(0, np.pi, 10)] + [(w * .9, t)]])
        if R() < .5: out += oval(w / 2, t + e * .52, w * .27, e * .34)
    elif c == "basin":
        out = box(0, 0, w, d) if R() < .75 else [[(0, 0), (w, 0)] + [(w / 2 + w / 2 * np.cos(z), d * .3 + d * .7 * np.sin(z)) for z in np.linspace(0, np.pi, 11)] + [(0, 0)]]
        out += oval(w / 2, d * .55, min(w * .36, .24), d * .3) if R() < .85 else box(w * .15, d * .2, w * .85, d * .85); out += oval(w / 2, d * .55, .025, .025, 6) if R() < .5 else []
    elif c == "counter":
        if R() < .85:
            x = u(.1, .5) * w; a = min(u(.4, .8), w * .4); out += box(x, d * .18, x + a, d * .82) if R() < .7 else soft(x, d * .18, x + a, d * .82, .1); out += box(x + a / 2, d * .18, x + a, d * .82) if a > .6 and R() < .5 else []
        if R() < .8 and w > 1.2:
            x = u(.55, .75) * w; g = min(.6, w - x - .05); q = int(rng.choice([2, 4])); out += box(x, d * .12, x + g, d * .88) if R() < .7 else []; r = min(.1, g * .18); out += [z for i in range(q) for z in oval(x + g * (.28 if i % 2 == 0 else .72), d * ((.32 if i < 2 else .68) if q == 4 else .5), r, r, 10)]
        if R() < .3: out += [[(0, d * .93), (w, d * .93)]]
    elif c == "robe":
        m = R(); n = max(2, int(round(w / .5)))
        if m < .3: out += [[(0, 0), (w, d)], [(w, 0), (0, d)]]
        elif m < .5: out += [[(0, 0), (w, d)]]
        elif m < .75: out += [[(.03, d / 2), (w - .03, d / 2)]] + [[(x, d * .2), (x + u(-.04, .04), d * .8)] for x in np.arange(.12, w - .05, u(.09, .22))]
        elif m < .95: out += [[(w / n * i, 0), (w / n * i, d)] for i in range(1, n)]
    elif c == "desk":
        if R() < .7: s = u(.38, .5); x = w * u(.35, .65); y = d + u(-.15, .1); out += box(x - s / 2, y, x + s / 2, y + s) if R() < .5 else soft(x - s / 2, y, x + s / 2, y + s, .16)
        if R() < .4: out += box(w * .35, .08, w * .65, .2)
        if R() < .3: out += [[(0, .06), (w, .06)]]
    elif c == "stairs":
        n = int(rng.integers(6, 16)); out += [[(0, d / n * i), (w, d / n * i)] for i in range(1, n)]
        if R() < .7: out += [[(w / 2, d * .9), (w / 2, d * .12)], [(w / 2 - .1, d * .12 + .15), (w / 2, d * .12), (w / 2 + .1, d * .12 + .15)]]
    elif c == "shower":
        if w > 1.3: out += soft(.07, .07, w - .07, d - .07, .25) + (oval(w * .15, d / 2, .03, .03, 6) if R() < .6 else [])
        else: m = R(); out += [[(0, 0), (w, d)], [(w, 0), (0, d)]] if m < .5 else []; out += oval(w / 2, d / 2, .06, .06, 8) if m > .3 else []; out += box(.05, .05, w - .05, d - .05) if R() < .3 else []
    elif c == "fridge":
        if k == "wash": out += oval(w / 2, d / 2, w * .32, w * .32) + ([[(0, .1), (w, .1)]] if R() < .4 else [])
        else: m = R(); out += [[(0, 0), (w, d)]] if m < .35 else [[(0, 0), (w, d)], [(w, 0), (0, d)]] if m < .55 else [[(0, d * .88), (w, d * .88)]] if m < .85 else []
    elif c == "tv":
        out += box(w * .15, d * .1, w * .85, d * .1 + .07) if R() < .75 else []
        if R() < .2: out = box(0, 0, w, .08)
    elif c == "car":
        out = soft(0, 0, w, d, .4) + [[(w * .1, d * .28), (w * .9, d * .28)], [(w * .15, d * .4), (w * .85, d * .4)], [(w * .15, d * .78), (w * .85, d * .78)], [(w * .1, d * .28), (w * .15, d * .4), (w * .15, d * .78)], [(w * .9, d * .28), (w * .85, d * .4), (w * .85, d * .78)]]
    return out


def vary(rng, items):
    """Swaps some pieces for rarer ones, drops some, and nudges the rest."""
    o = []
    for k, x, y, w, d, r in items:
        if OF.get(k) is None or rng.random() < .15: continue
        z = rng.random()
        if k == "sofa" and z < .3: k, w, d = "sofaL", rng.uniform(2, 2.8), rng.uniform(1.5, 2.1); a = np.radians(r); q = d / 2 - .45; x, y = x - np.sin(a) * q, y + np.cos(a) * q
        elif k == "sofa" and z < .45: k, w = "arm", .85
        elif k == "table" and z < .3: k, w, d = "roundT", .8, .8
        elif k == "shower" and z < .2: k = "tub"; w, d = 1.6, .72
        elif k == "dine" and z < .3: k = "dineR"
        elif k == "robe" and z < .3: k = "book"
        o.append((k, x + rng.normal(0, .03), y + rng.normal(0, .03), w * rng.uniform(.9, 1.1), d * rng.uniform(.9, 1.1), r + (rng.normal(0, 3) if rng.random() < .3 else 0)))
    if any(q[0] == "sofaL" for q in o): o = [q for q in o if OF[q[0]] != "table" or q[0] == "side"]
    return o
