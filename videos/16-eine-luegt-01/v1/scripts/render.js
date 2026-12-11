// Rendert index.html Bild für Bild (30 fps) und muxt mit renders/mix.wav zu renders/eine-luegt-01.mp4
// Usage: node scripts/render.js
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const path = require("path");
const ROOT = path.resolve(__dirname, "..");
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on("pageerror", (e) => console.error("PAGEERROR", e.message));
  await p.goto("file://" + path.join(ROOT, "index.html"));
  await p.evaluate(() => window.ready);
  const { fps, total } = await p.evaluate(() => ({ fps: TL.fps, total: TL.total }));
  const frames = Math.round(total * fps);
  const out = path.join(ROOT, "renders", "eine-luegt-01.mp4");
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "png", "-i", "-",
    "-i", path.join(ROOT, "renders", "mix_master.wav"),
    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", String(fps),
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
  for (let f = 0; f < frames; f++) {
    await p.evaluate((t) => window.seek(t), f / fps);
    const buf = await p.screenshot({ type: "png" });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    if (f % 150 === 0) console.log(`frame ${f}/${frames}`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on("close", r));
  await b.close();
  console.log("done", out);
})();
