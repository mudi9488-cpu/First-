// Profilbild: Habibo in Dreiviertelansicht vor warmem Gelb. Figur und Renderer kommen aus Folge 1.
import * as THREE from '../16-habibo-turtle/src/three.module.min.js';
import { Engine } from '../16-habibo-turtle/src/engine.js';
import { Turtle, FACE, clamp } from '../16-habibo-turtle/src/turtle.js';
const N = +(new URLSearchParams(location.search).get('w') || 1024), en = new Engine(N, N), s = new THREE.Scene(), T = new Turtle(); s.add(T.root);
const bg = document.createElement('canvas'); bg.width = bg.height = 1024; const x = bg.getContext('2d'), g = x.createRadialGradient(560, 470, 60, 512, 520, 760); g.addColorStop(0, '#ffd83c'); g.addColorStop(0.45, '#ffc01e'); g.addColorStop(0.8, '#ff9f0a'); g.addColorStop(1, '#f07c00'); x.fillStyle = g; x.fillRect(0, 0, 1024, 1024);
const bt = new THREE.CanvasTexture(bg); bt.colorSpace = THREE.SRGBColorSpace; s.background = bt;
// Boden fängt nur den Schatten
const fl = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ color: '#b34a00', opacity: 0.42 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; s.add(fl);
const hemi = new THREE.HemisphereLight('#fff8e6', '#ffdcae', 1.35); s.add(hemi);
const shadowLight = (c, i) => { const l = new THREE.DirectionalLight(c, i); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); Object.assign(l.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 0.5, far: 40 }); l.shadow.bias = -0.0006; l.shadow.normalBias = 0.035; s.add(l, l.target); l.target.position.set(0, 1, 0); return l; };
const key = shadowLight('#fff4e0', 2.0), dome = shadowLight('#fff8ec', 1.9);
for (const [c, i, p] of [['#ff9a1e', 2.4, [-7, 3.5, -5]], ['#ffc93a', 3.0, [7, 4.5, -5]]]) { const l = new THREE.DirectionalLight(c, i); l.position.set(...p); s.add(l); }
// Feineres Tuchmuster als im Film
{ const c = document.createElement('canvas'); c.width = c.height = 1024; const q = c.getContext('2d'); q.imageSmoothingEnabled = false; q.scale(4, 4); q.fillStyle = '#fdf8f0'; q.fillRect(0, 0, 256, 256); q.fillStyle = '#d3202c'; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const X = i * 64, Y = j * 64; q.fillRect(X + 6, Y + 6, 34, 34); q.beginPath(); q.moveTo(X + 40, Y + 6); q.lineTo(X + 60, Y + 6); q.lineTo(X + 40, Y + 26); q.fill(); q.beginPath(); q.moveTo(X + 6, Y + 40); q.lineTo(X + 26, Y + 40); q.lineTo(X + 6, Y + 60); q.fill(); q.fillRect(X + 40, Y + 40, 8, 8); }
  q.globalAlpha = 0.10; q.fillStyle = '#5a1010'; for (let i = 0; i < 256; i += 3) { q.fillRect(i, 0, 0.9, 256); q.fillRect(0, i, 256, 0.9); } const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; T.cloth.m.material.map = t; }
// Haltung + Miene
T.root.rotation.y = 0.5; T.walk(0, 0);
T.face({ ...FACE.neutral, eye: 1.05, browY: 0.02, curve: 0.5, w: 0.3 }, 0, 0.5, false); T.headTo(-0.03, -0.34, 0.12); T.cloth.pose(1.2, 0.03, 0.02, 0);
const bl = T.brows.find(b => b.s < 0).b, br = T.brows.find(b => b.s > 0).b; bl.rotation.z = -0.3; bl.position.y += 0.0; bl.position.x += 0.05; bl.position.z += 0.03; br.rotation.z = 0.5; br.position.y -= 0.07; br.position.x -= 0.02; br.position.z += 0.05;
const x0 = -0.24, x1 = 0.43, base = X => -0.545 + 0.03 * clamp((0.0 - X) / 0.24) ** 2 + 0.2 * clamp((X - x0) / (x1 - x0)) ** 2.4, th = X => 0.031 * Math.sqrt(clamp(1 - ((X - 0.095) / 0.335) ** 2, 0.05, 1)); T.mLine.set(x0, x1, X => base(X) + th(X), X => base(X) - th(X));
for (const { g, s: q } of T.tache) g.rotation.z = q > 0 ? 0.17 : -0.02;
const cam = new THREE.PerspectiveCamera(18.6, 1, 0.1, 100);
// Viele Aufnahmen mit wanderndem Licht mitteln: weiche Schatten, echte Abschattung in den Fugen, saubere Kanten
const M = +(new URLSearchParams(location.search).get('n') || 12), acc = new Float32Array(N * N * 3), cv = document.createElement('canvas'); cv.width = cv.height = N; const cx = cv.getContext('2d', { willReadFrequently: true }), lin = Float32Array.from({ length: 256 }, (_, i) => (i / 255) ** 2.2);
const hal = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
for (let i = 0; i < M; i++) { await new Promise(r => setTimeout(r, 0));
  const u = hal(i + 1, 2), v = hal(i + 1, 3), a = v * 6.283, r = Math.sqrt(u), e = hal(i + 1, 5) * 6.283, d = Math.sqrt(hal(i + 1, 7)) * 1.5;
  dome.position.set(Math.cos(a) * r * 12, 1 + Math.sqrt(1 - u * 0.96) * 12, Math.sin(a) * r * 12 + 3); key.position.set(4.6 + Math.cos(e) * d, 7.5 + Math.sin(e) * d, 8.5);
  cam.position.set(0.1, 2.0, 11.4); cam.lookAt(0.12, 1.36, 0); cam.setViewOffset(N, N, hal(i + 1, 2) - 0.5, hal(i + 1, 3) - 0.5, N, N); s.updateMatrixWorld(true);
  en.render(s, cam, { f0: 90, f1: 99, radius: 0.1, vig: 0.08, sat: 1.06, exp: 1.0 }); cx.drawImage(en.r.domElement, 0, 0); const p = cx.getImageData(0, 0, N, N).data; for (let j = 0, q = 0; j < p.length; j += 4) { acc[q++] += lin[p[j]]; acc[q++] += lin[p[j + 1]]; acc[q++] += lin[p[j + 2]]; }
}
const im = cx.createImageData(N, N); for (let j = 0, q = 0; j < im.data.length; j += 4) { for (let c = 0; c < 3; c++) im.data[j + c] = Math.round(255 * clamp(acc[q++] / M * 1.16) ** (1 / 2.2)); im.data[j + 3] = 255; } cx.putImageData(im, 0, 0);
window.png = () => cv.toDataURL('image/png'); window.ready = 1;
