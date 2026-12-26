// usage: node solid_check.mjs <engineDir> <compId> [everyNth=10] [fromFrame-toFrame]
// Renders sampled frames at low res and fails (exit 1) if any Person cuts through a solid prop (table, desk...). See kit.tsx "SOLID OBJECTS".
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import fs from "node:fs"; import path from "node:path"; import os from "node:os";
const [eng, id, nth = "10", range] = process.argv.slice(2);
const serveUrl = await bundle({ entryPoint: path.join(eng, process.env.ENTRY || "src/index.ts"), webpackOverride: (c) => c });
const pw = fs.readdirSync("/opt/pw-browsers").filter((d) => d.startsWith("chromium_headless_shell-")).map((d) => { const b = `/opt/pw-browsers/${d}`; const s = fs.readdirSync(b).find((x) => x.startsWith("chrome-headless-shell")); return `${b}/${s}/chrome-headless-shell`; })[0];
const gl = fs.readFileSync(path.join(eng, "../.gl-flag"), "utf8").trim();
const composition = await selectComposition({ serveUrl, id, browserExecutable: pw, chromiumOptions: { gl } });
const hits = new Set();
const browser = await openBrowser("chrome", { browserExecutable: pw, chromiumOptions: { gl } }), out = fs.mkdtempSync(path.join(os.tmpdir(), "solid-"));
const [lo, hi] = range ? range.split("-").map(Number) : [0, composition.durationInFrames - 1];
for (let fr = lo; fr <= Math.min(hi, composition.durationInFrames - 1); fr += Number(nth))
  await renderStill({ serveUrl, composition, frame: fr, output: path.join(out, "f.jpg"), imageFormat: "jpeg", scale: 0.2, puppeteerInstance: browser,
    onBrowserLog: (l) => { if (l.text.includes("[SOLID]")) hits.add(l.text.replace(/frame \d+/, `frame ${fr}`)); } });
await browser.close({ silent: true });
if (hits.size) { console.log([...hits].sort((a, b) => Number(a.split(" ")[2].slice(0, -1)) - Number(b.split(" ")[2].slice(0, -1))).join("\n")); console.log(`SOLID CHECK FAILED: ${hits.size} clipping hits in ${id}`); process.exit(1); }
console.log(`SOLID CHECK OK: ${id} (every ${nth}th frame)`);
