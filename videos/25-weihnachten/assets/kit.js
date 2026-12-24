// Baukasten für alle Formate: Figuren, Requisiten, Licht, Untertitel, Seek-Protokoll (HyperFrames).
// Regel: render(t) hängt NUR von t ab. Kein Date.now, kein Math.random, kein requestAnimationFrame.
import * as THREE from './three.module.min.js';
export { THREE };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, u) => a + (b - a) * u;
export const seg = (t, a, b) => clamp((t - a) / (b - a));
export const sm = u => u * u * (3 - 2 * u);
export const ez = (t, a, b) => sm(seg(t, a, b));
export const outBack = u => { const c = 1.9; u = clamp(u) - 1; return 1 + (c + 1) * u * u * u + c * u * u; };
export const pop = (t, a, d = .28) => t < a ? 0 : outBack(seg(t, a, a + d));
export const mix3 = (a, b, u) => a.map((v, i) => lerp(v, b[i], u));
export const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const noise = (t, s = 0) => { const i = Math.floor(t), f = sm(t - i); return lerp(hash(i + s * 57), hash(i + 1 + s * 57), f) * 2 - 1; };
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------- Zeitachse (assets/timeline.js, erzeugt von scripts/schnitt.py) ----------
export const TL = window.TL;
/** Achtung: 'n01.und' trifft auch „Dreiundneunzig“, also eindeutige Wortanfänge wählen.  at('n01') Start, at('n01>') Ende, at('n01.Kaktus') Wortstart */
export function at(ref, off = 0) {
  if (typeof ref === 'number') return ref + off;
  if (TL.m && ref in TL.m) return TL.m[ref] + off;
  if (ref.endsWith('>')) return TL.v[ref.slice(0, -1)].e + off;
  const [id, w] = ref.split('.'); const v = TL.v[id];
  if (!v) throw new Error('Zeile fehlt: ' + ref);
  if (!w) return v.s + off;
  const f = v.w.find(x => x[0].toLowerCase().includes(w.toLowerCase()));
  if (!f) throw new Error('Wort fehlt: ' + ref);
  return v.s + f[1] + off;
}
/** Lautstärke 0..1 der Figur zum Zeitpunkt t (Lippenbewegung) */
export function voice(t, who) {
  for (const k in TL.v) { const v = TL.v[k]; if (v.who === who && t >= v.s && t < v.e) { const p = (t - v.s) * 30, i = Math.floor(p); return lerp(v.env[i] || 0, v.env[i + 1] || 0, p - i); } }
  return 0;
}

// ---------- Look ----------
let LOOK = 'matt', grad;
export function setLook(l) {
  LOOK = l;
  grad = new THREE.DataTexture(new Uint8Array([120, 190, 255]), 3, 1, THREE.RedFormat);
  grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true;
}
export function mat(color, o = {}) {
  const base = { color, map: o.map || null, transparent: !!o.transparent, opacity: o.opacity ?? 1, side: o.side ?? THREE.FrontSide };
  if (o.basic) return new THREE.MeshBasicMaterial(base);
  if (LOOK === 'ink') return new THREE.MeshToonMaterial({ ...base, gradientMap: grad, emissive: o.emissive || 0, emissiveIntensity: o.ei ?? 1 });
  const r = o.rough ?? (LOOK === 'clay' ? .3 : .82);
  return new THREE.MeshStandardMaterial({ ...base, roughness: r, metalness: o.metal || 0, emissive: o.emissive || 0, emissiveIntensity: o.ei ?? 1, envMapIntensity: LOOK === 'clay' ? 1 : .6 });
}
export function mesh(geo, m, p, r, s) {
  const o = new THREE.Mesh(geo, (typeof m === 'number' || typeof m === 'string') ? mat(m) : m);
  if (p) o.position.set(...p); if (r) o.rotation.set(...r); if (s !== undefined) Array.isArray(s) ? o.scale.set(...s) : o.scale.setScalar(s);
  o.castShadow = o.receiveShadow = true; return o;
}
const S1 = new THREE.SphereGeometry(1, 28, 20), S0 = new THREE.SphereGeometry(1, 14, 10), C1 = new THREE.CylinderGeometry(1, 1, 1, 18, 1);
export const ball = (r, m, p, s) => { const o = mesh(r > .05 ? S1 : S0, m, p); s ? o.scale.set(r * s[0], r * s[1], r * s[2]) : o.scale.setScalar(r); return o; };
export const cyl = (r1, r2, h, m, p, r) => mesh(new THREE.CylinderGeometry(r1, r2, h, 32), m, p, r);
export const tor = (R, r, m, p, rot, arc = Math.PI * 2) => mesh(new THREE.TorusGeometry(R, r, 10, 36, arc), m, p, rot);
/** Kasten mit runden Kanten */
export function box(w, h, d, m, p, rot, r = .02) {
  r = Math.min(r, w / 2 - 1e-4, h / 2 - 1e-4, d / 2 - 1e-4);
  const N = 7, g = new THREE.BoxGeometry(w, h, d, N, N, N), P = g.attributes.position, Q = g.attributes.normal, H = [w / 2, h / 2, d / 2], a = V(), b = V();
  const f = (c, H) => { const k = Math.round((c / H + 1) / 2 * N); return k <= 3 ? -H + r * k / 3 : H - r * (N - k) / 3; };
  for (let i = 0; i < P.count; i++) {
    a.set(f(P.getX(i), H[0]), f(P.getY(i), H[1]), f(P.getZ(i), H[2]));
    b.set(clamp(a.x, -H[0] + r, H[0] - r), clamp(a.y, -H[1] + r, H[1] - r), clamp(a.z, -H[2] + r, H[2] - r));
    a.sub(b); if (a.lengthSq() < 1e-12) a.set(Q.getX(i), Q.getY(i), Q.getZ(i)); a.normalize();
    Q.setXYZ(i, a.x, a.y, a.z); P.setXYZ(i, b.x + a.x * r, b.y + a.y * r, b.z + a.z * r);
  }
  return mesh(g, m, p, rot);
}
export const lathe = (pts, m, p, s) => mesh(new THREE.LatheGeometry(new THREE.SplineCurve(pts.map(q => new THREE.Vector2(...q))).getPoints(28), 36), m, p, null, s);
export function tex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
/** Fläche mit gemalter Textur (Schilder, Bilder, Karten) */
export const sign = (w, h, draw, p, rot, res = 512) => { const o = mesh(new THREE.PlaneGeometry(w, h), mat(0xffffff, { map: tex(res, Math.round(res * h / w), draw), rough: .8 }), p, rot); o.castShadow = false; return o; };
export const grp = (...c) => { const g = new THREE.Group(); c.forEach(x => x && g.add(x)); return g; };
export const put = (o, p, r, s) => { if (p) o.position.set(...p); if (r) o.rotation.set(...r); if (s !== undefined) Array.isArray(s) ? o.scale.set(...s) : o.scale.setScalar(s); o.visible = true; return o; };
/** Schlauch entlang Punkten (Kabel, Schlange); mit upd(points, radiusFn) je Bild neu formbar */
export function tube(n, sides, m) {
  const g = new THREE.BufferGeometry(), P = new Float32Array((n + 1) * (sides + 1) * 3), N = new Float32Array(P.length), U = new Float32Array((n + 1) * (sides + 1) * 2), I = [];
  for (let i = 0; i < n; i++) for (let j = 0; j < sides; j++) { const a = i * (sides + 1) + j, b = a + sides + 1; I.push(a, b, a + 1, b, b + 1, a + 1); }
  for (let i = 0; i <= n; i++) for (let j = 0; j <= sides; j++) { U[(i * (sides + 1) + j) * 2] = i / n; U[(i * (sides + 1) + j) * 2 + 1] = j / sides; }
  g.setIndex(I); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
  const o = mesh(g, m); o.frustumCulled = false; o.userData.noInk = true;
  o.upd = (pts, rad) => {
    const c = new THREE.CatmullRomCurve3(pts.map(p => V(...p))), fr = c.computeFrenetFrames(n, false), pt = c.getSpacedPoints(n);
    for (let i = 0; i <= n; i++) { const r = typeof rad === 'function' ? rad(i / n) : rad;
      for (let j = 0; j <= sides; j++) { const a = j / sides * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a), k = (i * (sides + 1) + j) * 3, A = fr.normals[i], B = fr.binormals[i];
        const nx = A.x * ca + B.x * sa, ny = A.y * ca + B.y * sa, nz = A.z * ca + B.z * sa;
        N[k] = nx; N[k + 1] = ny; N[k + 2] = nz; P[k] = pt[i].x + nx * r; P[k + 1] = pt[i].y + ny * r; P[k + 2] = pt[i].z + nz * r; } }
    g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true; return { curve: c, end: pt[n], tan: fr.tangents[n] };
  };
  return o;
}

// ---------- Tuschelinie (Look 'ink') ----------
const inkMat = new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { th: { value: .0042 } },
  vertexShader: 'attribute vec3 sn; uniform float th; void main(){ vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.); vec3 n=normalize(normalMatrix*sn); vec2 d=normalize(n.xy+1e-5); p.xy+=d*vec2(th*1.7778,th)*p.w*clamp(1.6/p.w+.45,.5,1.5); gl_Position=p; }',
  fragmentShader: 'void main(){ gl_FragColor=vec4(.07,.05,.06,1.); }' });
export function ink(root) {
  const list = []; root.traverse(o => { if (o.isMesh && !o.userData.noInk && !o.userData.ink && o.geometry.type !== 'PlaneGeometry') list.push(o); });
  for (const o of list) {
    const g = o.geometry;
    if (!g.attributes.sn) { const P = g.attributes.position, N = g.attributes.normal, m = new Map(), key = i => `${P.getX(i).toFixed(4)},${P.getY(i).toFixed(4)},${P.getZ(i).toFixed(4)}`;
      for (let i = 0; i < P.count; i++) { const k = key(i), v = m.get(k) || V(); v.add(V(N.getX(i), N.getY(i), N.getZ(i))); m.set(k, v); }
      const a = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { const v = m.get(key(i)).clone().normalize(); a.set([v.x, v.y, v.z], i * 3); } g.setAttribute('sn', new THREE.BufferAttribute(a, 3)); }
    const h = new THREE.Mesh(g, inkMat); h.userData.ink = true; h.raycast = () => {}; o.add(h);
  }
}

// ---------- Figuren ----------
const Y = V(0, 1, 0), q0 = new THREE.Quaternion();
function limb(m, a, b, r) { const d = b.clone().sub(a), l = d.length() || 1e-4; m.position.copy(a).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(Y, d.divideScalar(l)); m.scale.set(r, l, r); }
function knee(a, b, l1, l2, pole) { const d = b.clone().sub(a); let L = d.length(); const mx = (l1 + l2) * .999; if (L > mx) { b = a.clone().addScaledVector(d, mx / L); d.copy(b).sub(a); L = mx; }
  const n = d.clone().normalize(), x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), p = pole.clone().addScaledVector(n, -pole.dot(n)).normalize(); return [a.clone().addScaledVector(n, x).addScaledVector(p, h), b]; }
const BASE = {
  // Körperbau je Format
  lang: { head: [.125, .175, .14], eye: .026, ex: .05, ey: .03, leg: .92, torso: .62, tr: [.2, .17], tz: .68, arm: .29, ar: .042, hand: .05, lr: .062, neck: .09, nose: [.02, .05, .035], foot: [.05, .035, .12] },
  spiel: { head: [.31, .29, .28], eye: .062, ex: .115, ey: .0, leg: .17, torso: .4, tr: [.2, .15], tz: .85, arm: .15, ar: .052, hand: .068, lr: .075, neck: -.02, nose: [.04, .034, .036], foot: [.085, .055, .12] },
  knet: { head: [.3, .33, .29], eye: .098, ex: .112, ey: .05, leg: .36, torso: .56, tr: [.27, .2], tz: .82, arm: .235, ar: .068, hand: .085, lr: .09, neck: .0, nose: [.066, .06, .065], foot: [.1, .06, .15] },
};
export function person(o) {
  const b = { ...BASE[o.bau], ...o }, M = c => mat(c), skin = mat(b.skin ?? 0xf0c3a0), g = new THREE.Group(), up = new THREE.Group(), hd = new THREE.Group(), [hx, hy, hz] = b.head;
  g.add(up); up.position.y = b.leg; up.add(hd); hd.position.y = b.torso + b.neck;
  const top = M(b.top ?? 0x4466aa), pant = M(b.pants ?? 0x333344), shoe = M(b.shoe ?? 0x222222), H = b.torso;
  // Rumpf
  const [rb, rt] = b.tr, W = b.kleid ? rb * 1.35 : rb;
  up.add(lathe(b.kleid ? [[.001, -b.leg * .55], [W, -b.leg * .55], [W * .97, -b.leg * .4], [rb, H * .35], [rt, H * .8], [rt * .55, H], [.001, H * 1.01]] : [[.001, -.03], [rb * .8, -.03], [rb, H * .16], [rb * .98, H * .4], [rt, H * .8], [rt * .5, H], [.001, H * 1.01]], top, null, [1, 1, b.tz]));
  if (b.neck > .03) up.add(cyl(b.head[0] * .42, b.head[0] * .5, b.neck + .12, skin, [0, H + b.neck / 2, 0]));
  if (b.kragen) for (const s of [-1, 1]) up.add(box(rt * .62, .045, .03, M(b.kragen), [s * rt * .3, H * .95, rt * b.tz * .72], [-.3, s * .35, s * -.5], .012));
  if (b.knopf) for (let i = 0; i < 3; i++) up.add(ball(rb * .075, M(b.knopf), [0, H * (.22 + i * .24), (i == 2 ? rt * 1.03 : rb * 1.0) * b.tz]));
  if (b.schurze) { const a = lathe([[rb * 1.05, -b.leg * .35], [rb * 1.06, H * .2], [rt * 1.12, H * .62]], mat(0xffffff, { map: tex(256, 256, (x, w, h) => { x.fillStyle = b.schurze[0]; x.fillRect(0, 0, w, h); x.fillStyle = b.schurze[1]; for (let i = 0; i < 16; i += 2) x.fillRect(i * w / 16, 0, w / 16, h); }), side: THREE.DoubleSide }), null, [1, 1, b.tz]); up.add(a); }
  if (b.guertel) up.add(mesh(new THREE.TorusGeometry(rb * .99, .02, 8, 36), M(b.guertel), [0, H * .18, 0], [Math.PI / 2, 0, 0], [1, b.tz, 1]));
  // Kopf
  const kopf = ball(1, skin, [0, hy, 0], b.head); hd.add(kopf);
  const surf = (x, y) => hz * Math.sqrt(Math.max(.02, 1 - (x / hx) ** 2 - (y / hy) ** 2));
  for (const s of [-1, 1]) hd.add(ball(hy * .16, skin, [s * hx * .98, hy * .98, 0], [.6, 1, .8]));
  const eyes = [-1, 1].map(s => { const e = new THREE.Group(), r = b.eye, x = s * b.ex, y = b.ey; e.position.set(x, hy + y, surf(x, y) - r * .42); const w = ball(r, mat(b.weiss ?? 0xffffff, { rough: .15 }), [0, 0, 0], b.oval || [1, 1.08, .9]); w.castShadow = false;
    const pu = new THREE.Group(), ir = ball(r * (b.pupille ?? .5), mat(b.iris ?? 0x1c1410, { rough: .1 }), [0, 0, r * .78], [1, 1.08, .34]); pu.add(ir); const gl = ball(r * .15, mat(0xffffff, { basic: true }), [r * .16, r * .2, r * .99]); gl.userData.noInk = true; ir.userData.noInk = true; pu.add(gl);
    const lid = mesh(new THREE.SphereGeometry(r * 1.15, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), b.lidfarbe ? M(b.lidfarbe) : skin); lid.castShadow = false; e.add(w, pu, lid); hd.add(e); return { e, pu, lid, ir, gl, r, is: ir.scale.clone() }; });
  const brow = [-1, 1].map(s => { const m = mesh(new THREE.CapsuleGeometry(b.eye * (b.braue ?? .22), b.eye * 1.35, 4, 10), M(b.haarfarbe ?? 0x553322)); m.userData.s = s; hd.add(m); return m; });
  const [nx, ny, nz] = b.nose, ny0 = b.nasey ?? -hy * .16; hd.add(ball(1, b.nasenfarbe ? M(b.nasenfarbe) : skin, [0, hy + ny0, surf(0, ny0) + nz * .3], [nx, ny, nz]));
  if (b.wangen) for (const s of [-1, 1]) { const c = ball(hx * .17, mat(b.wangen, { transparent: true, opacity: .5 }), [s * hx * .6, hy - hy * .28, surf(hx * .6, -hy * .28) - .012], [1, .75, .25]); c.userData.noInk = true; c.castShadow = false; hd.add(c); }
  if (b.sommer) for (let i = 0; i < 8; i++) { const s = i % 2 ? 1 : -1, x = s * hx * (.3 + .09 * (i % 4)), y = -hy * (.1 + .08 * hash(i)); const f = ball(hx * .022, M(0xb5652f), [x, hy + y, surf(x, y)]); f.userData.noInk = true; hd.add(f); }
  // Mund: wölbt sich mit dem Kopf
  const MN = 18, MR = 6, mi = []; for (let i = 0; i < MN; i++) for (let j = 0; j < MR; j++) { const q = i * (MR + 1) + j, r = q + MR + 1; mi.push(q, q + 1, r, q + 1, r + 1, r); }
  const mk = c => { const q = new THREE.BufferGeometry(); q.setIndex(mi); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array((MN + 1) * (MR + 1) * 3), 3)); const o = new THREE.Mesh(q, new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })); o.userData.noInk = true; o.frustumCulled = false; hd.add(o); return o; };
  const lippe = b.lippe ? mk(b.lippe) : null, mM = mk(0x3a0f14), tM = mk(0xd9606a), zM = mk(0xfffaf0), my = b.mundy ?? -hy * .48, mw = hx * (b.mundw ?? .42);
  function mouth(open, smile, wide) {
    open = clamp(open); const w = mw * lerp(1, .8, open) * (wide ?? 1), oh = hy * .34 * open, e = hy * .06;
    // Spalte i von yT bis yB auf die Kopfwölbung legen, d = Abstand zur Haut
    const P = (m, i, x, yT, yB, d) => { const a = m.geometry.attributes.position.array; for (let j = 0; j <= MR; j++) { const y = lerp(yT, yB, j / MR), k = (i * (MR + 1) + j) * 3; a[k] = x; a[k + 1] = hy + y; a[k + 2] = surf(x, y) + d * e; } };
    for (let i = 0; i <= MN; i++) { const u = i / MN * 2 - 1, x = u * w, k = Math.sqrt(Math.max(0, 1 - u * u)), c = my + smile * hy * .14 * (u * u - .35), T = c + oh * .3 * k + hy * .014 * (k + .25), B = c - oh * k - hy * .014 * (k + .25);
      P(mM, i, x, T, B, .5); P(tM, i, x, open > .22 ? lerp(B, T, .42 * k) : B, B + hy * .01, .75); P(zM, i, x, T - hy * .008, open > .18 && !b.zahnlos ? lerp(T, B, .24 * k) : T - hy * .008, .9);
      if (lippe) { const l = hy * .03 * (k + .2); P(lippe, i, x, T + l, B - l, .3); } }
    [mM, tM, zM, lippe].forEach(q => q && (q.geometry.attributes.position.needsUpdate = true));
  }
  // Bart, Brille, Haare
  const hair = M(b.haarfarbe ?? 0x553322), add = (...a) => a.forEach(x => hd.add(x));
  if (b.bart) for (const s of [-1, 1]) add(mesh(new THREE.CapsuleGeometry(hy * .085 * b.bart, hx * .38 * b.bart, 6, 12), M(b.bartfarbe ?? b.haarfarbe ?? 0x553322), [s * hx * .24 * b.bart, my + hy + hy * .16, surf(hx * .24, my + hy * .16) + .015], [0, s * .35, Math.PI / 2 - s * .35]));
  if (b.brille) { const R = b.eye * (b.brilleR ?? 1.45), z = surf(b.ex, b.ey) + b.eye * .72, m = M(b.brille); for (const s of [-1, 1]) { const t = tor(R, R * .11, m, [s * Math.max(b.ex, R * 1.06), hy + b.ey, z]); if (b.katze) { t.scale.set(1.12, .8, 1); t.rotation.z = s * .28; } add(t); add(mesh(new THREE.CapsuleGeometry(R * .07, hz * .9, 3, 8), m, [s * (Math.max(b.ex, R) + R * .98), hy + b.ey + R * .2, z - hz * .5], [Math.PI / 2, 0, 0])); } add(mesh(new THREE.CapsuleGeometry(R * .09, R * .22, 3, 8), m, [0, hy + b.ey + R * .15, z + .004], [0, 0, Math.PI / 2])); }
  const cap = (k, th, y = 0, z = 0, m = hair) => mesh(new THREE.SphereGeometry(1, 32, 18, 0, Math.PI * 2, 0, th), m, [0, hy + y, z], [-.32, 0, 0], [hx * k, hy * k, hz * k]);
  const F = b.frisur;
  if (F === 'dutt') { add(cap(1.06, 1.35), ball(hx * .42, hair, [0, hy * 2.05, -hz * .25])); for (const s of [-1, 1]) add(ball(hx * .3, hair, [s * hx * .86, hy * 1.2, -hz * .1], [.6, 1, 1])); }
  if (F === 'turm') { add(cap(1.09, 1.42)); add(lathe([[.001, 0], [hx * 1.02, .01], [hx * 1.12, hy * .55], [hx * .92, hy * 1.15], [hx * .45, hy * 1.5], [.001, hy * 1.56]], hair, [0, hy * 1.38, -hz * .16])); for (let i = 0; i < 3; i++) add(mesh(new THREE.TorusGeometry(hx * (1.06 - i * .1), hx * .07, 8, 30), hair, [0, hy * (1.72 + i * .32), -hz * .16], [Math.PI / 2 + .12, 0, 0])); }
  if (F === 'locken') for (let i = 0; i < 26; i++) { const a = i * 2.39996, y = 1 - i / 26 * .95, r = Math.sqrt(1 - y * y); if (Math.sin(a) * r > .55 && y < .62) continue; add(ball(hx * (.26 + .09 * hash(i)), hair, [Math.cos(a) * r * hx * .98, hy + y * hy * .98, Math.sin(a) * r * hz * .98 - .02])); }
  if (F === 'kranz') for (const s of [-1, 1]) for (let i = 0; i < 4; i++) add(ball(hx * .22, hair, [s * hx * (1.0 - i * .13), hy * (1.12 - i * .05), -hz * (.02 + i * .3)]));
  if (F === 'kurz') { add(cap(1.07, 1.5)); for (let i = 0; i < 6; i++) add(ball(hx * .28, hair, [hx * (-.62 + i * .25), hy * 1.78 - Math.abs(i - 2.5) * hy * .07, hz * .5], [1, .7, .8])); }
  if (F === 'bob') { add(cap(1.1, 1.45)); for (const s of [-1, 1]) add(ball(hx * .42, hair, [s * hx * .9, hy * .85, -hz * .12], [.55, 1.5, 1.1])); }
  if (F === 'wirr') { add(cap(1.06, 1.35)); for (let i = 0; i < 14; i++) { const a = -1.4 + i * .215, c = mesh(new THREE.ConeGeometry(hx * .2, hy * (.62 + .3 * hash(i + 3)), 10), hair, [Math.sin(a) * hx * .85, hy + Math.cos(a) * hy * 1.03, hz * (.35 - .6 * (i % 3) / 2)], [(.5 - (i % 3) / 2) * .9, 0, -a + (hash(i) - .5) * .5]); add(c); } }
  if (b.muetze) { add(cap(1.12, 1.3, .01, 0, M(b.muetze)), mesh(new THREE.TorusGeometry(hx * 1.06, hy * .1, 10, 36), M(b.muetze2 ?? b.muetze), [0, hy * 1.34, hz * .05], [Math.PI / 2 - .3, 0, 0], [1, hz / hx, 1])); }
  if (b.schieber) { add(ball(1, M(b.schieber), [0, hy * 1.62, hz * .04], [hx * 1.16, hy * .46, hz * 1.22]), ball(1, M(b.schieber), [0, hy * 1.5, hz * .95], [hx * .72, hy * .1, hz * .5])); }
  if (b.papierhut) { add(box(hx * 1.5, hy * .42, hz * .9, M(b.papierhut), [0, hy * 2.02, 0], null, .02), box(hx * 1.52, hy * .1, hz * .92, M(b.papierstreif ?? 0xd8322a), [0, hy * 1.9, 0], null, .01)); }
  if (b.ohrring) for (const s of [-1, 1]) add(ball(hy * .07, M(b.ohrring), [s * hx * 1.04, hy * .76, .01]));
  // Arme & Beine
  const J = {}; for (const s of ['L', 'R']) { J['a' + s] = [mesh(C1, top), mesh(C1, b.kurzarm ? skin : top), ball(b.ar * 1.02, top), ball(b.ar * 1.0, b.kurzarm ? skin : top), new THREE.Group()]; const h = J['a' + s][4]; h.add(ball(b.hand, b.handschuh ? M(b.handschuh) : skin, null, [.85, 1, .72]), ball(b.hand * .42, b.handschuh ? M(b.handschuh) : skin, [(s === 'L' ? -1 : 1) * b.hand * .75, b.hand * .25, b.hand * .25], [.8, 1.25, .8])); if (b.bau === 'lang') for (let i = 0; i < 3; i++) h.add(ball(b.hand * .33, skin, [(i - 1) * b.hand * .5, -b.hand * .95, 0], [.8, 1.7, .8])); up.add(...J['a' + s]);
    J['l' + s] = [mesh(C1, b.kleid ? skin : pant), mesh(C1, b.kleid ? skin : pant), ball(b.lr, b.kleid ? skin : pant), ball(1, shoe, null, b.foot)]; g.add(...J['l' + s]); }
  const hw = b.kleid ? rb * .45 : rb * .5, armPole = { L: V(.7, -.5, -.6), R: V(-.7, -.5, -.6) }, sh = { L: V(rt * .92, H * .82, 0), R: V(-rt * .92, H * .82, 0) };
  const seed = o.seed ?? 1;
  const api = { g, up, hd, J, b, H, surf, hy,
    hand: s => J['a' + s][4],
    /** Alle Werte je Bild setzen. Weggelassenes = ruhige Grundhaltung mit Atmen und Blinzeln. */
    set(t, s = {}) {
      g.visible = true; g.position.set(...(s.pos || [0, 0, 0])); g.rotation.set(s.rx || 0, s.ry || 0, s.rz || 0); g.scale.setScalar(b.gr ?? 1); if (s.squash) { g.scale.y *= s.squash; g.scale.x /= Math.sqrt(s.squash); g.scale.z /= Math.sqrt(s.squash); }
      const br = Math.sin(t * 2.1 + seed) * .006, tk = s.talk ?? voice(t, o.name), w = s.walk;
      up.rotation.set(s.lean || 0, s.twist || 0, (s.sway || 0) + (tk ? noise(t * 3, seed) * .025 : 0)); up.position.y = b.leg + (s.sit ? -s.sit : 0) + br * .3 + (w !== undefined ? Math.abs(Math.sin(w)) * b.leg * .06 : 0);
      const L = s.look || [0, 0, 0]; hd.rotation.set((L[1] || 0) + (tk ? tk * -.05 + noise(t * 4, seed + 1) * .04 : br * 2), L[0] + (tk ? noise(t * 2.6, seed + 2) * .06 : noise(t * .5, seed) * .03), (L[2] || 0) + (tk ? noise(t * 2.2, seed + 3) * .05 : 0)); hd.scale.set(1, 1 + br * .6 + tk * .025, 1);
      // Blinzeln
      const per = 2.7 + hash(seed) * 1.6, bp = ((t + hash(seed + 9) * per) % per) / .16, bl = bp < 1 ? Math.sin(bp * Math.PI) : 0, lid = Math.max(s.lid ?? b.lid ?? .12, s.noblink ? 0 : bl);
      const E = s.eyes || [noise(t * .7, seed + 5) * .12, noise(t * .6, seed + 6) * .06];
      eyes.forEach((e, i) => { e.pu.rotation.set(-E[1] * .9, E[0] * .9, 0); const pq = s.pupil ?? 1; e.ir.scale.set(e.is.x * pq, e.is.y * pq, e.is.z); e.gl.position.set(e.r * .16 * pq, e.r * .2 * pq, e.r * .99); e.gl.scale.setScalar(e.r * .15 * (.4 + .6 * pq)); e.lid.rotation.x = lerp(-1.12, 1.12, lid); e.e.scale.setScalar(s.auge ?? 1); });
      const B = s.brow || b.brow || [0, 0]; brow.forEach(m => { const q = m.userData.s, x = q * b.ex, y = b.ey + b.eye * (1.42 + B[0] * .8); m.position.set(x, hy + y, surf(x, Math.min(y, hy * .8)) + b.eye * .12); m.rotation.set(0, 0, Math.PI / 2 + q * -(B[1] || 0)); });
      const m = s.mouth || [0, b.smile ?? 0]; mouth(Math.max(m[0], tk * 1.05), m[1] ?? 0, m[2]);
      for (const k of ['L', 'R']) { const sg = k === 'L' ? 1 : -1, a = J['a' + k], tg = s[k] ? V(...s[k]) : V(sg * (rt + b.ar * 1.2), H * .82 - b.arm * 1.86, .05 + (w !== undefined ? Math.sin(w) * sg * b.arm * .6 : 0));
        const [e, h] = knee(sh[k], tg, b.arm, b.arm, s['pole' + k] ? V(...s['pole' + k]) : armPole[k]); limb(a[0], sh[k], e, b.ar); limb(a[1], e, h, b.ar * .88); a[2].position.copy(sh[k]); a[3].position.copy(e); a[4].position.copy(h).addScaledVector(h.clone().sub(e).normalize(), b.hand * .55); a[4].quaternion.setFromUnitVectors(V(0, -1, 0), h.clone().sub(e).normalize()); if (s['rot' + k]) a[4].rotation.set(...s['rot' + k]);
        const l = J['l' + k], ph = w !== undefined ? w + (sg > 0 ? 0 : Math.PI) : 0, hip = V(sg * hw, up.position.y, 0), f = s['f' + k] ? V(...s['f' + k]) : V(sg * hw * 1.1, b.foot[1] * 1.3 + (w !== undefined ? Math.max(0, Math.cos(ph)) * b.leg * .22 : 0), w !== undefined ? Math.sin(ph) * b.leg * .42 : 0);
        const [kn, fo] = knee(hip, f, b.leg * (b.kleid && !s.sit ? .478 : .52), b.leg * (b.kleid && !s.sit ? .478 : .52), V(0, .1, 1)); limb(l[0], hip, kn, b.lr); limb(l[1], kn, fo, b.lr * .9); l[2].position.copy(kn); l[3].position.copy(fo).add(V(0, -b.foot[1] * .3, b.foot[2] * .45)); }
      return api;
    } };
  api.set(0); g.visible = false; return api;
}

// ---------- Bühne ----------
export function stage(o) {
  const cv = document.getElementById('c'), R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true }); R.setPixelRatio(1); R.setSize(1080, 1920, false);
  R.outputColorSpace = THREE.SRGBColorSpace; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = LOOK === 'ink' ? THREE.NoToneMapping : THREE.ACESFilmicToneMapping; R.toneMappingExposure = o.exp ?? 1.05;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, 9 / 16, .05, 80); scene.background = new THREE.Color(o.bg ?? 0x88bbdd);
  const hemi = new THREE.HemisphereLight(o.sky ?? 0xffffff, o.ground ?? 0xc9a98a, o.hemi ?? 1.2), sun = new THREE.DirectionalLight(o.sun ?? 0xfff1dc, o.sunI ?? 2.4); sun.position.set(...(o.sunPos || [2.5, 5, 4])); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .02; sun.shadow.radius = LOOK === 'ink' ? 1 : 5; const q = o.shadow ?? 4; Object.assign(sun.shadow.camera, { left: -q, right: q, top: q, bottom: -q, near: .5, far: 20 }); scene.add(hemi, sun, sun.target);
  if (LOOK !== 'ink') { const e = new THREE.Scene(); e.background = new THREE.Color(o.env ?? 0x8f8a86); const L = (w, h, p, c, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(...p); m.lookAt(0, 0, 0); e.add(m); }; L(5, 3, [2, 6, 4], 0xfff4e4, 5); L(2, 5, [-6, 2, 3], 0xdfeaff, 2.4); L(12, 12, [0, -6, 0], o.ground ?? 0xc9a98a, .5); scene.environment = new THREE.PMREMGenerator(R).fromScene(e, .03).texture; }
  return { R, scene, cam, sun, hemi, cv };
}

// ---------- Overlays (Text im Bild) ----------
const ov = () => document.getElementById('ov'), els = {};
export function el(id, cls, html) { let e = els[id]; if (!e) { e = document.createElement('div'); e.className = cls || ''; ov().appendChild(e); els[id] = e; } if (html !== undefined && e._h !== html) { e.innerHTML = html; e._h = html; } return e; }
export function show(e, on, css) { e.style.display = on ? 'block' : 'none'; if (on && css) Object.assign(e.style, css); }
/** Comic-Aufkleber: DING DONG!, KNACKS! usw. x,y = Mittelpunkt in Bildpunkten */
export function sticker(t, id, text, a, b, x, y, o = {}) { const on = t >= a && t < b, e = el('s_' + id, 'sticker ' + (o.cls || ''), text); show(e, on, on && { left: x + 'px', top: y + 'px', fontSize: (o.size || 110) + 'px', transform: `translate(-50%,-50%) rotate(${(o.rot || 0) + Math.sin(t * 30) * (o.wackel || 0)}deg) scale(${pop(t, a, .2) * (1 - seg(t, b - .1, b) * .9)})` }); }
export function captions(t) {
  let c = null; for (const g of TL.cap) if (t >= g.s && t < g.e) c = g;
  const e = el('cap', 'cap'); if (!c) return show(e, false);
  el('cap', 'cap', c.w.map(w => `<span class="${w[1] ? 'k' : ''}">${w[0]}</span>`).join(' ')); show(e, true, { transform: `scale(${lerp(.86, 1, outBack(seg(t, c.s, c.s + .13)))})` }); e.dataset.who = c.who;
}
export function shotAt(shots, t) { let i = 0; while (i < shots.length - 1 && shots[i + 1].t <= t + 1e-6) i++; const s = shots[i], e = shots[i + 1]?.t ?? TL.dur; return { s, i, u: seg(t, s.t, e), a: s.t, b: e }; }
/** Kamera: a=[px,py,pz, tx,ty,tz, fov], optional Zielwert b; Handwackeln hw */
export function camera(cam, t, a, b, u = 0, o = {}) { const c = b ? mix3(a, b, o.lin ? u : sm(u)) : a, k = o.hw ?? .006, sh = o.shake || 0; cam.fov = c[6]; cam.position.set(c[0] + noise(t * .8, 1) * k + noise(t * 28, 4) * sh, c[1] + noise(t * .7, 2) * k + noise(t * 31, 5) * sh, c[2]); cam.up.set(Math.sin(o.roll || 0), Math.cos(o.roll || 0), 0); cam.lookAt(c[3] + noise(t * .6, 3) * k * 1.5, c[4] + noise(t * 26, 6) * sh * .6, c[5]); cam.updateProjectionMatrix(); }
export const hit = (t, a, d = .35, amp = .05) => t < a || t > a + d ? 0 : amp * (1 - (t - a) / d) ** 2;

/** Einstieg: init() baut auf, gibt render(t) zurück */
export function start(init, fonts) {
  let draw = null, last = 0; const p = (async () => { await Promise.all(fonts.map(f => document.fonts.load(f, 'ÄÖÜabc'))); draw = await init(); draw(last); window.__bereit = true; })();
  window.__fehler = null; p.catch(e => { window.__fehler = String(e.stack || e); console.error(e); });
  window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {}; window.__hf.buildReady.szene = p;
  let zul = -1; const go = t => { last = Math.min(t, TL.dur - 1e-3); if (draw && last !== zul) { draw(last); zul = last; } }; window.zeige = go;
  window.addEventListener('hf-seek', e => { if (!draw) e.detail.waitUntil?.(p.then(() => go(e.detail.time))); else go(e.detail.time); });
}
