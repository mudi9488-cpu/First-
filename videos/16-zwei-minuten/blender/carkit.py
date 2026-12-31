"""carkit: small toolkit to build car bodies from smooth implicit surfaces.

A body is a function F(p) (negative inside).  A quad mesh is extracted with
surface nets and projected onto F=0, openings and panel gaps are real cuts
(booleans) and the shading normals come from the analytic surface, so the
reflections stay clean however the mesh is cut.
Units: metres, Z up, car drives towards +Y.
"""
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

# ---------------------------------------------------------------- maths


def smax(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h ** 3 * k / 6


def smin(a, b, k):
    return -smax(-a, -b, k)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * t * (t * (t * 6 - 15) + 10)


def bump(x, c, s):
    return np.exp(-((x - c) / s) ** 2)


class Curve1:
    """Smooth 1D function through points (monotone cubic, then gaussian blur)."""

    def __init__(self, pts, blur=0.05):
        p = np.array(sorted(pts), float)
        x, y = p[:, 0], p[:, 1]
        h = np.diff(x)
        d = np.diff(y) / h
        m = np.zeros(len(x))
        for i in range(1, len(x) - 1):
            if d[i - 1] * d[i] > 0:
                w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
                m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
        m[0], m[-1] = d[0], d[-1]
        ext = 4 * blur + 0.6
        self.dx = 0.001
        X = np.arange(x[0] - ext, x[-1] + ext, self.dx)
        i = np.clip(np.searchsorted(x, X) - 1, 0, len(h) - 1)
        t = (X - x[i]) / h[i]
        Y = ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i]
             + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])
        Y = np.where(X < x[0], y[0] + m[0] * (X - x[0]), Y)
        Y = np.where(X > x[-1], y[-1] + m[-1] * (X - x[-1]), Y)
        if blur > 0:
            n = int(4 * blur / self.dx)
            k = np.exp(-0.5 * (np.arange(-n, n + 1) * self.dx / blur) ** 2)
            k /= k.sum()
            Yp = np.concatenate([Y[0] + (Y[1] - Y[0]) * np.arange(-n, 0), Y,
                                 Y[-1] + (Y[-1] - Y[-2]) * np.arange(1, n + 1)])
            Y = np.convolve(Yp, k, 'valid')
        self.X, self.Y = X, Y
        self.D = np.gradient(Y, self.dx)

    def __call__(self, v):
        return np.interp(v, self.X, self.Y)

    def d(self, v):
        return np.interp(v, self.X, self.D)


def grad(F, P, h=0.0015):
    g = np.empty_like(P)
    for a in range(3):
        e = np.zeros(3)
        e[a] = h
        g[:, a] = (F(P + e) - F(P - e)) / (2 * h)
    return g


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def normals_of(F, P):
    return unit(grad(F, P))


def project(F, P, it=6, off=0.0):
    P = P.copy()
    for _ in range(it):
        g = grad(F, P)
        n2 = np.maximum((g * g).sum(1), 0.05)
        s = (F(P) - off) / n2
        s = np.clip(s, -0.03, 0.03)
        P -= g * s[:, None]
    return P

# ---------------------------------------------------------------- surface nets


def spacing(a, b, step, fine=()):
    """1D node positions from a to b, step size `step`, finer near (c, width, step)."""
    xs = [a]
    while xs[-1] < b - 1e-6:
        x = xs[-1]
        s = step
        for c, w, f in fine:
            d = abs(x + s * 0.5 - c)
            t = min(max((d - w) / (w * 1.5 + 1e-9), 0), 1)
            s = min(s, f + (step - f) * t)
        xs.append(x + s)
    xs = np.array(xs)
    return a + (xs - a) * (b - a) / (xs[-1] - a)


def sym(b, step, fine=()):
    p = spacing(0, b, step, fine)
    return np.concatenate([-p[:0:-1], p])


def surface_nets(F, xs, ys, zs, warp=None, relax=1, proj=6):
    nx, ny, nz = len(xs), len(ys), len(zs)
    G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1).reshape(-1, 3)
    if warp is not None:
        G = warp(G)
    V = F(G).reshape(nx, ny, nz)
    G = G.reshape(nx, ny, nz, 3)
    I = V < 0
    c = np.zeros((nx - 1, ny - 1, nz - 1), int)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                c += I[i:nx - 1 + i, j:ny - 1 + j, k:nz - 1 + k]
    act = (c > 0) & (c < 8)
    idx = -np.ones(act.shape, int)
    idx[act] = np.arange(act.sum())
    ci, cj, ck = np.nonzero(act)
    acc = np.zeros((len(ci), 3))
    cnt = np.zeros(len(ci))
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for a in corners:
        for ax in range(3):
            if a[ax]:
                continue
            b = list(a)
            b[ax] = 1
            va = V[ci + a[0], cj + a[1], ck + a[2]]
            vb = V[ci + b[0], cj + b[1], ck + b[2]]
            m = (va < 0) != (vb < 0)
            t = np.where(m, va / np.where(m, va - vb, 1), 0)[:, None]
            pa = G[ci + a[0], cj + a[1], ck + a[2]]
            pb = G[ci + b[0], cj + b[1], ck + b[2]]
            acc += np.where(m[:, None], pa + (pb - pa) * t, 0)
            cnt += m
    P = acc / cnt[:, None]
    quads = []
    # x edges
    s = I[:-1, 1:-1, 1:-1] != I[1:, 1:-1, 1:-1]
    i, j, k = np.nonzero(s)
    q = np.stack([idx[i, j, k], idx[i, j + 1, k], idx[i, j + 1, k + 1], idx[i, j, k + 1]], 1)
    fl = ~I[i, j + 1, k + 1]
    q[fl] = q[fl][:, ::-1]
    quads.append(q)
    s = I[1:-1, :-1, 1:-1] != I[1:-1, 1:, 1:-1]
    i, j, k = np.nonzero(s)
    q = np.stack([idx[i, j, k], idx[i, j, k + 1], idx[i + 1, j, k + 1], idx[i + 1, j, k]], 1)
    fl = ~I[i + 1, j, k + 1]
    q[fl] = q[fl][:, ::-1]
    quads.append(q)
    s = I[1:-1, 1:-1, :-1] != I[1:-1, 1:-1, 1:]
    i, j, k = np.nonzero(s)
    q = np.stack([idx[i, j, k], idx[i + 1, j, k], idx[i + 1, j + 1, k], idx[i, j + 1, k]], 1)
    fl = ~I[i + 1, j + 1, k]
    q[fl] = q[fl][:, ::-1]
    quads.append(q)
    Q = np.concatenate(quads)
    P = project(F, P, proj)
    if relax:
        e = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
        deg = np.bincount(e.ravel(), minlength=len(P))
        for _ in range(relax):
            A = np.zeros_like(P)
            np.add.at(A, e[:, 0], P[e[:, 1]])
            np.add.at(A, e[:, 1], P[e[:, 0]])
            P = P * 0.5 + 0.5 * A / deg[:, None]
            P = project(F, P, 4)
    return P, Q

# ---------------------------------------------------------------- 2D paths


def V2(p):
    return np.array(p, float)


def rounded(poly, r, step=0.02, closed=True, seg=7):
    """Round the corners of a 2D polygon.  r: number or list per vertex."""
    P = V2(poly)
    n = len(P)
    R = np.full(n, r, float) if np.isscalar(r) else np.array(r, float)
    keep = np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > 1e-6   # drop doubled points
    if not closed:
        keep[0] = True
    P, R, n = P[keep], R[keep], int(keep.sum())
    out = []
    for i in range(n):
        if not closed and i in (0, n - 1):
            out.append(P[i])
            continue
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        u, v = u / lu, v / lv
        ang = math.acos(np.clip(u @ v, -1, 1))
        if R[i] < 1e-5 or ang > math.pi - 0.02:
            out.append(b)
            continue
        t = min(R[i] / math.tan(ang / 2), 0.49 * lu, 0.49 * lv)
        rr = t * math.tan(ang / 2)
        p0, p1 = b + u * t, b + v * t
        cen = b + unit(u + v) * (rr / math.sin(ang / 2))
        a0 = math.atan2(*(p0 - cen)[::-1])
        a1 = math.atan2(*(p1 - cen)[::-1])
        d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(seg + 1):
            q = a0 + d * k / seg
            out.append(cen + rr * V2((math.cos(q), math.sin(q))))
    return resample(np.array(out), step, closed)


def resample(P, step, closed=True):
    """Insert points so no segment is longer than step; keep existing points."""
    out = []
    n = len(P)
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]
        L = np.linalg.norm(b - a)
        if L < 1e-6:
            continue
        m = max(1, int(math.ceil(L / step)))
        for k in range(m):
            out.append(a + (b - a) * k / m)
    if not closed:
        out.append(P[-1])
    return np.array(out)


def smooth_path(pts, step=0.02, closed=False):
    """Centripetal Catmull-Rom through points."""
    P = V2(pts)
    n = len(P)
    out = []
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        if closed:
            p = [P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]]
        else:
            p1, p2 = P[i], P[i + 1]
            p0 = P[i - 1] if i > 0 else 2 * p1 - p2
            p3 = P[i + 2] if i + 2 < n else 2 * p2 - p1
            p = [p0, p1, p2, p3]
        t = [0]
        for a, b in zip(p, p[1:]):
            t.append(t[-1] + max(np.linalg.norm(b - a), 1e-9) ** 0.5)
        m = max(2, int(np.linalg.norm(p[2] - p[1]) / step) + 1)
        for s in np.linspace(t[1], t[2], m, endpoint=False):
            A1 = p[0] + (p[1] - p[0]) * (s - t[0]) / (t[1] - t[0])
            A2 = p[1] + (p[2] - p[1]) * (s - t[1]) / (t[2] - t[1])
            A3 = p[2] + (p[3] - p[2]) * (s - t[2]) / (t[3] - t[2])
            B1 = A1 + (A2 - A1) * (s - t[0]) / (t[2] - t[0])
            B2 = A2 + (A3 - A2) * (s - t[1]) / (t[3] - t[1])
            out.append(B1 + (B2 - B1) * (s - t[1]) / (t[2] - t[1]))
    if not closed:
        out.append(P[-1])
    return np.array(out)


def area2(P):
    x, y = P[:, 0], P[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def ccw(P):
    return P if area2(P) > 0 else P[::-1]


def offset2(P, d, closed=True):
    """Offset a dense ccw polygon outwards by d."""
    if closed:
        t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        t = np.gradient(P, axis=0)
    t = unit(t)
    n = np.stack([t[:, 1], -t[:, 0]], 1)
    if closed:  # mitre
        e = unit(np.roll(P, -1, 0) - P)
        ne = np.stack([e[:, 1], -e[:, 0]], 1)
        cosv = np.clip((n * ne).sum(1), 0.5, 1)
        return P + n * (d / cosv)[:, None]
    return P + n * d


def inside2(P, Q):
    """Q (m,2) inside polygon P?"""
    x, y = Q[:, 0], Q[:, 1]
    r = np.zeros(len(Q), bool)
    n = len(P)
    for i in range(n):
        x0, y0 = P[i]
        x1, y1 = P[(i + 1) % n]
        if y0 == y1:
            continue
        c = (y0 > y) != (y1 > y)
        r ^= c & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r


def dist2(P, Q, closed=True):
    """distance of points Q to polyline P"""
    d = np.full(len(Q), 1e9)
    n = len(P)
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]
        ab = b - a
        t = np.clip(((Q - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
        d = np.minimum(d, np.linalg.norm(Q - a - t[:, None] * ab, axis=1))
    return d

# ---------------------------------------------------------------- frames


class Frame:
    """Maps 2D design coordinates onto a surface by shooting along D."""

    def __init__(self, O, A, B, D, t0=0.0, t1=4.0):
        self.O, self.A, self.B = V2(O), V2(A), V2(B)
        self.D = unit(V2(D))
        self.t0, self.t1 = t0, t1

    def rays(self, Q):
        return self.O + Q[:, :1] * self.A + Q[:, 1:2] * self.B

    def hit(self, F, Q, n=90):
        O = self.rays(np.asarray(Q, float))
        T = np.linspace(self.t0, self.t1, n)
        m = len(O)
        P = (O[:, None, :] + T[None, :, None] * self.D).reshape(-1, 3)
        V = F(P).reshape(m, n)
        neg = V < 0
        k = np.where(neg.any(1), neg.argmax(1), V.argmin(1))
        hitm = neg.any(1)
        k = np.maximum(k, 1)
        a, b = T[k - 1].copy(), T[k].copy()
        for _ in range(26):
            c = 0.5 * (a + b)
            v = F(O + c[:, None] * self.D) < 0
            b = np.where(v, c, b)
            a = np.where(v, a, c)
        t = np.where(hitm, 0.5 * (a + b), T[k])
        return O + t[:, None] * self.D

    def flat(self, P):
        """3D -> 2D design coordinates (assumes A,B orthogonal to D or solves)."""
        M = np.stack([self.A, self.B, self.D], 1)
        return np.linalg.solve(M, (P - self.O).T).T[:, :2]


def side(sx, t1=1.6):
    """design coordinates (y, z), seen from the left (sx=-1) or right (+1)"""
    return Frame((sx * 1.6, 0, 0), (0, 1, 0), (0, 0, 1), (-sx, 0, 0), 0, t1)


FRONT = Frame((0, 3.2, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0, 3.0)
REAR = Frame((0, -3.2, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0, 3.0)
TOP = Frame((0, 0, 2.2), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0, 2.2)

# ---------------------------------------------------------------- mesh pieces


class M:
    """Tiny mesh accumulator: verts, faces, material index, optional normals."""

    def __init__(self):
        self.v, self.f, self.m, self.n = [], [], [], []
        self.nv = 0

    def add(self, v, f, mat=0, n=None):
        v = np.asarray(v, float).reshape(-1, 3)
        b = self.nv
        self.v.append(v)
        self.n.append(np.full((len(v), 3), np.nan) if n is None else np.asarray(n, float))
        for q in f:
            self.f.append([int(i) + b for i in q])
        if np.isscalar(mat):
            self.m += [mat] * len(f)
        else:
            self.m += list(mat)
        self.nv += len(v)
        return b

    def mirror(self):
        """append x-mirrored copy"""
        v = np.concatenate(self.v)
        n = np.concatenate(self.n)
        s = np.array([-1, 1, 1.0])
        f = [q[::-1] for q in self.f]
        mm = list(self.m)
        self.add(v * s, f, mm, n * s)
        return self

    def merge(self, o, T=None, matmap=None):
        v = np.concatenate(o.v)
        n = np.concatenate(o.n)
        f = o.f
        if T is not None:
            A = np.array(T)[:3, :3]
            v = v @ A.T + np.array(T)[:3, 3]
            n = unit(n @ np.linalg.inv(A))
            if np.linalg.det(A) < 0:
                f = [q[::-1] for q in f]
        self.add(v, f, [matmap[i] if matmap else i for i in o.m], n)
        return self

    def data(self):
        return np.concatenate(self.v), self.f, self.m, np.concatenate(self.n)


def make_mesh(name, v, f, mats=(), midx=None, n=None, smooth_deg=35):
    me = bpy.data.meshes.new(name)
    v = np.asarray(v, float)
    me.from_pydata(v.tolist(), [], [list(map(int, q)) for q in f])
    for m in mats:
        me.materials.append(m)
    if midx is not None and len(mats):
        me.polygons.foreach_set('material_index', np.asarray(midx, np.int32))
    if smooth_deg:
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        me.set_sharp_from_angle(angle=math.radians(smooth_deg))
    if n is not None and np.isfinite(n).any():
        cn = np.empty(len(me.loops) * 3, np.float32)
        me.corner_normals.foreach_get('vector', cn)
        cn = cn.reshape(-1, 3)
        vi = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get('vertex_index', vi)
        nn = n[vi]
        ok = np.isfinite(nn).all(1)
        cn[ok] = nn[ok]
        me.normals_split_custom_set(cn.tolist())
    me.update()
    return me


class Ctx:
    """Collection plus root for one car."""

    def __init__(self, name):
        self.name = name
        self.col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.col)
        self.root = bpy.data.objects.new(name + '_root', None)
        self.root.empty_display_size = 0.6
        self.col.objects.link(self.root)

    def link(self, ob, parent=None):
        self.col.objects.link(ob)
        ob.parent = parent or self.root
        return ob

    def obj(self, name, acc, mats, smooth=35, parent=None, loc=None, rot=None):
        """object from accumulator M; geometry in local coordinates"""
        v, f, m, n = acc.data()
        me = make_mesh(self.name + '_' + name, v, f, mats, m, n, smooth)
        ob = bpy.data.objects.new(self.name + '_' + name, me)
        self.link(ob, parent)
        if loc is not None:
            ob.location = loc
        if rot is not None:
            ob.rotation_euler = rot
        return ob

    def empty(self, name, loc, rot=(0, 0, 0), size=0.1, parent=None):
        e = bpy.data.objects.new(self.name + '_' + name, None)
        e.empty_display_size = size
        e.empty_display_type = 'ARROWS'
        e.location = loc
        e.rotation_euler = rot
        return self.link(e, parent)

# ---------------------------------------------------------------- patches on F


def cdt(P, step, holes=()):
    """triangulate 2D polygon with interior grid points"""
    P = ccw(np.asarray(P))
    lo, hi = P.min(0), P.max(0)
    gx = np.arange(lo[0] + step * 0.5, hi[0], step)
    gy = np.arange(lo[1] + step * 0.5, hi[1], step)
    Q = np.stack(np.meshgrid(gx, gy), -1).reshape(-1, 2)
    if len(Q):
        Q = Q[inside2(P, Q)]
    if len(Q):
        Q = Q[dist2(P, Q) > step * 0.45]
    pts = [P]
    edges = [(i, (i + 1) % len(P)) for i in range(len(P))]
    b = len(P)
    for H in holes:
        if len(Q):
            Q = Q[~inside2(H, Q)]
        if len(Q):
            Q = Q[dist2(H, Q) > step * 0.45]
        pts.append(H)
        edges += [(b + i, b + (i + 1) % len(H)) for i in range(len(H))]
        b += len(H)
    if len(Q):
        pts.append(Q)
    A = np.concatenate(pts)
    v, e, f, ov, oe, of = delaunay_2d_cdt([Vector(p) for p in A], edges, [], 1, 1e-7)
    V = np.array([list(p) for p in v])
    f = [list(t) for t in f]
    # keep faces inside
    c = np.array([V[t].mean(0) for t in f])
    ok = inside2(P, c)
    for H in holes:
        ok &= ~inside2(H, c)
    f = [t for t, o in zip(f, ok) if o]
    f = [t if area2(V[t]) > 0 else t[::-1] for t in f]
    return V, f


def flip_needed(fr):
    return np.cross(fr.A, fr.B) @ fr.D > 0


def patch(F, fr, poly, off=0.0, step=0.06, holes=()):
    V, f = cdt(poly, step, holes)
    P = fr.hit(F, V)
    n = normals_of(F, P)
    if flip_needed(fr):
        f = [t[::-1] for t in f]
    return P + n * off, f, n, V


def plate(acc, F, fr, poly, h, bevel=0.002, base=-0.006, step=0.06, mat=0, mat_side=None, dome=0.0):
    """Raised plate following the surface with a bevelled rim."""
    poly = ccw(np.asarray(poly))
    inner = offset2(poly, -bevel) if bevel else poly
    V, f = cdt(inner, step)
    P0 = fr.hit(F, V)
    n = normals_of(F, P0)
    hh = np.full(len(V), h)
    if dome:
        d = dist2(poly, V)
        hh = hh + dome * (1 - np.exp(-(d / 0.02)))
    if flip_needed(fr):
        f = [t[::-1] for t in f]
    acc.add(P0 + n * hh[:, None], f, mat, n)
    # rim
    k = len(poly)
    Pi = fr.hit(F, inner)
    ni = normals_of(F, Pi)
    Po = fr.hit(F, poly)
    no = normals_of(F, Po)
    rings = [Pi + ni * h]
    if bevel:
        rings += [0.5 * (Pi + Po) + ni * (h - bevel * 0.29) + (Po - Pi) * 0.21, Po + no * (h - bevel)]
    rings += [Po + no * base]
    v = np.concatenate(rings)
    q = []
    for r in range(len(rings) - 1):
        for i in range(k):
            j = (i + 1) % k
            q.append((r * k + i, (r + 1) * k + i, (r + 1) * k + j, r * k + j))
    if flip_needed(fr):
        q = [t[::-1] for t in q]
    acc.add(v, q, mat if mat_side is None else mat_side)


def prism(acc, F, fr, poly, out=0.03, inn=0.08, step=0.08, mat=0, taper=0.0, mat_in=None):
    """Closed cutter volume following the surface (from +out to -inn along D)."""
    poly = ccw(np.asarray(poly))
    V, f = cdt(poly, step)
    P0 = fr.hit(F, V)
    k = len(poly)
    top = P0 - fr.D * out
    bot = P0 + fr.D * inn
    if taper:
        c = V.mean(0)
        W = c + (V - c) * (1 - taper)
        bot = fr.hit(F, W) + fr.D * inn
    nv = len(V)
    # boundary ids of V are the first k (cdt keeps input order)
    fl = flip_needed(fr)
    ft = [t[::-1] if fl else t for t in f]
    fb = [[i + nv for i in (t if fl else t[::-1])] for t in f]
    q = []
    for i in range(k):
        j = (i + 1) % k
        s = (i, i + nv, j + nv, j)
        q.append(s[::-1] if fl else s)
    acc.add(np.concatenate([top, bot]), ft + fb + q,
            [mat] * len(ft) + [mat if mat_in is None else mat_in] * len(fb) + [mat] * len(q))


def groove(acc, F, fr, path, w=0.002, depth=0.022, ch=0.0014, closed=False, mat_ch=0, mat_deep=1, ext=0.0):
    """Panel gap cutter along a 2D path on the surface."""
    path = np.asarray(path, float)
    if ext and not closed:
        a = unit(path[0] - path[1])
        b = unit(path[-1] - path[-2])
        path = np.concatenate([[path[0] + a * ext], path, [path[-1] + b * ext]])
    P = fr.hit(F, path)
    n = normals_of(F, P)
    if closed:
        t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        t = np.gradient(P, axis=0)
    t = unit(t)
    s = unit(np.cross(n, t))
    up = 0.004
    prof = [(-(w + ch + up), up), (-w, -ch), (-w, -depth), (w, -depth), (w, -ch), (w + ch + up, up)]
    if ch <= 0:
        prof = [(-w, up), (-w, -depth), (w, -depth), (w, up)]
    m = len(prof)
    k = len(P)
    v = np.concatenate([P + s * a + n * b for a, b in prof])
    q, mt = [], []
    for r in range(m):
        r2 = (r + 1) % m
        for i in range(k if closed else k - 1):
            j = (i + 1) % k
            q.append((r * k + i, r * k + j, r2 * k + j, r2 * k + i))
            deep = (ch <= 0) or r in (1, 2, 3)
            mt.append(mat_deep if deep else mat_ch)
    if not closed:
        q.append([r * k for r in range(m)][::-1][::-1])
        q.append([r * k + k - 1 for r in range(m)][::-1])
        mt += [mat_deep, mat_deep]
    acc.add(v, q, mt)
    return v, q


def sweep(acc, F, fr, path, prof, closed=False, mat=0, cap=True):
    """Sweep a profile [(side, height)...] along a 2D path on the surface."""
    path = np.asarray(path, float)
    P = fr.hit(F, path)
    n = normals_of(F, P)
    t = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    t = unit(t)
    s = unit(np.cross(n, t))
    tube(acc, P, s, n, prof, closed, mat, cap)


def tube(acc, P, s, n, prof, closed=False, mat=0, cap=True, prof_closed=True):
    m, k = len(prof), len(P)
    v = np.concatenate([P + s * a + n * b for a, b in prof])
    q = []
    for r in range(m if prof_closed else m - 1):
        r2 = (r + 1) % m
        for i in range(k if closed else k - 1):
            j = (i + 1) % k
            q.append((r * k + i, r * k + j, r2 * k + j, r2 * k + i))
    if cap and not closed:
        q.append([r * k for r in range(m)])
        q.append([r * k + k - 1 for r in range(m)][::-1])
    a = area2(V2(prof))
    if a > 0:
        q = [t[::-1] for t in q]
    acc.add(v, q, mat)


def circ(r, n=10, sx=1.0):
    return [(r * sx * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def pipe(acc, pts, r, n=8, closed=False, mat=0, step=None, cap=True):
    """round pipe through 3D points with parallel transport frame"""
    P = V2(pts)
    if step:
        P = smooth_path(P, step, closed)
    t = unit((np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0))
    u = np.cross(t[0], (0, 0, 1))
    if np.linalg.norm(u) < 1e-3:
        u = np.cross(t[0], (0, 1, 0))
    u = unit(u)
    S = []
    for i in range(len(P)):
        u = unit(u - t[i] * (u @ t[i]))
        S.append(u)
    S = np.array(S)
    N = np.cross(S, t)
    rr = np.asarray(r, float)
    prof = circ(1.0, n)
    k = len(P)
    if rr.ndim == 0:
        rr = np.full(k, float(rr))
    v = np.concatenate([P + (S * a + N * b) * rr[:, None] for a, b in prof])
    q = []
    for i0 in range(n):
        i1 = (i0 + 1) % n
        for i in range(k if closed else k - 1):
            j = (i + 1) % k
            q.append((i0 * k + i, i1 * k + i, i1 * k + j, i0 * k + j))
    if cap and not closed:
        q.append([a * k for a in range(n)][::-1])
        q.append([a * k + k - 1 for a in range(n)])
    # orientation check
    c = v[list(q[0])]
    nn = np.cross(c[1] - c[0], c[2] - c[0])
    if nn @ (c.mean(0) - P[0]) < 0:
        q = [t[::-1] for t in q]
    acc.add(v, q, mat)


def lathe(acc, prof, n=48, axis='x', mat=0, T=None, closed=False):
    """Revolve profile [(radius, axial)...] about local X."""
    pr = V2(prof)
    m = len(pr)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    v = np.empty((m * n, 3))
    for i, (r, h) in enumerate(pr):
        v[i * n:(i + 1) * n] = np.stack([np.full(n, h), r * np.cos(a), r * np.sin(a)], 1)
    if axis == 'z':
        v = v[:, [1, 2, 0]]
    if axis == 'y':
        v = v[:, [2, 0, 1]]
    if T is not None:
        A = np.array(T)
        v = v @ A[:3, :3].T + A[:3, 3]
    q, mt = [], []
    for i in range(m if closed else m - 1):
        i2 = (i + 1) % m
        for j in range(n):
            j2 = (j + 1) % n
            q.append((i * n + j, i * n + j2, i2 * n + j2, i2 * n + j))
            mt.append(mat if np.isscalar(mat) else mat[i])
    # weld poles: radius 0 rings become degenerate -> replace with fans
    q2, m2 = [], []
    for t, mm in zip(q, mt):
        ra, rb = pr[t[0] // n][0], pr[t[2] // n][0]
        if ra < 1e-6 and rb < 1e-6:
            continue
        if ra < 1e-6:
            t = ((t[0] // n) * n, t[2], t[3])
        elif rb < 1e-6:
            t = (t[0], t[1], (t[2] // n) * n)
        q2.append(t)
        m2.append(mm)
    acc.add(v, q2, m2)


def box(acc, c, s, mat=0, bevel=0.0, rot=None, seg=2):
    """Bevelled box: centre c, full size s."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(s) * 0.49), segments=seg,
                        profile=0.5, affect='EDGES')
    if rot is not None:
        from mathutils import Euler
        R = rot if isinstance(rot, Matrix) else Euler(rot).to_matrix()
        for v in bm.verts:
            v.co = R @ v.co
    bm.verts.index_update()
    vs = np.array([list(v.co) for v in bm.verts]) + V2(c)
    fs = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    acc.add(vs, fs, mat)


def loft(acc, rings, mat=0, closed_ring=True, cap=True):
    """Skin a list of equally sized 3D rings."""
    m = len(rings)
    k = len(rings[0])
    v = np.concatenate([V2(r) for r in rings])
    q = []
    for i in range(m - 1):
        for j in range(k if closed_ring else k - 1):
            j2 = (j + 1) % k
            q.append((i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j))
    if cap and closed_ring:
        q.append(list(range(k))[::-1])
        q.append([(m - 1) * k + j for j in range(k)])
    acc.add(v, q, mat)


def implicit(acc, F, lo, hi, step, mat=0, relax=2, matfn=None, T=None):
    """mesh an implicit solid into the accumulator (analytic normals)"""
    ax = [np.linspace(lo[i], hi[i], max(4, int((hi[i] - lo[i]) / step) + 1)) for i in range(3)]
    P, Q = surface_nets(F, *ax, relax=relax)
    n = normals_of(F, P)
    m = mat
    if matfn is not None:
        m = list(matfn(P[Q].mean(1)))
    if T is not None:
        A = np.array(T)
        P = P @ A[:3, :3].T + A[:3, 3]
        n = unit(n @ np.linalg.inv(A[:3, :3]))
    acc.add(P, Q, m, n)


def sd_box(P, c, h, r):
    """rounded box distance, half sizes h, radius r"""
    q = np.abs(P - V2(c)) - (V2(h) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r

# ---------------------------------------------------------------- booleans


def acc_to_obj(acc, mats, name='tmp'):
    v, f, m, n = acc.data()
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f)
    for mt in mats:
        me.materials.append(mt)
    me.polygons.foreach_set('material_index', np.asarray(m, np.int32))
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tri_mesh(ob):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def boolean(ob, cutters, op='DIFFERENCE', solver='MANIFOLD', log=None):
    """apply a list of (accumulator, mats) cutters one after another"""
    for i, (acc, mats) in enumerate(cutters):
        c = acc_to_obj(acc, mats, 'cut%d' % i)
        tri_mesh(c)
        before = len(ob.data.polygons)
        ok = False
        for sv in (solver, 'EXACT'):
            md = ob.modifiers.new('b', 'BOOLEAN')
            md.operation = op
            md.solver = sv
            md.material_mode = 'TRANSFER'
            md.object = c
            dg = bpy.context.evaluated_depsgraph_get()
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            ob.modifiers.remove(md)
            nf = len(me.polygons)
            if nf > 0 and nf != before:
                ok = True
                break
            bpy.data.meshes.remove(me)
        if ok:
            old = ob.data
            ob.data = me
            bpy.data.meshes.remove(old)
        elif log is not None:
            log.append('boolean %d had no effect' % i)
            print('WARN boolean', i, 'no effect', ob.name)
        bpy.data.objects.remove(c)


def tidy(ob, dist=1e-5):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=dist)
    bm.to_mesh(ob.data)
    bm.free()


def shade_from(ob, surfaces, tol=0.0016, deg=32):
    """custom normals: exact surface normal on faces that lie on a surface."""
    me = ob.data
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    me.set_sharp_from_angle(angle=math.radians(deg))
    nl, nv, nf = len(me.loops), len(me.vertices), len(me.polygons)
    co = np.empty(nv * 3)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    cn = np.empty(nl * 3, np.float32)
    me.corner_normals.foreach_get('vector', cn)
    cn = cn.reshape(-1, 3).astype(float)
    vi = np.empty(nl, np.int32)
    me.loops.foreach_get('vertex_index', vi)
    ls = np.empty(nf, np.int32)
    lt = np.empty(nf, np.int32)
    me.polygons.foreach_get('loop_start', ls)
    me.polygons.foreach_get('loop_total', lt)
    fn = np.empty(nf * 3)
    me.polygons.foreach_get('normal', fn)
    fn = fn.reshape(-1, 3)
    fi = np.repeat(np.arange(nf), lt)
    onf = np.zeros(nf, int)
    for k, (F, sgn) in enumerate(surfaces):
        g = grad(F, co)
        L = np.maximum(np.linalg.norm(g, axis=1), 1e-9)
        d = np.abs(F(co)) / np.maximum(L, 0.3)
        n = sgn * g / L[:, None]
        on = d < tol
        allon = np.ones(nf, bool)
        np.logical_and.at(allon, fi, on[vi])
        mdot = np.ones(nf)
        np.minimum.at(mdot, fi, (n[vi] * fn[fi]).sum(1))
        use = allon & (mdot > 0.80)
        sel = use[fi]
        cn[sel] = n[vi[sel]]
        onf[use] = k + 1
    me.normals_split_custom_set(cn.tolist())
    me.update()
    return onf


def face_centers(me):
    c = np.empty(len(me.polygons) * 3)
    me.polygons.foreach_get('center', c)
    n = np.empty(len(me.polygons) * 3)
    me.polygons.foreach_get('normal', n)
    return c.reshape(-1, 3), n.reshape(-1, 3)


def set_mats(me, idx):
    me.polygons.foreach_set('material_index', np.asarray(idx, np.int32))


def get_mats(me):
    m = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get('material_index', m)
    return m


def tri_count(col):
    dg = bpy.context.evaluated_depsgraph_get()
    t = 0
    det = {}
    for o in col.all_objects:
        if o.type in ('MESH', 'CURVE', 'FONT'):
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            me.calc_loop_triangles()
            k = len(me.loop_triangles)
            det[o.name] = k
            t += k
            e.to_mesh_clear()
    return t, det
