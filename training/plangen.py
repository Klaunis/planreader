"""Draws floor plans in many drafting styles, together with the exact answer key.

render(rng) invents a layout. render(rng, plan=p) draws a real one: p comes from resplan.py, which reads the
open ResPlan collection (Abouagour and Garyfallidis, CC BY 4.0). Only the layout is real. The drawing is ours.
render(rng) -> (gray uint8 image SIZE x SIZE, label uint8 image SIZE x SIZE)
Labels: 0 background, 1 wall, 2 door, 3 window
"""
import cv2
import numpy as np

SIZE = 512
SS = 2  # draw at 2x, then shrink, so lines look like real antialiased drawings
FONTS = [cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_PLAIN, cv2.FONT_HERSHEY_COMPLEX]
NAMES = ["BEDROOM", "M. BEDROOM", "KITCHEN", "LIVING", "DINING", "TOILET", "BATH", "BALCONY", "UTILITY",
         "POOJA", "STORE", "Bedroom 2", "Hall", "Living Room", "W.C.", "Study", "Foyer", "Passage", "Kitchen"]


def split(rng, x0, y0, x1, y1, out, target):
    w, h = x1 - x0, y1 - y0
    if w * h < target * rng.uniform(.7, 1.6) or max(w, h) < 2.9:
        out.append((x0, y0, x1, y1)); return
    vertical = w > h if rng.random() < .85 else w <= h
    L = w if vertical else h
    if L < 2.9:
        vertical = not vertical; L = w if vertical else h
    c = rng.uniform(1.35, L - 1.35)
    if vertical:
        split(rng, x0, y0, x0 + c, y1, out, target); split(rng, x0 + c, y0, x1, y1, out, target)
    else:
        split(rng, x0, y0, x1, y0 + c, out, target); split(rng, x0, y0 + c, x1, y1, out, target)


def layout(rng):
    W, H = rng.uniform(5.5, 17), rng.uniform(5, 14)
    rooms = []
    split(rng, 0, 0, W, H, rooms, rng.uniform(5, 17))
    if len(rooms) > 4 and rng.random() < .55:          # cut a corner off: L shapes
        corner = [r for r in rooms if (r[0] == 0 or r[2] == W) and (r[1] == 0 or r[3] == H)]
        if corner:
            rooms.remove(corner[rng.integers(len(corner))])
    inner, outer, eps = [], [], 1e-6
    for i, a in enumerate(rooms):
        for side in range(4):  # left, right, top, bottom
            vert = side < 2
            p = a[0] if side == 0 else a[2] if side == 1 else a[1] if side == 2 else a[3]
            lo, hi = (a[1], a[3]) if vert else (a[0], a[2])
            free = [(lo, hi)]
            for j, b in enumerate(rooms):
                if i == j: continue
                q = (b[2] if side == 0 else b[0]) if vert else (b[3] if side == 2 else b[1])
                if abs(q - p) > eps: continue
                l2, h2 = (max(lo, b[1]), min(hi, b[3])) if vert else (max(lo, b[0]), min(hi, b[2]))
                if h2 - l2 < eps: continue
                if i < j: inner.append((vert, p, l2, h2, i, j))
                nf = []
                for f in free:
                    if f[0] < l2 - eps: nf.append((f[0], min(f[1], l2)))
                    if f[1] > h2 + eps: nf.append((max(f[0], h2), f[1]))
                free = nf
            outer += [(vert, p, l, h, i, -1) for l, h in free if h - l > eps]
    return W, H, rooms, inner, outer


def furniture(im, rng, r, s, ox, oy, col):
    x0, y0, x1, y1 = [int(v) for v in (ox + r[0] * s, oy + r[1] * s, ox + r[2] * s, oy + r[3] * s)]
    pad = int(.18 * s)
    for _ in range(rng.integers(0, 4)):
        w, h = rng.uniform(.4, 2.1) * s, rng.uniform(.4, 2.1) * s
        if x1 - x0 - 2 * pad - w < 2 or y1 - y0 - 2 * pad - h < 2: continue
        x = int(rng.uniform(x0 + pad, x1 - pad - w)); y = int(rng.uniform(y0 + pad, y1 - pad - h))
        if rng.random() < .6:  # push against a wall like real furniture
            if rng.random() < .5: x = x0 + pad if rng.random() < .5 else int(x1 - pad - w)
            else: y = y0 + pad if rng.random() < .5 else int(y1 - pad - h)
        w, h = int(w), int(h); t = int(rng.integers(1, 4)); k = rng.integers(7)
        if k == 0: cv2.ellipse(im, (x + w // 2, y + h // 2), (w // 2, h // 2), 0, 0, 360, col, t, cv2.LINE_AA)
        else:
            if rng.random() < .2: cv2.rectangle(im, (x, y), (x + w, y + h), int(rng.uniform(150, 235)), -1)
            cv2.rectangle(im, (x, y), (x + w, y + h), col, t, cv2.LINE_AA)
            if k == 1:   # bed with pillows
                cv2.rectangle(im, (x + w // 10, y + h // 14), (x + w * 4 // 9, y + h // 4), col, t, cv2.LINE_AA)
                cv2.rectangle(im, (x + w * 5 // 9, y + h // 14), (x + w * 9 // 10, y + h // 4), col, t, cv2.LINE_AA)
                cv2.line(im, (x, y + h // 3), (x + w, y + h // 3), col, t, cv2.LINE_AA)
            elif k == 2:  # stairs / wardrobe lines
                n = int(rng.integers(3, 10))
                for i in range(1, n): cv2.line(im, (x + w * i // n, y), (x + w * i // n, y + h), col, t, cv2.LINE_AA)
            elif k == 3:  # hob / basin
                cv2.circle(im, (x + w // 2, y + h // 2), max(2, min(w, h) // 4), col, t, cv2.LINE_AA)
            elif k == 4: cv2.line(im, (x, y), (x + w, y + h), col, t, cv2.LINE_AA)
            elif k == 5: cv2.rectangle(im, (x + w // 8, y + h // 8), (x + w * 7 // 8, y + h * 7 // 8), col, t, cv2.LINE_AA)


def dims(im, rng, a, b, off, vert, col, txt):
    t = int(rng.integers(1, 3))
    p, q = ((off, a), (off, b)) if vert else ((a, off), (b, off))
    cv2.line(im, p, q, col, t, cv2.LINE_AA)
    for c in (p, q):
        d = 7
        cv2.line(im, (c[0] - d, c[1] + d), (c[0] + d, c[1] - d), col, t, cv2.LINE_AA)
    m = ((p[0] + q[0]) // 2 + (6 if vert else -18), (p[1] + q[1]) // 2 - (0 if vert else 6))
    cv2.putText(im, txt, m, FONTS[0], .5, col, 1, cv2.LINE_AA)


LABELS = {"living": ["LIVING", "Living Room", "Hall", "LIVING / DINING", "Lounge", "Wohnzimmer", "Salon", "LDK"], "bedroom": ["BEDROOM", "M. BEDROOM", "Bedroom 2", "Bed 1", "Zimmer", "Chambre", "Dormitorio"],
          "kitchen": ["KITCHEN", "Kitchen", "Kit.", "Cocina", "Cuisine"], "bathroom": ["TOILET", "BATH", "W.C.", "Bath", "Bad"], "balcony": ["BALCONY", "Balcony", "Terrace", "Sit-out"], "storage": ["STORE", "Store"], "stair": ["UP", "STAIRS"], "passage": ["Passage", "LOBBY", "Korridor", "Entree"]}


def hatch(im, mask, col, gap, cross, t=1):
    yy, xx = np.nonzero(mask); k = (xx + yy) % gap < t
    if cross: k |= (xx - yy) % gap < t
    im[yy[k], xx[k]] = col


def office(im, rng, wall, rooms, s, ox, oy, W, H, ink, thin, N):
    """What a working drawing from an architect's office has on top of the plan: none of it is wall."""
    x0, y0, x1, y1 = int(ox), int(oy), int(ox + W * s), int(oy + H * s); out = wall == 0; mid = int(rng.uniform(60, 190)); L = lambda a, b, c, t=1: cv2.line(im, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), c, t, cv2.LINE_AA)
    if rng.random() < .55:                              # planted or tiled strip outside the walls
        d = int(rng.uniform(.4, 1.1) * s); e = int(rng.uniform(.1, .25) * s); m = np.zeros((N, N), np.uint8); q = np.zeros((N, N), np.uint8); q[max(0, y0 - e):y1 + e, max(0, x0 - e):x1 + e] = 1
        for side in range(4):
            if rng.random() < .5:
                a, b = [((x0 - e - d, y0), (x0 - e, y1)), ((x1 + e, y0), (x1 + e + d, y1)), ((x0, y0 - e - d), (x1, y0 - e)), ((x0, y1 + e), (x1, y1 + e + d))][side]
                a = (max(0, a[0]), max(0, a[1])); m[a[1]:max(0, b[1]), a[0]:max(0, b[0])] = 1; cv2.rectangle(im, a, b, thin, 1, cv2.LINE_AA)
        hatch(im, (m > 0) & (q == 0) & out, mid, int(rng.integers(6, 14)), rng.random() < .6)
    if rng.random() < .75:                              # strings of sizes inside and outside
        f = FONTS[rng.integers(2)]; fs = rng.uniform(.25, .42)
        for r_ in list(rooms) + [(0, -.6, W, -.3), (0, H + .3, W, H + .6), (-.6, 0, -.3, H), (W + .3, 0, W + .6, H)]:
            for vert in (0, 1):
                if rng.random() < .35: continue
                a, b = (r_[1], r_[3]) if vert else (r_[0], r_[2]); c = rng.uniform(r_[0], r_[2]) if vert else rng.uniform(r_[1], r_[3]); P = (lambda t, u=0: (ox + c * s + u, oy + t * s)) if vert else (lambda t, u=0: (ox + t * s, oy + c * s + u))
                if b - a < .8: continue
                cuts = np.sort(np.r_[a, rng.uniform(a, b, rng.integers(0, 4)), b]); L(P(a), P(b), mid)
                for t in cuts: g = P(t); L((g[0] - 4, g[1] + 4), (g[0] + 4, g[1] - 4), mid, int(rng.integers(1, 3))); L(P(t, -9), P(t, 9), mid)
                for u, v in zip(cuts, cuts[1:]):
                    if v - u > .5: g = P((u + v) / 2, -5); cv2.putText(im, f"{(v-u)*1000:.0f}" if rng.random() < .5 else f"{(v-u)*3.28:.0f}'-{rng.integers(12)}\"", (int(g[0]) - 10, int(g[1])), f, fs, mid, 1, cv2.LINE_AA)
    if rng.random() < .35:                              # lights, fans and switch lines
        for r_ in rooms:
            n, k = rng.integers(1, 5), rng.integers(1, 4)
            for i in range(n):
                for j in range(k): cv2.circle(im, (int(ox + (r_[0] + (i + .5) * (r_[2] - r_[0]) / n) * s), int(oy + (r_[1] + (j + .5) * (r_[3] - r_[1]) / k) * s)), int(rng.integers(3, 6)), mid, -1 if rng.random() < .5 else 1, cv2.LINE_AA)
            if rng.random() < .5: c = (int(ox + (r_[0] + r_[2]) / 2 * s), int(oy + (r_[1] + r_[3]) / 2 * s)); cv2.circle(im, c, int(.55 * s), thin, 1, cv2.LINE_AA); L((c[0] - .5 * s, c[1]), (c[0] + .5 * s, c[1]), thin); L((c[0], c[1] - .5 * s), (c[0], c[1] + .5 * s), thin)
    if rng.random() < .3:                               # grid lines with bubbles
        for r_ in rooms:
            if rng.random() < .5: x = ox + r_[0] * s; [L((x, y), (x, y + 14), mid) for y in range(10, N - 10, 24)]; cv2.circle(im, (int(x), 14), 12, thin, 1, cv2.LINE_AA)
    if rng.random() < .5:                               # numbered bubbles beside windows and doors
        for _ in range(rng.integers(4, 18)): c = (int(rng.uniform(x0 - 30, x1 + 30)), int(rng.uniform(y0 - 30, y1 + 30))); cv2.circle(im, c, int(rng.integers(8, 14)), thin, 1, cv2.LINE_AA); cv2.putText(im, str(rng.integers(1, 9)), (c[0] - 5, c[1] + 5), FONTS[0], .4, thin, 1, cv2.LINE_AA)
    if rng.random() < .35:                              # page frames and a title strip with rows
        for i in range(rng.integers(1, 4)): g = 5 + i * int(rng.integers(6, 12)); cv2.rectangle(im, (g, g), (N - g, N - g), ink, int(rng.integers(1, 4)))
        x = int(min(N - 40, x1 + .5 * s))
        if x < N - 50:
            L((x, 5), (x, N - 5), ink, 2)
            for y in np.arange(rng.uniform(.3, .7) * N, N - 20, rng.uniform(25, 70)): L((x, y), (N - 5, y), ink, 1); cv2.putText(im, rng.choice(["CLIENT", "PROJECT", "SCALE 1:50", "DATE", "DRG NO"]), (x + 6, int(y) + 16), FONTS[0], .38, ink, 1, cv2.LINE_AA)


LUMA = [0, 0, 76, 76, 29, 105, 150, 128, 90]         # how black, red, blue, magenta, green, grey and brown lines look without colour


def fittings(im, rng, rooms, s, ox, oy, N):
    """Heavy joinery and planting from interior designers' plans: black storage, striped wardrobes, patterned beds."""
    for r in rooms:
        w, h = r[2] - r[0], r[3] - r[1]
        if min(w, h) < 1.2: continue
        for _ in range(rng.integers(0, 4)):
            L, D = rng.uniform(.5, min(2.6, max(w, h) * .7)), rng.uniform(.3, .65); vert = rng.random() < .5; a, b = (D, L) if vert else (L, D)
            if a > w * .8 or b > h * .8: continue
            x = (r[0] + .02 if rng.random() < .5 else r[2] - a - .02) if vert else rng.uniform(r[0], r[2] - a); y = rng.uniform(r[1], r[3] - b) if vert else (r[1] + .02 if rng.random() < .5 else r[3] - b - .02)
            g = rng.uniform(.05, .14) if rng.random() < .7 else 0; x += g if x < (r[0] + r[2]) / 2 else -g; y += g if y < (r[1] + r[3]) / 2 else -g
            A, B = (int(ox + x * s), int(oy + y * s)), (int(ox + (x + a) * s), int(oy + (y + b) * s)); c = int(rng.choice([0, 76, 128, 150, 179])); k = rng.random()
            if k < .22:
                cv2.rectangle(im, A, B, int(rng.uniform(0, 70)), -1)
                if rng.random() < .7: tx = rng.choice(["STORAGE", "MANDIR", "SHOE UNIT", "CROCKERY", "TV"]); f = min(.5, (B[0] - A[0]) / 170); cv2.putText(im, tx, (A[0] + 4, (A[1] + B[1]) // 2 + 4), 0, max(.25, f), 250, 1, cv2.LINE_AA)
            elif k < .7:
                cv2.rectangle(im, A, B, c, int(rng.integers(1, 3)), cv2.LINE_AA); q = max(4, int(rng.uniform(.06, .2) * s)); n = rng.random() < .35
                for t in range((A[1] if vert else A[0]) + q, B[1] if vert else B[0], q): cv2.line(im, (A[0], t) if vert else (t, A[1]), (B[0], t) if vert else (t, B[1]), c, 1, cv2.LINE_AA)
                if n: cv2.line(im, ((A[0] + B[0]) // 2, A[1]) if vert else (A[0], (A[1] + B[1]) // 2), ((A[0] + B[0]) // 2, B[1]) if vert else (B[0], (A[1] + B[1]) // 2), c, 1)
            else: cv2.rectangle(im, A, B, c, 1, cv2.LINE_AA); cv2.rectangle(im, (A[0] + 4, A[1] + 4), (B[0] - 4, B[1] - 4), c, 1, cv2.LINE_AA)
        if rng.random() < .3 and w > 2.4 and h > 2.4:    # patterned bed or rug
            a, b = rng.uniform(1.2, 2), rng.uniform(1.2, 2); x, y = rng.uniform(r[0] + .1, r[2] - a - .1), rng.uniform(r[1] + .1, r[3] - b - .1); m = np.zeros((N, N), np.uint8); A, B = (int(ox + x * s), int(oy + y * s)), (int(ox + (x + a) * s), int(oy + (y + b) * s)); m[max(0, A[1]):max(0, B[1]), max(0, A[0]):max(0, B[0])] = 1
            hatch(im, m, int(rng.choice([29, 90, 128, 179])), int(rng.integers(6, 14)), rng.random() < .5); cv2.rectangle(im, A, B, int(rng.choice([0, 76, 128])), 1, cv2.LINE_AA)
        for _ in range(rng.integers(0, 3)):             # plants
            c = (ox + rng.uniform(r[0] + .3, r[2] - .3) * s, oy + rng.uniform(r[1] + .3, r[3] - .3) * s); R = rng.uniform(.12, .3) * s; k = int(rng.choice([0, 120, 150])); n = rng.integers(7, 14)
            for i in range(n): t = 6.283 * i / n; cv2.line(im, (int(c[0]), int(c[1])), (int(c[0] + R * np.cos(t)), int(c[1] + R * np.sin(t))), k, int(rng.integers(1, 4)), cv2.LINE_AA)


def notes(im, rng, x0, y0, x1, y1, N):
    """Boxes of notes round the plan with lines running into it, as on electrical and plumbing sheets."""
    for _ in range(rng.integers(5, 26)):
        w, h = int(rng.uniform(60, 170)), int(rng.uniform(26, 80)); side = rng.integers(4)
        x = int([rng.uniform(4, max(5, x0 - w - 8)), rng.uniform(x1 + 8, max(x1 + 9, N - w - 4)), rng.uniform(4, N - w), rng.uniform(4, N - w)][side]); y = int([rng.uniform(4, N - h), rng.uniform(4, N - h), rng.uniform(4, max(5, y0 - h - 8)), rng.uniform(y1 + 8, max(y1 + 9, N - h - 4))][side])
        cv2.rectangle(im, (x, y), (x + w, y + h), 255, -1); cv2.rectangle(im, (x, y), (x + w, y + h), int(rng.choice([0, 0, 76, 150])), int(rng.integers(1, 3)), cv2.LINE_AA)
        for q in range(y + 11, y + h - 2, 11): cv2.putText(im, rng.choice(["HT.=3'9 FROM FFL", "1 FAN SWITCH", "6 AMP PLUG POINT", "CEILING LIGHT", "DIS. 9 FROM WALL", "AC POINT"]), (x + 4, q), 0, .3, 20, 1, cv2.LINE_AA)
        if rng.random() < .85:
            c = int(rng.choice([29, 105, 150, 179])); e = (int(rng.uniform(x0, x1)), int(rng.uniform(y0, y1))); a = (x + (w if side == 0 else 0), y + h // 2); m = (int((a[0] + e[0]) / 2), a[1]); cv2.line(im, a, m, c, int(rng.integers(1, 3)), cv2.LINE_AA); cv2.line(im, m, e, c, int(rng.integers(1, 3)), cv2.LINE_AA); cv2.rectangle(im, (e[0] - 5, e[1] - 5), (e[0] + 5, e[1] + 5), 29, -1)


def render(rng, clean=False, plan=None):
    N = SIZE * SS; work = rng.random() < .35            # work: dressed like an office working drawing
    cad = rng.random() < .3; faint = cad and rng.random() < .3   # cad: thin coloured lines and heavy joinery; faint: a pale plan under notes
    if plan is None: W, H, rooms, inner, outer = layout(rng)
    else: W, H, rooms, inner, outer = plan["W"], plan["H"], [tuple(q[1]) for q in plan["rooms"]], [], []
    m0 = rng.uniform(.03, .17) * N if not faint else rng.uniform(.1, .26) * N
    s = min((N - 2 * m0) / W, (N - 2 * m0) / H)
    if rng.random() < .15: s *= rng.uniform(.6, .95)
    ox = m0 + rng.uniform(0, 1) * max(0, N - 2 * m0 - W * s); oy = m0 + rng.uniform(0, 1) * max(0, N - 2 * m0 - H * s)
    te, ti = (rng.uniform(.14, .32) if rng.random() < .75 else rng.uniform(.3, .5)), rng.uniform(.08, .18)   # thick stone or insulated walls too
    if rng.random() < .25: ti = te
    paper = int(rng.uniform(225, 256)); ink = int(rng.uniform(0, 90)); thin = int(rng.uniform(ink, 150))
    if cad: ink = int(rng.choice(LUMA)); thin = int(rng.choice(LUMA + [179, 179])); paper = 255 if rng.random() < .7 else paper
    im = np.full((N, N), paper, np.uint8)
    if rng.random() < .3:                               # coloured or tiled rooms
        for r in rooms:
            a, b = (int(ox + r[0] * s), int(oy + r[1] * s)), (int(ox + r[2] * s), int(oy + r[3] * s))
            if rng.random() < .7: cv2.rectangle(im, a, b, int(rng.uniform(170, 254)), -1)
            if rng.random() < .3:
                g = max(8, int(rng.uniform(.2, .6) * s)); c = int(rng.uniform(150, 220))
                for x in range(a[0], b[0], g): cv2.line(im, (x, a[1]), (x, b[1]), c, 1)
                for y in range(a[1], b[1], g): cv2.line(im, (a[0], y), (b[0], y), c, 1)
    if rng.random() < .1:
        g = int(rng.uniform(30, 120))
        im[::g] = np.minimum(im[::g], 205); im[:, ::g] = np.minimum(im[:, ::g], 205)

    wall = np.zeros((N, N), np.uint8); lab = np.zeros((N, N), np.uint8)

    def rect(vert, p, lo, hi, t):
        a, b = (p - t / 2, lo), (p + t / 2, hi)
        if not vert: a, b = (lo, p - t / 2), (hi, p + t / 2)
        return (round(ox + a[0] * s), round(oy + a[1] * s)), (round(ox + b[0] * s) - 1, round(oy + b[1] * s) - 1)

    parent = list(range(len(rooms)))
    def find(x):
        while parent[x] != x: x = parent[x]
        return x
    ops = []                                            # doors and windows
    for k in rng.permutation(len(inner)):
        vert, p, lo, hi, i, j = inner[k]
        if hi - lo > 1.6 and rng.random() < .08:        # open-plan: no wall at all
            parent[find(i)] = find(j); continue
        cv2.rectangle(wall, *rect(vert, p, lo - ti / 2, hi + ti / 2, ti), 255, -1)
        if hi - lo > 1.05 and (find(i) != find(j) or rng.random() < .12):
            parent[find(i)] = find(j)
            w = min(rng.uniform(.65, 1.05), hi - lo - .25)
            if hi - lo > 2.6 and rng.random() < .12: w = rng.uniform(1.3, 2.2)
            e = .1 + ti / 2
            q = lo + e + rng.random() * (hi - lo - 2 * e - w) if hi - lo > w + 2 * e else (lo + hi - w) / 2
            if rng.random() < .55: q = (lo + e) if rng.random() < .5 else max(lo + .05, hi - e - w)
            ops.append((2, vert, p, q, q + w, ti))
    for vert, p, lo, hi, i, _ in outer:
        cv2.rectangle(wall, *rect(vert, p, lo - te / 2, hi + te / 2, te), 255, -1)
    if plan is not None:                                # a real layout: its own walls, doors and windows
        te = ti = plan["t"]
        for w in plan["wall"]: cv2.fillPoly(wall, [np.round(c * s + (ox, oy)).astype(np.int32) for c in w], 255)
        ops = [o[:6] for o in plan["ops"]]
    ent = rng.integers(max(1, len(outer)))
    for k, (vert, p, lo, hi, i, _) in enumerate(outer):
        L = hi - lo
        if k == ent and L > 1.4:
            w = rng.uniform(.9, 1.1); q = lo + .15 + rng.random() * (L - .3 - w); ops.append((2, vert, p, q, q + w, te))
        elif L > 1.1 and rng.random() < .68:
            w = min(rng.uniform(.6, 2.4), L - .4); q = lo + .2 + rng.random() * max(0, L - .4 - w); ops.append((3, vert, p, q, q + w, te))
    if rng.random() < .15:                              # columns
        for r in rooms[:4]:
            c = rng.uniform(.25, .45)
            cv2.rectangle(wall, (int(ox + (r[0] - c / 2) * s), int(oy + (r[1] - c / 2) * s)), (int(ox + (r[0] + c / 2) * s), int(oy + (r[1] + c / 2) * s)), 255, -1)
    for cls, vert, p, a, b, t in ops:
        cv2.rectangle(wall, *rect(vert, p, a, b, max(t, te if cls == 3 else ti) + .02), 0, -1)
    if rng.random() < .15:                              # chimney breasts, shafts and thick solid corners
        for r in rooms[:rng.integers(1, 4)]:
            w, h = rng.uniform(.4, 1.6), rng.uniform(.3, .7); w, h = (w, h) if rng.random() < .5 else (h, w)
            x = r[0] if rng.random() < .5 else r[2] - w; y = r[1] if rng.random() < .5 else r[3] - h
            if w < (r[2] - r[0]) * .5 and h < (r[3] - r[1]) * .5: cv2.rectangle(wall, (int(ox + x * s), int(oy + y * s)), (int(ox + (x + w) * s), int(oy + (y + h) * s)), 255, -1)
        for cls, vert, p, a, b, t in ops: cv2.rectangle(wall, *rect(vert, p, a, b, max(t, te if cls == 3 else ti) + .02), 0, -1)
    lab[wall > 0] = 1
    for cls, vert, p, a, b, t in ops: cv2.rectangle(lab, *rect(vert, p, a, b, t), cls, -1)

    if rng.random() < (.95 if work else .75):
        for r in rooms: furniture(im, rng, r, s, ox, oy, thin)

    for k, c in (plan or {}).get("fix", []):              # sinks, baths, counters and stairs where they really are
        if rng.random() < .85:
            P = np.round(c * s + (ox, oy)).astype(np.int32); cv2.polylines(im, [P], True, thin, int(rng.integers(1, 3)), cv2.LINE_AA)
            if k == "STAIRS":
                a, b = P.min(0), P.max(0); v = b[1] - a[1] > b[0] - a[0]; q = max(5, int(.27 * s))
                for t in range(a[1] if v else a[0], b[1] if v else b[0], q): cv2.line(im, (int(a[0]), t) if v else (t, int(a[1])), (int(b[0]), t) if v else (t, int(b[1])), thin, 1, cv2.LINE_AA)
            elif k in ("SINK", "TOILET", "BATHTUB", "SHOWER") and len(P) > 3: a, b = P.min(0), P.max(0); cv2.ellipse(im, (int((a[0] + b[0]) / 2), int((a[1] + b[1]) / 2)), (max(2, int((b[0] - a[0]) * .36)), max(2, int((b[1] - a[1]) * .36))), 0, 0, 360, thin, 1, cv2.LINE_AA)
    if cad: fittings(im, rng, rooms, s, ox, oy, N)

    style = rng.choice(["solid", "solid", "gray", "outline", "outline", "hatch"]) if not cad else rng.choice(["outline", "outline", "outline", "hatch", "gray"])
    lw = int(rng.integers(1, 5))
    im[wall > 0] = {"solid": ink, "gray": int(rng.uniform(90, 185)), "outline": paper, "hatch": paper}[style]
    if style == "hatch":
        g = int(rng.integers(6, 14)); yy, xx = np.nonzero(wall)
        k = (xx + yy) % g < 2; im[yy[k], xx[k]] = thin
    if style != "solid":
        cs, _ = cv2.findContours(wall, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(im, cs, -1, int(rng.uniform(ink, 150)) if work else ink, int(rng.integers(1, 4)) if work or cad else max(lw, 2), cv2.LINE_AA)
    if work:
        if rng.random() < .4:                           # thin partitions and thick shell drawn in different ways
            core = cv2.morphologyEx(wall, cv2.MORPH_OPEN, np.ones((max(3, int(.17 * s)),) * 2, np.uint8)) > 0
            if rng.random() < .5: im[core] = ink
            else: im[core] = paper; hatch(im, core, thin, int(rng.integers(5, 12)), rng.random() < .5); cs, _ = cv2.findContours(core.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(im, cs, -1, ink, 2, cv2.LINE_AA)
        office(im, rng, wall, rooms, s, ox, oy, W, H, ink, thin, N)

    dstyle, wstyle = rng.integers(5), rng.integers(5)
    dl = int(rng.integers(1, 4))
    for cls, vert, p, a, b, t in ops:
        A, B = rect(vert, p, a, b, t)
        if cls == 3:
            if wstyle != 4: cv2.rectangle(im, A, B, thin if wstyle % 2 else ink, dl, cv2.LINE_AA)
            n = [2, 3, 4, 2, 3][wstyle]
            for i in range(0 if wstyle == 4 else 1, n if wstyle != 4 else n + 1):
                f = i / n
                if vert: x = round(A[0] + (B[0] - A[0]) * f); cv2.line(im, (x, A[1]), (x, B[1]), ink, dl, cv2.LINE_AA)
                else: y = round(A[1] + (B[1] - A[1]) * f); cv2.line(im, (A[0], y), (B[0], y), ink, dl, cv2.LINE_AA)
        else:
            w = (b - a) * s; sg = 1 if rng.random() < .5 else -1; fl = rng.random() < .5
            if dstyle == 4 and rng.random() < .8: continue          # plain gap
            if b - a > 1.25:                                         # sliding / double door
                if rng.random() < .5:
                    mid = ((A[0] + B[0]) // 2, (A[1] + B[1]) // 2)
                    if vert: cv2.rectangle(im, (A[0], A[1]), (mid[0], mid[1]), thin, dl, cv2.LINE_AA); cv2.rectangle(im, mid, B, thin, dl, cv2.LINE_AA)
                    else: cv2.rectangle(im, A, (mid[0], mid[1]), thin, dl, cv2.LINE_AA); cv2.rectangle(im, mid, B, thin, dl, cv2.LINE_AA)
                    continue
                half = [(a, 1, w / 2), (b, -1, w / 2)]
            else: half = [(b, -1, w) if fl else (a, 1, w)]
            for h, dr, R in half:
                pp = p * s + sg * t * s / 2 * (rng.random() < .7)
                c = (int(ox + pp), int(oy + h * s)) if vert else (int(ox + h * s), int(oy + pp))
                tip = (int(c[0] + sg * R), c[1]) if vert else (c[0], int(c[1] + sg * R))
                if dstyle == 1: cv2.rectangle(im, c, (tip[0], tip[1] + 6) if vert else (tip[0] + 6, tip[1]), thin, dl, cv2.LINE_AA)
                else: cv2.line(im, c, tip, thin, dl + 1, cv2.LINE_AA)
                along = 90 if dr > 0 else 270
                if vert: a0, a1 = (0 if sg > 0 else 180), along
                else: a0, a1 = (90 if sg > 0 else 270), (0 if dr > 0 else 180)
                if abs(a1 - a0) > 180: a0, a1 = (a0 + 360, a1) if a0 < a1 else (a0, a1 + 360)
                cv2.ellipse(im, c, (int(R), int(R)), 0, a0, a1, thin, dl, cv2.LINE_AA)
            if rng.random() < .25: cv2.rectangle(im, A, B, thin, 1, cv2.LINE_AA)

    if rng.random() < .85:                              # names and sizes
        f = FONTS[rng.integers(len(FONTS))]; fs = rng.uniform(.4, .95) * (1.8 if f == cv2.FONT_HERSHEY_PLAIN else 1)
        for r in rooms:
            cx, cy = int(ox + (r[0] + r[2]) / 2 * s), int(oy + (r[1] + r[3]) / 2 * s)
            tx = NAMES[rng.integers(len(NAMES))] if plan is None else rng.choice(LABELS[plan["rooms"][rooms.index(r)][0]]); (tw, th), _ = cv2.getTextSize(tx, f, fs, 1)
            cv2.putText(im, tx, (cx - tw // 2, cy), f, fs, ink, int(rng.integers(1, 3)), cv2.LINE_AA)
            if rng.random() < .7:
                tx = f"{(r[2]-r[0])*3.28:.0f}'0\" x {(r[3]-r[1])*3.28:.0f}'6\""; (tw, th), _ = cv2.getTextSize(tx, f, fs * .8, 1)
                cv2.putText(im, tx, (cx - tw // 2, cy + int(th * 2)), f, fs * .8, ink, 1, cv2.LINE_AA)
    if rng.random() < .4:
        dims(im, rng, int(ox), int(ox + W * s), max(12, int(oy - rng.uniform(20, 50))), False, thin, f"{W:.2f}")
        dims(im, rng, int(oy), int(oy + H * s), max(12, int(ox - rng.uniform(20, 50))), True, thin, f"{H:.2f}")
    if rng.random() < .25: cv2.putText(im, "TYPICAL FLOOR PLAN", (int(rng.uniform(0, N / 2)), N - 14), FONTS[0], rng.uniform(.6, 1.4), ink, 2, cv2.LINE_AA)
    if rng.random() < .12:
        c = (int(rng.uniform(40, N - 40)), int(rng.uniform(20, 60))); cv2.circle(im, c, 20, ink, 2, cv2.LINE_AA); cv2.line(im, c, (c[0], c[1] - 30), ink, 3)
    if rng.random() < .1: cv2.rectangle(im, (6, 6), (N - 7, N - 7), ink, int(rng.integers(1, 4)))   # page border

    if faint: k = rng.uniform(.25, .75); im = (255 - (255 - im.astype(np.float32)) * k).astype(np.uint8)
    if faint or rng.random() < .03: notes(im, rng, int(ox), int(oy), int(ox + W * s), int(oy + H * s), N)
    im = cv2.resize(im, (SIZE, SIZE), interpolation=cv2.INTER_AREA); lab = lab[::SS, ::SS]
    if not clean:
        if rng.random() < .42:                          # crooked scans, and tilted plans so angled walls are familiar
            tilt = rng.random() < .35
            M = cv2.getRotationMatrix2D((SIZE / 2, SIZE / 2), rng.uniform(-45, 45) if tilt else rng.uniform(-3, 3), rng.uniform(.72, .95) if tilt else 1)
            im = cv2.warpAffine(im, M, (SIZE, SIZE), borderValue=paper); lab = cv2.warpAffine(lab, M, (SIZE, SIZE), flags=cv2.INTER_NEAREST)
        if rng.random() < .3: im = cv2.GaussianBlur(im, (0, 0), rng.uniform(.4, 1.3))
        if rng.random() < .25: 
            q = rng.uniform(.4, .8); im = cv2.resize(cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA), (SIZE, SIZE))
        if rng.random() < .3:                           # uneven phone lighting
            g = cv2.resize(rng.uniform(.65, 1, (3, 3)).astype(np.float32), (SIZE, SIZE), interpolation=cv2.INTER_CUBIC); im = np.clip(im * g, 0, 255).astype(np.uint8)
        if rng.random() < .3: im = np.clip(im + rng.normal(0, rng.uniform(2, 11), im.shape), 0, 255).astype(np.uint8)
        if rng.random() < .3: im = cv2.imdecode(cv2.imencode(".jpg", im, [1, int(rng.uniform(25, 80))])[1], 0)
        if rng.random() < .04: im = 255 - im
    k = int(rng.integers(4)); im, lab = np.rot90(im, k), np.rot90(lab, k)
    if rng.random() < .5: im, lab = im[:, ::-1], lab[:, ::-1]
    return np.ascontiguousarray(im), np.ascontiguousarray(lab)


if __name__ == "__main__":
    import sys, time
    rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0); t = time.time()
    rows = []
    for _ in range(2):
        r = []
        for _ in range(4):
            R = __import__("pickle").load(open("resplan.pkl", "rb")) if not _ and not rows else R; a, l = render(rng, plan=R[rng.integers(len(R))] if rng.random() < .6 else None); c = cv2.cvtColor(a, cv2.COLOR_GRAY2BGR); o = c.copy()
            for i, col in ((1, (60, 60, 230)), (2, (60, 190, 60)), (3, (230, 140, 30))): o[l == i] = col
            r.append(np.vstack([c, o]))
        rows.append(np.hstack(r))
    print((time.time() - t) / 8, "s each"); cv2.imwrite("/tmp/plans.png", np.vstack(rows))
