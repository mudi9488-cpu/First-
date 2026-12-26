// Testbogen: node sheet.cjs <out.png> '<json-liste von shot-argumenten>'
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const T = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(__dirname, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 540, height: 960 } });
  p.on('console', m => console.log('>', m.text())); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto(`http://localhost:${srv.address().port}/test.html`); await p.waitForFunction('window.ready', null, { timeout: 30000 });
  const list = JSON.parse(process.argv[3]), out = [];
  for (const [i, a] of list.entries()) { const ms = await p.evaluate(a => window.shot(...a), a); const f = `${process.argv[2]}.${i}.jpg`; const u = await p.evaluate(() => document.querySelector('canvas').toDataURL('image/jpeg', .92)); fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64')); out.push(Math.round(ms)); }
  console.log('ms', out.join(' ')); await b.close(); srv.close();
})();
