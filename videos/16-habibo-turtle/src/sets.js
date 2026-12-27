// Kulissen und Requisiten: Majlis, Dorf, Supermarkt.
import * as THREE from './three.module.min.js';
import { mat, mesh, ball, rng, lerp, clamp, smooth } from './turtle.js';
import { lights } from './engine.js';
export const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
export const cyl = (a, b, h, n, m, x = 0, y = 0, z = 0) => { const c = mesh(new THREE.CylinderGeometry(a, b, h, n), m); c.position.set(x, y, z); return c; };
export const FONT = '900 ', FAM = 'Montserrat';
export function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); draw(x, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.redraw = d => { x.clearRect(0, 0, w, h); d(x, w, h); t.needsUpdate = true; }; return t; }
export const text = (x, s, X, Y, size, color, align = 'center') => { x.font = `900 ${size}px ${FAM}`; x.fillStyle = color; x.textAlign = align; x.textBaseline = 'middle'; x.fillText(s, X, Y); };

/* ---------- Salat ---------- */
function leafGeo(seed, w, h, curl) {
  const r = rng(seed), g = new THREE.PlaneGeometry(1, 1, 7, 6), p = g.getAttribute('position'), off = r() * 6;
  for (let i = 0; i < p.count; i++) { const u = p.getX(i) * 2, v = p.getY(i) + 0.5, W = w * Math.sin(Math.PI * (0.16 + 0.68 * v)) , ruff = (0.35 + v) * 0.12 * (Math.abs(u) + v * 0.6);
    p.setXYZ(i, u * W, v * h * (1 - 0.12 * u * u), -curl * v * v * h + 0.34 * W * u * u + ruff * Math.sin(u * 7 + v * 9 + off)); }
  g.computeVertexNormals(); return g;
}
export function lettuce(seed = 1) {
  const g = new THREE.Group(), cols = ['#4fae2e', '#74c93b', '#9ddf55', '#c9f07f'];
  [[8, 0.62, 1.0, 0.75, 0.62], [7, 0.55, 1.0, 0.38, 0.34], [6, 0.46, 0.98, 0.02, 0.16], [4, 0.38, 0.92, -0.25, 0.05]].forEach(([n, w, h, curl, tilt], k) => { for (let i = 0; i < n; i++) { const m = mesh(leafGeo(seed * 31 + k * 9 + i, w, h, curl), mat(cols[k], { side: THREE.DoubleSide })), q = new THREE.Group(); m.rotation.x = 0; m.position.z = 0.16 - k * 0.03; m.rotation.set(tilt * 1.0, 0, 0); m.scale.z = -1; q.add(m); q.rotation.y = (i + k * 0.5) / n * Math.PI * 2; g.add(q); } });
  const core = ball(0.36, mat('#d9f59a'), 1, 1.1, 1, 9, 7); core.position.y = 0.42; g.add(core); return g;
}
export function priceTag(label = '$6.99') {
  const g = new THREE.Group(), t = canvasTex(512, 300, (x, w, h) => { x.fillStyle = '#ffd92e'; x.fillRect(0, 0, w, h); x.fillStyle = '#e02020'; x.fillRect(0, 0, w, 62); text(x, 'FRESH!', w / 2, 34, 44, '#fff'); text(x, label, w / 2, 186, 158, '#17120c'); });
  const face = new THREE.MeshLambertMaterial({ map: t, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: 0.18 }), side = mat('#fff6d0'), b = new THREE.Mesh(new THREE.BoxGeometry(1.24, 0.73, 0.05), [side, side, side, side, face, side]); b.castShadow = true; b.position.y = -0.42; g.add(b);
  const s = cyl(0.012, 0.012, 0.3, 5, mat('#ffffff'), 0, 0.06, 0); g.add(s); return g;
}
export function plant(n = 9, h = 1.7, seed = 2, cols = ['#3f9e4a', '#57b856', '#2f8b52']) {
  const g = new THREE.Group(), r = rng(seed); for (let i = 0; i < n; i++) { const l = mesh(new THREE.OctahedronGeometry(1, 0), mat(cols[i % 3])); const s = h * (0.6 + r() * 0.5); l.scale.set(0.2 * h * 0.6, s * 0.5, 0.07 * h); const q = new THREE.Group(); l.position.y = s * 0.5; q.add(l); q.rotation.set(0.25 + r() * 0.55, i / n * 6.28, 0, 'YXZ'); g.add(q); } return g;
}
export const pot = (c, r = 0.55, h = 0.9) => { const g = new THREE.Group(); g.add(cyl(r, r * 0.72, h, 10, mat(c), 0, h / 2, 0), cyl(r * 1.12, r * 1.12, 0.18, 10, mat(new THREE.Color(c).multiplyScalar(1.12)), 0, h, 0)); return g; };
function rugTex() {
  return canvasTex(1024, 1024, (x, w, h) => {
    x.fillStyle = '#c8322f'; x.fillRect(0, 0, w, h); const fr = (a, c) => { x.fillStyle = c; x.fillRect(a, a, w - 2 * a, h - 2 * a); };
    fr(26, '#f5d9a0'); fr(44, '#1f6f78'); fr(150, '#f5d9a0'); fr(166, '#d8443a');
    const dia = (X, Y, a, b, c) => { x.fillStyle = c; x.beginPath(); x.moveTo(X, Y - b); x.lineTo(X + a, Y); x.lineTo(X, Y + b); x.lineTo(X - a, Y); x.fill(); };
    for (let i = 0; i < 12; i++) { const p = 97 + i * 75.4; for (const [X, Y] of [[p, 97], [p, h - 97], [97, p], [w - 97, p]]) { dia(X, Y, 34, 40, '#f2b63c'); dia(X, Y, 18, 22, '#c8322f'); } }
    dia(w / 2, h / 2, 300, 330, '#f2b63c'); dia(w / 2, h / 2, 268, 296, '#1f6f78'); dia(w / 2, h / 2, 190, 210, '#f5d9a0'); dia(w / 2, h / 2, 150, 166, '#d8443a'); dia(w / 2, h / 2, 70, 80, '#f2b63c');
    for (const [a, b] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) { dia(w / 2 + a * 255, h / 2 + b * 255, 80, 80, '#f2b63c'); dia(w / 2 + a * 255, h / 2 + b * 255, 48, 48, '#1f6f78'); }
    x.globalAlpha = 0.06; x.fillStyle = '#000'; for (let i = 0; i < h; i += 8) x.fillRect(0, i, w, 3); });
}
export function archShape(w, h) { const s = new THREE.Shape(), r = w / 2; s.moveTo(-r, 0); s.lineTo(-r, h - r); s.bezierCurveTo(-r, h - r * 0.35, -r * 0.45, h - r * 0.15, 0, h); s.bezierCurveTo(r * 0.45, h - r * 0.15, r, h - r * 0.35, r, h - r); s.lineTo(r, 0); s.closePath(); return s; }
export function lantern(c = '#ffb43a') { const g = new THREE.Group(), br = mat('#a8651c'), gl = new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(1.5) }); g.add(cyl(0.02, 0.02, 4, 5, br, 0, 2.5, 0), mesh(new THREE.ConeGeometry(0.42, 0.4, 6), br), cyl(0.32, 0.2, 0.7, 6, gl, 0, -0.52, 0), cyl(0.24, 0.3, 0.12, 6, br, 0, -0.92, 0)); for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; const b = box(0.045, 0.74, 0.045, br, Math.sin(a) * 0.29, -0.52, Math.cos(a) * 0.29); g.add(b); } return g; }

/* ---------- 1. Majlis ---------- */
export function home() {
  const s = new THREE.Scene(); s.background = new THREE.Color('#6fcfd0'); const L = lights(s, { size: 10 });
  const fl = mesh(new THREE.PlaneGeometry(40, 30), mat('#ee7f4b'), false); fl.rotation.x = -Math.PI / 2; s.add(fl);
  const rug = mesh(new THREE.BoxGeometry(11, 0.08, 9), [0, 0, 1, 0, 0, 0].map(k => k ? new THREE.MeshLambertMaterial({ map: rugTex() }) : mat('#f5d9a0'))); rug.position.set(0, 0.0, 0.6); s.add(rug);
  const wall = mesh(new THREE.PlaneGeometry(44, 18), mat('#58bcc0'), false); wall.position.set(0, 9, -9); s.add(wall);
  s.add(box(44, 0.7, 0.3, mat('#f7e6b8'), 0, 0.35, -8.8));
  for (const x of [-6.2, 0.2, 6.6]) { const f = mesh(new THREE.ExtrudeGeometry(archShape(4, 6.8), { depth: 0.3, bevelEnabled: false }), mat('#f7e6b8')); f.position.set(x, 2.2, -8.95); s.add(f); const w = new THREE.Mesh(new THREE.ShapeGeometry(archShape(3.2, 6)), new THREE.MeshBasicMaterial({ color: '#bfeeff' })); w.position.set(x, 2.55, -8.62); s.add(w); for (const a of [-0.55, 0.55]) s.add(box(0.12, 5.2, 0.1, mat('#f7e6b8'), x + a, 5, -8.6)); s.add(box(3.2, 0.12, 0.1, mat('#f7e6b8'), x, 4.6, -8.6)); const pl = ball(1.1, new THREE.MeshBasicMaterial({ color: '#8fdc9a' }), 1, 1, 0.1); pl.position.set(x - 0.5, 3.2, -8.63); s.add(pl); }
  // Sitzkissen (Majlis)
  const reds = ['#d13a34', '#e35a3c']; for (let i = 0; i < 7; i++) { const x = -10.5 + i * 3.5; s.add(box(3.3, 0.9, 2.2, mat(reds[i % 2]), x, 0.45, -7.2), box(3.3, 0.16, 2.24, mat('#f2b63c'), x, 0.8, -7.2), box(3.1, 1.5, 0.55, mat(reds[(i + 1) % 2]), x, 1.7, -8.1)); const k = box(0.95, 0.95, 0.4, mat(i % 2 ? '#1f8a8c' : '#f2b63c'), x + 0.7, 1.4, -7.5); k.rotation.set(-0.25, 0.15, 0.785); s.add(k); }
  // Teetisch
  const br = mat('#d99a2b'), tb = new THREE.Group(); tb.add(cyl(1.5, 1.5, 0.12, 14, br, 0, 0.95, 0), cyl(1.0, 1.15, 0.9, 8, mat('#8a4a1f'), 0, 0.45, 0)); const tp = new THREE.Group(); tp.add(ball(0.42, br, 1, 1.05, 1, 10, 8), mesh(new THREE.ConeGeometry(0.24, 0.5, 8), br)); tp.children[1].position.y = 0.6; const sp = cyl(0.05, 0.1, 0.7, 6, br, 0.5, 0.15, 0); sp.rotation.z = -0.8; const hd = mesh(new THREE.TorusGeometry(0.28, 0.05, 5, 10), br); hd.position.set(-0.45, 0.05, 0); tp.add(sp, hd); tp.position.set(-0.2, 1.4, 0); tb.add(tp); for (const [x, z] of [[0.7, 0.5], [0.9, -0.3]]) tb.add(cyl(0.15, 0.11, 0.34, 8, mat('#d9642a', { transparent: true, opacity: 0.9 }), x, 1.18, z)); tb.position.set(-4.6, 0, -3.2); s.add(tb);
  const pp = pot('#e2703a', 0.8, 1.3); pp.add(plant(11, 3, 4)); pp.children[2].position.y = 1.2; pp.position.set(5.6, 0, -4.8); s.add(pp);
  for (const [x, y, z] of [[-3.1, 6.2, -5], [3.3, 6.9, -5.6], [8, 6, -4]]) { const l = lantern(); l.position.set(x, y, z); s.add(l); }
  const lt = lettuce(1), tag = priceTag(); tag.position.set(0.05, 1.2, 1.12); lt.add(tag); s.add(lt);
  return { s, L, lettuce: lt, tag };
}

/* ---------- Kamel ---------- */
export function camel() {
  const g = new THREE.Group(), c = mat('#dca35a'), d = mat('#b97d3c'), dk = mat('#4a2c14'), cream = mat('#f3dcae');
  g.add(ball(1.55, c, 0.9, 0.85, 1.35, 11, 8)); g.children[0].position.y = 3.6; const hp = mesh(new THREE.ConeGeometry(1.05, 1.6, 8), c); hp.position.set(0, 5.1, -0.3); g.add(hp);
  const bl = ball(1.6, mat('#d13a34'), 0.94, 0.8, 0.62, 12, 8); bl.position.set(0, 3.78, -0.3); g.add(bl); const b2 = ball(1.62, mat('#f2b63c'), 0.93, 0.8, 0.42, 12, 8); b2.position.set(0, 3.8, -0.3); g.add(b2);
  for (const [x, z] of [[-0.8, 1.2], [0.8, 1.2], [-0.8, -1.5], [0.8, -1.5]]) g.add(cyl(0.3, 0.18, 3, 7, c, x, 1.5, z), cyl(0.3, 0.34, 0.25, 8, d, x, 0.12, z + 0.05));
  const nk = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0, 3.6, 1.6], [0, 3.5, 2.7], [0, 4.6, 3.2], [0, 5.9, 3.3]].map(v => new THREE.Vector3(...v))), 10, 0.52, 8), c); g.add(nk);
  const h = new THREE.Group(); h.position.set(0, 6.15, 3.35); g.add(h); h.add(ball(0.72, c, 0.95, 0.9, 1.0, 11, 8)); const sn = ball(0.6, cream, 1.0, 0.78, 1.15, 11, 8); sn.position.set(0, -0.28, 0.75); h.add(sn);
  const jaw = ball(0.5, cream, 1.05, 0.5, 1.1, 10, 7); jaw.position.set(0, -0.68, 0.72); h.add(jaw); const mouth = ball(0.45, dk, 1.12, 0.12, 1.12, 10, 6); mouth.position.set(0, -0.56, 0.84); h.add(mouth);
  const teeth = box(0.5, 0.16, 0.08, mat('#fff6dd'), 0, -0.55, 1.28); h.add(teeth);
  for (const k of [-1, 1]) { const n = ball(0.07, dk, 0.7, 1.3, 0.5); n.position.set(k * 0.18, -0.1, 1.38); h.add(n); const e = new THREE.Group(); e.position.set(k * 0.5, 0.18, 0.5); e.rotation.y = k * 0.35; const eb = ball(0.27, new THREE.MeshLambertMaterial({ color: '#0b0a0d' }), 0.9, 1, 0.5, 14, 10), w = ball(0.065, new THREE.MeshBasicMaterial({ color: '#fff' }), 1, 1.2, 0.4); w.position.set(-0.07, 0.02, 0.135); const lid = mesh(new THREE.SphereGeometry(0.3, 14, 6, 0, 6.283, 0, 1.45), d); lid.scale.z = 0.62; lid.rotation.x = 0.1; e.add(eb, w, lid); for (let i = -1; i <= 1; i++) { const l = box(0.03, 0.14, 0.03, dk, i * 0.12, 0.06, 0.2); l.rotation.set(0.9, 0, -i * 0.5); e.add(l); } h.add(e); const ear = mesh(new THREE.ConeGeometry(0.17, 0.5, 6), c); ear.position.set(k * 0.58, 0.72, -0.1); ear.rotation.z = -k * 0.5; h.add(ear); const ts = cyl(0.03, 0.12, 0.45, 6, mat('#d13a34'), k * 0.74, -0.35, 0.2); h.add(ts); }
  const tf = ball(0.4, d, 1, 0.8, 1, 8, 6); tf.position.set(0, 0.62, -0.05); h.add(tf); const br = mesh(new THREE.TorusGeometry(0.62, 0.05, 6, 14), mat('#d13a34')); br.position.set(0, -0.2, 0.52); br.scale.y = 0.88; h.add(br);
  return { g, h, jaw, mouth };
}
export function palm(h = 5, seed = 1) { const g = new THREE.Group(), r = rng(seed); const n = 7; for (let i = 0; i < n; i++) { const c = cyl(0.24, 0.32, h / n + 0.08, 7, mat(i % 2 ? '#a86a35' : '#935a2b')); c.position.set(0.1 * i * i * 0.09, (i + 0.5) * h / n, 0); g.add(c); } const top = new THREE.Group(); top.position.set(0.32, h, 0); for (let i = 0; i < 9; i++) { const geo = new THREE.PlaneGeometry(0.75, 3, 2, 6), p = geo.getAttribute('position'); for (let k = 0; k < p.count; k++) { const v = p.getY(k) / 3 + 0.5, x = p.getX(k); p.setXYZ(k, x * Math.sin(Math.PI * clamp(v * 0.85 + 0.12)), 0.75 * Math.sin(v * 2.4) - 1.2 * v * v - Math.abs(x) * 0.6, v * 2.7); } geo.computeVertexNormals(); const l = mesh(geo, mat(i % 2 ? '#3f9e4a' : '#5bb84c', { side: THREE.DoubleSide })); l.rotation.y = i / 9 * 6.283 + r() * 0.3; top.add(l); } for (let i = 0; i < 4; i++) { const c = ball(0.17, mat('#8a4a1f')); c.position.set(Math.sin(i * 1.6) * 0.25, -0.15, Math.cos(i * 1.6) * 0.25); top.add(c); } g.add(top); return g; }
function goat(c = '#fbf3e4') { const g = new THREE.Group(), m = mat(c), d = mat('#5a4030'); const b = ball(0.62, m, 0.8, 0.8, 1.2, 9, 7); b.position.y = 0.95; g.add(b); const h = ball(0.34, m, 0.85, 0.95, 1.15, 8, 6); h.position.set(0, 1.5, 0.85); g.add(h); for (const x of [-0.28, 0.28]) { for (const z of [-0.4, 0.45]) g.add(cyl(0.1, 0.08, 0.7, 6, d, x, 0.35, z)); const o = mesh(new THREE.ConeGeometry(0.07, 0.4, 5), d); o.position.set(x * 0.5, 1.92, 0.75); o.rotation.x = -0.4; g.add(o); const e = ball(0.055, new THREE.MeshBasicMaterial({ color: '#111' })); e.position.set(x * 0.72, 1.58, 1.12); g.add(e); } return g; }

/* ---------- 2. Dorf ---------- */
export function village() {
  const s = new THREE.Scene(); s.background = new THREE.Color('#ffd98c'); s.fog = new THREE.Fog('#ffd38a', 26, 75); const L = lights(s, { key: '#ffe0a0', ki: 2.7, dir: [-6, 8, 7], sky: '#fff0c8', ground: '#ffbe78', hi: 1.9, rim: '#ffb35a', ri: 1.2, size: 15 });
  const geo = new THREE.PlaneGeometry(130, 100, 44, 34), p = geo.getAttribute('position'), r = rng(8); for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), d = smooth(11, 24, Math.hypot(x, y * 0.95)); p.setZ(i, d * (1.6 * Math.sin(x * 0.19) + 1.7 * Math.cos(y * 0.17 + x * 0.09) + 2.2) + r() * 0.12 * d); } geo.computeVertexNormals(); const g = mesh(geo, mat('#f2b765')); g.rotation.x = -Math.PI / 2; s.add(g);
  const sun = new THREE.Mesh(new THREE.CircleGeometry(5.5, 32), new THREE.MeshBasicMaterial({ color: '#fff7d8', fog: false })); sun.position.set(-9, 19, -60); s.add(sun); const halo = new THREE.Mesh(new THREE.CircleGeometry(8.4, 32), new THREE.MeshBasicMaterial({ color: '#ffe9ae', fog: false })); halo.position.set(-9, 19, -60.5); s.add(halo);
  const clay = ['#e6a45c', '#d98f49', '#f0b872']; [[-9, -13, 4.5, 4], [-3.5, -16, 5, 5.5], [7, -14, 5.5, 4.4], [13, -17, 4.5, 6]].forEach(([x, z, w, h], i) => { const b = box(w, h, 4, mat(clay[i % 3]), x, h / 2, z); s.add(b); if (i % 2) { const d = mesh(new THREE.SphereGeometry(w * 0.42, 12, 6, 0, 6.283, 0, 1.571), mat('#fff3d8')); d.position.set(x, h, z); s.add(d); } else for (let k = 0; k < 4; k++) s.add(box(0.6, 0.6, 4.05, mat(clay[i % 3]), x - w / 2 + 0.35 + k * (w - 0.7) / 3, h + 0.3, z)); const dr = new THREE.Mesh(new THREE.ShapeGeometry(archShape(1.3, 2.4)), mat('#7a3f1b')); dr.position.set(x, 0, z + 2.03); s.add(dr); for (const k of [-1, 1]) { const w2 = new THREE.Mesh(new THREE.ShapeGeometry(archShape(0.6, 1)), mat('#1f6f78')); w2.position.set(x + k * w * 0.32, h * 0.58, z + 2.03); s.add(w2); } });
  [[-6.2, -7, 6, 1], [6.8, -8.5, 7, 2], [11, -6, 5.4, 3], [-12, -6, 6.4, 4], [2.4, -13, 8, 5]].forEach(([x, z, h, k]) => { const q = palm(h, k); q.position.set(x, 0, z); q.rotation.y = k * 1.7; s.add(q); });
  const field = new THREE.Group(); s.add(field); for (let i = 0; i < 6; i++) { field.add(box(0.95, 0.14, 9, mat('#a8672f'), -6.2 + (i > 2 ? i + 2.35 : i) * 1.52, 0.05, 1.5)); for (let k = 0; k < 6; k++) { const l = lettuce(i * 7 + k + 2); l.scale.setScalar(0.5); l.position.set(-6.2 + (i > 2 ? i + 2.35 : i) * 1.52, 0.1, -2.3 + k * 1.5); l.rotation.y = k * 1.3 + i; field.add(l); } }
  const goats = [[-4.2, -4.9, 0.5], [4.6, -4.4, -0.4], [7.4, 1.0, -1.2], [-7.6, 0.8, 1.1]].map(([x, z, a], i) => { const q = goat(i % 2 ? '#c98f5a' : '#fbf3e4'); q.position.set(x, 0, z); q.rotation.y = a; s.add(q); return q; });
  const well = new THREE.Group(); well.add(cyl(1.0, 1.1, 1.0, 10, mat('#cfa77a'), 0, 0.5, 0), cyl(0.8, 0.8, 0.05, 10, mat('#2fb7c9'), 0, 0.98, 0), box(0.14, 2.2, 0.14, mat('#7a3f1b'), -0.95, 1.4, 0), box(0.14, 2.2, 0.14, mat('#7a3f1b'), 0.95, 1.4, 0)); const rf = mesh(new THREE.ConeGeometry(1.6, 0.9, 4), mat('#d13a34')); rf.position.y = 2.85; rf.rotation.y = 0.785; well.add(rf); well.position.set(1.8, 0, -7); s.add(well);
  const cm = camel(); cm.g.position.set(-3, 0, -9); s.add(cm.g);
  return { s, L, field, goats, camel: cm, well };
}

/* ---------- 3. Supermarkt ---------- */
export function market() {
  const s = new THREE.Scene(); s.background = new THREE.Color('#8fdcdf'); const L = lights(s, { size: 13, dir: [3, 9, 8] });
  const ft = canvasTex(512, 512, (x) => { for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { x.fillStyle = (i + j) % 2 ? '#fdeec3' : '#f9dfa0'; x.fillRect(i * 128, j * 128, 128, 128); x.strokeStyle = '#eccb84'; x.lineWidth = 4; x.strokeRect(i * 128, j * 128, 128, 128); } }); ft.wrapS = ft.wrapT = THREE.RepeatWrapping; ft.repeat.set(9, 7);
  const fl = mesh(new THREE.PlaneGeometry(72, 56), new THREE.MeshLambertMaterial({ map: ft }), false); fl.rotation.x = -Math.PI / 2; s.add(fl);
  const wall = mesh(new THREE.PlaneGeometry(90, 24), mat('#4fb3b8'), false); wall.position.set(0, 12, -15); s.add(wall);
  const r = rng(5), cols = ['#ff6b4a', '#ffc53a', '#38b48b', '#4d8dff', '#ff8fb3', '#fff1d0', '#8f5be0']; const bg = new THREE.BoxGeometry(1, 1, 1), inst = [];
  for (const x0 of [-22, -11, 0, 11, 22]) { s.add(box(10, 7.4, 0.4, mat('#2f8f95'), x0, 3.7, -10.7)); for (let y = 0; y < 4; y++) { s.add(box(10, 0.2, 1.7, mat('#fff3d6'), x0, 0.3 + y * 1.85, -9.9)); let x = x0 - 4.7; while (x < x0 + 4.4) { const w = 0.45 + r() * 0.6, h = 0.7 + r() * 0.7; inst.push([x + w / 2, 0.4 + y * 1.85 + h / 2, -9.7 + r() * 0.3, w * 0.92, h, 0.9, cols[Math.floor(r() * 7)]]); x += w; } } s.add(box(10, 1.0, 0.5, mat(cols[(x0 / 11 + 2) % 5]), x0, 8.0, -9.8)); }
  const im = new THREE.InstancedMesh(bg, new THREE.MeshLambertMaterial({ flatShading: true }), inst.length), o = new THREE.Object3D(); inst.forEach(([x, y, z, w, h, d, c], i) => { o.position.set(x, y, z); o.scale.set(w, h, d); o.updateMatrix(); im.setMatrixAt(i, o.matrix); im.setColorAt(i, new THREE.Color(c)); }); im.frustumCulled = false; s.add(im);
  const lamps = new THREE.MeshBasicMaterial({ color: '#ffffff' }); for (const x of [-14, -5, 4, 13]) { const l = new THREE.Mesh(new THREE.BoxGeometry(5, 0.2, 0.9), lamps); l.position.set(x, 10.6, -4); s.add(l); }
  // Selbstbedienungskasse = der "Boss"
  const k = new THREE.Group(); s.add(k); const wht = mat('#f4f1ea'), navy = mat('#20304f'), teal = mat('#1f8a8c'), red = mat('#e4483a');
  k.add(box(3.4, 2.5, 2.6, navy, 0, 1.25, -0.2), box(3.7, 0.25, 2.9, wht, 0, 2.6, -0.2), box(3.5, 0.22, 2.66, red, 0, 0.4, -0.2)); const glass = new THREE.MeshBasicMaterial({ color: '#ff3b30' }); k.add(box(1.7, 0.06, 1.3, mat('#0e1420'), 0, 2.75, 0.2)); const las = [0, 1].map(i => { const b = new THREE.Mesh(new THREE.BoxGeometry(i ? 0.05 : 1.4, 0.03, i ? 1.0 : 0.05), glass); b.position.set(0, 2.79, 0.2); k.add(b); return b; });
  k.add(box(2.9, 1.5, 0.9, wht, 0, 3.4, -1.0)); const hd = new THREE.Group(); hd.position.set(0, 5.35, -0.65); hd.rotation.x = -0.06; k.add(hd); hd.add(box(3.9, 2.75, 0.55, navy), box(4.1, 0.2, 0.7, red, 0, 1.45, 0), box(4.1, 0.2, 0.7, red, 0, -1.45, 0));
  const scr = canvasTex(1024, 700, () => {}), sm = new THREE.MeshBasicMaterial({ map: scr }), screen = new THREE.Mesh(new THREE.PlaneGeometry(3.55, 2.43), sm); screen.position.z = 0.285; hd.add(screen);
  const slot = box(1.0, 0.16, 0.12, mat('#0e1420'), 0, 3.72, -0.52); k.add(slot); for (let i = 0; i < 5; i++) k.add(box(0.05, 0.5, 0.06, navy, -1.15 + i * 0.13, 3.4, -0.54)); k.add(box(0.7, 0.34, 0.1, teal, 1.0, 3.35, -0.53));
  const pole = cyl(0.07, 0.07, 1.7, 8, wht, 1.6, 7.5, -0.7), lampM = new THREE.MeshBasicMaterial({ color: '#4dff7a' }), lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.55, 12), lampM); lamp.position.set(1.6, 8.5, -0.7); k.add(pole, lamp, cyl(0.36, 0.36, 0.12, 12, navy, 1.6, 8.82, -0.7));
  const paper = new THREE.Group(); paper.position.set(0, 3.74, -0.46); k.add(paper);
  // Ablage
  const tray = new THREE.Group(); tray.position.set(4.6, 0, 0.1); s.add(tray); tray.add(box(5.0, 0.95, 4.9, navy, 0, 0.475, -0.6), box(5.3, 0.22, 5.2, mat('#c9d4dc'), 0, 1.0, -0.6), box(5.06, 0.18, 4.96, red, 0, 0.3, -0.6)); for (const x of [-2.4, 2.4]) tray.add(cyl(0.07, 0.07, 5.4, 8, wht, x, 3.7, -3.0));
  const st = canvasTex(1024, 256, (x, w, h) => { x.fillStyle = '#ffd92e'; x.fillRect(0, 0, w, h); x.fillStyle = '#17120c'; x.fillRect(14, 14, w - 28, h - 28); x.fillStyle = '#ffd92e'; x.fillRect(26, 26, w - 52, h - 52); text(x, 'BAGGING AREA', w / 2, h / 2 + 4, 112, '#17120c'); }), sign = mesh(new THREE.BoxGeometry(5.4, 1.35, 0.14), [0, 0, 0, 0, 1, 0].map(q => q ? new THREE.MeshLambertMaterial({ map: st, emissive: '#fff', emissiveMap: st, emissiveIntensity: 0.25 }) : mat('#17120c'))); sign.position.set(0, 6.0, -3.0); tray.add(sign);
  const wt = canvasTex(1024, 160, (x, w, h) => { x.fillStyle = '#ffd92e'; x.fillRect(0, 0, w, h); text(x, 'BAGGING AREA', w / 2, h / 2 + 4, 104, '#17120c'); }), fp = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 0.5), new THREE.MeshLambertMaterial({ map: wt })); fp.position.set(0, 0.66, 1.86); tray.add(fp);
  // Ausgang
  const ex = new THREE.Group(); ex.position.set(-17, 0, -6.4); s.add(ex); ex.add(box(0.5, 7, 0.6, wht, -3.4, 3.5, 0), box(0.5, 7, 0.6, wht, 3.4, 3.5, 0), box(7.3, 0.6, 0.6, wht, 0, 6.9, 0)); const dg = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 6.6), new THREE.MeshBasicMaterial({ color: '#23365f' })); dg.position.set(0, 3.3, -0.1); ex.add(dg); const moon = new THREE.Mesh(new THREE.CircleGeometry(0.7, 20), new THREE.MeshBasicMaterial({ color: '#fff3c4' })); moon.position.set(1.4, 5, -0.05); ex.add(moon); const et = canvasTex(512, 160, (x, w, h) => { x.fillStyle = '#1fae5a'; x.fillRect(0, 0, w, h); text(x, 'EXIT', w / 2, h / 2 + 4, 120, '#fff'); }); const es = new THREE.Mesh(new THREE.PlaneGeometry(3, 0.94), new THREE.MeshBasicMaterial({ map: et })); es.position.set(0, 7.9, 0.1); ex.add(es);
  const lt = lettuce(1), tag = priceTag(); tag.position.set(0.05, 1.2, 1.12); lt.add(tag); s.add(lt);
  // Bildschirm-Zustände
  let cur = ''; const setScreen = (id, fl = 0) => { const key = id + fl; if (key === cur) return; cur = key; const D = {
    hello: ['#1f8a8c', '#fff', ['WELCOME', '😐']], scan: ['#20508f', '#fff', ['PLEASE', 'SCAN ITEM']], unexp: [fl ? '#ff2d20' : '#8f1008', '#fff', ['UNEXPECTED', 'ITEM']], thanks: ['#1fae5a', '#fff', ['THANK', 'YOU']], take: ['#20508f', '#fff', ['PLEASE TAKE', 'YOUR TURTLE']], night: ['#8f1008', '#ff9c92', ['UNEXPECTED', 'ITEM']], card: ['#20508f', '#fff', ['MEMBERSHIP', 'CARD?']], deny: [fl ? '#ff2d20' : '#8f1008', '#fff', ['CARD NOT', 'ACCEPTED']], cont: ['#20508f', '#fff', ['DO YOU WISH', 'TO CONTINUE?']] }[id];
    scr.redraw((x, w, h) => { x.fillStyle = D[0]; x.fillRect(0, 0, w, h); x.fillStyle = 'rgba(255,255,255,.12)'; x.fillRect(0, 0, w, 90); text(x, 'SELF CHECKOUT', w / 2, 48, 48, D[1]);
      if (id === 'hello') { text(x, 'WELCOME', w / 2, 250, 160, '#fff'); x.fillStyle = '#ffd92e'; x.beginPath(); x.roundRect(240, 410, 544, 170, 40); x.fill(); text(x, 'START', w / 2, 498, 110, '#17120c'); }
      else { D[2].forEach((l, i) => { let z = 170; x.font = `900 ${z}px ${FAM}`; while (x.measureText(l).width > w - 90) { z -= 4; x.font = `900 ${z}px ${FAM}`; } text(x, l, w / 2, 300 + i * 180, z, D[1]); }); if (id === 'unexp' || id === 'night') { x.fillStyle = '#ffd92e'; x.fillRect(0, h - 60, w, 60); x.fillStyle = '#17120c'; for (let i = -1; i < 14; i++) { x.beginPath(); x.moveTo(i * 80, h); x.lineTo(i * 80 + 40, h); x.lineTo(i * 80 + 80, h - 60); x.lineTo(i * 80 + 40, h - 60); x.fill(); } } } }); };
  const setLamp = c => lampM.color.set(c);
  const night = n => { L.h.intensity = n ? 0.42 : 2.0; L.k.intensity = n ? 0.75 : 2.5; L.b.intensity = n ? 1.0 : 0.9; L.k.color.set(n ? '#7f9dff' : '#fff3dc'); L.h.color.set(n ? '#6f8cff' : '#d8f3ff'); L.h.groundColor.set(n ? '#30406f' : '#ffcf9e'); lamps.color.set(n ? '#27365c' : '#ffffff'); s.background.set(n ? '#16234a' : '#8fdcdf'); dg.material.color.set('#23365f'); };
  const signs = v => { sign.visible = fp.visible = v; };
  return { s, L, signs, kiosk: k, screen, setScreen, setLamp, night, las, paper, tray, lettuce: lt, tag, exit: ex };
}
export function receiptTex() {
  return canvasTex(720, 1180, (x, w, h) => {
    x.fillStyle = '#fffdf5'; x.fillRect(0, 0, w, h); text(x, 'SUPER MARKET', w / 2, 100, 74, '#17120c'); x.fillStyle = '#17120c'; const dash = y => { for (let i = 0; i < 24; i++) x.fillRect(40 + i * 27, y, 16, 6); }; dash(170);
    text(x, '4 HOURS 02 MIN', w / 2, 225, 44, '#8a8374'); dash(275); text(x, 'LETTUCE', 46, 390, 84, '#17120c', 'left'); text(x, '6.99', w - 46, 390, 84, '#17120c', 'right'); text(x, 'TURTLE', 46, 560, 84, '#17120c', 'left'); text(x, '6.99', w - 46, 560, 84, '#17120c', 'right');
    dash(660); text(x, 'TOTAL', 46, 760, 92, '#17120c', 'left'); text(x, '13.98', w - 46, 760, 92, '#17120c', 'right'); dash(850); text(x, 'THANK YOU', w / 2, 930, 60, '#17120c'); for (let i = 0, X = 110; X < 610; i++) { const b = 4 + (i * 7) % 11; x.fillStyle = '#17120c'; x.fillRect(X, 1000, b, 110); X += b + 5 + (i * 5) % 8; } });
}
export function sticker(label = '$6.99', bg = '#ffd92e', ink = '#17120c') { const t = canvasTex(320, 200, (x, w, h) => { x.fillStyle = bg; x.beginPath(); x.roundRect(0, 0, w, h, 36); x.fill(); text(x, label, w / 2, h / 2 + 6, 104, ink); }); const m = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.39), new THREE.MeshLambertMaterial({ map: t, transparent: true, side: THREE.DoubleSide, emissive: '#fff', emissiveMap: t, emissiveIntensity: 0.15 })); return m; }
