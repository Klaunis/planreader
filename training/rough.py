"""Draws rough plans the way people do by hand: wobbly pen or pencil lines on plain, ruled or graph paper, photographed at an angle.
Only the drawing is made up. The layouts come from rough.json (node rough.mjs) and from plangen.layout.
Handwriting fonts (all OFL): put .ttf files in a folder and set ROUGH_FONTS. render(rng) -> gray image, labels, like plangen.render.
"""
import glob, json, os
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from plangen import layout
from symbols import KIND, OF, symbol, vary
SIZE, SS = 512, 2; HERE = os.path.dirname(os.path.abspath(__file__)); L_ = None; F_ = sorted(glob.glob(os.environ.get("ROUGH_FONTS", "fonts") + "/*.ttf"))
SAY = {"Living room": ["Hall", "Living", "LIVING RM", "drawing room", "hall"], "Bedroom": ["Bed", "BEDROOM", "Bed 1", "M. Bed", "bed room", "B2", "Guest"], "Kitchen": ["Kitchen", "KIT", "kitchen", "Kit."], "Toilet": ["WC", "Bath", "Toilet", "T", "bath"], "Balcony": ["Balcony", "BALC", "bal"], "Pooja": ["Pooja", "puja"], "Dining": ["Dining", "dining"], "Store": ["store", "Store"], "Utility": ["wash", "Utility"], "Stairs": ["stairs", "UP"], "Parking": ["parking", "car"]}


def data(split):
    global L_
    if L_ is None: L_ = json.load(open(HERE + "/rough.json"))
    return [p for p in L_ if p["test"] == (split == "test")]


def invented(rng):
    while True:
        W, H, rooms, inner, outer = layout(rng)
        if len(rooms) < 14: break
    segs, ops = [], []
    for vert, p, lo, hi, *_ in list(inner) + list(outer):
        i = len(segs); segs.append([p, lo, p, hi] if vert else [lo, p, hi, p]); L = hi - lo; out = i >= len(inner)
        if L < 1.1 or rng.random() < .25: continue
        w = min(rng.uniform(.7, 1.1) if not out else rng.uniform(.8, 2), L - .3); a = .12 + rng.random() * (L - .24 - w); ops.append([i, a / L, (a + w) / L, 3 if out and rng.random() < .85 else 2])
    return dict(segs=segs, ops=ops, rooms=[[(r[0] + r[2]) / 2, (r[1] + r[3]) / 2, rng.choice(list(SAY))] for r in rooms])


def survey(rng, p):
    """Turns a layout into the kind of sheet people make when they measure a home: open sides, slanted bays, stubs."""
    S, by = [list(map(float, g)) for g in p["segs"]], {}
    for i, a, b, k in p["ops"]: by.setdefault(i, []).append((a, b, k))
    P = np.array(S).reshape(-1, 2); lo, hi = P.min(0), P.max(0); segs, ops, dots, slants = [], [], [], 0
    def add(g, O=()): segs.append(g); ops.extend([len(segs) - 1, a, b, k] for a, b, k in O)
    for i, g in enumerate(S):
        A, B = np.array(g[:2]), np.array(g[2:]); L = np.hypot(*(B - A)); v = abs(g[0] - g[2]) < 1e-6; c = g[0] if v else g[1]; w = 0 if v else 1; out = min(abs(c - lo[w]), abs(c - hi[w])) < .12; O = by.get(i, [])
        if out and L > 2.4 and slants < 3 and rng.random() < .3 and (v or abs(g[1] - g[3]) < 1e-6):
            slants += 1; sg = -1 if abs(c - lo[w]) < .12 else 1; b = rng.uniform(.45, 1.0); a0 = rng.uniform(.05, .3) * L; a1 = L - rng.uniform(.05, .3) * L; d = (B - A) / L; n = np.zeros(2); n[w] = sg; q = min(b, (a1 - a0) * .35) * rng.uniform(.8, 1.4); q = min(q, (a1 - a0) * .4)
            X = [A, A + d * a0, A + d * (a0 + q) + n * b, A + d * (a1 - q) + n * b, A + d * a1, B]
            for j, (u, z) in enumerate(zip(X, X[1:])): add([*u, *z], [(.2, .8, 3)] if j == 2 or (j in (1, 3) and rng.random() < .6) else [])
        elif not out and L > 1.2 and rng.random() < .3:
            a, b = (rng.uniform(.0, .3), rng.uniform(.7, 1.0)) if rng.random() < .7 else (0, 1)
            if a * L > .25: add([*A, *(A + (B - A) * a)])
            if (1 - b) * L > .25: add([*(A + (B - A) * b), *B])
            dots.append([*(A + (B - A) * a), *(A + (B - A) * b)])
        else: add(g, O)
    return dict(segs=segs, ops=ops, rooms=p["rooms"], dots=dots)


def render(rng, split="train", plan=None, busy=None):
    N = SIZE * SS; p = plan or (invented(rng) if split != "test" and rng.random() < .3 else (lambda D: D[rng.integers(len(D))])(data(split))); busy = (rng.random() < .55 and split != "test") if busy is None else busy; p = survey(rng, p) if busy else p; S = np.array(p["segs"], float); lo, hi = S.reshape(-1, 2).min(0), S.reshape(-1, 2).max(0)
    fill = rng.uniform(.55, .9); s = fill * N / max(hi - lo); off = (N - (hi - lo) * s) * rng.uniform(.25, .75, 2)
    # nobody draws to scale: whole columns and rows drift, and corners miss a little
    kx, ky = [np.sort(np.r_[0, rng.uniform(0, 1, 3), 1]) for _ in range(2)]; amp = rng.uniform(0, .05); vx, vy = kx + np.r_[0, rng.normal(0, amp, 3), 0], ky + np.r_[0, rng.normal(0, amp, 3), 0]; ph = rng.uniform(0, 6.3, 4); wob = rng.uniform(0, .012) * N
    def T(q):
        q = (np.atleast_2d(q) - lo) / np.maximum(hi - lo, .01); x, y = np.interp(q[:, 0], kx, np.maximum.accumulate(vx)), np.interp(q[:, 1], ky, np.maximum.accumulate(vy)); X, Y = x * (hi - lo)[0] * s + off[0], y * (hi - lo)[1] * s + off[1]
        return np.stack([X + wob * np.sin(Y / N * 5 + ph[0]), Y + wob * np.sin(X / N * 5 + ph[1])], 1)
    paper = rng.uniform(205, 250); ink = rng.uniform(15, 90) if rng.random() < .75 else rng.uniform(90, 150); im = np.full((N, N), paper, np.float32); kind = rng.random()
    if kind < .22:                                       # ruled
        g = rng.uniform(26, 52); c = paper - rng.uniform(12, 60)
        for y in np.arange(rng.uniform(0, g), N, g): cv2.line(im, (0, int(y)), (N, int(y)), c, int(rng.integers(1, 3)), cv2.LINE_AA)
        if rng.random() < .6: x = int(rng.uniform(.05, .2) * N); cv2.line(im, (x, 0), (x, N), c, 2, cv2.LINE_AA)
    elif kind < .5:                                      # graph paper
        g = rng.uniform(16, 44); c = paper - rng.uniform(10, 55); o = rng.uniform(0, g, 2)
        for k, v in enumerate(np.arange(0, N, g)):
            t = 2 if k % 5 == 0 and g < 26 else 1; cv2.line(im, (0, int(v + o[0])), (N, int(v + o[0])), c, t, cv2.LINE_AA); cv2.line(im, (int(v + o[1]), 0), (int(v + o[1]), N), c, t, cv2.LINE_AA)
    tidy = "items" in p and rng.random() < .45             # drawn on a computer, not by hand
    if tidy: wob = 0; vx, vy = kx, ky; paper = 255; ink = rng.uniform(0, 110); im = np.full((N, N), paper, np.float32)
    lab = np.zeros((N, N), np.uint8); fur = np.zeros((N, N), np.uint8); base = rng.uniform(2, 7) * (1.4 if rng.random() < .15 else 1); shake = rng.uniform(.3, 2.2) * (not tidy)
    def stroke(a, b, w=None, c=None, over=True):
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a))
        if L < 2: return
        w = w or base; d = (b - a) / L; n = np.array([-d[1], d[0]])
        for _ in range(1 if rng.random() < .75 else int(rng.integers(2, 4))):
            e = rng.normal(0, 5, 2) if over and not tidy else (0, 0); p0, p1 = a - d * e[0], b + d * e[1]; k = max(3, int(L / 28)); t = np.linspace(0, 1, k); z = np.cumsum(rng.normal(0, shake, k)) * .5; z -= np.linspace(z[0], z[-1], k); z += rng.normal(0, shake * .7); P = p0 + np.outer(t, p1 - p0) + np.outer(z, n); q = (c or ink) + rng.normal(0, 10)
            for u, v in zip(P, P[1:]): cv2.line(im, tuple(np.int32(u * 8)), tuple(np.int32(v * 8)), max(0, q + rng.normal(0, 6)), max(1, int(round(w + rng.normal(0, .5)))), cv2.LINE_AA, 3)
    style = rng.choice(["one", "two", "two", "two", "mix", "mix"] if busy else ["one", "one", "one", "two", "thick"]); base = rng.uniform(2, 3.6) if busy else base; tw = (rng.uniform(.1, .2) if style != "two" else rng.uniform(.16, .32)) * s; tw = rng.uniform(.16, .42) * s if style == "mix" else tw; tl = max(9, tw if style != "one" else 10); by = {}
    for i, a, b, k in p["ops"]: by.setdefault(i, []).append((a, b, k))
    draw, words = [], []
    for i, g in enumerate(S):
        A, B = g[:2], g[2:]; at = lambda t: T(A + (B - A) * t)[0]; ops = sorted(by.get(i, [])); cuts, t = [], 0
        for a, b, k in ops:
            if a > t: cuts.append((t, a, 1))
            cuts.append((a, b, k)); t = max(t, b)
        if t < 1: cuts.append((t, 1, 1))
        for a, b, k in cuts:
            P, Q = at(a), at(b); steps = [at(v) for v in np.linspace(a, b, 5)]
            for u, v in zip(steps, steps[1:]): cv2.line(lab, tuple(np.int32(np.round(u))), tuple(np.int32(np.round(v))), int(k), int(round(tl)), cv2.LINE_8) if k == 1 else draw.append((u, v, k))
            d = Q - P; L = np.hypot(*d) + 1e-6; n = np.array([-d[1], d[0]]) / L
            if k == 1:
                if style == "one" or (style == "mix" and rng.random() < .35): stroke(P, Q)
                elif style in ("two", "mix"):
                    stroke(P + n * tw / 2, Q + n * tw / 2); stroke(P - n * tw / 2, Q - n * tw / 2)
                    for z in (P, Q):
                        if rng.random() < .35: stroke(z + n * tw / 2, z - n * tw / 2, over=False)
                else: stroke(P, Q, tw)
            elif k == 3:
                w = max(tw, 9); m = rng.integers(5)
                if m == 0: stroke(P + n * w / 2, Q + n * w / 2, base * .7); stroke(P - n * w / 2, Q - n * w / 2, base * .7)
                elif m == 1: [stroke(P + n * w * e, Q + n * w * e, base * .6) for e in (-.55, 0, .55)]
                elif m == 2: [stroke(x, y, base * .7, over=False) for x, y in ((P - n * w * .7, Q - n * w * .7), (Q - n * w * .7, Q + n * w * .7), (Q + n * w * .7, P + n * w * .7), (P + n * w * .7, P - n * w * .7))]; stroke(P, Q, base * .5)
                elif m == 3: stroke(P, Q, base * .8); stroke(P - n * w, P + n * w, base * .8, over=False); stroke(Q - n * w, Q + n * w, base * .8, over=False); stroke(P + n * w * .5, Q + n * w * .5, base * .6)
                else: stroke(P, Q, base * .6); mid = (P + Q) / 2 + n * 26; words.append((mid, "W"))
            else:
                m = rng.random(); sg = rng.choice([-1, 1]); h, e = (P, Q) if rng.random() < .5 else (Q, P)
                if m < .62:
                    leaf = h + n * sg * L * rng.uniform(.8, 1.05); stroke(h, leaf, base * .7, over=False); th = np.linspace(0, np.pi / 2, 9); arc = [h + (e - h) * np.sin(v) + (leaf - h) * np.cos(v) for v in th]; [stroke(u, v, base * .5, over=False) for u, v in zip(arc, arc[1:])]
                elif m < .78: stroke(h, h + (e - h) * .7 + n * sg * L * .7, base * .7, over=False)
                elif m < .86: words.append(((P + Q) / 2 + n * 20, "D"))
    for u, v, k in draw: cv2.line(lab, tuple(np.int32(np.round(u))), tuple(np.int32(np.round(v))), int(k), int(round(tl)), cv2.LINE_8)
    if "items" in p:                                      # furniture, and where each piece stands
        th = base * rng.uniform(.4, .75) if not tidy else rng.uniform(1.2, 2.6); ci = ink if rng.random() < .7 else min(190, ink + rng.uniform(20, 90)); only = rng.random() < .1
        for k, x, y, w, d, r in ([] if only else vary(rng, p["items"])):
            c = OF[k]; a = np.radians(r); M = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); Z = lambda q: T((np.asarray(q, float) - (w / 2, d / 2)) @ M + (x, y)); q = Z([(0, 0), (w, 0), (w, d), (0, d)])
            if c == "sofa" and d > 1.3: q = Z([(0, 0), (w, 0), (w, .85), (.85, .85), (.85, d), (0, d)])
            cv2.fillPoly(fur, [np.int32(np.round(q))], KIND.index(c))
            for L in symbol(rng, c, w, d, k):
                L = Z(L); [stroke(u, v, th, ci, over=False) for u, v in zip(L, L[1:]) ] if len(L) < 7 else cv2.polylines(im, [np.int32(L + rng.normal(0, shake * .5, L.shape))], False, float(ci), max(1, int(round(th))), cv2.LINE_AA)
    elif rng.random() < .35:                                # a bed, a table, a counter
        for r in p["rooms"]:
            if rng.random() < .5: continue
            c = T(r[:2])[0] + rng.normal(0, 14, 2); w, h = rng.uniform(.3, .95, 2) * s; q = [c + (x * w, y * h) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            if rng.random() < .75: [stroke(a, b, base * .6, over=False) for a, b in zip(q, q[1:] + q[:1])]
            else: cv2.ellipse(im, tuple(np.int32(c)), (int(w), int(h)), 0, 0, 360, ink, 2, cv2.LINE_AA)
    if rng.random() < .3:                                 # size lines around the outside
        a, b = T(lo)[0], T(hi)[0]; g = rng.uniform(28, 80)
        for u, v in (((a[0], a[1] - g), (b[0], a[1] - g)), ((a[0] - g, a[1]), (a[0] - g, b[1]))):
            if rng.random() < .75:
                stroke(u, v, base * .55); d = 12
                for q in (u, v): stroke((q[0] - d, q[1] + d), (q[0] + d, q[1] - d), base * .6, over=False)
                words.append(((np.array(u) + v) / 2 - (20, 30), str(rng.choice(["4800", "32'", "25 ft", "7.2m", "30'0\""]))))
    turned = []
    if busy:
        d8 = lambda: "".join(rng.choice([f"{rng.integers(8, 190)}", f"{rng.integers(8, 190)}\"", f"{rng.integers(10, 150)}\u00bd\"", f"{rng.integers(2, 20)}'{rng.integers(0, 12)}\"", f"{rng.uniform(.4, 6):.2f}", f"{rng.integers(30, 600) * 10}"], 1))
        def dim(P, Q, g):                                 # |--- 124" ---|
            P, Q = np.array(P, float), np.array(Q, float); d = Q - P; L = np.hypot(*d)
            if L < 34: return
            d /= L; n = np.array([-d[1], d[0]]); P, Q = P + n * g, Q + n * g; t = rng.uniform(5, 14); gap = min(L * .3, rng.uniform(16, 40)) * (rng.random() < .75); m = (P + Q) / 2
            stroke(P, m - d * gap, base * .8, over=False); stroke(m + d * gap, Q, base * .8, over=False)
            for z in (P, Q): stroke(z - n * t, z + n * t, base * .8, over=False)
            turned.append((m + n * (0 if gap else rng.choice([-20, 20])), d8(), -np.degrees(np.arctan2(d[1], d[0])) + (180 if rng.random() < .25 else 0)))
        dense = rng.uniform(.25, .95)
        for g in S:
            if rng.random() > dense: continue
            A, B = np.array(g[:2]), np.array(g[2:]); a, b = (0, 1) if rng.random() < .7 else np.sort(rng.uniform(0, 1, 2)); dim(T(A + (B - A) * a)[0], T(A + (B - A) * b)[0], rng.choice([-1, 1]) * (tw / 2 + rng.uniform(12, 46)))
        for g in p.get("dots", []):                       # an open side, dotted or left blank
            P, Q = T(g[:2])[0], T(g[2:])[0]; L = np.hypot(*(Q - P)); m = rng.random()
            if m < .75:
                for t in np.arange(0, L, rng.uniform(9, 22)): z = P + (Q - P) * t / max(L, 1); cv2.circle(im, tuple(np.int32(z)), 2, ink, -1, cv2.LINE_AA) if m < .4 else stroke(z, z + (Q - P) / max(L, 1) * 6, base * .8, over=False)
            if rng.random() < .5 and L > 40: turned.append(((P + Q) / 2, d8(), -np.degrees(np.arctan2(*(Q - P)[::-1]))))
        for r in p["rooms"]:
            c = T(r[:2])[0]; m = rng.random()
            if m < .16:                                   # stairs
                w, h, k = rng.uniform(.35, .6) * s, rng.uniform(.9, 1.7) * s, int(rng.integers(5, 12)); f = rng.random() < .5; Z = lambda x, y: c + ((y, x) if f else (x, y)); [stroke(Z(-w, y), Z(w, y), base * .8, over=False) for y in np.linspace(-h, h, k)]; stroke(Z(-w, -h), Z(-w, h), base * .8); stroke(Z(w, -h), Z(w, h), base * .8); stroke(Z(0, h * .8), Z(0, -h * .6), base * .8, over=False); [stroke(Z(0, -h * .6), Z(e * 12, -h * .6 + 14), base * .8, over=False) for e in (-1, 1)]
            elif m < .5:                                  # a labelled box: sink, closet, fireplace
                z = c + rng.normal(0, .5, 2) * s; w, h = rng.uniform(.2, .75, 2) * s; q = [z + (x * w, y * h) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [stroke(a, b, base * .8, over=False) for a, b in zip(q, q[1:] + q[:1])]; turned.append((z, str(rng.choice(["sink", "closet", "fireplace", "powder rm", "ac", "fridge", "shoe", "loft"])), float(rng.choice([0, 0, 90, rng.uniform(-60, 60)]))))
        for _ in range(int(rng.integers(0, 3))):
            a = rng.uniform(.08, .92, 2) * N; b = a + rng.normal(0, 70, 2); stroke(a, b, base * .8, over=False); e = (a - b) / (np.hypot(*(a - b)) + 1); [stroke(b, b + 14 * (e @ np.array([[np.cos(z), -np.sin(z)], [np.sin(z), np.cos(z)]])), base * .8, over=False) for z in (-.5, .5)]
            if rng.random() < .5: o = a + rng.normal(0, 20, 2); [stroke(o + rng.normal(0, 14, 2), o + rng.normal(0, 14, 2), base, over=False) for _ in range(9)]
    if (words or turned or rng.random() < .85) and F_:                         # names and sizes in handwriting
        pic = Image.fromarray(np.uint8(np.clip(im, 0, 255))); d = ImageDraw.Draw(pic); f = ImageFont.truetype(F_[rng.integers(len(F_))], int(rng.uniform(22, 52))); sizes = rng.random() < .7
        for x, y, k in p["rooms"]:
            if rng.random() < .1: continue
            c = T([x, y])[0]; t = str(rng.choice(SAY.get(k, ["room", "store"]))); w = d.textlength(t, font=f); d.text((c[0] - w / 2 + rng.normal(0, 8), c[1] - f.size), t, fill=int(ink), font=f)
            if sizes: a, b = rng.integers(5, 17, 2); z = str(rng.choice([f"{a}x{b}", f"{a}' x {b}'", f"{a}'6\" x {b}'"])); w = d.textlength(z, font=f); d.text((c[0] - w / 2, c[1]), z, fill=int(ink), font=f)
        for c, t in words: d.text(tuple(c), t, fill=int(ink), font=f)
        ft = ImageFont.truetype(F_[rng.integers(len(F_))], int(rng.uniform(20, 38)))
        for c, t, a in turned:
            w = int(d.textlength(t, font=ft)) + 12; tile = Image.new("L", (w, int(ft.size * 1.6)), 0); ImageDraw.Draw(tile).text((6, 2), t, fill=255, font=ft); tile = tile.rotate(a + rng.normal(0, 5), expand=True, resample=Image.BILINEAR); pic.paste(int(ink), (int(c[0] - tile.width / 2), int(c[1] - tile.height / 2)), tile)
        for _ in range(int(rng.integers(0, 6))): v = rng.uniform(.04, .92, 2) * N; d.text(tuple(v), str(rng.choice(["10'", "12 ft", "3.5m", "N", "road side", "8'6\"", "garden"])), fill=int(ink), font=f)
        im = np.asarray(pic, np.float32).copy()
    if rng.random() < .25:                                # rubbed-out and stray lines
        for _ in range(int(rng.integers(1, 5))): a = rng.uniform(.1, .9, 2) * N; stroke(a, a + rng.normal(0, 90, 2), base * .7, paper - rng.uniform(15, 60))
    if rng.random() < .3: im = im + cv2.resize(rng.normal(0, 7, (N // 3, N // 3)).astype(np.float32), (N, N))
    page = None
    if rng.random() < (.6 if busy else .25):              # the sheet is narrower or shorter than the photo
        a, b = T(lo)[0] - 70, T(hi)[0] + 70; a, b = np.clip(np.minimum(a, b), 0, N), np.clip(np.maximum(a, b), 0, N); u = rng.uniform(0, 1, 4); page = np.array([a[0] * u[0], a[1] * u[1], b[0] + (N - b[0]) * u[2], b[1] + (N - b[1]) * u[3]]) / SS
    im = np.clip(im, 0, 255).astype(np.uint8); im = cv2.resize(im, (SIZE, SIZE), interpolation=cv2.INTER_AREA); lab = (lab + 4 * fur)[::SS, ::SS]; e = SIZE
    if not (tidy and page is None and rng.random() < .75) and (page is not None or rng.random() < .7):                                 # photographed: a tilted sheet on a table
        q = np.float32([[0, 0], [e, 0], [e, e], [0, e]]); j = rng.uniform(.0, .11) * e; to = q + rng.uniform(-j, j, (4, 2)).astype(np.float32); a = np.radians(rng.normal(0, 4)); c = e / 2; k = rng.uniform(.84, 1.0); to = np.float32((to - c) @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) * k + c); M = cv2.getPerspectiveTransform(q, to); table = float(rng.uniform(15, 200)); sheet = np.full((e, e), 255, np.uint8)
        if page is not None: sheet[:] = 0; sheet[int(page[1]):int(np.ceil(page[3])), int(page[0]):int(np.ceil(page[2]))] = 255
        m = cv2.warpPerspective(sheet, M, (e, e)) > 127; im = cv2.warpPerspective(im, M, (e, e), borderValue=paper)
        if page is not None or rng.random() < .6: wood = cv2.resize(rng.normal(table, rng.uniform(3, 30), (e, 9)).astype(np.float32), (e, e)); im = np.where(m, im, wood)
        if rng.random() < .2:                             # a clip or a hand holding the sheet
            u = rng.uniform(.2, .8) * e; h = rng.uniform(.04, .14) * e; w = rng.uniform(.08, .25) * e; cv2.rectangle(im := im.astype(np.float32).copy(), (int(u - w), int(e - h)), (int(u + w), e), float(rng.uniform(30, 190)), -1)
        lab = cv2.warpPerspective(lab, M, (e, e), flags=cv2.INTER_NEAREST)
        g = cv2.resize(rng.uniform(.5, 1, (3, 3)).astype(np.float32), (e, e), interpolation=cv2.INTER_CUBIC); im = np.clip(im * g, 0, 255)
        if rng.random() < .3: x = np.linspace(-1, 1, e); w = np.add.outer(x * rng.normal(), x * rng.normal()) + rng.normal(0, .5); im = im * (1 - rng.uniform(.15, .45) / (1 + np.exp(-w * rng.uniform(8, 40))))
    if rng.random() < .4: im = cv2.GaussianBlur(im.astype(np.float32), (0, 0), rng.uniform(.4, 1.3))
    im = np.clip(im + rng.normal(0, rng.uniform(0, 7), im.shape), 0, 255).astype(np.uint8)
    if rng.random() < .3: im = cv2.imdecode(cv2.imencode(".jpg", im, [1, int(rng.uniform(25, 80))])[1], 0)
    if rng.random() < .03: im = 255 - im
    k = int(rng.integers(4)); im, lab = np.rot90(im, k), np.rot90(lab, k); f = rng.random() < .15 and not plan
    return np.ascontiguousarray(im[:, ::-1] if f else im), np.ascontiguousarray(lab[:, ::-1] if f else lab)


if __name__ == "__main__":
    rng = np.random.default_rng(1); o = []
    import time; t = time.time()
    for _ in range(8): a, l = render(rng, busy=True); o.append(np.vstack([a, l * 80]))
    print((time.time() - t) / 8, "s each"); cv2.imwrite("/tmp/rough.png", cv2.resize(np.hstack(o), None, fx=.4, fy=.4, interpolation=cv2.INTER_AREA))
