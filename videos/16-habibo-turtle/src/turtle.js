// Habibo & Mahmoud – prozedurale Low-Poly-Schildkröten mit Gesichts-Rig (three.js).
// Blickrichtung +Z, Boden y=0, Kopfradius ≈ 1.
import * as THREE from './three.module.min.js';

export const lerp = (a, b, t) => a + (b - a) * t;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const mat = (color, o = {}) => new THREE.MeshLambertMaterial({ color, flatShading: true, ...o });

export function mesh(geo, material, cast = true, receive = true) {
  const m = new THREE.Mesh(geo, material); m.castShadow = cast; m.receiveShadow = receive; return m;
}
export function ball(r, material, sx = 1, sy = 1, sz = 1, seg = 12, rings = 8) {
  const m = mesh(new THREE.SphereGeometry(r, seg, rings), material); m.scale.set(sx, sy, sz); return m;
}

/* ---------- Panzer: echte Voronoi-Platten auf einer Kuppel ---------- */
function shellGeometry(rx, ry, rz, { gap = 0.93, lift = 0.075, colorA, colorB, seed = 3 }) {
  const ico = new THREE.IcosahedronGeometry(1, 0).getAttribute('position');
  const sites = [], seen = new Set();
  const add = v => { const k = v.toArray().map(x => x.toFixed(3)).join(); if (!seen.has(k)) { seen.add(k); sites.push(v.clone().normalize()); } };
  const rot = new THREE.Euler(0.36, 0.2, 0);
  for (let i = 0; i < ico.count; i += 3) {
    const [a, b, c] = [0, 1, 2].map(k => new THREE.Vector3().fromBufferAttribute(ico, i + k));
    add(a); add(b); add(c); add(a.clone().add(b).add(c));
  }
  sites.forEach(s => s.applyEuler(rot));
  const pos = [], col = [], r = rng(seed);
  const A = new THREE.Color(colorA), B = new THREE.Color(colorB);
  const map = v => { const w = v.clone(); const l = w.length(); w.divideScalar(l); w.y = Math.max(w.y, 0.0); return new THREE.Vector3(w.x * rx * l, w.y * ry * l, w.z * rz * l); };
  for (const s of sites) {
    if (s.y < -0.12) continue;
    const u = new THREE.Vector3(0, 1, 0).cross(s); if (u.lengthSq() < 1e-4) u.set(1, 0, 0); u.normalize();
    const w = s.clone().cross(u);
    let poly = [[-2, -2], [2, -2], [2, 2], [-2, 2]];
    for (const q of sites) {
      if (q === s) continue;
      // Ebene (s-q)·p >= 0 mit p = s + x u + y w
      const n = s.clone().sub(q), c = n.dot(s), nx = n.dot(u), ny = n.dot(w), out = [];
      for (let i = 0; i < poly.length; i++) {
        const p = poly[i], p2 = poly[(i + 1) % poly.length];
        const d1 = c + nx * p[0] + ny * p[1], d2 = c + nx * p2[0] + ny * p2[1];
        if (d1 >= 0) out.push(p);
        if (d1 * d2 < 0) { const t = d1 / (d1 - d2); out.push([lerp(p[0], p2[0], t), lerp(p[1], p2[1], t)]); }
      }
      poly = out; if (!poly.length) break;
    }
    const at = (p, k, h) => map(s.clone().addScaledVector(u, p[0] * k).addScaledVector(w, p[1] * k).normalize().multiplyScalar(h));
    const base = poly.map(p => at(p, gap, 0.985)), mid = poly.map(p => at(p, gap, 1 + lift * 0.55)), top = poly.map(p => at(p, gap * 0.76, 1 + lift)), cen = map(s.clone().multiplyScalar(1 + lift * 1.25));
    const c0 = A.clone().lerp(B, r()), cd = c0.clone().multiplyScalar(0.72), cm = c0.clone().multiplyScalar(0.9);
    const tri = (a, b, c, k) => { pos.push(...a.toArray(), ...b.toArray(), ...c.toArray()); for (let i = 0; i < 3; i++) col.push(k.r, k.g, k.b); };
    for (let i = 0; i < poly.length; i++) {
      const j = (i + 1) % poly.length;
      tri(base[i], base[j], mid[j], cd); tri(base[i], mid[j], mid[i], cd);
      tri(mid[i], mid[j], top[j], cm); tri(mid[i], top[j], top[i], cm);
      tri(top[i], top[j], cen, c0);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  return g;
}

/* ---------- Kopf ---------- */
const HX = 1.1, HY = 0.96, HZ = 0.98;           // Ellipsoid-Halbachsen
function onHead(x, y, off = 0) {                 // Punkt der Gesichtsfläche über (x,y)
  const k = Math.sqrt(Math.max(0.02, 1 - (x / HX) ** 2 - (y / HY) ** 2));
  const n = new THREE.Vector3(x / HX / HX, y / HY / HY, k / HZ).normalize();
  return new THREE.Vector3(x, y, k * HZ).addScaledVector(n, off);
}
function headGeometry(top, bottom) {
  let g = new THREE.SphereGeometry(1, 26, 17); g.scale(HX, HY, HZ); g = g.toNonIndexed();
  const p = g.getAttribute('position'), col = new Float32Array(p.count * 3), r = rng(11);
  const T = new THREE.Color(top), B = new THREE.Color(bottom);
  for (let i = 0; i < p.count; i += 6) {
    let cx = 0, cy = 0, cz = 0; const n = Math.min(6, p.count - i);
    for (let k = 0; k < n; k++) { cx += p.getX(i + k) / n; cy += p.getY(i + k) / n; cz += p.getZ(i + k) / n; }
    const edge = -0.27 + 0.05 * Math.sin(cx * 9) - 0.18 * smooth(0.55, 1.05, Math.abs(cx)) - 0.5 * smooth(0.35, -0.5, cz);
    const c = (cy < edge ? B.clone() : T.clone().lerp(B, 0.16 * smooth(0.35, -0.3, cy))).multiplyScalar(0.965 + 0.07 * r());
    for (let k = 0; k < n; k++) col.set([c.r, c.g, c.b], (i + k) * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}

/* Gesichtsfläche zwischen zwei Kurven, jedes Bild neu auf den Kopf projiziert */
class Patch {
  constructor(color, nx, ny, off) {
    this.nx = nx; this.ny = ny; this.off = off;
    this.g = new THREE.BufferGeometry();
    this.g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((nx + 1) * (ny + 1) * 3), 3));
    const idx = []; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1; idx.push(a, c, b, b, c, d); }
    this.g.setIndex(idx);
    this.m = new THREE.Mesh(this.g, new THREE.MeshBasicMaterial({ color, side: THREE.DoubleSide }));
    this.m.frustumCulled = false;
  }
  set(x0, x1, yu, yl) {
    const p = this.g.getAttribute('position');
    for (let j = 0; j <= this.ny; j++) for (let i = 0; i <= this.nx; i++) {
      const x = lerp(x0, x1, i / this.nx), y = lerp(yu(x), yl(x), j / this.ny), v = onHead(x, y, this.off);
      p.setXYZ(j * (this.nx + 1) + i, v.x, v.y, v.z);
    }
    p.needsUpdate = true;
  }
}

/* ---------- Schemagh ---------- */
export function checkTexture(color = '#d3202c', base = '#fbf6ee') {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
  x.fillStyle = base; x.fillRect(0, 0, 256, 256); x.fillStyle = color;
  const s = 64; // Hahnentritt-artiges Karo
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
    const X = i * s, Y = j * s;
    x.fillRect(X + 6, Y + 6, 34, 34);
    x.save(); x.translate(X + 40, Y + 6); x.beginPath(); x.moveTo(0, 0); x.lineTo(20, 0); x.lineTo(0, 20); x.fill(); x.restore();
    x.save(); x.translate(X + 6, Y + 40); x.beginPath(); x.moveTo(0, 0); x.lineTo(20, 0); x.lineTo(0, 20); x.fill(); x.restore();
    x.fillRect(X + 40, Y + 40, 8, 8);
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
class Cloth {
  constructor(tex, hem = '#fbf6ee') {
    this.nu = 64; this.nv = 22; const { nu, nv } = this;
    this.g = new THREE.BufferGeometry(); this.rest = [];
    const uv = [], idx = [];
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      const phi = lerp(-Math.PI, Math.PI, i / nu), t = j / nv, a = Math.abs(phi);
      const side = smooth(0.92, 1.12, a);                 // 0 = Stirn, 1 = hängende Bahn
      const yFront = 0.735 - 0.02 * Math.cos(phi * 2), yHem = lerp(yFront, -0.98 + 0.3 * smooth(1.7, 3.0, a) + 0.08 * Math.cos(phi * 5), side);
      const k = 1.075, theta0 = Math.acos(clamp(yFront / (HY * k), -1, 1));
      let p, hang = 0, arc;
      const L1 = 1.15, L2 = Math.max(0, 0.42 - yHem) * side, d = t * (L1 + L2);
      if (d <= L1 || L2 === 0) {
        const th = (L2 === 0 ? t : d / L1) * lerp(theta0, Math.acos(0.42 / (HY * k)), side);
        p = new THREE.Vector3(Math.sin(th) * Math.sin(phi) * HX * k, Math.cos(th) * HY * k, Math.sin(th) * Math.cos(phi) * HZ * k);
        arc = d;
      } else {
        const th = Math.acos(0.42 / (HY * k)), h = d - L1; hang = h / 1.6;
        const fold = 0.05 * Math.sin(phi * 11) * clamp(h * 1.4) + 0.03 * Math.sin(phi * 23 + 1) * clamp(h);
        const rr = Math.sin(th) * (1 + 0.2 * smooth(0, 0.55, h) + 0.05 * h) + fold;
        p = new THREE.Vector3(rr * Math.sin(phi) * HX * k, 0.42 - h, rr * Math.cos(phi) * HZ * k);
        arc = d;
      }
      this.rest.push({ p, hang }); uv.push(phi * 1.95, arc * 2.15);
      if (j < nv && i < nu) { const q = j * (nu + 1) + i; idx.push(q, q + nu + 1, q + 1, q + 1, q + nu + 1, q + nu + 2); }
    }
    this.g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.rest.length * 3), 3));
    this.g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); this.g.setIndex(idx);
    this.m = mesh(this.g, new THREE.MeshLambertMaterial({ map: tex, side: THREE.DoubleSide, flatShading: true })); this.m.frustumCulled = false;
    this.pose(0, 0, 0, 0);
  }
  pose(t, swayX, back, flutter) {
    const p = this.g.getAttribute('position');
    for (let i = 0; i < this.rest.length; i++) {
      const { p: r, hang: h } = this.rest[i], k = h * h, f = flutter * h * Math.sin(t * 17 + r.x * 3 + r.y * 5);
      p.setXYZ(i, r.x + swayX * k * 1.3 + f * 0.08, r.y + back * k * 0.75 + Math.abs(swayX) * k * 0.1 + f * 0.05, r.z - back * k * 1.7 + f * 0.1);
    }
    p.needsUpdate = true; this.g.computeVertexNormals();
  }
}

/* ---------- Mienen ---------- */
const N = { lid: 0, low: 0, browY: 0, browA: 0, browD: 0, eye: 1, happy: 0, curve: 0.05, w: 0.34, teeth: 0, tear: 0, sweat: 0, pitch: 0, yaw: 0, roll: 0, gx: 0, gy: 0 };
export const FACE = {
  neutral: N,
  proud: { ...N, lid: 0.32, browY: 0.07, curve: 0.55, w: 0.36, pitch: -0.1 },
  happy: { ...N, happy: 1, browY: 0.1, curve: 0.9, w: 0.4 },
  curious: { ...N, browY: 0.05, browD: 0.14, curve: -0.1, w: 0.22, gy: -0.3 },
  shock: { ...N, eye: 1.14, browY: 0.24, browA: -0.1, curve: -0.2, w: 0.44, teeth: 1 },
  angry: { ...N, lid: 0.1, low: 0.12, browY: -0.13, browA: 0.52, curve: -0.6, w: 0.36, teeth: 0 },
  rage: { ...N, eye: 1.1, browY: -0.06, browA: 0.6, curve: -0.3, w: 0.52, teeth: 1 },
  sad: { ...N, eye: 1.08, browY: 0.13, browA: -0.42, curve: -0.6, w: 0.28 },
  dreamy: { ...N, lid: 0.12, browY: 0.13, browA: -0.22, curve: 0.55, w: 0.32, gy: 0.35, pitch: -0.12 },
  charm: { ...N, lid: 0.25, low: 0.12, browY: 0.08, browD: 0.12, curve: 0.75, w: 0.42 },
  dead: { ...N, lid: 0.55, browY: -0.02, curve: -0.08, w: 0.26 },
  tired: { ...N, lid: 0.72, low: 0.1, browY: 0.04, browA: -0.3, curve: -0.4, w: 0.26, sweat: 1, pitch: 0.1 },
  smug: { ...N, lid: 0.48, low: 0.15, browY: 0.02, browD: 0.18, curve: 0.6, w: 0.32 },
};
export function mixFace(a, b, t) { const o = {}; for (const k in N) o[k] = lerp((a[k] ?? N[k]), (b[k] ?? N[k]), t); return o; }

/* ---------- Schildkröte ---------- */
export class Turtle {
  constructor({ skin = '#7ed63a', muzzle = '#eee88f', shellA = '#c9812f', shellB = '#dd9a3f', rim = '#f0b95a', dark = '#6d3a14', check = '#d3202c', shades = false, tache = true, chain = false } = {}) {
    const root = this.root = new THREE.Group(), body = this.body = new THREE.Group(); root.add(body);
    const skinM = mat(skin), skinD = mat(new THREE.Color(skin).multiplyScalar(0.8)), cream = mat('#f6ecc4'), black = new THREE.MeshLambertMaterial({ color: '#0b0a0d', flatShading: false });
    // Panzer
    const shell = this.shell = new THREE.Group(); shell.position.set(0, 0.62, -1.0); body.add(shell);
    const dome = mesh(new THREE.SphereGeometry(1, 20, 8, 0, Math.PI * 2, 0, Math.PI / 2), mat(dark)); dome.scale.set(1.28, 1.02, 1.52); shell.add(dome);
    shell.add(mesh(shellGeometry(1.29, 1.03, 1.53, { colorA: shellA, colorB: shellB }), new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true })));
    const rimM = mesh(new THREE.TorusGeometry(1, 0.1, 6, 22), mat(rim)); rimM.rotation.x = Math.PI / 2; rimM.scale.set(1.33, 1.6, 1.25); shell.add(rimM);
    const belly = ball(1, cream, 1.16, 0.42, 1.42, 16, 8); belly.position.y = -0.04; shell.add(belly);
    const tail = mesh(new THREE.ConeGeometry(0.16, 0.5, 6), skinM); tail.rotation.x = -Math.PI / 2 - 0.25; tail.position.set(0, -0.08, -1.7); shell.add(tail);
    // Beine
    this.legs = [];
    for (const [x, z, f] of [[-0.98, 0.02, 1], [0.98, 0.02, 1], [-0.98, -1.9, 0], [0.98, -1.9, 0]]) {
      const hip = new THREE.Group(); hip.position.set(x, 0.62, z);
      const up = ball(0.36, skinM, 1, 1.0, 1.05, 9, 6); up.position.y = -0.05; hip.add(up);
      const low = ball(0.34, skinD, 1.02, 0.72, 1.12, 9, 6); low.position.set(0, -0.38, 0.08); hip.add(low);
      for (let i = -1; i <= 1; i++) { const n = ball(0.085, cream, 1, 0.85, 1.1, 6, 5); n.position.set(i * 0.17, -0.5, 0.41 - Math.abs(i) * 0.05); hip.add(n); }
      body.add(hip); this.legs.push({ hip, x, z, f });
    }
    const neck = this.neck = ball(0.62, mat(muzzle), 0.95, 0.8, 1, 12, 8); neck.position.set(0, 0.86, 0.15); body.add(neck);
    // Kopf
    const head = this.head = new THREE.Group(); head.position.set(0, 1.42, 0.62); body.add(head);
    head.add(mesh(headGeometry(skin, muzzle), new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true })));
    const spot = mat(new THREE.Color(skin).multiplyScalar(0.62));
    for (const s of [-1, 1]) {
      const n = ball(0.034, mat('#2d5a16'), 0.8, 1.2, 0.5, 8, 6); n.position.copy(onHead(s * 0.085, -0.035, 0.004)); head.add(n);
      [[0.78, -0.2], [0.86, -0.12], [0.88, -0.27], [0.79, -0.33]].forEach(([x, y], i) => { const f = ball(0.032 + 0.006 * (i % 2), spot, 1, 1, 0.4, 7, 5); const q = onHead(s * x, y, 0); f.position.copy(q); f.lookAt(q.clone().multiplyScalar(2)); head.add(f); });
    }
    // Augen
    this.eyes = [];
    for (const s of [-1, 1]) {
      const g = new THREE.Group(), q = onHead(s * 0.5, 0.1, -0.03); g.position.copy(q);
      const n = new THREE.Vector3(q.x * 0.62, q.y * 0.35, q.z).normalize(); g.lookAt(q.clone().add(n)); g.rotation.z += s * -0.07; head.add(g);
      const ring = ball(1, spot, 0.335, 0.415, 0.1, 22, 14); g.add(ring);
      const open = new THREE.Group(); g.add(open);
      const eb = new THREE.Mesh(new THREE.SphereGeometry(1, 28, 18), black); eb.scale.set(0.29, 0.37, 0.17); open.add(eb);
      const white = new THREE.MeshBasicMaterial({ color: '#ffffff' });
      const h1 = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 10), white), h2 = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8), white);
      h1.scale.set(0.088, 0.115, 0.03); h2.scale.set(0.04, 0.05, 0.02); open.add(h1, h2);
      const lidM = mat(new THREE.Color(skin).multiplyScalar(0.86), { side: THREE.DoubleSide });
      const lid = new THREE.Group(); lid.scale.set(0.315, 0.395, 0.2); const lidMesh = mesh(new THREE.SphereGeometry(1, 20, 8, 0, Math.PI * 2, 0, Math.PI / 2), lidM, false); lid.add(lidMesh); g.add(lid);
      const low = new THREE.Group(); low.scale.copy(lid.scale); const lowMesh = mesh(new THREE.SphereGeometry(1, 20, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), lidM, false); low.add(lowMesh); g.add(low);
      // Lachendes Auge (Bogen)
      const pts = []; for (let i = 0; i <= 12; i++) { const a = Math.PI * (0.12 + 0.76 * i / 12); pts.push(new THREE.Vector3(Math.cos(a) * 0.29, Math.sin(a) * 0.24 - 0.12, 0.12 - 0.06 * Math.abs(Math.cos(a)))); }
      const arc = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.034, 6), black); g.add(arc);
      const cover = ball(1, mat(skin), 0.315, 0.395, 0.13, 20, 12); g.add(cover);
      const tear = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8), new THREE.MeshBasicMaterial({ color: '#8fe6ff' })); tear.position.set(s * 0.1, -0.38, 0.11); g.add(tear);
      this.eyes.push({ g, s, open, h1, h2, lid, low, lidMesh, lowMesh, arc, cover, tear });
    }
    // Brauen: dick, schwarz, leicht buschig
    this.brows = [];
    const browM = mat('#17130f');
    for (const s of [-1, 1]) {
      const b = new THREE.Group(), geo = new THREE.CapsuleGeometry(0.062, 0.42, 3, 7); geo.rotateZ(Math.PI / 2);
      const p = geo.getAttribute('position'); for (let i = 0; i < p.count; i++) { const x = p.getX(i) * -s; p.setY(i, p.getY(i) * (1.12 + x * 0.9) - (p.getX(i) ** 2) * 0.5); }
      b.add(mesh(geo, browM)); head.add(b); this.brows.push({ b, s });
    }
    // Mund
    this.mLine = new Patch('#2a0f0b', 24, 1, 0.012); this.mFill = new Patch('#57101a', 24, 6, 0.014); this.mTongue = new Patch('#f47f78', 18, 3, 0.02); this.mTeeth = new Patch('#fff6dd', 14, 2, 0.022); this.mEdge = new Patch('#2a0f0b', 28, 6, 0.01);
    for (const m of [this.mEdge, this.mLine, this.mFill, this.mTongue, this.mTeeth]) head.add(m.m);
    // Schnurrbart
    this.tache = [];
    if (tache) for (const s of [-1, 1]) {
      const curve = new THREE.CatmullRomCurve3([[-0.03, -0.17], [0.17, -0.18], [0.36, -0.25], [0.54, -0.27], [0.67, -0.17]].map(([x, y]) => onHead(s * x, y, 0.045)));
      const geo = new THREE.TubeGeometry(curve, 14, 1, 7), p = geo.getAttribute('position'), rad = 7 + 1;
      for (let i = 0; i <= 14; i++) { const c = curve.getPointAt(i / 14), k = i / 14, w = 0.098 * Math.sin(Math.PI * clamp(0.2 + k * 0.8)) ** 0.8 + 0.012; for (let j = 0; j < rad; j++) { const id = i * rad + j, v = new THREE.Vector3().fromBufferAttribute(p, id).sub(c); v.y *= 1.12; v.multiplyScalar(w).add(c); p.setXYZ(id, v.x, v.y, v.z); } }
      const g = new THREE.Group(), pv = onHead(0, -0.18, 0); const m = mesh(geo, browM); m.position.copy(pv).negate(); g.position.copy(pv); g.add(m); head.add(g); this.tache.push({ g, s });
    }
    // Kopftuch + Agal
    const tex = checkTexture(check); tex.repeat.set(1, 1);
    this.cloth = new Cloth(tex); head.add(this.cloth.m);
    const agal = this.agal = new THREE.Group(), am = mat('#141216');
    for (let i = 0; i < 2; i++) { const t = mesh(new THREE.TorusGeometry(1, 0.062, 7, 30), am); t.rotation.x = Math.PI / 2; const y = 0.775 + i * 0.085, r = Math.sqrt(1 - (y / (HY * 1.1)) ** 2) * 1.1; t.scale.set(r * HX * 1.0, r * HZ * 1.0, 1); t.position.y = y; agal.add(t); }
    agal.rotation.x = -0.07; head.add(agal);
    // Schweiß
    this.sweat = []; for (const [x, y] of [[0.84, 0.42], [-0.9, 0.12]]) { const d = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshBasicMaterial({ color: '#a5ecff' })); d.userData = { x, y }; head.add(d); this.sweat.push(d); }
    if (shades) {
      const sg = this.shades = new THREE.Group(), bm = new THREE.MeshLambertMaterial({ color: '#08080b' }), gm = new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.85 });
      for (const s of [-1, 1]) {
        const sh = new THREE.Shape(); sh.moveTo(-0.42, 0.2); sh.lineTo(0.42, 0.2); sh.lineTo(0.34, -0.22); sh.quadraticCurveTo(0, -0.36, -0.34, -0.22); sh.closePath();
        const l = mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.08, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 1 }), bm); l.position.set(s * 0.47, 0.2, 1.0); l.rotation.y = s * 0.3; sg.add(l);
        const gl = this['glint' + (s < 0 ? 'L' : 'R')] = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.42), gm); gl.position.set(0, 0, 0.115); gl.rotation.z = -0.5; l.add(gl);
        const t = mesh(new THREE.BoxGeometry(0.06, 0.09, 1.0), bm); t.position.set(s * 1.02, 0.32, 0.5); t.rotation.y = s * -0.1; sg.add(t);
      }
      const br = mesh(new THREE.BoxGeometry(0.25, 0.08, 0.08), bm); br.position.set(0, 0.33, 1.12); sg.add(br); head.add(sg);
    }
    if (shades) for (const e of this.eyes) e.g.visible = false;
    if (chain) {
      const gm = new THREE.MeshLambertMaterial({ color: '#ffcf3a', emissive: '#7a4d00', flatShading: true });
      const c = new THREE.Group(); for (let i = 0; i <= 18; i++) { const a = lerp(-1.5, 1.5, i / 18), b = ball(0.07, gm, 1, 1, 1, 7, 5); b.position.set(Math.sin(a) * 0.72, 0.84 - Math.cos(a) * 0.42, 0.42 + Math.cos(a) * 0.52); c.add(b); }
      const md = mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.07, 10), gm); md.rotation.x = Math.PI / 2 - 0.2; md.position.set(0, 0.28, 1.02); c.add(md); body.add(c);
    }
    this.face(FACE.neutral, 0, 0); this.walk(0, 0);
  }

  /** f = Mienen-Parameter, open = Mundöffnung 0..1, t = Zeit (Blinzeln) */
  face(f, open, t, blink = true) {
    const bl = blink && !f.happy ? Math.max(...[0, 1.31, 2.05].map(o => { const x = ((t + o * 1.7) % 3.7) - 3.5; return x > 0 && x < 0.16 ? Math.sin(x / 0.16 * Math.PI) : 0; }), 0) : 0;
    for (const e of this.eyes) {
      const lid = Math.max(clamp(f.lid), bl * 2), happy = f.happy > 0.5;
      e.open.visible = !happy; e.arc.visible = e.cover.visible = happy;
      e.lid.visible = !happy && lid > 0.02; e.low.visible = !happy && f.low > 0.02;
      e.lidMesh.rotation.x = -Math.PI / 2 + lid * Math.PI / 2 * 0.98 + 0.0; e.lowMesh.rotation.x = Math.PI / 2 - f.low * Math.PI / 2;
      e.g.scale.set(f.eye, f.eye, 1); e.h1.visible = e.h2.visible = lid < 0.8;
      const gx = f.gx * 0.1, gy = f.gy * 0.12, z = (x, y) => 0.17 * Math.sqrt(Math.max(0, 1 - (x / 0.29) ** 2 - (y / 0.37) ** 2)) + 0.004;
      const a = [-0.1 + gx, 0.17 + gy], b = [0.1 + gx, Math.max(-0.185, -0.17 + gy)]; e.h1.position.set(a[0], a[1], z(...a)); e.h2.position.set(b[0], b[1], z(...b));
      const td = f.tear; e.tear.visible = td > 0.01; e.tear.scale.set(0.12 * td, 0.07 * td, 0.05);
    }
    for (const { b, s } of this.brows) {
      const y = 0.575 + f.browY * 0.6 + (s > 0 ? f.browD : -f.browD * 0.25) - Math.abs(f.browA) * 0.03, p = onHead(s * 0.47, Math.min(y, 0.7), 0.13);
      b.position.copy(p); b.rotation.set(-0.35, s * 0.42, s * f.browA + s * -0.06);
      b.visible = !this.shades;
    }
    // Mundkurven: Mitte cy, halbe Breite w, Krümmung
    const w = f.w * lerp(1, 0.92 + 0.1 * f.teeth, open), cy = -0.44 + 0.02 * f.curve, h = 0.02 + 0.33 * open * lerp(1, 1.16, f.teeth), sag = 0.17 * f.curve;
    const base = x => cy + sag * ((x / f.w) ** 2 - 0.45), th = 0.021, isOpen = open > 0.06;
    this.mLine.m.visible = !isOpen; this.mFill.m.visible = this.mEdge.m.visible = isOpen; this.mTongue.m.visible = open > 0.16; this.mTeeth.m.visible = f.teeth > 0.5 && open > 0.3;
    if (!isOpen) this.mLine.set(-f.w, f.w, x => base(x) + th * (1 - 0.55 * (x / f.w) ** 2), x => base(x) - th * (1 - 0.55 * (x / f.w) ** 2));
    else {
      const el = (x, W) => Math.sqrt(Math.max(0, 1 - (x / W) ** 2)), up = x => base(x) * 0.6 + cy * 0.4 + 0.3 * h * el(x, w), lo = x => base(x) * 0.6 + cy * 0.4 - 0.72 * h * el(x, w);
      this.mFill.set(-w, w, up, lo); const W = w + 0.024;
      this.mEdge.set(-W, W, x => up(clamp(x, -w, w)) + 0.024 * el(x, W), x => lo(clamp(x, -w, w)) - 0.024 * el(x, W));
      const tw = w * 0.7; if (open > 0.16) this.mTongue.set(-tw, tw, x => lerp(lo(x) + 0.012, up(x), 0.42 * el(x, tw)), x => lo(x) + 0.012);
      if (this.mTeeth.m.visible) this.mTeeth.set(-w * 0.52, w * 0.52, x => up(x) - 0.004, x => up(x) - 0.075 * (Math.abs((Math.abs(x) / (w * 0.52)) - 0.5) < 0.42 ? 1 : 0.15));
    }
    for (const { g, s } of this.tache) { g.rotation.z = s * (0.05 * f.curve + open * 0.16 + (f.happy ? 0.06 : 0)); g.position.y = -0.18 + open * 0.035; }
    this.sweat.forEach((d, i) => { const k = (t * 0.55 + i * 0.5) % 1, on = f.sweat > 0.3; d.visible = on; if (on) { const q = onHead(d.userData.x * 0.98, d.userData.y - k * 0.5, 0.03); d.position.copy(q); const s = 0.055 * Math.sin(Math.PI * clamp(k * 1.1)); d.scale.set(s, s * 1.5, s * 0.6); } });
  }
  /** phase in Schritten, amp 0..1 */
  walk(phase, amp, lift = 1) {
    this.legs.forEach((l, i) => { const p = phase * Math.PI * 2 + (i === 0 || i === 3 ? 0 : Math.PI); l.hip.rotation.x = Math.sin(p) * 0.62 * amp; l.hip.position.y = 0.62 + Math.max(0, Math.cos(p)) * 0.2 * amp * lift; l.hip.rotation.z = 0; });
  }
  arm(i, k, side = 0) { const h = this.legs[i].hip; h.rotation.x = -k * 1.25; h.rotation.z = side; h.position.y = 0.62 + k * 0.28; }
  headTo(pitch, yaw, roll) { this.head.rotation.set(pitch, yaw, roll, 'YXZ'); }
}
