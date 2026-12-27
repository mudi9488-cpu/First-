// node render.cjs <ausgabe.png> [breite] [aufnahmen]
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const R = path.join(__dirname, '..'), M = { '.html': 'text/html', '.js': 'text/javascript' };
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(R, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(R) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': M[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
  await new Promise(r => srv.once('listening', r));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(); p.on('pageerror', e => console.log('FEHLER', e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/${path.basename(__dirname)}/index.html?w=${process.argv[3] || 1024}&n=${process.argv[4] || 12}`, { waitUntil: 'commit' }); await p.waitForFunction('window.ready', null, { timeout: 240000 });
  fs.writeFileSync(process.argv[2], Buffer.from((await p.evaluate(() => window.png())).split(',')[1], 'base64')); await b.close(); srv.close();
})();
