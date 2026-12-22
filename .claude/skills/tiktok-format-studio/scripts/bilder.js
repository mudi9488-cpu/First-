// Schnelle Prüfbilder ohne Render: node bilder.js <projekt> <ausgabe.jpg> <t1,t2,...|alle:N> [spalten]
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
(async () => {
  const [P, out, ts, cols = 6] = process.argv.slice(2), T = { html: 'text/html', js: 'text/javascript', woff2: 'font/woff2', json: 'application/json' };
  const srv = http.createServer((q, r) => { const f = path.join(P, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  pg.on('console', m => m.type() === 'error' && console.log('KONSOLE', m.text().slice(0, 400))); pg.on('pageerror', e => console.log('FEHLER', e.message));
  await pg.goto(`http://localhost:${srv.address().port}/index.html`); await pg.waitForFunction('window.__bereit||window.__fehler', null, { timeout: 60000 }); const err = await pg.evaluate('window.__fehler'); if (err) { console.log(err); process.exit(1); }
  const dur = await pg.evaluate('TL.dur'); let L = ts.startsWith('alle:') ? Array.from({ length: +ts.slice(5) }, (_, i) => (i + .5) * dur / +ts.slice(5)) : ts.split(',').map(Number);
  const d = fs.mkdtempSync('/tmp/b_'), t0 = Date.now(); let i = 0; for (const t of L) { await pg.evaluate(t => zeige(t), t); await pg.screenshot({ path: `${d}/${String(i++).padStart(3, '0')}.jpg`, type: 'jpeg', quality: 88 }); }
  console.log(`${L.length} Bilder, ${((Date.now() - t0) / L.length).toFixed(0)} ms/Bild, Zeiten: ${L.map(x => x.toFixed(1)).join(' ')}`); await b.close(); srv.close();
  const w = L.length === 1 ? 1080 : 300; execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', '1', '-i', `${d}/%03d.jpg`, '-vf', `scale=${w}:-1,tile=${Math.min(cols, L.length)}x${Math.ceil(L.length / cols)}:padding=4`, '-frames:v', '1', '-q:v', '3', out]);
})();
