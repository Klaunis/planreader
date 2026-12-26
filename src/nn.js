// Runs the trained network in plain JavaScript. No GPU, no download, no server.
export const N = 512;
export function loadNet(m, bytes) {
  const net = {}; for (const [n, l] of Object.entries(m.layers)) { const w = new Float32Array(l.n), q = new Int8Array(bytes.buffer, bytes.byteOffset + l.at, l.n), per = l.n / l.o; for (let o = 0; o < l.o; o++) for (let i = 0; i < per; i++) w[o * per + i] = q[o * per + i] * l.s[o]; net[n] = { ...l, w, b: Float32Array.from(l.b) }; } return net;
}
function conv(l, x, H, W, stride = 1, relu = true) {
  const { o: O, i: I, k: K, w, b } = l, p = K >> 1, oh = H / stride, ow = W / stride, out = new Float32Array(O * oh * ow), PW = W + 2 * p, PH = H + 2 * p, pad = new Float32Array(I * PH * PW);
  for (let c = 0; c < I; c++) for (let y = 0; y < H; y++) pad.set(x.subarray((c * H + y) * W, (c * H + y + 1) * W), (c * PH + y + p) * PW + p);
  for (let o = 0; o < O; o++) {
    const base = o * oh * ow; out.fill(b[o], base, base + oh * ow);
    for (let c = 0; c < I; c++) {
      const k = (o * I + c) * K * K, P = c * PH * PW;
      if (K === 3) {
        const a0 = w[k], a1 = w[k + 1], a2 = w[k + 2], a3 = w[k + 3], a4 = w[k + 4], a5 = w[k + 5], a6 = w[k + 6], a7 = w[k + 7], a8 = w[k + 8];
        for (let y = 0; y < oh; y++) { let r = P + y * stride * PW, r1 = r + PW, r2 = r1 + PW, d = base + y * ow; for (const e = d + ow; d < e; d++, r += stride, r1 += stride, r2 += stride) out[d] += a0 * pad[r] + a1 * pad[r + 1] + a2 * pad[r + 2] + a3 * pad[r1] + a4 * pad[r1 + 1] + a5 * pad[r1 + 2] + a6 * pad[r2] + a7 * pad[r2 + 1] + a8 * pad[r2 + 2]; }
      } else for (let ky = 0; ky < K; ky++) for (let kx = 0; kx < K; kx++) { const a = w[k + ky * K + kx]; for (let y = 0; y < oh; y++) { let r = P + (y * stride + ky) * PW + kx, d = base + y * ow; for (const e = d + ow; d < e; d++, r += stride) out[d] += a * pad[r]; } }
    }
    if (relu) for (let i = base; i < base + oh * ow; i++) if (out[i] < 0) out[i] = 0;
  }
  return out;
}
const up = (x, C, H, W) => { const o = new Float32Array(C * H * W * 4); for (let c = 0; c < C; c++) for (let y = 0; y < H * 2; y++) { const s = (c * H + (y >> 1)) * W, d = (c * H * 2 + y) * W * 2; for (let i = 0; i < W; i++) o[d + 2 * i] = o[d + 2 * i + 1] = x[s + i]; } return o; };
const cat = (a, b) => { const o = new Float32Array(a.length + b.length); o.set(a); o.set(b, a.length); return o; };
// gray: Uint8Array N*N. Returns a label per pixel: 0 nothing, 1 wall, 2 door, 3 window.
export async function segment(net, gray, step = () => {}) {
  const h = new Uint32Array(256); for (const v of gray) h[v]++; const pick = (f) => { let s = 0; for (let i = 0; i < 256; i++) if ((s += h[i]) >= gray.length * f) return i; return 255; };
  const lo = pick(0.01), hi = pick(0.99), r = Math.max(hi - lo, 20), H = N / 2, x = new Float32Array(N * N);
  for (let y = 0; y < N; y++) for (let i = 0; i < N; i++) x[((y & 1) * 2 + (i & 1)) * H * H + (y >> 1) * H + (i >> 1)] = Math.min(1, Math.max(0, 1 - (gray[y * N + i] - lo) / r));
  let a = conv(net.e0, conv(net.in, x, H, H), H, H), s = H; const skip = [a];
  for (let i = 1; i < 5; i++) { a = conv(net["d" + i], a, s, s, 2); s /= 2; a = conv(net["e" + i], a, s, s); skip.push(a); await step(i / 10); }
  const m = conv(net.m, a, s, s); for (let i = 0; i < a.length; i++) m[i] += a[i]; a = m; let C = net.m.o;
  for (let i = 3; i >= 0; i--) { a = conv(net["u" + i], cat(up(a, C, s, s), skip[i]), s * 2, s * 2); s *= 2; C = net["u" + i].o; await step(0.8 - i / 10); }
  const z = conv(net.out, conv(net.f, a, H, H), H, H, 1, false), L = new Uint8Array(N * N);
  for (let y = 0; y < N; y++) for (let i = 0; i < N; i++) { const at = ((y & 1) * 2 + (i & 1)) * H * H + (y >> 1) * H + (i >> 1); let b = -1e9, k = 0; for (let c = 0; c < 4; c++) { const v = z[c * 4 * H * H + at]; if (v > b) { b = v; k = c; } } L[y * N + i] = k; }
  return L;
}
