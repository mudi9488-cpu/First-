// Einzelbilder zur Kontrolle: node scripts/stills.js <ausgabeordner> t1 t2 ...
const { chromium } = require("playwright");
const path = require("path");
(async () => {
  const [out, ...ts] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on("pageerror", (e) => console.error("PAGEERROR", e.message));
  await p.goto("file://" + path.resolve(__dirname, "..", "index.html"));
  await p.evaluate(() => window.ready);
  for (const t of ts) {
    await p.evaluate((t) => window.seek(t), parseFloat(t));
    await p.screenshot({ path: path.join(out, `t${String(t).padStart(5, "0")}.png`) });
  }
  await b.close();
})();
