// Lets Node read the .json files the app bundles.
import { registerHooks } from "node:module"; import fs from "node:fs"; registerHooks({ load(u, c, n) { return u.endsWith(".json") ? { format: "module", shortCircuit: true, source: "export default " + fs.readFileSync(new URL(u), "utf8") } : n(u, c); } });
