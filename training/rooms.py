"""Photographs furnished rooms of the built-in homes all the way round, with the true walls written down. Needs playwright.
python rooms.py OUTDIR COUNT [SEED]"""
import base64, json, os, sys, time
from playwright.sync_api import sync_playwright
OUT, N, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1; os.makedirs(OUT, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__))
JS = """async ([seed]) => { let s = seed; const rnd = (a = 0, b = 1) => a + (b - a) * ((s = (s * 48271) % 2147483647) / 2147483647), pick = (l) => l[Math.floor(rnd() * l.length)], P = __pr, V = P.view, f = P.doc.floors[0], hex = () => '#' + [0, 1, 2].map(() => Math.floor(rnd(40, 250)).toString(16).padStart(2, '0')).join('');
  const A0 = P.A; f.h = rnd(2.55, 3.3); for (const r of A0.rooms) { let t = f.tags.find((t) => A0.room(t.x, t.y) === r.k); if (!t) f.tags.push((t = { x: r.mx, y: r.my, name: r.name, type: r.type })); t.floor = pick(['marble', 'oak', 'walnut', 'tile', 'stone', 'terra', 'check', 'concrete', 'carpet']); t.paint = rnd() < .55 ? pick(['#f4f1ea', '#ffffff', '#e6dfd1', '#d9c7ae', '#c9d5cd', '#cfdbe4', '#e8cfc6']) : hex(); }
  for (const i of f.items) { if (rnd() < .6) i.c = hex(); if (rnd() < .3) { const c = P.colourable(i); i.p = Object.fromEntries(c.filter(() => rnd() < .5).map((k) => [k, hex()])); } } P.redraw(); await new Promise((r) => setTimeout(r, 60));
  const A = P.A, out = []; V.quality(rnd() < .5 ? 'medium' : 'low'); V.light({ month: Math.floor(rnd(0, 12)), hour: rnd() < .25 ? 21 : rnd(7, 18), lat: 22, north: rnd(0, 360), lamp: 'warm', out: pick(['garden', 'city', 'hills', 'sea']) });
  for (const r of A.rooms) { if (r.area < 3 || /Balcony|shaft|Parking/i.test(r.type)) continue; for (let n = 0; n < (r.area > 9 ? 2 : 1); n++) { let x, y, ok = false; for (let t = 0; t < 40 && !ok; t++) { x = r.mx + rnd(-.32, .32) * r.w; y = r.my + rnd(-.32, .32) * r.h; ok = A.room(x, y) === r.k && V.gap(x, y, .4) > .35 && !f.items.some((i) => i.h > 1 && !/art|down|pend|scon/.test(i.k) && Math.hypot(i.x - x, i.y - y) < Math.max(i.w, i.d) / 2 + .15); } if (!ok) continue;
    const h = rnd(1.2, 1.7); V.enter(r.k, []); V.c.position.set(x, V.base + h, y); V.yaw = 0; V.c.updateMatrixWorld(); const cv = V.pano(1024), c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(cv, 0, 0, 512, 256);
    const D = []; for (let k = 0; k < 256; k++) { const a = ((k + .5) / 256 - .5) * 2 * Math.PI; let d = .1; const dx = Math.sin(a), dy = -Math.cos(a); while (d < 14 && A.room(x + dx * d, y + dy * d) === r.k) d += .012; D.push(+d.toFixed(3)); } out.push({ img: c.toDataURL('image/jpeg', .85), d: D, h: +h.toFixed(3), H: f.h, type: r.type }); } } return out; }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader"]); n = 0; k = SEED * 1000; L = []; t = time.time()
    while n < N:
        k += 1; pg = b.new_page(viewport={"width": 700, "height": 500}); pg.goto("file://" + HERE + "/../index.html"); pg.locator("[data-home]").nth(k * 7 % 23).click(); pg.wait_for_timeout(500); pg.click('[data-show="3d"]'); pg.wait_for_timeout(200)
        try:
            if k % 6: pg.evaluate("document.querySelector('.steps [data-do=st-furn]').click()"); pg.wait_for_timeout(700)
            if k % 3: pg.evaluate("document.querySelector('.steps [data-do=st-lights]')?.click()"); pg.wait_for_timeout(100)
            pg.evaluate("()=>new Promise(r=>{const t=setInterval(()=>{if(__pr.view){clearInterval(t);r()}},100)})"); pg.wait_for_timeout(500)
            for r in pg.evaluate(JS, [k * 7919 + 13]):
                open(f"{OUT}/{SEED}_{n:05d}.jpg", "wb").write(base64.b64decode(r.pop("img").split(",")[1])); r["f"] = f"{SEED}_{n:05d}.jpg"; r["home"] = k * 7 % 23; L.append(r); n += 1
        except Exception as e: print("skip", k, str(e)[:120], flush=True)
        pg.close(); json.dump(L, open(f"{OUT}/{SEED}.json", "w"))
        if k % 10 == 0: print(n, round(time.time() - t), "s", flush=True)
    b.close()
