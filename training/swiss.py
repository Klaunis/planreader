"""Turns the open Swiss Dwellings collection into real layouts for training. Writes swiss.pkl.

Get swiss-dwellings-v3.0.0.zip from https://zenodo.org/records/7788422 (Archilyse AG, CC BY 4.0), unzip it, then
python3 swiss.py swiss-dwellings-v3.0.0/geometries.csv
"""
import collections, csv, math, pickle, sys, zlib
import numpy as np
from shapely import wkt, affinity
from shapely.ops import unary_union

KIND = {"ROOM": "bedroom", "BEDROOM": "bedroom", "BATHROOM": "bathroom", "KITCHEN": "kitchen", "KITCHEN_DINING": "kitchen", "LIVING_DINING": "living", "LIVING_ROOM": "living", "DINING": "living", "BALCONY": "balcony", "LOGGIA": "balcony", "TERRACE": "balcony", "WINTERGARTEN": "balcony", "STOREROOM": "storage", "CORRIDOR": "passage"}
polys = lambda g: [] if g.is_empty else [q for q in (g.geoms if hasattr(g, "geoms") else [g]) if q.geom_type == "Polygon" and q.area > 0]


def home(rows):
    walls, ops, areas, fix = [], [], [], []
    for r in rows:
        g = wkt.loads(r["geometry"]); t, s = r["entity_type"], r["entity_subtype"]
        if t == "separator" and s in ("WALL", "COLUMN"): walls.append(g)
        elif t == "opening": ops.append((3 if s == "WINDOW" else 2, s == "ENTRANCE_DOOR", g))
        elif t == "area" and s in KIND: areas.append((KIND[s], g))
        elif t == "feature": fix.append((s, g))
    if len(walls) < 6 or len(ops) < 3 or len(areas) < 3: return "small"
    h = collections.Counter()                           # turn the home square to the page
    for g in walls:
        for q in polys(g):
            c = np.asarray(q.exterior.coords); d = np.diff(c, axis=0); L = np.hypot(*d.T)
            for a, l in zip(np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 90, L): h[round(a * 2) / 2 % 90] += l
    a0 = h.most_common(1)[0][0]; R = lambda g: affinity.rotate(g, -a0, origin=(0, 0))
    W = unary_union([R(g).buffer(.004, join_style=2) for g in walls]); x0, y0, x1, y1 = W.bounds; w, hh = x1 - x0, y1 - y0
    if not (4 < w < 30 and 4 < hh < 30): return "size"
    T = lambda c: np.round((np.asarray(c)[:, :2] - [x0, y0]) * [1, -1] + [0, hh], 3).astype(np.float32)
    O = []
    for cls, ent, g in ops:
        for q in polys(R(g)):
            c = T(q.exterior.coords); a, b = c.min(0), c.max(0); dw, dh = b - a
            if q.area < .8 * dw * dh: return "slanted"
            v = bool(dh > dw); L = max(dw, dh); t = min(dw, dh)
            if L < .45 or t > .8 or L > 7: continue
            O.append((cls, v, float((a[0] + b[0]) / 2 if v else (a[1] + b[1]) / 2), float(a[1] if v else a[0]), float(b[1] if v else b[0]), float(t), ent))
    if len(O) < 3: return "openings"
    rooms = []
    for k, g in areas:
        for q in polys(R(g)):
            if q.area > .6: c = T(q.exterior.coords); rooms.append((k, [float(v) for v in (*c.min(0), *c.max(0))], round(q.area, 2), c))
    F = [(s, T(q.exterior.coords)) for s, g in fix for q in polys(R(g))]
    wall = [[T(q.exterior.coords)] + [T(i.coords) for i in q.interiors] for q in polys(W)]
    return dict(W=float(w), H=float(hh), wall=wall, ops=O, rooms=rooms, fix=F, t=float(np.median([o[5] for o in O])), area=float(sum(r[2] for r in rooms)))


if __name__ == "__main__":
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else 12000; out, st, seen, per = [], collections.Counter(), set(), collections.Counter()
    def groups():
        cur, buf = None, collections.defaultdict(list)
        with open(sys.argv[1]) as f:
            for r in csv.DictReader(f):
                if r["floor_id"] != cur: yield from buf.items(); buf.clear(); cur = r["floor_id"]
                if r["apartment_id"] and r["unit_usage"] == "RESIDENTIAL": buf[(r["building_id"], r["apartment_id"])].append(r)
        yield from buf.items()
    for (b, a), rows in groups():
        if per[b] >= 6: st["enough from this building"] += 1; continue
        d = home(rows)
        if isinstance(d, str): st[d] += 1; continue
        key = (len(d["ops"]), round(d["W"], 1), round(d["H"], 1), len(d["rooms"])); alt = (key[0], key[2], key[1], key[3])
        if (b, *key) in seen or (b, *alt) in seen: st["same as another"] += 1; continue
        seen.add((b, *key)); per[b] += 1; z = zlib.crc32(b.encode()) % 10      # whole buildings go to one side, so tests stay fair
        d.update(id=a, split="test" if z == 0 else "val" if z == 1 else "train"); out.append(d)
    pickle.dump(out, open("swiss.pkl", "wb")); print(len(out), dict(collections.Counter(d["split"] for d in out)), dict(st))
