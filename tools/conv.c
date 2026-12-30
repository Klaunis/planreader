// The one slow step of every small network in the app: a convolution, four numbers at a time.
//   python -m ziglang cc -target wasm32-freestanding -O2 -msimd128 -nostdlib -s -Wl,--no-entry -Wl,--export=heap -Wl,--export=conv conv.c -o ../model/conv.bin
#include <wasm_simd128.h>
typedef float f; typedef int i;
#define X __attribute__((visibility("default")))
extern unsigned char __heap_base;
X i heap(void) { return (i)&__heap_base; }
X void* memset(void* p, i c, unsigned long n) { unsigned char* q = p; while (n--) *q++ = c; return p; }
// x: channels x ph x pw, already padded. g: 1 for a normal convolution, or 0 for one filter per channel. top: highest value allowed, 0 for none, -1 for no limit at all below or above.
X void conv(const f* x, const f* w, const f* b, f* out, i I, i O, i K, i pw, i ph, i oh, i ow, i st, i dil, i g, f top) {
  for (i o = 0; o < O; o++) {
    f* P = out + o * oh * ow; const f bi = b[o];
    if (K == 1 && st == 1) {
      const i n = oh * ow; const f* W = w + o * I;
      for (i s = 0; s < n; s += 2048) {
        i e = s + 2048 < n ? 2048 : n - s; f* d = P + s; v128_t B = wasm_f32x4_splat(bi); i u = 0; for (; u + 4 <= e; u += 4) wasm_v128_store(d + u, B); for (; u < e; u++) d[u] = bi;
        i c = 0; for (; c + 4 <= I; c += 4) {
          const f *p0 = x + c * n + s, *p1 = p0 + n, *p2 = p1 + n, *p3 = p2 + n; v128_t a0 = wasm_f32x4_splat(W[c]), a1 = wasm_f32x4_splat(W[c + 1]), a2 = wasm_f32x4_splat(W[c + 2]), a3 = wasm_f32x4_splat(W[c + 3]);
          for (u = 0; u + 4 <= e; u += 4) { v128_t v = wasm_v128_load(d + u); v = wasm_f32x4_add(v, wasm_f32x4_mul(a0, wasm_v128_load(p0 + u))); v = wasm_f32x4_add(v, wasm_f32x4_mul(a1, wasm_v128_load(p1 + u))); v = wasm_f32x4_add(v, wasm_f32x4_mul(a2, wasm_v128_load(p2 + u))); v = wasm_f32x4_add(v, wasm_f32x4_mul(a3, wasm_v128_load(p3 + u))); wasm_v128_store(d + u, v); }
          for (; u < e; u++) d[u] += W[c] * p0[u] + W[c + 1] * p1[u] + W[c + 2] * p2[u] + W[c + 3] * p3[u];
        }
        for (; c < I; c++) { const f* p = x + c * n + s; const f a = W[c]; for (u = 0; u < e; u++) d[u] += a * p[u]; }
      }
    } else {
      const i C = g ? I : 1;
      for (i y = 0; y < oh; y++) {
        f* d = P + y * ow; for (i u = 0; u < ow; u++) d[u] = bi;
        for (i c = 0; c < C; c++) {
          const f* k = w + (o * C + c) * K * K; const f* p = x + (g ? c : o) * ph * pw + y * st * pw;
          for (i r = 0; r < K; r++) for (i q = 0; q < K; q += 1) {
            if (K == 3 && q == 0 && st == 1) {
              const f* s = p + r * dil * pw; v128_t a = wasm_f32x4_splat(k[r * 3]), bb = wasm_f32x4_splat(k[r * 3 + 1]), cc = wasm_f32x4_splat(k[r * 3 + 2]); i u = 0;
              for (; u + 4 <= ow; u += 4) wasm_v128_store(d + u, wasm_f32x4_add(wasm_v128_load(d + u), wasm_f32x4_add(wasm_f32x4_mul(a, wasm_v128_load(s + u)), wasm_f32x4_add(wasm_f32x4_mul(bb, wasm_v128_load(s + u + dil)), wasm_f32x4_mul(cc, wasm_v128_load(s + u + 2 * dil))))));
              for (; u < ow; u++) d[u] += k[r * 3] * s[u] + k[r * 3 + 1] * s[u + dil] + k[r * 3 + 2] * s[u + 2 * dil];
              q = 3; continue;
            }
            const f a = k[r * K + q]; const f* s = p + r * dil * pw + q * dil; i u = 0; v128_t A = wasm_f32x4_splat(a);
            if (st == 1) for (; u + 4 <= ow; u += 4) wasm_v128_store(d + u, wasm_f32x4_add(wasm_v128_load(d + u), wasm_f32x4_mul(A, wasm_v128_load(s + u))));
            else if (st == 2) for (; u + 4 <= ow - 1; u += 4) { v128_t m = wasm_i32x4_shuffle(wasm_v128_load(s + 2 * u), wasm_v128_load(s + 2 * u + 4), 0, 2, 4, 6); wasm_v128_store(d + u, wasm_f32x4_add(wasm_v128_load(d + u), wasm_f32x4_mul(A, m))); }
            for (; u < ow; u++) d[u] += a * s[u * st];
          }
        }
      }
    }
    if (top >= 0) { const i n = oh * ow; v128_t z = wasm_f32x4_splat(0), t = wasm_f32x4_splat(top > 0 ? top : 3e38f); i u = 0; for (; u + 4 <= n; u += 4) wasm_v128_store(P + u, wasm_f32x4_pmin(wasm_f32x4_pmax(wasm_v128_load(P + u), z), t)); for (; u < n; u++) { if (P[u] < 0) P[u] = 0; if (top > 0 && P[u] > top) P[u] = top; } }
  }
}
