// Kulisse „De Lamborghini“: Bügelbrett als Autobahn, Regler auf der Haube, Hochzeitskleid mit Brandloch, Shibshib, Wäscheleine, Deckenventilator.
import * as THREE from '../../16-habibo-turtle/src/three.module.min.js';
import { mat, mesh, ball, rng, clamp, lerp } from '../../16-habibo-turtle/src/turtle.js';
import { box, cyl, canvasTex, text } from '../../16-habibo-turtle/src/sets.js';
import { garage } from '../../18-habibo-mercedes/src/garage.js';
export const BH = 11, SOCKET = [6, BH + 1.2, -26.4];            // Höhe des Bügelbretts, Steckdose
const V = (...a) => new THREE.Vector3(...a), UP = V(0, 1, 0), basic = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, ...o });
/** Umriss der Bügelsohle (Spitze nach +y), k = Größe */
function foot(P, k) { P.moveTo(0, 4.3 * k); P.bezierCurveTo(0.9 * k, 3.0 * k, 1.9 * k, 1.4 * k, 1.95 * k, -0.6 * k); P.lineTo(1.75 * k, -3.0 * k); P.quadraticCurveTo(0, -3.4 * k, -1.75 * k, -3.0 * k); P.lineTo(-1.95 * k, -0.6 * k); P.bezierCurveTo(-1.9 * k, 1.4 * k, -0.9 * k, 3.0 * k, 0, 4.3 * k); return P; }
function table() {
  const g = new THREE.Group(), w = 3.9, z0 = -13, z1 = 21, sh = new THREE.Shape(); sh.moveTo(-w + 0.9, z0); sh.lineTo(w - 0.9, z0); sh.quadraticCurveTo(w, z0, w, z0 + 0.9); sh.lineTo(w, 10); sh.bezierCurveTo(w, 16, 2.6, z1, 0, z1); sh.bezierCurveTo(-2.6, z1, -w, 16, -w, 10); sh.lineTo(-w, z0 + 0.9); sh.quadraticCurveTo(-w, z0, -w + 0.9, z0);
  const road = canvasTex(512, 640, (x, W, H) => { x.fillStyle = '#4a5578'; x.fillRect(0, 0, W, H); const r = rng(4); for (let i = 0; i < 1500; i++) { x.fillStyle = r() > 0.5 ? 'rgba(255,255,255,.05)' : 'rgba(0,0,30,.08)'; x.fillRect(r() * W, r() * H, 5, 5); } x.fillStyle = '#ffd23a'; x.fillRect(34, 0, 20, H); x.fillRect(W - 54, 0, 20, H); x.fillStyle = '#ffffff'; x.fillRect(W / 2 - 13, H * 0.2, 26, H * 0.5); }); road.wrapS = road.wrapT = THREE.RepeatWrapping;
  const tg = new THREE.ShapeGeometry(sh, 14), p = tg.getAttribute('position'), uv = tg.getAttribute('uv'); for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + w) / (2 * w), p.getY(i) / 9); tg.rotateX(Math.PI / 2);
  const top = mesh(tg, new THREE.MeshLambertMaterial({ map: road, side: THREE.DoubleSide }), false); top.position.y = 0.02; g.add(top);
  const bg = new THREE.ExtrudeGeometry(sh, { depth: 0.7, bevelEnabled: true, bevelSize: 0.16, bevelThickness: 0.02, bevelSegments: 1, curveSegments: 14 }); bg.rotateX(Math.PI / 2); const b = mesh(bg, mat('#e8503f')); b.position.y = -0.03; g.add(b);
  const leg = mat('#dfe6f0'), rod = (a, c) => { const A = V(...a), C = V(...c), m = mesh(new THREE.CylinderGeometry(0.26, 0.26, A.distanceTo(C), 8), leg); m.position.copy(A).add(C).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(UP, C.sub(A).normalize()); g.add(m); };
  for (const s of [-1, 1]) { rod([s * 2.4, -0.7, -8], [s * 2.9, -BH, 11]); rod([s * 2.0, -0.7, 12], [s * 2.5, -BH, -8]); } rod([-3.4, -BH + 0.3, 11], [3.4, -BH + 0.3, 11]); rod([-3.1, -BH + 0.3, -8], [3.1, -BH + 0.3, -8]);
  return { g, road };
}
/** Drehregler auf der Haube: SILK, WOOL, COTTON, LINEN */
function dial() {
  const g = new THREE.Group(), chrome = mat('#e9edf5', { emissive: '#8a93a8', emissiveIntensity: 0.35 }), A = [-1.95, -0.68, 0.68, 1.95];
  const t = canvasTex(1024, 1024, (x, w, h) => { x.fillStyle = '#fff8e6'; x.fillRect(0, 0, w, h); const c = w / 2, col = ['#7fd0ff', '#8be08a', '#ffc53a', '#ff4a33']; A.forEach((a, i) => { x.fillStyle = col[i]; x.beginPath(); x.moveTo(c, c); x.arc(c, c, 505, a - Math.PI / 2 - 0.62, a - Math.PI / 2 + 0.62); x.fill(); }); ['SILK', 'WOOL', 'COTTON', 'LINEN'].forEach((s, i) => { x.save(); x.translate(c, c); x.rotate(A[i]); x.translate(0, -392); if (Math.abs(A[i]) > 1.6) x.rotate(0); text(x, s, 0, 0, s.length > 5 ? 116 : 136, '#1b1420'); x.restore(); }); x.fillStyle = '#fff8e6'; x.beginPath(); x.arc(c, c, 268, 0, 7); x.fill(); });
  const f = new THREE.Mesh(new THREE.CircleGeometry(0.98, 48), new THREE.MeshLambertMaterial({ map: t, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: 0.22 })); g.add(f); const bk = cyl(1.04, 1.1, 0.3, 32, mat('#17171c'), 0, 0, -0.17); bk.rotation.x = Math.PI / 2; g.add(bk); const ring = new THREE.Mesh(new THREE.TorusGeometry(1.02, 0.07, 8, 48), chrome); g.add(ring);
  const kn = new THREE.Group(); kn.position.z = 0.05; g.add(kn); const k1 = cyl(0.46, 0.5, 0.26, 20, mat('#e8412f'), 0, 0, 0.12); k1.rotation.x = Math.PI / 2; const pt = mesh(new THREE.ConeGeometry(0.17, 0.4, 4), mat('#ffffff')); pt.position.set(0, 0.42, 0.24); const br = box(0.13, 0.7, 0.12, mat('#ffffff'), 0, 0.05, 0.28); kn.add(k1, pt, br);
  return { g, gear: v => { const i = clamp(Math.floor(v), 0, 2); kn.rotation.z = -lerp(A[i], A[i + 1], clamp(v - i)); } };
}
/** Mamas Shibshib, Spitze nach +Z, Länge ≈ 5 */
function slipper() {
  const f = new THREE.Group(), pink = mat('#f23d86', { emissive: '#8a0f45', emissiveIntensity: 0.25 }), dk = mat('#c92468'); const so = ball(1, dk, 1.75, 0.3, 2.5, 20, 8); f.add(so); const up = ball(1, pink, 1.72, 1.35, 1.75, 20, 12); up.position.set(0, 0.47, 0.65); f.add(up); const inn = ball(1, mat('#8a1546'), 1.35, 0.1, 1.5, 16, 6); inn.position.set(0, 0.3, -0.9); f.add(inn);
  for (let i = 0; i < 12; i++) { const a = -0.2 + i / 11 * 3.54, b = ball(0.24, mat('#ffb3d3'), 1, 1, 1, 7, 5); b.position.set(Math.cos(a) * 1.35, 1.07, -0.15 - Math.sin(a) * 1.35 + 0.2); f.add(b); }
  const fl = new THREE.Group(); fl.position.set(0, 1.58, 1.52); fl.rotation.x = -0.92; f.add(fl); for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283, p = ball(0.27, mat('#ffffff'), 1, 1.7, 0.4, 8, 6); p.position.set(Math.sin(a) * 0.5, Math.cos(a) * 0.5, 0.05); p.rotation.z = -a; fl.add(p); } const c = ball(0.27, mat('#ffc62e'), 1, 1, 0.6, 10, 8); c.position.z = 0.14; fl.add(c); return f;
}
export const DW = 18, DH = 24, HOLE = -3.6;                      // Kleid: Breite, Höhe, Lochmitte relativ zur Kleidmitte
function dressTex(hole) {
  return canvasTex(1440, 1920, (x, w, h) => {
    const u = w / DW, X = v => w / 2 + v * u, Y = v => h / 2 - v * u, path = () => { x.beginPath(); x.moveTo(X(-2.5), Y(11.6)); x.lineTo(X(-1.7), Y(11.6)); x.quadraticCurveTo(X(-1.6), Y(9.4), X(0), Y(8.9)); x.quadraticCurveTo(X(1.6), Y(9.4), X(1.7), Y(11.6)); x.lineTo(X(2.5), Y(11.6)); x.quadraticCurveTo(X(2.9), Y(8.5), X(3.2), Y(8)); x.quadraticCurveTo(X(2.2), Y(6), X(2.2), Y(4.6)); x.bezierCurveTo(X(4.2), Y(2.4), X(7.6), Y(-3), X(8.6), Y(-10.6)); for (let i = 0; i < 9; i++) { const a = 8.6 - i * 1.911, b = a - 1.911; x.quadraticCurveTo(X((a + b) / 2), Y(-12.4), X(b), Y(-10.6)); } x.bezierCurveTo(X(-7.6), Y(-3), X(-4.2), Y(2.4), X(-2.2), Y(4.6)); x.quadraticCurveTo(X(-2.2), Y(6), X(-3.2), Y(8)); x.quadraticCurveTo(X(-2.9), Y(8.5), X(-2.5), Y(11.6)); x.closePath(); };
    path(); x.fillStyle = '#ffffff'; x.fill(); x.save(); path(); x.clip();
    for (let i = -8; i <= 8; i++) { const g = x.createLinearGradient(X(i * 0.3 - 0.3), 0, X(i * 0.3 + 0.3), 0); x.strokeStyle = i % 2 ? 'rgba(150,160,205,.34)' : 'rgba(190,196,226,.4)'; x.lineWidth = 16; x.beginPath(); x.moveTo(X(i * 0.24), Y(4.6)); x.quadraticCurveTo(X(i * 0.62), Y(-2), X(i * 1.05), Y(-12)); x.stroke(); }
    for (const [yy, n] of [[-8.7, 14], [-10.3, 16]]) for (let i = 0; i < n; i++) { const a = -9 + 18 * (i + 0.5) / n; x.fillStyle = 'rgba(214,218,240,.95)'; x.beginPath(); x.arc(X(a), Y(yy - 0.02 * a * a * -0.4), 0.55 * u, 0, Math.PI); x.fill(); x.fillStyle = '#ffffff'; x.beginPath(); x.arc(X(a), Y(yy - 0.1), 0.16 * u, 0, 7); x.fill(); }
    x.fillStyle = '#ffcf3a'; x.fillRect(X(-3), Y(5.0), 6 * u, 0.8 * u); const r = rng(8); for (let i = 0; i < 60; i++) { x.fillStyle = i % 3 ? '#e6e9f7' : '#ffd98a'; x.beginPath(); x.arc(X(-2.6 + r() * 5.2), Y(5.6 + r() * 3), 0.1 * u, 0, 7); x.fill(); } for (const s of [-1, 0, 1]) { x.fillStyle = '#ff8fb3'; for (let k = 0; k < 5; k++) { x.beginPath(); x.arc(X(s * 0.75 + Math.cos(k * 1.257) * 0.24), Y(4.6 + Math.sin(k * 1.257) * 0.24), 0.22 * u, 0, 7); x.fill(); } x.fillStyle = '#ffffff'; x.beginPath(); x.arc(X(s * 0.75), Y(4.6), 0.15 * u, 0, 7); x.fill(); } x.restore();
    if (hole) { const P = k => { x.save(); x.translate(X(0), Y(HOLE + 0.45)); x.scale(u, -u); x.beginPath(); foot(x, k); x.closePath(); x.restore(); }; x.save(); x.globalCompositeOperation = 'source-atop'; for (const [k, c] of [[1.42, 'rgba(236,190,120,.55)'], [1.32, 'rgba(205,130,55,.75)'], [1.22, 'rgba(130,66,22,.95)'], [1.12, '#2a140c']]) { P(k); x.fillStyle = c; x.fill(); } x.globalCompositeOperation = 'destination-out'; P(1.03); x.fillStyle = '#000'; x.fill(); x.restore(); }
  });
}
function dress() {
  const g = new THREE.PlaneGeometry(DW, DH, 26, 32), ms = [0, 1].map(h => new THREE.MeshLambertMaterial({ map: dressTex(h), alphaTest: 0.5, side: THREE.DoubleSide, emissive: '#8f96b8', emissiveIntensity: 0.25 })), m = mesh(g, ms[1]), p = g.getAttribute('position'), b = Float32Array.from(p.array);
  m.wave = (t, a = 0.35) => { for (let i = 0; i < p.count; i++) { const x = b[i * 3], y = b[i * 3 + 1], k = clamp((12 - y) / 24) ** 0.8; p.setZ(i, a * k * (Math.sin(x * 0.75 + t * 3.1) + 0.6 * Math.sin(x * 0.4 - y * 0.35 + t * 4.3)) + 0.22 * k * Math.sin(x * 2.1)); } p.needsUpdate = true; g.computeVertexNormals(); }; m.burnt = v => { m.material = ms[v ? 1 : 0]; }; return m;
}
/** Weißer Stoffhaufen unter dem gelandeten Bügeleisen + wachsender Brandfleck */
function pile() {
  const g = new THREE.Group(), geo = new THREE.PlaneGeometry(19, 19, 34, 34), p = geo.getAttribute('position'), r = rng(6); geo.rotateX(-Math.PI / 2);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z), a = Math.atan2(z, x), R = 8.6 + 0.8 * Math.sin(a * 5) + 0.5 * Math.sin(a * 9 + 1), k = d > R ? R / d : 1; p.setX(i, x * k); p.setZ(i, z * k); p.setY(i, 0.05 + clamp((R - d) / 2.2) * (d < 4.6 ? 0.42 : 0.42 + 0.7 * (0.5 + 0.5 * Math.sin(a * 7 + d * 0.9)) * clamp((d - 4.6) / 1.6))); } geo.computeVertexNormals();
  g.add(mesh(geo, new THREE.MeshLambertMaterial({ color: '#ffffff', side: THREE.DoubleSide, flatShading: true, emissive: '#8f96b8', emissiveIntensity: 0.3 }))); for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283, b = ball(0.42, mat('#e6e9f7'), 1.3, 0.5, 1.3, 8, 5); const R = 8.6 + 0.8 * Math.sin(a * 5) + 0.5 * Math.sin(a * 9 + 1); b.position.set(Math.cos(a) * R, 0.12, Math.sin(a) * R); g.add(b); }
  const scorch = [['#e8b875', 1.36], ['#a85f22', 1.24], ['#3a1c10', 1.12]].map(([c, k], i) => { const sg = new THREE.ShapeGeometry(foot(new THREE.Shape(), k), 10); sg.rotateX(Math.PI / 2); const m = new THREE.Mesh(sg, basic(c, { side: THREE.DoubleSide })); m.position.y = 0.5 + i * 0.015; g.add(m); return m; });
  g.burn = v => scorch.forEach((m, i) => { const k = clamp(v * 3 - i * 0.7) * 0.28 + 0.74; m.scale.set(k, 1, k); m.visible = v > 0.02; }); return g;
}
/** Der „Helikopter“: Deckenventilator, Nabe bei y = 0 */
function fan() {
  const g = new THREE.Group(), gold = mat('#ffcf3a', { emissive: '#8a5a00', emissiveIntensity: 0.5 }), wood = mat('#c8452f', { emissive: '#6a1408', emissiveIntensity: 0.35 }), rot = new THREE.Group(); g.add(rot);
  g.add(cyl(0.22, 0.22, 26, 10, gold, 0, 13.6, 0), cyl(1.0, 0.45, 0.9, 18, gold, 0, 1.5, 0)); rot.add(cyl(1.55, 1.8, 0.95, 24, gold, 0, 0.45, 0), cyl(1.8, 1.3, 0.5, 24, mat('#fff0c8'), 0, -0.25, 0));
  for (let i = 0; i < 4; i++) { const b = new THREE.Group(); b.rotation.y = i * Math.PI / 2; const a = box(0.5, 0.16, 2.2, gold, 0, 0.35, 2.4); b.add(a); const sh = new THREE.Shape(); sh.moveTo(-0.7, 0); sh.lineTo(0.7, 0); sh.quadraticCurveTo(1.25, 3, 1.1, 5.6); sh.quadraticCurveTo(0, 6.5, -1.1, 5.6); sh.quadraticCurveTo(-1.25, 3, -0.7, 0); const bg = new THREE.ExtrudeGeometry(sh, { depth: 0.16, bevelEnabled: false, curveSegments: 6 }); bg.rotateX(Math.PI / 2); const m = mesh(bg, wood); m.position.set(0, 0.45, 3.0); m.rotation.z = 0.2; b.add(m); const st = box(1.7, 0.2, 0.5, mat('#ffffff'), 0, 0.42, 7.6); st.rotation.z = 0.2; b.add(st); rot.add(b); }
  const globe = new THREE.Mesh(new THREE.SphereGeometry(1.15, 20, 14), basic('#fff6c8')); globe.position.y = -1.1; g.add(globe); g.add(cyl(1.0, 1.0, 0.3, 20, gold, 0, -0.55, 0)); g.spin = a => { rot.rotation.y = a; }; return g;
}
/** Wäscheleine im Hof: Seil, Klammern, Socken (Leine liegt bei y = 0 entlang x) */
function clothesline() {
  const g = new THREE.Group(); g.add((() => { const c = cyl(0.07, 0.07, 60, 6, mat('#fff6e2'), 0, 0, 0); c.rotation.z = Math.PI / 2; return c; })()); const wood = mat('#f2b06a'), peg = (x, y = 0) => { const p = new THREE.Group(); p.add(box(0.26, 1.15, 0.2, wood, -0.0, -0.12, -0.17), box(0.26, 1.15, 0.2, wood, 0, -0.12, 0.17), box(0.3, 0.12, 0.6, mat('#9aa3b5'), 0, 0.05, 0)); p.position.set(x, y, 0); g.add(p); return p; };
  const socks = []; for (const [x, c, d] of [[-7.6, '#e8503f', '#ffd23a'], [7.4, '#1fa095', '#fff0c8']]) { const s = new THREE.Group(); s.add(box(1.0, 2.6, 0.24, mat(c), 0, -1.5, 0), box(1.9, 0.95, 0.24, mat(c), 0.42, -2.75, 0), box(1.06, 0.4, 0.28, mat(d), 0, -0.5, 0), box(1.02, 0.3, 0.27, mat(d), 0, -1.4, 0)); s.position.set(x, 0, 0); g.add(s); peg(x); socks.push(s); }
  return { g, peg, socks };
}
export function laundry(robeTex) {
  const D = garage(robeTex), s = D.s, T = table(); s.add(T.g); T.g.position.y = BH;
  const plate = new THREE.Group(); plate.add(box(2.4, 2.4, 0.3, mat('#ffffff'), 0, 0, 0), cyl(0.5, 0.5, 0.9, 12, mat('#17171c'), 0, 0, 0.5)); plate.children[1].rotation.x = Math.PI / 2; plate.position.set(SOCKET[0], SOCKET[1], SOCKET[2] - 0.3); s.add(plate);
  const dl = dial(); dl.g.position.set(0, 1.42, 2.72); dl.g.rotation.x = -0.72; D.iron.add(dl.g); const cable = D.iron.children[D.iron.children.length - 2], sole = D.iron.children[0].material, body = D.iron.children[1].material, c0 = new THREE.Color('#b36b00'), c1 = new THREE.Color('#ff2408'), s0 = new THREE.Color('#7d879c');
  const y0 = new THREE.Color('#ffcb05'), y1 = new THREE.Color('#ff5a1a'); D.iron.children[3].material = mat('#fff1d2', { emissive: '#a08a5a', emissiveIntensity: 0.25 });
  const heat = v => { body.color.copy(y0).lerp(y1, clamp(v) * 0.85); sole.emissive.copy(s0).lerp(c1, clamp(v * 1.3)); sole.emissiveIntensity = lerp(0.4, 1.5, v); body.emissive.copy(c0).lerp(c1, v * 0.75); body.emissiveIntensity = lerp(0.35, 0.8, v); };
  const cm = mesh(new THREE.CylinderGeometry(0.13, 0.13, 1, 8), mat('#17171c')); s.add(cm); const cord = (a, b) => { const A = V(...a), B = V(...b), l = A.distanceTo(B); cm.visible = true; cable.visible = false; cm.position.copy(A).add(B).multiplyScalar(0.5); cm.scale.set(1, l, 1); cm.quaternion.setFromUnitVectors(UP, B.sub(A).normalize()); };
  const shib = slipper(); s.add(shib); const dr = dress(); s.add(dr); const pl = pile(); s.add(pl); const fn = fan(); s.add(fn); const cl = clothesline(); s.add(cl.g); cl.pegs = [-2.45, -1.1, 1.1, 2.45].map(x => cl.peg(x));
  // Mamas Arme: halten das Kleid (grip) bzw. den Shibshib (arm)
  const skin = mat('#93cf5a'), st = robeTex.clone(); st.repeat.set(3, 2); st.needsUpdate = true; const sm = new THREE.MeshLambertMaterial({ map: st, flatShading: true }), seg = (G, a, b, r0, r1, m) => { const A = V(...a), B = V(...b), c = mesh(new THREE.CylinderGeometry(r1, r0, A.distanceTo(B), 12), m); c.position.copy(A).add(B).multiplyScalar(0.5); c.quaternion.setFromUnitVectors(UP, B.sub(A).normalize()); G.add(c); }, fist = (G, x, y, z, k = 1) => { const h = ball(1.2 * k, skin, 1, 0.9, 1, 12, 8); h.position.set(x, y, z); G.add(h); for (let i = 0; i < 3; i++) { const f = ball(0.45 * k, skin, 1, 1.25, 1, 8, 6); f.position.set(x + (i - 1) * 0.72 * k, y - 0.15 * k, z + 1.0 * k); G.add(f); } };
  const grip = new THREE.Group(); s.add(grip); for (const k of [-1, 1]) { seg(grip, [k * 3.2, 31, -7], [k * 7.0, 27.5, -4], 1.7, 1.6, sm); const e = ball(1.62, sm, 1, 1, 1, 12, 8); e.position.set(k * 7.0, 27.5, -4); grip.add(e); seg(grip, [k * 7.0, 27.5, -4], [k * 3.3, 25.0, -1.4], 1.6, 1.15, sm); fist(grip, k * 2.4, 24.5, -0.7); }
  const arm = new THREE.Group(); s.add(arm); seg(arm, [0, -11, -1.4], [0, -1.4, 0], 1.9, 1.35, sm); fist(arm, 0, 0, 0, 1.15);
  const flat = [0, 1].map(() => { const g = new THREE.Group(); s.add(g); return g; });
  const base = D.reset; D.reset = () => { base(); D.R.g.visible = false; D.iron.visible = true; T.g.visible = false; plate.visible = true; heat(0); dl.gear(0); cm.visible = false; cable.visible = true; shib.visible = false; shib.scale.setScalar(1); shib.rotation.set(0, 0, 0, 'YXZ'); dr.visible = false; dr.scale.setScalar(1); dr.rotation.set(0, 0, 0); dr.burnt(1); pl.visible = false; pl.position.set(0, 0, 0); pl.burn(0); fn.visible = false; cl.g.visible = false; grip.visible = arm.visible = false; flat.forEach(f => { f.scale.setScalar(1); f.rotation.set(0, 0, 0); f.position.set(0, 0, 0); }); };
  return Object.assign(D, { plate, table: T.g, road: T.road, dial: dl, heat, cord, shib, dress: dr, pile: pl, fan: fn, line: cl, grip, arm, flat });
}
