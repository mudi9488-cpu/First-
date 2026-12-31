"""characters.py - baut Manni, Uwe, Gast, Oma und die Requisiten und speichert characters.blend.

Aufruf:  bl/bin/python characters.py [--only manni,uwe] [--out pfad.blend]
Alles prozedural, keine Bilddateien ausser dem gepackten Platzhalter fuer das Handydisplay.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from facekit import *

FONT = None


def fnt():
    global FONT
    if FONT is None or FONT.name not in bpy.data.fonts:
        for p in ("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
            if os.path.exists(p): FONT = bpy.data.fonts.load(p); break
    return FONT


def eye_mats(iris, lid, lash="#1c1210"):
    return (plain("eye_white", "#f6f1e6", .22, .5), plain("iris_" + iris[1:], iris, .3, .4), plain("pupil_black", "#0b0908", .18, .5), glow("eye_glint", "#ffffff", 1.0), lid, plain("lash_" + lash[1:], lash, .7, .2))


def mouth_mats(lip):
    if "teeth" not in bpy.data.materials:
        from toonlib import _nodes
        ma, t, p = _nodes("teeth"); surf(p, .35, .4)
        uv = nd(t, "ShaderNodeUVMap"); x = nd(t, "ShaderNodeSeparateXYZ", {0: uv.outputs[0]}).outputs[0]
        f = mth(t, "PINGPONG", mth(t, "ADD", mth(t, "MULTIPLY", x, 9.0), .5), .5)
        t.links.new(mixc(t, smooth_node(t, f, .455, .495), rgba("#fbf4e2"), rgba("#c9b699")), p.inputs["Base Color"])
    return (lip, plain("mouth_dark", "#2b0d0f", .8, .1), bpy.data.materials["teeth"], plain("tongue", "#c8504e", .5, .4))


def round_star(r, n=5, k=.45):
    a = np.linspace(0, 2 * PI, 2 * n, endpoint=False); q = np.where(np.arange(2 * n) % 2, r * k, r)
    return np.stack([q * np.sin(a), 0 * a, q * np.cos(a)], 1)


def plate(P2, th, y=0.0, mat=0):
    """flaches Vieleck (XZ-Ebene) mit Dicke th, Vorderseite +Y."""
    P2 = np.asarray(P2, float); n = len(P2); c = P2.mean(0)
    A = P2 + [0, y + th, 0]; B = P2 + [0, y, 0]; V = np.concatenate([A, B, [c + [0, y + th, 0]], [c + [0, y, 0]]])
    F = [(j, (j + 1) % n, 2 * n) for j in range(n)] + [((j + 1) % n + n, j + n, 2 * n + 1) for j in range(n)] + [(j + n, (j + 1) % n + n, (j + 1) % n, j) for j in range(n)]
    return M().add(V, F, None, mat)


def on_front(B, m, x, z, off=0.0):
    """legt ein kleines Teil (XZ-Ebene, +Y vorne) an die Vorderseite eines Rumpfs."""
    p = B.front(x, z); q = B.front(x, z, .01); n = (q - p) / .01
    r = np.cross([0, 1, 0], n); a = np.linalg.norm(r); T = np.eye(4)
    if a > 1e-5: T[:3, :3] = np.array(Matrix.Rotation(math.asin(min(1, a)), 3, Vector(r / a)))
    T[:3, 3] = p + n * off
    return M().merge(m, T)


def fold_collar(B, z, r0, drop=.045, rise=.03, gap=.10, point=.022, off=.010, n=30, y0=0.0, spread=1.0):
    """umgelegter Hemdkragen: steigt am Hals und faellt aussen herab, vorne zwei Spitzen."""
    th = np.linspace(gap, 2 * PI - gap, n); f = np.exp(-(np.minimum(th - gap, 2 * PI - gap - th) / .30) ** 2)
    rows = []
    for q in np.linspace(0, 1, 7):
        if q < .4: k = q / .4; r = r0 * (1 - .02 * k) + 0 * th; zz = z + rise * k + 0 * th
        else:
            k = (q - .4) / .6; r = r0 * .98 + .006 + (r0 * .30 * spread + .012 * f) * k**.9 + 0 * th; zz = z + rise + .003 * math.sin(k * PI) - (drop + point * f) * k**1.15
        rows.append(np.stack([r * np.sin(th), r * np.cos(th) + y0 + .012 * f * q, zz], -1))
    A = np.array(rows); d = np.gradient(A, axis=0); e = np.gradient(A, axis=1); nn = np.cross(d, e); nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-9
    mid = A[-1, n // 2] - [0, y0, z]
    if (nn[-1, n // 2] * mid).sum() < 0: nn = -nn
    return M().slab(A + nn * .0022, A - nn * .0022)


# =============================================================================================== MANNI
def build_manni():
    ch = Char("manni"); INK = ch.ink
    base = "#e2a67d"
    sk = skin("manni_skin", base); sh = skin("manni_face", base, True, "#7d7a78"); lid = skin("manni_lid", "#cf8f6a"); nos = skin("manni_nose", "#dd8f6e")
    grey = plain("manni_hair", "#8f8d8a", .8, .2, noise=.25, scale=120); brw = plain("manni_brow", "#6f6c6a", .85, .15, noise=.3, scale=160)
    twd = tweed("manni_tweed", "#4a3a2e", "#97805f", "#d8c6a2"); lea = leather("manni_leather", "#33211a", "#5d4131")
    shirt = checked("manni_shirt", "#efe0c4", "#a63a2c", "#2c3a55", .046); trou = plain("manni_trousers", "#3f4650", .85, .2, noise=.12, scale=60)
    line = plain("manni_lip", "#4a1f19", .6, .3)

    # Rumpf: Tonne mit Bauch
    T = Body([(-.085, .05, .04, .02, 2.2), (-.078, .165, .125, .022, 2.3), (-.03, .202, .165, .035, 2.3), (.06, .216, .190, .050, 2.3), (.16, .214, .186, .044, 2.3),
              (.27, .206, .152, .020, 2.4), (.36, .200, .124, .004, 2.5), (.418, .162, .104, -.002, 2.3), (.452, .108, .085, 0, 2.1), (.478, .074, .068, .004, 2), (.50, .05, .05, .006, 2)])
    torso = ch.ob("torso", M().loft(T.mesh(44, 27)), [shirt], ch.hips)
    # Lederweste, offen getragen
    zz = np.concatenate([np.linspace(-.062, .43, 20)]); s = T.s_of(zz)
    g0 = herm([-.07, .02, .14, .24, .32, .39, .44], [.40, .27, .25, .31, .42, .60, .80], zz)
    cu = np.linspace(-1, 1, 35); A = []; Bk = []
    for si, g in zip(s, g0):
        th = PI + cu * (PI - g); ed = 1 - np.abs(cu) ** 24
        A.append(T.P(si, th, .009 + .008 * ed)); Bk.append(T.P(si, th, np.full(35, .003)))
    A = np.array(A); Bk = np.array(Bk); k = np.exp(-((zz + .062) / .012) ** 2); A = A * (1 - k[:, None, None] * .5) + Bk * k[:, None, None] * .5
    m = M().slab(A, Bk); V = m.verts()
    wear = np.clip(np.interp(np.abs(np.arctan2(V[:, 0], V[:, 1])), [.2, .5, .9], [1, .5, 0]) + np.exp(-((V[:, 2] + .06) / .03) ** 2), 0, 1)
    ch.ob("vest", m, [lea], torso, attrs={"wear": wear})
    # Taschen, Naht, Knoepfe
    vb = Body([(c[0], c[1] + .016, c[2] + .016, c[3], c[4]) for c in T.c]); m = M()
    for sg in (1, -1):
        u = np.linspace(-1, 1, 9); w = np.linspace(-1, 1, 4); U, W = np.meshgrid(u, w, indexing="xy"); x = sg * (.122 + .036 * U); z = .075 + .010 * W + .010 * U
        m.slab(vb.front(x, z, .005), vb.front(x, z, -.004))
    ch.ob("vest_pockets", m, [lea], torso, ink=INK * .6)
    btn = plain("manni_button", "#c79a4b", .35, .5, metal=.6); wb = plain("shirt_button", "#f4ead6", .4, .4); m = M()
    for z in (.33, .265, .20, .135, .07): m.merge(on_front(T, M().cyl((0, 0, 0), .0062, .004, "y", 10), 0, z, .001))
    ch.ob("shirt_buttons", m, [wb], torso, ink=INK * .35)
    m = M()
    for z in (.21, .135, .06, -.01): m.merge(on_front(vb, M().cyl((0, 0, 0), .0085, .005, "y", 10), -.066 - .02 * abs(z - .1), z, .001))
    ch.ob("vest_buttons", m, [btn], torso, ink=INK * .4)
    ch.ob("collar", fold_collar(T, .442, .078, drop=.040, rise=.034, gap=.20, point=.024), [shirt], torso, ink=INK * .8)
    # Hals + Unterhemd
    ch.ob("neck", M().loft(limb([(.09, .05, .05, 0, 0), (.08, .062, .062, 0, 0), (0, .066, .064, 0, 0), (-.05, .072, .070, 0, 0), (-.06, .05, .05, 0, 0)], 12, 28)), [sk], torso, (0, .006, .47), ink=0)
    # Becken + Guertel
    ch.ob("pelvis", M().ball((0, .012, -.075), (.192, .150, .078), 26, 12, e=2.5), [trou], ch.hips)

    # Kopf: Birne, breiter Kiefer
    bumps = [(.088, .080, -.080, .042, .012), (0, .118, -.140, .036, .010), (.046, .112, .062, .030, .007), (0, -.10, -.09, .05, .008)]
    H = Head(.126, .124, .165, .150, .012, [(-1, 1.10), (-.62, 1.24), (-.25, 1.16), (.15, .99), (.5, .90), (1, .86)], [(-1, 1.02), (-.6, 1.08), (0, 1.02), (.5, .97), (1, .95)], e=2.25, p=.86, bumps=bumps, mouth=-.088, top=.20)
    stub = ([0, 14, 26, 40, 58, 72, 84, 96], [-.050, -.052, -.066, -.070, -.045, -.018, .010, .02])
    head = head_mesh(ch, H, sh, (0, .006, .478), torso, [(.080, H.zc - .035, .026, "#dc7a5e", .55), (0, H.zc - .015, .030, "#dc7a5e", .5), (.046, H.zc - .012, .018, "#b9705a", .45), (0, H.zc + .075, .04, "#d8946d", .3)], stub, base)
    eyes(ch, H, head, .047, .020, .0350, eye_mats("#5d7f93", lid), scale=(1.06, .82, 1.0), depth=.42, iris=.52, pup=.31, lash=.0016, lid_r=1.12)
    brow(ch, H, head, [(.012, .055), (.036, .062), (.066, .060), (.096, .043)], [.0075, .0110, .0115, .0095, .005], brw, tufts=9, off=.004, seed=4)
    nose_obj(ch, H, head, -.028, [(0, .018, 0, .036, .034, .031), (0, .004, .034, .017, .018, .030), (.027, .006, -.007, .019, .021, .017)], nos, .0026, 12)
    ear(ch, H, head, -.004, [sk], w=.023, h=.038, th=98)
    # Traenensaecke + Kraehenfuesse
    L = []
    for sg in (1, -1):
        L += [[(sg * .024, -.024), (sg * .046, -.031), (sg * .070, -.023)], [(sg * .094, .016), (sg * .107, .022)], [(sg * .094, .006), (sg * .108, .004)]]
        L += [[(sg * .050, -.050), (sg * .066, -.070), (sg * .070, -.092)]]
    ch.ob("wrinkles", strokes(H, L, .0012), [plain("manni_line", "#9a5d45", .8, .1)], head, ink=0)
    # graues Haar unter der Muetze
    ln = ([0, 40, 62, 74, 82, 92, 104, 125, 150, 180], [.115, .110, .080, .020, -.012, .010, .002, -.050, -.072, -.076])
    ch.ob("hair", hair_shell(H, ln, lambda P, th, v: .0075 + .0016 * np.sin(th * 46 + 3 * np.sin(P[..., 2] * 90)), 76, 13), [grey], head)
    # Mund
    mouth(ch, H, head, -.088, mouth_mats(line), dict(w=.036, c=-.002, lu=.0013, ld=.0016), {
        "bored": dict(w=.034, c=-.0045, skew=-.0015, z=-.001), "smile": dict(w=.044, c=.012, z=-.004, ou=.001, od=.005, ut=.02, pu=3, lu=.002, ld=.0022), "polite": dict(w=.047, c=.015, z=-.006, ou=.004, od=.010, ut=.03, lt=.03, pu=4, eu=.45, jaw=.15, lu=.0024, ld=.0024),
        "panic": dict(w=.048, c=-.006, ou=.013, od=.018, ut=.05, lt=.05, pu=6, eu=.34, wave=.0010, jaw=.45, lu=.0026, ld=.0026), "shocked": dict(w=.024, ou=.014, od=.022, pu=2, eu=.5, tg=.35, ut=.004, jaw=.75, lu=.0024, ld=.0024),
        "angry": dict(w=.041, c=-.013, z=.004, ou=.002, od=.005, ut=.012, lt=.012, pu=3, eu=.5, skew=.002, lu=.0024, ld=.0024), "sceptical": dict(w=.034, c=.001, skew=.006, dx=.004),
        "open": dict(w=.034, ou=.007, od=.026, pu=2.1, eu=.52, ut=.008, tg=.42, jaw=.9, lu=.0024, ld=.0024), "oo": dict(w=.017, ou=.009, od=.013, pu=2, eu=.5, tg=.2, lu=.003, ld=.003, jaw=.35), "ee": dict(w=.043, c=.003, ou=.005, od=.008, pu=3, eu=.5, ut=.009, lt=.006, jaw=.2, lu=.0024, ld=.0024)})
    # Zahnstocher
    tp = ch.ob("toothpick", M().tube([(0, -.012, 0), (0, .03, .001), (0, .066, .004)], [.0022, .0022, .0008], 8), [plain("wood", "#f0d9a4", .7, .2)], head, ink=INK * .42)
    corner_drivers(ch, tp, bpy.data.objects["manni_mouth"])
    tp.rotation_euler = (RAD(-10), 0, RAD(-42)); ch.spec["toothpick"] = "R"
    # Schiebermuetze
    rings_ = [(-.006, .114, .120, 0), (0, .125, .130, .001), (.008, .133, .141, .004), (.024, .147, .156, .010), (.046, .152, .165, .014), (.068, .144, .157, .012), (.087, .120, .132, .004), (.099, .082, .090, -.004), (.1045, .038, .042, -.010), (.105, .004, .004, -.012)]
    r = np.array(rings_); q = np.linspace(0, 1, 17); kk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(r[:, :2], axis=0), axis=1))]); kk /= kk[-1]; r = herm(kk, r, q)
    th = np.linspace(-PI, PI, 54, endpoint=False)
    def crown(z, a, b, y):
        rr = se_r(th, a, b, 2.2); X = rr * np.sin(th); Y = rr * np.cos(th) + y; h = np.clip(z, 0, 1) / .105
        zz = z * (1 - .50 * sstep(-.03, .16, Y)) + .010 * h * np.sin(th * 2.0) * 0 + .0022 * h * np.cos(th * 8) * np.clip(1 - h, 0, 1) * 2
        return np.stack([X, Y, zz], -1)
    G = np.array([crown(*x) for x in r])
    capm = M().loft(G); capm.ball((0, -.012, .106), (.011, .011, .005), 14, 6)
    cap = ch.ob("cap", capm, [twd], head, (0, .008, H.zc + .071)); cap.rotation_euler = (RAD(9), RAD(-3), 0)
    # Schirm
    t = np.linspace(RAD(-66), RAD(66), 25); A = []; Bk = []
    for q in np.linspace(0, 1, 7):
        ln_ = .052 * np.cos(t * 90 / 70) ** .7; rr = se_r(t, .128, .133, 2.2) + ln_ * q
        X = rr * np.sin(t); Y = rr * np.cos(t); Z = .004 - .020 * q**1.4 * np.cos(t) - .010 * np.sin(t) ** 2 * q
        th_ = .0045 * (1 - q**6) ** .5 + .0008
        A.append(np.stack([X, Y, Z + th_], -1)); Bk.append(np.stack([X, Y, Z - th_ * .7], -1))
    ch.ob("cap_brim", M().slab(np.array(A), np.array(Bk)), [twd], cap)
    # Naehte der Muetze
    m = M()
    cs = Body([(z, a, b, y, 2.2) for z, a, b, y in rings_])
    for a_ in (0, 45, 90, 135, 180, 225, 270, 315):
        sv = np.linspace(.36, .985, 10); tt = np.full(10, RAD(a_)); P = cs.P(sv, tt, .0002); P[:, 2] = P[:, 2] * (1 - .50 * sstep(-.03, .16, P[:, 1])) + .0022 * np.clip(P[:, 2] / .105, 0, 1) * np.cos(tt * 8) * np.clip(1 - P[:, 2] / .105, 0, 1) * 2
        m.tube(P, .0010, 5, round_ends=False)
    ch.ob("cap_seams", m, [plain("manni_seam", "#33211580"[:7], .9, .1)], cap, ink=0)

    # Arme: Karoaermel hochgekrempelt, kraeftige Unterarme
    L1, L2 = .245, .225
    upper = [(.066, .010, .010, 0, 0), (.054, .040, .040, 0, 0), (.024, .063, .063, 0, 0), (-.03, .069, .067, 0, 0), (-.12, .064, .062, 0, 0), (-.20, .058, .058, 0, 0), (-.232, .056, .056, 0, 0), (-.262, .040, .040, 0, 0), (-.272, .01, .01, 0, 0)]
    fore = [(.046, .012, .012, 0, 0), (.032, .038, .038, 0, 0), (0, .051, .051, 0, 0), (-.055, .056, .054, .002, 0), (-.13, .047, .044, 0, 0), (-.19, .035, .032, 0, 0), (-.222, .031, .028, 0, 0), (-.234, .020, .018, 0, 0)]
    def cuffs(m, sg): m.loft(limb(ring(-.178, -.228, .060, .006), 9, 22))
    def watch(m, sg):
        if sg < 0:
            m.loft(limb(ring(-.176, -.198, .0375, .002), 8, 18), 1); m.cyl((-.041, 0, -.187), .019, .010, "x", 16, 2); m.cyl((-.0475, 0, -.187), .0150, .002, "x", 16, 3)
    arm(ch, torso, (.200, -.002, .372), upper, fore, L1, L2, [shirt], [sk, plain("watch_strap", "#2b1a12", .6, .3), plain("steel", "#b9bcc0", .25, .5, metal=1.0), plain("watch_face", "#f3efe2", .3, .4)], sk, tone=base, hand=1.06, extra_u=cuffs, extra_f=watch)
    bs = plain("manni_shoe", "#2e211b", .4, .45); so = plain("shoe_sole", "#1a1614", .8, .2)
    leg(ch, .092, .096, .073, .056, .39, .37, trou, shoe(.285, .056, .085), .085, [bs, so])
    ch.spec.update(default="bored", lean=-6, head_pitch=0, neck=[0, .006, .478]); ch.done()
    return ch


# =============================================================================================== UWE
def build_uwe():
    ch = Char("uwe"); INK = ch.ink
    base = "#efbd9b"
    sk = skin("uwe_skin", base); sh = skin("uwe_face", base, True); lid = skin("uwe_lid", "#e0a585"); nos = skin("uwe_nose", "#eaa88a")
    hairm = plain("uwe_hair", "#cda768", .5, .4, noise=.05, scale=60); brw = plain("uwe_brow", "#a87a42", .8, .2)
    jack = blocks("uwe_jacket", "#cdb58c", "#7d7362", rough=.62, bump=.25); trou = plain("uwe_trousers", "#4b5563", .8, .2)
    dark = plain("uwe_zip", "#3a3f45", .45, .4); teal = plain("uwe_teal", "#1f8f8a", .5, .4); line = plain("uwe_lip", "#50231c", .55, .35)
    blk = plain("headset", "#26282c", .38, .5); foam = plain("mic_foam", "#17181a", .95, .1); mtl = plain("glasses_rim", "#4a4038", .3, .5, metal=.7)

    # Rumpf in Funktionsjacke
    T = Body([(-.092, .05, .04, .010, 2.3), (-.086, .146, .112, .012, 2.4), (-.066, .160, .122, .013, 2.4), (-.03, .156, .118, .013, 2.4), (.03, .164, .128, .018, 2.4), (.12, .165, .130, .020, 2.4), (.22, .167, .126, .014, 2.4),
              (.32, .170, .117, .004, 2.5), (.395, .166, .102, -.004, 2.5), (.440, .140, .090, -.005, 2.3), (.475, .095, .078, -.001, 2.1), (.500, .072, .068, .003, 2), (.52, .05, .05, .005, 2)])
    G = T.mesh(48, 32); m = M().loft(G); V = m.verts(); front = V[:, 1] > .0
    yoke = V[:, 2] - (.318 + .030 * np.clip(1 - np.abs(V[:, 0]) / .17, 0, 1) * np.where(front, -1, .2))
    torso = ch.ob("torso", m, [jack], ch.hips, attrs={"yoke": yoke})
    # Bund, Reissverschluss, Taschen
    zf = np.linspace(-.075, .462, 26); m = M(); u = np.array([-1, -.6, 0, .6, 1])
    X, Z = np.meshgrid(u * .0085, zf); m.slab(T.front(X, Z, .0032 - .0022 * np.abs(u)[None]), T.front(X, Z, -.003))
    ch.ob("zip", m, [dark], torso, ink=INK * .35)
    m = M(); X, Z = np.meshgrid(np.array([-.0022, .0022]), zf); m.slab(T.front(X, Z, .0044), T.front(X, Z, .001))
    ch.ob("zip_teeth", m, [plain("steel", "#b9bcc0", .25, .5, metal=1.0)], torso, ink=0)
    L = []
    for sg in (1, -1): L += [[(sg * .085, .118), (sg * .100, .070), (sg * .116, .020)], [(sg * .093, .121), (sg * .108, .073), (sg * .124, .023)]]
    L += [[(.060, .262), (.092, .262), (.124, .258)]]
    m = M()
    for q in L:
        q = np.array(q); c = curve(np.c_[q[:, 0], 0 * q[:, 0], q[:, 1]], 9); m.tube(T.front(c[:, 0], c[:, 2], .0004), .0015, 6)
    ch.ob("seams", m, [dark], torso, ink=0)
    m = M().merge(on_front(T, M().box((0, .003, -.014), (.008, .003, .026), .001), .124, .258, .002))
    ch.ob("pocket_puller", m, [teal], torso, ink=INK * .35)
    # hoher Kragen bis unters Kinn
    th = np.linspace(-PI, PI, 44, endpoint=False); A = []; B_ = []
    for q in np.linspace(0, 1, 7):
        z = .448 + q * (.082 - .020 * np.cos(th)); r = .092 - .012 * q + .004 * np.cos(th); o = .0065 * (1 - max(0, (q - .8) / .2) ** 2 * .7)
        A.append(np.stack([(r + o) * np.sin(th), (r + o) * np.cos(th) * .95, z], -1)); B_.append(np.stack([(r - o) * np.sin(th), (r - o) * np.cos(th) * .95, z], -1))
    A = np.array(A); B_ = np.array(B_); m = M().slab(A, B_, closed=True); V = m.verts()
    collar = ch.ob("collar", m, [blocks("uwe_collar", "#7d7362", "#cdb58c", rough=.62)], torso, attrs={"yoke": np.where(np.arange(len(V)) < len(V) // 2, V[:, 2] - .505, -1)})
    fy = lambda z: (.092 - .012 * (z - .448) / .062 + .004 + .0065) * .95
    m = M().box((0, fy(.48) + .0005, .479), (.0165, .004, .058), .0015); ch.ob("collar_zip", m, [dark], torso, ink=INK * .35)
    m = M().box((0, fy(.503) + .004, .489), (.008, .004, .022), .0015).cyl((0, fy(.503) + .004, .502), .005, .005, "y", 12)
    ch.ob("zip_puller", m, [teal], torso, ink=INK * .4)
    # Namensschild mit fuenf Sternen
    white = plain("badge_white", "#fbfaf5", .35, .4); gold = plain("badge_gold", "#ffb400", .35, .5); txt = plain("badge_text", "#1d2733", .6, .2)
    P = lambda mm, z=0: on_front(T, mm, -.092, .300, .003)
    m = P(M().box((0, 0, 0), (.088, .006, .050), .003)); m2 = P(M().box((0, .0022, .0195), (.0835, .004, .0075), .001)); ch.ob("badge", M().merge(m), [white], torso, ink=INK * .55)
    m = M()
    for i in range(5): m.merge(plate(round_star(.0078), .0016, .0030), np.array([[1, 0, 0, -.0325 + i * .01625], [0, 1, 0, 0], [0, 0, 1, -.0125], [0, 0, 0, 1.0]]))
    ch.ob("badge_stars", P(m), [gold], torso, ink=0)
    t = text_mesh("UWE", .027, fnt(), .0008); ch.ob("badge_text", P(M().merge(t, np.array([[1, 0, 0, 0], [0, 1, 0, .0036], [0, 0, 1, .0095], [0, 0, 0, 1.0]]))), [txt], torso, ink=0)
    ch.ob("neck", M().loft(limb([(.09, .04, .04, 0, 0), (.07, .054, .054, 0, 0), (-.03, .056, .056, 0, 0), (-.04, .05, .05, 0, 0)], 8, 24)), [sk], torso, (0, .004, .50), ink=0)
    ch.ob("pelvis", M().ball((0, .008, -.075), (.150, .116, .076), 26, 12, e=2.5), [trou], ch.hips)

    # Kopf: hoch, schmal, langes Kinn
    bumps = [(0, .112, -.158, .032, .012), (.066, .085, -.010, .032, .006), (.036, .108, .070, .030, .005)]
    H = Head(.106, .116, .184, .172, .010, [(-1, .86), (-.6, .93), (-.2, 1.0), (.2, 1.02), (.6, 1.05), (1, 1.04)], [(-1, 1.02), (-.5, 1.0), (0, 1.0), (.5, 1.04), (1, 1.04)], e=2.3, p=.80, bumps=bumps, mouth=-.094, jawlen=.034, top=.06)
    head = head_mesh(ch, H, sh, (0, .004, .508), torso, [(.062, H.zc - .040, .024, "#e88a72", .55), (0, H.zc - .02, .024, "#e59078", .5), (.043, H.zc - .012, .016, "#cf8f7a", .35), (0, H.zc + .13, .05, "#f6cdae", .4)], None, base)
    eyes(ch, H, head, .042, .022, .0335, eye_mats("#4f8a5b", lid), scale=(1.0, .82, 1.10), depth=.42, iris=.47, pup=.27, lash=.0014)
    brow(ch, H, head, [(.018, .075), (.042, .085), (.076, .073)], [.0050, .0068, .0056, .0022], brw, tufts=0, seed=7, amp=1.15)
    nose_obj(ch, H, head, -.030, [(0, .020, -.008, .0185, .024, .018), (0, .009, .016, .012, .017, .030), (.012, .008, -.010, .011, .014, .010)], nos, .0022, 10)
    ear(ch, H, head, -.004, [sk], w=.020, h=.036, th=97, side="L")
    L = [[(-.040, .108), (0, .112), (.036, .107)], [(-.030, .122), (.004, .125), (.030, .121)]]
    for sg in (1, -1): L += [[(sg * .030, -.050), (sg * .049, -.068), (sg * .054, -.094)], [(sg * .078, .010), (sg * .090, .015)], [(sg * .078, .000), (sg * .090, -.002)]]
    ch.ob("wrinkles", strokes(H, L, .0010), [plain("uwe_line", "#c07d60", .8, .1)], head, ink=0)
    # Haar: Geheimratsecken, akkurater Seitenscheitel links
    ln = ([0, 16, 28, 38, 48, 58, 67, 75, 82, 90, 100, 116, 140, 180], [.139, .140, .148, .154, .140, .105, .058, .016, -.012, .004, .012, -.040, -.082, -.094])
    def thick(P, th, v):
        x, y, z = P[..., 0], P[..., 1], P[..., 2] - H.zc; top = sstep(.085, .135, z); px = -.050
        right = sstep(px, px + .010, x)
        a = .0065 + top * (right * (.0085 + .008 * np.exp(-((x + .02) / .045) ** 2)) + (1 - right) * .002) - .010 * top * np.exp(-((x - px) / .0045) ** 2)
        st = top * np.sin((y * 1.0 - x * .55) * 2 * PI / .024) * .0022 + (1 - top) * np.sin(th * 24 + z * 30) * .0016
        return np.maximum(a + st, .002)
    ch.ob("hair", hair_shell(H, ln, thick, 104, 24), [hairm], head)
    # Mund
    mouth(ch, H, head, -.094, mouth_mats(line), dict(w=.029, c=.002, lu=.0012, ld=.0015), {
        "bored": dict(w=.028, c=-.003), "smile": dict(w=.037, c=.013, z=-.005, ou=.001, od=.006, ut=.02, pu=3, lu=.002, ld=.0022), "polite": dict(w=.043, c=.017, z=-.008, ou=.004, od=.013, ut=.0082, lt=.0075, pu=4, eu=.45, jaw=.15, lu=.0024, ld=.0024),
        "panic": dict(w=.044, c=-.006, ou=.015, od=.021, ut=.05, lt=.05, pu=6, eu=.34, wave=.0012, jaw=.6, lu=.0026, ld=.0026), "shocked": dict(w=.021, ou=.014, od=.024, pu=2, eu=.5, tg=.35, ut=.004, jaw=.8, lu=.0024, ld=.0024),
        "angry": dict(w=.034, c=-.011, z=.003, ou=.002, od=.005, ut=.012, lt=.012, pu=3, eu=.5, skew=-.002, lu=.0024, ld=.0024), "sceptical": dict(w=.028, c=.001, skew=.005, dx=.004),
        "open": dict(w=.030, ou=.007, od=.026, pu=2.1, eu=.52, ut=.008, tg=.42, jaw=.9, lu=.0024, ld=.0024), "oo": dict(w=.015, ou=.009, od=.013, pu=2, eu=.5, tg=.2, lu=.003, ld=.003, jaw=.35), "ee": dict(w=.038, c=.003, ou=.005, od=.008, pu=3, eu=.5, ut=.009, lt=.006, jaw=.2, lu=.0024, ld=.0024)})
    # runde duenne Brille
    ez = H.zc + .020; ye = float(H.front(.042, ez)[1]) + .026; Rg = .0405; a = np.linspace(0, 2 * PI, 36, endpoint=False); m = M(); mg = M()
    for sg in (1, -1):
        w = -.10 * sg; c = np.array([.0435 * sg, ye, ez]); e1 = np.array([math.cos(w), math.sin(w), 0]); m.tube(c + np.outer(np.cos(a) * Rg, e1) + np.outer(np.sin(a) * Rg * 1.02, [0, 0, 1]), .0021, 8, closed=True)
        disk = lambda o: c + np.array([0, o, 0]) + np.outer(np.cos(a) * Rg * .97, e1) + np.outer(np.sin(a) * Rg * .97, [0, 0, 1])
        mg.add(np.concatenate([disk(0), [c]]), [(j, (j + 1) % 36, 36) for j in range(36)], None, 0, False)
        out = c + e1 * Rg * sg; es = H.P(H.s_of(.012), RAD(92) * sg, .0035); m.tube(curve([out + [0, 0, .006], [es[0] * 1.02, .055, ez + .005], es, es + [-.002 * sg, -.028, -.012]], 9), .0017, 6)
    m.tube(curve([(-.0045, ye - .001, ez + .005), (0, ye + .001, ez + .010), (.0045, ye - .001, ez + .005)], 5), .0019, 6)
    gl = ch.ob("glasses", m, [mtl], head, ink=0); ch.ob("glasses_lens", mg, [lens("glasses_glass")], gl, ink=0).visible_shadow = False
    # Ein-Ohr-Headset (rechts, zur Fahrzeugmitte)
    pr = H.P(H.s_of(-.002), RAD(96), 0.0); m = M().cyl((pr[0] + .013, pr[1], pr[2]), .0290, .016, "x", 26, 0, .005).cyl((pr[0] + .004, pr[1], pr[2]), .0315, .012, "x", 26, 1, .005).cyl((pr[0] + .0215, pr[1], pr[2]), .0165, .003, "x", 20, 2, .001)
    s = np.linspace(H.s_of(.030), .012, 9); R1 = H.P(s, RAD(93), .017 + 0 * s); L1_ = H.P(s[::-1], RAD(-93), .017 + 0 * s); tp = np.array([[0, R1[-1][1], max(R1[-1][2], L1_[0][2]) + .002]])
    path = curve(np.concatenate([[[pr[0] + .012, pr[1], pr[2] + .024]], R1[:-1], tp, L1_[1:], [[L1_[-1][0] - .001, L1_[-1][1], H.zc + .022]]]), 26); m.tube(path, .0042, 8, 0)
    m.box((path[-1][0] + .003, path[-1][1], path[-1][2] - .006), (.009, .022, .030), .004, 1)
    ms = H.front(.047, H.zc - .112, .017); bm = curve([(pr[0] + .014, pr[1] + .006, pr[2] - .018), (pr[0] + .015, pr[1] + .035, pr[2] - .058), (ms[0] + .026, ms[1] - .026, ms[2] - .001), ms], 12); m.tube(bm, .0024, 7, 0)
    ch.ob("headset", m, [blk, foam, teal], head, ink=INK * .6)
    ch.ob("headset_mic", M().ball(ms, (.0125, .0095, .0085), 16, 10), [foam], head, ink=INK * .6)
    # Angstschweiss (nur bei Panik sichtbar)
    m = M(); wt = plain("sweat", "#bfe6ff", .08, .8)
    for x, z, r in ((-.074, .098, .0075), (.060, .118, .0065), (-.088, .050, .0055), (.086, .066, .006)):
        p = H.front(x, H.zc + z, .002); m.loft(limb([(.021, .0006, .0006, 0, 0), (.012, .0035, .003, 0, 0), (0, .0072, .006, 0, 0), (-.006, .0048, .004, 0, 0), (-.0078, .001, .001, 0, 0)], 9, 12) * (r / .0072) + p)
    ch.ob("sweat", m, [wt], head, ink=INK * .35).scale = (.001,) * 3

    # Arme
    L1, L2 = .262, .240
    upper = [(.056, .010, .010, 0, 0), (.046, .034, .034, 0, 0), (.020, .053, .053, 0, 0), (-.03, .057, .056, 0, 0), (-.13, .051, .050, 0, 0), (-.23, .046, .046, 0, 0), (-.262, .044, .044, 0, 0), (-.285, .034, .034, 0, 0), (-.298, .008, .008, 0, 0)]
    fore = [(.038, .010, .010, 0, 0), (.030, .028, .028, 0, 0), (0, .0435, .0435, 0, 0), (-.06, .045, .044, 0, 0), (-.15, .040, .038, 0, 0), (-.205, .036, .034, 0, 0), (-.225, .033, .031, 0, 0), (-.232, .020, .020, 0, 0)]
    def cuff(m, sg): m.loft(limb(ring(-.196, -.226, .0360, .002, .95), 9, 20), 1)
    arm(ch, torso, (.166, -.006, .392), upper, fore, L1, L2, [plain("uwe_sleeve", "#cdb58c", .62, .3, bump=.25, scale=26, sheen=.1)], [plain("uwe_sleeve", "#cdb58c"), plain("uwe_cuff", "#7d7362", .62, .3)], sk, tone=base, hand=.98, extra_f=cuff)
    leg(ch, .076, .078, .060, .048, .44, .42, trou, shoe(.285, .050, .082), .082, [plain("uwe_shoe", "#e9e7e1", .5, .4), plain("uwe_sole", "#c9c5bb", .7, .2)])
    ch.spec.update(default="polite", neck=[0, .004, .508]); ch.done()
    return ch


# =============================================================================================== GAST
def lapel(T, pts_in, pts_out, off=.006, th=.0045, n=9, k=5):
    """Revers: Streifen zwischen Innen- und Aussenlinie (x, z) auf der Vorderseite."""
    a = curve(np.c_[np.array(pts_in)[:, 0], 0 * np.array(pts_in)[:, 0], np.array(pts_in)[:, 1]], n); b = curve(np.c_[np.array(pts_out)[:, 0], 0 * np.array(pts_out)[:, 0], np.array(pts_out)[:, 1]], n)
    q = np.linspace(0, 1, k)[:, None, None]; g = a[None] * (1 - q) + b[None] * q
    A = T.front(g[..., 0], g[..., 2], off + .003 * np.sin(q[..., 0] * PI)); return M().slab(A, T.front(g[..., 0], g[..., 2], off - th))


def build_gast():
    ch = Char("gast"); INK = ch.ink = .0030
    base = "#d9a27c"
    sk = skin("gast_skin", base); sh = skin("gast_face", base, True); lid = skin("gast_lid", "#c0836a"); nos = skin("gast_nose", "#d2936f")
    hairm = plain("gast_hair", "#4a2e27", .6, .35, noise=.2, scale=50); brw = plain("gast_brow", "#2c1a17", .8, .2)
    coat = plain("gast_coat", "#d9992b", .85, .2, noise=.06, scale=70, bump=.15, sheen=.3); coat2 = plain("gast_coat_dark", "#b97c1c", .85, .2, sheen=.3)
    jeans = plain("gast_jeans", "#34486b", .85, .2, noise=.12, scale=80); boot = plain("gast_boot", "#4a2c20", .45, .4); teal = plain("gast_scarf", "#1f7f86", .9, .15, noise=.05, scale=90, bump=.3, sheen=.3)
    btn = plain("gast_button", "#5a3520", .35, .5); lipm = plain("gast_lip", "#a8423f", .42, .4); gold = plain("gold", "#e6b44c", .25, .6, metal=1.0)
    T = Body([(-.092, .05, .04, .010, 2.2), (-.086, .140, .106, .012, 2.3), (-.045, .160, .122, .013, 2.3), (.03, .150, .114, .012, 2.3), (.115, .138, .107, .013, 2.3), (.205, .143, .114, .020, 2.3),
              (.285, .147, .106, .011, 2.4), (.342, .144, .091, .000, 2.4), (.382, .118, .079, -.002, 2.2), (.415, .078, .066, .000, 2.1), (.445, .056, .053, .003, 2), (.465, .04, .04, .004, 2)])
    torso = ch.ob("torso", M().loft(T.mesh(44, 27)), [coat], ch.hips)
    # Revers, Knopfleiste, Guertel
    m = M()
    for sg in (1, -1): m.merge(lapel(T, [(sg * .046, .405), (sg * .030, .33), (sg * .012, .235), (sg * .006, .185)], [(sg * .094, .378), (sg * .100, .325), (sg * .070, .270), (sg * .006, .180)]))
    ch.ob("lapels", m, [coat2], torso, ink=INK * .7)
    m = M()
    for z in (.150, .015, -.045):
        for x in (-.040, .040): m.merge(on_front(T, M().cyl((0, 0, 0), .0115, .007, "y", 14), x, z, .002))
    ch.ob("buttons", m, [btn], torso, ink=INK * .5)
    b = [Body([(c[0], c[1] + o, c[2] + o, c[3], c[4]) for c in T.c]) for o in (.010, .001)]; z = np.linspace(.068, .108, 5); th = np.linspace(-PI, PI, 44, endpoint=False); Z, TH = np.meshgrid(z, th, indexing="ij")
    m = M().slab(b[0].P0(b[0].s_of(Z), TH), b[1].P0(b[1].s_of(Z), TH), closed=True); m2 = M().merge(on_front(b[0], M().box((0, .002, 0), (.046, .009, .052), .006), 0, .088, 0))
    ch.ob("belt", m, [coat2], torso, ink=INK * .7); ch.ob("buckle", m2, [btn], torso, ink=INK * .6)
    # Mantelschoss
    prof = [(.045, .160, .122), (.15, .176, .136), (.30, .192, .152), (.47, .208, .168)]
    m = coat_skirt(.47, prof); o = ch.ob("skirt", m, [coat], ch.hips); add_key(o, "sit", coat_skirt(.47, prof, sit=.37).verts()); add_key(o, "stride", coat_skirt(.47, prof, stride=.45).verts())
    # Schal
    a = np.linspace(0, 2 * PI, 30, endpoint=False); m = M(); m.tube(np.stack([.078 * np.sin(a), .074 * np.cos(a) + .006 + .006 * np.cos(a), .432 + .010 * np.sin(a * 2 + .5) - .012 * np.cos(a)], 1), .0245 + .003 * np.sin(a * 5), 12, closed=True)
    m.tube(np.stack([.070 * np.sin(a), .066 * np.cos(a) + .008, .458 + .008 * np.sin(a * 2 + 2.2) - .012 * np.cos(a)], 1), .0195 + .002 * np.sin(a * 4 + 1), 12, closed=True)
    A = np.array([T.front(np.linspace(-.026, .026, 6) * (1 + .15 * q) + .030 + .012 * q, np.full(6, .425 - .175 * q), .026 - .010 * q + .003 * np.cos(np.linspace(0, 9, 6))) for q in np.linspace(0, 1, 8)]); B_ = A - [0, .012, 0]; m.slab(A, B_)
    ch.ob("scarf", m, [teal], torso, ink=INK * .8)
    ch.ob("neck", M().loft(limb([(.08, .035, .035, 0, 0), (.06, .046, .046, 0, 0), (-.02, .046, .046, 0, 0), (-.04, .04, .04, 0, 0)], 8, 20)), [sk], torso, (0, .004, .455), ink=0)
    ch.ob("pelvis", M().ball((0, .010, -.07), (.140, .108, .075), 24, 10, e=2.4), [jeans], ch.hips)

    H = Head(.110, .110, .150, .140, .010, [(-1, .74), (-.7, .84), (-.3, 1.04), (.1, 1.08), (.5, 1.04), (1, 1.0)], [(-1, .96), (-.5, 1.0), (0, 1.0), (.5, 1.04), (1, 1.04)], e=2.1, p=.88, bumps=[(0, .10, -.128, .026, .006), (.060, .080, -.035, .034, .005)], mouth=-.078, jawlen=.026)
    head = head_mesh(ch, H, sh, (0, .004, .458), torso, [(.066, H.zc - .034, .022, "#d9705c", .55), (0, H.zc - .02, .02, "#cf7f66", .35), (.046, H.zc + .030, .018, "#a8665a", .35)], None, base)
    eyes(ch, H, head, .0455, .004, .0345, eye_mats("#6b4423", lid), scale=(1.10, .80, 1.02), depth=.42, iris=.56, pup=.33, lash=.0026, flick=.013)
    brow(ch, H, head, [(.016, .049), (.042, .060), (.080, .047)], [.0046, .0066, .0054, .0020], brw, amp=.95)
    nose_obj(ch, H, head, -.032, [(0, .010, 0, .0165, .017, .0140), (0, .003, .014, .009, .010, .018), (.0100, .003, -.003, .009, .011, .008)], nos, .002, 10)
    ear(ch, H, head, -.012, [sk], w=.016, h=.028, th=94)
    m = M()
    for sg in (1, -1): p = H.P(H.s_of(-.046), RAD(94) * sg, .007); m.tube(np.stack([0 * a[::2] + p[0], p[1] + .011 * np.sin(a[::2]), p[2] - .010 + .011 * np.cos(a[::2])], 1), .0019, 6, closed=True)
    ch.ob("earrings", m, [gold], head, ink=0)
    ch.ob("mole", M().ball(H.front(-.040, H.zc - .064, .0), .0022, 8, 6), [brw], head, ink=0)
    # Lockenkopf mit Dutt
    ln = ([0, 20, 40, 56, 68, 78, 88, 104, 130, 180], [.112, .108, .092, .062, .014, -.020, .000, -.030, -.082, -.092])
    ch.ob("hair", hair_shell(H, ln, lambda P, th, v: .010 + 0 * th, 60, 12), [hairm], head)
    bun = np.array([0, -.050, H.zc + .176])
    ch.ob("curls", curls(H, ln, 62, .0225, .008, 11, (bun, .046, 22)), [hairm], head, ink=INK * .8)
    m = M(); q = np.linspace(0, 1, 26)
    for sg, L_ in ((1, .075), (-1, .060)):
        p = H.P(H.s_of(-.002), RAD(70) * sg, .008); m.tube(np.stack([p[0] + sg * .004 * q + .0075 * np.cos(q * 19), p[1] + .0075 * np.sin(q * 19), p[2] + .03 - L_ * 1.2 * q], 1), .0042 * (1 - .5 * q**3), 6)
    ch.ob("strands", m, [hairm], head, ink=INK * .6)
    a = np.linspace(0, 2 * PI, 24, endpoint=False); ch.ob("scrunchie", M().tube(np.stack([.036 * np.sin(a), bun[1] + .006 + .034 * np.cos(a), bun[2] - .034 + .010 * np.cos(a)], 1), .009 + .002 * np.sin(a * 7), 8, closed=True), [teal], head, ink=INK * .6)
    LO = dict(lu=.0040, ld=.0052)
    mouth(ch, H, head, -.078, mouth_mats(lipm), dict(w=.024, c=.001, lu=.0046, ld=.0058, bow=.35, mn=.0020), {
        "bored": dict(w=.023, c=-.003), "smile": dict(w=.032, c=.011, z=-.003, ou=.001, od=.005, ut=.02, pu=3, **LO), "polite": dict(w=.034, c=.012, z=-.004, ou=.002, od=.009, ut=.02, pu=4, eu=.5, jaw=.1, **LO),
        "panic": dict(w=.034, c=-.005, ou=.011, od=.016, ut=.05, lt=.05, pu=6, eu=.36, wave=.0008, jaw=.5, **LO), "shocked": dict(w=.018, ou=.012, od=.020, pu=2, eu=.5, tg=.35, ut=.003, jaw=.75, **LO),
        "angry": dict(w=.027, c=-.008, z=.002, ou=.001, od=.004, ut=.012, lt=.012, pu=3, eu=.5, **LO), "sceptical": dict(w=.023, c=-.001, skew=.0055, dx=.005, z=.001),
        "open": dict(w=.024, ou=.006, od=.021, pu=2.1, eu=.52, ut=.007, tg=.42, jaw=.9, **LO), "oo": dict(w=.013, ou=.007, od=.010, pu=2, eu=.5, tg=.2, jaw=.35), "ee": dict(w=.031, c=.003, ou=.004, od=.007, pu=3, eu=.5, ut=.008, lt=.005, jaw=.2, **LO)})
    L1, L2 = .235, .215
    upper = [(.050, .010, .010, 0, 0), (.040, .031, .031, 0, 0), (.016, .047, .047, 0, 0), (-.03, .050, .049, 0, 0), (-.12, .046, .045, 0, 0), (-.205, .043, .043, 0, 0), (-.235, .040, .040, 0, 0), (-.257, .030, .030, 0, 0), (-.268, .008, .008, 0, 0)]
    fore = [(.036, .010, .010, 0, 0), (.027, .027, .027, 0, 0), (0, .040, .040, 0, 0), (-.06, .041, .040, 0, 0), (-.15, .040, .038, 0, 0), (-.190, .041, .038, 0, 0), (-.204, .030, .028, 0, 0), (-.208, .015, .015, 0, 0)]
    arm(ch, torso, (.142, -.004, .338), upper, fore, L1, L2, [coat], [coat, coat2], sk, tone=base, hand=.86, extra_f=lambda m, sg: m.loft(limb(ring(-.150, -.198, .0425, .002, .95), 9, 20), 1))
    leg(ch, .070, .070, .054, .042, .41, .40, jeans, shoe(.245, .044, .080), .080, [boot, plain("shoe_sole", "#1a1614", .8, .2)])
    for s in "LR":
        sn = bpy.data.objects[f"gast_shin_{s}"]; ch.ob(f"bootshaft_{s}", M().loft(limb(ring(-.285, -.405, .049, .003), 10, 20)), [boot], sn, ink=INK * .8)
    # Koffer: eigener Ursprung am Boden
    red = plain("suitcase_shell", "#c8402f", .35, .5, coat=.3); blk = plain("suitcase_black", "#222225", .5, .4); mt = plain("steel", "#b9bcc0", .25, .5, metal=1.0)
    sr = empty("gast_suitcase_root", None, (.36, -.02, 0), ch.coll, .1); m = M().box((0, 0, .305), (.36, .20, .50), .045, seg=4)
    ch.ob("suitcase", m, [red], sr); m = M()
    for x in (-.12, -.06, 0, .06, .12):
        for y in (.1005, -.1005): m.box((x, y, .305), (.016, .010, .40), .0045, seg=1)
    ch.ob("suitcase_ribs", m, [red], sr, ink=INK * .5); m = M()
    for x in (-.135, .135):
        for y in (-.065, .065): m.cyl((x, y, .026), .026, .022, "x", 16).box((x, y, .050), (.034, .030, .018), .004, seg=1)
    m.box((0, .101, .47), (.05, .008, .03), .003).tube(curve([(-.05, 0, .553), (-.045, 0, .580), (.045, 0, .580), (.05, 0, .553)], 9), .009, 8)
    ch.ob("suitcase_wheels", m, [blk], sr, ink=INK * .6); m = M()
    for x in (-.075, .075): m.tube([(x, -.070, .52), (x, -.070, .765)], .0065, 8)
    ch.ob("suitcase_rods", m, [mt], sr, ink=INK * .4); ch.ob("suitcase_handle", M().tube([(-.082, -.070, .775), (.082, -.070, .775)], .0135, 12), [blk], sr, ink=INK * .6)
    ch.spec.update(default="sceptical", neck=[0, .004, .458], suitcase=[.36, -.09, .775]); ch.done()
    return ch


# =============================================================================================== OMA
def build_oma():
    ch = Char("oma", hip=.640); INK = ch.ink = .0030
    base = "#efc3a8"
    sk = skin("oma_skin", base); sh = skin("oma_face", base, True); lid = skin("oma_lid", "#dda58f"); nos = skin("oma_nose", "#eaa995")
    hairm = plain("oma_hair", "#efebe8", .6, .35, noise=.05, scale=60); brw = plain("oma_brow", "#a9a19c", .8, .2)
    coat = quilt("oma_coat", "#b39ad0", "#7d66a0"); coat2 = plain("oma_coat_dark", "#8f76b2", .6, .3, sheen=.2); stock = plain("oma_stocking", "#d9b596", .7, .2); shm = plain("oma_shoe", "#6b4632", .5, .4)
    lipm = plain("oma_lip", "#a9504c", .5, .35); pearl = plain("pearl", "#f7f0e6", .2, .6, coat=.5); rim = plain("oma_rim", "#5b2f3a", .25, .5)
    T = Body([(-.092, .05, .04, .010, 2.2), (-.086, .152, .122, .012, 2.3), (-.04, .174, .142, .014, 2.3), (.05, .170, .138, .017, 2.3), (.135, .162, .130, .018, 2.3), (.215, .154, .116, .006, 2.3), (.272, .146, .100, -.006, 2.3),
              (.312, .120, .084, -.010, 2.2), (.342, .082, .070, -.006, 2.1), (.368, .058, .056, .000, 2), (.39, .04, .04, .002, 2)])
    torso = ch.ob("torso", M().loft(T.mesh(44, 26)), [coat], ch.hips)
    zf = np.linspace(-.075, .318, 14); m = M(); u = np.linspace(-1, 1, 5); X, Z = np.meshgrid(u * .017 + .012, zf); m.slab(T.front(X, Z, .0052 - .003 * np.abs(u)[None] ** 3), T.front(X, Z, -.002)); ch.ob("placket", m, [coat2], torso, ink=INK * .5)
    m = M()
    for z in (.285, .215, .145, .075, .005): m.merge(on_front(T, M().cyl((0, 0, 0), .0095, .007, "y", 12), .012, z, .005))
    ch.ob("buttons", m, [plain("oma_button", "#efe3cf", .3, .5)], torso, ink=INK * .5)
    m = M()
    for sg in (1, -1): m.merge(on_front(T, M().box((0, .003, 0), (.075, .012, .018), .005, rot=np.array(Matrix.Rotation(RAD(10) * sg, 3, "Y"))), sg * .098, .035, .002))
    ch.ob("pockets", m, [coat2], torso, ink=INK * .6)
    ch.ob("collar", fold_collar(T, .335, .072, drop=.040, rise=.026, gap=.22, point=.018, spread=1.25), [coat2], torso, ink=INK * .8)
    prof = [(.045, .172, .140), (.13, .186, .152), (.24, .198, .162), (.36, .206, .170)]
    o = ch.ob("skirt", coat_skirt(.36, prof), [coat], ch.hips); add_key(o, "sit", coat_skirt(.36, prof, sit=.27).verts()); add_key(o, "stride", coat_skirt(.36, prof, stride=.30).verts())
    ch.ob("neck", M().loft(limb([(.08, .035, .035, 0, 0), (.06, .046, .046, 0, 0), (-.02, .048, .046, 0, 0), (-.04, .04, .04, 0, 0)], 8, 20)), [sk], torso, (0, .004, .372), ink=0)
    H = Head(.114, .110, .138, .128, .010, [(-1, .86), (-.65, 1.0), (-.25, 1.12), (.15, 1.04), (.5, 1.0), (1, .98)], [(-1, 1.02), (-.5, 1.04), (0, 1.0), (.5, 1.02), (1, 1.02)], e=2.15, p=.86, bumps=[(0, .10, -.118, .026, .010), (.074, .070, -.048, .034, .008)], mouth=-.078, jawlen=.024)
    head = head_mesh(ch, H, sh, (0, .006, .374), torso, [(.070, H.zc - .036, .022, "#e5857a", .6), (0, H.zc - .02, .022, "#e59a88", .4), (.046, H.zc - .02, .016, "#cf9484", .35)], None, base)
    eyes(ch, H, head, .0465, .006, .0355, eye_mats("#5a7fa8", lid), scale=(1.06, .82, 1.02), depth=.42, iris=.52, pup=.31, lash=.0018)
    brow(ch, H, head, [(.014, .058), (.042, .067), (.080, .054)], [.0048, .0068, .0058, .003], brw, tufts=3, seed=2, amp=.9)
    nose_obj(ch, H, head, -.030, [(0, .014, -.002, .0215, .022, .0185), (0, .004, .016, .011, .012, .020), (.013, .005, -.006, .011, .013, .010)], nos, .0022, 10)
    ear(ch, H, head, -.012, [sk], w=.018, h=.034, th=95)
    m = M()
    for sg in (1, -1): m.ball(H.P(H.s_of(-.050), RAD(93) * sg, .009), .0075, 12, 8)
    ch.ob("pearls", m, [pearl], head, ink=INK * .4)
    L = [[(-.030, .083), (0, .087), (.030, .083)]]
    for sg in (1, -1):
        L += [[(sg * .034, -.044), (sg * .049, -.062), (sg * .050, -.086)], [(sg * .092, .010), (sg * .103, .017)], [(sg * .092, .000), (sg * .104, .000)], [(sg * .030, -.034), (sg * .048, -.040), (sg * .066, -.034)], [(sg * .034, -.092), (sg * .031, -.104)]]
    for x in (-.012, .0, .012): L += [[(x, -.060), (x * 1.05, -.0665)]]
    ch.ob("wrinkles", strokes(H, L, .0010), [plain("oma_line", "#c58673", .8, .1)], head, ink=0)
    ln = ([0, 20, 40, 56, 68, 78, 88, 104, 130, 180], [.098, .095, .083, .058, .016, -.022, .004, -.030, -.074, -.084])
    ch.ob("hair", hair_shell(H, ln, lambda P, th, v: .010 + 0 * th, 60, 12), [hairm], head); ch.ob("curls", curls(H, ln, 80, .0235, .011, 21, balls=True), [hairm], head, ink=INK * .8)
    ez = H.zc + .001; ye = float(H.front(.0465, ez)[1]) + .029; a = np.linspace(0, 2 * PI, 36, endpoint=False); m = M(); mg = M()
    sx = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8 * .0460; sz = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .8 * .0400
    for sg in (1, -1):
        w = -.13 * sg; c = np.array([.0510 * sg, ye, ez]); e1 = np.array([math.cos(w), math.sin(w), 0]); lift = .010 * sstep(.4, 1, sx * sg / .046) * (sz > 0)
        rimp = lambda k, o: c + np.array([0, o, 0]) + np.outer(sx * k, e1) + np.outer((sz + lift) * k, [0, 0, 1])
        m.tube(rimp(1, 0), .0046, 8, closed=True); mg.add(np.concatenate([rimp(.95, 0), [c + [0, .007, 0]]]), [(j, (j + 1) % 36, 36) for j in range(36)], None, 0, False)
        out = c + e1 * .047 * sg; es = H.P(H.s_of(.006), RAD(92) * sg, .006); m.tube(curve([out + [0, 0, .010], [es[0] * 1.03, .055, ez + .008], es], 7), .0034, 6)
    m.tube(curve([(-.0065, ye, ez + .006), (0, ye + .002, ez + .010), (.0065, ye, ez + .006)], 5), .0040, 7)
    gl = ch.ob("glasses", m, [rim], head, ink=INK * .35); ch.ob("glasses_lens", mg, [lens("oma_glass")], gl, ink=0).visible_shadow = False
    LO = dict(lu=.0032, ld=.0036)
    mouth(ch, H, head, -.078, mouth_mats(lipm), dict(w=.025, c=-.001, lu=.0030, ld=.0036, bow=.15, mn=.0020), {
        "determined": dict(w=.026, c=-.0065, z=.002, lu=.0022, ld=.0042, skew=.0012), "bored": dict(w=.024, c=-.004), "smile": dict(w=.034, c=.012, z=-.004, ou=.001, od=.005, ut=.02, pu=3, **LO), "polite": dict(w=.035, c=.013, z=-.004, ou=.003, od=.009, ut=.02, pu=4, eu=.5, jaw=.1, **LO),
        "panic": dict(w=.035, c=-.005, ou=.011, od=.015, ut=.05, lt=.05, pu=6, eu=.36, wave=.0010, jaw=.5, **LO), "shocked": dict(w=.018, ou=.012, od=.019, pu=2, eu=.5, tg=.35, ut=.003, jaw=.75, **LO),
        "angry": dict(w=.030, c=-.010, z=.003, ou=.002, od=.004, ut=.012, lt=.012, pu=3, eu=.5, **LO), "sceptical": dict(w=.024, c=-.001, skew=.005, dx=.004),
        "open": dict(w=.025, ou=.006, od=.020, pu=2.1, eu=.52, ut=.007, tg=.42, jaw=.9, **LO), "oo": dict(w=.014, ou=.007, od=.010, pu=2, eu=.5, tg=.2, jaw=.35), "ee": dict(w=.032, c=.002, ou=.004, od=.007, pu=3, eu=.5, ut=.008, lt=.005, jaw=.2, **LO)})
    L1, L2 = .205, .190
    upper = [(.052, .010, .010, 0, 0), (.042, .033, .033, 0, 0), (.016, .050, .050, 0, 0), (-.03, .054, .053, 0, 0), (-.11, .050, .049, 0, 0), (-.18, .046, .046, 0, 0), (-.205, .043, .043, 0, 0), (-.228, .032, .032, 0, 0), (-.240, .008, .008, 0, 0)]
    fore = [(.038, .010, .010, 0, 0), (.029, .029, .029, 0, 0), (0, .043, .043, 0, 0), (-.06, .043, .042, 0, 0), (-.135, .040, .038, 0, 0), (-.168, .039, .036, 0, 0), (-.180, .028, .026, 0, 0), (-.184, .015, .015, 0, 0)]
    arm(ch, torso, (.146, -.010, .266), upper, fore, L1, L2, [coat], [coat, coat2], sk, tone=base, hand=.86, extra_f=lambda m, sg: m.loft(limb(ring(-.142, -.176, .0405, .002, .95), 9, 20), 1))
    leg(ch, .076, .070, .052, .042, .290, .270, stock, shoe(.225, .046, .074, sole=.022), .074, [shm, plain("shoe_sole", "#1a1614", .8, .2)])
    ch.spec.update(default="determined", neck=[0, .006, .374], rollator_grip=[.235, .345, .815]); build_rollator(ch); ch.done()
    return ch


def build_rollator(ch):
    """Rollator, Ursprung am Boden zwischen den Hinterraedern."""
    INK = ch.ink * .8; r0 = empty("rollator_root", ch.root, (0, .375, 0), ch.coll, .12); B = lambda n, m, mats, ink=INK, par=r0, **k: build(n, m, mats, par, k.pop("loc", (0, 0, 0)), ch.coll, ink, **k)
    fr = plain("rollator_frame", "#8d2338", .3, .5, coat=.6); chrome = plain("chrome", "#d9dce0", .12, .6, metal=1.0); blk = plain("rubber_black", "#1c1c1e", .7, .3); wire = plain("rollator_wire", "#c9ccd0", .3, .5, metal=.8)
    x = .235; R = .088; m = M(); mc = M(); mg = M()
    for sg in (1, -1):
        X = sg * x; m.tube(curve([(X, .015, R + .045), (X, .050, .40), (X, .085, .70), (X, .075, .790), (X, .030, .815), (X, -.02, .815)], 18), .0125, 10)
        m.tube(curve([(X, .070, .56), (X, .20, .50), (X, .40, .30), (X, .47, R + .045)], 12), .0125, 10); m.tube([(X, .045, .345), (X, .385, .325)], .0095, 8)
        mg.tube([(X, -.085, .815), (X, -.030, .815), (X, .022, .815)], [.0165, .0172, .0168], 14); mg.tube(curve([(X, -.005, .800), (X, -.030, .780), (X, -.085, .772)], 6), .0048, 7)
        for y in (0.0, .47): m.box((X, y + .004, R + .040), (.040, .034, .022), .006)
        for y in (0.0, .47):
            for q in (-.0195, .0195): mc.box((X + q, y, R * .5 + .052), (.004, .020, R + .010), .0015)
    m.tube([(-x, .105, .585), (x, .105, .585)], .010, 8); m.tube([(-x, .435, .235), (x, .435, .235)], .010, 8); m.tube([(-x, .045, .345), (x, .045, .345)], .009, 8)
    fb = curve([(-x, .20, .500), (-x * .96, .345, .555), (-.10, .395, .570), (.10, .395, .570), (x * .96, .345, .555), (x, .20, .500)], 22); m.tube(fb, .0105, 9)     # vordere Stange
    B("rollator_frame", m, [fr]); B("rollator_forks", mc, [chrome], INK * .5); B("rollator_grips", mg, [blk])
    for n, X, y in (("BL", -x, 0), ("BR", x, 0), ("FL", -x, .47), ("FR", x, .47)):
        m = M(); a = np.linspace(0, 2 * PI, 28, endpoint=False); m.tube(np.stack([0 * a, (R - .013) * np.sin(a), (R - .013) * np.cos(a)], 1), .013, 10, 0, closed=True); m.cyl((0, 0, 0), R - .022, .012, "x", 28, 1).cyl((0, 0, 0), .017, .032, "x", 14, 2)
        for k in range(5): m.box((0, (R - .046) * math.sin(k * 2 * PI / 5), (R - .046) * math.cos(k * 2 * PI / 5)), (.0135, .018, .018), .003, 0)
        o = B(f"rollator_wheel_{n}", m, [blk, plain("wheel_grey", "#a9adb3", .4, .4), chrome], loc=(X, y, R)); o["radius"] = R
    # Korb vorn, Sitz
    m = M(); y0, y1, z0, z1, bx = .13, .385, .345, .520, .195
    for z in np.linspace(z0, z1, 5): m.tube([(-bx, y0, z), (bx, y0, z), (bx, y1, z), (-bx, y1, z)], .0032 if z < z1 - .01 else .0052, 6, closed=True)
    for t in np.linspace(-1, 1, 9): m.tube([(bx * t, y0, z1), (bx * t, y0, z0), (bx * t, y1, z0), (bx * t, y1, z1)], .0028, 5, round_ends=False)
    for t in np.linspace(0, 1, 6): y = y0 + (y1 - y0) * t; m.tube([(-bx, y, z1), (-bx, y, z0), (bx, y, z0), (bx, y, z1)], .0028, 5, round_ends=False)
    B("rollator_basket", m, [wire], 0)
    bag = plain("handbag", "#5a3a2a", .4, .45); m = M().box((-.02, .255, .445), (.26, .13, .18), .035, seg=4); m.tube(curve([(-.10, .255, .52), (-.08, .255, .60), (.04, .255, .60), (.06, .255, .52)], 14), .007, 8)
    B("handbag", m, [bag]); B("handbag_clasp", M().ball((-.018, .255, .542), (.013, .010, .010), 12, 8).ball((.002, .255, .542), (.013, .010, .010), 12, 8), [plain("gold", "#e6b44c", .25, .6, metal=1.0)], INK * .5)
    # runder Chrom-Scheinwerfer
    lp = empty("rollator_lamp", r0, (0, .435, .600), ch.coll, .05); a = np.linspace(-PI, PI, 28, endpoint=False)
    pr = [(.004, -.062), (.018, -.060), (.034, -.050), (.046, -.032), (.0525, -.010), (.0545, .004), (.0575, .008), (.0575, .015), (.0530, .018), (.0490, .014), (.0480, .006)]
    B("rollator_lamp_shell", M().loft(np.array([[(q * math.sin(t), y, q * math.cos(t)) for t in a] for q, y in pr])).ball((0, -.006, .058), (.006, .012, .006), 10, 8), [chrome], par=lp)
    B("rollator_lamp_mount", M().box((0, -.030, -.048), (.022, .024, .040), .004).cyl((0, -.040, -.030), .016, .034, "x", 14), [blk], INK * .6, lp)
    pr = [(.0475, .009), (.044, .014), (.034, .020), (.020, .0245), (.008, .026), (.002, .0262)]
    gm = glow("oma_lamp", "#ffe2a0", .35, "#f3ead0"); gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .12
    B("oma_lamp_glass", M().loft(np.array([[(q * math.sin(t), y, q * math.cos(t)) for t in a] for q, y in pr])), [gm], 0, lp)
    B("rollator_bell", M().ball((.150, .395, .588), (.022, .022, .015), 16, 8), [chrome], INK * .5)


# =============================================================================================== REQUISITEN
def build_props():
    co = bpy.data.collections.new("props"); bpy.context.scene.collection.children.link(co); I = .0011
    B = lambda n, m, mats, ink=I, par=None, loc=(0, 0, 0), **k: build(n, m, mats, par, loc, co, ink, **k)
    TB = np.diag([-1.0, -1, 1, 1])                                  # Vorderseite nach -Y (zur Figur, wenn in der Hand)
    # Kassette: in der XZ-Ebene, Seite A nach -Y, Seite B nach +Y
    blk = plain("cassette_body", "#2b2a2e", .4, .45); lab = plain("cassette_label", "#f4ecd6", .7, .2); org = plain("cassette_stripe", "#d9572b", .6, .3); wht = plain("cassette_hub", "#f2f2ee", .4, .4); txt = plain("badge_text", "#1d2733", .6, .2); win = plain("cassette_window", "#0f0f12", .15, .6); tape = plain("cassette_tape", "#4a2f22", .3, .5)
    c = B("cassette", M().box((0, 0, 0), (.1004, .0100, .0638), .0030).merge(plate_trap()), [blk], loc=(0, 0, 0)); c["hold"] = [0, .0, .012]; c["fist"] = .8
    for side, T in (("A", TB), ("B", np.eye(4))):
        def at(m, y, x=0, z=0):
            Q = np.eye(4); Q[:3, 3] = (x, y, z); return M().merge(M().merge(m, Q), T)
        B(f"cassette_label_{side}", at(M().box((0, 0, 0), (.0885, .0010, .0405), .0004), .0053, 0, .0060), [lab], 0, c); B(f"cassette_stripe_{side}", at(M().box((0, 0, 0), (.0885, .0010, .0065), .0004), .0056, 0, -.0060), [org], 0, c)
        B(f"cassette_window_{side}", at(M().box((0, 0, 0), (.0560, .0010, .0140), .0004), .0060, 0, -.0010), [win], 0, c)
        m = M()
        for sx in (-1, 1): m.merge(at(M().cyl((0, 0, 0), .0050, .0012, "y", 18), .0066, sx * .0205, -.0010)); [m.merge(at(M().box((.0030 * math.sin(k), 0, .0030 * math.cos(k)), (.0014, .0016, .0014), .0003), .0070, sx * .0205, -.0010)) for k in np.arange(6) * PI / 3]
        B(f"cassette_hubs_{side}", m, [wht], 0, c); B(f"cassette_text_{side}", at(text_mesh(f"SEITE {side}", .0135, fnt(), .0002), .0061, 0, .0168), [txt], 0, c)
        m = M()
        for sx in (-1, 1):
            for z in (-.0285, .0290): m.merge(at(M().cyl((0, 0, 0), .0018, .0008, "y", 10), .0052, sx * .0468, z))
        B(f"cassette_screws_{side}", m, [plain("steel", "#b9bcc0", .25, .5, metal=1.0)], 0, c)
    # Thermobecher aus Stahl
    st = plain("thermos_steel", "#c3c7cb", .22, .5, metal=1.0); rub = plain("thermos_rubber", "#23262a", .6, .3); redm = plain("thermos_red", "#b5342a", .4, .4); t = np.linspace(-PI, PI, 36, endpoint=False)
    lo = lambda pr: M().loft(np.array([[(r * math.sin(x), r * math.cos(x), z) for x in t] for r, z in pr]))
    th = B("thermos", lo([(.0265, -.0760), (.0285, -.0750), (.0295, -.0720), (.0300, -.0520), (.0330, .0350), (.0355, .0590), (.0365, .0625), (.0360, .0660), (.0350, .0668)]), [st], loc=(.16, 0, 0)); th["hold"] = [-.012, .008, -.004]; th["fist"] = .72
    B("thermos_band", lo([(.0310, -.0140), (.0328, -.0135), (.0336, -.0120), (.0352, .0200), (.0348, .0220), (.0330, .0225)]), [rub], I * .8, th); B("thermos_lid", lo([(.0350, .0640), (.0372, .0650), (.0376, .0680), (.0372, .0760), (.0350, .0800), (.0300, .0812), (.0290, .0790), (.005, .0785)]).box((0, .022, .0800), (.016, .010, .006), .002), [rub], I, th)
    B("thermos_ring", lo([(.0280, -.0765), (.0302, -.0758), (.0306, -.0735), (.0304, -.0690), (.0290, -.0680)]), [redm], I * .6, th)
    # Handy: Display nach -Y
    body = plain("phone_body", "#20242b", .3, .5); ph = B("phone", M().box((0, 0, .030), (.0760, .0092, .1580), .0044, seg=4), [body], loc=(.32, 0, 0)); ph["hold"] = [-.020, -.002, .026]; ph["fist"] = .62
    B("phone_bezel", M().box((0, -.0044, .030), (.0725, .0012, .1545), .0005), [plain("phone_glass", "#08090b", .08, .6)], 0, ph)
    V = [(-.0340, -.0052, -.0435), (.0340, -.0052, -.0435), (.0340, -.0052, .1035), (-.0340, -.0052, .1035)]
    B("phone_screen", M().add(V, [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], 0, False), [screen_mat()], 0, ph)
    B("phone_camera", M().box((.018, .0050, .088), (.028, .0030, .032), .0014).cyl((.012, .0066, .095), .0058, .002, "y", 16).cyl((.024, .0066, .081), .0058, .002, "y", 16), [body], I * .5, ph)
    # CB-Handmikrofon: Sprechgitter nach -Y
    cb = plain("cb_body", "#2a2b2e", .5, .4); a = np.linspace(-PI, PI, 32, endpoint=False)
    pr = [(-.056, .010, .008), (-.054, .0185, .0130), (-.045, .0225, .0155), (-.010, .0265, .0165), (.020, .0320, .0180), (.036, .0325, .0180), (.044, .0290, .0160), (.0475, .020, .011), (.048, .006, .004)]
    G = np.array([[(se_r(x, w, d, 3.2) * math.sin(x), se_r(x, w, d, 3.2) * math.cos(x), z) for x in a] for z, w, d in [tuple(q) for q in herm(np.arange(9), np.array(pr), np.linspace(0, 8, 20))]])
    h = B("cb_handset", M().loft(G), [cb], loc=(.48, 0, 0)); h["hold"] = [-.004, .0, -.004]; h["fist"] = .85
    m = M()
    for i in range(6): m.box((0, -.0172, .0100 + i * .0052), (.040 - abs(i - 2.5) * .003, .0030, .0022), .0008)
    B("cb_grille", m, [plain("cb_grille", "#8b9096", .35, .5, metal=.7)], 0, h); B("cb_button", M().box((-.0305, 0, .012), (.0085, .0160, .036), .003), [redm], I * .7, h)
    B("cb_plate", M().box((0, -.0158, -.022), (.026, .0020, .012), .0008), [lab], 0, h); B("cb_label", M().merge(M().merge(text_mesh("FUNK", .0088, fnt(), .0002), np.array([[1, 0, 0, 0], [0, 1, 0, .0170], [0, 0, 1, -.022], [0, 0, 0, 1.0]])), TB), [txt], 0, h)
    q = np.linspace(0, 1, 330); r = .0085 * np.clip(q / .06, 0, 1) * np.clip((1 - q) / .06, .1, 1); path = np.stack([r * np.cos(q * 2 * PI * 22), r * np.sin(q * 2 * PI * 22) + .03 * q**2, -.056 - .010 * np.clip(q / .06, 0, 1) - .22 * q], 1)
    B("cb_cable", M().tube(path, .0024, 6), [cb], 0, h)
    return co


def plate_trap():
    """dickerer Kassettenfuss (Trapez)."""
    P = np.array([(-.034, 0, -.0318), (.034, 0, -.0318), (.031, 0, -.0165), (-.031, 0, -.0165)])
    return plate(P, .0130, -.0065)


def screen_mat():
    """Handydisplay mit gepacktem Platzhalterbild (Karte mit Route)."""
    W, Hh = 270, 584; y, x = np.mgrid[0:Hh, 0:W].astype(float); C = np.empty((Hh, W, 3)); C[:] = lin("#e9ede4")
    def put(mask, col): C[mask] = lin(col)
    put(((x + y * .35) % 92 < 10), "#ffffff"); put(((y - x * .22) % 118 < 12), "#ffffff"); put((x - 215) ** 2 + (y - 380) ** 2 < 62**2, "#bfe0b0"); put((np.abs(y - 150 - 26 * np.sin(x / 45)) < 15), "#a9d3ea")
    rx = 92 + 60 * np.sin(np.clip((y - 90) / 400, 0, 1) * 4.2); put((np.abs(x - rx) < 9) & (y > 90) & (y < 455), "#2f6fe0"); put((x - rx[455, 0] if False else (x - 92 - 60 * math.sin(.9125 * 4.2))) ** 2 + (y - 455) ** 2 < 17**2, "#d8332a"); put((x - 92) ** 2 + (y - 90) ** 2 < 14**2, "#1d2733")
    put(y > Hh - 74, "#1d2733"); put((y > Hh - 50) & (y < Hh - 34) & (x > 24) & (x < 170), "#ffffff"); put(y < 52, "#ffffff"); put((y > 14) & (y < 38) & (x > 70) & (x < 200), "#1f8f8a")
    im = bpy.data.images.new("phone_screen_default", W, Hh); srgb = np.where(C <= .0031308, C * 12.92, 1.055 * C ** (1 / 2.4) - .055)
    im.pixels.foreach_set(np.concatenate([srgb, np.ones((Hh, W, 1))], 2).astype(np.float32).ravel()); im.pack()
    ma = bpy.data.materials.new("phone_screen"); ma.use_nodes = True; t = ma.node_tree; p = t.nodes["Principled BSDF"]; tx = nd(t, "ShaderNodeTexImage", image=im, extension="EXTEND")
    t.links.new(tx.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 1.0; p.inputs["Base Color"].default_value = (0, 0, 0, 1); p.inputs["Roughness"].default_value = .15
    return ma


if __name__ == "__main__":
    a = sys.argv; only = a[a.index("--only") + 1].split(",") if "--only" in a else ["manni", "uwe", "gast", "oma", "props"]
    out = a[a.index("--out") + 1] if "--out" in a else os.path.join(os.path.dirname(os.path.abspath(__file__)), "characters.blend")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import time
    for n in only:
        t0 = time.time(); globals()["build_" + n](); print("gebaut:", n, round(time.time() - t0, 1), "s", flush=True)
    import pose
    place = {"manni": 0.0, "uwe": 1.2, "gast": 2.4, "oma": 3.8}          # nur zum Ansehen nebeneinander; beim Anhaengen Wurzel frei setzen
    for n in only:
        if n == "props": continue
        pose.default(n); r = bpy.data.objects[f"{n}_root"]; r.location.x = place[n]
        if n == "gast": r.location.z = pose.stand_height(n); bpy.data.objects["gast_suitcase_root"].location.x += place[n]
    if "props" in only:
        for i, n in enumerate(("cassette", "thermos", "phone", "cb_handset")): bpy.data.objects[n].location = (-1.2 + .18 * i, 0, .3)
    bpy.context.scene.render.engine = "CYCLES"; bpy.context.scene.cycles.device = "CPU"; bpy.context.scene.cycles.transparent_max_bounces = 32
    for t in list(bpy.data.texts): bpy.data.texts.remove(t)
    for f in list(bpy.data.fonts):
        if f.users == 0: bpy.data.fonts.remove(f)
    tmp = out + ".neu.blend"; bpy.ops.wm.save_as_mainfile(filepath=tmp, compress=True, copy=True); os.replace(tmp, out)
    print("gespeichert", out, round(os.path.getsize(out) / 1e6, 2), "MB")
