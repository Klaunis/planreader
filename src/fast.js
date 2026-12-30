// Convolutions four numbers at a time where the browser can (tools/conv.c). Every caller also works without it, only slower.
let wasm = null; export const quick = () => !!wasm;
export async function warm(bytes) { if (wasm) return true; try { wasm = (await WebAssembly.instantiate(bytes, {})).instance.exports; } catch { wasm = null; } return !!wasm; }
// l: { o, i, k, w, b, g }. x: planes one after another. pad: [top, left], bottom and right follow. top: 0 cuts at zero, 6 also at six, -1 leaves it.
export function convolve(l, x, H, W, oh, ow, st, dil, pad, top) {
  const { o: O, i: I, k: K } = l, g = l.g === 0 ? 0 : 1, C = I, reach = (K - 1) * dil, PW = Math.max(W + pad[1], (ow - 1) * st + reach + 1), PH = Math.max(H + pad[0], (oh - 1) * st + reach + 1), n = [C * PH * PW, l.w.length, O, O * oh * ow], at = [wasm.heap() + 15 & ~15]; for (const v of n) at.push((at.at(-1) + v * 4 + 47) & ~15); const M = wasm.memory; if (at[4] > M.buffer.byteLength) M.grow(Math.ceil((at[4] - M.buffer.byteLength) / 65536)); const F = new Float32Array(M.buffer), a = at.map((v) => v >> 2);
  if (PW === W && PH === H) F.set(x.subarray(0, C * H * W), a[0]); else { F.fill(0, a[0], a[0] + n[0]); for (let c = 0; c < C; c++) for (let y = 0; y < H && y + pad[0] < PH; y++) F.set(x.subarray((c * H + y) * W, (c * H + y + 1) * W), a[0] + (c * PH + y + pad[0]) * PW + pad[1]); }
  F.set(l.w, a[1]); F.set(l.b, a[2]); wasm.conv(at[0], at[1], at[2], at[3], I, O, K, PW, PH, oh, ow, st, dil, g, top); return F.slice(a[3], a[3] + n[3]);
}
