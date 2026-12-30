// Turns the network's coloured pixels into rooms, walls, areas, furniture and quantities.
import { N } from "./nn.js";
export const FT = 0.3048, SQFT = 0.09290304;
export function parts(mask, min = 1) {                                         // connected pieces, 4-way
  const id = new Int32Array(N * N), list = [], st = new Int32Array(N * N);
  for (let i = 0; i < N * N; i++) if (mask[i] && !id[i]) {
    const k = list.length + 1, c = { k, n: 0, x0: N, y0: N, x1: -1, y1: -1, sx: 0, sy: 0, edge: false }; let sp = 0; st[sp++] = i; id[i] = k;
    while (sp) { const p = st[--sp], x = p % N, y = (p / N) | 0; c.n++; c.sx += x; c.sy += y; if (x < c.x0) c.x0 = x; if (x > c.x1) c.x1 = x; if (y < c.y0) c.y0 = y; if (y > c.y1) c.y1 = y; if (!x || !y || x === N - 1 || y === N - 1) c.edge = true;
      if (x && mask[p - 1] && !id[p - 1]) id[(st[sp++] = p - 1)] = k; if (x < N - 1 && mask[p + 1] && !id[p + 1]) id[(st[sp++] = p + 1)] = k; if (y && mask[p - N] && !id[p - N]) id[(st[sp++] = p - N)] = k; if (y < N - 1 && mask[p + N] && !id[p + N]) id[(st[sp++] = p + N)] = k; }
    list.push(c);
  }
  return { id, list: list.filter((c) => c.n >= min) };
}
function grow(mask, r) { let a = mask; for (const s of [1, N]) { const o = new Uint8Array(N * N); for (let i = 0; i < N * N; i++) if (a[i]) for (let d = -r; d <= r; d++) { const j = i + d * s; if (j >= 0 && j < N * N && (s === N || ((j / N) | 0) === ((i / N) | 0))) o[j] = 1; } a = o; } return a; }
export function clean(L) {                                                    // drops specks that touch nothing
  const o = Uint8Array.from(L), { id, list } = parts(L); const big = Math.max(0, ...list.map((c) => c.n)); const keep = new Set(list.filter((c) => c.n > big * 0.04 || Math.max(c.x1 - c.x0, c.y1 - c.y0) > 60).map((c) => c.k)); for (let i = 0; i < o.length; i++) if (o[i] && !keep.has(id[i])) o[i] = 0;
  return o;
}
export function wallWidth(L) { // typical wall thickness in pixels
  const h = new Uint32Array(64); for (let y = 0; y < N; y++) { let r = 0; for (let x = 0; x <= N; x++) { if (x < N && L[y * N + x] === 1) r++; else { if (r > 1 && r < 40) h[r]++; r = 0; } } } for (let x = 0; x < N; x++) { let r = 0; for (let y = 0; y <= N; y++) { if (y < N && L[y * N + x] === 1) r++; else { if (r > 1 && r < 40) h[r]++; r = 0; } } }
  let s = 0, t = 0; for (const v of h) t += v; for (let i = 0; i < 64; i++) if ((s += h[i]) >= t / 2) return Math.max(2, i); return 5;
}
export function rooms(L, gap = 3) {
  const bar = new Uint8Array(N * N); for (let i = 0; i < bar.length; i++) bar[i] = L[i] ? 1 : 0;
  const fat = grow(bar, gap), open = fat.map((v) => (v ? 0 : 1)), { id, list } = parts(open), own = new Int32Array(N * N), out = [], T = new Map();
  for (const c of list) { if (c.edge) T.set(c.k, -1); else if (c.n > 60) { out.push({ k: out.length + 1 }); T.set(c.k, out.length); } }
  let q = []; for (let i = 0; i < own.length; i++) { const t = T.get(id[i]); if (t) { own[i] = t; q.push(i); } }
  for (let s = 0; s < gap * 2 + 1; s++) { const nx = []; for (const p of q) { const x = p % N; for (const j of [x ? p - 1 : -1, x < N - 1 ? p + 1 : -1, p - N, p + N]) if (j >= 0 && j < N * N && !own[j] && !bar[j]) { own[j] = own[p]; nx.push(j); } } q = nx; }
  for (const r of out) Object.assign(r, { n: 0, x0: N, y0: N, x1: 0, y1: 0, edge: 0 }); let outside = 0;
  for (let i = 0; i < own.length; i++) { const r = out[own[i] - 1]; if (!r) { if (own[i] === -1) outside++; continue; } const x = i % N, y = (i / N) | 0; r.n++; if (x < r.x0) r.x0 = x; if (x > r.x1) r.x1 = x; if (y < r.y0) r.y0 = y; if (y > r.y1) r.y1 = y; if (own[i - 1] !== r.k) r.edge++; if (own[i + 1] !== r.k) r.edge++; if (own[i - N] !== r.k) r.edge++; if (own[i + N] !== r.k) r.edge++; }
  for (const r of out) { let best = -1; const cx = (r.x0 + r.x1) / 2, cy = (r.y0 + r.y1) / 2; for (let y = r.y0; y <= r.y1; y += 2) for (let x = r.x0; x <= r.x1; x += 2) if (own[y * N + x] === r.k) { const d = Math.min(run(own, x, y, 1, 0, r.k), run(own, x, y, -1, 0, r.k)), e = Math.min(run(own, x, y, 0, 1, r.k), run(own, x, y, 0, -1, r.k)), s = Math.min(d, 60) + Math.min(e, 40) - (Math.abs(x - cx) + Math.abs(y - cy)) * 0.05; if (s > best) { best = s; r.cx = x; r.cy = y; } } }
  return { own, list: out };
}
const run = (own, x, y, dx, dy, k) => { let n = 0; while (x >= 0 && y >= 0 && x < N && y < N && own[y * N + x] === k && n < 80) { x += dx; y += dy; n++; } return n; };
export function openings(L, ww) {
  const out = []; for (const cls of [2, 3]) { const { list } = parts(L.map((v) => (v === cls ? 1 : 0)), 8); for (const c of list) { const w = c.x1 - c.x0 + 1, h = c.y1 - c.y0 + 1, len = Math.max(w, h); if (len < 6 || len < ww * 1.2) continue; const vert = h > w || (h === w && L[(c.y0 - 2) * N + c.x0] === 1); out.push({ cls, vert, x0: c.x0, y0: c.y0, x1: c.x1 + 1, y1: c.y1 + 1, len }); } } return out;
}
// Straight walls become clean boxes; anything left over (columns, slanted bits) is kept as small boxes.
export function walls(L, ww, detail) {
  const m = L.map((v) => (v === 1 ? 1 : 0)), used = new Uint8Array(N * N), out = [], min = Math.max(7, Math.round(ww * 1.7));
  for (const vert of [false, true]) {
    const k = new Uint8Array(N * N), s = vert ? N : 1; for (let a = 0; a < N; a++) { let r = 0; for (let b = 0; b <= N; b++) { const i = vert ? b * N + a : a * N + b; if (b < N && m[i]) r++; else { if (r >= min) for (let j = 1; j <= r; j++) k[i - j * s] = 1; r = 0; } } }
    // Where walls of different thickness touch, peel them off one straight band at a time.
    const P = parts(k, min); for (const c of P.list) { const W = c.x1 - c.x0 + 1, H = c.y1 - c.y0 + 1, A = vert ? W : H, B = vert ? H : W, on = (a, b) => { const x = vert ? c.x0 + a : c.x0 + b, y = vert ? c.y0 + b : c.y0 + a, i = y * N + x; return P.id[i] === c.k && !gone.has(i); }, gone = new Set();
      for (let turn = 0; turn < 80; turn++) { const cnt = new Uint16Array(A); for (let a = 0; a < A; a++) for (let b = 0; b < B; b++) if (on(a, b)) cnt[a]++; let top = 0; for (let a = 1; a < A; a++) if (cnt[a] > cnt[top]) top = a; if (cnt[top] < min) break; let a0 = top, a1 = top; while (a0 && cnt[a0 - 1] > cnt[top] * 0.5) a0--; while (a1 < A - 1 && cnt[a1 + 1] > cnt[top] * 0.5) a1++; const th = a1 - a0 + 1; let run = 0;
        for (let b = 0; b <= B; b++) { let n = 0; if (b < B) for (let a = a0; a <= a1; a++) n += on(a, b) ? 1 : 0; if (b < B && n >= th * 0.5) run++; else { if (run >= min && run > th * 0.95) { const b0 = b - run; let q = 0; for (let a = a0; a <= a1; a++) for (let z = b0; z < b; z++) if (on(a, z)) q++; if (q < th * run * 0.8) { run = 0; continue; } const o = vert ? { x0: c.x0 + a0, x1: c.x0 + a1 + 1, y0: c.y0 + b0, y1: c.y0 + b } : { y0: c.y0 + a0, y1: c.y0 + a1 + 1, x0: c.x0 + b0, x1: c.x0 + b }; if (!(detail && th < ww * 0.5 && run < ww * 6)) out.push({ ...o, vert, th: q / run }); for (let y = o.y0; y < o.y1; y++) used.fill(1, y * N + o.x0, y * N + o.x1); } run = 0; } }
        for (let a = a0; a <= a1; a++) for (let b = 0; b < B; b++) { const x = vert ? c.x0 + a : c.x0 + b, y = vert ? c.y0 + b : c.y0 + a; if (P.id[y * N + x] === c.k) gone.add(y * N + x); } } }
  }
  const left = m.map((v, i) => (v && !used[i] ? 1 : 0)); if (detail) return { straight: out, left }; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) if (left[y * N + x]) { let w = 0; while (x + w < N && left[y * N + x + w]) w++; let h = 1; while (y + h < N) { let ok = true; for (let i = 0; i < w; i++) if (!left[(y + h) * N + x + i]) { ok = false; break; } if (!ok) break; h++; } for (let j = 0; j < h; j++) left.fill(0, (y + j) * N + x, (y + j) * N + x + w); if (w * h >= 6) out.push({ x0: x, y0: y, x1: x + w, y1: y + h }); }
  return out;
}
// First guess of the scale: an ordinary inside door is about 0.85 m wide.
export function guessScale(ops) { const d = ops.filter((o) => o.cls === 2).map((o) => o.len).sort((a, b) => a - b); return d.length ? 0.85 / d[d.length >> 1] : 0.022; }
export const TYPES = ["Living room", "Bedroom", "Kitchen", "Toilet", "Balcony", "Passage", "Dining", "Study", "Pooja", "Store", "Utility", "Servant room", "Stairs", "Parking", "Open shaft", "Other"];
// Places outside the living space: not carpet area, no ceiling work, no skirting.
export const OUTER = /^(Balcony|Parking|Open shaft)$/;
export function analyse(L, mpp, look = () => null) {
  const ww = wallWidth(L), R = rooms(L, Math.max(2, Math.round(ww * 0.45))), ops = openings(L, ww); const m = mpp || guessScale(ops);
  const list = R.list.map((r) => { const w = (r.x1 - r.x0 + 1) * m, h = (r.y1 - r.y0 + 1) * m; return { ...r, w, h, area: r.n * m * m, perim: r.edge * m * 0.98, key: `${Math.round(r.cx / 14)},${Math.round(r.cy / 14)}` }; }).filter((r) => r.area > 0.6).sort((a, b) => b.area - a.area);
  let beds = 0, baths = 0; let liv = false, kit = false; for (const r of list) { const tg = look(r, R.own); const thin = Math.max(r.w, r.h) / Math.min(r.w, r.h); r.type = tg?.type || (!liv && r.area > 9 ? ((liv = true), "Living room") : r.area > 7.5 && thin < 2.6 ? "Bedroom" : !kit && r.area > 4.2 && thin < 2.6 ? ((kit = true), "Kitchen") : thin > 2.6 ? "Passage" : r.area < 6.2 ? "Toilet" : "Store"); r.name = tg?.name || (r.type === "Bedroom" ? `Bedroom ${++beds}` : r.type === "Toilet" && ++baths > 1 ? `Toilet ${baths}` : r.type); }
  // Carpet area counts inside walls but not the outer wall or balconies (RERA section 2(k)).
  const d = new Int16Array(N * N).fill(-1); let q = []; for (let i = 0; i < d.length; i++) if (R.own[i] === -1) { d[i] = 0; q.push(i); } const ext = new Uint8Array(N * N); let t = 0; const outer = [];
  while (q.length && t < 40) { t++; const nx = []; for (const p of q) for (const j of [p - 1, p + 1, p - N, p + N]) if (j >= 0 && j < d.length && d[j] < 0 && R.own[j] <= 0) { d[j] = t; nx.push(j); } q = nx; if (q.length) outer.push(q.length); }
  const cut = Math.max(2, outerThickness(L, R.own, ww)); let inner = 0; for (let i = 0; i < d.length; i++) if (R.own[i] === 0 && (d[i] < 0 || d[i] > cut)) inner++;
  const floor = list.reduce((s, r) => s + r.area, 0), balcony = list.filter((r) => OUTER.test(r.type)).reduce((s, r) => s + r.area, 0);
  for (const o of ops) { const px = o.vert ? [[o.x0 - 3, (o.y0 + o.y1) >> 1], [o.x1 + 2, (o.y0 + o.y1) >> 1]] : [[(o.x0 + o.x1) >> 1, o.y0 - 3], [(o.x0 + o.x1) >> 1, o.y1 + 2]]; o.between = px.map(([x, y]) => { for (let e = 0; e < ww + 3; e++) { const v = R.own[Math.max(0, Math.min(N - 1, y + (o.vert ? 0 : y < o.y0 ? -e : e))) * N + Math.max(0, Math.min(N - 1, x + (o.vert ? (x < o.x0 ? -e : e) : 0)))]; if (v) return v; } return 0; }); o.m = o.len * m; }
  return { mpp: m, ww, own: R.own, rooms: list, ops, floor, balcony, innerWalls: inner * m * m, carpet: floor - balcony + inner * m * m };
}
function outerThickness(L, own, ww) { const a = []; for (let y = 4; y < N - 4; y += 3) { for (const [s, e, d] of [[0, N, 1], [N - 1, -1, -1]]) { let x = s; while (x !== e && own[y * N + x] === -1) x += d; let n = 0; while (x !== e && own[y * N + x] === 0 && n < 60) { x += d; n++; } if (n > 1 && n < ww * 4) a.push(n); } } a.sort((x, y) => x - y); return a.length ? Math.round(a[a.length >> 1] * 1.12) : ww; }

// ---------- quantities ----------
// What each job is called and how it's counted. Prices come from rates.js, by city and by level.
export const RATES = { floor: ["Tile floor with laying", 130, "sq ft"], marble: ["Marble floor with laying and polish", 250, "sq ft"], wood: ["Wood floor with laying", 260, "sq ft"], soft: ["Carpet or cement floor", 100, "sq ft"], wet: ["Bathroom floor and wall tiles", 140, "sq ft"], paint: ["Wall paint", 26, "sq ft"], ceil: ["False ceiling with paint", 115, "sq ft"], skirt: ["Skirting", 60, "ft"], door: ["Doors with frame and lock", 14000, "nos"], window: ["Windows", 750, "sq ft"], robe: ["Wardrobes", 1500, "sq ft"], counter: ["Kitchen, base and wall units", 12000, "ft"], base: ["Kitchen, base units only", 7500, "ft"], bath: ["Bathroom fittings, per bathroom", 35000, "nos"], light: ["Ceiling lights with wiring", 950, "nos"] };
// Which price a floor finish goes with.
export const floorJob = (k) => (k === "marble" ? "marble" : /oak|walnut|herring/.test(k || "") ? "wood" : /carpet|concrete|grass/.test(k || "") ? "soft" : "floor");
export function quantities(A, fur, H = 2.9, waste = 8) {
  const q = Object.fromEntries(Object.keys(RATES).map((k) => [k, 0])), wf = 1 + waste / 100;
  for (const r of A.rooms) { const mine = A.ops.filter((o) => o.between.includes(r.k)), dw = mine.filter((o) => o.cls === 2).reduce((s, o) => s + o.m, 0), cut = mine.reduce((s, o) => s + o.m * (o.cls === 2 ? 2.1 : 1.2), 0), face = Math.max(0, r.perim * H - cut);
    if (r.type === "Toilet") { q.wet += ((r.area + Math.max(0, r.perim - dw) * 2.1) * wf) / SQFT; q.paint += (Math.max(0, r.perim * (H - 2.1))) / SQFT; q.bath++; } else { q[floorJob(r.floor)] += (r.area * wf) / SQFT; if (!/Parking|Open shaft/.test(r.type)) { q.skirt += Math.max(0, r.perim - dw) / FT; q.paint += face / SQFT; } } if (!OUTER.test(r.type)) q.ceil += r.area / SQFT; }
  for (const o of A.ops) { if (o.kind === "open") continue; if (o.cls === 2) q.door++; else q.window += (o.m * (o.hh || 1.2)) / SQFT; } for (const f of fur.placed) { if (/robe/.test(f.key)) q.robe += (f.w * f.h) / SQFT; if (/counter/.test(f.key)) q.counter += f.w / FT; if (f.key === "base") q.base += f.w / FT; if (/^(down|pend|scon)$/.test(f.key)) q.light++; }
  return q;
}
// Faint pen lines are only counted as walls when the clear ones don't already close the home into rooms.
export function surest([a, b]) { const A = rooms(a, 2), big = A.list.reduce((s, r) => s + (r.n >= 150 ? r.n : 0), 0); let x0 = N, x1 = 0, y0 = N, y1 = 0; for (let i = 0; i < a.length; i++) if (a[i]) { const x = i % N, y = (i / N) | 0; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } return big > (x1 - x0) * (y1 - y0) * 0.5 ? a : b; }
