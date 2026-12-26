"""Draws the sample 2BHK in ../samples (an invented flat). Sizes are metres."""
import json
from PIL import Image, ImageDraw, ImageFont
import glob
S, M, E, I = 120, 150, .23, .115; W, H = 10.4, 8.0
im = Image.new("L", (int(W * S) + 2 * M, int(H * S) + 2 * M), 255); d = ImageDraw.Draw(im); P = lambda x, y: (M + x * S, M + y * S)
F = ImageFont.load_default(26); f2 = ImageFont.load_default(20)
rooms = [("LIVING / DINING", 0, 0, 5.6, 4.6), ("KITCHEN", 5.6, 0, 8.2, 2.9), ("BALCONY", 8.2, 0, 10.4, 2.9), ("BEDROOM 1", 0, 4.6, 3.8, 8), ("TOILET", 3.8, 4.6, 5.6, 8), ("TOILET 2", 5.6, 4, 7.2, 8), ("BEDROOM 2", 7.2, 4, 10.4, 8)]
def wall(x0, y0, x1, y1, t): d.rectangle([P(min(x0, x1) - t / 2, min(y0, y1) - t / 2), P(max(x0, x1) + t / 2, max(y0, y1) + t / 2)], fill=25)
for a in [(0, 0, W, 0), (0, H, W, H), (0, 0, 0, H), (W, 0, W, H)]: wall(*a, E)
for a in [(5.6, 0, 5.6, 2.9), (5.6, 2.9, W, 2.9), (8.2, 0, 8.2, 2.9), (0, 4.6, 5.6, 4.6), (3.8, 4.6, 3.8, H), (5.6, 4, 5.6, H), (5.6, 4, W, 4), (7.2, 4, 7.2, H)]: wall(*a, I)
def door(x, y, w, vert, swing, hinge, t=I):  # gap + leaf + arc
    a, b = (P(x - t / 2 - .02, y), P(x + t / 2 + .02, y + w)) if vert else (P(x, y - t / 2 - .02), P(x + w, y + t / 2 + .02)); d.rectangle([a, b], fill=255)
    hx, hy = (x, y + (w if hinge else 0)) if vert else (x + (w if hinge else 0), y); tip = (hx + swing * w, hy) if vert else (hx, hy + swing * w); d.line([P(hx, hy), P(*tip)], fill=60, width=4)
    if vert: s, e = ((270, 360) if swing > 0 else (180, 270)) if hinge else ((0, 90) if swing > 0 else (90, 180))
    else: s, e = ((90, 180) if swing > 0 else (180, 270)) if hinge else ((0, 90) if swing > 0 else (270, 360))
    d.arc([P(hx - w, hy - w), P(hx + w, hy + w)], s, e, fill=90, width=2)
door(0, 2.9, 1.0, True, 1, 0, E); door(6.0, 2.9, .85, False, -1, 0); door(8.2, 1.7, .75, True, 1, 1); door(2.6, 4.6, .9, False, 1, 1); door(4.2, 4.6, .75, False, 1, 0); door(7.6, 4, .9, False, 1, 0); door(7.2, 5.6, .75, True, -1, 0)
def win(x, y, w, vert):
    a, b = (P(x - E / 2, y), P(x + E / 2, y + w)) if vert else (P(x, y - E / 2), P(x + w, y + E / 2)); d.rectangle([a, b], fill=255, outline=30, width=3)
    d.line([(P(x, y), P(x, y + w)) if vert else (P(x, y), P(x + w, y))][0], fill=30, width=2)
win(1.6, 0, 2.2, False); win(6.3, 0, 1.2, False); win(0, 5.6, 1.5, True); win(4.4, H, .6, False); win(6.1, H, .6, False); win(W, 5.2, 1.6, True); win(8.6, 0, 1.4, False)
for n, x0, y0, x1, y1 in rooms:
    cx, cy = P((x0 + x1) / 2, (y0 + y1) / 2); t = f"{(x1-x0-I)*3.2808:.1f}' x {(y1-y0-I)*3.2808:.1f}'"
    d.text((cx, cy - 16), n, font=F, fill=40, anchor="mm"); d.text((cx, cy + 16), t, font=f2, fill=70, anchor="mm")
y = 60; d.line([P(-E / 2, 0)[0], y, P(W + E / 2, 0)[0], y], fill=110, width=2); d.text((im.width / 2, y - 20), f"{W+E:.2f} m overall", font=f2, fill=70, anchor="mm")
im.save("../samples/sample-2bhk.png", optimize=False)
json.dump({"mpp_px": S, "overall": W + E, "rooms": {n: round((x1 - x0) * (y1 - y0), 2) for n, x0, y0, x1, y1 in rooms}}, open("../samples/sample-2bhk.json", "w"), indent=1)
