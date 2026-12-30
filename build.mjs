// npm install && node build.mjs  -> one self-contained index.html
import { build } from "esbuild"; import fs from "node:fs";
const dir = process.argv[2] || ".";
const r = await build({ entryPoints: [`${dir}/src/app.js`], bundle: true, minify: true, format: "iife", target: "es2022", write: false, legalComments: "inline", loader: { ".json": "json", ".css": "text", ".bin": "base64", ".csv": "text", ".png": "dataurl", ".py": "text", ".bat": "text", ".html": "text" }, nodePaths: ["node_modules"], alias: { "cad-dwg": "./node_modules/ezpzfile-cad/dist/cad/dwg/index.js", "cad-dxf": "./node_modules/ezpzfile-cad/dist/cad/dxf/index.js" }, logLevel: "error", define: { "import.meta.url": '"file:///"' } });
let css = fs.readFileSync(`${dir}/src/style.css`, "utf8");
css = css.replace(/font\("([^"]+)"\)/g, (_, f) => `url(data:font/woff2;base64,${fs.readFileSync("node_modules/@fontsource/" + f).toString("base64")}) format("woff2")`);
const js = r.outputFiles[0].text.replace(/<\/script/gi, "<\\/script").replace(/<!--/g, "<\\!--");
fs.writeFileSync(`${dir}/index.html`, fs.readFileSync(`${dir}/src/page.html`, "utf8").replace("/*CSS*/", () => css).replace("/*JS*/", () => js));
console.log(dir, (fs.statSync(`${dir}/index.html`).size / 1024).toFixed(0) + " KB");
