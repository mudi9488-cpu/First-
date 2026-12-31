"""Shared car parts: materials, wheels, seats, steering wheel, plates, lamps."""
import math
import os
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from carkit import *

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, 'tex')

# ---------------------------------------------------------------- materials


def image(fn, data=False):
    im = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True)
    if data:
        im.colorspace_settings.name = 'Non-Color'
    if not im.packed_file:
        im.pack()
    return im


def pbr(name, col, rough=.5, metal=0., coat=0., coat_rough=.03, spec=.5, emit=None, strength=0., sheen=0.):
    m = bpy.data.materials.new(name)
    if not m.node_tree:
        m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = coat_rough
    b.inputs['Specular IOR Level'].default_value = spec
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
        b.inputs['Sheen Roughness'].default_value = .4
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    m.diffuse_color = (*col, 1)
    return m


class NT:
    """short hand for node graphs"""

    def __init__(s, m):
        s.t = m.node_tree
        s.N, s.L = m.node_tree.nodes, m.node_tree.links
        s.b = s.N.get('Principled BSDF')

    def n(s, typ, **inp):
        x = s.N.new('ShaderNode' + typ)
        for k, v in inp.items():
            if k.startswith('_'):
                setattr(x, k[1:], v)
        return x

    def set(s, sock, v):
        if hasattr(v, 'is_output') or isinstance(v, bpy.types.NodeSocket):
            s.L.new(v, sock)
        else:
            sock.default_value = v

    def math(s, op, a, b=0., c=0., clamp=False):
        x = s.N.new('ShaderNodeMath')
        x.operation = op
        x.use_clamp = clamp
        s.set(x.inputs[0], a)
        s.set(x.inputs[1], b)
        s.set(x.inputs[2], c)
        return x.outputs[0]

    def ramp(s, v, a, b, lo=0., hi=1.):
        x = s.N.new('ShaderNodeMapRange')
        x.interpolation_type = 'SMOOTHSTEP'
        s.set(x.inputs[0], v)
        s.set(x.inputs[1], a)
        s.set(x.inputs[2], b)
        s.set(x.inputs[3], lo)
        s.set(x.inputs[4], hi)
        return x.outputs[0]

    def mix(s, f, a, b):
        x = s.N.new('ShaderNodeMix')
        x.data_type = 'RGBA'
        s.set(x.inputs['Factor'], f)
        for sock, v in ((x.inputs[6], a), (x.inputs[7], b)):
            s.set(sock, v if not isinstance(v, tuple) or len(v) == 4 else (*v, 1))
        return x.outputs[2]

    def noise(s, vec, scale, detail=3., rough=.5):
        x = s.N.new('ShaderNodeTexNoise')
        x.inputs['Scale'].default_value = scale
        x.inputs['Detail'].default_value = detail
        x.inputs['Roughness'].default_value = rough
        if vec is not None:
            s.L.new(vec, x.inputs['Vector'])
        return x.outputs[0]


def glass(name, tint=(.86, .92, .90), rough=0.0, ior=1.5, gain=1.0):
    """thin clear glass: tinted see-through plus fresnel reflection"""
    m = bpy.data.materials.new(name)
    if not m.node_tree:
        m.use_nodes = True
    g = NT(m)
    g.N.clear()
    out = g.n('OutputMaterial')
    tr = g.n('BsdfTransparent')
    tr.inputs[0].default_value = (*tint, 1)
    gl = g.n('BsdfAnisotropic')
    gl.inputs['Roughness'].default_value = rough
    gl.inputs['Color'].default_value = (1, 1, 1, 1)
    geo = g.n('NewGeometry')
    fr = g.n('Fresnel')
    ii = g.math('MULTIPLY_ADD', geo.outputs['Backfacing'], 1 / ior - ior, ior)
    g.L.new(ii, fr.inputs['IOR'])
    f = g.math('MULTIPLY', fr.outputs[0], gain, clamp=True)
    mx = g.n('MixShader')
    g.L.new(f, mx.inputs[0])
    g.L.new(tr.outputs[0], mx.inputs[1])
    g.L.new(gl.outputs[0], mx.inputs[2])
    g.L.new(mx.outputs[0], out.inputs[0])
    return m


def paint(name, col, words=(), word_img=None, word_col=(1, 1, 1), rough=.35, metal=0., coat=1., coat_rough=.012,
          worn=0., spec=.5, flake=0.):
    """Clearcoat paint.  words: list of (kind, centre_a, centre_b, width, height)
    kind 'side' uses (y,z), 'top' (x,y) read from the front, 'rear' (x,z)."""
    m = pbr(name, col, rough, metal, coat, coat_rough, spec)
    g = NT(m)
    tc = g.n('TexCoord')
    ob, nr = tc.outputs['Object'], tc.outputs['Normal']
    sp = g.n('SeparateXYZ')
    g.L.new(ob, sp.inputs[0])
    sn = g.n('SeparateXYZ')
    g.L.new(nr, sn.inputs[0])
    x, y, z = sp.outputs
    nx, ny, nz = sn.outputs
    base = (*col, 1)
    ro = rough
    cw = coat
    cr = coat_rough
    if flake:
        n = g.noise(ob, 900, 0)
        base = g.mix(g.math('MULTIPLY', g.ramp(n, .45, .75), flake), (*col, 1),
                     tuple(min(1, c * 2.2 + .02) for c in col))
    if worn:
        big = g.noise(ob, 1.7, 5, .6)
        fine = g.noise(ob, 26, 4, .65)
        dull = g.math('MULTIPLY', g.ramp(big, .47, .66), worn, clamp=True)
        up = g.ramp(nz, .55, .95)
        dull = g.math('ADD', dull, g.math('MULTIPLY', up, .35 * worn), clamp=True)
        base = g.mix(g.math('MULTIPLY', dull, .55), base, tuple(.82 * c + .06 for c in col))
        ro = g.math('MULTIPLY_ADD', dull, .25, rough)
        cr = g.math('MULTIPLY_ADD', dull, .30, coat_rough)
        cw = g.math('MULTIPLY_ADD', dull, -.55, coat)
    mask = None
    if words and word_img:
        img = image(word_img, True)
        for kind, a0, b0, w, h in words:
            if kind == 'side':
                u = g.math('MULTIPLY', y, g.math('SIGN', x))
                # shift centre: a0 is given in car y, sign flips with the side
                u = g.math('SUBTRACT', u, g.math('MULTIPLY', a0, g.math('SIGN', x)))
                v = g.math('SUBTRACT', z, b0)
                cond = g.math('GREATER_THAN', g.math('ABSOLUTE', nx), .55)
            elif kind == 'top':
                u = g.math('MULTIPLY', x, -1.)
                v = g.math('SUBTRACT', b0, y)
                cond = g.math('GREATER_THAN', nz, .55)
            elif kind == 'topr':  # read from behind
                u = g.math('MULTIPLY', x, 1.)
                v = g.math('SUBTRACT', y, b0)
                cond = g.math('GREATER_THAN', nz, .55)
            else:
                u = x
                v = g.math('SUBTRACT', z, b0)
                cond = g.math('LESS_THAN', ny, -.35)
            cb = g.n('CombineXYZ')
            g.L.new(g.math('MULTIPLY_ADD', u, 1 / w, .5), cb.inputs[0])
            g.L.new(g.math('MULTIPLY_ADD', v, 1 / h, .5), cb.inputs[1])
            it = g.n('TexImage')
            it.image = img
            it.extension = 'CLIP'
            g.L.new(cb.outputs[0], it.inputs[0])
            k = g.math('MULTIPLY', it.outputs[0], cond)
            mask = k if mask is None else g.math('MAXIMUM', mask, k)
        if worn:  # letters rub off a little
            mask = g.math('MULTIPLY', mask, g.ramp(g.noise(ob, 38, 5, .7), .30, .36))
        base = g.mix(mask, base, word_col)
        ro = g.math('ADD', ro, g.math('MULTIPLY', mask, .1))
        cr = g.math('ADD', cr, g.math('MULTIPLY', mask, .10))
        met = g.math('MULTIPLY_ADD', mask, -metal, metal)
        g.set(g.b.inputs['Metallic'], met)
    if worn:
        low = g.ramp(z, .62, .16)
        d = g.math('MULTIPLY', low, g.ramp(g.math('ADD', fine, g.math('MULTIPLY', low, .35)), .45, .85))
        d = g.math('MULTIPLY', d, .85 * min(1, worn * 1.4), clamp=True)
        base = g.mix(d, base, (.060, .042, .026))
        ro = g.math('MAXIMUM', ro, g.math('MULTIPLY', d, .9))
        cw = g.math('MULTIPLY', cw, g.math('SUBTRACT', 1., d))
        g.set(g.b.inputs['Coat Weight'], cw)
    g.set(g.b.inputs['Base Color'], base)
    g.set(g.b.inputs['Roughness'], ro)
    g.set(g.b.inputs['Coat Roughness'], cr)
    return m


def tex_emit(name, fn, strength=1.0, rough=.12, base=.25):
    """picture material: emission + a little diffuse, UV 0..1"""
    m = pbr(name, (0, 0, 0), rough, spec=.5)
    g = NT(m)
    it = g.n('TexImage')
    it.image = image(fn)
    it.name = 'picture'
    g.L.new(it.outputs[0], g.b.inputs['Emission Color'])
    g.b.inputs['Emission Strength'].default_value = strength
    g.L.new(g.mix(base, (0, 0, 0), it.outputs[0]), g.b.inputs['Base Color'])
    return m


def noise_rough(m, scale, lo, hi, bump=0., dist=.002):
    g = NT(m)
    tc = g.n('TexCoord')
    n = g.noise(tc.outputs['Object'], scale, 4, .6)
    g.L.new(g.ramp(n, .3, .7, lo, hi), g.b.inputs['Roughness'])
    if bump:
        bp = g.n('Bump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = dist
        g.L.new(n, bp.inputs['Height'])
        g.L.new(bp.outputs[0], g.b.inputs['Normal'])
    return m


def rim_two_tone(name, face, pocket, rough=.22):
    """machined faces, dark pockets, split by the direction of the surface"""
    m = pbr(name, face, rough, 1., .6, .05)
    g = NT(m)
    tc = g.n('TexCoord')
    sn = g.n('SeparateXYZ')
    g.L.new(tc.outputs['Normal'], sn.inputs[0])
    k = g.ramp(g.math('ABSOLUTE', sn.outputs[0]), .80, .88)
    g.L.new(g.mix(k, pocket, face), g.b.inputs['Base Color'])
    return m

# ---------------------------------------------------------------- simple objects


def quad(ctx, name, w, h, mat, loc, rot=(0, 0, 0), parent=None):
    """picture plane w x h in local XY facing local +Z, UV 0..1"""
    me = bpy.data.meshes.new(ctx.name + '_' + name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    me.materials.append(mat)
    ob = bpy.data.objects.new(ctx.name + '_' + name, me)
    ob.location = loc
    ob.rotation_euler = rot
    return ctx.link(ob, parent)


def numberplate(ctx, name, fn, loc, rot, w=.52, h=.11):
    """rot: euler that turns local +Z into the viewing side"""
    holder = pbr(ctx.name + '_' + name + '_frame', (.012, .012, .013), .45)
    a = M()
    box(a, (0, 0, -.006), (w + .022, h + .022, .010), 0, .004)
    f = ctx.obj(name + '_frame', a, [holder], loc=loc, rot=rot)
    m = pbr(ctx.name + '_' + name, (.8, .8, .8), .35, coat=.4)
    g = NT(m)
    it = g.n('TexImage')
    it.image = image(fn)
    g.L.new(it.outputs[0], g.b.inputs['Base Color'])
    quad(ctx, name, w, h, m, (0, 0, .0006), parent=f)
    return f

# ---------------------------------------------------------------- wheels


def tyre(acc, R, half, bead, n=72, mat=0):
    g = .0065
    w = half
    pr = [(bead - .006, w * .74), (bead, w * .80), (bead + .012, w * .90), (bead + (R - bead) * .42, w * .995),
          (bead + (R - bead) * .60, w), (R - .024, w * .955), (R - .010, w * .885), (R - .003, w * .80)]
    tread = [(R, w * .72)]
    for c in (.44, 0., -.44):
        c *= w
        gw = .0042
        tread += [(R, c + gw + .001), (R - g, c + gw - .0005), (R - g, c - gw + .0005), (R, c - gw - .001)]
    tread += [(R, -w * .72)]
    prof = pr + tread + [(r, -x) for r, x in pr[::-1]]
    lathe(acc, prof, n, mat=mat)


def rim_barrel(acc, Rr, half, mat=0, n=64):
    # outer lip -> inside -> back
    pr = [(Rr + .004, half * .80), (Rr + .006, half * .86), (Rr + .002, half * .885), (Rr - .006, half * .87),
          (Rr - .012, half * .78), (Rr - .018, half * .55), (Rr - .030, half * .2), (Rr - .034, -half * .5),
          (Rr - .016, -half * .82), (Rr + .004, -half * .86), (Rr + .006, -half * .74)]
    lathe(acc, pr, n, mat=mat)


def spoke_field(Rr, half, ns=5, pair=True, w0=.0125, w1=.0105, spread=(.013, .047), face=(.60, .80), thick=.014, hub=.062):
    def F(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        r = np.hypot(y, z)
        th = np.arctan2(z, y)
        k = 2 * math.pi / ns
        t = (th + k / 2) % k - k / 2
        a = r * np.cos(t)
        b = np.abs(r * np.sin(t))
        u = np.clip((r - .04) / (Rr - .04), 0, 1.2)
        f = half * (face[0] + (face[1] - face[0]) * u ** 1.4) - .012 * np.sin(np.clip(u, 0, 1) * math.pi)
        bl = (spread[0] + (spread[1] - spread[0]) * np.clip((a - .04) / (Rr - .04), 0, 1.3)) if pair else 0 * a
        wd = w0 + (w1 - w0) * np.clip(u, 0, 1)
        d1 = np.abs(b - bl) - wd
        d2 = np.abs(x - (f - thick)) - thick
        q = np.stack([d1 + .005, d2 + .005], 1)
        sp = np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - .005
        sp = smax(sp, r - (Rr - .004), .004)
        hb = smax(r - hub, np.abs(x - (half * face[0] - .020)) - .022, .012)
        s = smin(sp, hb, .022)
        ring = smax(np.abs(r - (Rr - .010)) - .007, np.abs(x - half * .74) - .012, .006)
        return smin(s, ring, .016)
    return F


def twin_spokes(Rr, half, ns=5, w0=.0165, w1=.0155, spread=(.020, .058), face=(.52, .84), hub=.064, mats=(2, 1)):
    """crisp machined twin spokes, lofted"""
    def make(acc):
        r = np.array([.030, .055, .085, .125, .165, .200, .225, .243, Rr - .008])
        u = np.clip((r - .04) / (Rr - .05), 0, 1)
        f = half * (face[0] + (face[1] - face[0]) * u ** 1.5) - .010 * np.sin(u * math.pi)
        w = w0 + (w1 - w0) * u + .010 * np.clip((r - .215) / .035, 0, 1) ** 2 + .006 * np.clip((.075 - r) / .03, 0, 1)
        d = .030 + .010 * (1 - u)
        b0 = spread[0] + (spread[1] - spread[0]) * u ** .9
        for i in range(ns):
            for s in (-1, 1):
                an = 2 * math.pi * (i + .25) / ns
                er = np.array([0, math.cos(an), math.sin(an)])
                et = np.array([0, -math.sin(an), math.cos(an)])
                rings = []
                for k in range(len(r)):
                    c = 0.0028
                    sec = [(-w[k] * 1.15, f[k] - d[k]), (-w[k], f[k] - c * 1.6), (-w[k] + c, f[k]), (w[k] - c, f[k]),
                           (w[k], f[k] - c * 1.6), (w[k] * 1.15, f[k] - d[k])]
                    rings.append([er * r[k] + et * (s * b0[k] + q) + np.array([x, 0, 0]) for q, x in sec])
                m = len(sec)
                v = np.array(rings).reshape(-1, 3)
                q, mt = [], []
                for k in range(len(r) - 1):
                    for j in range(m):
                        j2 = (j + 1) % m
                        q.append((k * m + j, (k + 1) * m + j, (k + 1) * m + j2, k * m + j2))
                        mt.append(mats[0] if j == 2 else mats[1])
                a, bb, cc = v[q[2][0]], v[q[2][1]], v[q[2][2]]
                if np.cross(bb - a, cc - a)[0] < 0:
                    q = [t[::-1] for t in q]
                acc.add(v, q, mt)
        x = half * face[0]
        lathe(acc, [(hub, x - .040), (hub, x - .004), (hub - .003, x - .0005), (.034, x + .0015), (0, x + .0015)], 40, mat=mats[1])
        lathe(acc, [(Rr - .026, half * .70), (Rr - .022, half * .845), (Rr - .012, half * .872), (Rr - .006, half * .87)], 64, mat=mats[0])
    make.loft = True
    return make


def wheel(ctx, name, mats, R, half, Rr, spokes=None, n=72, face_out=1, mesh=None, extra=None, step=.0115):
    """returns the mesh; x axis is the axle, outside = face_out"""
    acc = M()
    tyre(acc, R, half, Rr + .001, n, 0)
    rim_barrel(acc, Rr, half, 1)
    if callable(spokes) and getattr(spokes, 'loft', False):
        spokes(acc)
    elif spokes:
        implicit(acc, spokes, (-.01, -Rr - .01, -Rr - .01), (half * 1.05, Rr + .01, Rr + .01), step, 2, relax=2)
    # brake disc
    lathe(acc, [(.075, -.012), (.165, -.012), (.168, -.016), (.168, -.034), (.165, -.038), (.075, -.038)], 40, mat=3)
    if extra:
        extra(acc)
    if face_out < 0:
        b = M()
        v, f, m, nn = acc.data()
        s = np.array([-1, 1, 1.])
        b.add(v * s, [q[::-1] for q in f], m, nn * s)
        acc = b
    v, f, m, nn = acc.data()
    return make_mesh(ctx.name + '_' + name, v, f, mats, m, nn, 40)


def put_wheels(ctx, S, meshes):
    """meshes: dict FL,FR,RL,RR -> mesh"""
    for k, me in meshes.items():
        ob = bpy.data.objects.new(f'{ctx.name}_wheel_{k}', me)
        ob.location = ((-1 if k[1] == 'L' else 1) * S.track, S.yf if k[0] == 'F' else S.yr, S.R)
        ctx.link(ob)

# ---------------------------------------------------------------- seats


def seat_field(w=.255, back_h=.62, back_w=.25, recline=20, bolster=.045, head=True, thick=.085, cush=.27, headw=.135, headz=.115):
    ca, sa = math.cos(math.radians(recline)), math.sin(math.radians(recline))

    def F(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        # cushion
        zz = z - bolster * .75 * sstep(.13, .235, x) - .03 * sstep(.15, .45, y)
        c = sd_box(np.stack([x, y, zz], 1), (0, .19, -.115), (w, cush, thick * .95), .055)
        # back, local axes: h up along the back, t forward
        h = (z + .06) * ca - (y + .085) * sa
        t = (z + .06) * sa + (y + .085) * ca
        tp = 1 - .20 * np.clip((h - .25) / .45, 0, 1) ** 1.5
        tt = t - bolster * sstep(.125, .22, x / tp) * (1 - .75 * sstep(.42, .62, h)) + .018 * np.sin(np.clip(h / .6, 0, 1) * math.pi)
        b = sd_box(np.stack([x / tp, tt, h], 1), (0, -.02, back_h * .5), (back_w, thick * .80, back_h * .5 + .04), .050) * .93
        s = smin(c, b, .02)
        if head:
            hd = sd_box(np.stack([x, t - .012 - .10 * np.maximum(h - back_h, 0), h], 1), (0, 0, back_h + headz + .055),
                        (headw, .048, headz * .92), .042)
            s = np.minimum(s, hd)
        return s

    def back(h, x, t):  # helper: point on the backrest frame in seat coordinates
        z = h * ca + t * sa * 1.0 - .06
        y = -h * sa + t * ca - .085
        return (x, y, z)
    F.back = back
    F.back_h = back_h
    return F


def seat(acc, F, mats=(0, 1, 2), T=None, step=.022, seams=True, posts=True, w=.255, insert=None, seam_mat=1):
    """leather + seams + metal posts"""
    a = M()
    H = F.back_h
    def mf(c):
        m = np.full(len(c), mats[0])
        if insert is not None:
            x = np.abs(c[:, 0])
            m[(x < .148)] = insert
        return m
    implicit(a, F, (-.36, -.62, -.24), (.36, .56, H + .32), step, mats[0], relax=2, matfn=None)
    fr_c = Frame((0, 0, .6), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0, .9)
    if seams:
        # cushion seams
        r = .0035
        pr = circ(r, 6)
        for sx in (-1, 1):
            pth = smooth_path([(sx * .150, .02), (sx * .150, .2), (sx * .148, .40), (sx * .142, .455)], .03)
            sweep(a, F, fr_c, pth, pr, mat=seam_mat)
        sweep(a, F, fr_c, resample(np.array([(-.150, .20), (.150, .20)]), .03, False), pr, mat=seam_mat)
        # back seams, shot from the front along -y
        fr_b = Frame((0, .5, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0, 1.0)
        z0, z1 = .10, F.back(H * .93, 0, 0)[2]
        for sx in (-1, 1):
            pth = smooth_path([(sx * .150, z0), (sx * .150, .25), (sx * .140, z1 - .08), (sx * .128, z1)], .03)
            sweep(a, F, fr_b, pth, pr, mat=seam_mat)
        for zz in (z0 + (z1 - z0) * .42, z0 + (z1 - z0) * .80):
            sweep(a, F, fr_b, resample(np.array([(-.147, zz), (.147, zz)]), .03, False), pr, mat=seam_mat)
    if posts:
        for sx in (-1, 1):
            pipe(a, [F.back(H - .04, sx * .055, 0), F.back(H + .09, sx * .055, .01)], .0065, 8, mat=mats[2])
    acc.merge(a, T)

# ---------------------------------------------------------------- steering wheel


def steering_wheel(ctx, name, mats, R, loc, tilt, style='modern', parent=None):
    """origin at the hub, axis = local Z pointing to the driver"""
    a = M()
    t = np.linspace(0, 2 * math.pi, 56, endpoint=False)
    rr = .0165
    P = np.stack([R * np.cos(t), R * np.sin(t), 0 * t], 1)
    nrm = np.stack([np.cos(t), np.sin(t), 0 * t], 1)
    up = np.tile([0, 0, 1.], (len(t), 1))
    tube(a, P, nrm, up, circ(rr, 12), True, 0)
    # hub pad
    if style == 'modern':
        F = lambda p: sd_box(np.stack([p[:, 0], p[:, 1] + .10 * p[:, 0] ** 2 * 2, p[:, 2]], 1), (0, -.005, -.012),
                             (.082, .052, .024), .022)
        implicit(a, F, (-.1, -.08, -.05), (.1, .08, .03), .011, 0)
        for s in (-1, 1):
            pts = [(s * .06, 0, -.022), (s * .11, .002, -.016), (s * (R - .008), .004, -.002)]
            loft(a, [[(x + 0 * u, y + u * .020, z + v * .008) for u, v in ((-1, -1), (1, -1), (1.05, .4), (.8, 1), (-.8, 1), (-1.05, .4))] for x, y, z in pts], 1)
            box(a, (s * .118, .003, -.006), (.045, .020, .006), 2, .003)
        pts = [(0, -.045, -.024), (0, -.10, -.016), (0, -(R - .008), -.002)]
        loft(a, [[(x + u * .024, y, z + v * .008) for u, v in ((1, -1), (-1, -1), (-1.05, .4), (-.8, 1), (.8, 1), (1.05, .4))] for x, y, z in pts], 1)
    else:
        F = lambda p: smax(sd_box(p, (0, -.012, -.010), (.095, .068, .030), .030), np.hypot(p[:, 0], p[:, 1] + .012) - .098, .02)
        implicit(a, F, (-.12, -.1, -.05), (.12, .08, .035), .012, 0)
        for ang in (8, 172, 236, 304):
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            rings = []
            for d, w in ((.06, .024), (.12, .017), (R - .006, .019)):
                zc = -.022 + .020 * (d / R) ** 2
                rings.append([(c * d - s * u * w, s * d + c * u * w, zc + v * .008) for u, v in ((-1, -1), (1, -1), (1.05, .4), (.8, 1), (-.8, 1), (-1.05, .4))])
            loft(a, rings, 0)
        lathe(a, [(0, .0215), (.016, .0215), (.018, .0195), (.018, .015)], 20, 'z', 1, T=Matrix.Translation((0, -.012, 0)))
    ob = ctx.obj(name, a, mats, 40, parent, loc, (math.radians(tilt), 0, 0))
    # column (static)
    b = M()
    d = Euler((math.radians(tilt), 0, 0)).to_matrix() @ Vector((0, 0, 1))
    L = Vector(loc)
    q = d.to_track_quat('X', 'Z').to_matrix().to_4x4()
    T = Matrix.Translation(L - d * .03) @ q
    lathe(b, [(0, -.0), (.040, -.0), (.046, -.01), (.050, -.08), (.060, -.26), (0, -.26)], 24, mat=0, T=T)
    # stalks
    for s in (-1, 1):
        c = L - d * .055
        pipe(b, [c + Vector((s * .04, 0, 0)), c + Vector((s * .10, .004, .006)), c + Vector((s * .175, -.004, .018))],
             np.linspace(.0085, .006, 3), 8, mat=0)
    ctx.obj(name + '_column', b, mats, 40, parent)
    return ob


def fit_orient(acc):
    """make a closed cutter point outwards"""
    v, f, m, n = acc.data()
    vol = 0
    for q in f:
        a = v[q[0]]
        for i in range(1, len(q) - 1):
            vol += np.dot(a, np.cross(v[q[i]], v[q[i + 1]]))
    if vol < 0:
        acc.f = [q[::-1] for q in f]
    return acc


def cutter(fn, *a, mirror=False, **k):
    c = M()
    fn(c, *a, **k)
    fit_orient(c)
    if mirror:
        c.mirror()
    return c

# ---------------------------------------------------------------- small helpers for trims and interiors


def sd_poly(poly, Q, r=0.0):
    """signed distance to a 2D polygon, corners rounded by r"""
    P = np.asarray(poly, float)
    d = dist2(P, Q)
    return np.where(inside2(P, Q), -d, d) - r


def euler_to(z, up=(0, 0, 1)):
    """rotation matrix whose local Z points along z and local Y close to up"""
    z = unit(V2(z))
    x = unit(np.cross(V2(up), z))
    y = np.cross(z, x)
    return Matrix(np.stack([x, y, z], 1).tolist())


def T_at(loc, R=None):
    m = (R.to_4x4() if R is not None else Matrix.Identity(4))
    return Matrix.Translation(Vector([float(i) for i in loc])) @ m


def projector(acc, P, d, r=.026, mats=(0, 1), depth=.05):
    """lamp module at P looking along d: ring + lens dome.  mats: ring, lens"""
    T = T_at(P, euler_to(d))
    lathe(acc, [(r * .86, -.004), (r * .92, .004), (r, .004), (r * 1.05, -.002), (r * 1.05, -depth), (0, -depth)], 28, 'z', mats[0], T)
    lathe(acc, [(0, .008), (r * .30, .0072), (r * .58, .0045), (r * .78, .0005), (r * .87, -.004)], 28, 'z', mats[1], T)


def mirror_housing(ctx, name, sx, mount, centre, half, mats, arm_z=0., arm_r=(.045, .016)):
    """door mirror; origin = mounting point.  mats: shell, lower/arm, mirror glass"""
    m = V2(mount)
    c = (V2(centre) - m) * [1, 1, 1]
    hx, hy, hz = half

    def H(p):
        q = p - c
        e = (np.abs(q[:, 0] / hx) ** 2.6 + np.abs(q[:, 1] / hy) ** 2.2 + np.abs(q[:, 2] / hz) ** 2.6) ** (1 / 2.4) - 1
        d = e * min(half) * .95
        return smax(d, -(q[:, 1] + hy * .30), .014)

    def A(p):
        # arm: flattened capsule from the door to the housing
        a, b = np.zeros(3) + [-.02 * 0, 0, 0], c + [-hx * .55, 0, -hz * .55 + arm_z]
        ab = b - a
        t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
        q = p - a - t[:, None] * ab
        return np.sqrt((q[:, 1] / arm_r[0]) ** 2 + (q[:, 0] ** 2 + q[:, 2] ** 2) / arm_r[1] ** 2) * arm_r[1] - arm_r[1]
    G = lambda p: smin(H(p), A(p), .02)
    acc = M()

    def mf(q):
        w = np.zeros(len(q), int)
        w[(A(q) < H(q) - .001) | (q[:, 2] < c[2] - hz * .62)] = 1
        return w
    lo = np.minimum(c - V2(half), -.05) - .02
    hi = np.maximum(c + V2(half), .05) + .02
    implicit(acc, G, lo, hi, .0125, 0, 2, mf)
    # glass inset, faces back
    n = 28
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ex = lambda s: np.stack([c[0] + s * hx * .90 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .72,
                             np.full(n, c[1] - hy * .30 - .0022), c[2] + s * hz * .86 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .72], 1)
    v = np.concatenate([ex(1), ex(.93)])
    acc.add(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 1)
    acc.add(ex(.93) - [0, .0004, 0], [list(range(n))], 2)
    if sx < 0:
        b = M()
        v, f, mm, nn = acc.data()
        s = np.array([-1, 1, 1.])
        b.add(v * s, [k[::-1] for k in f], mm, nn * s)
        acc = b
    # make sure the glass faces backwards
    return ctx.obj(name, acc, mats, 40, loc=(sx * mount[0], mount[1], mount[2]))


def wiper(acc, F, fr, a, b, pivot, mat=0):
    """a,b: blade ends in frame coordinates, pivot: arm base"""
    a, b, pivot = V2(a), V2(b), V2(pivot)
    path = np.linspace(a, b, 18)
    sweep(acc, F, fr, path, [(-.004, .001), (.004, .001), (.0055, .012), (0, .018), (-.0055, .012)], mat=mat)
    mid = (a + b) / 2
    path = np.linspace(pivot, mid, 14)
    P = fr.hit(F, path)
    n = normals_of(F, P)
    pipe(acc, P + n * np.linspace(.012, .022, 14)[:, None], np.linspace(.010, .005, 14), 8, mat=mat)


def cam_empty(ctx, name, eye, look):
    d = Vector(look) - Vector(eye)
    e = ctx.empty(name, eye, d.to_track_quat('-Z', 'Y').to_euler(), .08)
    e.empty_display_type = 'CONE'
    return e


def curve_rows(lo, hi, n):
    return np.linspace(lo, hi, n)


def arch_lips(acc, F, S, gap, mat=0, z0=.215, r=.0042):
    """rolled edge around the wheel openings (left side; mirror afterwards)"""
    fr = side(-1)
    for y in (S.yf, S.yr):
        R = S.R + gap + .001
        a0 = math.asin(max(-1, (z0 - S.R) / R))
        t = np.linspace(a0, math.pi - a0, 56)
        path = np.stack([y + R * np.cos(t), S.R + R * np.sin(t)], 1)
        prof = [(-r, -.014), (r, -.014), (r, r * .1), (r * .7, r * .75), (0, r), (-r * .7, r * .75), (-r, r * .1)]
        sweep(acc, F, fr, path, prof, mat=mat)


def holed_disc(acc, R, holes, xf, th, mats=(0, 1), step=.012, n=64):
    """disc in the y/z plane with holes, front face at x=xf(r), wall depth th"""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    P = np.stack([R * np.cos(t), R * np.sin(t)], 1)
    V, f = cdt(P, step, holes)
    r = np.hypot(V[:, 0], V[:, 1])
    x = xf(r)
    e = 1e-4
    sl = (xf(r + e) - xf(r - e)) / (2 * e)
    dr = V / np.maximum(r, 1e-6)[:, None]
    n_ = unit(np.stack([np.ones(len(V)), -sl * dr[:, 0], -sl * dr[:, 1]], 1))
    acc.add(np.c_[x, V], f, mats[0], n_)
    for H in list(holes) + [P[::-1]]:
        H = ccw(np.asarray(H))
        if H is not None:
            k = len(H)
            rr = np.hypot(H[:, 0], H[:, 1])
            a = np.c_[xf(rr), H]
            b = np.c_[xf(rr) - th, H]
            q = [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)]
            acc.add(np.concatenate([a, b]), q, mats[1])


def oval(cx, cy, rx, ry, ang=0., n=18):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    p = np.stack([rx * np.cos(t), ry * np.sin(t)], 1)
    c, s = math.cos(ang), math.sin(ang)
    return p @ np.array([[c, s], [-s, c]]) + [cx, cy]


def knob(acc, T, r=.012, h=.012, mats=(0, 1)):
    lathe(acc, [(0, h), (r * .85, h), (r * .95, h * .85), (r, 0)], 20, 'z', mats[0], T)
    box_T(acc, T, (0, r * .55, h + .0004), (.0016, r * .7, .0012), mats[1])


def box_T(acc, T, c, s, mat=0, bevel=0., seg=2):
    a = M()
    box(a, c, s, mat, bevel, seg=seg)
    acc.merge(a, T)


def vent(acc, T, w, h, mats=(0, 1), n=4):
    """air vent: frame, dark throat, slats"""
    box_T(acc, T, (0, 0, -.004), (w, h, .012), mats[0], .003)
    box_T(acc, T, (0, 0, .0022), (w * .88, h * .78, .0012), mats[1])
    for i in range(n):
        v = (i + .5) / n - .5
        box_T(acc, T, (0, v * h * .78, .004), (w * .88, .0022, .006), mats[0])
    box_T(acc, T, (0, 0, .006), (.005, h * .5, .006), mats[0])
