// Looks at a photo of a room and says what is where: walls, windows, curtains, beds, sofas, tables and so on.
// The network is Google's small DeepLabV3+ trained on ADE20K. It runs here in the page; the photo goes nowhere.
import { quick, convolve } from "./fast.js";
export const SEE = ["other", "wall", "building", "sky", "floor", "tree", "ceiling", "road", "bed", "window", "grass", "cabinet", "sidewalk", "person", "earth", "door", "table", "mountain", "plant", "curtain", "chair", "car", "water", "painting", "sofa", "shelf", "house", "sea", "mirror", "rug", "field", "armchair"];
export function loadEye(m, bytes) { const q = new Int8Array(bytes.buffer, bytes.byteOffset, bytes.length); return { ...m, layers: m.layers.map((l) => { const w = new Float32Array(l.n), per = l.n / l.o; for (let i = 0; i < l.n; i++) w[i] = q[l.at + i] * l.s[(i / per) | 0]; return { ...l, i: l.d ? l.o : l.i, g: l.d ? 0 : 1, w, b: Float32Array.from(l.b) }; }) }; }
const same = (n, k, st, dil) => { const o = Math.ceil(n / st), t = Math.max(0, (o - 1) * st + (k - 1) * dil + 1 - n); return [o, t >> 1]; };
export const stretch = (x, S, T, C) => { const o = new Float32Array(C * T * T); for (let c = 0; c < C; c++) for (let y = 0; y < T; y++) { const v = Math.max(0, Math.min(S - 1, ((y + 0.5) * S) / T - 0.5)), j = v | 0, b = v - j, J = Math.min(S - 1, j + 1); for (let u = 0; u < T; u++) { const h = Math.max(0, Math.min(S - 1, ((u + 0.5) * S) / T - 0.5)), i = h | 0, a = h - i, I = Math.min(S - 1, i + 1), k = c * S * S; o[(c * T + y) * T + u] = (x[k + j * S + i] * (1 - a) + x[k + j * S + I] * a) * (1 - b) + (x[k + J * S + i] * (1 - a) + x[k + J * S + I] * a) * b; } } return o; };
// d: 3 x 512 x 512, red green blue, -1 to 1. Gives 32 scores for each of 32 x 32 spots.
export async function look(net, d, step = async () => {}) {
  const T = new Map([[0, { c: 3, s: 512, d }]]), last = new Map(); net.ops.forEach((o, i) => [o[1]].flat().forEach((k) => last.set(k, i)));
  for (let i = 0; i < net.ops.length; i++) { const o = net.ops[i], x = T.get(Array.isArray(o[1]) ? o[1][0] : o[1]);
    if (o[0] === "c") { const l = net.layers[o[3]], [n, p] = same(x.s, l.k, o[4], l.k > 1 ? o[5] : 1); T.set(o[2], { c: l.o, s: n, d: convolve(l, x.d, x.s, x.s, n, n, o[4], l.k > 1 ? o[5] : 1, [p, p], o[6] ? 0 : -1) }); }
    else if (o[0] === "s") { const c = x.c / o[2].length, m = c * x.s * x.s; o[2].forEach((k, j) => T.set(k, { c, s: x.s, d: x.d.subarray(j * m, (j + 1) * m) })); }
    else if (o[0] === "j") { const L = o[1].map((k) => T.get(k)), r = new Float32Array(L.reduce((s, q) => s + q.d.length, 0)); let a = 0; for (const q of L) { r.set(q.d, a); a += q.d.length; } T.set(o[2], { c: L.reduce((s, q) => s + q.c, 0), s: x.s, d: r }); }
    else if (o[0] === "a") { const b = T.get(o[1][1]).d, r = new Float32Array(x.d.length); for (let k = 0; k < r.length; k++) r[k] = x.d[k] + b[k]; T.set(o[2], { ...x, d: r }); }
    else if (o[0] === "m") { const m = x.s * x.s, r = new Float32Array(x.c); for (let c = 0; c < x.c; c++) { let s = 0; for (let k = 0; k < m; k++) s += x.d[c * m + k]; r[c] = s / m; } T.set(o[2], { c: x.c, s: 1, d: r }); }
    else T.set(o[2], { c: x.c, s: o[3], d: stretch(x.d, x.s, o[3], x.c) });
    for (const [k, v] of last) if (v === i && k !== net.out) T.delete(k); if (i % 12 === 0) await step(i / net.ops.length); }
  return T.get(net.out).d;
}
export const canLook = quick;
// The whole strip, looked at in overlapping squares of three sizes. Gives an averaged score map: 32 classes, H rows, W columns.
// pic(x, y, s): an s-by-s square of the picture from (x, y), as 3 x 512 x 512 numbers. Sizes are in picture heights.
export async function sweepEye(net, pic, w, h, step = async () => {}, sizes = [1, 1.45, 2.1]) {
  const H = 48, W = Math.round((w / h) * H), S = new Float32Array(32 * H * W), sum = new Float32Array(H * W), jobs = []; for (const k of sizes) { const s = Math.min(w, h * k), n = Math.max(1, Math.ceil((w - s) / (s * 0.6)) + 1); for (let i = 0; i < n; i++) jobs.push([n < 2 ? 0 : ((w - s) * i) / (n - 1), s]); }
  let j = 0; for (const [x, s] of jobs) { const o = await look(net, pic(x, s), async () => {}); await step(++j / jobs.length); const x0 = (x / h) * H, ww = (s / h) * H; for (let y = 0; y < H; y++) { const v = Math.max(0, Math.min(31, ((y + 0.5) / H) * 32 - 0.5)), a = v | 0, fa = v - a, A = Math.min(31, a + 1); for (let u = Math.ceil(x0); u < Math.min(W, x0 + ww); u++) { const t = (u + 0.5 - x0) / ww, q = Math.max(0, Math.min(31, t * 32 - 0.5)), b = q | 0, fb = q - b, B = Math.min(31, b + 1), g = 0.15 + Math.sin(Math.PI * Math.max(0, Math.min(1, t))), z = new Float32Array(32); let m = -1e9; for (let c = 0; c < 32; c++) { const k = c * 1024; z[c] = (o[k + a * 32 + b] * (1 - fb) + o[k + a * 32 + B] * fb) * (1 - fa) + (o[k + A * 32 + b] * (1 - fb) + o[k + A * 32 + B] * fb) * fa; m = Math.max(m, z[c]); } let e = 0; for (let c = 0; c < 32; c++) e += z[c] = Math.exp(z[c] - m); for (let c = 0; c < 32; c++) S[(c * H + y) * W + u] += (z[c] / e) * g; sum[y * W + u] += g; } } }
  for (let c = 0; c < 32; c++) for (let i = 0; i < H * W; i++) S[c * H * W + i] /= sum[i] || 1; return { S, H, W };
}
