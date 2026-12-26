// Real furniture. The pack holds light versions of real products (see licenses/furniture.md); this opens it and
// says which model stands for which piece. Until it has loaded, or for pieces without one, the plain shapes are used.
import * as THREE from "three"; import pack from "../model/furniture.bin"; import { LIB } from "./lib.js";
const M = {}; export const models = { ready: false, all: M };
const un16 = (u, s, n) => { const o = new Uint16Array(n), z = new Uint8Array(o.buffer), h = n; for (let k = 0; k < h; k++) { z[k * 2] = u[k]; z[k * 2 + 1] = u[h + k]; } for (let k = s; k < n; k++) o[k] += o[k - s]; return o; };
let going = null; export const loadModels = () => (going ||= (async () => {
  const raw = Uint8Array.from(atob(pack), (c) => c.charCodeAt(0)), b = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream("deflate"))).arrayBuffer()), n = new DataView(b.buffer).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n))), z = 4 + n + ((4 - ((4 + n) % 4)) % 4), cut = ([a, l]) => b.subarray(z + a, z + a + l);
  for (const [k, h] of Object.entries(H)) {
    const P = un16(cut(h.p), 3, h.nv * 3), U = un16(cut(h.u), 2, h.nv * 2), I = un16(cut(h.i), 1, h.ni), nq = new Int8Array(cut(h.n)), g = new THREE.BufferGeometry(), p = new Float32Array(h.nv * 3), q = new Float32Array(h.nv * 3), u = new Float32Array(h.nv * 2);
    for (let i = 0; i < h.nv; i++) { for (let a = 0; a < 3; a++) { p[i * 3 + a] = (P[i * 3 + a] / 65535 - (a === 1 ? 0 : 0.5)) * h.dim[a]; q[i * 3 + a] = nq[i * 4 + a] / 127; } u[i * 2] = U[i * 2] / 65535; u[i * 2 + 1] = U[i * 2 + 1] / 65535; }
    g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("normal", new THREE.BufferAttribute(q, 3)); g.setAttribute("uv", new THREE.BufferAttribute(u, 2)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.userData.keep = true;
    const im = await createImageBitmap(new Blob([cut(h.t)], { type: "image/webp" })), c = new OffscreenCanvas(im.width, im.height), x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(im, 0, 0); M[k] = { g, dim: h.dim, px: x.getImageData(0, 0, im.width, im.height), skins: new Map() };
  } models.ready = true; return M;
})().catch((e) => { console.warn("Furniture models could not load, so plain shapes are used.", e); return null; }));
// The colour the person picked goes on the cloth of cloth pieces and on the wood of wooden ones. Legs, metal and mirrors keep theirs.
const CLOTH = new Set(["bed", "king", "padB", "single", "sofa", "sofaS", "sofaL", "arm", "chair", "office"]);
export function skinOf(key) {
  const [, k, tint] = key.split(":"), m = M[k]; if (m.skins.has(tint)) return m.skins.get(tint); let d = m.px; if (tint) { const c = [1, 3, 5].map((i) => parseInt(tint.slice(i, i + 2), 16)), s = d.data, o = new Uint8ClampedArray(s), n = s.length / 4, w = new Float32Array(n); let sum = 0, t = 0; for (let i = 0; i < n; i++) { const r = s[i * 4], g = s[i * 4 + 1], b = s[i * 4 + 2], mx = Math.max(r, g, b), sat = mx ? (mx - Math.min(r, g, b)) / mx : 0; w[i] = CLOTH.has(k) ? Math.max(0, Math.min(1, (0.42 - sat) / 0.14)) * (mx > 34 ? 1 : 0) : mx > 40 ? 1 : 0; const y = r * 0.3 + g * 0.59 + b * 0.11; sum += y * w[i]; t += w[i]; } const mean = sum / Math.max(1, t); for (let i = 0; i < n; i++) { const y = (s[i * 4] * 0.3 + s[i * 4 + 1] * 0.59 + s[i * 4 + 2] * 0.11) / mean, f = 1 + (y - 1) * 0.9; for (let a = 0; a < 3; a++) o[i * 4 + a] = s[i * 4 + a] * (1 - w[i]) + c[a] * f * w[i]; } d = new ImageData(o, d.width, d.height); }
  const v = new THREE.DataTexture(d.data, d.width, d.height); v.colorSpace = THREE.SRGBColorSpace; v.flipY = false; v.magFilter = THREE.LinearFilter; v.minFilter = THREE.LinearMipmapLinearFilter; v.generateMipmaps = true; v.anisotropy = 4; v.needsUpdate = true; const r = { map: v, data: d }; if (m.skins.size > 7) { const [a, q] = m.skins.entries().next().value; q.map.dispose(); m.skins.delete(a); } m.skins.set(tint, r); return r;
}
// Which models make up a piece, and where. x and z start at the piece's back left corner, like the plain shapes.
export const chairs = (nx, ends, w, d) => { const e = ends ? 0.4 : 0.04, o = [], put = (x, z, r) => o.push({ m: "chair", x, z, w: 0.47, h: 0.84, d: 0.52, r }); for (let i = 0; i < nx; i++) { const x = e + ((w - 2 * e) / nx) * (i + 0.5); put(x, 0.27, 0); put(x, d - 0.27, 180); } if (ends) { put(0.27, d / 2, 270); put(w - 0.27, d / 2, 90); } return o; };
export function layout(i) {
  if (!models.ready) return null; const { k, w, d, h } = i, base = LIB[k]?.[4] || h, tall = (m) => M[m].dim[1] * (h / base), one = (m, H) => [{ m, x: w / 2, z: d / 2, w, h: H, d, r: 0, main: true }];
  if (k === "single" && w > 1.45) return one("bed", tall("bed")); if (k === "bed" || k === "king" || k === "padB" || k === "single") return one(k, tall(k)); if (k === "sofa" || k === "sofaS" || k === "sofaL" || k === "arm" || k === "office") return one(k, tall(k));
  if (k === "robe" || k === "robeS" || k === "side" || k === "desk" || k === "book" || k === "table" || k === "roundT" || k === "lamp" || k === "pend") return one(k, h); if (k === "tv") return one("tv", h);
  if (k === "dress") return [...one("dresser", h), { m: "mirror", x: w / 2, y: h + 0.04, z: 0.03, w: Math.min(0.62, w * 0.6), h: 0.95, d: 0.03, r: 0 }];
  if (k === "dine" || k === "dine6") { const n = k === "dine6", e = n ? 0.4 : 0.04; return [{ m: "tableTop", x: w / 2, z: d / 2, w: w - 2 * e, h, d: d - 0.7, r: 0, main: true }, ...chairs(2, n, w, d)]; }
  if (k === "dineR") { const o = [], c = (x, z, r) => o.push({ m: "chair", x, z, w: 0.47, h: 0.84, d: 0.52, r }); c(w / 2, 0.27, 0); c(w / 2, d - 0.27, 180); c(0.27, d / 2, 270); c(w - 0.27, d / 2, 90); return [{ m: "tableRound", x: w / 2, z: d / 2, w: w * 0.62, h, d: d * 0.62, r: 0, main: true }, ...o]; }
  if (k === "chair") return one("chair", 0.84 * (h / base)); return null;
}
// Parts of the plain shape a model doesn't include, such as the screen above a TV unit.
export const extras = (i, parts) => (i.k === "tv" ? parts.slice(1) : i.k === "pend" ? parts.slice(2) : i.k === "single" ? parts.filter((p) => p[0] === "b" && p[7] === "white") : []);
