import PAGE from "./client.html";
export const STAGES = [["dir", "Direction", "Is this the right mood, layout and camera? Colours and small details come later."], ["clay", "Clay", "Please look only at the shapes, sizes and camera. There is no colour or real light on purpose."], ["light", "Light and materials", "Now look at colours, materials and light. After you approve this, I render the final pictures."]];
const js = (o) => JSON.stringify(o).replace(/</g, "\\u003c").replace(/\u2028|\u2029/g, " ");
export const page = (d, font) => PAGE.replace("/*TITLE*/", () => String(d.project).replace(/[<>&]/g, "")).replace("/*FONT*/", () => font).replace("/*DATA*/null", () => js(d));
// Turns the client's message back into pins and a to-do list.
export function readReply(text, names = []) {
  const o = { ref: (text.match(/\(ref ([a-z0-9]+)\)/i) || [])[1] || "", who: (text.match(/^From (.+), \d/m) || [])[1] || "", stages: [] }; let st = null, shot = ""; for (const raw of text.split(/\r?\n/)) { const l = raw.replace(/^[>\s]+/, "").trim(); if (!l) continue; const pic = l.match(/^Picture: (.*)$/); if (pic) { shot = pic[1]; continue; } const s = STAGES.find((s) => l.toUpperCase().startsWith(s[1].toUpperCase() + ":")); if (s) { o.stages.push((st = { k: s[0], name: s[1], ok: /approved/i.test(l), list: [] })); shot = ""; continue; } if (!st) continue; const c = l.match(/^(\d+)\.\s+(.*?)\s*\[(\d+),\s*(\d+)\]$/); if (c) st.list.push({ n: +c[1], t: c[2], x: Math.min(100, +c[3]), y: Math.min(100, +c[4]), shot }); else if (!/^From /.test(l)) shot = l; } return o;
}
