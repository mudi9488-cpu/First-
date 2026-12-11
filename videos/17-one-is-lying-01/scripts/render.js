// Rendert die Komposition Bild für Bild (30 fps) mit N parallelen Browsern und muxt renders/mix_master.wav dazu.
// Usage: node scripts/render.js [workers]
const { chromium } = require("playwright");
const { spawn, execFileSync } = require("child_process");
const fs = require("fs"), path = require("path");
const { start } = require("./serve");
const ROOT = path.resolve(__dirname, "..");
const R = path.join(ROOT, "renders");
async function part(url, from, to, fps, file) {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.error("PAGEERROR", e.message));
  await p.goto(url);
  await p.waitForFunction(() => window.ready === true, null, { timeout: 60000 });
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "png", "-i", "-",
    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-r", String(fps), file], { stdio: ["pipe", "inherit", "inherit"] });
  for (let f = from; f < to; f++) {
    await p.evaluate((t) => window.seek(t), f / fps);
    const buf = await p.screenshot({ type: "png" });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    if ((f - from) % 300 === 0) console.log(`${path.basename(file)}: ${f - from}/${to - from}`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on("close", r));
  await b.close();
}
(async () => {
  const W = parseInt(process.argv[2] || "3");
  const tl = fs.readFileSync(path.join(ROOT, "timeline.js"), "utf8");
  const TL = JSON.parse(tl.slice(tl.indexOf("=") + 1).trim().replace(/;$/, ""));
  const frames = Math.round(TL.total * TL.fps);
  const { url, srv } = await start(8125);
  const per = Math.ceil(frames / W);
  const files = [];
  await Promise.all([...Array(W)].map((_, i) => {
    const f = path.join(R, `_part${i}.mp4`); files.push(f);
    return part(url, i * per, Math.min(frames, (i + 1) * per), TL.fps, f);
  }));
  srv.close();
  const list = path.join(R, "_parts.txt");
  fs.writeFileSync(list, files.map((f) => `file '${f}'`).join("\n"));
  const out = path.join(R, "one-is-lying-01.mp4");
  execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list, "-i", path.join(R, "mix_master.wav"),
    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out]);
  for (const f of files) fs.unlinkSync(f); fs.unlinkSync(list);
  console.log("done", out);
})();
