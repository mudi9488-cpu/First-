// Kontrollbilder: node scripts/stills.js <ausgabeordner> t1 t2 ...
const { chromium } = require("playwright");
const path = require("path");
const { start } = require("./serve");
(async () => {
  const [out, ...ts] = process.argv.slice(2);
  const { url, srv } = await start(8124);
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.error("PAGEERROR", e.message));
  p.on("console", (m) => { if (m.type() === "error") console.error("CONSOLE", m.text()); });
  await p.goto(url);
  await p.waitForFunction(() => window.ready === true, null, { timeout: 60000 });
  for (const t of ts) {
    await p.evaluate((t) => window.seek(t), parseFloat(t));
    await p.screenshot({ path: path.join(out, `t${String(t).padStart(5, "0")}.png`) });
  }
  await b.close(); srv.close();
})();
