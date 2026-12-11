// Statischer Mini-Server für die Komposition (ES-Module brauchen http://). Exportiert start(port) -> Promise<url>.
const http = require("http"), fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "..");
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".woff2": "font/woff2", ".png": "image/png", ".mp3": "audio/mpeg" };
function start(port = 8123) {
  return new Promise((res) => {
    const srv = http.createServer((req, rsp) => {
      const p = path.join(ROOT, decodeURIComponent(req.url.split("?")[0]));
      if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) {
        const idx = path.join(p, "index.html");
        if (p.startsWith(ROOT) && fs.existsSync(idx)) { rsp.writeHead(200, { "Content-Type": "text/html" }); return fs.createReadStream(idx).pipe(rsp); }
        rsp.writeHead(404); return rsp.end();
      }
      rsp.writeHead(200, { "Content-Type": TYPES[path.extname(p)] || "application/octet-stream" });
      fs.createReadStream(p).pipe(rsp);
    }).listen(port, "127.0.0.1", () => res({ url: `http://127.0.0.1:${port}/`, srv }));
  });
}
module.exports = { start };
if (require.main === module) start().then(({ url }) => console.log("serving", url));
