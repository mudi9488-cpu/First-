// Kulisse „De Mercedes“: Wohnzimmer aus Folge 2 plus Saugroboter, Ladestation, Bügeleisen, Rauch und Reifenspuren.
import * as THREE from '../../16-habibo-turtle/src/three.module.min.js';
import { mat, mesh, ball, rng, clamp, lerp } from '../../16-habibo-turtle/src/turtle.js';
import { box, cyl, canvasTex, text, camel } from '../../16-habibo-turtle/src/sets.js';
import { doorSet } from '../../17-habibo-door/src/door.js';
const D2 = 0.7071, basic = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, ...o });
function star8(x, X, Y, r, c) { x.fillStyle = c; for (const a of [0, Math.PI / 4]) { x.save(); x.translate(X, Y); x.rotate(a); x.fillRect(-r * D2, -r * D2, r * 2 * D2, r * 2 * D2); x.restore(); } }
function rugTex() {
  return canvasTex(1536, 1536, (x, w, h) => { x.fillStyle = '#d9472f'; x.fillRect(0, 0, w, h); const fr = (a, lw, c) => { x.strokeStyle = c; x.lineWidth = lw; x.strokeRect(a, a, w - 2 * a, h - 2 * a); }; fr(24, 48, '#7d2447'); fr(70, 14, '#ffe6a8'); fr(120, 60, '#1f8a8c'); fr(170, 14, '#ffe6a8');
    for (let i = 0; i < 12; i++) for (const [X, Y] of [[120, 120 + i * 118], [w - 120, 120 + i * 118], [120 + i * 118, 120], [120 + i * 118, h - 120]]) star8(x, X, Y, 18, '#ffd25a');
    for (const [r, c] of [[430, '#7d2447'], [390, '#ffd25a'], [350, '#d9472f'], [270, '#ffe6a8'], [230, '#1f8a8c'], [130, '#ffd25a'], [80, '#7d2447']]) star8(x, w / 2, h / 2, r, c);
    for (const [X, Y] of [[330, 330], [w - 330, 330], [330, h - 330], [w - 330, h - 330]]) { star8(x, X, Y, 96, '#ffd25a'); star8(x, X, Y, 66, '#1f8a8c'); star8(x, X, Y, 30, '#ffe6a8'); } });
}
/** Der „Mercedes“: Saugroboter, Blick nach +Z, Boden y = 0, Radius 3.3, Dach y ≈ 1.18 */
export function robot() {
  const g = new THREE.Group(), white = mat('#f6f4ef', { emissive: '#5a5a66', emissiveIntensity: 0.12 }), dk = mat('#1b1c22'), chrome = mat('#e9edf5', { emissive: '#8a93a8', emissiveIntensity: 0.35 }), gold = mat('#ffcf3a', { emissive: '#8a5a00', emissiveIntensity: 0.6 });
  g.add(cyl(3.2, 3.28, 0.74, 40, white, 0, 0.66, 0), cyl(2.98, 3.2, 0.14, 40, white, 0, 1.1, 0), cyl(2.95, 3.1, 0.22, 40, dk, 0, 0.2, 0)); const plate = cyl(2.5, 2.5, 0.03, 40, mat('#d5dbe6'), 0, 1.18, 0); g.add(plate);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(2.62, 0.045, 6, 48), chrome); ring.rotation.x = Math.PI / 2; ring.position.y = 1.17; g.add(ring);
  const half = (r, h, y, m) => { const b = mesh(new THREE.CylinderGeometry(r, r + 0.03, h, 30, 1, true, -Math.PI / 2, Math.PI), m); b.position.y = y; m.side = THREE.DoubleSide; g.add(b); return b; };
  half(3.4, 0.52, 0.5, dk); half(3.44, 0.09, 0.84, chrome); half(3.45, 0.07, 0.26, chrome);
  const at = (a, r, y) => [Math.sin(a) * r, y, Math.cos(a) * r];
  // Kühlergrill + Scheinwerfer
  for (let i = -3; i <= 3; i++) { const a = i * 0.045, b = box(0.055, 0.4, 0.08, chrome, ...at(a, 3.45, 0.52)); b.rotation.y = a; g.add(b); }
  const lamp = basic('#fffbe6'), hl = []; for (const s of [-1, 1]) { const a = s * 0.42, h = new THREE.Group(); h.position.set(...at(a, 3.38, 0.56)); h.rotation.y = a; const e = ball(1, chrome, 0.5, 0.25, 0.12, 18, 10), l = new THREE.Mesh(new THREE.SphereGeometry(1, 18, 10), lamp); l.scale.set(0.42, 0.19, 0.14); l.position.z = 0.04; const br = box(1.0, 0.1, 0.2, dk, 0, 0.22, 0.05); br.rotation.z = s * 0.24; h.add(e, l, br); g.add(h); hl.push(h); }
  // Startknopf mit Leuchtring
  const ledM = basic('#5a6070'), btn = new THREE.Group(); btn.position.set(0, 1.19, 2.18); btn.add(cyl(0.34, 0.36, 0.1, 20, chrome, 0, 0.05, 0)); const lr = new THREE.Mesh(new THREE.TorusGeometry(0.47, 0.07, 8, 28), ledM); lr.rotation.x = Math.PI / 2; lr.position.y = 0.04; btn.add(lr); g.add(btn);
  const strip = new THREE.Mesh(new THREE.CylinderGeometry(3.215, 3.265, 0.1, 40, 1, true, Math.PI / 2, Math.PI), new THREE.MeshBasicMaterial({ color: '#5a6070', side: THREE.DoubleSide })); strip.material = ledM; ledM.side = THREE.DoubleSide; strip.position.y = 0.86; strip.scale.set(1.012, 1, 1.012); g.add(strip);
  // Kühlerfigur: goldenes Kamel
  const cm = camel().g; cm.traverse(o => { if (o.isMesh) o.material = gold; }); cm.scale.setScalar(0.105); cm.position.set(0, 1.14, 2.98); g.add(cm);
  // Kennzeichen vorn + hinten
  const pl = canvasTex(512, 128, (x, w, h) => { x.fillStyle = '#ffffff'; x.fillRect(0, 0, w, h); x.strokeStyle = '#1b1c22'; x.lineWidth = 12; x.strokeRect(6, 6, w - 12, h - 12); x.fillStyle = '#d9472f'; x.fillRect(12, 12, 74, h - 24); star8(x, 49, h / 2, 24, '#ffffff'); text(x, 'DUBAI 1', w / 2 + 38, h / 2 + 5, 82, '#1b1c22'); });
  for (const [z, r] of [[3.54, 0], [-3.32, Math.PI]]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(1.75, 0.44), new THREE.MeshLambertMaterial({ map: pl })); p.position.set(0, z > 0 ? 0.13 : 0.55, z); p.rotation.y = r; if (z > 0) p.position.y = 0.2; g.add(p); }
  // Seitenbürsten
  const brushes = []; for (const s of [-1, 1]) { const b = new THREE.Group(); b.position.set(s * 2.35, 0.09, 2.5); for (let i = 0; i < 3; i++) { const a = i * 2.094, q = box(0.13, 0.05, 1.35, mat('#ffcf3a'), Math.sin(a) * 0.65, 0, Math.cos(a) * 0.65); q.rotation.y = a; b.add(q); } b.add(cyl(0.2, 0.24, 0.14, 10, dk, 0, 0.06, 0)); g.add(b); brushes.push(b); }
  // Staubklappe hinten
  const hole = cyl(1.28, 1.28, 0.02, 28, basic('#0c0a10'), 0, 1.2, -1.45); hole.castShadow = false; hole.visible = false; g.add(hole); const lid = new THREE.Group(); lid.position.set(0, 1.19, -2.85); const lc = cyl(1.4, 1.4, 0.1, 28, white, 0, 0.05, 1.4); lid.add(lc); const hd = box(0.9, 0.08, 0.2, dk, 0, 0.12, 2.35); lid.add(hd); g.add(lid);
  return { g, led: (c) => ledM.color.set(c), lights: (v) => lamp.color.set(v === true ? '#fffbe6' : v ? v : '#6a6c78'), spin: t => brushes.forEach((b, i) => { b.rotation.y = (i ? 1 : -1) * t * 21; }), figur: cm, lid: o => { lid.position.set(0, 1.19, -2.85); lid.rotation.set(-o, 0, 0); hole.visible = o > 0.02; lid.visible = true; }, pop: q => { hole.visible = true; lid.visible = q < 1.2; lid.position.set(1.5 * q, 1.19 + 15 * q - 7 * q * q, -2.85 + 1.2 * q); lid.rotation.set(-9 * q, 2 * q, 3 * q); }, btn, press: k => { btn.children[0].position.y = 0.05 - 0.05 * k; } };
}
/** Ladestation, für Habibo eindeutig eine Tankstelle */
function dock() {
  const g = new THREE.Group(), red = mat('#e8412f'), wh = mat('#fff6e2'), dk = mat('#26262e');
  g.add(box(6.4, 0.16, 4.6, dk, 0, 0.08, 1.4), box(4.4, 6.2, 1.7, red, 0, 3.1, -0.7), box(4.7, 0.5, 2.0, wh, 0, 6.4, -0.7), box(4.7, 0.5, 2.0, wh, 0, 0.45, -0.7));
  const f = canvasTex(512, 640, (x, w, h) => { x.fillStyle = '#fff6e2'; x.fillRect(0, 0, w, h); x.fillStyle = '#15251f'; x.fillRect(46, 46, w - 92, 170); text(x, '0.00', w / 2, 134, 128, '#5dff9a'); x.fillStyle = '#ffc21e'; x.beginPath(); x.moveTo(300, 250); x.lineTo(150, 450); x.lineTo(246, 450); x.lineTo(206, 602); x.lineTo(366, 384); x.lineTo(266, 384); x.closePath(); x.fill(); x.strokeStyle = '#15120c'; x.lineWidth = 14; x.lineJoin = 'round'; x.stroke(); });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(3.5, 4.4), new THREE.MeshLambertMaterial({ map: f, emissive: '#ffffff', emissiveMap: f, emissiveIntensity: 0.18 })); p.position.set(0, 3.35, 0.17); g.add(p);
  const hose = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[2.2, 4.6, -0.5], [3.4, 4.2, -0.2], [3.5, 1.6, 0], [2.7, 1.2, 0.1], [2.45, 3.0, 0.1]].map(v => new THREE.Vector3(...v))), 24, 0.13, 7), dk); g.add(hose); const nz = box(0.35, 0.9, 0.5, dk, 2.45, 3.3, 0.1); g.add(nz); return g;
}
/** Der „Lamborghini“: ein gelbes Dampfbügeleisen, Spitze nach +Z */
function iron() {
  const g = new THREE.Group(), y = mat('#ffcb05', { emissive: '#b36b00', emissiveIntensity: 0.35 }), dk = mat('#17171c'), steel = mat('#dfe6f0', { emissive: '#7d879c', emissiveIntensity: 0.4 });
  const foot = (k, d) => { const s = new THREE.Shape(); s.moveTo(0, 4.3 * k); s.bezierCurveTo(0.9 * k, 3.0 * k, 1.9 * k, 1.4 * k, 1.95 * k, -0.6 * k); s.lineTo(1.75 * k, -3.0 * k); s.quadraticCurveTo(0, -3.4 * k, -1.75 * k, -3.0 * k); s.lineTo(-1.95 * k, -0.6 * k); s.bezierCurveTo(-1.9 * k, 1.4 * k, -0.9 * k, 3.0 * k, 0, 4.3 * k); const e = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 1, curveSegments: 9 }); e.rotateX(Math.PI / 2); e.scale(1, -1, 1); const ix = e.index; const p = e.getAttribute('position'), n = e.getAttribute('normal'), uv = e.getAttribute('uv'); for (let i = 0; i < p.count; i += 3) for (const a of [p, n, uv]) for (let c = 0; c < a.itemSize; c++) { const t = a.array[(i + 1) * a.itemSize + c]; a.array[(i + 1) * a.itemSize + c] = a.array[(i + 2) * a.itemSize + c]; a.array[(i + 2) * a.itemSize + c] = t; } e.computeVertexNormals(); return e; };
  const so = mesh(foot(1.04, 0.22), steel); so.position.y = 0.05; g.add(so);
  const bd = foot(0.98, 1.15), bp = bd.getAttribute('position'); for (let i = 0; i < bp.count; i++) { const h = bp.getY(i) / 1.2, z = bp.getZ(i); if (h > 0.4) { bp.setY(i, bp.getY(i) * lerp(0.42, 1.15, clamp((3.9 - z) / 6))); bp.setX(i, bp.getX(i) * 0.78); bp.setZ(i, z * 0.9 - 0.15); } } bd.computeVertexNormals(); const b = mesh(bd, y); b.position.y = 0.34; g.add(b);
  // Wassertank = Windschutzscheibe, Griff = Spoiler
  const ws = new THREE.Shape(); ws.moveTo(2.0, 0.0); ws.lineTo(0.1, 1.25); ws.lineTo(-1.5, 1.4); ws.lineTo(-1.6, 0); ws.closePath(); const wg = new THREE.ExtrudeGeometry(ws, { depth: 1.5, bevelEnabled: true, bevelSize: 0.06, bevelThickness: 0.12, bevelSegments: 1 }); wg.rotateY(-Math.PI / 2); wg.translate(0.75, 0, 0); const wm = mesh(wg, mat('#26334d', { emissive: '#2c5f9e', emissiveIntensity: 0.55 })); wm.position.set(0, 1.18, 0.35); g.add(wm);
  const hd = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0, 2.3, 1.0], [0, 3.35, 0.7], [0, 3.5, -1.2], [0, 3.2, -2.7], [0, 1.6, -2.75]].map(v => new THREE.Vector3(...v))), 26, 0.33, 9), dk); g.add(hd); const sp = box(3.6, 0.16, 0.9, y, 0, 3.75, -2.6); sp.rotation.x = -0.14; g.add(sp);
  const dl = cyl(0.42, 0.46, 0.22, 16, mat('#e8412f'), 0, 2.72, -0.3); g.add(dl);
  for (const s of [-1, 1]) { const h = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.13, 0.2), basic('#fffbe6')); h.position.set(s * 0.72, 0.78, 2.72); h.rotation.set(0, s * 0.62, -s * 0.2); g.add(h); const w = box(0.1, 0.4, 1.2, dk, s * 1.78, 0.86, -1.3); w.rotation.y = s * 0.05; g.add(w); }
  const cd = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0, 1.9, -2.9], [0.6, 2.3, -4.2], [2.2, 0.8, -5.4], [5.2, 0.2, -6.4]].map(v => new THREE.Vector3(...v))), 24, 0.12, 6), dk); g.add(cd); return g;
}
export function garage(robeTex) {
  const D = doorSet(robeTex), s = D.s; D.rug.visible = false;
  const side = mat('#7d2447'), rug = mesh(new THREE.BoxGeometry(17, 0.12, 17), [side, side, new THREE.MeshLambertMaterial({ map: rugTex() }), side, side, side]); rug.position.set(0, -0.1, -2); s.add(rug);
  const R = robot(); s.add(R.g); const dk = dock(); s.add(dk); const ir = iron(); s.add(ir);
  const board = new THREE.Group(); s.add(board); board.add(cyl(6.2, 6.4, 0.5, 48, mat('#2a2436'), 0, -0.25, 0)); const br = new THREE.Mesh(new THREE.TorusGeometry(6.3, 0.09, 6, 60), basic('#ffd25a')); br.rotation.x = Math.PI / 2; br.position.y = 0.0; board.add(br); const dkf = mesh(new THREE.PlaneGeometry(120, 120), mat('#4a2f78'), false); dkf.rotation.x = -Math.PI / 2; dkf.position.y = -0.11; board.add(dkf);
  const cush = ['#ffc53a', '#e8503f', '#8c3fa0'].map(c => { const q = box(3.4, 3.4, 1.2, mat(c), 0, 0, 0); s.add(q); return q; });
  // Rauch- und Staubbälle
  const pm = new THREE.MeshLambertMaterial({ color: '#ffffff', emissive: '#c9c6d6', emissiveIntensity: 0.45, flatShading: true }), puffs = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), pm, 160); puffs.frustumCulled = false; s.add(puffs); const o = new THREE.Object3D(); let np = 0;
  const puff = (x, y, z, r) => { if (np >= 160 || r < 0.02) return; o.position.set(x, y, z); o.scale.set(r * 1.08, r * 0.86, r); o.rotation.set(0, np * 2.4, 0); o.updateMatrix(); puffs.setMatrixAt(np++, o.matrix); };
  // Reifenspuren
  const sk = new THREE.InstancedMesh(new THREE.BoxGeometry(0.42, 0.015, 0.75), basic('#3b2a35', { transparent: true, opacity: 0.55, depthWrite: false }), 420); sk.frustumCulled = false; s.add(sk); let ns = 0;
  const skid = (x, z, a) => { if (ns >= 420) return; o.position.set(x, 0.0 + ns * 1e-5, z); o.scale.setScalar(1); o.rotation.set(0, a, 0); o.updateMatrix(); sk.setMatrixAt(ns++, o.matrix); };
  const base = D.reset; D.reset = () => { base(); np = ns = 0; pm.color.set('#ffffff'); rug.visible = true; rug.position.set(0, -0.1, -2); R.g.visible = true; R.g.position.set(0, 0, 0); R.g.rotation.set(0, 0, 0, 'YXZ'); R.g.scale.setScalar(1); R.led('#5a6070'); R.lights(false); R.spin(0); R.lid(0); R.press(0); R.figur.visible = true; dk.visible = false; dk.position.set(0, 0, -8); dk.rotation.y = 0; ir.visible = board.visible = false; ir.rotation.set(0, 0, 0); ir.position.set(0, 0, 0); cush.forEach(c => { c.visible = false; c.rotation.set(0, 0, 0); c.scale.setScalar(1); }); D.toy.visible = D.palm.visible = false; };
  const v3 = new THREE.Vector3(); D.flush = cam => { for (let i = 0; i < np; i++) { puffs.getMatrixAt(i, o.matrix); v3.setFromMatrixPosition(o.matrix); const k = clamp((v3.distanceTo(cam.position) - 3.2) / 4.5); if (k < 1) { o.matrix.scale(v3.setScalar(Math.max(k, 1e-3))); puffs.setMatrixAt(i, o.matrix); } } puffs.count = np; puffs.instanceMatrix.needsUpdate = true; sk.count = ns; sk.instanceMatrix.needsUpdate = true; };
  return Object.assign(D, { R, dock: dk, iron: ir, board, cush, puff, skid, pm, carpet: rug });
}
