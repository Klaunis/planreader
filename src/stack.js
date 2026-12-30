// Pieces may overlap on the plan, but in 3D nothing sits inside anything else. The smaller piece goes on top of the
// parts it really overlaps, or stays underneath when there's room for it there. The person can choose which.
import { shape } from "./lib.js"; import { HANGS } from "./lights.js";
const NO = /^(rug|stairs|column|columnR|half|rail|tree|car|plant)$/, rect = (i, x0, z0, x1, z1) => { const a = ((i.r || 0) * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), q = 0.012; return { a: [c, s], p: [[x0 + q, z0 + q], [x1 - q, z0 + q], [x1 - q, z1 - q], [x0 + q, z1 - q]].map(([x, z]) => { const u = x - i.w / 2, v = z - i.d / 2; return [i.x + u * c - v * s, i.y + u * s + v * c]; }) }; };
const meet = (A, B, slack) => { for (const R of [A, B]) for (const [x, y] of [R.a, [-R.a[1], R.a[0]]]) { let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; for (const p of A.p) { const v = p[0] * x + p[1] * y; a0 = Math.min(a0, v); a1 = Math.max(a1, v); } for (const p of B.p) { const v = p[0] * x + p[1] * y; b0 = Math.min(b0, v); b1 = Math.max(b1, v); } if (Math.min(a1, b1) - Math.max(a0, b0) < slack) return false; } return true; };
const parts = (i) => shape(i).map((p) => (p[0] === "b" ? { r: rect(i, p[1], p[3], p[4], p[6]), lo: p[2], hi: p[5] } : { r: rect(i, p[1] - Math.max(p[4], p[7]), p[3] - Math.max(p[4], p[7]), p[1] + Math.max(p[4], p[7]), p[3] + Math.max(p[4], p[7])), lo: p[2], hi: p[2] + p[5] })).filter((q) => q.hi - q.lo > 0.004);
export const stackable = (i) => !NO.test(i.k) && !HANGS.test(i.k) && i.h > 0.02 && !i.z;
// How high each piece stands, by id. Most are 0. `at` also says what a piece is resting on or standing under.
export function lifts(items, H = 2.9) {
  const up = new Map(), at = new Map(), L = items.filter(stackable).map((i, n) => ({ i, n, a: i.w * i.d + (i.up === "on" ? -100 : i.up === "under" ? -50 : 0) })).sort((p, q) => q.a - p.a || p.n - q.n), done = [];
  for (const { i } of L) { const me = rect(i, 0, 0, i.w, i.d); let y = 0, on = null, under = null, base = done.filter((o) => Math.hypot(o.i.x - i.x, o.i.y - i.y) < (Math.hypot(o.i.w, o.i.d) + Math.hypot(i.w, i.d)) / 2 && meet(me, o.me, 0.05));
    for (const o of base) { const hits = (o.parts ||= parts(o.i)).filter((q) => meet(me, q.r, 0.03)); if (!hits.length) continue; const low = Math.min(...hits.map((q) => q.lo)) + o.y, top = Math.max(...hits.map((q) => q.hi)) + o.y; if (i.up !== "on" && low >= i.h - 0.005 && o.y === 0) { under = o.i; continue; } if (top + i.h <= H - 0.02 && top > y) { y = top; on = o.i; } else if (top + i.h > H - 0.02) at.set(i.id, { stuck: o.i }); }
    if (y > 0) { up.set(i.id, y); at.set(i.id, { on }); } else if (under) at.set(i.id, { under }); done.push({ i, me, y }); }
  up.at = at; return up;
}
