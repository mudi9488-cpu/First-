"""facekit - Gesicht, Haende, Arme und Beine der Zeichentrick-Figuren (gemeinsam fuer alle)."""
import bpy, math, json
import numpy as np
from toonlib import *

RAD = math.radians
SIDES = (("L", -1), ("R", 1))


class Char:
    """Sammelt Objekte und Masse einer Figur."""
    def __init__(self, name, hip=0.0):
        self.n = name; self.coll = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(self.coll)
        self.root = empty(f"{name}_root", None, coll=self.coll, size=.12)
        self.hips = empty(f"{name}_hips", self.root, (0, 0, hip), self.coll, .08)
        self.spec = {"hip": hip}; self.ink = 0.0032

    def ob(self, part, m, mats, parent, loc=(0, 0, 0), ink=None, **kw):
        return build(f"{self.n}_{part}", m, mats, parent, loc, self.coll, self.ink if ink is None else ink, **kw)

    def em(self, part, parent, loc=(0, 0, 0)):
        return empty(f"{self.n}_{part}", parent, loc, self.coll)

    def done(self):
        self.root["spec"] = json.dumps(self.spec)


# ------------------------------------------------------------------ Kopf
def head_mesh(ch, H, mat, loc, parent, tint=(), stub=None, base="#e8b48c", res=(56, 38), jaw=True):
    G = H.mesh(*res); m = M().loft(G); ob = None
    V = m.verts(); c0 = lin(base); C = np.repeat(c0[None], len(V), 0)
    for (x, z, rad, col, k) in tint:                    # weiche Farbtupfer (Wangen, Nase, Augenraender)
        for sx in ((1, -1) if x else (1,)):
            q = H.front(x * sx, z)
            w = k * np.exp(-((V - q) ** 2).sum(1) / (2 * rad * rad)); C = C * (1 - w[:, None]) + lin(col) * w[:, None]
    at = {"Col": C}
    if stub is not None:
        th = np.degrees(np.abs(np.arctan2(V[:, 0], V[:, 1] - H.yc))); at["stub"] = np.interp(th, *stub) + H.zc - V[:, 2]
        at["stub"] = np.where(th > stub[0][-1], -.05, at["stub"])
    ob = ch.ob("head", m, [mat], parent, loc, attrs=at)
    if jaw: add_key(ob, "jaw", M().loft(H.mesh(*res, jaw=1.0)).verts())
    return ob


def cap_grid(r, a0, n=20, rings=5, cx=0.0, cz=0.0):
    """Kugelkappe um +Y, Oeffnungswinkel a0, verschoben um (cx, cz) im Winkelmass."""
    t = np.linspace(-PI, PI, n, endpoint=False); a = np.linspace(0.02, 1, rings) * a0
    A, T = np.meshgrid(a, t, indexing="ij")
    ux = cx + A * np.sin(T); uz = cz + A * np.cos(T)
    q = np.sqrt(ux**2 + uz**2) + 1e-9
    return np.stack([r * np.sin(q) * ux / q, r * np.cos(q), r * np.sin(q) * uz / q], -1)


def pupil(r, iris, pup, gl=0.10, scale=1.0):
    m = M(); s = scale
    for k, (rr, a, cx, cz) in enumerate(((1.010, iris, 0, 0), (1.020, pup, 0, 0), (1.030, gl, .36, .40))):
        G = cap_grid(r * rr, a * s, cx=cx * iris * s, cz=cz * iris * s)
        back = G[-1:] * 0.93
        m.loft(np.concatenate([G, back]), k)
    return m


def eyes(ch, H, head, ex, ez, r, mats, scale=(1, .8, 1.08), depth=.45, iris=.50, pup=.30, lash=.0014, flick=0.0, lid_r=1.09):
    """mats = (weiss, iris, pupille, glanz, lid, wimper)"""
    ch.spec["eye"] = dict(x=ex, z=H.zc + ez, r=r)
    for s, sg in SIDES:
        p = H.front(ex * sg, H.zc + ez)
        e = ch.em(f"eye_{s}", head, (p[0], p[1] - r * depth, p[2])); e.scale = scale
        ball = ch.ob(f"eyeball_{s}", M().ball((0, 0, 0), r, 22, 14), [mats[0]], e, ink=ch.ink * .8)
        pu = ch.ob(f"pupil_{s}", pupil(r, iris, pup), list(mats[1:4]), ball, ink=0)
        add_key(pu, "small", pupil(r, iris, pup, scale=.52).verts()); add_key(pu, "big", pupil(r, iris, pup, scale=1.25).verts())
        for nm, up, ro in (("lidtop", 1, lid_r), ("lidbot", -1, lid_r - .015)):
            al = np.concatenate([[0, .03], np.linspace(.14, RAD(165), 7)]); be = np.linspace(RAD(-87), RAD(87), 14)
            A, B = np.meshgrid(al, be, indexing="ij")
            f = lambda R: np.stack([R * np.sin(B), R * np.cos(B) * np.cos(A), up * R * np.cos(B) * np.sin(A)], -1)
            taper = np.where(A == 0, .6, 1.0)
            m = M().slab(f(r * (1.025 + (ro - 1.025) * taper)), f(r * np.full_like(A, 1.02)))
            if lash:
                bb = np.linspace(RAD(-74), RAD(74), 11); R = r * (ro - .01)
                L = np.stack([R * np.sin(bb), R * np.cos(bb), 0 * bb], 1); wl = lash * (1 if up > 0 else .55)
                m.tube(L, wl * (1 - .55 * (np.abs(bb) / RAD(80)) ** 3), 6, 1)
                if flick and up > 0:                    # Wimpern aussen
                    for q, ln in ((60, .8), (46, 1.0), (32, .8)):
                        b = RAD(q) * sg; a0 = np.array([R * math.sin(b), R * math.cos(b), 0])
                        d = np.array([math.sin(b) * .8 + .25 * sg, .55, .45]); d /= np.linalg.norm(d)
                        m.tube(curve([a0, a0 + d * flick * ln * .6, a0 + d * flick * ln + np.array([0, 0, flick * .25])], 6), np.linspace(lash * .9, lash * .25, 6), 6, 1)
            lo = ch.ob(f"{nm}_{s}", m, [mats[4], mats[5]], e, ink=ch.ink * (.55 if up > 0 else .30))
            lo.rotation_euler.x = RAD(35) * up


def brow(ch, H, head, pts, rad, mat, tufts=0, flat=.7, off=.002, seed=1, amp=1.0):
    """pts: (x, z rel. Kopfmitte) innen -> aussen (rechte Seite)."""
    rng = np.random.default_rng(seed); pts = np.array(pts, float)
    for s, sg in SIDES:
        n = 12; c = curve(np.c_[pts[:, 0], np.full(len(pts), off), pts[:, 1]], n)
        q = np.linspace(0, 1, n); pr = np.interp(q, np.linspace(0, 1, len(rad)), rad)
        m = M().tube(c, pr, 10, 0, flat=1.0, up=(0, 0, 1))
        for i in range(tufts):
            k = (i + .5) / tufts; b = np.array([np.interp(k, q, c[:, j]) for j in range(3)]); w = np.interp(k, q, pr)
            ln = w * rng.uniform(1.0, 1.7); dx = rng.uniform(.4, 1.0) * ln
            d1 = np.array([dx, .003, ln * (1.0 if i % 3 else -.75)])
            m.tube(curve([b + [-dx * .3, .001, 0], b + d1 * .55 + [0, .003, 0], b + d1], 3), [w * .72, w * .45, w * .08], 6, round_ends=False)
        V = m.verts(); x0, x1 = pts[0, 0], pts[-1, 0]
        def proj(dx, dz):
            x = (V[:, 0] + dx) * sg; z = V[:, 2] + dz
            return H.front(x, H.zc + z, np.maximum(V[:, 1] * flat / .7 + .0015, -.004))
        t = np.clip((V[:, 0] - x0) / (x1 - x0), -.1, 1.1)
        m2 = M(); m2.v = [proj(0, 0)]; m2.n = m.n; m2.f = m.f if sg > 0 else [tuple(reversed(f)) for f in m.f]; m2.uv = m.uv; m2.m = m.m
        ob = ch.ob(f"brow_{s}", m2, [mat], head, ink=ch.ink * .8)
        add_key(ob, "up", proj(0, amp * (.013 + .004 * np.sin(PI * t))), -1, 1.5)
        add_key(ob, "angry", proj(-amp * .006 * (1 - t), amp * (-.016 * (1 - t) + .007 * t)), -1, 1.5)
        add_key(ob, "worried", proj(0, amp * (.014 * (1 - t) - .009 * t)), -1, 1.5)
        add_key(ob, "arch", proj(0, amp * (.012 * np.sin(PI * np.clip(t * .9, 0, 1)) - .003)), -1, 1.5)


# ------------------------------------------------------------------ Mund
MDEF = dict(w=.036, z=0, dx=0, c=0, skew=0, wave=0, ou=0, od=0, pu=2.4, eu=.6, mn=.0018, ut=0, lt=0, tg=0, lu=.0014, ld=.0014, bow=0, jaw=0)
NU = 28


def mouth_verts(H, zm, p, trees):
    p = {**MDEF, **p}; u = np.linspace(-1, 1, NU + 1); uu = np.sin(u * PI / 2)
    x = p["w"] * uu + p["dx"]; z0 = H.zc + zm + p["z"]
    mid = z0 + p["c"] * np.abs(uu) ** 2 + p["skew"] * uu + p["wave"] * np.sin(uu * PI * 2.5) * (1 - np.abs(uu) ** 4)
    pr = (1 - np.abs(uu) ** p["pu"]).clip(0) ** p["eu"]; ta = (1 - np.abs(uu) ** 6).clip(0) ** .5
    up = mid + p["ou"] * pr + p["mn"] * .5 * ta; lo = mid - p["od"] * pr - p["mn"] * .5 * ta
    h = up - lo; tt = (1 - np.abs(uu) ** 8).clip(0) ** .5
    r1 = lo + np.minimum(p["lt"] * tt, h * .46); r3 = up - np.minimum(p["ut"] * tt, h * .46)
    r2 = np.minimum(r1 + p["tg"] * (1 - np.abs(uu * 1.12).clip(0, 1) ** 2.2) ** .7 * h, r3)
    rows = []
    for a, b in ((lo, r1), (r1, r2), (r2, r3), (r3, up)):
        rows += [a + (b - a) * k for k in (0, 1 / 3, 2 / 3)]
    rows.append(up)
    X = np.repeat(x[None], len(rows), 0); Z = np.array(rows); O = np.full_like(X, .0012)
    cx = np.concatenate([x, x[-2:0:-1]]); cz = np.concatenate([up, lo[-2:0:-1]]); n = len(cx)     # Lippenring
    tx = np.roll(cx, -1) - np.roll(cx, 1); tz = np.roll(cz, -1) - np.roll(cz, 1); l = np.hypot(tx, tz) + 1e-9
    nx, nz = -tz / l, tx / l
    s = np.sign((nx * (cx - cx.mean()) + nz * (cz - cz.mean())).sum()); nx, nz = nx * s, nz * s
    ku = np.concatenate([uu, uu[-2:0:-1]]); isup = np.arange(n) <= NU
    lw = np.where(isup, p["lu"] * (1 + p["bow"] * (np.exp(-((np.abs(ku) - .28) / .22) ** 2) - .45 * np.exp(-(ku / .12) ** 2))), p["ld"] * (1 + p["bow"] * .5 * np.exp(-(ku / .5) ** 2)))
    lw = lw * (.45 + .55 * (1 - np.abs(ku) ** 4)); base = min(p["lu"], p["ld"])
    RX = np.array([cx + nx * lw * k for k in (0, .35, .75, 1.0)]); RZ = np.array([cz + nz * lw * k for k in (0, .35, .75, 1.0)])
    b = .0014 + lw * .32
    RO = np.array([.0014 + 0 * lw, b, b * .8, 0 * lw - .0006])
    tree = trees(p["jaw"])
    A = H.front(X, Z, O, tree).reshape(-1, 3); B = H.front(RX, RZ, RO, tree).reshape(-1, 3)
    return np.concatenate([A, B])


def mouth(ch, H, head, zm, mats, base, shapes):
    """mats = (lippe, hoehle, zaehne, zunge). base/shapes: Parameter (siehe MDEF); jeder Eintrag wird Formschluessel."""
    cache = {}
    def trees(j):
        if j not in cache: cache[j] = H.bvh(jaw=j) if j else H.tree
        return cache[j]
    V = mouth_verts(H, zm, base, trees); nr = 13; nc = NU + 1; F = []; UV = []; mt = []
    for i in range(nr - 1):
        for j in range(NU):
            F.append((i * nc + j, i * nc + j + 1, (i + 1) * nc + j + 1, (i + 1) * nc + j))
            UV.append([(j / NU, i / 12), ((j + 1) / NU, i / 12), ((j + 1) / NU, (i + 1) / 12), (j / NU, (i + 1) / 12)])
            mt.append((2, 3, 1, 2)[i // 3])
    o = nr * nc; n = 2 * NU
    for i in range(3):
        for j in range(n):
            k = (j + 1) % n; F.append((o + i * n + j, o + i * n + k, o + (i + 1) * n + k, o + (i + 1) * n + j)); UV.append([(0, 0)] * 4); mt.append(0)
    m = M().add(V, F, UV, mt, False)
    ob = ch.ob("mouth", m, list(mats), head, ink=0)
    for nm, p in shapes.items():
        add_key(ob, nm, mouth_verts(H, zm, {**base, **p}, trees), 0, 1.3)
    corner = lambda p: [float(q) for q in H.front(*(lambda P: (P["dx"] + P["w"] * .80, H.zc + zm + P["z"] + P["c"] * .64 + P["skew"] * .8))({**MDEF, **p}), .004)]
    ch.spec["mouth_jaw"] = {k: {**MDEF, **base, **p}["jaw"] for k, p in shapes.items()}
    ch.spec["corner"] = {"Basis": corner(base), **{k: corner({**base, **p}) for k, p in shapes.items()}}
    # Kiefer folgt dem Mund per Treiber (einfacher Ausdruck, braucht keine Skriptfreigabe)
    drive(head.data.shape_keys.key_blocks["jaw"], "value", -1, ob, {k: v for k, v in ch.spec["mouth_jaw"].items() if v}, 0.0)
    ch.spec["mouth_pos"] = [float(q) for q in H.front(0, H.zc + zm, 0)]
    return ob


def drive(owner, attr, idx, mouth_ob, weights, base):
    """owner.attr[idx] = base + Summe(gewicht * Mundschluessel)"""
    d = owner.driver_add(attr) if idx < 0 else owner.driver_add(attr, idx)
    d.driver.type = "SCRIPTED"; terms = [f"{base:.6f}"]
    for i, (k, w) in enumerate(weights.items()):
        if abs(w) < 1e-6: continue
        v = d.driver.variables.new(); v.name = f"k{i}"; t = v.targets[0]; t.id_type = "KEY"; t.id = mouth_ob.data.shape_keys; t.data_path = f'key_blocks["{k}"].value'
        terms.append(f"{w:.5f}*k{i}")
    d.driver.expression = "+".join(terms)


def corner_drivers(ch, ob, mouth_ob):
    """Teil im Mundwinkel (Zahnstocher) folgt der Mundform."""
    c = ch.spec["corner"]
    for ax in range(3): drive(ob, "location", ax, mouth_ob, {k: v[ax] - c["Basis"][ax] for k, v in c.items() if k != "Basis"}, c["Basis"][ax])


def ear(ch, H, head, z, mats, w=.021, h=.034, th=97, side="LR", out=22, name="ear"):
    for s, sg in SIDES:
        if s not in side: continue
        prof = [(.02, .004), (.30, .003), (.55, .0045), (.70, .009), (.82, .0135), (.93, .0130), (1.0, .008), (.97, .001), (.80, -.006), (.45, -.013), (.05, -.016)]
        t = np.linspace(-PI, PI, 24, endpoint=False)
        oy = np.sin(t) * (1 + .18 * np.cos(t)); oz = np.cos(t) + .06 * np.cos(2 * t)
        G = np.array([[(d, -(q * w * a), q * h * b) for a, b in zip(oy, oz)] for q, d in prof])
        m = M().loft(G)
        a = RAD(-out); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        b = RAD(-8); R = R @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        T = np.eye(4); T[:3, :3] = np.diag([sg, 1, 1]) @ R; T[:3, 3] = H.P(H.s_of(z), RAD(th) * sg, .002)
        ch.ob(f"{name}_{s}", M().merge(m, T), mats, head)


def nose_obj(ch, H, head, z, parts, mat, voxel=.0028, smooth=10):
    """parts: (x, dy, dz, rx, ry, rz) relativ zum Oberflaechenpunkt auf Hoehe z."""
    p = H.front(0, H.zc + z); m = M()
    for x, dy, dz, rx, ry, rz in parts:
        for sg in ((1, -1) if x else (1,)): m.ball((p[0] + x * sg, p[1] + dy, p[2] + dz), (rx, ry, rz), 24, 16)
    return ch.ob("nose", fuse(m, voxel, smooth, .15), [mat], head)


def strokes(H, lines, r=.0011, off=.0003, n=8):
    """feine Tuschestriche auf der Haut: Listen von (x, z rel.) Punkten."""
    m = M()
    for L in lines:
        L = np.array(L, float); c = curve(np.c_[L[:, 0], 0 * L[:, 0], L[:, 1]], n)
        q = np.linspace(-1, 1, n); m.tube(H.front(c[:, 0], H.zc + c[:, 2], off), r * (1.08 - q**2) ** .5 + 1e-4, 5, round_ends=False)
    return m


def hair_shell(H, line, thick, nth=76, ns=16, edge=-.003, pw=9):
    """Haarkappe vom Scheitel bis zum Haaransatz line=(winkel[], z_rel[]); thick(P, th, v) = Dicke."""
    th = np.linspace(-PI, PI, nth, endpoint=False); v = np.linspace(.015, 1, ns)
    zl = herm(np.array(line[0], float), np.array(line[1], float), np.degrees(np.abs(th)))
    sh = H.s_of(zl); S = v[:, None] * sh[None]; T = np.repeat(th[None], ns, 0); V = np.repeat(v[:, None], nth, 1)
    P = H.P0(S, T); tk = thick(P, T, V); f = (1 - V**pw).clip(0) ** .5
    G = H.P(S, T, edge + (tk - edge) * f)
    inner = H.P(S[-1:], T[-1:], np.full((1, nth), -.010))
    return M().loft(np.concatenate([G, inner]))


def curls(H, line, n, r, off, seed=3, bun=None, jitter=.2, np_=14, seg=5, turns=1.6, balls=False):
    """Locken: kleine Schnecken, gleichmaessig ueber der Haarflaeche verteilt; bun = (Mitte, Radius, Anzahl) fuer einen Dutt."""
    rng = np.random.default_rng(seed); s = np.arccos(rng.uniform(-1, 1, 5000)) / PI; th = rng.uniform(-PI, PI, 5000)
    sl = H.s_of(herm(np.array(line[0], float), np.array(line[1], float), np.degrees(np.abs(th)))); k = s < sl; s, th = s[k], th[k]
    P = H.P(s, th, off); N = H.P(s, th, off + .01) - P; idx = [int(np.argmax(P[:, 2]))]; d = np.linalg.norm(P - P[idx[0]], axis=1)
    for _ in range(n - 1):
        j = int(np.argmax(d)); idx.append(j); d = np.minimum(d, np.linalg.norm(P - P[j], axis=1))
    m = M(); C = [(P[j], N[j]) for j in idx]
    if bun:
        c, rb, nb = bun; c = np.array(c); m.ball(c, rb * .93, 16, 10)
        for i in range(nb):
            z = 1 - 2 * (i + .5) / nb; f = i * 2.39996; v = np.array([math.sqrt(1 - z * z) * math.cos(f), math.sqrt(1 - z * z) * math.sin(f), z]); C.append((c + v * rb, v))
    t = np.linspace(0, 1, np_)
    for p, v in C:
        v = v / np.linalg.norm(v); q = r * rng.uniform(1 - jitter, 1 + jitter); e = np.cross(v, rng.normal(size=3)); e /= np.linalg.norm(e); g = np.cross(v, e) * rng.choice([-1, 1])
        if balls:
            m.ball(p + v * q * .1, (q * rng.uniform(.95, 1.12), q, q * rng.uniform(.82, .95)), 12, 8, rot=np.stack([e, g, v], 1)); continue
        a = t * 2 * PI * turns; R = q * (.92 - .74 * t)
        path = p + np.outer(R * np.cos(a), e) + np.outer(R * np.sin(a), g) + np.outer(q * (.05 + .50 * t), v)
        m.tube(path, q * (.50 - .13 * t) * np.interp(t, [0, .12, 1], [.55, 1, 1]), seg, round_ends=False, up=v)
    return m


def coat_skirt(L, prof, nth=44, ns=16, sit=0.0, stride=0.0):
    """Mantelschoss: prof (d, a, b) Abstand unter dem Hueftpunkt.  sit = Schosslaenge nach vorn (ueber die Oberschenkel gelegt),
    stride = zusaetzliche Weite vorn/hinten beim Gehen."""
    d = np.linspace(prof[0][0], L, ns); a = herm([q[0] for q in prof], [q[1] for q in prof], d); b = herm([q[0] for q in prof], [q[2] for q in prof], d)
    b = b * (1 + stride * sstep(.02, L, d))
    th = np.linspace(-PI, PI, nth, endpoint=False); w = 1 + .035 * np.cos(th * 6)[None] * sstep(.1, L, d)[:, None]
    r = se_r(th[None], a[:, None], b[:, None], 2.4) * w; X = r * np.sin(th); Y = r * np.cos(th) + .012; Z = np.repeat(-d[:, None], nth, 1)
    if sit:
        k = np.linspace(0, 1, ns)[:, None]; ang = sstep(0, .30, k) * PI / 2; h = b[:, None] * (1 - k) + .098 * k       # halbe Hoehe des Schosses
        q = np.cos(th)[None] * se_r(th[None], 1, 1, 2.6); X = np.sin(th)[None] * se_r(th[None], 1, 1, 2.6) * (a[0] * (1 - k) + (a[0] + .012) * k) * (1 + .02 * np.cos(th * 6) * k)
        Y = .012 + q * h * np.cos(ang) + sit * k; Z = -d[0] * (1 - sstep(0, .3, k)) - .018 * sstep(0, .3, k) + q * h * np.sin(ang)
    G = np.stack([X, Y, Z], -1); c = G[-1].mean(0); lip = [G[-1] + (c - G[-1]) * .06, G[-2] + (G[-2].mean(0) - G[-2]) * .10]
    return M().loft(np.concatenate([G, [lip[0]], [lip[1]]]))


# ------------------------------------------------------------------ Hand
def hand_mesh(sg, sc=1.0, k=0.0, flat=False):
    """Faeustling mit vier angedeuteten Fingern und Daumen. Handgelenk = Ursprung, Finger -Z, Handflaeche zeigt zur
    Koerpermitte, Daumen +Y. k=0 locker offen, k=1 um eine Stange (Durchmesser ca. 33 mm) geschlossen."""
    Lp, Lf = .062, .078; R = {0: .15, 1: .0305}[k] if not flat else 9.0
    ns = 17; s = np.concatenate([np.linspace(-.012, Lp, 7)[:-1], np.linspace(Lp, Lp + Lf, ns - 6)])
    wprof = herm([-.012, 0, .02, .045, .07, .10, .125, .14], [.020, .0235, .031, .0385, .0385, .0365, .032, .019], s)
    tprof = herm([-.012, 0, .02, .045, .07, .10, .125, .14], [.018, .020, .0205, .0185, .0150, .0135, .0118, .0055], s)
    # Querschnitt: Stuetzstellen dicht an den drei Fingerfurchen
    up = np.array([1, .95, .84, .70, .56, .5, .44, .30, .15, .055, 0, -.055, -.15, -.30, -.44, -.5, -.56, -.70, -.84, -.95, -1]); dn = np.array([-.92, -.70, -.5, -.25, 0, .25, .5, .70, .92])
    CY = np.concatenate([up, dn]); seg = len(CY); CN = (1 - np.abs(CY) ** 2.6).clip(0) ** (1 / 2.6) * np.concatenate([np.ones(len(up)), -np.ones(len(dn))]); G = np.empty((len(s), seg, 3))
    for i, (si, w, th) in enumerate(zip(s, wprof, tprof)):
        cy, cn = CY, CN
        gr = sum(np.exp(-((cy - g) / .10) ** 2) for g in (-.5, 0, .5)); f = float(sstep(Lp - .012, Lp + .02, si)); tip = float(sstep(Lp + Lf - .035, Lp + Lf, si))
        n = cn * th * (1 - .26 * f * gr); y = cy * w
        s2 = si - tip * (.010 * gr + .012 * np.abs(cy + .15) ** 2) + tip * .004
        a = np.maximum(s2 - Lp, 0) / R; st = np.minimum(s2, Lp)
        px = -R * (1 - np.cos(a)); pz = -st - R * np.sin(a)
        G[i] = np.stack([px + n * np.cos(a), y, pz - n * np.sin(a)], -1)
    m = M().loft(G)
    if flat: tp = [(0, .022, -.012), (-.004, .046, -.030), (-.005, .064, -.050), (-.004, .074, -.072)]
    elif k: tp = [(0, .024, -.010), (-.014, .040, -.024), (-.034, .043, -.029), (-.056, .039, -.034)]
    else: tp = [(0, .022, -.012), (-.010, .042, -.032), (-.019, .053, -.054), (-.024, .056, -.074)]
    m.tube(curve(tp, 7), np.interp(np.linspace(0, 1, 7), [0, .4, .8, 1], [.0165, .0155, .0145, .0125]), 12, up=(0, 1, 0))
    T = np.eye(4) * sc; T[3, 3] = 1; T[0, 0] *= sg
    return M().merge(m, T)


def hand_tone(ob, base, dark=.28):
    """Farbattribut: feine dunkle Linie in den Fingerfurchen (gilt fuer alle Handformen)."""
    n = len(ob.data.vertices); C = np.repeat(lin(base)[None], n, 0); w = np.zeros(n); seg = 30
    for i in range(17):
        si = i if i < 6 else 6 + (i - 6)
        q = float(sstep(5.4, 7.0, si))
        for j in (5, 10, 15): w[i * seg + j] = q
    C = C * (1 - w[:, None]) + C * w[:, None] * np.array([dark, dark * .72, dark * .66])
    ob.data.attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([C, np.ones((n, 1))], 1).astype(np.float32).ravel())


def arm(ch, torso, shoulder, upper, fore, L1, L2, mats_u, mats_f, mat_h, hand=1.0, tone="#e2a67d", extra_u=None, extra_f=None, seg=22):
    """upper/fore: Profile fuer limb(). extra_*(m, sg) haengt Details an."""
    ch.spec["arm"] = dict(shoulder=list(shoulder), L1=L1, L2=L2, palm=.062 * hand, R=.0305 * hand)
    out = {}
    for s, sg in SIDES:
        mu = M().loft(limb(upper, 18, seg)); mf = M().loft(limb(fore, 18, seg))
        if extra_u: extra_u(mu, sg)
        if extra_f: extra_f(mf, sg)
        u = ch.ob(f"upperarm_{s}", mu, mats_u, torso, (shoulder[0] * sg, shoulder[1], shoulder[2]))
        f = ch.ob(f"forearm_{s}", mf, mats_f, u, (0, 0, -L1))
        h = ch.ob(f"hand_{s}", hand_mesh(sg, hand), [skin(f"{ch.n}_hand", tone, True)], f, (0, 0, -L2), ink=ch.ink * .85); hand_tone(h, tone)
        add_key(h, "grip", hand_mesh(sg, hand, 1).verts()); add_key(h, "flat", hand_mesh(sg, hand, 0, True).verts())
        g = ch.em(f"grip_{s}", h, (-.0305 * hand * sg, 0, -.062 * hand)); g.empty_display_type = "ARROWS"; g.rotation_mode = "QUATERNION"
        g.rotation_quaternion = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))).to_quaternion()     # Y=Fingerrichtung, Z=Daumenseite
        for o in (u, f, h): o.rotation_mode = "QUATERNION"
        out[s] = (u, f, h)
    return out


def ring(z0, z1, r, bulge=.0, rx=1.0):
    """Manschette (geschlossener Ring als Loft-Profil fuer limb-Achse -Z)."""
    d = z1 - z0
    return [(z0, r * .80, r * .80 * rx, 0, 0), (z0 + d * .02, r * .97, r * .97 * rx, 0, 0), (z0 + d * .12, r + bulge, (r + bulge) * rx, 0, 0), (z0 + d * .88, r + bulge, (r + bulge) * rx, 0, 0),
            (z0 + d * .98, r * .97, r * .97 * rx, 0, 0), (z1, r * .80, r * .80 * rx, 0, 0)]


def leg(ch, hipx, r_hip, r_knee, r_ankle, L1, L2, mat_t, shoe, shoe_h, mat_s, hipz=-.02, calf=None):
    """shoe: M, Ursprung Knoechel. mat_t=[Hose], mat_s=Liste."""
    ch.spec["leg"] = dict(hip=[hipx, 0, hipz], L1=L1, L2=L2, foot=shoe_h, r=r_hip)
    for s, sg in SIDES:
        t = M().loft(limb([(r_hip * .9, .02, .02, 0, 0), (r_hip * .6, r_hip * .75, r_hip * .75, 0, 0), (0, r_hip, r_hip, 0, 0), (-L1 * .55, (r_hip + r_knee) / 2, (r_hip + r_knee) / 2, 0, 0),
                           (-L1, r_knee, r_knee, 0, 0), (-L1 - r_knee * .25, r_knee * .925, r_knee * .925, 0, 0), (-L1 - r_knee * .6, r_knee * .70, r_knee * .70, 0, 0), (-L1 - r_knee * .86, .015, .015, 0, 0)], 17, 20))
        c = r_knee
        sh = M().loft(limb([(c * .86, .015, .015, 0, 0), (c * .6, c * .70, c * .70, 0, 0), (c * .25, c * .925, c * .925, 0, 0), (0, c, c, 0, 0), (-L2 * .3, c * 1.0, c * 1.05, 0, -.006), (-L2 * .85, r_ankle, r_ankle, 0, 0),
                            (-L2 * .97, r_ankle * 1.06, r_ankle * 1.06, 0, 0), (-L2, r_ankle * .9, r_ankle * .9, 0, 0), (-L2 - .004, .02, .02, 0, 0)], 17, 20))
        if calf: calf(sh, sg)
        a = ch.ob(f"thigh_{s}", t, [mat_t], ch.hips, (hipx * sg, 0, hipz)); b = ch.ob(f"shin_{s}", sh, [mat_t] if not isinstance(mat_t, list) else mat_t, a, (0, 0, -L1))
        f = ch.ob(f"foot_{s}", M().merge(shoe, np.diag([sg, 1, 1, 1])), mat_s, b, (0, 0, -L2))


def shoe(L=.27, W=.052, h=.085, sole=.018, toe=1.0):
    """Schuh: Knoechel im Ursprung, Spitze +Y; Material 0 Oberteil, 1 Sohle."""
    y = np.linspace(-.075, L - .075, 15); q = (y + .075) / L; t = np.linspace(-PI, PI, 18, endpoint=False)
    w = W * herm([0, .04, .2, .45, .72, .92, 1], [.28, .62, .80, .84, 1.0, .72, .22], q); top = herm([0, .05, .2, .33, .5, .75, .94, 1], [.55, .95, 1.0, .98, .72, .52, .40, .22], q) * h * toe
    def g(wm, z0, z1f):
        r = (np.abs(np.cos(t)) ** 2.6 + np.abs(np.sin(t)) ** 2.6) ** (-1 / 2.6)
        return np.array([[(wi * wm * r[k] * math.sin(t[k]), yi, z0 + (zt - z0) * (.5 + .5 * r[k] * math.cos(t[k]))) for k in range(18)] for yi, wi, zt in zip(y, w, z1f)])
    zb = -h
    m = M().loft(g(1.0, zb + sole * .5, zb + sole * .5 + top + .006), 0).loft(g(1.10, zb, np.full(15, zb + sole)), 1)
    return m
