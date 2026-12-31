"""toonlib - kleine Geometrie- und Materialbibliothek fuer characters.py (nur numpy + bpy).

Alles in Metern, Z oben, Figuren schauen nach +Y.  Rechts der Figur = +X (_R), links = -X (_L).
"""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

PI = math.pi


# ------------------------------------------------------------------ Mathe
def lin(hexcol):
    """'#rrggbb' -> lineares RGB."""
    h = hexcol.lstrip("#")
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def rgba(hexcol):
    return (*[float(x) for x in lin(hexcol)], 1.0)


def sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def herm(xs, ys, x):
    """glatte Kurve (C1) durch Stuetzpunkte; ys darf (n,) oder (n,k) sein."""
    xs = np.asarray(xs, float); ys = np.asarray(ys, float); x = np.asarray(x, float)
    d = np.diff(xs)
    one = ys.ndim == 1
    if one: ys = ys[:, None]
    sl = np.diff(ys, axis=0) / d[:, None]
    m = np.empty_like(ys)
    m[0] = sl[0]; m[-1] = sl[-1]
    if len(xs) > 2:
        m[1:-1] = (sl[:-1] * d[1:, None] + sl[1:] * d[:-1, None]) / (d[:-1] + d[1:])[:, None]
    i = np.clip(np.searchsorted(xs, x, side="right") - 1, 0, len(xs) - 2)
    h = d[i]; t = np.clip((x - xs[i]) / h, 0, 1)[..., None]; h = h[..., None]
    r = ((2 * t**3 - 3 * t**2 + 1) * ys[i] + (t**3 - 2 * t**2 + t) * h * m[i]
         + (-2 * t**3 + 3 * t**2) * ys[i + 1] + (t**3 - t**2) * h * m[i + 1])
    return r[..., 0] if one else r


def se_r(th, a, b, e):
    """Superellipse in Polarform, th=0 ist +Y, th=90 Grad ist +X."""
    return (np.abs(np.sin(th) / a) ** e + np.abs(np.cos(th) / b) ** e) ** (-1.0 / e)


def curve(pts, n):
    """glatte Kurve durch 3D-Punkte mit n Stuetzstellen."""
    pts = np.asarray(pts, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    return herm(d, pts, np.linspace(0, d[-1], n))


# ------------------------------------------------------------------ Mesh-Sammler
class M:
    def __init__(self):
        self.v = []; self.f = []; self.uv = []; self.m = []; self.n = 0

    def add(self, V, F, UV=None, mat=0, orient=True):
        V = np.asarray(V, float).reshape(-1, 3)
        if UV is None: UV = [[(0.0, 0.0)] * len(f) for f in F]
        if orient:                      # Normalen nach aussen (Vorzeichen des Volumens)
            tri = np.array([(f[0], f[k], f[k + 1]) for f in F for k in range(1, len(f) - 1)]); W = V - V.mean(0)
            vol = np.einsum("ij,ij->", W[tri[:, 0]], np.cross(W[tri[:, 1]], W[tri[:, 2]]))
            if vol < 0:
                F = [tuple(reversed(f)) for f in F]; UV = [list(reversed(u)) for u in UV]
        o = self.n
        self.v.append(V); self.n += len(V)
        self.f += [tuple(int(i) + o for i in f) for f in F]
        self.uv += [list(u) for u in UV]
        self.m += [mat] * len(F) if np.isscalar(mat) else list(mat)
        return self

    def verts(self):
        return np.concatenate(self.v) if self.v else np.zeros((0, 3))

    # -- Bausteine
    def loft(self, P, mat=0, uv=None, orient=True):
        """P (Ringe, Punkte, 3), umlaufend geschlossen, Enden per Faecher zu."""
        P = np.asarray(P, float); nr, n = P.shape[:2]
        V = np.concatenate([P.reshape(-1, 3), P[0].mean(0)[None], P[-1].mean(0)[None]])
        if uv is None:
            per = np.linalg.norm(np.roll(P, -1, 1) - P, axis=2).sum(1).max()
            U = np.linspace(-per / 2, per / 2, n + 1)
            step = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1)
            W = np.concatenate([[0], np.cumsum(step)])
        else:
            U, W = uv
        F = []; UV = []
        for i in range(nr - 1):
            for j in range(n):
                k = (j + 1) % n
                F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
                UV.append([(U[j], W[i]), (U[j + 1], W[i]), (U[j + 1], W[i + 1]), (U[j], W[i + 1])])
        c0 = nr * n; c1 = c0 + 1
        for j in range(n):
            k = (j + 1) % n
            F.append((c0, k, j)); UV.append([(U[j], W[0]), (U[j + 1], W[0]), (U[j], W[0])])
            F.append((c1, (nr - 1) * n + j, (nr - 1) * n + k))
            UV.append([(U[j], W[-1]), (U[j], W[-1]), (U[j + 1], W[-1])])
        return self.add(V, F, UV, mat, orient)

    def slab(self, A, B, closed=False, mat=0, matB=None):
        """geschlossene Platte zwischen Gitter A (aussen) und B (innen), je (r, c, 3)."""
        A = np.asarray(A, float); B = np.asarray(B, float); r, c = A.shape[:2]
        V = np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)]); o = r * c
        F = []; UV = []; mt = []
        cc = c if closed else c - 1
        U = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2).mean(0))])
        U = np.append(U, U[-1] + (U[1] if closed else 0))
        W = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))])
        mb = mat if matB is None else matB
        for i in range(r - 1):
            for j in range(cc):
                k = (j + 1) % c
                q = (i * c + j, i * c + k, (i + 1) * c + k, (i + 1) * c + j)
                u = [(U[j], W[i]), (U[j + 1], W[i]), (U[j + 1], W[i + 1]), (U[j], W[i + 1])]
                F.append(q); UV.append(u); mt.append(mat)
                F.append(tuple(o + x for x in reversed(q))); UV.append(u[::-1]); mt.append(mb)
        def wall(i0, i1, u0, u1):
            F.append((i1, i0, o + i0, o + i1)); UV.append([u1, u0, u0, u1]); mt.append(mat)
        for j in range(cc):
            k = (j + 1) % c
            wall(j, k, (U[j], W[0]), (U[j + 1], W[0]))
            wall((r - 1) * c + k, (r - 1) * c + j, (U[j + 1], W[-1]), (U[j], W[-1]))
        if not closed:
            for i in range(r - 1):
                wall((i + 1) * c, i * c, (U[0], W[i + 1]), (U[0], W[i]))
                wall(i * c + c - 1, (i + 1) * c + c - 1, (U[c - 1], W[i]), (U[c - 1], W[i + 1]))
        return self.add(V, F, UV, mt, True)

    def tube(self, path, rad, seg=12, mat=0, round_ends=True, flat=1.0, up=(0, 0, 1), closed=False):
        """Rohr entlang Pfad; rad skalar/Liste; flat staucht den Querschnitt in Richtung 'up'."""
        P = np.asarray(path, float); n = len(P)
        R = np.broadcast_to(np.asarray(rad, float), (n,)).copy()
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0)
        T = T / np.linalg.norm(T, axis=1)[:, None]
        a = np.asarray(up, float); a = a - T[0] * a.dot(T[0])
        if np.linalg.norm(a) < 1e-3: a = np.cross(T[0], (1, 0, 0))
        a = a / np.linalg.norm(a); As = [a]
        for i in range(1, n):
            a = As[-1] - T[i] * As[-1].dot(T[i]); As.append(a / np.linalg.norm(a))
        As = np.array(As); Bs = np.cross(T, As)
        if round_ends and not closed:
            q = np.linspace(0.12, 1, 5)[:-1] * PI / 2; cc = np.sin(q); ss = np.cos(q)
            P = np.concatenate([P[0] - T[0] * (R[0] * ss)[:, None], P, P[-1] + T[-1] * (R[-1] * ss[::-1])[:, None]])
            As = np.concatenate([np.repeat(As[:1], 4, 0), As, np.repeat(As[-1:], 4, 0)])
            Bs = np.concatenate([np.repeat(Bs[:1], 4, 0), Bs, np.repeat(Bs[-1:], 4, 0)])
            R = np.concatenate([R[0] * cc, R, R[-1] * cc[::-1]])
        t = np.linspace(0, 2 * PI, seg, endpoint=False)
        G = (P[:, None] + As[:, None] * (np.cos(t)[None, :, None] * R[:, None, None] * flat)
             + Bs[:, None] * (np.sin(t)[None, :, None] * R[:, None, None]))
        if closed:
            nr = len(P)
            F = [(i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % nr) * seg + (j + 1) % seg, ((i + 1) % nr) * seg + j)
                 for i in range(nr) for j in range(seg)]
            return self.add(G.reshape(-1, 3), F, None, mat)
        return self.loft(G, mat)

    def ball(self, c, r, nu=20, nv=12, mat=0, rot=None, e=2.0):
        """Ellipsoid (e>2: kastiger)."""
        r = np.broadcast_to(np.asarray(r, float), (3,))
        ph = np.linspace(0.06, PI - 0.06, nv); th = np.linspace(-PI, PI, nu, endpoint=False)
        PH, TH = np.meshgrid(ph, th, indexing="ij")
        d = np.stack([np.sin(PH) * np.sin(TH), np.sin(PH) * np.cos(TH), np.cos(PH)], -1)
        if e != 2.0: d = d * ((np.abs(d) ** e).sum(-1, keepdims=True) ** (-1 / e))
        P = d * r
        if rot is not None: P = P @ np.asarray(rot).T
        return self.loft(P + np.asarray(c, float), mat)

    def box(self, c, s, bev=0.003, mat=0, seg=3, rot=None):
        """Quader mit runden Kanten."""
        hx, hy, hz = np.asarray(s, float) / 2; b = min(bev, hx * .99, hy * .99, hz * .99)
        a = np.linspace(0, PI / 2, seg + 1)
        ring = np.array([(sx * (hx - b), sy * (hy - b), math.cos(a0 + t), math.sin(a0 + t))
                         for sx, sy, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 1.5 * PI)) for t in a])
        P = [(b * math.sin(t), -hz + b - b * math.cos(t)) for t in a] + [(b * math.cos(t), hz - b + b * math.sin(t)) for t in a]
        G = np.array([[(x + dx * r, y + dy * r, z) for x, y, dx, dy in ring] for r, z in P])
        if rot is not None: G = G @ np.asarray(rot).T
        return self.loft(G + np.asarray(c, float), mat)

    def cyl(self, c, r, h, axis="z", seg=28, mat=0, bev=0.002):
        b = min(bev, r * .5, h * .49); t = np.linspace(0, 2 * PI, seg, endpoint=False)
        prof = [(r - b, -h / 2), (r - b * .3, -h / 2 + b * .3), (r, -h / 2 + b), (r, h / 2 - b), (r - b * .3, h / 2 - b * .3), (r - b, h / 2)]
        G = np.array([[(q * math.sin(x), q * math.cos(x), z) for x in t] for q, z in prof])
        if axis == "y": G = G[..., [0, 2, 1]]
        if axis == "x": G = G[..., [2, 1, 0]]
        return self.loft(G + np.asarray(c, float), mat)

    def merge(self, other, T=None):
        V = other.verts(); flip = False
        if T is not None:
            T = np.array(T); V = V @ T[:3, :3].T + T[:3, 3]; flip = np.linalg.det(T[:3, :3]) < 0
        F = [tuple(reversed(f)) for f in other.f] if flip else other.f
        U = [u[::-1] for u in other.uv] if flip else other.uv
        return self.add(V, F, U, other.m, False)


# ------------------------------------------------------------------ Objekte
def build(name, m, mats, parent=None, loc=(0, 0, 0), coll=None, ink=0.0, attrs=None, sharp=None, smooth=True):
    """M -> Objekt. mats = Liste Materialien. ink = Konturdicke in Metern (0 = keine)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, p)) for p in m.verts()], [], m.f)
    ul = me.uv_layers.new(name="UVMap")
    ul.data.foreach_set("uv", np.array([c for f in m.uv for c in f], dtype=np.float32).ravel())
    for mt in mats: me.materials.append(mt)
    me.polygons.foreach_set("material_index", np.array(m.m, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth))
    for k, a in (attrs or {}).items():
        a = np.asarray(a, dtype=np.float32)
        if a.ndim == 1:
            me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", a)
        else:
            if a.shape[1] == 3: a = np.concatenate([a, np.ones((len(a), 1), np.float32)], 1)
            me.attributes.new(k, "FLOAT_COLOR", "POINT").data.foreach_set("color", a.ravel())
    me.update()
    if sharp: me.set_sharp_from_angle(angle=math.radians(sharp))
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if parent: ob.parent = parent
    ob.location = loc
    if ink: add_ink(ob, ink)
    return ob


def empty(name, parent=None, loc=(0, 0, 0), coll=None, size=0.05):
    ob = bpy.data.objects.new(name, None); ob.empty_display_size = size
    (coll or bpy.context.scene.collection).objects.link(ob)
    if parent: ob.parent = parent
    ob.location = loc
    return ob


def add_key(ob, name, V, lo=0.0, hi=1.0):
    if ob.data.shape_keys is None: ob.shape_key_add(name="Basis", from_mix=False)
    kb = ob.shape_key_add(name=name, from_mix=False)
    kb.data.foreach_set("co", np.asarray(V, dtype=np.float32).ravel())
    kb.slider_min = lo; kb.slider_max = hi; kb.value = 0
    return kb


def _baked(ob):
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh()
    V = np.array([v.co[:] for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear(); bpy.data.objects.remove(ob, do_unlink=True)
    return V, F


def fuse(m, voxel=0.003, smooth=8, target=None):
    """verschmilzt ueberlappende Teile zu einer weichen Form (Voxel-Remesh + Glaettung)."""
    ob = build("_tmp", m, [])
    r = ob.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; r.use_smooth_shade = True
    s = ob.modifiers.new("s", "SMOOTH"); s.factor = 0.5; s.iterations = smooth
    if target:
        d = ob.modifiers.new("d", "DECIMATE"); d.ratio = target
    V, F = _baked(ob)
    return M().add(V, F)


def text_mesh(txt, size, font=None, depth=0.0006, align="CENTER"):
    """Text als M in der XZ-Ebene, Vorderseite nach +Y (lesbar von +Y aus gesehen)."""
    cu = bpy.data.curves.new("_t", "FONT"); cu.body = txt; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"
    cu.extrude = depth; cu.resolution_u = 3
    if font: cu.font = font
    ob = bpy.data.objects.new("_t", cu); bpy.context.scene.collection.objects.link(ob)
    V, F = _baked(ob); bpy.data.curves.remove(cu)
    return M().add(np.stack([-V[:, 0], V[:, 2], V[:, 1]], 1), F, None, 0, False)


# ------------------------------------------------------------------ Kontur
def ink_material(name="ink", col="#140d0c"):
    """Umgekehrte Huelle fuer Cycles: nur die der Kamera abgewandte Seite ist sichtbar.
    Fuer Schatten- und Diffusstrahlen komplett durchsichtig -> kein Schatten, kein geschlucktes Licht.
    Im Spiegel (Glossy) und hinter Glas bleibt die Kontur sichtbar."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    ma = bpy.data.materials.new(name); ma.use_nodes = True; t = ma.node_tree; t.nodes.clear()
    geo = t.nodes.new("ShaderNodeNewGeometry"); lp = t.nodes.new("ShaderNodeLightPath")
    m1 = mth(t, "MAXIMUM", geo.outputs["Backfacing"], lp.outputs["Is Shadow Ray"])
    near = mth(t, "MULTIPLY", lp.outputs["Is Glossy Ray"], mth(t, "LESS_THAN", lp.outputs["Ray Length"], 0.03))   # Glanzlicht nicht von der eigenen Huelle verdecken
    m2 = mth(t, "MAXIMUM", mth(t, "MAXIMUM", m1, lp.outputs["Is Diffuse Ray"]), near)
    em = nd(t, "ShaderNodeEmission", {0: rgba(col)}); tr = nd(t, "ShaderNodeBsdfTransparent")
    mx = nd(t, "ShaderNodeMixShader", {0: m2, 1: em.outputs[0], 2: tr.outputs[0]})
    out = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(mx.outputs[0], out.inputs[0])
    ma.use_backface_culling = True
    ma.cycles.emission_sampling = "NONE"
    return ma


def add_ink(ob, thickness):
    ob.data.materials.append(ink_material())
    s = ob.modifiers.new("ink", "SOLIDIFY")
    s.thickness = thickness; s.offset = 1.0; s.use_flip_normals = True; s.use_rim = False
    s.use_even_offset = False; s.material_offset = 100
    ob["ink"] = thickness


# ------------------------------------------------------------------ Materialien
def _nodes(name):
    ma = bpy.data.materials.new(name); ma.use_nodes = True; t = ma.node_tree; t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputMaterial"); p = t.nodes.new("ShaderNodeBsdfPrincipled")
    t.links.new(p.outputs[0], out.inputs[0])
    return ma, t, p


def nd(t, typ, inp=None, **kw):
    n = t.nodes.new(typ)
    for k, v in kw.items(): setattr(n, k, v)
    for k, v in (inp or {}).items():
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n


def mth(t, op, a, b=0.0, c=0.0):
    return nd(t, "ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op).outputs[0]


def mixc(t, f, a, b, mode="MIX"):
    n = t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = mode
    for i, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[2]


def smooth_node(t, x, a, b):
    return nd(t, "ShaderNodeMapRange", {0: x, 1: a, 2: b, 3: 0.0, 4: 1.0}, interpolation_type="SMOOTHSTEP").outputs[0]


def surf(p, rough=0.6, spec=0.35, sheen=0.0, coat=0.0, metal=0.0):
    p.inputs["Roughness"].default_value = rough; p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Metallic"].default_value = metal
    if sheen: p.inputs["Sheen Weight"].default_value = sheen; p.inputs["Sheen Roughness"].default_value = 0.4
    if coat: p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = 0.15


def plain(name, col, rough=0.6, spec=0.35, noise=0.0, scale=40.0, bump=0.0, **kw):
    if name in bpy.data.materials: return bpy.data.materials[name]
    ma, t, p = _nodes(name); surf(p, rough, spec, **kw); p.inputs["Base Color"].default_value = rgba(col)
    if noise or bump:
        tc = nd(t, "ShaderNodeTexCoord"); nz = nd(t, "ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": scale, "Detail": 3.0})
        if noise:
            f = smooth_node(t, nz.outputs[0], 0.35, 0.65); c = lin(col)
            a = (*[float(x) for x in c * (1 - noise)], 1); b = (*[float(min(1, x)) for x in c * (1 + noise)], 1)
            t.links.new(mixc(t, f, a, b), p.inputs["Base Color"])
        if bump:
            b = nd(t, "ShaderNodeBump", {"Height": nz.outputs[0], "Strength": bump, "Distance": 0.002}); t.links.new(b.outputs[0], p.inputs["Normal"])
    ma.diffuse_color = rgba(col)
    return ma


def glow(name, col, strength=1.0, base="#000000"):
    if name in bpy.data.materials: return bpy.data.materials[name]
    ma, t, p = _nodes(name); p.inputs["Base Color"].default_value = rgba(base)
    p.inputs["Emission Color"].default_value = rgba(col); p.inputs["Emission Strength"].default_value = strength
    return ma


def skin(name, col, attr=False, stubble=None, rough=0.52):
    """Haut; attr: Farbattribut 'Col' faerbt; stubble: Farbe der Bartstoppeln (Attribut 'stub')."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    ma, t, p = _nodes(name); surf(p, rough, 0.3)
    c = nd(t, "ShaderNodeAttribute", attribute_name="Col").outputs["Color"] if attr else rgba(col)
    if stubble:
        s = nd(t, "ShaderNodeAttribute", attribute_name="stub"); tc = nd(t, "ShaderNodeTexCoord")
        soft = smooth_node(t, s.outputs["Fac"], -0.006, 0.012)
        vo = nd(t, "ShaderNodeTexVoronoi", {"Vector": tc.outputs["Object"], "Scale": 190.0})
        dots = smooth_node(t, vo.outputs["Distance"], 0.24, 0.42)
        f = mth(t, "MULTIPLY", soft, mth(t, "SUBTRACT", 0.90, mth(t, "MULTIPLY", dots, 0.42)))
        c = mixc(t, f, c, rgba(stubble))
    if isinstance(c, bpy.types.NodeSocket): t.links.new(c, p.inputs["Base Color"])
    else: p.inputs["Base Color"].default_value = c
    ma.diffuse_color = rgba(col)
    return ma


def checked(name, base, c1, c2, period=0.05):
    """Karohemd ueber UV in Metern."""
    ma, t, p = _nodes(name); surf(p, 0.85, 0.15, sheen=0.15)
    uv = nd(t, "ShaderNodeUVMap"); sp = nd(t, "ShaderNodeSeparateXYZ", {0: uv.outputs[0]})
    def band(x, lo, hi):
        f = mth(t, "FRACT", mth(t, "DIVIDE", x, period))
        return mth(t, "MULTIPLY", mth(t, "GREATER_THAN", f, lo), mth(t, "LESS_THAN", f, hi))
    x, y = sp.outputs[0], sp.outputs[1]
    c = mixc(t, mth(t, "MULTIPLY", band(x, 0.0, 0.42), 0.55), rgba(base), rgba(c1))
    c = mixc(t, mth(t, "MULTIPLY", band(y, 0.0, 0.42), 0.55), c, rgba(c1))
    c = mixc(t, mth(t, "MULTIPLY", band(x, 0.68, 0.76), 0.75), c, rgba(c2))
    c = mixc(t, mth(t, "MULTIPLY", band(y, 0.68, 0.76), 0.75), c, rgba(c2))
    t.links.new(c, p.inputs["Base Color"]); ma.diffuse_color = rgba(c1)
    return ma


def tweed(name, dark, light, fleck):
    """Fischgrat-Tweed ueber UV in Metern."""
    ma, t, p = _nodes(name); surf(p, 0.95, 0.1, sheen=0.3)
    uv = nd(t, "ShaderNodeUVMap"); sp = nd(t, "ShaderNodeSeparateXYZ", {0: uv.outputs[0]})
    zig = mth(t, "PINGPONG", sp.outputs[0], 0.014)
    s = mth(t, "FRACT", mth(t, "DIVIDE", mth(t, "ADD", sp.outputs[1], zig), 0.0088))
    f = smooth_node(t, mth(t, "PINGPONG", s, 0.5), 0.15, 0.35)
    tc = nd(t, "ShaderNodeTexCoord"); nz = nd(t, "ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 260.0, "Detail": 2.0})
    nb = nd(t, "ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 18.0})
    c = mixc(t, mth(t, "MULTIPLY", f, 0.85), rgba(dark), rgba(light))
    c = mixc(t, mth(t, "MULTIPLY", smooth_node(t, nz.outputs[0], 0.58, 0.7), 0.6), c, rgba(fleck))
    c = mixc(t, mth(t, "MULTIPLY", smooth_node(t, nb.outputs[0], 0.4, 0.7), 0.25), c, rgba(dark))
    t.links.new(c, p.inputs["Base Color"])
    b = nd(t, "ShaderNodeBump", {"Height": f, "Strength": 0.25, "Distance": 0.001}); t.links.new(b.outputs[0], p.inputs["Normal"])
    ma.diffuse_color = rgba(dark)
    return ma


def leather(name, col, worn):
    ma, t, p = _nodes(name); surf(p, 0.42, 0.45)
    tc = nd(t, "ShaderNodeTexCoord")
    n1 = nd(t, "ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 14.0, "Detail": 5.0, "Roughness": 0.65})
    n2 = nd(t, "ShaderNodeTexVoronoi", {"Vector": tc.outputs["Object"], "Scale": 230.0})
    w = nd(t, "ShaderNodeAttribute", attribute_name="wear")
    f = mth(t, "MULTIPLY", smooth_node(t, mth(t, "ADD", n1.outputs[0], mth(t, "MULTIPLY", w.outputs["Fac"], 0.35)), 0.52, 0.85), 0.8)
    t.links.new(mixc(t, f, rgba(col), rgba(worn)), p.inputs["Base Color"])
    t.links.new(mth(t, "ADD", 0.36, mth(t, "MULTIPLY", f, 0.3)), p.inputs["Roughness"])
    b = nd(t, "ShaderNodeBump", {"Height": n2.outputs["Distance"], "Strength": 0.12, "Distance": 0.0012}); t.links.new(b.outputs[0], p.inputs["Normal"])
    ma.diffuse_color = rgba(col)
    return ma


def blocks(name, colA, colB, line="#2a211c", lw=0.0011, attr="yoke", rough=0.7, bump=0.0, sheen=0.1):
    """Zwei Stofffarben, Grenze = Nulllinie des Attributs, mit feiner Nahtlinie."""
    ma, t, p = _nodes(name); surf(p, rough, 0.3, sheen=sheen)
    a = nd(t, "ShaderNodeAttribute", attribute_name=attr).outputs["Fac"]
    c = mixc(t, mth(t, "GREATER_THAN", a, 0.0), rgba(colA), rgba(colB))
    c = mixc(t, mth(t, "MULTIPLY", mth(t, "LESS_THAN", mth(t, "ABSOLUTE", a), lw), 0.85), c, rgba(line))
    t.links.new(c, p.inputs["Base Color"])
    if bump:
        tc = nd(t, "ShaderNodeTexCoord"); nz = nd(t, "ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 26.0, "Detail": 2.0})
        b = nd(t, "ShaderNodeBump", {"Height": nz.outputs[0], "Strength": bump, "Distance": 0.004}); t.links.new(b.outputs[0], p.inputs["Normal"])
    ma.diffuse_color = rgba(colA)
    return ma


def quilt(name, col, line, p_=0.062, rough=0.5):
    """gesteppter Mantel: Rautennaht ueber UV in Metern, Polster per Bump."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    ma, t, p = _nodes(name); surf(p, rough, 0.35, sheen=0.25)
    uv = nd(t, "ShaderNodeUVMap"); sp = nd(t, "ShaderNodeSeparateXYZ", {0: uv.outputs[0]}); x, y = sp.outputs[0], sp.outputs[1]
    d = []
    for op in ("ADD", "SUBTRACT"):
        d.append(mth(t, "PINGPONG", mth(t, "DIVIDE", mth(t, op, x, y), p_), 0.5))
    m = mth(t, "MINIMUM", d[0], d[1]); puff = mth(t, "POWER", mth(t, "MULTIPLY", m, 2.0), 0.55)
    c = mixc(t, smooth_node(t, m, 0.0, 0.05), rgba(line), rgba(col)); t.links.new(c, p.inputs["Base Color"])
    b = nd(t, "ShaderNodeBump", {"Height": puff, "Strength": 0.7, "Distance": 0.008}); t.links.new(b.outputs[0], p.inputs["Normal"])
    ma.diffuse_color = rgba(col)
    return ma


def lens(name):
    """duennes Brillenglas: durchsichtig, nur ein Hauch Spiegelung, kein Schatten."""
    ma = bpy.data.materials.new(name); ma.use_nodes = True; t = ma.node_tree; t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputMaterial"); lp = nd(t, "ShaderNodeLightPath")
    fr = nd(t, "ShaderNodeLayerWeight", {"Blend": 0.12}); g = nd(t, "ShaderNodeBsdfAnisotropic", {"Roughness": 0.08})
    tr = nd(t, "ShaderNodeBsdfTransparent")
    f = mth(t, "MULTIPLY", mth(t, "ADD", 0.02, mth(t, "MULTIPLY", fr.outputs["Fresnel"], 0.25)), lp.outputs["Is Camera Ray"])
    mx = nd(t, "ShaderNodeMixShader", {0: f, 1: tr.outputs[0], 2: g.outputs[0]}); t.links.new(mx.outputs[0], out.inputs[0])
    return ma


# ------------------------------------------------------------------ Flaechen, auf die man etwas aufsetzt
class Surface:
    """gemeinsame Basis: P(s, th, off) und Projektion von vorn."""
    def P0(self, s, th): raise NotImplementedError

    def P(self, s, th, off=0.0):
        s, th = np.broadcast_arrays(np.asarray(s, float), np.asarray(th, float))
        p = self.P0(s, th)
        if np.isscalar(off) and off == 0: return p
        e = 2e-3
        a = self.P0(np.clip(s + e, 0, 1), th) - self.P0(np.clip(s - e, 0, 1), th); b = self.P0(s, th + e) - self.P0(s, th - e)
        n = np.cross(a, b); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        return p + n * self.sgn * np.asarray(off)[..., None]

    def _fix(self):
        self.sgn = 1.0
        q = self.P(np.array([.5]), np.array([0.0]), 0.01)[0] - self.P0(np.array([.5]), np.array([0.0]))[0]
        if q[1] < 0: self.sgn = -1.0

    def bvh(self, **kw):
        n, k = 150, 180
        s = np.linspace(0.002, 0.998, n); th = np.linspace(-PI, PI, k, endpoint=False)
        S, T = np.meshgrid(s, th, indexing="ij"); V = self.P0(S, T, **kw).reshape(-1, 3)
        F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
        return BVHTree.FromPolygons([tuple(map(float, v)) for v in V], F)

    def front(self, x, z, off=0.0, tree=None, back=False):
        """Punkt(e) auf der Vorderseite bei (x, z), um off entlang der Normalen versetzt."""
        tree = tree or self.tree; d = -1 if not back else 1
        x, z, off = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float), np.asarray(off, float))
        out = np.empty(x.shape + (3,))
        for i in np.ndindex(x.shape):
            h, n, _, _ = tree.ray_cast((float(x[i]), -2.0 * d, float(z[i])), (0, d, 0))
            if h is None:
                h, n, _, _ = tree.find_nearest((float(x[i]), -0.1 * d, float(z[i])))
            if n.y * d > 0: n = -n
            out[i] = np.array(h) + np.array(n) * off[i]
        return out


class Head(Surface):
    """Kopfform: Ellipsoid mit Breiten-/Tiefenprofil, Beulen und oeffnendem Kiefer. s=0 Scheitel, s=1 Kinn."""
    def __init__(self, A, B, H, zc, yc, w, d, e=2.2, p=0.92, bumps=(), mouth=-0.08, jawlen=0.03, top=0.0):
        self.A, self.B, self.H, self.zc, self.yc, self.e, self.p = A, B, H, zc, yc, e, p
        self.w = np.array(sorted(w)); self.d = np.array(sorted(d)); self.bumps = bumps; self.mouth = mouth; self.jawlen = jawlen; self.top = top
        c = np.linspace(-1, 1, 600); self._zc = (c, self.zmap(c)); self._fix(); self.tree = self.bvh()

    def zmap(self, c):
        """Hoehe zu cos(s*pi); top > 0 drueckt den Oberkopf flacher."""
        return self.H * np.where(c > 0, c - self.top * np.maximum(c, 0) ** 2, c)

    def P0(self, s, th, jaw=0.0):
        s, th = np.broadcast_arrays(np.asarray(s, float), np.asarray(th, float))
        ph = np.clip(s, 1e-4, 1 - 1e-4) * PI; c = np.cos(ph); sn = np.sin(ph) ** self.p
        a = self.A * sn * herm(self.w[:, 0], self.w[:, 1], c); b = self.B * sn * herm(self.d[:, 0], self.d[:, 1], c)
        r = se_r(th, a, b, self.e)
        q = np.stack([r * np.sin(th), r * np.cos(th), self.zmap(c)], -1)
        for (cx, cy, cz, rad, amp) in self.bumps:
            for sx in ((1, -1) if cx else (1,)):
                k = amp * np.exp(-((q - np.array([cx * sx, cy, cz])) ** 2).sum(-1) / (2 * rad * rad))
                q = q + q / (np.linalg.norm(q, axis=-1, keepdims=True) + 1e-9) * k[..., None]
        if jaw:
            k = sstep(0, 1, (self.mouth + 0.012 - q[..., 2]) / (self.H + self.mouth))
            front = sstep(-0.05, 0.04, q[..., 1])
            q = q + np.stack([0 * k, -0.004 * k * jaw, -self.jawlen * jaw * k * (0.35 + 0.65 * front)], -1)
        return q + np.array([0, self.yc, self.zc])

    def s_of(self, z):
        """Hoehe relativ zur Kopfmitte -> s"""
        return np.arccos(np.clip(np.interp(np.asarray(z, float), self._zc[1], self._zc[0]), -1, 1)) / PI

    def mesh(self, nth=64, ns=42, off=0.0, jaw=0.0):
        s = np.linspace(0.012, 0.988, ns); th = np.linspace(-PI, PI, nth, endpoint=False)
        S, T = np.meshgrid(s, th, indexing="ij")
        return self.P0(S, T, jaw) if not off else self.P(S, T, off)


class Body(Surface):
    """Rumpf aus Ringen (z, a, b, y, e)."""
    def __init__(self, ctrl):
        c = np.array(ctrl, float); self.c = c
        d = np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1); self.k = np.concatenate([[0], np.cumsum(d)]) / d.sum()
        self._fix(); self.tree = self.bvh()

    def P0(self, s, th):
        s, th = np.broadcast_arrays(np.asarray(s, float), np.asarray(th, float))
        q = herm(self.k, self.c, s)
        r = se_r(th, np.maximum(q[..., 1], 1e-4), np.maximum(q[..., 2], 1e-4), q[..., 4])
        return np.stack([r * np.sin(th), r * np.cos(th) + q[..., 3], q[..., 0]], -1)

    def s_of(self, z):
        s = np.linspace(0, 1, 800); zz = np.maximum.accumulate(herm(self.k, self.c[:, 0], s))
        return np.interp(z, zz, s)

    def mesh(self, nth=48, ns=30, off=0.0, s0=0.0, s1=1.0):
        s = np.linspace(s0, s1, ns); th = np.linspace(-PI, PI, nth, endpoint=False)
        S, T = np.meshgrid(s, th, indexing="ij"); return self.P(S, T, off)


def limb(ctrl, n=20, seg=24):
    """Glied entlang -Z: ctrl = (z, rx, ry, x, y)"""
    c = np.array(ctrl, float); d = np.linalg.norm(np.diff(c[:, :3], axis=0), axis=1); k = np.concatenate([[0], np.cumsum(d)]) / d.sum()
    q = herm(k, c, np.linspace(0, 1, n)); t = np.linspace(-PI, PI, seg, endpoint=False)
    return np.stack([np.maximum(q[:, 1:2], 1e-4) * np.sin(t) + q[:, 3:4], np.maximum(q[:, 2:3], 1e-4) * np.cos(t) + q[:, 4:5], np.repeat(q[:, 0:1], seg, 1)], -1)
