import math, os, sys
import numpy as np
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carkit import *
from parts import *


class UberShape:
    """Electric fastback saloon: 4.78 x 1.86 x 1.44 m, wheelbase 2.92"""
    yf, yr = 1.53, -1.39      # axles
    R = 0.348                 # wheel radius
    track = 0.772             # wheel centre x

    def __init__(s):
        s.P = Curve1([(-2.6, .80), (-2.39, .835), (-1.95, .895), (-1.4, .925), (-.8, .922), (0, .918), (.8, .92),
                      (1.5, .924), (1.85, .914), (2.1, .895), (2.39, .86), (2.6, .82)], .10)
        # section inset over (z - shoulder line)
        s.S = Curve1([(-.70, .13), (-.62, .070), (-.52, .040), (-.40, .030), (-.28, .018), (-.14, .004), (-.03, .0),
                      (.0, .001), (.03, .007), (.09, .027), (.15, .055), (.24, .12), (.4, .28)], .010)
        s.Zs = Curve1([(-2.4, .860), (-1.4, .835), (0, .79), (1.4, .765), (2.0, .72), (2.4, .64)], .12)
        s.H = Curve1([(-2.6, 1.03), (-2.39, 1.055), (-2.30, 1.062), (-2.0, 1.062), (-1.6, 1.045), (-1.0, 1.01), (0, .985),
                      (1.0, .985), (1.25, .972), (1.5, .945), (1.8, .892), (2.05, .830), (2.25, .752), (2.39, .672),
                      (2.6, .52)], .05)
        s.Yf = Curve1([(.05, 2.18), (.16, 2.27), (.25, 2.345), (.36, 2.375), (.48, 2.385), (.58, 2.392), (.66, 2.385),
                       (.74, 2.355), (.84, 2.29), (1.0, 2.10)], .025)
        s.Yr = Curve1([(.05, -2.10), (.18, -2.20), (.30, -2.30), (.42, -2.365), (.55, -2.385), (.66, -2.375), (.78, -2.350),
                       (.88, -2.335), (.96, -2.338), (1.04, -2.365), (1.10, -2.385), (1.2, -2.40)], .022)
        s.R0 = Curve1([(1.6, .77), (1.35, .905), (1.22, .975), (1.0, 1.098), (.8, 1.205), (.6, 1.297), (.4, 1.368),
                       (.2, 1.412), (0, 1.434), (-.2, 1.442), (-.4, 1.441), (-.7, 1.424), (-1.0, 1.383), (-1.3, 1.318),
                       (-1.6, 1.234), (-1.9, 1.137), (-2.1, 1.066), (-2.3, .985), (-2.6, .84)], .07)
        s.B = Curve1([(1.6, .77), (1.3, .795), (.9, .822), (.4, .836), (-.2, .838), (-.8, .826), (-1.3, .785), (-1.8, .70),
                      (-2.2, .60), (-2.6, .50)], .12)
        s.T = Curve1([(.7, -.02), (.90, 0), (.97, .008), (1.05, .032), (1.15, .080), (1.25, .140), (1.35, .210),
                      (1.45, .29), (1.6, .43)], .02)

    def low(s, p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        zs = s.Zs(y)
        w = s.P(y) - s.S(z - zs)
        rf = np.hypot(y - s.yf, z - s.R)
        rr = np.hypot(y - s.yr, z - s.R)
        w = w + .010 * bump(rf, .40, .055) + .012 * bump(rr, .40, .06)
        w = w + .012 * np.exp(-((y - s.yr) / .55) ** 2 - ((z - .86) / .16) ** 2)
        # scallop low in the doors
        mid = sstep(1.05, .75, y) * sstep(-.90, -.60, y)
        w = w - .012 * mid * bump(z, .40, .085) + .008 * mid * bump(z, .235, .05)
        side = x - w
        crown = .055 * (x / .8) ** 2 + .05 * sstep(.62, .95, x)
        fend = .022 * bump(x, .70, .14) * sstep(.95, 1.3, y) * sstep(2.35, 1.9, y)
        h = s.H(y) - crown + fend
        # shallow valley lines on the bonnet
        h = h - .006 * bump(x, .40, .10) * sstep(1.1, 1.4, y) * sstep(2.3, 1.9, y)
        top = (z - h) / np.sqrt(1 + s.H.d(y) ** 2)
        yf = s.Yf(z) - .13 * x ** 2 - .42 * np.maximum(x - .45, 0) ** 2
        front = (y - yf) * .96
        yr = s.Yr(z) + .10 * x ** 2 + .26 * np.maximum(x - .5, 0) ** 2 * 1.4
        rear = (yr - y) * .97
        zb = .155 + .05 * sstep(1.7, 2.4, y) + .07 * sstep(-1.7, -2.4, y)
        bot = zb - z
        kc = .13
        a = smax(side, top, .10)
        a = smax(a, front, .17)
        a = smax(a, rear, .16)
        return smax(a, bot, .06)

    def green(s, p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        side = (x - (s.B(y) - s.T(z))) * .92
        cr = .055 + .075 * sstep(.2, 1.0, y) + .03 * sstep(-.8, -1.6, y)
        top = (z - (s.R0(y) - cr * (x / .6) ** 2)) / np.sqrt(1 + s.R0.d(y) ** 2)
        a = smax(side, top, .12)
        a = smax(a, -2.18 - y, .04)
        return smax(a, .7 - z, .02)

    def F(s, p):
        y = p[:, 1]
        k = .022 + .10 * sstep(-1.0, -1.7, y)
        return smin(s.low(p), s.green(p), k)

    def warp(s, G):
        G = G.copy()
        z = G[:, 2]
        d = s.Zs(G[:, 1]) - .79
        G[:, 2] = z + d * np.interp(z, [.0, .35, .79, 1.0, 1.5], [0, .2, 1, .6, 0])
        return G

    def mesh(s, step=.04):
        xs = sym(1.02, step, [(.90, .05, step * .7)])
        ys = spacing(-2.5, 2.5, step, [(2.36, .06, step * .5), (-2.36, .06, step * .5)])
        zs = spacing(.06, 1.52, step * .85, [(.79, .03, step * .3), (.985, .03, step * .5)])
        return surface_nets(s.F, xs, ys, zs, s.warp, relax=1)


class MiniShape:
    """Old compact family van: 4.32 x 1.74 x 1.66 m, wheelbase 2.69"""
    yf, yr = 1.29, -1.405
    R = 0.316
    track = 0.742

    def __init__(s):
        s.P = Curve1([(-2.4, .80), (-2.16, .815), (-1.9, .845), (-1.4, .866), (-.6, .87), (.4, .87), (1.0, .868), (1.4, .862),
                      (1.75, .85), (2.0, .825), (2.16, .80), (2.4, .74)], .09)
        s.S = Curve1([(-.75, .15), (-.66, .075), (-.56, .040), (-.44, .026), (-.30, .012), (-.12, .001), (0, .0), (.03, .004),
                      (.08, .014), (.16, .036), (.24, .066), (.32, .11), (.45, .22)], .011)
        s.Zs = Curve1([(-2.2, .845), (-1.0, .83), (0, .815), (1.3, .79), (1.9, .74), (2.2, .68)], .12)
        s.H = Curve1([(-2.4, .99), (-2.1, 1.00), (-1, 1.00), (.6, .99), (1.0, .998), (1.25, .985), (1.5, .945), (1.75, .888),
                      (1.95, .825), (2.05, .782), (2.16, .72), (2.4, .55)], .045)
        s.Yf = Curve1([(.05, 2.02), (.17, 2.09), (.26, 2.135), (.38, 2.155), (.50, 2.160), (.575, 2.150), (.615, 2.118),
                       (.66, 2.095), (.74, 2.065), (.82, 2.01), (1.0, 1.82)], .014)
        s.Yr = Curve1([(.05, -2.02), (.20, -2.09), (.28, -2.135), (.40, -2.155), (.52, -2.158), (.585, -2.150), (.625, -2.115),
                       (.70, -2.105), (.85, -2.095), (1.0, -2.078), (1.2, -2.035), (1.4, -1.975), (1.6, -1.90), (1.7, -1.85)], .014)
        s.R0 = Curve1([(1.7, .72), (1.45, .885), (1.25, 1.018), (1.05, 1.150), (.85, 1.278), (.65, 1.398), (.45, 1.500),
                       (.25, 1.575), (.05, 1.615), (-.2, 1.636), (-.5, 1.644), (-.9, 1.636), (-1.3, 1.615), (-1.7, 1.580),
                       (-1.95, 1.548), (-2.2, 1.50)], .06)
        s.B = Curve1([(1.7, .72), (1.3, .765), (.9, .795), (.4, .815), (-.3, .822), (-1.0, .818), (-1.6, .800), (-2.0, .78),
                      (-2.4, .75)], .10)
        s.T = Curve1([(.7, -.03), (.90, 0), (.98, .006), (1.1, .026), (1.25, .062), (1.40, .110), (1.52, .165), (1.62, .23),
                      (1.8, .38)], .02)

    def low(s, p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        zs = s.Zs(y)
        w = s.P(y) - s.S(z - zs)
        rf = np.hypot(y - s.yf, z - s.R)
        rr = np.hypot(y - s.yr, z - s.R)
        w = w + .013 * bump(rf, .365, .045) + .013 * bump(rr, .365, .045)
        mid = sstep(.95, .70, y) * sstep(-1.0, -.72, y)
        w = w - .010 * mid * bump(z, .42, .09) + .006 * mid * bump(z, .24, .05)
        # bumpers stand slightly proud of the wings
        bz = sstep(.60, .57, z)
        ends = np.maximum(sstep(1.66, 1.72, y), sstep(-1.78, -1.84, y))
        w = w + .010 * bz * ends
        side = x - w
        crown = .045 * (x / .8) ** 2 + .05 * sstep(.62, .92, x)
        dome = .016 * sstep(.46, .34, x) * sstep(1.05, 1.35, y)
        top = (z - (s.H(y) - crown + dome)) / np.sqrt(1 + s.H.d(y) ** 2)
        yf = s.Yf(z) - .12 * x ** 2 - .45 * np.maximum(x - .48, 0) ** 2
        front = (y - yf) * .97
        yr = s.Yr(z) + .05 * x ** 2 + .30 * np.maximum(x - .5, 0) ** 2
        rear = (yr - y) * .97
        zb = .165 + .04 * sstep(1.6, 2.2, y) + .05 * sstep(-1.7, -2.2, y)
        a = smax(side, top, .09)
        a = smax(a, front, .13)
        a = smax(a, rear, .11)
        return smax(a, zb - z, .05)

    def green(s, p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        side = (x - (s.B(y) - s.T(z))) * .95
        cr = .045 + .075 * sstep(.2, .9, y)
        top = (z - (s.R0(y) - cr * (x / .6) ** 2)) / np.sqrt(1 + s.R0.d(y) ** 2)
        yr = s.Yr(z) + .05 * x ** 2 + .30 * np.maximum(x - .5, 0) ** 2
        a = smax(side, top, .10)
        a = smax(a, (yr - y) * .97, .09)
        return smax(a, .7 - z, .02)

    def F(s, p):
        y = p[:, 1]
        k = .018 + .035 * sstep(-1.5, -1.9, y)
        return smin(s.low(p), s.green(p), k)

    def warp(s, G):
        G = G.copy()
        z = G[:, 2]
        d = s.Zs(G[:, 1]) - .815
        G[:, 2] = z + d * np.interp(z, [.0, .6, .815, 1.0, 1.7], [0, .1, 1, .5, 0])
        return G

    def mesh(s, step=.04):
        xs = sym(.98, step, [(.85, .05, step * .7)])
        ys = spacing(-2.28, 2.28, step, [(2.12, .07, step * .4), (-2.12, .07, step * .4)])
        zs = spacing(.06, 1.74, step * .85, [(.595, .04, step * .3), (.815, .03, step * .35), (1.0, .03, step * .5)])
        return surface_nets(s.F, xs, ys, zs, s.warp, relax=1)


# ================================================================ shared body builder

PAINT, GAP, GLOSS, PLASTIC, LINER, CARD, CARPET, POCKET, CHROME, PAINT2 = range(10)


def L2(sx=-1):
    return side(sx)


def pts2(fr, P):
    return fr.flat(np.asarray(P, float))


class Body:
    """hull -> cuts -> normals, plus helpers for panels that follow the skin"""

    def __init__(s, ctx, S, mats, step=.034):
        s.ctx, s.S, s.mats, s.F = ctx, S, mats, S.F
        P, Q = S.mesh(step)
        me = bpy.data.meshes.new('hull')
        me.from_pydata(P.tolist(), [], Q.tolist())
        for m in mats:
            me.materials.append(m)
        s.ob = bpy.data.objects.new(ctx.name + '_body', me)
        bpy.context.scene.collection.objects.link(s.ob)
        s.cuts = []
        s.log = []

    def cut(s, acc):
        s.cuts.append((acc, s.mats))

    def cavity(s, C, lo, hi, step, matfn):
        ax = [np.linspace(lo[i], hi[i], int((hi[i] - lo[i]) / step) + 1) for i in range(3)]
        P, Q = surface_nets(C, *ax, relax=2)
        a = M()
        a.add(P, Q, list(matfn(P[Q].mean(1), normals_of(C, P[Q].mean(1)))))
        s.C = C
        s.cut(a)

    def wells(s, gap=.045, x0=.53, yz=None):
        S = s.S
        for y in (S.yf, S.yr):
            c = cutter(lathe, [(0, x0), (S.R + gap - .03, x0), (S.R + gap, x0 + .03), (S.R + gap, 1.3), (0, 1.3)], 72, mat=PLASTIC,
                       T=Matrix.Translation((0, y, S.R)), mirror=True)
            s.cut(c)

    def opening(s, fr, poly, mirror=False, mat=GLOSS, out=.03, inn=.09, step=.06, **k):
        s.cut(cutter(prism, s.F, fr, poly, out, inn, step, mat, mirror=mirror, **k))

    def gap(s, fr, path, mirror=False, **k):
        s.cut(cutter(groove, s.F, fr, path, mat_ch=k.pop('mat_ch', PAINT), mat_deep=GAP, mirror=mirror, **k))

    def finish(s, classify=None):
        boolean(s.ob, s.cuts, log=s.log)
        tidy(s.ob)
        surf = [(s.F, 1)]
        if hasattr(s, 'C'):
            surf.append((s.C, -1))
        on = shade_from(s.ob, surf)
        if classify is not None:
            me = s.ob.data
            c, n = face_centers(me)
            m = get_mats(me)
            set_mats(me, classify(c, n, m, on))
        bpy.context.scene.collection.objects.unlink(s.ob)
        s.ctx.link(s.ob)
        s.ob.data.name = s.ob.name
        return s.ob


def win_poly(top, bottom, r=.02):
    return ccw(np.concatenate([top, bottom[::-1]]))


def clip_y(path, y0, y1):
    """part of a y-monotone path between y0 and y1 (y0<y1), ends interpolated"""
    p = path[np.argsort(path[:, 0])]
    z = lambda y: np.interp(y, p[:, 0], p[:, 1])
    q = p[(p[:, 0] > y0) & (p[:, 0] < y1)]
    return np.concatenate([[[y0, z(y0)]], q, [[y1, z(y1)]]])


# ================================================================ UBER

def uber_materials():
    d = {}
    d['paint'] = paint('uber_paint', (.0035, .0036, .0042),
                       words=[('side', -.02, .545, 1.62, .4555), ('top', 0, 1.76, 1.02, .287), ('rear', 0, .722, .60, .1688)],
                       word_img='word_uber.png', word_col=(.86, .86, .86), rough=.3)
    d['gap'] = pbr('uber_gap', (.004, .004, .004), .8, spec=.1)
    d['gloss'] = pbr('uber_gloss_black', (.006, .006, .007), .08, coat=.5)
    d['plastic'] = noise_rough(pbr('uber_plastic', (.014, .014, .015), .55), 60, .45, .7)
    d['liner'] = pbr('uber_headliner', (.42, .40, .37), .9, sheen=.2)
    d['card'] = pbr('uber_doorcard', (.55, .52, .47), .55)
    d['carpet'] = pbr('uber_carpet', (.03, .03, .032), .95)
    d['pocket'] = pbr('uber_lampbowl', (.012, .012, .014), .28)
    d['chrome'] = pbr('uber_satin', (.55, .56, .58), .22, 1.)
    return d


def build_uber():
    ctx = Ctx('uber')
    S = UberShape()
    D = uber_materials()
    mats = [D[k] for k in ('paint', 'gap', 'gloss', 'plastic', 'liner', 'card', 'carpet', 'pocket', 'chrome')]
    B = Body(ctx, S, mats)
    F = S.F
    Ls = L2(-1)

    # ---- side glass outline (y,z)
    top = smooth_path([(1.035, .952), (.93, 1.012), (.75, 1.105), (.55, 1.192), (.35, 1.252), (.15, 1.288), (-.05, 1.303),
                       (-.25, 1.304), (-.50, 1.290), (-.75, 1.262), (-1.0, 1.214), (-1.22, 1.150), (-1.38, 1.082), (-1.49, 1.018)], .03)
    bot = smooth_path([(1.035, .945), (.5, .952), (0, .960), (-.5, .968), (-1.0, .980), (-1.49, 1.006)], .04)
    dlo = ccw(rounded(np.concatenate([top[::3], bot[::-1][::3]]), .012, .025))
    outline = offset2(dlo, .012)
    b1, b2 = -.165, -.262    # B pillar
    q1, q2 = -1.045, -1.085  # quarter bar

    def window(y0, y1, tilt0=0., tilt1=0., r=(.03,) * 4):
        t, b = clip_y(top, y0 + tilt0, y1 + tilt1), clip_y(bot, y0, y1)
        t[:, 1] -= .010
        b[:, 1] += .010
        n = len(t)
        P = np.concatenate([b, t[::-1]])
        R = np.zeros(len(P))
        R[0], R[len(b) - 1], R[len(b)], R[-1] = r[0], r[1], r[2], r[3]
        return ccw(rounded(P, list(R), .03))
    w1 = window(b1, .985, -.03, -.035, (.02, .004, .004, .03))
    w2 = window(q2 + .04, b2, -.03, -.03, (.02, .02, .03, .03))
    w3 = window(-1.44, q1 - .085, .0, -.03, (.004, .02, .02, .004))
    wins = [w1, w2, w3]

    # ---- glass seen from above
    ws = np.array([(0, 1.178), (.25, 1.172), (.50, 1.140), (.700, 1.045), (.690, .95), (.640, .72), (.590, .55), (.555, .445), (.50, .418), (.25, .402), (0, .398)])
    R = [0, .3, .3, .035, 0, .3, .3, .05, .1, .3, 0]
    def sym2(P, R):
        P = np.asarray(P, float)
        a = np.concatenate([P, (P * [-1, 1])[::-1][1:-1]])
        r = list(R) + list(R[::-1][1:-1])
        return ccw(rounded(a, r, .035))
    windshield = sym2(ws, R)
    roofglass = sym2([(0, .235), (.44, .218), (.475, -.1), (.47, -.66), (0, -.672)], [0, .06, .3, .06, 0])
    rearglass = sym2([(0, -.845), (.47, -.832), (.535, -1.2), (.545, -1.6), (.52, -1.86), (.40, -1.93), (0, -1.965)], [0, .06, .4, .4, .10, .2, 0])

    # ---- cabin
    def cab(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        th = .034 + .055 * sstep(.99, .90, z)
        a = F(p) + th
        fl = .262 + .66 * sstep(-1.02, -1.10, y)
        a = smax(a, fl - z, .03)
        a = smax(a, y - (1.19 - .12 * sstep(.48, .56, x) * sstep(.86, .80, z)), .03)
        a = smax(a, -1.93 - y, .03)
        return a

    def cabmat(c, n):  # n points out of the cavity
        m = np.full(len(c), CARD)
        m[(c[:, 2] > .97)] = LINER
        m[(n[:, 2] < -.7)] = CARPET
        m[(c[:, 2] < .34)] = CARPET
        m[(c[:, 1] > .95) & (c[:, 2] < .97)] = PLASTIC
        m[(c[:, 1] < -1.0) & (c[:, 2] < 1.0) & (n[:, 2] < -.3)] = PLASTIC
        return m
    B.cavity(cab, (-.95, -2.0, .2), (.95, 1.25, 1.46), .05, cabmat)
    B.wells(.042, .535)

    # ---- openings
    for w in wins:
        B.opening(Ls, w, mirror=True, inn=.11)
    B.opening(TOP, windshield, inn=.16, out=.05)
    B.opening(TOP, roofglass, inn=.12)
    B.opening(TOP, rearglass, inn=.13, out=.05)

    # ---- lamps
    sx = -1
    FL = Frame((-2.6, 2.6, 0), unit(np.array([-.8, -.6, 0])), (0, 0, 1), unit(np.array([.6, -.8, 0])), .6, 3.4)
    hl3 = [(-.500, 2.30, .668), (-.62, 2.25, .640), (-.755, 2.14, .634), (-.845, 1.97, .672), (-.875, 1.80, .728),
           (-.84, 1.86, .742), (-.76, 2.05, .738), (-.63, 2.20, .714)]
    hl = ccw(rounded(pts2(FL, hl3), [.012, .3, .10, .2, .008, .2, .3, .3], .02))
    B.opening(FL, hl, mirror=True, mat=POCKET, inn=.075, out=.05, step=.04, taper=.12)
    tail = sym2([(0, .905), (.60, .905), (.80, .912), (.86, .905), (.865, .862), (.80, .846), (.60, .850), (0, .850)],
                [0, .3, .3, .012, .012, .3, .3, 0])
    B.opening(REAR, tail, mat=POCKET, inn=.055, out=.04, step=.04, taper=.02)
    # lower intake and side blades
    intake = sym2([(0, .236), (.52, .236), (.62, .258), (.545, .358), (0, .366)], [0, .1, .02, .03, 0])
    B.opening(FRONT, intake, mat=PLASTIC, inn=.07, out=.05, step=.05, taper=.05)
    blade = [(-.700, 2.20, .300), (-.800, 2.08, .330), (-.835, 2.03, .455), (-.790, 2.10, .440), (-.735, 2.165, .36)]
    bl = ccw(rounded(pts2(FL, blade), [.012, .02, .008, .02, .05], .02))
    B.opening(FL, bl, mirror=True, mat=PLASTIC, inn=.05, out=.04, step=.04, taper=.15)
    # rear plate recess
    pr = ccw(rounded([(-.285, .440), (.285, .440), (.300, .575), (-.300, .575)], .018, .04))
    B.opening(REAR, pr, mat=GLOSS, inn=.035, out=.05, step=.06, taper=.03)

    # ---- panel gaps
    g = dict(w=.0021, ch=.0014, depth=.02)
    B.gap(Ls, outline, True, closed=True, w=.0016, ch=.0, depth=.012)
    front_edge = rounded([(.985, .940), (.985, .82), (.955, .60), (.900, .36), (.865, .246), (.80, .236), (-.17, .236), (-.215, .25),
                          (-.215, .60), (-.215, .955)], [0, .3, .6, .4, .05, 0, .03, .03, 0, 0], .03, False)
    B.gap(Ls, front_edge, True, ext=.012, **g)
    rear_edge = rounded([(-.215, .236), (-.86, .236), (-.905, .262), (-.918, .40), (-.965, .575), (-1.06, .72), (-1.155, .84),
                         (-1.195, .92), (-1.205, .985)], [0, .02, .06, .3, .3, .3, .3, .1, 0], .03, False)
    B.gap(Ls, rear_edge, True, **g)
    hood = [(0, 2.245), (.30, 2.225), (.50, 2.165), (.635, 2.06), (.705, 1.88), (.735, 1.60), (.742, 1.30), (.735, 1.115)]
    hp = np.array([(-a, b) for a, b in hood[::-1][:-1]] + hood)
    hp = smooth_path(hp[::-1], .04)
    B.gap(TOP, hp, ext=.0, **g)
    # bumper / wing splits
    B.gap(Ls, rounded([(2.03, .640), (1.985, .60), (1.90, .575), (1.80, .565)], [0, .1, .1, 0], .03, False), True, ext=.0, **g)
    B.gap(Ls, rounded([(-1.72, .56), (-1.95, .60), (-2.10, .70), (-2.17, .86)], [0, .2, .2, 0], .03, False), True, **g)
    lid = rounded([(-.60, .855), (-.595, .665), (-.56, .636), (.56, .636), (.595, .665), (.60, .855)], [0, .03, .03, .03, .03, 0], .04, False)
    B.gap(REAR, lid, **g)
    lidt = rounded([(.525, -1.93), (.60, -2.02), (.605, -2.22), (.60, -2.33)], [0, .08, .2, 0], .03, False)
    B.gap(TOP, lidt, True, ext=.01, **g)
    B.gap(REAR, rounded([(.60, 1.06), (.60, .90)], 0, .03, False), True, **g)
    # flush handles
    for y0 in (-.095, -1.01):
        h = ccw(rounded([(y0 - .115, .826), (y0 + .105, .822), (y0 + .105, .846), (y0 - .115, .850)], .011, .02))
        B.gap(Ls, h, True, closed=True, w=.0015, ch=.001, depth=.012)
    # charge flap
    # lower black skirts
    B.gap(Ls, np.array([(y, .205) for y in np.linspace(-1.02, 1.16, 60)]), True, w=.0014, ch=0, depth=.01)
    B.gap(Ls, np.array([(y, .205) for y in np.linspace(1.88, 2.25, 14)]), True, w=.0014, ch=0, depth=.01)
    B.gap(FRONT, np.array([(x, .205) for x in np.linspace(-.80, .80, 50)]), w=.0014, ch=0, depth=.01)

    P_ = {}

    def classify(c, n, m, on):
        x, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]
        m = m.copy()
        o = (on == 1) & (m == PAINT)
        sd = o & (np.abs(n[:, 0]) > .5) & inside2(outline, c[:, 1:3])
        m[sd] = GLOSS
        m[o & (z < .205) & (y > -1.2)] = PLASTIC
        m[o & (n[:, 2] < -.6)] = PLASTIC
        return m
    body = B.finish(classify)

    build_uber_trim(ctx, S, D, B, dict(wins=wins, windshield=windshield, roofglass=roofglass, rearglass=rearglass, hl=hl, FL=FL,
                                       tail=tail, outline=outline, intake=intake, dlo=dlo))
    return ctx


def sym2_(P, R, step=.035):
    P = np.asarray(P, float)
    a = np.concatenate([P, (P * [-1, 1])[::-1][1:-1]])
    return ccw(rounded(a, list(R) + list(R[::-1][1:-1]), step))


def build_uber_trim(ctx, S, D, B, q):
    F = S.F
    Ls = L2(-1)
    # ---- glass
    gc = glass('uber_glass', (.80, .86, .85))
    gd = glass('uber_glass_dark', (.34, .37, .38))
    fr = D['gloss']
    a = M()
    for i, w in enumerate(q['wins']):
        P, f, n, _ = patch(F, Ls, offset2(ccw(w), -.0015), -.004, .07)
        a.add(P, f, 1 if i else 0, n)
    a.mirror()
    ctx.obj('glass_side', a, [gc, gd], 0)

    def framed(name, poly, band, mats, off=-.003):
        a = M()
        o = offset2(ccw(poly), -.0015)
        i = offset2(o, -band)
        P, f, n, _ = patch(F, TOP, i, off, .08)
        a.add(P, f, 0, n)
        P, f, n, _ = patch(F, TOP, o, off, .08, holes=[i])
        a.add(P, f, 1, n)
        return ctx.obj(name, a, mats, 0)
    framed('glass_front', q['windshield'], .028, [gc, fr])
    framed('glass_roof', q['roofglass'], .03, [gd, fr])
    framed('glass_rear', q['rearglass'], .035, [gd, fr])

    # ---- outside trim
    trim = pbr('uber_window_trim', (.30, .31, .33), .24, 1.)
    a = M()
    sweep(a, F, Ls, resample(q['outline'], .025), [(-.0048, -.002), (-.0042, .0026), (.0042, .0026), (.0048, -.002)], True, 0)
    # flush handles
    for y0 in (-.095, -1.01):
        h = ccw(rounded([(y0 - .115, .826), (y0 + .105, .822), (y0 + .105, .846), (y0 - .115, .850)], .011, .02))
        plate(a, F, Ls, offset2(h, -.0022), .0012, .0012, -.006, .03, 0)
    a.mirror()
    ctx.obj('trim', a, [trim], 30)
    a = M()
    pl, gl = 0, 1
    # cowl
    cw = [(0, 1.196), (.25, 1.190), (.50, 1.160), (.705, 1.070), (.722, 1.115), (.715, 1.150), (.50, 1.240), (.25, 1.268), (0, 1.276)]
    cp = np.array(cw + [(-x, y) for x, y in cw[::-1][1:-1]])
    plate(a, F, TOP, rounded(cp, [0, .2, .2, .006, .01, .05, .2, .2, 0, .2, .2, .05, .01, .006, .2, .2], .03), .0030, .002, -.004, .04, pl)
    wiper(a, F, TOP, (.62, 1.090), (-.02, 1.150), (.50, 1.185), pl)
    wiper(a, F, TOP, (-.06, 1.145), (-.60, 1.085), (-.06, 1.225), pl)
    # intake slats and blade fins
    for z in (.262, .288, .314, .340):
        w = .50 - abs(z - .28) * .6
        path = np.stack([np.linspace(-w, w, 30), np.full(30, z)], 1)
        sweep(a, F, FRONT, path, [(-.0045, -.045), (.0045, -.045), (.0035, -.010), (-.0035, -.010)], mat=pl)
    # diffuser fins
    df = sym2_([(0, .345), (.60, .340), (.76, .322), (.835, .30), (.825, .245), (.60, .225), (0, .222)], [0, .2, .2, .012, .03, .3, 0])
    plate(a, F, REAR, df, .0035, .003, -.02, .04, pl)
    for x in (-.40, -.135, .135, .40):
        path = np.stack([np.full(8, x), np.linspace(.232, .318, 8)], 1)
        sweep(a, F, REAR, path, [(-.0045, .0), (.0045, .0), (.003, .017), (-.003, .017)], mat=pl)
    lp = M()
    arch_lips(lp, F, S, .042, 0)
    lp.mirror()
    ctx.obj('arch_lips', lp, [bpy.data.materials.get('uber_lip') or pbr('uber_lip', (.0035, .0036, .0042), .3, coat=1., coat_rough=.02)], 50)
    # mirror feet (stay on the door when the mirrors are gone)
    ft = ccw(rounded([(.735, .900), (.865, .896), (.850, .928), (.755, .932)], .012, .015))
    b = M()
    plate(b, F, Ls, ft, .0045, .002, -.004, .03, gl)
    P = Ls.hit(F, np.array([[.785, .914], [.822, .913]]))
    n = normals_of(F, P)
    for p, nn in zip(P, n):
        lathe(b, [(0, .0052), (.0035, .0052), (.004, .0066), (.0068, .0066), (.007, .004)], 12, 'z', pl, T_at(p, euler_to(nn)))
    b.mirror()
    a.merge(b)
    # rear reflectors
    ctx.obj('trim_black', a, [D['plastic'], D['gloss']], 35)

    # ---- mirrors
    mg = pbr('uber_mirror_glass_ext', (.85, .88, .90), .02, 1.)
    P = Ls.hit(F, np.array([[.803, .914]]))[0]
    mount = (-P[0] + .004, P[1], P[2])
    pm = pbr('uber_mirror_paint', (.0035, .0036, .0042), .3, coat=1., coat_rough=.012)
    for s_, nm in ((-1, 'mirror_L'), (1, 'mirror_R')):
        mirror_housing(ctx, nm, s_, mount, (mount[0] + .135, .790, 1.000), (.118, .085, .066), [pm, D['gloss'], mg])

    # ---- lamps
    red = (1., .02, .01)
    hlm = {s_: pbr('uber_headlight_' + nm, (.9, .92, 1.), .1, emit=(.86, .93, 1.), strength=14.) for s_, nm in ((-1, 'L'), (1, 'R'))}
    drl = pbr('uber_drl', (.9, .92, 1.), .1, emit=(.80, .90, 1.), strength=7.)
    ind = {s_: pbr('uber_indicator_' + nm, (.8, .35, .05), .2, emit=(1., .38, .03), strength=0.) for s_, nm in ((-1, 'L'), (1, 'R'))}
    lens = glass('uber_lampglass', (.95, .96, .97))
    lensr = glass('uber_taillens', (.62, .05, .04))
    bowl = pbr('uber_lamp_chrome', (.25, .26, .28), .18, 1.)
    FL, hl = q['FL'], q['hl']
    for s_ in (-1, 1):
        a = M()
        P, f, n, _ = patch(F, FL, offset2(hl, -.0012), -.0012, .03)
        a.add(P, f, 0, n)
        path = smooth_path(pts2(FL, [(-.545, 2.275, .675), (-.63, 2.205, .702), (-.755, 2.055, .7265), (-.835, 1.885, .7325)]), .015)
        sweep(a, F, FL, path, [(-.0045, -.017), (.0045, -.017), (.0045, -.007), (-.0045, -.007)], mat=1)
        path = smooth_path(pts2(FL, [(-.60, 2.25, .650), (-.76, 2.13, .646), (-.84, 1.975, .682)]), .015)
        sweep(a, F, FL, path, [(-.003, -.022), (.003, -.022), (.003, -.010), (-.003, -.010)], mat=4)
        for p3, r in (((-.640, 2.215, .672), .0185), ((-.715, 2.145, .679), .0185), ((-.782, 2.055, .692), .0175)):
            u = pts2(FL, [p3])
            p = FL.hit(F, u)[0]
            nn = normals_of(F, p[None])[0]
            projector(a, p - nn * .030, unit(np.array([-.18, 1., -.02])), r, (3, 2))
        if s_ > 0:
            b = M()
            v, f, mm, nn = a.data()
            k = np.array([-1, 1, 1.])
            b.add(v * k, [t[::-1] for t in f], mm, nn * k)
            a = b
        ctx.obj('headlamp_' + ('L' if s_ < 0 else 'R'), a, [lens, drl, hlm[s_], bowl, ind[s_]], 35)
    tl = pbr('uber_taillight', (.5, .01, .01), .2, emit=red, strength=5.)
    bk = pbr('uber_brakelight', (.5, .01, .01), .2, emit=red, strength=.4)
    a = M()
    P, f, n, _ = patch(F, REAR, offset2(q['tail'], -.0012), -.0012, .035)
    a.add(P, f, 0, n)
    def strip(x0, x1, z0, z1, off, mat):
        po = ccw(rounded([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], .003, .03))
        plate(a, F, REAR, po, off, .002, off - .010, .03, mat)
    strip(-.835, .835, .8725, .8805, -.012, 1)
    for s_ in (-1, 1):
        for z in (.859, .8885):
            xs_ = sorted((s_ * .50, s_ * .838))
            strip(*xs_, z, z + .0075, -.014, 2)
        xs_ = sorted((s_ * .36, s_ * .485))
        strip(*xs_, .8885, .896, -.014, 3 if s_ < 0 else 4)
    ctx.obj('taillamps', a, [lensr, tl, bk, ind[-1], ind[1]], 35)
    a = M()
    b = M()
    plate(b, F, REAR, ccw(rounded([(-.78, .37), (-.64, .385), (-.64, .402), (-.78, .388)], .006, .03)), .002, .0015, -.004, .03, 0)
    b.mirror()
    ctx.obj('reflectors', b, [pbr('uber_reflector', (.35, .01, .01), .15, coat=1.)], 35)

    # ---- plates
    yf = FRONT.hit(F, np.array([[0, .470]]))[0]
    numberplate(ctx, 'plate_front', 'plate_uber.png', (0, yf[1] + .017, .470), (math.pi / 2, 0, math.pi))
    yr = REAR.hit(F, np.array([[0, .505]]))[0]
    numberplate(ctx, 'plate_rear', 'plate_uber.png', (0, yr[1] + .016, .508), (math.pi / 2 - .10, 0, 0))

    # ---- wheels
    tm = noise_rough(pbr('uber_tyre', (.016, .016, .017), .7, spec=.35), 40, .55, .8)
    rm = pbr('uber_rim', (.62, .63, .66), .24, 1., coat=.5)
    bm = pbr('uber_barrel', (.045, .046, .05), .35, .9)
    dm = pbr('uber_disc', (.38, .37, .36), .32, 1.)
    cap = pbr('uber_hubcap', (.02, .02, .022), .25, coat=.6)
    Rr, half = .258, .1175

    def nuts(acc):
        x = half * .60
        lathe(acc, [(0, x + .004), (.024, x + .003), (.029, x), (.030, x - .006)], 28, mat=4)
        for i in range(5):
            t = 2 * math.pi * (i + .5) / 5
            lathe(acc, [(0, x + .001), (.0075, x + .001), (.009, x - .003), (.009, x - .010)], 10, mat=4,
                  T=Matrix.Translation((0, .046 * math.cos(t), .046 * math.sin(t))))
    fld = twin_spokes(Rr, half)
    wm = [tm, bm, rm, dm, cap]
    mr = wheel(ctx, 'wheelmesh_R', wm, S.R, half, Rr, fld, extra=nuts)
    ml = wheel(ctx, 'wheelmesh_L', wm, S.R, half, Rr, fld, face_out=-1, extra=nuts)
    put_wheels(ctx, S, dict(FL=ml, FR=mr, RL=ml, RR=mr))
    # calipers do not spin
    a = M()
    for y, d in ((S.yf, -1), (S.yr, 1)):
        for sx in (-1, 1):
            F_ = lambda p: smax(smax(np.abs(np.hypot(p[:, 1], p[:, 2]) - .148) - .034, np.abs(p[:, 0]) - .034, .01),
                                np.abs(np.arctan2(p[:, 2], p[:, 1] * d)) * .148 - .085, .01)
            implicit(a, F_, (-.045, -.2, -.2), (.045, .2, .2), .014, 0, 1, T=T_at((sx * (S.track - .026), y, S.R)))
    ctx.obj('calipers', a, [pbr('uber_caliper', (.10, .10, .11), .35, .6)], 40)

    uber_interior(ctx, S, D, B)


def uber_interior(ctx, S, D, B):
    F = S.F
    leather = noise_rough(pbr('uber_leather', (.66, .62, .55), .5, sheen=.1), 180, .42, .58, .12, .0008)
    seamm = pbr('uber_seam', (.30, .27, .23), .7)
    dark = noise_rough(pbr('uber_dash_dark', (.020, .020, .022), .6), 220, .5, .72, .15, .0006)
    wood = pbr('uber_dash_strip', (.30, .19, .11), .42, coat=.25)
    alu = D['chrome']
    hip = (.37, -.13, .535)
    # front seats
    sf = seat_field()
    a = M()
    for sx in (-1, 1):
        seat(a, sf, (0, 1, 2), T_at((sx * hip[0], hip[1], hip[2])))
        box(a, (sx * hip[0], hip[1] + .16, .300), (.40, .46, .07), 3, .02)
    # bench
    def bench(p):
        x = np.abs(p[:, 0])
        q_ = np.stack([x - .335, p[:, 1], p[:, 2]], 1)
        s1 = rf(q_)
        c = sd_box(p, (0, .19, -.12), (.16, .25, .07), .05)
        ca, sa = math.cos(math.radians(25)), math.sin(math.radians(25))
        h = (p[:, 2] + .06) * ca - (p[:, 1] + .085) * sa
        t = (p[:, 2] + .06) * sa + (p[:, 1] + .085) * ca
        bk = sd_box(np.stack([p[:, 0], t, h], 1), (0, -.03, .27), (.16, .055, .30), .04)
        return smin(s1, smin(c, bk, .02), .02)
    rf = seat_field(w=.285, back_h=.52, back_w=.28, recline=25, bolster=.018, thick=.08, cush=.25, headz=.085, headw=.13)
    b = M()
    implicit(b, bench, (-.72, -.60, -.22), (.72, .50, .85), .032, 0, 2)
    a.merge(b, T_at((0, -.86, .535)))
    ctx.obj('seats', a, [leather, seamm, alu, dark], 40)
    ctx.empty('seat_driver', (-hip[0], hip[1], hip[2]))
    ctx.empty('seat_passenger', (hip[0], hip[1], hip[2]))

    # dash
    prof = np.array([(1.24, .92), (.90, .930), (.70, .915), (.615, .885), (.600, .862), (.612, .842), (.67, .825), (.70, .74),
                     (.76, .62), (.86, .52), (1.24, .52)])
    def dash(p):
        y = p[:, 1] + .045 * (p[:, 0] / .7) ** 2
        d = sd_poly(prof, np.stack([y, p[:, 2]], 1), .008)
        hood = sd_box(np.stack([p[:, 0] + .37, y, p[:, 2]], 1), (0, .70, .915), (.17, .10, .022), .018)
        d = smin(d, hood, .03)
        return smax(d, F(p) + .045, .02)
    a = M()
    implicit(a, dash, (-.86, .50, .48), (.86, 1.26, .97), .0235, 0, 2)
    xs_ = np.linspace(-.775, .775, 40)
    def strip(z0, z1, dy, mat, th=.006):
        y = .602 - .045 * (xs_ / .7) ** 2 - dy
        ring = [[(x, yy, z0), (x, yy - th, z0 + .002), (x, yy - th, z1 - .002), (x, yy, z1)] for x, yy in zip(xs_, y)]
        loft(a, ring, mat)
    strip(.845, .882, -.004, 1)
    strip(.884, .888, -.0035, 2)
    strip(.826, .842, -.012, 3)
    # air slot reads as a dark line; centre console
    con = lambda p: smin(sd_box(p, (0, .10, .40), (.125, .52, .155), .035), sd_box(p, (0, -.22, .575), (.115, .20, .045), .035), .03)
    implicit(a, con, (-.16, -.50, .22), (.16, .66, .66), .024, 0, 2)
    for y in (.13, .235):
        lathe(a, [(.041, .5575), (.041, .5605), (.036, .5605), (.034, .557), (.033, .5562), (0, .5562)], 28, 'z', 2, T_at((.0, y, 0)))
    box(a, (0, .42, .558), (.19, .16, .006), 1, .003)
    # pedals
    box(a, (-.31, 1.02, .40), (.055, .012, .15), 2, .005, rot=(-.45, 0, 0))
    box(a, (-.43, 1.02, .42), (.10, .012, .06), 2, .005, rot=(-.45, 0, 0))
    ctx.obj('dash', a, [dark, wood, alu, D['gloss']], 38)
    # screen
    T = T_at((0, .565, .935), euler_to((-.10, -1, .16)))
    a = M()
    box(a, (0, 0, -.008), (.385, .232, .014), 0, .006, seg=3)
    b = M()
    b.merge(a, T)
    pipe(b, [(0, .58, .90), (0, .64, .88)], .018, 10, mat=0)
    ctx.obj('screen_case', b, [D['gloss']], 40)
    sm = tex_emit('uber_screen', 'uber_screen.png', 1.1)
    o = quad(ctx, 'screen', .365, .212, sm, (0, 0, 0))
    o.matrix_basis = T @ Matrix.Translation((0, 0, -.0002))
    # steering wheel
    steering_wheel(ctx, 'steeringwheel', [dark, dark, alu], .180, (-hip[0], .385, .815), 66)

    # inner mirror
    eye = np.array([-.33, -.02, 1.175])
    mp = np.array([0, .455, 1.265])
    nrm = unit(unit(eye - mp) + unit(np.array([0, -1, -.03])))
    T = T_at(mp, euler_to(nrm))
    a = M()
    implicit(a, lambda p: sd_box(p, (0, 0, -.013), (.128, .036, .0135), .0125), (-.15, -.06, -.04), (.15, .06, .02), .0085, 0, 1)
    b = M()
    b.merge(a, T)
    top = TOP.hit(F, np.array([[0, .50]]))[0]
    pipe(b, [mp + [0, .02, .01], mp + [0, .035, .045], top - [0, 0, .010]], .009, 10, mat=0)
    box(b, top - [0, .01, .020], (.07, .09, .022), 0, .008, rot=(-.42, 0, 0))
    ctx.obj('mirror_inner', b, [D['plastic']], 40)
    po = ccw(rounded([(-.121, -.030), (.121, -.030), (.121, .030), (-.121, .030)], .016, .02))
    V, f = cdt(po, .05)
    a = M()
    a.add(np.c_[V, np.zeros(len(V))], f, 0)
    o = ctx.obj('mirror_glass', a, [pbr('uber_mirror_glass', (.92, .93, .94), .0, 1.)], 0)
    o.matrix_basis = T @ Matrix.Translation((0, 0, .0012))

    # doors inside
    a = M()
    arm = lambda p: smin(sd_box(p, (-.775, .20, .720), (.060, .36, .028), .024), sd_box(p, (-.80, .22, .50), (.035, .40, .055), .03), .02)
    G = lambda p: smax(arm(p), F(p) + .055, .01)
    implicit(a, G, (-.90, -.28, .40), (-.68, .68, .78), .022, 0, 1)
    arm2 = lambda p: sd_box(p, (-.775, -.70, .720), (.055, .24, .028), .024)
    implicit(a, lambda p: smax(arm2(p), F(p) + .055, .01), (-.90, -1.0, .66), (-.68, -.42, .78), .022, 0, 1)
    # window sill rail
    for y0, y1 in ((-.20, .90), (-1.0, -.28)):
        n = 16
        Y = np.linspace(y0, y1, n)
        P = Ls_hit(F, Y, np.full(n, .915)) + np.array([.092, 0, 0])
        ring = [[(p[0] + u, p[1], p[2] + v) for u, v in ((-.02, -.03), (.012, -.03), (.018, 0), (.010, .022), (-.02, .026))] for p in P]
        loft(a, ring, 1)
    a.mirror()
    ctx.obj('doorcards', a, [leather, dark], 40)

    cabin_light(ctx, (0, .28, 1.385), 3.0, (.7, .12))
    cam_empty(ctx, 'cam_mirror', (-.20, .06, 1.20), tuple(mp))
    cam_empty(ctx, 'cam_dash', (0, .70, 1.125), (0, -.4, .95))
    cam_empty(ctx, 'cam_front', (0, 2.05, 1.38), (0, 0, .98))


def cabin_light(ctx, loc, energy, size=(.7, .35), col=(1., .80, .62)):
    """soft fill so faces read in the dark cabin; not visible itself"""
    ld = bpy.data.lights.new(ctx.name + '_cabinlight', 'AREA')
    ld.shape = 'RECTANGLE'
    ld.size, ld.size_y = size
    ld.energy = energy
    ld.color = col
    o = ctx.link(bpy.data.objects.new(ctx.name + '_cabinlight', ld))
    o.location = loc
    o.visible_camera = o.visible_glossy = o.visible_transmission = False
    return o


def Ls_hit(F, Y, Z):
    return L2(-1).hit(F, np.stack([Y, Z], 1))


# ================================================================ MINICAR

class MiniDented(MiniShape):
    """same body plus two parking dents and a pushed-in bumper corner"""

    def F(s, p):
        f = super().F(p)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        d1 = .017 * np.exp(-((y + 1.50) / .13) ** 2 - ((z - .70 - .15 * (y + 1.5)) / .055) ** 2) * (x < -.4)
        d1 = d1 - .005 * np.exp(-((y + 1.50) / .20) ** 2 - ((z - .775) / .035) ** 2) * (x < -.4)
        d2 = .020 * np.exp(-((y - 1.98) / .16) ** 2 - ((z - .50) / .10) ** 2 - ((x - .72) / .16) ** 2)
        return f + d1 + d2


def mini_materials():
    d = {}
    w = [('side', -.04, .640, 1.62, .3188), ('top', 0, 1.665, 1.13, .2223), ('rear', 0, .952, .90, .177)]
    yel = (.80, .42, .018)
    d['paint'] = paint('minicar_paint', yel, w, 'word_minicar.png', (.008, .008, .008), rough=.38, coat=.9, coat_rough=.05, worn=.8)
    d['gap'] = pbr('minicar_gap', (.006, .005, .004), .85, spec=.1)
    d['gloss'] = noise_rough(pbr('minicar_black', (.012, .012, .012), .35), 45, .28, .5)
    d['plastic'] = noise_rough(pbr('minicar_plastic', (.022, .021, .020), .6), 35, .5, .8)
    d['liner'] = pbr('minicar_headliner', (.33, .30, .25), .95, sheen=.2)
    d['card'] = noise_rough(pbr('minicar_doorcard', (.055, .053, .052), .7), 120, .6, .85, .15, .001)
    d['carpet'] = pbr('minicar_carpet', (.022, .021, .021), .97)
    d['pocket'] = pbr('minicar_lamp_chrome', (.62, .62, .60), .20, 1.)
    d['chrome'] = pbr('minicar_chrome', (.60, .60, .60), .22, 1.)
    d['paint2'] = paint('minicar_primer', (.20, .205, .21), rough=.62, coat=.0, worn=.6)
    return d


def build_minicar():
    ctx = Ctx('minicar')
    S = MiniDented()
    D = mini_materials()
    mats = [D[k] for k in ('paint', 'gap', 'gloss', 'plastic', 'liner', 'card', 'carpet', 'pocket', 'chrome', 'paint2')]
    B = Body(ctx, S, mats, .037)
    F = S.F
    Ls = L2(-1)
    ys = np.array([1.135, 1.0, .85, .7, .5, .3, .1, -.2, -.6, -1.0, -1.4, -1.72])
    top = smooth_path(np.stack([ys, S.R0(ys) - .134 - .012 * sstep(.6, 1.1, ys)], 1), .03)
    ye = -1.845
    bot = smooth_path([(1.135, .958), (.6, .962), (0, .966), (-.8, .974), (ye, .984)], .04)
    dlo = np.concatenate([top[::2], [(ye, S.R0(-1.80) - .145)], bot[::-1][::2]])
    Rr = [0] * len(dlo)
    Rr[len(top[::2])] = .07
    Rr[len(top[::2]) + 1] = .05
    Rr[0] = .008
    dlo = ccw(rounded(dlo, Rr, .025))
    outline = offset2(dlo, .010)

    def window(y0, y1, t0=0., t1=0., r=(.03,) * 4):
        t, b = clip_y(np.concatenate([top, [(ye, S.R0(-1.80) - .145)]]), y0 + t0, y1 + t1), clip_y(bot, y0, y1)
        t[:, 1] -= .010
        b[:, 1] += .010
        P = np.concatenate([b, t[::-1]])
        R = np.zeros(len(P))
        R[0], R[len(b) - 1], R[len(b)], R[-1] = r
        return ccw(rounded(P, list(R), .03))
    w0 = window(.815, 1.095, 0, -.03, (.012, .004, .004, .012))
    w1 = window(-.095, .775, -.02, 0, (.02, .012, .012, .035))
    w2 = window(-.915, -.215, -.02, -.02, (.02, .02, .035, .035))
    w3 = window(-1.825, -1.025, .02, -.015, (.045, .02, .035, .06))
    wins = [w0, w1, w2, w3]
    ws = [(0, 1.228), (.25, 1.222), (.50, 1.188), (.688, 1.085), (.680, 1.0), (.642, .72), (.590, .52), (.560, .435), (.50, .402), (.25, .384), (0, .380)]
    windshield = sym2_(ws, [0, .3, .3, .035, 0, .3, .3, .05, .1, .3, 0])
    rearwin = sym2_([(0, 1.075), (.45, 1.078), (.625, 1.092), (.610, 1.25), (.555, 1.468), (.30, 1.488), (0, 1.492)], [0, .3, .055, .5, .055, .3, 0])

    def cab(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        th = .034 + .055 * sstep(1.0, .90, z)
        a = F(np.stack([x, y, z], 1)) + th
        fl = .300 + .28 * sstep(-.98, -1.06, y)
        th = th + .055 * sstep(-1.72, -1.82, y) * sstep(.56, .62, x) * sstep(1.32, 1.24, z)
        a = F(np.stack([x, y, z], 1)) + th
        # rear wheel housings
        fl = np.maximum(fl, (.735 * sstep(.50, .53, x)) * (y < -.95))
        a = smax(a, fl - z, .03)
        a = smax(a, y - (1.23 - .33 * sstep(.46, .54, x) * sstep(.78, .72, z)), .03)
        return a

    def cabmat(c, n):
        m = np.full(len(c), CARD)
        m[c[:, 2] > 1.0] = LINER
        m[n[:, 2] < -.7] = CARPET
        m[c[:, 2] < .36] = CARPET
        m[(c[:, 1] > .9) & (c[:, 2] < 1.0)] = PLASTIC
        return m
    B.cavity(cab, (-.95, -2.2, .22), (.95, 1.35, 1.68), .05, cabmat)
    g_ = .040
    B.wells(g_, .53)
    for w in wins:
        B.opening(Ls, w, mirror=True, inn=.11, mat=PLASTIC)
    B.opening(TOP, windshield, inn=.18, out=.05, mat=PLASTIC)
    B.opening(REAR, rearwin, inn=.14, out=.04, mat=PLASTIC)

    # lamps
    FL = Frame((-2.6, 2.6, 0), unit(np.array([-.8, -.6, 0])), (0, 0, 1), unit(np.array([.6, -.8, 0])), .6, 3.4)
    hl3 = [(-.395, 2.07, .652), (-.60, 2.03, .640), (-.755, 1.93, .655), (-.815, 1.81, .705), (-.825, 1.745, .775),
           (-.775, 1.83, .797), (-.63, 1.955, .795), (-.44, 2.025, .768)]
    hl = ccw(rounded(pts2(FL, hl3), [.03, .3, .12, .15, .02, .2, .3, .03], .02))
    B.opening(FL, hl, mirror=True, mat=POCKET, inn=.085, out=.05, step=.04, taper=.16)
    RL = Frame((-2.6, -2.9, 0), unit(np.array([.86, -.5, 0])), (0, 0, 1), unit(np.array([.5, .86, 0])), .4, 3.6)
    rl3 = [(-.690, -2.08, .735), (-.79, -2.02, .728), (-.848, -1.90, .745), (-.850, -1.885, .92), (-.800, -1.90, 1.12),
           (-.775, -1.915, 1.215), (-.695, -2.0, 1.225), (-.692, -2.05, 1.0)]
    rl = ccw(rounded(pts2(RL, rl3), [.02, .2, .03, .2, .3, .03, .025, .3], .025))
    B.opening(RL, rl, mirror=True, mat=POCKET, inn=.05, out=.04, step=.04, taper=.05)
    grille = sym2_([(0, .660), (.340, .660), (.352, .752), (0, .764)], [0, .015, .02, 0], .03)
    B.opening(FRONT, grille, mat=PLASTIC, inn=.06, out=.05, step=.05, taper=.03)
    intake = sym2_([(0, .238), (.42, .238), (.40, .352), (0, .360)], [0, .02, .025, 0])
    B.opening(FRONT, intake, mat=PLASTIC, inn=.07, out=.05, step=.05, taper=.05)
    fog = ccw(rounded([(-.715, .262), (-.500, .245), (-.490, .345), (-.700, .350)], .02, .02))
    B.opening(FRONT, fog, mirror=True, mat=PLASTIC, inn=.045, out=.05, step=.04, taper=.12)
    prc = ccw(rounded([(-.290, .690), (.290, .690), (.310, .835), (-.310, .835)], .02, .04))
    B.opening(REAR, prc, mat=PAINT, inn=.022, out=.05, step=.06, taper=.05)

    g = dict(w=.0026, ch=.0016, depth=.02)
    B.gap(Ls, outline, True, closed=True, w=.0016, ch=0, depth=.012)
    fd = rounded([(.945, .946), (.940, .86), (.915, .70), (.862, .45), (.848, .28), (.80, .246), (-.11, .246), (-.155, .27), (-.155, .60), (-.155, .955)],
                 [0, .2, .8, .6, .06, .05, .03, .03, 0, 0], .03, False)
    B.gap(Ls, fd, True, ext=.012, **g)
    rd = rounded([(-.155, .246), (-.90, .246), (-.955, .275), (-.972, .42), (-1.03, .575), (-1.072, .70), (-1.072, .86), (-1.045, .978)],
                 [0, .03, .06, .3, .3, .2, .3, 0], .03, False)
    B.gap(Ls, rd, True, **g)
    # door frame line over the windows
    fo = offset2(dlo, .034)
    k = fo[(fo[:, 1] > .99) & (fo[:, 0] > -1.0)]
    k = k[np.argsort(-k[:, 0])]
    B.gap(Ls, resample(k, .03, False), True, w=.002, ch=.0012, depth=.015)
    B.gap(Ls, np.stack([np.linspace(.94, 1.235, 12), np.linspace(.945, .952, 12)], 1), True, w=.002, ch=.001, depth=.012)
    hood = [(0, 2.030), (.25, 2.018), (.42, 1.985), (.56, 1.93), (.68, 1.80), (.722, 1.62), (.738, 1.40), (.735, 1.17)]
    hp = smooth_path(np.array([(-a, b) for a, b in hood[::-1][:-1]] + hood), .035)
    B.gap(TOP, hp, **g)
    B.gap(FRONT, np.stack([np.linspace(-.80, .80, 60), np.full(60, .612)], 1), **g)
    B.gap(Ls, np.array([(y, .612) for y in np.linspace(1.50, 2.06, 26)]), True, **g)
    B.gap(REAR, np.stack([np.linspace(-.78, .78, 60), np.full(60, .622)], 1), **g)
    B.gap(Ls, np.array([(y, .622) for y in np.linspace(-1.60, -2.09, 24)]), True, **g)
    gate = rounded([(-.668, .624), (-.668, .85), (-.672, 1.05), (-.668, 1.20), (-.640, 1.36), (-.600, 1.50), (-.585, 1.545)], [0, 0, .5, .5, .5, .3, 0], .03, False)
    B.gap(REAR, gate, True, **g)
    gt = smooth_path([(-.64, -1.80), (-.60, -1.862), (-.45, -1.885), (0, -1.895), (.45, -1.885), (.60, -1.862), (.64, -1.80)], .04)
    B.gap(TOP, gt, **g)
    # fuel flap on the right
    ff = ccw(rounded([(-1.555, .770), (-1.395, .770), (-1.395, .905), (-1.555, .905)], .03, .03))
    B.gap(L2(1), ff, closed=True, w=.0018, ch=.0012, depth=.012)
    B.gap(Ls, np.array([(y, .205) for y in np.linspace(-1.06, .95, 60)]), True, w=.0014, ch=0, depth=.01)

    B.gap(Ls, np.array([(y, .205) for y in np.linspace(1.62, 2.10, 16)]), True, w=.0014, ch=0, depth=.01)
    B.gap(Ls, np.array([(y, .205) for y in np.linspace(-1.73, -2.10, 14)]), True, w=.0014, ch=0, depth=.01)
    B.gap(FRONT, np.array([(x, .205) for x in np.linspace(-.76, .76, 50)]), w=.0014, ch=0, depth=.01)
    B.gap(REAR, np.array([(x, .205) for x in np.linspace(-.76, .76, 50)]), w=.0014, ch=0, depth=.01)
    B.gap(FRONT, np.stack([np.full(6, -.575), np.linspace(.612, .66, 6)], 1), True, w=.002, ch=.001, depth=.012)
    hx = Curve1([(b, a) for a, b in hood[2:]], .02)

    def classify(c, n, m, on):
        x, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]
        m = m.copy()
        o = (on == 1) & (m == PAINT)
        m[o & (np.abs(n[:, 0]) > .5) & inside2(outline, c[:, 1:3])] = PLASTIC
        fdl = fd[:28]
        front = y > np.interp(z, fd[::-1][-60:, 1][np.argsort(fd[::-1][-60:, 1])], fd[::-1][-60:, 0][np.argsort(fd[::-1][-60:, 1])])
        lf = o & (c[:, 0] < 0) & (z > .612) & (z < .952) & front & (y > .8) & (x > np.where(y > 1.9, .575, hx(np.clip(y, 1.17, 1.98))))
        m[lf] = PAINT2
        m[o & (n[:, 2] < -.6)] = PLASTIC
        m[o & (z < .205)] = PLASTIC
        return m
    B.finish(classify)
    build_minicar_trim(ctx, S, D, B, dict(wins=wins, windshield=windshield, rearwin=rearwin, hl=hl, FL=FL, rl=rl, RL=RL, outline=outline,
                                          gap=g_))
    return ctx


def build_minicar_trim(ctx, S, D, B, q):
    F = S.F
    Ls, Rs = L2(-1), L2(1)
    gc = glass('minicar_glass', (.78, .84, .80), rough=.0)
    a = M()
    for fr in (Ls, Rs):
        for w in q['wins']:
            P, f, n, _ = patch(F, fr, offset2(ccw(w), -.0015), -.005, .07)
            a.add(P, f, 0, n)
    ctx.obj('glass_side', a, [gc], 0)

    def framed(name, fr, poly, band):
        a = M()
        o = offset2(ccw(poly), -.0015)
        i = offset2(o, -band)
        P, f, n, _ = patch(F, fr, i, -.003, .08)
        a.add(P, f, 0, n)
        P, f, n, _ = patch(F, fr, o, -.003, .08, holes=[i])
        a.add(P, f, 1, n)
        return ctx.obj(name, a, [gc, D['gloss']], 0)
    framed('glass_front', TOP, q['windshield'], .024)
    framed('glass_rear', REAR, q['rearwin'], .024)

    # ---- black trim, both sides
    pl, gl, ch, py = 0, 1, 2, 3
    a = M()
    rub = [(-.0048, -.002), (-.0042, .0036), (.0042, .0036), (.0048, -.002)]
    for fr in (Ls, Rs):
        sweep(a, F, fr, resample(q['outline'], .025), rub, True, pl)
        for w in q['wins']:
            sweep(a, F, fr, resample(ccw(w), .025), [(-.004, -.006), (-.004, .0008), (.004, .0008), (.004, -.006)], True, gl)
    b = M()
    # rubbing strips
    for y0, y1, y2, y3 in ((-.140, .842, .848, -.140), (-.948, -.170, -.170, -.958)):
        plate(b, F, Ls, ccw(rounded([(y0, .390), (y1, .390), (y2, .452), (y3, .452)], .010, .04)), .012, .005, -.004, .04, pl)
    # bumper strips
    plate(b, F, FRONT, ccw(rounded([(-.768, .505), (-.315, .505), (-.315, .562), (-.768, .562)], .010, .03)), .010, .004, -.004, .03, pl)
    plate(b, F, REAR, ccw(rounded([(-.775, .500), (-.02, .500), (-.02, .560), (-.775, .560)], .010, .03)), .010, .004, -.004, .03, pl)
    plate(b, F, Ls, ccw(rounded([(1.695, .508), (1.93, .506), (1.93, .562), (1.700, .562)], .008, .02)), .010, .004, -.004, .03, pl)
    plate(b, F, Ls, ccw(rounded([(-1.96, .502), (-1.815, .504), (-1.82, .560), (-1.96, .560)], .008, .02)), .010, .004, -.004, .03, pl)
    # door handles: recess plate and bar
    for y0 in (-.02, -.90):
        h = ccw(rounded([(y0 - .095, .842), (y0 + .095, .838), (y0 + .095, .882), (y0 - .095, .886)], .018, .02))
        plate(b, F, Ls, h, .0025, .0015, -.004, .03, gl)
        P = Ls.hit(F, np.stack([np.linspace(y0 - .085, y0 + .085, 12), np.full(12, .866)], 1))
        n = normals_of(F, P)
        lift = .022 * np.sin(np.linspace(0, math.pi, 12)) ** .45 + .004
        pipe(b, P + n * lift[:, None], .0085, 10, mat=pl)
    arch_lips(b, F, S, q['gap'], py)
    b.mirror()
    a.merge(b)
    # cowl
    cw = [(0, 1.246), (.25, 1.240), (.50, 1.206), (.695, 1.105), (.712, 1.150), (.70, 1.185), (.50, 1.282), (.25, 1.312), (0, 1.318)]
    cp = np.array(cw + [(-x, y) for x, y in cw[::-1][1:-1]])
    plate(a, F, TOP, rounded(cp, [0, .2, .2, .006, .01, .05, .2, .2, 0, .2, .2, .05, .01, .006, .2, .2], .03), .0035, .002, -.004, .04, pl)
    wiper(a, F, TOP, (.60, 1.125), (.00, 1.195), (.48, 1.235), pl)
    wiper(a, F, TOP, (-.05, 1.195), (-.58, 1.125), (-.08, 1.270), pl)
    # grille bars
    for z in (.684, .706, .728, .748):
        w = .335
        path = np.stack([np.linspace(-w, w, 30), np.full(30, z)], 1)
        if z == .706:
            sweep(a, F, FRONT, path, [(-.008, -.03), (.008, -.03), (.006, .003), (-.006, .003)], mat=ch)
        else:
            sweep(a, F, FRONT, path, [(-.003, -.04), (.003, -.04), (.002, -.010), (-.002, -.010)], mat=pl)
    for z in (.262, .288, .314, .338):
        path = np.stack([np.linspace(-.395, .395, 24), np.full(24, z)], 1)
        sweep(a, F, FRONT, path, [(-.004, -.045), (.004, -.045), (.003, -.012), (-.003, -.012)], mat=pl)
    # tailgate handle, rear wiper
    plate(a, F, REAR, ccw(rounded([(-.17, .838), (.17, .838), (.17, .864), (-.17, .864)], .008, .03)), .014, .005, -.002, .04, gl)
    P = REAR.hit(F, np.array([[0., 1.085]]))[0]
    lathe(a, [(0, .03), (.014, .03), (.018, .022), (.02, 0)], 16, 'z', pl, T_at(P, euler_to((0, -1, .1))))
    wiper(a, F, REAR, (-.05, 1.105), (-.46, 1.135), (0, 1.088), pl)
    # roof rails + aerial
    for sx in (-1, 1):
        Y = np.linspace(.10, -1.72, 26)
        P = TOP.hit(F, np.stack([np.full(26, sx * .565) + sx * .02 * np.sin(np.linspace(0, math.pi, 26)), Y], 1))
        lift = .034 * np.clip(np.minimum(np.arange(26), np.arange(26)[::-1]) / 2.0, 0, 1) ** .6 + .002
        pipe(a, P + np.array([0, 0, 1]) * lift[:, None], .011, 10, mat=pl)
        for i in (2, 13, 23):
            box(a, P[i] + [0, 0, .012], (.020, .055, .034), pl, .006)
    p = TOP.hit(F, np.array([[.0, -1.70]]))[0]
    lathe(a, [(0, .03), (.010, .028), (.018, .010), (.024, 0)], 16, 'z', pl, T_at(p))
    pipe(a, [p + [0, 0, .02], p + [0, -.14, .20], p + [.004, -.30, .40]], .0024, 6, mat=pl, step=.05)
    ctx.obj('trim', a, [D['plastic'], D['gloss'], D['chrome'], D['paint']], 38)
    # exhaust
    a = M()
    T = T_at((.48, -2.075, .205), euler_to((0, -1, -.12)))
    lathe(a, [(.020, -.25), (.024, -.25), (.024, .03), (.0205, .031), (.0195, .02), (.0195, -.2)], 20, 'z', 0, T)
    ctx.obj('exhaust', a, [noise_rough(pbr('minicar_exhaust', (.16, .11, .08), .6, .8), 50, .4, .9)], 40)

    # ---- outside mirrors
    mg = pbr('minicar_mirror_glass_ext', (.82, .85, .86), .03, 1.)
    P = Ls.hit(F, np.array([[.845, .985]]))[0]
    mount = (-P[0] + .003, P[1], P[2])
    for s_, nm in ((-1, 'mirror_L'), (1, 'mirror_R')):
        mirror_housing(ctx, nm, s_, mount, (mount[0] + .130, .825, 1.045), (.108, .075, .078), [D['plastic'], D['gloss'], mg], arm_z=.01, arm_r=(.05, .022))

    # ---- lamps
    FL, hl = q['FL'], q['hl']
    lens = glass('minicar_lampglass', (.93, .94, .90))
    lensw = glass('minicar_lampglass_broken', (.50, .48, .42), rough=.12)
    bulb = {-1: pbr('minicar_headlight_L', (1., .93, .8), .1, emit=(1., .84, .58), strength=10.),
            1: pbr('minicar_headlight_R', (.10, .10, .095), .25, emit=(1., .84, .58), strength=0.)}
    park = pbr('minicar_parklight', (1., .9, .7), .2, emit=(1., .80, .5), strength=2.)
    ind = {s_: pbr('minicar_indicator_' + nm, (.85, .30, .03), .2, emit=(1., .36, .02), strength=.15) for s_, nm in ((-1, 'L'), (1, 'R'))}
    crome = D['pocket']
    for s_ in (-1, 1):
        a = M()
        P, f, n, _ = patch(F, FL, offset2(hl, -.0012), .0015, .03)
        a.add(P, f, 0, n)
        Pr = [((-.545, 2.02, .712), .056, 1), ((-.690, 1.945, .722), .046, 1)]
        for p3, r, m_ in Pr:
            u = pts2(FL, [p3])
            p = FL.hit(F, u)[0]
            nn = normals_of(F, p[None])[0]
            d = unit(np.array([-.12, 1., 0.]))
            c = p - nn * .020 - d * .015
            T = T_at(c, euler_to(d))
            # parabolic reflector with bulb
            lathe(a, [(r, .004), (r * 1.03, .001), (r, -.002), (r * .82, -.022), (r * .5, -.036), (r * .2, -.042), (0, -.043)], 32, 'z', 2, T)
            lathe(a, [(0, .0), (.008, -.002), (.013, -.010), (.013, -.03), (0, -.04)], 18, 'z', 1, T)
            lathe(a, [(0, -.0155), (r * .55, -.0165), (r * .93, -.018)], 28, 'z', 1, T)
        u = pts2(FL, [(-.785, 1.83, .745)])
        p = FL.hit(F, u)[0]
        nn = normals_of(F, p[None])[0]
        a.merge(cutter(lathe, [(0, .010), (.016, .007), (.022, -.004), (.022, -.02), (0, -.02)], 18, 'z', 3), T_at(p - nn * .032, euler_to(nn)))
        # fog lamp
        p = FRONT.hit(F, np.array([[-.600, .300]]))[0]
        T = T_at(p + [0, -.020, 0], euler_to((-.10, 1, 0)))
        lathe(a, [(0, .004), (.030, .002), (.036, -.002)], 28, 'z', 0, T)
        lathe(a, [(.036, .000), (.042, .002), (.043, -.004), (.036, -.006), (.022, -.022), (0, -.026)], 28, 'z', 2, T)
        if s_ > 0:
            b = M()
            v, f, mm, nn = a.data()
            k = np.array([-1, 1, 1.])
            b.add(v * k, [t[::-1] for t in f], mm, nn * k)
            a = b
        ctx.obj('headlamp_' + ('L' if s_ < 0 else 'R'), a, [lens if s_ < 0 else lensw, bulb[s_], crome, ind[s_]], 35)
    red = (1., .03, .012)
    tl = pbr('minicar_taillight', (.55, .012, .01), .3, emit=red, strength=1.6)
    bk = pbr('minicar_brakelight', (.55, .012, .01), .3, emit=red, strength=.3)
    rv = pbr('minicar_reverselight', (.75, .75, .72), .3, emit=(1, .95, .85), strength=.0)
    lr = glass('minicar_taillens_red', (.80, .10, .07))
    lo = glass('minicar_taillens_amber', (.95, .45, .08))
    RL, rl = q['RL'], q['rl']
    zs_ = [(.70, .865, lr, 3), (.870, .945, None, 5), (.950, 1.055, None, 4), (1.060, 1.26, lr, 2)]
    a = M()
    u0, u1 = rl[:, 0].min(), rl[:, 0].max()
    for i, (z0, z1, _, inner) in enumerate(zs_):
        cell = clip_poly(offset2(rl, -.0012), z0, z1)
        P, f, n, _ = patch(F, RL, cell, .0012, .03)
        a.add(P, f, (0, 6, 1, 0)[i], n)
        plate(a, F, RL, offset2(cell, -.012), -.018, .002, -.03, .03, inner)
    b = M()
    b.merge(a)
    b.mirror()
    # right side indicator uses its own material
    v = np.concatenate(b.v)
    b.m = [7 if (m == 4 and v[fa[0]][0] > 0) else m for fa, m in zip(b.f, b.m)]
    ctx.obj('taillamps', b, [lr, lo, bk, tl, ind[-1], rv, lens, ind[1]], 35)

    # ---- plates (front one hangs a little crooked)
    yf = FRONT.hit(F, np.array([[0, .440]]))[0]
    numberplate(ctx, 'plate_front', 'plate_minicar.png', (.0, yf[1] + .018, .438), (math.pi / 2, math.radians(2.6), math.pi))
    yr = REAR.hit(F, np.array([[0, .760]]))[0]
    numberplate(ctx, 'plate_rear', 'plate_minicar.png', (0, yr[1] + .002, .760), (math.pi / 2 - .06, 0, 0))

    # ---- wheels: three with silver covers, front left lost its cover
    tm = noise_rough(pbr('minicar_tyre', (.020, .019, .018), .8, spec=.3), 30, .65, .95)
    st = noise_rough(pbr('minicar_steel', (.020, .019, .019), .55, .3), 40, .4, .75)
    cv = noise_rough(pbr('minicar_wheelcover', (.42, .42, .42), .4, .7), 25, .32, .6)
    dm = noise_rough(pbr('minicar_disc', (.17, .10, .06), .6, .7), 60, .4, .9)
    nut = pbr('minicar_nut', (.28, .24, .20), .45, .9)
    Rr, half = .206, .0975

    def cover(acc):
        holes = []
        for i in range(8):
            t = 2 * math.pi * i / 8
            holes.append(oval(.146 * math.cos(t), .146 * math.sin(t), .026, .019, t, 16))
        fx = lambda r: half * .80 + .010 * np.cos(np.clip(r / .20, 0, 1) * math.pi * 1.6) - .010 * sstep(.17, .208, r)
        holed_disc(acc, Rr + .002, holes, fx, .012, (2, 1), .016)
        lathe(acc, [(0, fx(0) + .006), (.028, fx(0) + .005), (.033, fx(0) - .002)], 28, mat=2)
        lathe(acc, [(Rr - .03, half * .35), (0, half * .35)], 32, mat=1)

    def steel(acc):
        holes = []
        for i in range(10):
            t = 2 * math.pi * i / 10
            holes.append(oval(.148 * math.cos(t), .148 * math.sin(t), .0165, .0165, 0, 14))
        fx = lambda r: half * .28 + .022 * bump(r, .105, .035) - .012 * sstep(.15, .19, r) + .006 * sstep(.05, .0, r)
        holed_disc(acc, Rr - .016, holes, fx, .006, (1, 1), .014)
        lathe(acc, [(0, half * .28 + .022), (.024, half * .28 + .020), (.030, half * .28 + .006)], 24, mat=4)
        for i in range(5):
            t = 2 * math.pi * i / 5
            x = fx(.058)
            lathe(acc, [(0, x + .014), (.007, x + .013), (.0105, x + .010), (.0105, x - .002)], 6, mat=4,
                  T=Matrix.Translation((0, .058 * math.cos(t), .058 * math.sin(t))))
    wm = [tm, st, cv, dm, nut]
    kw = dict(R=S.R, half=half, Rr=Rr)
    mr = wheel(ctx, 'wheelmesh_R', wm, extra=cover, **kw)
    ml = wheel(ctx, 'wheelmesh_L', wm, extra=cover, face_out=-1, **kw)
    mf = wheel(ctx, 'wheelmesh_steel', wm, extra=steel, face_out=-1, **kw)
    put_wheels(ctx, S, dict(FL=mf, FR=mr, RL=ml, RR=mr))

    # ---- roof sign
    z0 = TOP.hit(F, np.array([[0, -.02]]))[0][2]
    a = M()
    w, h, d = .245, .118, .075
    ring = lambda z, k, e: [(sx * (w - .02 * k) * e, -.02 + sy * (d - .035 * k) * e, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    sg = lambda p: sd_box(np.stack([p[:, 0] / (1 - .10 * (p[:, 2] / h)), (p[:, 1] + .02) / (1 - .42 * (p[:, 2] / h)), p[:, 2]], 1), (0, 0, h / 2), (w, d, h / 2), .016) * .8
    implicit(a, sg, (-.27, -.12, -.01), (.27, .08, .135), .014, 0, 2)
    for sx in (-1, 1):
        box(a, (sx * .17, -.02, -.006), (.06, .10, .016), 1, .004)
    ctx.obj('roofsign', a, [pbr('minicar_sign', (.85, .50, .02), .35, coat=.5, emit=(1., .55, .03), strength=.35), D['plastic']], 40, loc=(0, 0, z0 + .012))
    sm = pbr('minicar_sign_text', (.85, .50, .02), .35, coat=.5)
    g = NT(sm)
    it = g.n('TexImage')
    it.image = image('word_minicar.png', True)
    c = g.mix(it.outputs[0], (.85, .50, .02), (.006, .006, .006))
    g.L.new(c, g.b.inputs['Base Color'])
    g.L.new(c, g.b.inputs['Emission Color'])
    g.b.inputs['Emission Strength'].default_value = .35
    for s_, nm in ((1, 'front'), (-1, 'back')):
        zc = .060
        yy = -.02 + s_ * (d * (1 - .42 * zc / h) + .0012)
        nrm = (0, 1 * s_, .42 * d / h)
        o = quad(ctx, 'roofsign_text_' + nm, .40, .0787, sm, (0, 0, 0))
        o.matrix_basis = T_at((0, yy, z0 + .012 + zc), euler_to(nrm))
    minicar_interior(ctx, S, D, B)


def clip_poly(P, z0, z1):
    """clip a 2D polygon to z0..z1 (Sutherland-Hodgman) and make it dense"""
    for lim, keep in ((z0, 1), (z1, -1)):
        out = []
        n = len(P)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            ia, ib = keep * (a[1] - lim) >= 0, keep * (b[1] - lim) >= 0
            if ia:
                out.append(a)
            if ia != ib:
                t = (lim - a[1]) / (b[1] - a[1])
                out.append(a + (b - a) * t)
        P = np.array(out)
    return ccw(resample(P, .025))


def minicar_interior(ctx, S, D, B):
    F = S.F
    cloth = noise_rough(pbr('minicar_seat_cloth', (.050, .052, .058), .92, sheen=.25), 260, .85, .98, .25, .0012)
    g = NT(cloth)   # worn, sun-bleached patches
    tc = g.n('TexCoord')
    n = g.noise(tc.outputs['Object'], 5, 5, .65)
    g.L.new(g.mix(g.ramp(n, .48, .75), (.045, .047, .053), (.155, .145, .13)), g.b.inputs['Base Color'])
    seamm = pbr('minicar_seam', (.010, .010, .011), .9)
    dash_m = noise_rough(pbr('minicar_dash', (.060, .058, .056), .62), 160, .5, .75, .2, .0010)
    dash2 = noise_rough(pbr('minicar_dash_light', (.105, .098, .088), .68), 160, .55, .8, .2, .0010)
    black = D['gloss']
    chrome = D['chrome']
    tape = pbr('minicar_tape', (.36, .37, .38), .38, .55)
    hip = (.365, -.10, .640)
    sf = seat_field(w=.25, back_h=.60, back_w=.245, recline=15, bolster=.030, thick=.085, cush=.26, headw=.125, headz=.095)
    a = M()
    for sx in (-1, 1):
        T = T_at((sx * hip[0], hip[1], hip[2]))
        seat(a, sf, (0, 1, 2), T, step=.024)
        box(a, (sx * hip[0], hip[1] + .15, .37), (.40, .46, .14), 3, .02)
    # tape over a tear on the driver's backrest and cushion
    b = M()
    fr_b = Frame((0, .5, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0, 1.0)
    fr_c = Frame((0, 0, .6), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0, .9)
    tp = [(-.024, -.001), (.024, -.001), (.024, .0022), (-.024, .0022)]
    sweep(b, sf, fr_b, resample(np.array([(-.20, .46), (.05, .40)]), .02, False), tp, mat=4)
    sweep(b, sf, fr_b, resample(np.array([(-.13, .36), (-.02, .50)]), .02, False), tp, mat=4)
    sweep(b, sf, fr_c, resample(np.array([(.02, .34), (.20, .28)]), .02, False), tp, mat=4)
    a.merge(b, T_at((-hip[0], hip[1], hip[2])))
    rf = seat_field(w=.285, back_h=.50, back_w=.28, recline=18, bolster=.010, thick=.08, cush=.24, headz=.075, headw=.12)

    def bench(p):
        x = np.abs(p[:, 0])
        s1 = rf(np.stack([x - .325, p[:, 1], p[:, 2]], 1))
        c = sd_box(p, (0, .18, -.12), (.14, .23, .07), .04)
        ca, sa = math.cos(math.radians(18)), math.sin(math.radians(18))
        h = (p[:, 2] + .06) * ca - (p[:, 1] + .085) * sa
        t = (p[:, 2] + .06) * sa + (p[:, 1] + .085) * ca
        bk = sd_box(np.stack([p[:, 0], t, h], 1), (0, -.03, .26), (.14, .055, .29), .04)
        return smin(s1, smin(c, bk, .02), .015)
    b = M()
    implicit(b, bench, (-.72, -.50, -.22), (.72, .48, .80), .034, 0, 2)
    a.merge(b, T_at((0, -.90, .640)))
    ctx.obj('seats', a, [cloth, seamm, chrome, dash_m, tape], 40)
    ctx.empty('seat_driver', (-hip[0], hip[1], hip[2]))
    ctx.empty('seat_passenger', hip)

    # ---- dashboard
    prof = np.array([(1.30, .985), (1.0, 1.005), (.80, 1.010), (.70, .995), (.655, .955), (.660, .86), (.690, .76), (.74, .66), (.84, .56), (1.30, .56)])
    nT = unit(np.array([0, -.965, .262]))

    def dash(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        yy = y + .035 * (x / .7) ** 2
        d = sd_poly(prof, np.stack([yy, z], 1), .010)
        q_ = np.stack([x + .365, yy - .28 * np.maximum(z - 1.0, 0), z], 1)
        hood = sd_box(q_, (0, .735, .985), (.205, .130, .085), .035)
        hood = smax(hood, -sd_box(q_, (0, .585, .975), (.178, .075, .066), .03), .010)
        d = smin(d, hood, .03)
        st = sd_box(np.stack([x, y - .272 * (z - .78), z], 1), (0, .74, .755), (.142, .125, .225), .022)
        d = smin(d, st, .015)
        glove = sd_box(np.stack([x - .42, yy - .25 * (z - .78), z], 1), (0, .715, .775), (.20, .06, .075), .015)
        d = smin(d, glove, .006)
        return smax(d, F(np.stack([np.abs(x), y, z], 1)) + .045, .02)
    a = M()
    dm = lambda c: np.where((c[:, 2] < .845) & (np.abs(c[:, 0]) > .145), 1, 0)
    implicit(a, dash, (-.86, .52, .52), (.86, 1.32, 1.10), .025, 0, 2, dm)
    # console with gaiter and hand brake
    con = lambda p: smin(sd_box(p, (0, .28, .42), (.105, .40, .14), .03), sd_box(p, (0, -.20, .39), (.095, .22, .10), .03), .04)
    implicit(a, con, (-.14, -.46, .26), (.14, .72, .60), .026, 1, 2)
    fr = Frame((0, 0, 1.5), (1, 0, 0), (0, 1, 0), (0, 0, -1), 0, 1.4)
    ctx.obj('dash', a, [dash_m, dash2], 38)

    # everything mounted on the centre stack
    a = M()
    bk, sv, lt, wh, dk = 0, 1, 2, 3, 4
    Tm = lambda x, z, off=0.: T_at(st_point(dash, x, z) + st_n(dash, x, z) * off, euler_to(nT))
    for x in (-.066, .066):
        vent(a, Tm(x, .925, .004), .112, .062, (dk, bk), 5)
    # cassette radio
    T = Tm(0, .848, .004)
    box_T(a, T, (0, 0, 0), (.196, .062, .012), bk, .003)
    box_T(a, T, (0, .012, .0064), (.112, .0165, .0014), dk, .0)
    box_T(a, T, (0, .012, .0072), (.100, .0085, .0012), 5)          # slot
    box_T(a, T, (0, .0195, .0076), (.104, .0022, .0020), sv)
    box_T(a, T, (0, -.0095, .0066), (.074, .0145, .0012), 6)        # display
    for i in range(6):
        box_T(a, T, (-.0475 + i * .019, -.0245, .0070), (.0155, .0070, .0030), dk, .001)
    for x in (-.080, .080):
        lathe(a, [(0, .0195), (.0105, .0195), (.0120, .0180), (.0128, .0060)], 24, 'z', bk, T @ Matrix.Translation((x, -.004, 0)))
        lathe(a, [(.0128, .0062), (.0150, .0062), (.0150, .0070), (.0128, .0074)], 24, 'z', sv, T @ Matrix.Translation((x, -.004, 0)))
        box_T(a, T @ Matrix.Translation((x, -.004, 0)), (0, .007, .0197), (.0016, .007, .0008), wh)
    # heater panel
    T = Tm(0, .765, .003)
    box_T(a, T, (0, 0, 0), (.205, .066, .008), bk, .003)
    for x in (-.066, 0, .066):
        t = T @ Matrix.Translation((x, .002, .004))
        for k in range(9):
            an = math.radians(-130 + 260 * k / 8)
            box_T(a, t, (.0245 * math.sin(an), .0245 * math.cos(an), .0004), (.0022, .0022, .0006), 7 if (x < 0 and k > 4) else wh)
        lathe(a, [(0, .016), (.0145, .016), (.0165, .0145), (.0180, 0)], 24, 'z', dk, t)
        box_T(a, t, (0, .009, .0164), (.0022, .012, .0012), wh)
    # switches and ash tray
    T = Tm(0, .702, .003)
    for i in range(4):
        box_T(a, T, (-.062 + i * .0415, 0, 0), (.035, .022, .010), bk, .003)
        box_T(a, T, (-.062 + i * .0415, .004, .0052), (.010, .002, .0008), (7, wh, wh, 8)[i])
    T = Tm(0, .635, .003)
    box_T(a, T, (0, 0, 0), (.16, .052, .010), dk, .005)
    box_T(a, T, (0, .015, .006), (.05, .006, .006), bk, .002)
    # outer vents and glove box lid
    for sx in (-1, 1):
        x = sx * .655
        p = st_point(dash, x, .925)
        vent(a, T_at(p + st_n(dash, x, .925) * .004, euler_to(st_n(dash, x, .925))), .105, .062, (dk, bk), 5)
    p = st_point(dash, .42, .835)
    box_T(a, T_at(p + st_n(dash, .42, .835) * .001, euler_to(st_n(dash, .42, .835))), (0, 0, 0), (.055, .016, .010), bk, .003)
    # pedals
    for x, w in ((-.47, .055), (-.37, .055), (-.27, .040)):
        box(a, (x, 1.00, .43), (w, .014, .07), bk, .005, rot=(-.5, 0, 0))
        pipe(a, [(x, 1.01, .43), (x, 1.10, .60)], .007, 6, mat=sv)
    ctx.obj('dash_parts', a, [black, chrome, dash2, pbr('minicar_print', (.75, .74, .70), .5, emit=(1., .62, .25), strength=.35), dash_m, pbr('minicar_slot', (.002, .002, .002), .9, spec=.05),
                              pbr('minicar_radio_display', (.01, .02, .005), .2, emit=(.45, 1., .15), strength=.9),
                              pbr('minicar_print_red', (.7, .03, .02), .5), pbr('minicar_warnlight', (.8, .3, .02), .3, emit=(1., .4, .03), strength=2.5)], 38)

    # ---- instrument cluster
    nI = unit(np.array([0, -.95, .31]))
    T = T_at((-.365, .634, .974), euler_to(nI))
    a = M()
    box_T(a, T, (0, 0, -.012), (.350, .125, .020), 0, .004)
    for x, y, r in ((-.062, 0, .052), (.062, 0, .052), (-.146, -.006, .030), (.146, -.006, .030)):
        lathe(a, [(r * 1.02, -.001), (r * 1.02, .004), (r * 1.08, .005), (r * 1.10, .001)], 36, 'z', 1, T @ Matrix.Translation((x, y, 0)))
    for i in range(5):
        box_T(a, T, (-.032 + i * .016, -.053, .0005), (.007, .004, .001), 2 if i == 1 else 0)
    ctx.obj('cluster', a, [black, chrome, bpy.data.materials['minicar_warnlight']], 38)
    needle = pbr('minicar_needle', (.8, .10, .02), .4, emit=(1., .13, .02), strength=1.2)
    for nm, x, y, r, fn, an in (('rpm', -.062, 0, .052, 'dial_rpm.png', 60), ('speed', .062, 0, .052, 'dial_speed.png', 20),
                                ('temp', -.146, -.006, .030, 'dial_temp.png', -70), ('fuel', .146, -.006, .030, 'dial_fuel.png', 112)):
        m = tex_emit('minicar_dial_' + nm, fn, .55, .3, .6)
        a = M()
        k = 40
        t = np.linspace(0, 2 * math.pi, k, endpoint=False)
        me = bpy.data.meshes.new('minicar_dial_' + nm)
        me.from_pydata([(r * math.cos(i), r * math.sin(i), 0) for i in t], [], [list(range(k))])
        uv = me.uv_layers.new(name='UVMap')
        for i, tt in enumerate(t):
            uv.data[i].uv = (.5 + .5 * math.cos(tt), .5 + .5 * math.sin(tt))
        me.materials.append(m)
        o = ctx.link(bpy.data.objects.new('minicar_dial_' + nm, me))
        o.matrix_basis = T @ Matrix.Translation((x, y, .0006))
        a = M()
        a.add([(-.0016, -.10 * r, 0), (.0016, -.10 * r, 0), (.0007, .80 * r, 0), (-.0007, .80 * r, 0)], [(0, 1, 2, 3)], 0)
        lathe(a, [(0, .0022), (r * .10, .0018), (r * .13, 0)], 16, 'z', 1)
        o = ctx.obj('needle_' + nm, a, [needle, black], 40)
        o.rotation_mode = 'XYZ'
        o.matrix_basis = T @ Matrix.Translation((x, y, .0022)) @ Matrix.Rotation(math.radians(an), 4, 'Z')

    steering_wheel(ctx, 'steeringwheel', [dash_m, black, chrome], .190, (-hip[0], .425, .905), 62, 'old')

    # ---- gear stick (origin at the pivot) and hand brake
    a = M()
    lathe(a, [(.052, .0), (.048, .010), (.040, .022), (.036, .030), (.030, .044), (.026, .050), (.019, .064), (.014, .070), (.0, .072)], 20, 'z', 0)
    pipe(a, [(0, 0, .05), (0, -.012, .12), (0, -.030, .185)], .0055, 8, mat=1, step=.03)
    lathe(a, [(0, .034), (.012, .032), (.020, .024), (.0225, .012), (.020, 0), (.013, -.010), (.009, -.018), (0, -.018)], 24, 'z', 2, T_at((0, -.033, .195), euler_to((0, -.16, 1), (0, 1, 0))))
    ctx.obj('gearstick', a, [pbr('minicar_gaiter', (.018, .017, .017), .75), chrome, black], 50, loc=(0, .335, .552))
    a = M()
    pipe(a, [(.0, -.06, .50), (.0, .02, .535), (.0, .10, .562)], .013, 10, mat=0, step=.02)
    lathe(a, [(0, .012), (.006, .011), (.007, 0)], 10, 'z', 1, T_at((0, .103, .563), euler_to((0, .95, .3))))
    ctx.obj('handbrake', a, [black, chrome], 40)

    # ---- taximeter on the dash top
    T = T_at((.035, .735, 1.052), euler_to((-.16, -1, .22)))
    a = M()
    box_T(a, T, (0, 0, -.030), (.175, .076, .064), 0, .006, 3)
    box_T(a, T, (0, .006, .0026), (.150, .052, .003), 1, .001)
    for i in range(5):
        box_T(a, T, (-.058 + i * .029, -.029, .003), (.021, .009, .004), 2 if i else 3, .0015)
    box(a, (.035, .765, 1.012), (.08, .06, .02), 0, .004)
    ctx.obj('taxameter', a, [dash_m, black, dash2, bpy.data.materials['minicar_print_red']], 38)
    o = quad(ctx, 'taxameter_display', .128, .044, tex_emit('minicar_taxameter_display', 'taxameter.png', 2.2, .15, .1), (0, 0, 0))
    o.matrix_basis = T @ Matrix.Translation((0, .006, .0046))

    # ---- CB radio under the stack, handset on a hook to the right
    a = M()
    T = T_at((.0, .625, .575), euler_to((0, -1, .12)))
    box_T(a, T, (0, 0, -.05), (.185, .046, .12), 0, .004)
    box_T(a, T, (0, 0, .0105), (.180, .042, .003), 1, .001)
    lathe(a, [(0, .024), (.010, .024), (.012, .010)], 18, 'z', 0, T @ Matrix.Translation((-.066, -.003, 0)))
    lathe(a, [(0, .022), (.007, .022), (.009, .010)], 18, 'z', 0, T @ Matrix.Translation((-.040, -.003, 0)))
    box_T(a, T, (.012, .004, .0125), (.034, .018, .001), 2)
    for i in range(3):
        box_T(a, T, (.046 + i * .016, .004, .013), (.011, .009, .004), 0, .001)
    lathe(a, [(0, .024), (.007, .024), (.009, .012)], 14, 'z', 1, T @ Matrix.Translation((.080, -.010, 0)))
    ctx.obj('cb_radio', a, [black, dash2, bpy.data.materials['minicar_warnlight']], 38)
    hp = np.array([.185, .628, .800])
    a = M()
    hs = lambda p: smin(sd_box(np.stack([p[:, 0] / (1 + .9 * p[:, 1]), p[:, 1], p[:, 2]], 1), (0, .004, 0), (.029, .044, .016), .013),
                        sd_box(p, (0, .030, .004), (.031, .020, .015), .013), .012)
    implicit(a, hs, (-.045, -.055, -.025), (.045, .065, .030), .0068, 0, 1)
    for i in range(5):
        box(a, (0, .044 - i * .0055, .0186), (.036, .0022, .002), 1)
    box(a, (-.0325, .004, 0), (.007, .040, .014), 1, .003)
    ob = ctx.obj('cb_handset', a, [black, dash2], 45)
    ob.matrix_basis = T_at(hp, euler_to(unit(np.array([.05, -1, .22]))))
    # coiled lead
    t = np.linspace(0, 1, 420)
    A, Bp = hp + [0, .0, -.050], np.array([.080, .612, .562])
    mid = np.array([.165, .575, .555])
    C = ((1 - t) ** 2)[:, None] * A + (2 * t * (1 - t))[:, None] * mid + (t ** 2)[:, None] * Bp
    tt = unit(np.gradient(C, axis=0))
    s1 = unit(np.cross(tt, [1, 0, .2]))
    s2 = np.cross(tt, s1)
    env = np.clip(np.minimum(t, 1 - t) / .08, 0, 1) * .0085
    ph = t * 2 * math.pi * 26
    a = M()
    pipe(a, C + (s1 * np.cos(ph)[:, None] + s2 * np.sin(ph)[:, None]) * env[:, None], .0022, 5, mat=0)
    ctx.obj('cb_cable', a, [black], 60)

    # ---- inner mirror + air freshener
    eye = np.array([-.33, .0, 1.29])
    mp = np.array([0, .47, 1.405])
    nrm = unit(unit(eye - mp) + unit(np.array([0, -1, -.03])))
    T = T_at(mp, euler_to(nrm))
    b = M()
    c = M()
    implicit(c, lambda p: sd_box(p, (0, 0, -.014), (.122, .034, .0145), .012), (-.145, -.055, -.04), (.145, .055, .02), .0085, 0, 1)
    b.merge(c, T)
    topp = TOP.hit(F, np.array([[0, .50]]))[0]
    pipe(b, [mp + [0, .02, .0], mp + [0, .035, .04], topp - [0, 0, .004]], .008, 10, mat=0)
    lathe(b, [(0, .014), (.018, .012), (.024, .0)], 18, 'z', 0, T_at(topp - [0, .004, .002], euler_to((0, -.55, -.83), (0, 1, 0))))
    ctx.obj('mirror_inner', b, [D['plastic']], 40)
    po = ccw(rounded([(-.116, -.029), (.116, -.029), (.116, .029), (-.116, .029)], .014, .02))
    V, f = cdt(po, .05)
    a = M()
    a.add(np.c_[V, np.zeros(len(V))], f, 0)
    o = ctx.obj('mirror_glass', a, [pbr('minicar_mirror_glass', (.88, .89, .88), .0, 1.)], 0)
    o.matrix_basis = T @ Matrix.Translation((0, 0, .0012))
    # tree: 2D outline, extruded; origin at the top of the string
    tr = [(0, .0)]
    lv = [(.010, -.018), (.006, -.018), (.017, -.034), (.010, -.034), (.0245, -.052), (.0145, -.052), (.031, -.072), (.006, -.072), (.006, -.080), (.016, -.080), (.016, -.092)]
    P2 = np.array(tr + lv + [(-x, y) for x, y in lv[::-1]]) * 1.15
    P2 = ccw(P2)
    a = M()
    V, f = cdt(P2, .5)
    k = len(P2)
    L_ = .075
    top_ = np.c_[V[:, 0], np.full(len(V), -.0018), V[:, 1] - L_]
    bot_ = top_ + [0, .0036, 0]
    a.add(np.concatenate([top_, bot_]), f + [[i + len(V) for i in t_[::-1]] for t_ in f] +
          [(i, i + len(V), (i + 1) % k + len(V), (i + 1) % k) for i in range(k)], 0)
    pipe(a, [(0, 0, 0), (0, 0, -L_ - .004)], .0009, 5, mat=1)
    ctx.obj('airfreshener', a, [pbr('minicar_airfreshener', (.012, .085, .024), .85, spec=.2), pbr('minicar_string', (.7, .68, .6), .8)], 30,
            loc=tuple(mp + [.018, .0, -.030]), rot=(0, 0, math.radians(12)))

    # ---- door cards with window cranks
    a = M()
    Fa = lambda p: F(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1))
    arm = lambda p: sd_box(p, (-.745, .24, .800), (.055, .30, .026), .022)
    implicit(a, lambda p: smax(arm(p), Fa(p) + .050, .01), (-.86, -.12, .74), (-.66, .58, .86), .024, 0, 1)
    arm2 = lambda p: sd_box(p, (-.745, -.60, .800), (.050, .24, .026), .022)
    implicit(a, lambda p: smax(arm2(p), Fa(p) + .050, .01), (-.86, -.90, .74), (-.66, -.30, .86), .024, 0, 1)
    for y0, y1 in ((-.13, .92), (-.95, -.18)):
        n = 16
        Y = np.linspace(y0, y1, n)
        P = Ls_hit(F, Y, np.full(n, .925)) + np.array([.095, 0, 0])
        loft(a, [[(p[0] + u, p[1], p[2] + v) for u, v in ((-.02, -.03), (.010, -.03), (.016, 0), (.008, .020), (-.02, .024))] for p in P], 1)
    for y in (.33, -.55):
        x = Ls_hit(F, [y], [.70])[0][0] + .092
        lathe(a, [(0, .018), (.018, .016), (.022, 0)], 16, 'z', 1, T_at((x, y, .70), euler_to((1, 0, 0))))
        pipe(a, [(x + .014, y, .70), (x + .022, y - .05, .685), (x + .022, y - .095, .672)], .006, 8, mat=2)
        lathe(a, [(0, .030), (.009, .029), (.011, .020), (.009, .0), (0, .0)], 12, 'z', 1, T_at((x + .022, y - .095, .672), euler_to((1, 0, 0))))
        lathe(a, [(0, .003), (.062, .003), (.070, 0)], 28, 'z', 1, T_at((Ls_hit(F, [y + .28], [.52])[0][0] + .088, y + (.28 if y > 0 else .0), .52), euler_to((1, 0, 0))))
    a.mirror()
    ctx.obj('doorcards', a, [dash2, dash_m, chrome], 40)

    cabin_light(ctx, (0, .10, 1.555), 5.0)
    cam_empty(ctx, 'cam_mirror', (-.20, .06, 1.33), tuple(mp))
    cam_empty(ctx, 'cam_dash', (.0, .82, 1.27), (0, -.4, 1.04))
    cam_empty(ctx, 'cam_front', (0, 2.0, 1.50), (0, 0, 1.08))


def st_point(f, x, z, y0=.40):
    return Frame((0, y0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0, .7).hit(f, np.array([[x, z]]))[0]


def st_n(f, x, z):
    p = st_point(f, x, z)
    n = normals_of(f, p[None])[0]
    n[0] *= .3
    return unit(n)


# ================================================================ SPORT (background car)

class SportShape:
    """small rear-engined coupe: 4.29 x 1.72 x 1.30 m, wheelbase 2.27"""
    yf, yr = 1.165, -1.105
    R = .312
    track = .712
    lamp = np.array([.585, 1.905, .672])

    def __init__(s):
        s.P = Curve1([(-2.4, .66), (-2.14, .735), (-1.8, .80), (-1.4, .842), (-1.1, .852), (-.7, .832), (-.2, .806), (.4, .800), (.9, .812),
                      (1.2, .818), (1.6, .800), (1.9, .765), (2.14, .715), (2.4, .64)], .09)
        s.S = Curve1([(-.60, .15), (-.52, .080), (-.42, .042), (-.30, .020), (-.14, .003), (0, .0), (.10, .012), (.18, .040), (.26, .085),
                      (.34, .15), (.5, .32)], .02)
        s.H = Curve1([(-2.4, .46), (-2.14, .575), (-1.95, .690), (-1.7, .800), (-1.4, .872), (-1.0, .905), (0, .905), (.8, .902), (.95, .884), (1.2, .838),
                      (1.5, .772), (1.75, .702), (1.95, .625), (2.10, .55), (2.3, .42)], .06)
        s.Yf = Curve1([(.05, 1.98), (.18, 2.06), (.28, 2.115), (.36, 2.140), (.47, 2.142), (.515, 2.120), (.56, 2.075), (.66, 2.02), (.8, 1.92), (1., 1.7)], .014)
        s.Yr = Curve1([(.05, -1.95), (.18, -2.04), (.28, -2.105), (.36, -2.140), (.48, -2.143), (.525, -2.125), (.57, -2.085), (.70, -2.055), (.82, -2.00), (1., -1.8)], .014)
        s.R0 = Curve1([(1.2, .72), (1.0, .80), (.83, .905), (.70, 1.005), (.55, 1.115), (.40, 1.210), (.25, 1.268), (.05, 1.298), (-.15, 1.302), (-.4, 1.283),
                       (-.7, 1.222), (-1.0, 1.125), (-1.3, 1.000), (-1.6, .862), (-1.9, .71), (-2.2, .55)], .06)
        s.B = Curve1([(1.2, .58), (.9, .635), (.5, .690), (.1, .708), (-.3, .704), (-.7, .672), (-1.1, .600), (-1.5, .490), (-1.9, .36), (-2.3, .22)], .10)
        s.T = Curve1([(.6, -.03), (.82, 0), (.90, .010), (1.0, .045), (1.1, .095), (1.2, .160), (1.3, .25), (1.5, .45)], .02)

    def low(s, p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        w = s.P(y) - s.S(z - .60)
        rf = np.hypot(y - s.yf, z - s.R)
        rr = np.hypot(y - s.yr, z - s.R)
        w = w + .012 * bump(rf, .355, .045) + .014 * bump(rr, .365, .05)
        w = w + .030 * np.exp(-((y - s.yr) / .42) ** 2 - ((z - .56) / .17) ** 2) + .010 * np.exp(-((y - s.yf) / .36) ** 2 - ((z - .58) / .15) ** 2)
        side = x - w
        fend = (.085 * sstep(.75, 1.75, y) + .012) * bump(x, .600, .135) * sstep(.70, 1.0, y) * sstep(2.10, 1.95, y)
        hip = .03 * bump(x, .60, .16) * bump(y, -1.25, .45)
        top = (z - (s.H(y) - .05 * (x / .8) ** 2 - .05 * sstep(.62, .9, x) + fend + hip)) / np.sqrt(1 + s.H.d(y) ** 2)
        front = (y - (s.Yf(z) - .16 * x ** 2 - .55 * np.maximum(x - .42, 0) ** 2)) * .96
        rear = ((s.Yr(z) + .17 * x ** 2 + .50 * np.maximum(x - .42, 0) ** 2) - y) * .96
        a = smax(side, top, .12)
        a = smax(a, front, .10)
        a = smax(a, rear, .12)
        return smax(a, .150 + .05 * sstep(-1.5, -2.1, y) - z, .05)

    def lampaxis(s):
        return unit(np.array([.06, .93, .36])), unit(np.array([-.02, 1., -.10]))

    def F(s, p):
        q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        x, y, z = q.T
        n, ax = s.lampaxis()
        d = q - s.lamp
        t = d @ ax
        r = np.linalg.norm(d - t[:, None] * ax, axis=1)
        tube_ = smax(r - (.112 + .03 * np.clip(-t, 0, 1)), d @ n, .008)
        tube_ = smax(tube_, -t - .75, .05)
        a = smin(s.low(q), tube_, .06 + .05 * np.clip(-t * 2, 0, 1))
        side = (x - (s.B(y) - s.T(z))) * .92
        cr = .05 + .07 * sstep(.1, .7, y) + .05 * sstep(-.6, -1.4, y)
        top = (z - (s.R0(y) - cr * (x / .6) ** 2)) / np.sqrt(1 + s.R0.d(y) ** 2)
        g = smax(smax(side, top, .13), .6 - z, .02)
        return smin(a, g, .022 + .11 * sstep(-.55, -1.3, y))

    def mesh(s, step=.045):
        xs = sym(.98, step, [(.60, .10, step * .7)])
        ys = spacing(-2.28, 2.28, step, [(1.95, .20, step * .55), (-2.05, .14, step * .55)])
        zs = spacing(.05, 1.38, step * .85, [(.66, .13, step * .6), (.905, .03, step * .5)])
        return surface_nets(s.F, xs, ys, zs, None, relax=1)


def build_sport():
    ctx = Ctx('sport')
    S = SportShape()
    F = S.F
    D = {}
    D['paint'] = paint('sport_paint', (.46, .47, .48), rough=.32, metal=.85, coat=1., coat_rough=.015, flake=.25)
    D['gap'] = pbr('sport_gap', (.005, .005, .005), .85, spec=.1)
    D['gloss'] = pbr('sport_black', (.010, .010, .010), .25)
    D['plastic'] = pbr('sport_rubber', (.018, .018, .018), .65)
    D['liner'] = pbr('sport_headliner', (.05, .048, .045), .95)
    D['card'] = pbr('sport_doorcard', (.030, .029, .028), .6)
    D['carpet'] = pbr('sport_carpet', (.018, .018, .018), .97)
    D['pocket'] = pbr('sport_lamp_chrome', (.65, .66, .68), .12, 1.)
    D['chrome'] = pbr('sport_chrome', (.68, .69, .71), .14, 1.)
    mats = [D[k] for k in ('paint', 'gap', 'gloss', 'plastic', 'liner', 'card', 'carpet', 'pocket', 'chrome')]
    B = Body(ctx, S, mats, .060)
    Ls = L2(-1)
    ys = np.array([.73, .65, .52, .38, .22, 0, -.25, -.50, -.75, -.92])
    top = smooth_path(np.stack([ys, S.R0(ys) - .118 + .012 * sstep(.4, .73, ys)], 1), .03)
    top = np.concatenate([top, [(-1.04, .985), (-1.055, .955)]])
    bot = smooth_path([(.73, .866), (.3, .888), (-.3, .902), (-1.055, .925)], .04)
    P = np.concatenate([top[::2], [top[-1]], bot[::-1][::2]])
    dlo = ccw(rounded(P, .012, .025))
    outline = offset2(dlo, .009)

    def window(y0, y1, t0=0., t1=0., r=(.03,) * 4):
        t, b = clip_y(top, y0 + t0, y1 + t1), clip_y(bot, y0, y1)
        t[:, 1] -= .009
        b[:, 1] += .009
        P = np.concatenate([b, t[::-1]])
        R = np.zeros(len(P))
        R[0], R[len(b) - 1], R[len(b)], R[-1] = r
        return ccw(rounded(P, list(R), .03))
    wins = [window(-.335, .690, -.03, -.03, (.02, .004, .004, .02)), window(-1.02, -.375, .005, -.03, (.01, .02, .02, .01))]
    ws = sym2_([(0, .818), (.25, .812), (.46, .782), (.590, .700), (.575, .62), (.535, .44), (.505, .345), (.44, .318), (.2, .300), (0, .297)],
               [0, .3, .2, .03, 0, .3, .04, .1, .3, 0])
    rw = sym2_([(0, -.560), (.30, -.565), (.435, -.600), (.425, -.85), (.375, -1.13), (.26, -1.20), (0, -1.225)], [0, .3, .05, .3, .06, .2, 0])

    def cab(p):
        q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        x, y, z = q.T
        a = F(q) + .030 + .05 * sstep(.92, .82, z)
        fl = .235 + .42 * sstep(-.60, -.72, y)
        a = smax(a, fl - z, .03)
        a = smax(a, y - (.90 - .14 * sstep(.44, .52, x)), .03)
        return smax(a, -1.25 - y, .03)

    def cabmat(c, n):
        m = np.full(len(c), CARD)
        m[c[:, 2] > .93] = LINER
        m[(n[:, 2] < -.7) | (c[:, 2] < .30)] = CARPET
        return m
    B.cavity(cab, (-.90, -1.35, .15), (.90, 1.0, 1.32), .06, cabmat)
    B.wells(.036, .50)
    for w in wins:
        B.opening(Ls, w, mirror=True, inn=.10, mat=PLASTIC)
    B.opening(TOP, ws, inn=.13, out=.05, mat=PLASTIC)
    B.opening(TOP, rw, inn=.11, out=.05, mat=PLASTIC)
    # round headlamps
    n, ax = S.lampaxis()
    c = cutter(lathe, [(0, .05), (.094, .05), (.094, -.03), (.070, -.075), (0, -.085)], 40, 'z', POCKET, T_at(S.lamp, euler_to(n)), mirror=True)
    B.cut(c)
    intake = sym2_([(0, .215), (.36, .215), (.34, .285), (0, .290)], [0, .02, .02, 0])
    B.opening(FRONT, intake, mat=PLASTIC, inn=.06, out=.05, step=.05, taper=.05)
    tail = sym2_([(0, .592), (.60, .600), (.735, .612), (.735, .690), (.60, .688), (0, .682)], [0, .3, .015, .015, .3, 0])
    B.opening(REAR, tail, mat=POCKET, inn=.04, out=.05, step=.05, taper=.02)
    g = dict(w=.0024, ch=.0015, depth=.018)
    B.gap(Ls, outline, True, closed=True, w=.0015, ch=0, depth=.012)
    door = rounded([(.735, .866), (.745, .70), (.725, .45), (.695, .27), (.65, .235), (-.27, .235), (-.325, .27), (-.352, .55), (-.352, .900)],
                   [0, .4, .5, .08, .05, .05, .2, .3, 0], .035, False)
    B.gap(Ls, door, True, ext=.01, **g)
    hood = [(0, 1.955), (.25, 1.945), (.38, 1.88), (.455, 1.65), (.495, 1.35), (.520, 1.05), (.515, .93), (.25, .945), (0, .948)]
    hp = np.array(hood + [(-a, b) for a, b in hood[::-1][1:-1]])
    B.gap(TOP, rounded(hp, [0, .3, .12, .4, .4, .2, .03, .3, 0, .3, .03, .2, .4, .4, .12, .3], .04), closed=True, **g)
    lid = [(0, -1.32), (.36, -1.325), (.475, -1.62), (.50, -1.70)]
    lp = np.array([(-a, b) for a, b in lid[::-1][:-1]] + lid)
    B.gap(TOP, rounded(lp, [0, .2, .08, 0, .08, .2, 0], .04, False), **g)
    for z, fr_, r_ in ((.522, FRONT, .72), (.530, REAR, .72)):
        B.gap(fr_, np.stack([np.linspace(-r_, r_, 50), np.full(50, z)], 1), w=.004, ch=.001, depth=.02)
    B.gap(Ls, np.array([(y, .522) for y in np.linspace(1.525, 2.02, 18)]), True, w=.004, ch=.001, depth=.02)
    B.gap(Ls, np.array([(y, .530) for y in np.linspace(-1.47, -2.02, 18)]), True, w=.004, ch=.001, depth=.02)
    B.gap(Ls, np.array([(y, .200) for y in np.linspace(-.80, .86, 40)]), True, w=.0014, ch=0, depth=.01)

    def classify(c, n, m, on):
        x, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]
        m = m.copy()
        o = (on == 1) & (m == PAINT)
        m[o & (np.abs(n[:, 0]) > .4) & inside2(outline, c[:, 1:3])] = PLASTIC
        m[o & (n[:, 2] < -.6)] = PLASTIC
        m[o & (z < .200)] = PLASTIC
        return m
    B.gap(Ls, np.array([(y, .200) for y in np.linspace(1.50, 1.98, 14)]), True, w=.0014, ch=0, depth=.01)
    B.gap(Ls, np.array([(y, .200) for y in np.linspace(-1.44, -1.98, 14)]), True, w=.0014, ch=0, depth=.01)
    B.gap(FRONT, np.array([(x, .200) for x in np.linspace(-.72, .72, 40)]), w=.0014, ch=0, depth=.01)
    B.gap(REAR, np.array([(x, .200) for x in np.linspace(-.72, .72, 40)]), w=.0014, ch=0, depth=.01)
    B.finish(classify)

    # ---- glass
    gc = glass('sport_glass', (.76, .82, .80))
    a = M()
    for w in wins:
        P, f, nn, _ = patch(F, Ls, offset2(w, -.0015), -.004, .08)
        a.add(P, f, 0, nn)
    a.mirror()
    ctx.obj('glass_side', a, [gc], 0)
    for nm, po in (('glass_front', ws), ('glass_rear', rw)):
        a = M()
        P, f, nn, _ = patch(F, TOP, offset2(po, -.0015), -.003, .08)
        a.add(P, f, 0, nn)
        ctx.obj(nm, a, [gc], 0)

    # ---- trim
    a = M()
    rub, blk, chm, pnt = 0, 1, 2, 3
    prof = [(-.0055, -.002), (-.0042, .0042), (.0042, .0042), (.0055, -.002)]
    sweep(a, F, Ls, resample(outline[::2], .05), prof, True, chm)
    arch_lips(a, F, S, .036, pnt)
    h = np.stack([np.linspace(-.29, -.13, 10), np.full(10, .795)], 1)
    P = Ls.hit(F, h)
    pipe(a, P + normals_of(F, P) * (.006 + .020 * np.sin(np.linspace(0, math.pi, 10)) ** .5)[:, None], .008, 8, mat=chm)
    plate(a, F, FRONT, ccw(rounded([(-.70, .405), (0.001, .405), (0.001, .452), (-.70, .452)], .006, .04)), .012, .005, -.004, .04, rub)
    plate(a, F, REAR, ccw(rounded([(-.70, .405), (0.001, .405), (0.001, .455), (-.70, .455)], .006, .04)), .012, .005, -.004, .04, rub)
    plate(a, F, FRONT, ccw(rounded([(-.68, .335), (-.50, .335), (-.50, .378), (-.68, .378)], .006, .03)), .003, .002, -.004, .04, 4)
    a.mirror()
    for po in (ws, rw):
        sweep(a, F, TOP, po[::2], prof, True, chm)
    wiper(a, F, TOP, (.50, .765), (.02, .800), (.42, .835), rub)
    wiper(a, F, TOP, (-.02, .798), (-.48, .770), (-.02, .845), rub)
    # engine grille
    gr = ccw(rounded([(-.33, -1.375), (.33, -1.375), (.36, -1.555), (-.36, -1.555)][::-1], .02, .04))
    plate(a, F, TOP, gr, .003, .002, -.004, .05, blk)
    for i in range(9):
        y = -1.392 - i * .0185
        path = np.stack([np.linspace(-.325, .325, 14), np.full(14, y)], 1)
        sweep(a, F, TOP, path, [(-.0035, .001), (.0035, .004), (.0030, .010), (-.0040, .007)], mat=blk)
    # ducktail bolted onto the engine lid, rubber lip
    zl = lambda y: float(TOP.hit(F, np.array([[0, y]]))[0][2])
    tp_ = np.array([(-1.60, zl(-1.60) - .012), (-1.72, zl(-1.72) + .020), (-1.84, zl(-1.84) + .072), (-1.945, zl(-1.945) + .150), (-1.962, zl(-1.945) + .146),
                    (-1.975, zl(-1.945) + .10), (-1.985, zl(-1.95) + .02), (-1.98, zl(-1.95) - .06), (-1.75, zl(-1.75) - .05)])
    def duck(p):
        x = np.abs(p[:, 0])
        d = sd_poly(tp_, np.stack([p[:, 1] - .13 * x ** 2, p[:, 2] + .09 * x ** 2 + .10 * np.maximum(x - .4, 0)], 1), .003)
        return smax(d, x - .600 + .25 * np.maximum(-1.80 - p[:, 1], 0) * 0, .035)
    implicit(a, duck, (-.66, -2.03, .55), (.66, -1.52, .92), .026, pnt, 1)
    X = np.linspace(-.570, .570, 30)
    pipe(a, np.stack([X, -1.957 + .13 * X ** 2, zl(-1.945) + .151 - .09 * X ** 2 - .10 * np.maximum(np.abs(X) - .4, 0)], 1), .008, 8, mat=rub)
    # twin tail pipes
    for x in (-.52, -.45):
        lathe(a, [(.018, -.20), (.0225, -.20), (.0225, .02), (.0195, .021), (.0185, -.15), (0, -.15)], 18, 'z', chm, T_at((x, -2.085, .215), euler_to((0, -1, 0))))
    am = pbr('sport_indicator', (.85, .30, .03), .2, emit=(1., .36, .02), strength=.3)
    ctx.obj('trim', a, [D['plastic'], D['gloss'], D['chrome'], D['paint'], am], 40)
    # mirrors
    P = Ls.hit(F, np.array([[.60, .855]]))[0]
    mount = (-P[0] + .003, P[1], P[2])
    pm = pbr('sport_mirror_paint', (.46, .47, .48), .32, .85, coat=1.)
    for s_, nm in ((-1, 'mirror_L'), (1, 'mirror_R')):
        mirror_housing(ctx, nm, s_, mount, (mount[0] + .100, .585, .935), (.085, .060, .055), [pm, D['plastic'], pbr('sport_mirror_glass_' + nm[-1], (.85, .87, .9), .02, 1.)])

    # ---- lamps
    lens = glass('sport_lampglass', (.95, .96, .96))
    for s_, nm in ((-1, 'L'), (1, 'R')):
        hl = pbr('sport_headlight_' + nm, (1., .95, .85), .1, emit=(1., .87, .66), strength=8.)
        a = M()
        T = T_at(S.lamp, euler_to(n))
        lathe(a, [(.092, -.02), (.098, .004), (.106, .006), (.110, .001), (.111, -.010)], 44, 'z', 0, T)
        lathe(a, [(.092, .003), (.070, .014), (.040, .021), (0, .024)], 40, 'z', 1, T)
        lathe(a, [(.092, -.006), (.072, -.032), (.045, -.050), (.018, -.058), (0, -.058)], 40, 'z', 0, T)
        lathe(a, [(0, -.012), (.030, -.015), (.050, -.022), (.052, -.040)], 28, 'z', 2, T)
        if s_ < 0:
            b = M()
            v, f, mm, nn = a.data()
            b.add(v * [-1, 1, 1.], [t[::-1] for t in f], mm, nn)
            a = b
        ctx.obj('headlamp_' + nm, a, [D['chrome'], lens, hl], 40)
    red = (1., .03, .015)
    tl = pbr('sport_taillight', (.5, .012, .01), .25, emit=red, strength=2.5)
    bk = pbr('sport_brakelight', (.5, .012, .01), .25, emit=red, strength=.4)
    a = M()
    P, f, nn, _ = patch(F, REAR, offset2(tail, -.0012), -.001, .05)
    a.add(P, f, 0, nn)
    for x0, x1, m_ in ((-.70, -.50, 1), (-.485, -.36, 2), (-.345, .345, 3), (.36, .485, 2), (.50, .70, 1)):
        plate(a, F, REAR, ccw(rounded([(x0, .612), (x1, .612), (x1, .672), (x0, .672)], .004, .04)), -.012, .003, -.03, .05, m_)
    ctx.obj('taillamps', a, [glass('sport_taillens', (.75, .09, .07)), tl, bk, pbr('sport_reflector', (.30, .008, .008), .25)], 35)
    yf = FRONT.hit(F, np.array([[0, .350]]))[0]
    numberplate(ctx, 'plate_front', 'plate_sport.png', (0, yf[1] + .020, .345), (math.pi / 2, 0, math.pi))
    yr = REAR.hit(F, np.array([[0, .350]]))[0]
    numberplate(ctx, 'plate_rear', 'plate_sport.png', (0, yr[1] - .020, .345), (math.pi / 2, 0, 0))

    # ---- wheels: five petals
    tm = pbr('sport_tyre', (.016, .016, .016), .75, spec=.35)
    wm = [tm, D['chrome'], pbr('sport_rim', (.030, .030, .032), .3, .5, coat=.4), pbr('sport_disc', (.35, .34, .33), .35, 1.)]
    Rr = .205
    for ax_, half in (('F', .102), ('R', .122)):
        def petals(acc, half=half):
            hs = []
            for i in range(5):
                t = 2 * math.pi * (i + .5) / 5
                er, et = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
                loc = [(.072, 0), (.105, -.020), (.150, -.040), (.176, -.036), (.186, 0), (.176, .036), (.150, .040), (.105, .020)]
                hs.append(ccw(rounded([er * a_ + et * b_ for a_, b_ in loc], .012, .015)))
            fx = lambda r: half * .42 + .034 * np.clip(r / Rr, 0, 1) ** 2 - .006 * bump(r, .0, .03)
            holed_disc(acc, Rr - .010, hs, fx, .020, (2, 2), .016, 48)
            lathe(acc, [(0, fx(0) + .012), (.022, fx(0) + .011), (.026, fx(0))], 24, mat=1)
        for sd, fo in (('L', -1), ('R', 1)):
            me = wheel(ctx, 'wheelmesh_%s%s' % (ax_, sd), wm, S.R, half, Rr, n=46, face_out=fo, extra=petals)
            ob = ctx.link(bpy.data.objects.new('sport_wheel_' + ax_ + sd, me))
            ob.location = (fo * (S.track if ax_ == 'F' else S.track - .002), S.yf if ax_ == 'F' else S.yr, S.R)

    # ---- plain dark cabin
    lea = pbr('sport_leather', (.030, .028, .027), .5)
    dk = pbr('sport_dash', (.022, .022, .022), .6)
    hip = (.335, -.10, .455)
    sf = seat_field(w=.24, back_h=.60, back_w=.23, recline=22, bolster=.045, headz=.075, headw=.12)
    a = M()
    for sx in (-1, 1):
        seat(a, sf, (0, 1, 2), T_at((sx * hip[0], hip[1], hip[2])), step=.036, seams=False)
    bx = lambda p: sd_box(p, (0, -.93, .74), (.46, .12, .13), .05)
    implicit(a, bx, (-.52, -1.1, .58), (.52, -.76, .90), .04, 0, 1)
    ctx.obj('seats', a, [lea, dk, D['chrome']], 40)
    pr = np.array([(.95, .84), (.62, .875), (.52, .860), (.500, .82), (.515, .74), (.57, .66), (.95, .60)])
    dash = lambda p: smax(smin(sd_poly(pr, np.stack([p[:, 1] + .03 * (p[:, 0] / .6) ** 2, p[:, 2]], 1), .008),
                               sd_box(p, (-.33, .60, .875), (.20, .11, .030), .025), .03), F(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)) + .04, .02)
    a = M()
    implicit(a, dash, (-.80, .42, .56), (.80, .98, .93), .032, 0, 1)
    T = T_at((-.33, .494, .845), euler_to((0, -.96, .28)))
    for i, r in enumerate((.026, .036, .046, .036, .026)):
        x = (-.150, -.086, .0, .086, .150)[i]
        lathe(a, [(r, .006), (r * 1.08, .007), (r * 1.12, .0)], 28, 'z', 1, T @ Matrix.Translation((x, 0, 0)))
        lathe(a, [(0, .004), (r, .004)], 28, 'z', 2, T @ Matrix.Translation((x, 0, 0)))
        box_T(a, T @ Matrix.Translation((x, 0, 0)), (.0, r * .35, .0055), (.0028, r * .8, .001), 3)
    ctx.obj('dash', a, [dk, D['chrome'], D['gloss'], pbr('sport_needle', (.8, .15, .03), .4, emit=(1, .2, .03), strength=1.)], 40)
    steering_wheel(ctx, 'steeringwheel', [dk, D['gloss'], D['chrome']], .180, (-hip[0], .335, .775), 68, 'old')
    a = M()
    implicit(a, lambda p: sd_box(p, (0, .345, 1.165), (.105, .013, .030), .012), (-.13, .31, 1.12), (.13, .38, 1.21), .011, 0, 1)
    tp = TOP.hit(F, np.array([[0, .36]]))[0]
    pipe(a, [(0, .35, 1.18), tuple(tp - [0, 0, .006])], .007, 8, mat=0)
    ctx.obj('mirror_inner', a, [D['plastic']], 40)
    ctx.empty('seat_driver', (-hip[0], hip[1], hip[2]))
    ctx.empty('seat_passenger', hip)
    return ctx


# ================================================================ save

def save(name):
    """build one car in an empty file and write <name>.blend next to this script"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    ctx = globals()['build_' + name]()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    p = os.path.join(HERE, name + '.blend')
    n, det = tri_count(ctx.col)
    bpy.ops.wm.save_as_mainfile(filepath=p, compress=True)
    print(name, 'triangles', n, 'size MB', round(os.path.getsize(p) / 1e6, 2))
    return ctx


if __name__ == '__main__':
    import warnings
    warnings.filterwarnings('ignore')
    for nm in (sys.argv[1:] or ['uber', 'minicar', 'sport']):
        save(nm)
