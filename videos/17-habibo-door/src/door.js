// Kulisse „Haustür“: Riesige Tür, Fußmatte, Majlis-Ecke, Mamas Beine. Habibo blickt nach +Z zur Tür.
import * as THREE from '../../16-habibo-turtle/src/three.module.min.js';
import { mat, mesh, ball, rng, clamp } from '../../16-habibo-turtle/src/turtle.js';
import { lights } from '../../16-habibo-turtle/src/engine.js';
import { box, cyl, canvasTex, text, plant, pot, palm, camel, lantern, FAM } from '../../16-habibo-turtle/src/sets.js';
const D2 = 0.7071;
function star8(x, X, Y, r, c) { x.fillStyle = c; for (const a of [0, Math.PI / 4]) { x.save(); x.translate(X, Y); x.rotate(a); x.fillRect(-r * D2, -r * D2, r * 2 * D2, r * 2 * D2); x.restore(); } }
function matTex() {
  return canvasTex(2048, 1408, (x, w, h) => {
    x.fillStyle = '#ea5d3f'; x.fillRect(0, 0, w, h); const r = rng(7); x.lineCap = 'round';
    for (let i = 0; i < 2600; i++) { const X = r() * w, Y = r() * h; x.strokeStyle = r() > 0.5 ? 'rgba(150,40,20,.35)' : 'rgba(255,170,120,.35)'; x.lineWidth = 4; x.beginPath(); x.moveTo(X, Y); x.lineTo(X + 14, Y + 5); x.stroke(); }
    const fr = (a, lw, c, dash = []) => { x.strokeStyle = c; x.lineWidth = lw; x.setLineDash(dash); x.strokeRect(a, a, w - 2 * a, h - 2 * a); x.setLineDash([]); };
    fr(20, 40, '#b23a22'); fr(58, 12, '#ffe6a8'); fr(92, 30, '#1f8a8c'); fr(124, 10, '#ffe6a8'); fr(156, 7, '#ffe6a8', [34, 24]);
    for (const [X, Y] of [[232, 236], [w - 232, 236], [232, h - 236], [w - 232, h - 236]]) { star8(x, X, Y, 58, '#ffe6a8'); star8(x, X, Y, 34, '#1f8a8c'); star8(x, X, Y, 14, '#ffd23a'); }
    x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = '#ffe9b4'; x.font = '400 400px Lalezar'; x.direction = 'rtl'; x.fillText('أهلاً وسهلاً', w / 2, 1010); x.direction = 'ltr'; text(x, 'WELCOME', w / 2, 1172, 150, '#ffe9b4');
  });
}
function tileTex() { const t = canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#f7ddab'; x.fillRect(0, 0, w, h); x.strokeStyle = '#e3bd7f'; x.lineWidth = 7; x.strokeRect(0, 0, w, h); x.fillStyle = '#efcf96'; x.fillRect(16, 16, w - 32, h - 32); star8(x, w / 2, h / 2, 62, '#f7ddab'); star8(x, w / 2, h / 2, 40, '#e9a765'); }); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(16, 14); return t; }
function doorTex() { return canvasTex(768, 1536, (x, w, h) => { x.fillStyle = '#16808a'; x.fillRect(0, 0, w, h); x.strokeStyle = '#0d5f68'; x.lineWidth = 26; x.strokeRect(13, 13, w - 26, h - 26); for (let i = 0; i < 3; i++) { const y = 90 + i * 480; x.fillStyle = '#1b98a2'; x.fillRect(80, y, w - 160, 400); x.strokeStyle = '#0d5f68'; x.lineWidth = 14; x.strokeRect(80, y, w - 160, 400); star8(x, w / 2, y + 200, 130, '#ffd25a'); star8(x, w / 2, y + 200, 92, '#16808a'); star8(x, w / 2, y + 200, 46, '#ffd25a'); } }); }
function outside(s) {                                        // Hof mit Lehmhäusern, Palmen und Zaun, z > 10
  const g = new THREE.Group(); s.add(g); const r = rng(3);
  const sky = canvasTex(16, 512, (x, w, h) => { const l = x.createLinearGradient(0, 0, 0, h); l.addColorStop(0, '#0fa6ea'); l.addColorStop(0.62, '#4fd0f6'); l.addColorStop(1, '#e9fbff'); x.fillStyle = l; x.fillRect(0, 0, w, h); });
  const sk = new THREE.Mesh(new THREE.PlaneGeometry(240, 96), new THREE.MeshBasicMaterial({ map: sky, fog: false })); sk.position.set(0, 40, 92); sk.rotation.y = Math.PI; g.add(sk);
  for (const [X, Y, k] of [[-22, 30, 1], [18, 38, 1.4], [40, 26, 1]]) for (let i = 0; i < 4; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(3.4 * k, 9, 6), new THREE.MeshBasicMaterial({ color: '#ffffff' })); c.position.set(X + i * 3.6 * k, Y + (i % 2) * 1.4 * k, 88); c.scale.set(1, 0.6, 0.4); g.add(c); }
  const gr = mesh(new THREE.PlaneGeometry(160, 90), mat('#f2c477')); gr.rotation.x = -Math.PI / 2; gr.position.set(0, -0.35, 55); g.add(gr);
  for (let i = 0; i < 7; i++) g.add(box(7.5 - (i % 2), 0.25, 2.2, mat(i % 2 ? '#fff0cc' : '#f7dca4'), (i % 2) * 0.8 - 0.4, -0.2, 14 + i * 3.1));
  const clay = ['#e6a45c', '#f0b872', '#d98f49']; [[-24, 62, 15, 15], [-7, 74, 13, 19], [12, 68, 16, 13], [30, 66, 14, 20]].forEach(([X, Z, w, h], i) => { g.add(box(w, h, 9, mat(clay[i % 3]), X, h / 2, Z)); if (i % 2) { const d = mesh(new THREE.SphereGeometry(w * 0.4, 14, 7, 0, 6.283, 0, 1.571), mat(i > 2 ? '#1f8a8c' : '#fff3d8')); d.position.set(X, h, Z); g.add(d); } for (let k = 0; k < 2; k++) g.add(box(2, 3.2, 0.3, mat('#7a3f1b'), X - 3 + k * 6, h * 0.6, Z - 4.6)); });
  for (const [X, Z, h, k] of [[-13, 40, 15, 1], [15, 44, 18, 2], [22, 36, 13, 3], [-24, 46, 17, 4]]) { const p = palm(h / 2.6, k); p.scale.setScalar(2.6); p.position.set(X, -0.3, Z); p.rotation.y = k * 1.7; g.add(p); }
  for (let i = -16; i <= 16; i++) g.add(box(1.5, 4.2 + (i % 2 ? 0.5 : 0), 0.5, mat('#fff6e2'), i * 2.1, 1.9, 34)); g.add(box(72, 0.5, 0.3, mat('#fff6e2'), 0, 2.8, 33.6));
  for (let i = 0; i < 16; i++) { const X = (i % 2 ? 1 : -1) * (7 + r() * 11), Z = 15 + r() * 15, b = ball(1.1 + r() * 0.7, mat(i % 3 ? '#3f9e4a' : '#57b856'), 1, 0.8, 1, 8, 6); b.position.set(X, 0.3, Z); g.add(b); for (let k = 0; k < 4; k++) { const f = ball(0.3, mat(['#ff5a6a', '#ffd23a', '#ff8fb3', '#ffffff'][(i + k) % 4]), 1, 1, 1, 6, 5); f.position.set(X + (r() - 0.5) * 2, 1.1 + r() * 0.5, Z - 0.8 + r()); g.add(f); } }
  return g;
}
/** Mamas Pantoffeln, Schienbeine und Kleid */
function mamaLegs(robeTex) {
  const g = new THREE.Group(), pink = mat('#f23d86'), dk = mat('#c92468'), skin = mat('#93cf5a'), tex = robeTex.clone(); tex.repeat.set(7, 6); tex.needsUpdate = true;
  for (const k of [-1, 1]) {
    const f = new THREE.Group(); f.position.set(k * 2.45, 0, 0); f.rotation.y = k * 0.1; g.add(f);
    const so = ball(1, dk, 1.75, 0.3, 2.5, 18, 8); so.position.set(0, 0.28, 0.5); f.add(so); const up = ball(1, pink, 1.7, 1.35, 1.75, 18, 12); up.position.set(0, 0.75, 1.15); f.add(up);
    for (let i = 0; i < 12; i++) { const a = -0.2 + i / 11 * 3.54, b = ball(0.24, mat('#ffb3d3'), 1, 1, 1, 7, 5); b.position.set(Math.cos(a) * 1.35, 1.35, 0.35 - Math.sin(a) * 1.35); f.add(b); }
    const fl = new THREE.Group(); fl.position.set(0, 1.86, 2.02); fl.rotation.x = -0.92; f.add(fl); for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283, p = ball(0.27, mat('#ffffff'), 1, 1.7, 0.4, 8, 6); p.position.set(Math.sin(a) * 0.5, Math.cos(a) * 0.5, 0.05); p.rotation.z = -a; fl.add(p); } const c = ball(0.27, mat('#ffc62e'), 1, 1, 0.6, 10, 8); c.position.z = 0.14; fl.add(c);
    f.add(cyl(1.0, 0.85, 8, 12, skin, 0, 4.7, -0.3));
  }
  const n = 44, geo = new THREE.CylinderGeometry(4.0, 5.3, 27.4, n, 12, true), p = geo.getAttribute('position'); for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getX(i), p.getZ(i)), y = p.getY(i) / 27.4 + 0.5, k = 1 + 0.045 * Math.sin(a * 13) * (1.25 - y); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k * 0.72); } geo.computeVertexNormals();
  const robe = mesh(geo, new THREE.MeshLambertMaterial({ map: tex, side: THREE.DoubleSide, flatShading: true })); robe.position.set(0, 20.5, -0.4); g.add(robe);
  const hem = new THREE.Mesh(new THREE.TorusGeometry(5.3, 0.28, 6, 44), mat('#ffcf3a')); hem.rotation.x = Math.PI / 2; hem.scale.set(1, 0.72, 1); hem.position.set(0, 6.85, -0.4); hem.castShadow = true; g.add(hem);
  // Ärmel, in die Hüfte gestemmt
  const arms = new THREE.Group(); g.add(arms); const st = robeTex.clone(); st.repeat.set(3, 2); st.needsUpdate = true; const sm = new THREE.MeshLambertMaterial({ map: st, flatShading: true });
  const seg = (a, b, r0, r1, m) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), l = A.distanceTo(B), c = mesh(new THREE.CylinderGeometry(r1, r0, l, 12), m); c.position.copy(A).add(B).multiplyScalar(0.5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize()); arms.add(c); };
  for (const k of [-1, 1]) { seg([k * 3.0, 31.5, 0], [k * 8.4, 25, 0.6], 1.6, 1.7, sm); const e = ball(1.7, sm, 1, 1, 1, 12, 8); e.position.set(k * 8.4, 25, 0.6); arms.add(e); seg([k * 8.4, 25, 0.6], [k * 5.0, 20.2, 1.8], 1.7, 1.25, sm); const h = ball(1.25, skin, 1, 0.9, 1, 10, 8); h.position.set(k * 4.6, 19.7, 2.0); arms.add(h); }
  arms.visible = false; g.userData.arms = arms; g.userData.robe = robe; return g;
}
/** Parfümflakons = „Skyline von Dubai“ */
function perfume() {
  const g = new THREE.Group(), glass = (c) => new THREE.MeshLambertMaterial({ color: c, emissive: c, emissiveIntensity: 0.25, flatShading: true }), gold = mat('#ffcf3a');
  const T = [['#7fd0ff', 5.0, 0.5, 4], ['#ffb347', 3.2, 0.8, 6], ['#b98cff', 4.1, 0.62, 5], ['#ff8fb3', 2.7, 0.85, 8], ['#8ff0d0', 3.7, 0.6, 4]];
  T.forEach(([c, h, r, n], i) => { const b = new THREE.Group(); b.add(cyl(r * (i ? 0.72 : 0.16), r, h, n, glass(c), 0, h / 2, 0), cyl(r * 0.32, r * 0.42, 0.5, n, gold, 0, h + (i ? 0.2 : -0.1), 0)); if (i) b.add(ball(r * 0.42, gold, 1, 1.2, 1, 8, 6)); if (i) b.children[2].position.y = h + 0.75; else b.add(cyl(0.02, 0.09, 1.3, 5, gold, 0, h + 0.7, 0)); b.position.set([0, -1.75, 1.75, -3.4, 3.4][i], 0, [0, 0.3, 0.2, 0.7, 0.6][i]); g.add(b); });
  g.add(box(9.4, 0.3, 3.4, mat('#a8651c'), 0, -0.15, 0.3)); const t = canvasTex(512, 160, (x, w, h) => { x.fillStyle = '#fff3d8'; x.fillRect(0, 0, w, h); x.strokeStyle = '#d99a2b'; x.lineWidth = 14; x.strokeRect(7, 7, w - 14, h - 14); text(x, 'BARFUME', w / 2, h / 2 + 4, 82, '#7a3f1b'); });
  const lb = new THREE.Mesh(new THREE.PlaneGeometry(2.7, 0.84), new THREE.MeshLambertMaterial({ map: t })); lb.position.set(0, 0.55, 2.05); lb.rotation.x = -0.25; g.add(lb); g.userData.label = lb; return g;
}
export function doorSet(robeTex) {
  const s = new THREE.Scene(); s.background = new THREE.Color('#9fe0cf'); const L = lights(s, { size: 11, dir: [5, 10, 9], ground: '#ffc79a' });
  const fl = mesh(new THREE.PlaneGeometry(80, 70), new THREE.MeshLambertMaterial({ map: tileTex() }), false); fl.rotation.x = -Math.PI / 2; fl.position.set(0, -0.16, -25); s.add(fl);
  const f2 = mesh(new THREE.PlaneGeometry(80, 40), new THREE.MeshLambertMaterial({ map: (() => { const t = tileTex(); t.repeat.set(16, 8); return t; })() }), false); f2.rotation.x = -Math.PI / 2; f2.position.set(0, -0.16, 30); s.add(f2);
  const tx = matTex(), side = mat('#b23a22'), rug = mesh(new THREE.BoxGeometry(16, 0.16, 11), [side, side, new THREE.MeshLambertMaterial({ map: tx }), side, side, side]); rug.position.set(0, -0.08, 0.9); s.add(rug);
  // Rückwand + Sofa + Kissen (Majlis)
  const room = new THREE.Group(); s.add(room); const wl = mat('#a5e6d6'); const bw = mesh(new THREE.PlaneGeometry(90, 44), wl, false); bw.position.set(0, 22, -27); room.add(bw); room.add(box(90, 1.4, 0.5, mat('#fff0c8'), 0, 0.5, -26.6));
  const lw = mesh(new THREE.PlaneGeometry(70, 44), mat('#b4ecdc'), false); lw.rotation.y = Math.PI / 2; lw.position.set(-22, 22, -8); room.add(lw); const rw = mesh(new THREE.PlaneGeometry(70, 44), mat('#b4ecdc'), false); rw.rotation.y = -Math.PI / 2; rw.position.set(24, 22, -8); room.add(rw); room.add(box(0.5, 1.4, 60, mat('#fff0c8'), -21.8, 0.5, -8));
  const teal = mat('#1fa095'), teal2 = mat('#2cb8aa'), gold = mat('#f2b63c'); room.add(box(38, 4.2, 9, teal, 0, 2.1, -20), box(38, 0.5, 9.1, gold, 0, 3.9, -20), box(38, 9, 3, teal2, 0, 6.5, -24.5)); for (let i = 0; i < 3; i++) room.add(box(12, 1.6, 8.6, teal2, -12.4 + i * 12.4, 4.9, -19.8));
  [['#ffc53a', -9, 0.3], ['#e8503f', -2.5, -0.25], ['#ffc53a', 5, 0.2], ['#e8503f', 11.5, -0.3]].forEach(([c, X, a]) => { const q = box(5, 5, 1.8, mat(c), X, 8.1, -21.4); q.rotation.set(-0.25, a * 0.5, a); room.add(q); });
  for (const X of [-14, 14]) { const f = box(7, 8.4, 0.4, mat('#fff0c8'), X, 20, -26.7), i = new THREE.Mesh(new THREE.PlaneGeometry(6, 7.4), new THREE.MeshLambertMaterial({ map: canvasTex(384, 474, (x, w, h) => { x.fillStyle = '#2b8f96'; x.fillRect(0, 0, w, h); star8(x, w / 2, h / 2, 130, '#ffd25a'); star8(x, w / 2, h / 2, 92, '#2b8f96'); star8(x, w / 2, h / 2, 50, '#fff0c8'); }) })); i.position.set(X, 20, -26.4); room.add(f, i); }
  // Türwand
  const wall = new THREE.Group(); s.add(wall); const dw = 6.0, dh = 27, sh = new THREE.Shape(); sh.moveTo(-40, -0.2); sh.lineTo(40, -0.2); sh.lineTo(40, 46); sh.lineTo(-40, 46); sh.closePath();
  const arch = (w, h) => { const p = new THREE.Path(); p.moveTo(-w, -0.2); p.lineTo(-w, h * 0.72); p.bezierCurveTo(-w * 1.05, h * 0.9, -w * 0.4, h * 0.95, 0, h * 1.08); p.bezierCurveTo(w * 0.4, h * 0.95, w * 1.05, h * 0.9, w, h * 0.72); p.lineTo(w, -0.2); p.closePath(); return p; };
  sh.holes.push(arch(dw, dh)); const wm = mesh(new THREE.ExtrudeGeometry(sh, { depth: 1.4, bevelEnabled: false, curveSegments: 16 }), mat('#8fd9c8')); wm.position.z = 9; wall.add(wm);
  const fs = new THREE.Shape(arch(dw + 1.1, dh + 0.9).getPoints(16)); fs.holes.push(arch(dw, dh)); const fm = mesh(new THREE.ExtrudeGeometry(fs, { depth: 2.2, bevelEnabled: false, curveSegments: 16 }), mat('#fff0c8')); fm.position.z = 8.6; wall.add(fm); wall.add(box(14.2, 0.35, 2.6, mat('#c98a4a'), 0, -0.08, 9.6));
  const leaf = new THREE.Group(); leaf.position.set(dw - 0.1, 0, 10.6); leaf.rotation.y = -1.2; wall.add(leaf); const lm = new THREE.MeshLambertMaterial({ map: doorTex() }), le = mat('#0d5f68'), lb = mesh(new THREE.BoxGeometry(11.6, 28, 0.7), [le, le, le, le, lm, lm]); lb.position.set(-5.8, 13.9, 0); leaf.add(lb); const kn = ball(0.6, gold, 1, 1, 1, 10, 8); kn.position.set(-10.6, 11, -0.8); leaf.add(kn);
  const out = outside(s);
  // „Kamel“, „Palme“, „Sonne“, „Dubai“
  const cm = camel(), toy = new THREE.Group(); s.add(toy); toy.add(cm.g); const base = new THREE.Group(); toy.add(base); base.add(box(3.4, 0.5, 6.2, mat('#a8651c'), 0, 0, 0.6)); for (const X of [-1.9, 1.9]) for (const Z of [-1.4, 2.6]) { const w = cyl(0.75, 0.75, 0.5, 14, mat('#e8503f'), X, -0.35, Z); w.rotation.z = Math.PI / 2; const h = cyl(0.25, 0.25, 0.56, 8, gold, X, -0.35, Z); h.rotation.z = Math.PI / 2; base.add(w, h); } cm.g.position.y = 0.25;
  const pp = new THREE.Group(); s.add(pp); const pt = pot('#e2703a', 1.5, 2.2), pa = palm(3.6, 5); pa.position.y = 2; pa.scale.setScalar(1.15); pp.add(pt, pa);
  const lamp = new THREE.Group(); s.add(lamp); const bulbM = new THREE.MeshBasicMaterial({ color: '#fff6c8' }), bulb = new THREE.Mesh(new THREE.SphereGeometry(1.0, 18, 12), bulbM); const shd = mesh(new THREE.CylinderGeometry(1.0, 2.7, 2.4, 16, 1, true), mat('#ffb43a', { side: THREE.DoubleSide, emissive: '#c26a10', emissiveIntensity: 0.5 })); shd.position.y = 0.6; lamp.add(bulb, shd, cyl(0.14, 0.14, 12, 6, mat('#7a3f1b'), 0, 7.6, 0)); const ch = cyl(0.04, 0.04, 2.2, 5, gold, 1.2, -1.3, 0); lamp.add(ch); const cb = ball(0.17, gold); cb.position.set(1.2, -2.45, 0); lamp.add(cb);
  lamp.userData.shade = v => { for (let i = 1; i < lamp.children.length; i++) lamp.children[i].visible = v; }; lamp.userData.on = v => { bulbM.color.set(v ? '#fff6c8' : '#b9b3a0'); shd.material.emissiveIntensity = v ? 0.5 : 0; };
  const p2 = palm(3.4, 9); s.add(p2); const bush = new THREE.Group(); s.add(bush); { const b = plant(11, 3.2, 4); b.position.y = 2.0; bush.add(pot('#e8553f', 1.5, 2.2), b); }
  const pf = perfume(); s.add(pf);
  const legs = mamaLegs(robeTex); s.add(legs);
  const reset = () => { leaf.rotation.y = -1.2; f2.visible = true; wall.visible = false; out.visible = false; room.visible = true; toy.visible = true; base.visible = true; toy.scale.setScalar(0.5); toy.position.set(9.6, 0.45, -1.2); toy.rotation.set(0, -0.35, 0); cm.jaw.position.y = -0.68; cm.h.rotation.set(0, 0, 0); pp.visible = true; pp.position.set(-10.6, 0, -4.4); pp.scale.setScalar(1); lamp.visible = false; lamp.userData.shade(true); lamp.userData.on(true); pt.visible = true; p2.visible = false; bush.visible = false; legs.userData.arms.visible = false; pf.visible = false; pf.userData.label.visible = false; legs.visible = false; legs.position.set(0, 0, -6.4); legs.scale.setScalar(1); };
  reset(); return { s, L, rug, front: f2, room, wall, out, leaf, toy, camel: cm, toyBase: base, palm: pp, palm2: p2, bush, lamp, perfume: pf, legs, reset };
}
