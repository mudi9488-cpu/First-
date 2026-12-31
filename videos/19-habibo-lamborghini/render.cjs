// Bilder rendern.  node render.cjs stills <ordner> <breite> <t1,t2,…>   |   node render.cjs seg <datei.mp4> <breite> <vonBild> <bisBild>
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const T = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' }, SRC = path.join(__dirname, '..'), PAGE = path.basename(__dirname) + '/src/index.html', FPS = 30;
(async () => {
  const [mode, out, w, a, b] = process.argv.slice(2);
  const srv = http.createServer((q, r) => { const f = path.join(SRC, path.normalize(decodeURIComponent(q.url.split('?')[0]))); if (!f.startsWith(SRC) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1');
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await br.newPage({ viewport: { width: 540, height: 960 } });
  p.on('console', m => /GL Driver/.test(m.text()) || console.log('>', m.text())); p.on('pageerror', e => { console.log('FEHLER', e.stack || e.message); });
  await p.goto(`http://127.0.0.1:${srv.address().port}/${PAGE}?w=${w}`); await p.waitForFunction('window.ready', null, { timeout: 40000 });
  const get = async t => Buffer.from((await p.evaluate(t => window.grab(t), t)).split(',')[1], 'base64');
  if (mode === 'stills') { fs.mkdirSync(out, { recursive: true }); let ts = a === 'shots' ? await p.evaluate(() => window.SHOTS.map((s, i) => { const e = window.SHOTS[i + 1] ?? window.DUR; return +(s + (e - s) * 0.6).toFixed(3); })) : a.split(',').map(Number); let i = 0; const t0 = Date.now(); for (const t of ts) fs.writeFileSync(path.join(out, String(i++).padStart(3, '0') + '.jpg'), await get(t)); console.log(ts.length, 'Bilder', Math.round((Date.now() - t0) / ts.length), 'ms/Bild'); console.log(ts.join(' ')); }
  else { const n = Math.min(+b, Math.round(await p.evaluate('window.DUR') * FPS)), ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-threads', '1', out], { stdio: ['pipe', 'inherit', 'inherit'] }); for (let i = +a; i < n; i++) { if (!ff.stdin.write(await get(i / FPS))) await new Promise(r => ff.stdin.once('drain', r)); if (i % 60 === 0) console.log(i); } ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log('fertig', a, n); }
  await br.close(); srv.close();
})();
