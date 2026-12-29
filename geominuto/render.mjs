// Uso: node geominuto/render.mjs <video> <start> <end> <outDir> [workers]
import { chromium } from "playwright";
import fs from "node:fs"; import path from "node:path";
const [video, a, b, outDir, w = "3"] = process.argv.slice(2);
const start = +a, end = +b, workers = +w;
const S = path.resolve(path.dirname(new URL(import.meta.url).pathname), "sites", video);
fs.mkdirSync(outDir, { recursive: true });
const browser = await chromium.launch({ args: ["--allow-file-access-from-files"], ...(process.env.PW_CHANNEL ? { channel: process.env.PW_CHANNEL } : {}) });
const all = []; for (let f = start; f < end; f++) all.push(f);
const t0 = Date.now(); let done = 0;
const work = async (k) => {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on("pageerror", (e) => console.error("PAGE ERROR", e.message));
  await page.goto(`file://${S}/index.html`);
  const mine = all.slice(Math.floor((all.length * k) / workers), Math.floor((all.length * (k + 1)) / workers));
  let first = true;
  const m2 = await page.evaluate(() => typeof shot === "function"); // motor 2: el lienzo entrega el JPEG directo
  if (m2) { for (const f of mine) { fs.writeFileSync(`${outDir}/f${String(f).padStart(5, "0")}.jpg`, Buffer.from(await page.evaluate((f) => shot(f, 0.92), f), "base64")); if (++done % 200 === 0) console.log(`${done}/${all.length} ${((Date.now() - t0) / done).toFixed(0)} ms/f`); } return; }
  for (const f of mine) {
    await page.evaluate((f) => renderAt(f), f);
    if (first) { await page.waitForTimeout(1500); first = false; } else await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => r())));
    await page.screenshot({ path: `${outDir}/f${String(f).padStart(5, "0")}.jpg`, type: "jpeg", quality: 90 });
    if (++done % 200 === 0) console.log(`${done}/${all.length} ${((Date.now() - t0) / done).toFixed(0)} ms/f`);
  }
};
await Promise.all(Array.from({ length: workers }, (_, k) => work(k)));
console.log(`ok ${all.length} frames ${((Date.now() - t0) / 1000).toFixed(0)}s`);
await browser.close();
