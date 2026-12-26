// Reads classic DWF drawings (Autodesk's older plot format, .dwf). Written for PlanReader from the published
// format description. DWFx, DWG and DXF go through ezpzfile-cad instead; see cad.js.
const T = new TextDecoder("utf-8"), T16 = new TextDecoder("utf-16le"), WS = (c) => c === 32 || c === 9 || c === 10 || c === 13;
async function inflate(b) { return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("deflate-raw"))).arrayBuffer()); }
// A small zip reader: only what these files need.
export async function unzip(b) {
  const v = new DataView(b.buffer, b.byteOffset, b.length); let e = b.length - 22; while (e >= 0 && v.getUint32(e, true) !== 0x06054b50) e--; if (e < 0) throw new Error("That DWF file is damaged.");
  const n = v.getUint16(e + 10, true), size = v.getUint32(e + 12, true), base = e - size - v.getUint32(e + 16, true), F = new Map(); let p = e - size;
  for (let i = 0; i < n && v.getUint32(p, true) === 0x02014b50; i++) { const m = v.getUint16(p + 10, true), c = v.getUint32(p + 20, true), l = v.getUint16(p + 28, true), x = v.getUint16(p + 30, true), k = v.getUint16(p + 32, true), o = v.getUint32(p + 42, true) + base, name = T.decode(b.subarray(p + 46, p + 46 + l)).replace(/\\/g, "/"); F.set(name, () => { const s = o + 30 + v.getUint16(o + 26, true) + v.getUint16(o + 28, true), d = b.subarray(s, s + c); return m ? inflate(d) : d; }); p += 46 + l + x + k; }
  return F;
}
const LEN = { mm: 0.001, millimeters: 0.001, cm: 0.01, centimeters: 0.01, m: 1, meters: 1, in: 0.0254, inches: 0.0254, "feet and inches": 0.0254, ft: 0.3048, feet: 0.3048 };
// Turns one drawing stream into lines, arcs, fills and text. Positions stay in the file's own units.
export function parseW2d(b) {
  const v = new DataView(b.buffer, b.byteOffset, b.length), items = [], views = [], named = []; let p = 0, cx = 0, cy = 0, fill = false, on = true, layer = "", view = null, title = "", pal = null, col = null, th = 0, ok = true; const layers = {};
  const u8 = () => b[p++], i16 = () => ((p += 2), v.getInt16(p - 2, true)), u16 = () => ((p += 2), v.getUint16(p - 2, true)), i32 = () => ((p += 4), v.getInt32(p - 4, true)), cnt = () => u8() || 256 + u16();
  const s16 = () => [(cx += i16()), (cy += i16())], s32 = () => [(cx += i32()), (cy += i32())], ws = () => { while (WS(b[p])) p++; }, num = () => { ws(); if (b[p] === 44) p++; ws(); const s = p; while (p < b.length && (b[p] === 45 || b[p] === 43 || b[p] === 46 || (b[p] > 47 && b[p] < 58) || b[p] === 101 || b[p] === 69)) p++; if (s === p) throw 0; return +T.decode(b.subarray(s, p)); };
  const pts = (n, f) => { const o = []; for (let i = 0; i < n; i++) o.push(...f()); return o; }, asc = () => [num(), num()], pale = () => col && Math.min(...col) > 225;
  const str = () => { ws(); const q = b[p]; if (q === 123) { p++; const n = i32(), s = T16.decode(b.slice(p, p + n * 2)); p += n * 2 + 1; return s; } if (q === 39 || q === 34) { let s = ++p; const o = []; while (p < b.length && b[p] !== q) { if (b[p] === 92 && q === 39) p++; o.push(b[p++]); } p++; s = T.decode(new Uint8Array(o)); return q === 34 && /^([0-9a-f]{4})+$/i.test(s) ? s.replace(/..../g, (h) => String.fromCharCode(parseInt(h.slice(2) + h.slice(0, 2), 16))) : s; } const s = p; while (p < b.length && !WS(b[p]) && b[p] !== 41 && b[p] !== 40) p++; return T.decode(b.subarray(s, p)); };
  const past = () => { let d = 1; while (d && p < b.length) { const c = b[p]; if (c === 39 || c === 34) { str(); continue; } if (c === 123) { const n = v.getInt32(p + 1, true); if (n > 0 && p + 5 + n * 2 < b.length && b[p + 5 + n * 2] === 125) { p += 6 + n * 2; continue; } } if (c === 40) d++; if (c === 41) d--; p++; } };
  const put = (i) => { if (!on) return; if (layer) i.layer = layer; if (view) i.view = view; items.push(i); }, line = (a) => put({ kind: "line", pts: a }), poly = (a, tri) => { if (fill && a.length > 5) { if (!pale()) put({ kind: "fill", pts: a, tri }); } else line(a); }, arc = (x, y, r, a0 = 0, a1 = Math.PI * 2) => { if (r > 0) put(fill && a1 - a0 > 6.28 ? { kind: "fill", pts: Array.from({ length: 48 }, (_, i) => (i & 1 ? y + r * Math.sin((i >> 1) * 0.2618) : x + r * Math.cos((i >> 1) * 0.2618))) } : { kind: "arc", cx: x, cy: y, r, a0, a1 }); }, turn = (a) => (a / 65536) * Math.PI * 2;
  const text = (x, y, s) => { s = s.replace(/\\P/g, " ").replace(/\\[A-Za-z][^\\;]*;|[{}]|\\[LlOo]/g, "").trim(); if (s) put({ kind: "text", x, y, text: s, size: th || 1 }); }, tri = (a) => { if (!pale()) put({ kind: "fill", pts: a, tri: true }); }, contours = (n, f) => { const c = Array.from({ length: n }, cnt); for (const k of c) { const a = pts(k, f); if (!pale()) put({ kind: "fill", pts: a }); } };
  const bez = (f) => { const n = cnt(); let [x, y] = f(); const o = [x, y]; for (let i = 0; i < n; i++) { const [a, c] = f(), [d, e] = f(), [g, h] = f(); for (let t = 0.125; t <= 1; t += 0.125) { const m = 1 - t; o.push(m * m * m * x + 3 * m * m * t * a + 3 * m * t * t * d + t * t * t * g, m * m * m * y + 3 * m * m * t * c + 3 * m * t * t * e + t * t * t * h); } x = g; y = h; } line(o); };
  const marks = () => { const n = cnt() - 1; for (let i = 0; i < n; i++) cnt(); };
  const units = () => { const u = str().toLowerCase(), m = []; while (m.length < 16 && b[p] !== undefined) { ws(); if (b[p] === 40 || b[p] === 41) { p++; continue; } m.push(num()); } return { m: LEN[u] || 0, k: Math.abs(m[0]) || Math.abs(m[1]) || 0 }; };
  if (b[0] === 40) { while (b[p] !== 41 && p < b.length) p++; p++; }
  try {
    while (p < b.length) {
      const c = b[p++]; if (c === 32 || c === 9 || c === 10 || c === 13 || c === 41) continue;
      switch (c) {
        case 0x0c: line(pts(2, s16)); break; case 0x6c: line(pts(2, s32)); break; case 0x4c: line(pts(2, asc)); break;
        case 0x10: poly(pts(cnt(), s16)); break; case 0x70: poly(pts(cnt(), s32)); break; case 0x50: poly(pts(num(), asc)); break;
        case 0x14: tri(pts(cnt(), s16)); break; case 0x74: tri(pts(cnt(), s32)); break; case 0x54: tri(pts(num(), asc)); break;
        case 0x07: { const n = cnt(); tri(pts(n, () => { const q = s16(); p += 4; return q; })); break; } case 0x67: { const n = cnt(); tri(pts(n, () => { const q = s32(); p += 4; return q; })); break; }
        case 0x11: { const n = cnt(); line(pts(n, () => { const q = s16(); p += 4; return q; })); break; } case 0x71: { const n = cnt(); line(pts(n, () => { const q = s32(); p += 4; return q; })); break; }
        case 0x0b: contours(cnt(), s16); break; case 0x6b: contours(cnt(), s32); break; case 0x02: bez(s16); break; case 0x62: bez(s32); break;
        case 0x12: { const [x, y] = s16(); arc(x, y, u16()); break; } case 0x72: { const [x, y] = s32(); arc(x, y, i32()); break; } case 0x92: { const [x, y] = s32(), r = i32(), a = turn(u16()); let z = turn(u16()); if (z <= a) z += Math.PI * 2; arc(x, y, r, a, z); break; } case 0x52: { const [x, y] = asc(); arc(x, y, num()); break; }
        case 0x65: { const [x, y] = s32(), r = i32(), q = i32(), a = turn(u16()); let z = turn(u16()); const t = turn(u16()); if (z <= a) z += Math.PI * 2; line(Array.from({ length: 25 }, (_, i) => { const w = a + ((z - a) * i) / 24, e = r * Math.cos(w), f = q * Math.sin(w); return [x + e * Math.cos(t) - f * Math.sin(t), y + e * Math.sin(t) + f * Math.cos(t)]; }).flat()); break; } case 0x45: { const [x, y] = asc(), r = num(), q = num(); line(Array.from({ length: 25 }, (_, i) => [x + r * Math.cos(i * 0.2618), y + q * Math.sin(i * 0.2618)]).flat()); break; }
        case 0x78: { const [x, y] = s32(); text(x, y, str()); break; } case 0x18: { const [x, y] = s32(), s = str(); marks(); marks(); p += 32; marks(); text(x, y, s); break; }
        case 0x06: { const f = u16(); if (f & 1) str(); for (const q of [2, 4, 8, 16]) if (f & q) p++; if (f & 32) th = i32(); for (const q of [64, 128, 256, 512]) if (f & q) p += 2; if (f & 1024) p += 4; break; }
        case 0x03: col = [b[p + 2], b[p + 1], b[p]]; p += 4; break; case 0x63: { const i = u8(); col = pal?.[i] || (i === 255 ? [255, 255, 255] : null); break; } case 0x43: { const i = num(); col = pal?.[i] || null; break; }
        case 0x17: p += 4; break; case 0xac: { const n = cnt(); layer = layers[n] ??= "Layer " + n; break; } case 0xcc: cnt(); break; case 0x0e: break; case 0x4e: p += 4; break; case 0x6e: p += 2; break; case 0x4f: cx = i32(); cy = i32(); break;
        case 0x46: fill = true; break; case 0x66: fill = false; break; case 0x56: on = true; break; case 0x76: on = false; break; case 0x47: case 0x53: num(); break; case 0x73: p += 4; break; case 0x87: p += 2; break;
        case 0x4d: pts(num(), asc); break; case 0x6d: pts(cnt(), s32); break; case 0x8d: pts(cnt(), s16); break;
        case 0x7b: { const n = v.getUint32(p, true), q = v.getUint16(p + 4, true); if (q === 0x10 || q === 0x11) throw new Error("packed"); if (q === 1) { const o = p + 6, k = b[o] || 256; pal = Array.from({ length: k }, (_, i) => [b[o + 1 + i * 4], b[o + 2 + i * 4], b[o + 3 + i * 4]]); } if (!n) throw 0; p += 4 + n; break; }
        case 0x28: { const s = p; while (b[p] > 64 && b[p] < 123) p++; const k = T.decode(b.subarray(s, p)), end = p; if (k === "EndOfDWF") { p = b.length; break; }
          if (k === "Layer") { const n = num(); ws(); if (b[p] !== 41) layers[n] = str(); layer = layers[n] ??= "Layer " + n; } else if (k === "Color") col = [num(), num(), num()]; else if (k === "Title") title = str(); else if (k === "NamedView") { const q = [num(), num(), num(), num()]; named.push({ box: q, name: str() }); } else if (k === "Text") { const [x, y] = asc(); text(x, y, str()); }
          else if (k === "ColorMap") { const n = num(); pal = Array.from({ length: n }, () => { const q = [num(), num(), num()]; num(); return q; }); } else if (k === "Circle") { const [x, y] = asc(), r = num(); arc(x, y, r); }
          else if (k === "Viewport") { ws(); view = null; if (b[p] !== 41) { const nm = str(); ws(); if (b[p] === 40) { p++; while (b[p] > 64) p++; const n = num(), c = Array.from({ length: n }, num), q = pts(c.reduce((a, z) => a + z, 0), asc), xs = q.filter((_, i) => !(i & 1)), ys = q.filter((_, i) => i & 1); view = { name: nm, box: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)], m: 0, k: 0 }; ws(); while (b[p] === 41) { p++; ws(); if (b[p] === 40) break; } if (b[p] === 40 && T.decode(b.subarray(p + 1, p + 6)) === "Units") { p += 6; Object.assign(view, units()); } views.push(view); } } }
          p = end; past(); break; }
        default: throw 0;
      }
    }
  } catch (e) { if (e?.message === "packed") throw new Error("This DWF is in a very old packed form. Save it again as DWG, DXF, DWFx or PDF."); ok = false; }
  return { items, views, named, title, ok, at: p / b.length };
}
export async function readDwf(b) {
  if (b[12] !== 0x50 || b[13] !== 0x4b) { const r = parseW2d(b); return [{ name: r.title || "Sheet", ...r }]; }
  const Z = await unzip(b.subarray(12)), out = [], sections = [...Z.keys()].filter((k) => /ePlot.*\/descriptor\.xml$/i.test(k)); let order = 0;
  for (const k of sections) { const x = new DOMParser().parseFromString(T.decode(await Z.get(k)()), "text/xml"), page = x.documentElement, dir = k.replace(/[^/]*$/, ""), g = [...x.getElementsByTagName("*")].filter((e) => /w2d/i.test(e.getAttribute("mime") || "") && !/overlay|markup/i.test(e.getAttribute("role") || "")).map((e) => (e.getAttribute("href") || "").replace(/\\/g, "/")).map((h) => (Z.has(h) ? h : [...Z.keys()].find((q) => q.endsWith("/" + h.split("/").pop())))).filter(Boolean); if (!g.length) { const h = [...Z.keys()].find((q) => q.startsWith(dir) && /\.w2d$/i.test(q)); if (h) g.push(h); } let best = null; for (const h of new Set(g)) { let r; try { r = parseW2d(await Z.get(h)()); } catch (e) { if (!best) best = { err: e }; continue; } if (!best?.items || r.items.length > best.items.length) best = r; } if (best?.items) out.push({ ...best, name: page.getAttribute("name") || best.title || `Sheet ${out.length + 1}`, order: +page.getAttribute("plotOrder") || ++order }); else if (best?.err && sections.length === 1) throw best.err; }
  if (!out.length) throw new Error(sections.length ? "I couldn't find a flat drawing in that DWF." : "That DWF holds a 3D model, not a floor plan."); return out.sort((a, c) => a.order - c.order);
}
