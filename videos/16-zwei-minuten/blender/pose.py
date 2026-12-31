"""pose.py - Haltung, Blick, Mimik und Sprechen fuer die Figuren aus characters.blend.

Funktioniert auch, wenn die Sammlungen in eine andere Datei angehaengt (append) wurden: alles wird ueber
Objektnamen "<figur>_<teil>" gefunden, die Koerpermasse liegen als JSON in <figur>_root["spec"].

Alle Winkel in Grad.  +yaw = Kopf nach links der Figur (-X, gegen den Uhrzeigersinn von oben), +pitch = nach oben,
+roll = Neigung zur rechten Schulter (+X).
frame=None setzt nur Werte, frame=Zahl schreibt Keyframes.  blend = Dauer des Uebergangs in Bildern: vor dem neuen
Wert wird bei frame-blend der bis dahin geltende Wert gehalten (kein stundenlanges Hinueberwandern).
"""
import bpy, json, math
from mathutils import Vector, Matrix, Quaternion

R_ = math.radians
SG = {"L": -1, "R": 1}
WHEEL = dict(diameter=0.37, forward=0.42, up=0.33, tilt=25.0, rim=0.033)      # tilt = Neigung der Lenkradebene


def O(char, part):
    return bpy.data.objects[f"{char}_{part}"]


def has(char, part):
    return f"{char}_{part}" in bpy.data.objects


def spec(char):
    return json.loads(O(char, "root")["spec"])


# ------------------------------------------------------------------ Keyframes
def _bag(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return None
    from bpy_extras import anim_utils
    return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)


def _fc(idb, path, idx=0):
    b = _bag(idb)
    if b is None: return None
    for f in b.fcurves:
        if f.data_path == path and f.array_index == idx: return f
    return None


def value_at(idb, path, frame, idx=None):
    """Wert der Kurve bei frame, sonst der aktuelle Wert."""
    f = _fc(idb, path, idx or 0)
    if f and len(f.keyframe_points): return f.evaluate(frame)
    v = idb.path_resolve(path)
    return v if idx is None else v[idx]


def _put(owner, attr, val, frame=None, blend=0, idx=None):
    """owner.attr[idx] = val, optional mit Keyframe und Haltepunkt davor."""
    idb = owner.id_data; path = attr
    if owner != idb: path = owner.path_from_id(attr)
    if frame is not None and blend > 0:
        old = value_at(idb, path, frame - blend, idx)
        _w(owner, attr, old, idx); owner.keyframe_insert(attr, index=-1 if idx is None else idx, frame=frame - blend)
    _w(owner, attr, val, idx)
    if frame is not None:
        owner.keyframe_insert(attr, index=-1 if idx is None else idx, frame=frame)


def _w(owner, attr, val, idx):
    if idx is None: setattr(owner, attr, val)
    else: getattr(owner, attr)[idx] = val


def _vec(ob, attr, val, frame=None, blend=0):
    if attr == "rotation_quaternion":
        ob.rotation_mode = "QUATERNION"
        ref = Quaternion([value_at(ob, attr, frame - blend, i) for i in range(4)]) if frame is not None else ob.rotation_quaternion
        if ref.dot(val) < 0: val = -val
    for i, v in enumerate(val): _put(ob, attr, float(v), frame, blend, i)


def _key(char, part, name, val, frame=None, blend=0):
    ob = O(char, part); ks = ob.data.shape_keys
    if ks and name in ks.key_blocks: _put(ks.key_blocks[name], "value", float(val), frame, blend)


def shape(char, part, name, frame=None):
    kb = O(char, part).data.shape_keys.key_blocks[name]
    return kb.value if frame is None else value_at(kb.id_data, kb.path_from_id("value"), frame)


# ------------------------------------------------------------------ Kopf und Augen
def look_at_angle(char, yaw=0.0, pitch=0.0, frame=None, roll=None, eyes=0.30, blend=6):
    """Kopf drehen/nicken/neigen. eyes: so viel wandern die Pupillen zusaetzlich in dieselbe Richtung (0 = gar nicht)."""
    h = O(char, "head"); h.rotation_mode = "XYZ"
    base = h.get("counter", 0.0)
    _put(h, "rotation_euler", R_(pitch + base), frame, blend, 0); _put(h, "rotation_euler", R_(yaw), frame, blend, 2)
    if roll is not None: _put(h, "rotation_euler", R_(roll), frame, blend, 1)
    if eyes: set_gaze(char, yaw * eyes, pitch * eyes, frame, blend=max(1, blend - 3) if blend else 0)


def look_at_point(char, point, frame=None, eyes=0.30, blend=6):
    """Kopf zu einem Weltpunkt drehen."""
    h = O(char, "head"); bpy.context.view_layer.update()
    P = (h.parent.matrix_world @ Matrix.Translation(h.location)).inverted() @ Vector(point)
    P -= Vector((0, 0, spec(char)["eye"]["z"]))
    yaw = math.degrees(math.atan2(-P.x, P.y)); pit = math.degrees(math.atan2(P.z, math.hypot(P.x, P.y)))
    look_at_angle(char, yaw, pit - h.get("counter", 0.0), frame, eyes=0, blend=blend)


def set_gaze(char, yaw=0.0, pitch=0.0, frame=None, blend=3, cross=0.0):
    """nur die Pupillen: +yaw = nach links der Figur, +pitch = hoch. sinnvoll bis ca. 30/20 Grad. cross = Schielen."""
    yaw = max(-34, min(34, yaw)); pitch = max(-26, min(26, pitch))
    for s, sg in SG.items():
        e = O(char, f"eyeball_{s}")
        _put(e, "rotation_euler", R_(pitch), frame, blend, 0); _put(e, "rotation_euler", R_(yaw + sg * cross), frame, blend, 2)


# ------------------------------------------------------------------ Mimik
def _lid(o): return R_(-8 + 72 * o)                 # Oberlid: 0 zu, 0.35 muede, 0.7 normal, 1.1 aufgerissen
def _low(q): return R_(-(52 - 42 * q))              # Unterlid: 0 unten, 1 zugekniffen


# lid/low/tilt/brauen jeweils (links, rechts) oder ein Wert fuer beide
EXPR = {
    "neutral":   dict(lid=.68, low=.10, tilt=0, mouth={}),
    "bored":     dict(lid=.30, low=.32, tilt=4, down=.5, mouth={"bored": 1}),
    "smile":     dict(lid=.66, low=.42, tilt=0, up=.5, mouth={"smile": 1}),
    "polite":    dict(lid=.86, low=.12, tilt=0, up=.9, arch=.5, mouth={"polite": 1}),
    "panic":     dict(lid=1.16, low=0, tilt=0, up=.9, worried=1.0, pupil=-1, mouth={"panic": 1}, sweat=1),
    "shocked":   dict(lid=1.12, low=0, tilt=0, up=1.25, arch=.6, pupil=-.7, mouth={"shocked": 1}),
    "angry":     dict(lid=.50, low=.38, tilt=17, angry=1.0, down=.3, mouth={"angry": 1}),
    "sceptical": dict(lid=(.72, .40), low=(.15, .40), tilt=(0, 5), up=(1.1, -.3), arch=(.7, 0), angry=(0, .45), mouth={"sceptical": 1}),
}
EXPR_CHAR = {                                       # Feinheiten je Figur
    "manni": {"neutral": dict(lid=.46, low=.25, tilt=3), "smile": dict(lid=.42, low=.5, up=.3), "panic": dict(up=.55), "shocked": dict(up=.75)},
    "uwe": {"panic": dict(glasses=1)},
    "gast": {"sceptical": dict(up=(.85, -.35), low=(.05, .22), lid=(.72, .42)), "shocked": dict(up=.9), "panic": dict(up=.7), "polite": dict(up=.7)},
    "oma": {"neutral": dict(lid=.55, low=.25, tilt=8, angry=.45), "angry": dict(lid=.48)},
}
DEFAULT = {"manni": "bored", "uwe": "polite", "gast": "sceptical", "oma": "determined"}
EXPR["determined"] = dict(lid=.56, low=.34, tilt=12, angry=.75, down=.1, mouth={"determined": 1, "bored": .0})


def _pair(v): return v if isinstance(v, (tuple, list)) else (v, v)


def expression(char, name):
    e = {**EXPR[name], **EXPR_CHAR.get(char, {}).get(name, {})}
    return e


def set_face(char, expr="neutral", frame=None, blend=4, amount=1.0):
    """Gesichtsausdruck: neutral, bored, smile, polite, panic, shocked, angry, sceptical, determined."""
    if expr == "default": expr = DEFAULT[char]
    e = expression(char, expr); n = expression(char, "neutral"); k = amount
    for i, s in enumerate("LR"):
        sg = SG[s]; mix = lambda key, d=0: _pair(n.get(key, d))[i] * (1 - k) + _pair(e.get(key, d))[i] * k
        t, b = O(char, f"lidtop_{s}"), O(char, f"lidbot_{s}")
        _put(t, "rotation_euler", _lid(mix("lid")), frame, blend, 0); _put(t, "rotation_euler", R_(-sg * mix("tilt")), frame, blend, 1)
        _put(b, "rotation_euler", _low(mix("low")), frame, blend, 0)
        for q in ("up", "angry", "worried", "arch"):
            v = mix(q) - (mix("down") if q == "up" else 0)
            _key(char, f"brow_{s}", q, v, frame, blend)
        p = mix("pupil"); _key(char, f"pupil_{s}", "small", max(0, -p), frame, blend); _key(char, f"pupil_{s}", "big", max(0, p), frame, blend)
    O(char, "root")["expr"] = expr
    m = e["mouth"]; ks = O(char, "mouth").data.shape_keys.key_blocks
    for kb in ks[1:]:
        if kb.name in ("open", "oo", "ee"): continue
        _put(kb, "value", k * m.get(kb.name, 0.0), frame, blend)
    if has(char, "sweat"):
        on = e.get("sweat", 0) * k
        _vec(O(char, "sweat"), "scale", [max(.001, on)] * 3, frame, blend)
    if has(char, "glasses"):
        g = e.get("glasses", 0) * k; ob = O(char, "glasses")
        _put(ob, "rotation_euler", R_(7 * g), frame, blend, 1); _put(ob, "location", -.010 * g, frame, blend, 2)


def set_mouth(char, open_amount=0.0, frame=None, viseme="a", blend=0):
    """Sprechen, zusaetzlich zum Ausdruck. open_amount 0..1; viseme 'a' (offen), 'o' (rund), 'e' (breit).
    Fuer Lippenbewegung einfach alle 2-3 Bilder einen Wert setzen.  Kiefer und Zahnstocher folgen per Treiber."""
    tgt = {"a": "open", "o": "oo", "e": "ee"}[viseme]
    for n in ("open", "oo", "ee"): _key(char, "mouth", n, open_amount if n == tgt else 0.0, frame, blend)


def blink(char, frame, length=5):
    """einmal blinzeln, Lidschluss bei frame."""
    a, b = max(2, length // 2), length - length // 2
    for s in "LR":
        for part, shut in (("lidtop", R_(-6)), ("lidbot", R_(-12))):
            ob = O(char, f"{part}_{s}"); v0 = value_at(ob, "rotation_euler", frame - a, 0); v1 = value_at(ob, "rotation_euler", frame + b, 0)
            for f, v in ((frame - a, v0), (frame + b, v1), (frame, shut)):
                ob.rotation_euler[0] = v; ob.keyframe_insert("rotation_euler", index=0, frame=f)


def close_eyes(char, amount=1.0, frame=None, blend=2):
    for s in "LR":
        for part, shut in (("lidtop", R_(-6)), ("lidbot", R_(-12))):
            ob = O(char, f"{part}_{s}"); v = ob.rotation_euler[0]; _put(ob, "rotation_euler", v + (shut - v) * amount, frame, blend, 0)


# ------------------------------------------------------------------ Gliedmassen (Zwei-Knochen-IK)
def _M(x, y, z): return Matrix((x, y, z)).transposed()


def _two_bone(S, W, L1, L2, pole):
    d = W - S; D = max(abs(L1 - L2) + .01, min(d.length, L1 + L2 - .0008)); u = d.normalized(); W = S + u * D
    p = Vector(pole); p = p - u * p.dot(u)
    p = p.normalized() if p.length > 1e-5 else u.orthogonal().normalized()
    ca = (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D); ca = max(-1, min(1, ca))
    return S + u * L1 * ca + p * L1 * math.sqrt(1 - ca * ca), W, p


def _hand_basis(side, F, N):
    """F Fingerrichtung, N wohin die Handflaeche zeigt."""
    z = -Vector(F).normalized(); x = Vector(N) * (-SG[side]); x = (x - z * x.dot(z)).normalized()
    return _M(x, z.cross(x), z)


def _torso_mat(char):
    t = O(char, "torso"); h = O(char, "hips")
    return Matrix.Translation(h.location) @ h.rotation_euler.to_matrix().to_4x4() @ Matrix.Translation(t.location) @ t.rotation_euler.to_matrix().to_4x4()


def place_hand(char, side, F, N, grip=None, wrist=None, fist=1.0, flat=0.0, pole=None, frame=None, blend=8):
    """Hand an einen Punkt im Raum von <char>_root bringen: grip = Mitte der Stange in der Faust ODER wrist = Handgelenk.
    F Fingerrichtung, N Blickrichtung der Handflaeche, fist 0..1 Faust, flat 0..1 flache Hand, pole Ellbogenrichtung."""
    a = spec(char)["arm"]; sg = SG[side]; T = _torso_mat(char)
    S = T @ Vector((a["shoulder"][0] * sg, a["shoulder"][1], a["shoulder"][2])); Rh = _hand_basis(side, F, N)
    W = Vector(wrist) if wrist is not None else Vector(grip) - Rh @ Vector((-a["R"] * sg, 0, -a["palm"]))
    E, W, p = _two_bone(S, W, a["L1"], a["L2"], pole or (sg * .55, -.25, -1))
    Rs = []
    for A, B in ((S, E), (E, W)):
        z = (A - B).normalized(); y = -p; y = (y - z * y.dot(z)); y = y.normalized() if y.length > 1e-4 else z.orthogonal().normalized()
        Rs.append(_M(y.cross(z), y, z))
    x = Rs[0].col[0]; z = Rs[1].col[2]; x = (x - z * x.dot(z)).normalized(); Rs[1] = _M(x, z.cross(x), z)
    Rt = T.to_3x3()
    for part, q in ((f"upperarm_{side}", Rt.transposed() @ Rs[0]), (f"forearm_{side}", Rs[0].transposed() @ Rs[1]), (f"hand_{side}", Rs[1].transposed() @ Rh)):
        _vec(O(char, part), "rotation_quaternion", q.to_quaternion(), frame, blend)
    _key(char, f"hand_{side}", "grip", fist, frame, blend); _key(char, f"hand_{side}", "flat", flat, frame, blend)


def place_foot(char, side, ankle, toe=(0, 1, 0), up=(0, 0, 1), knee=(0, 1, .35), frame=None, blend=8):
    l = spec(char)["leg"]; sg = SG[side]; h = O(char, "hips")
    H = Matrix.Translation(h.location) @ h.rotation_euler.to_matrix().to_4x4(); S = H @ Vector((l["hip"][0] * sg, l["hip"][1], l["hip"][2]))
    E, W, p = _two_bone(S, Vector(ankle), l["L1"], l["L2"], (knee[0] * sg, knee[1], knee[2])); Rs = []
    for A, B in ((S, E), (E, W)):
        z = (A - B).normalized(); y = p - z * p.dot(z); y = y.normalized() if y.length > 1e-4 else z.orthogonal().normalized(); Rs.append(_M(y.cross(z), y, z))
    y = Vector(toe).normalized(); z = Vector(up); z = (z - y * z.dot(y)).normalized(); Rf = _M(y.cross(z), y, z); Rh = H.to_3x3()
    for part, q in ((f"thigh_{side}", Rh.transposed() @ Rs[0]), (f"shin_{side}", Rs[0].transposed() @ Rs[1]), (f"foot_{side}", Rs[1].transposed() @ Rf)):
        _vec(O(char, part), "rotation_quaternion", q.to_quaternion(), frame, blend)


def stand_height(char):
    """So hoch muss <char>_root ueber dem Boden liegen, wenn die Figur steht (Oma: 0, Ursprung am Boden)."""
    l = spec(char)["leg"]; return max(0.0, (l["L1"] + l["L2"]) * .992 + l["foot"] - l["hip"][2] - spec(char)["hip"])


def _ground(char): return -stand_height(char)


def legs(char, mode="car", frame=None, blend=8, floor=None, reach=.60):
    """'car' sitzend im Auto (floor = Boden unter dem Hueftpunkt, Standard -0.30), 'chair' aufrecht sitzend
    (floor nur angeben, wenn der Boden hoeher liegt als die Beine lang sind), 'stand'."""
    l = spec(char)["leg"]; hx = l["hip"][0]; f = l["foot"]; fl = -.30 if floor is None else floor
    for s, sg in SG.items():
        if mode == "car": place_foot(char, s, (sg * hx * 1.25, reach + (.05 if s == "R" else 0), fl + f + .05), (0, .82, .5), (0, -.5, .85), (.25, .2, 1), frame, blend)
        elif mode == "chair": place_foot(char, s, (sg * hx * 1.15, l["L1"] * .98 + (.14 if floor is not None else 0), l["hip"][2] - l["L2"] * .97 if floor is None else floor + f), (sg * .12, 1, 0), (0, 0, 1), (.1, 1, .6), frame, blend)
        else: place_foot(char, s, (sg * hx * 1.12, 0, _ground(char) + f), (sg * .16, 1, 0), (0, 0, 1), (.06, 1, 0), frame, blend)
    if has(char, "skirt"):                      # Mantelschoss legt sich auf die Oberschenkel
        _key(char, "skirt", "sit", 0.0 if mode == "stand" else 1.0, frame, blend); _key(char, "skirt", "stride", 0.0, frame, blend)
        dirs = [O(char, f"thigh_{s}").rotation_quaternion @ Vector((0, 0, -1)) for s in SG]; v = (dirs[0] + dirs[1]) / 2
        _put(O(char, "skirt"), "rotation_euler", 0.0 if mode == "stand" else math.atan2(v.z, v.y), frame, blend, 0)
    O(char, "root")["legs"] = mode


def lean(char, forward=0.0, side=0.0, twist=0.0, frame=None, blend=8):
    """Oberkoerper neigen; der Kopf gleicht die Vorneigung aus."""
    t = O(char, "torso"); _put(t, "rotation_euler", R_(-forward), frame, blend, 0); _put(t, "rotation_euler", R_(side), frame, blend, 1); _put(t, "rotation_euler", R_(-twist), frame, blend, 2)
    h = O(char, "head"); old = h.get("counter", 0.0); h["counter"] = forward * .85
    _put(h, "rotation_euler", h.rotation_euler[0] + R_(h["counter"] - old), frame, blend, 0)


# ------------------------------------------------------------------ Posen
def wheel_point(clock, wheel=None):
    """Punkt, Tangente (nach oben) und Richtung zur Nabe; clock in Grad ab 12 Uhr, + = rechts (Sicht des Fahrers)."""
    w = {**WHEEL, **(wheel or {})}; t = R_(w["tilt"]); a = R_(clock); h = Vector((1, 0, 0)); v = Vector((0, math.sin(t), math.cos(t)))
    r = w["diameter"] / 2 - w["rim"] / 2 * 0; C = Vector((0, w["forward"], w["up"])) + Vector(w.get("offset", (0, 0, 0)))
    out = h * math.sin(a) + v * math.cos(a); tan = (h * math.cos(a) - v * math.sin(a)) * (-1 if clock >= 0 else 1)
    return C + out * r, tan, -out, Vector((0, math.cos(t), -math.sin(t)))


def grip_wheel(char, side, clock=None, wheel=None, turn=0.0, frame=None, blend=8):
    """eine Hand ans Lenkrad; clock Standard 68 Grad rechts/links von 12 Uhr, turn = Lenkeinschlag (+ = nach rechts)."""
    sg = SG[side]; P, T, c, F = wheel_point((sg * 68 if clock is None else clock) + 0.0, wheel)
    if turn:
        P, _, c, F = wheel_point((sg * 68 if clock is None else clock) + turn, wheel); T = F.cross(c) * -1 if side == "R" else F.cross(c)
    T = T.normalized()
    F = (F * math.cos(R_(24)) + c * math.sin(R_(24))).normalized(); N = (c - F * c.dot(F)).normalized()
    F = (F * math.cos(R_(18)) + T * math.sin(R_(18))).normalized()
    place_hand(char, side, F, N, grip=P, fist=1, frame=frame, blend=blend)


def set_pose(char, pose="drive", frame=None, blend=8, seated=None, wheel=None, clock=68, turn=0.0, target=None, hand="R", tilt=0.0, floor=None, height=1.0, head=True):
    """drive | stand | sit | suitcase (Gast, rechte Hand am Koffergriff) | reach_radio | drink | hold_phone | arms_up | push (nur stehend) | rollator (Oma)
    seated: None = Beine lassen, wie sie sind; True/False erzwingt Sitzen/Stehen.  wheel: dict(diameter, forward, up, tilt).
    target: Zielpunkt der Hand im Raum von <char>_root (reach_radio, hold_phone).  hand: 'R' oder 'L'.  tilt: Becher kippen."""
    k = dict(frame=frame, blend=blend); a = spec(char)["arm"]; ro = O(char, "root"); other = "L" if hand == "R" else "R"; sg = SG[hand]
    if seated is None and "legs" not in ro: seated = pose != "stand"
    if pose in ("stand", "push", "rollator", "suitcase"): seated = False
    if pose in ("drive", "sit"): seated = True if seated is None else seated
    for i, v in enumerate((0, 0, spec(char)["hip"] - (.045 if pose == "push" else 0))): _put(O(char, "hips"), "location", v, frame, blend, i)
    if seated is not None: legs(char, ("car" if pose != "sit" else "chair") if seated else "stand", floor=floor, **k)
    on_wheel = ro.get("legs") == "car"
    ro["pose"] = pose
    base = {"drive": -7, "sit": -4, "reach_radio": 3, "drink": -7, "hold_phone": -6, "arms_up": -9, "stand": 0, "suitcase": 0, "push": 38, "rollator": 17}[pose] if ro.get("legs") != "stand" or pose in ("push", "rollator") else 0
    lean(char, base, side=(7 * sg if pose == "reach_radio" else 0), twist=(6 * sg if pose == "reach_radio" else 0), **k)
    if pose == "push" and head: look_at_angle(char, 0, -6, eyes=0, **k)
    S = lambda s: _torso_mat(char) @ Vector((a["shoulder"][0] * SG[s], a["shoulder"][1], a["shoulder"][2])); L = a["L1"] + a["L2"]
    def rest(s):
        g = SG[s]; lg = spec(char)["leg"]
        if on_wheel: grip_wheel(char, s, g * clock, wheel, turn, **k)
        elif ro.get("legs") == "chair": place_hand(char, s, (-g * .35, .9, -.12), (0, 0, -1), wrist=(g * (lg["hip"][0] + .045), .22, lg["hip"][2] + lg["r"] + .055), fist=0, **k)
        else: place_hand(char, s, (g * .03, .12, -1), (-g, .15, 0), wrist=S(s) + Vector((g * .075, .035, -L * .985)), fist=.35, pole=(g * .3, -1, 0), **k)
    if pose == "drive":
        for s, g in SG.items(): grip_wheel(char, s, g * clock, wheel, turn, **k)
    elif pose in ("stand", "sit"):
        for s in SG: rest(s)
    elif pose == "suitcase":
        rest("L"); g = spec(char)["suitcase"]; place_hand(char, "R", (.05, .10, -1), (0, -1, -.1), grip=(g[0], g[1], g[2] + _ground(char)), fist=1, pole=(.5, -1, 0), **k)
    elif pose == "reach_radio":
        rest(other); P = Vector(target or (sg * .33, .46, .20))
        place_hand(char, hand, (sg * .25, .92, -.18), (-sg * .55, 0, -.8), grip=P, fist=.35, pole=(sg * .8, -.3, -.6), **k)
    elif pose == "drink":
        rest(other); bpy.context.view_layer.update()
        h = O(char, "head"); Mh = _torso_mat(char) @ Matrix.Translation(h.location) @ h.rotation_euler.to_matrix().to_4x4(); m = Mh @ Vector(spec(char)["mouth_pos"])
        q = Matrix.Rotation(R_(tilt), 3, "X"); P = m + q @ Vector((0, .044, -.055)) if tilt else m + Vector((sg * .02, .085, -.115))
        place_hand(char, hand, q @ Vector((-sg * .80, .60, 0)), q @ Vector((-sg * .60, -.80, 0)), grip=P, fist=.85, pole=(sg * .9, .1, -.6), **k)
    elif pose == "hold_phone":
        rest(other); P = Vector(target) if target else (Vector((sg * .15, .33, .45)) if ro.get("legs") != "stand" else S(hand) + Vector((-sg * .06, .30, -.03)))
        eye = Vector((0, .1, spec(char)["neck"][2] + spec(char)["eye"]["z"])); F = (P + Vector((0, 0, .05)) - eye).normalized()
        place_hand(char, hand, F, (-sg, .2 * sg * 0, 0), grip=P, fist=.62, pole=(sg * .6, -.2, -1), **k)
    elif pose == "arms_up":
        for s, g in SG.items(): place_hand(char, s, (g * .22, .12, 1), (0, 1, -.05), wrist=S(s) + Vector((g * .085, .11, L * .62)), fist=0, flat=.75, pole=(g * 1, .1, -.35), **k)
    elif pose == "push":
        gz = _ground(char); z = gz + height
        for s, g in SG.items():
            sh = S(s); W = Vector((g * a["shoulder"][0] * .92, 0, z - .045)); W.y = sh.y + math.sqrt(max(.01, (L * .992) ** 2 - (W.z - sh.z) ** 2 - (W.x - sh.x) ** 2))
            place_hand(char, s, (0, .22, .97), (0, 1, -.22), wrist=W, fist=0, flat=1, pole=(g * .6, -.2, -1), **k); ro["push_y"] = W.y + .012; ro["push_h"] = height
        for s, g in SG.items():
            l = spec(char)["leg"]; place_foot(char, s, (g * l["hip"][0], -.06 if s == "L" else -.38, gz + l["foot"] + (0 if s == "L" else .075)), (0, 1, 0) if s == "L" else (0, .82, -.57), (0, 0, 1), (.05, 1, .2), **k)
    elif pose == "rollator":
        _rollator_hands(char, **k)
    else: raise ValueError(pose)


def _rollator_hands(char, frame=None, blend=0):
    g0 = spec(char)["rollator_grip"]
    for s, g in SG.items(): place_hand(char, s, (0, .28, -.96), (-g, 0, 0), grip=(g0[0] * g, g0[1], g0[2]), fist=1, pole=(g * .6, -1, -.4), frame=frame, blend=blend)


def default(char):
    """Grundhaltung und Grundgesicht."""
    set_pose(char, {"gast": "suitcase", "oma": "rollator"}.get(char, "drive")); set_face(char, "default"); look_at_angle(char, 0, 0, roll=0); set_gaze(char, 0, -3 if char == "manni" else 0); set_mouth(char, 0)


# ------------------------------------------------------------------ Gehen
def walk(char, phase, frame=None, step=None, bob=.014, lift=None, arms="auto"):
    """Ein Bild des Gehens. phase 0..1 = ein voller Zyklus (zwei Schritte), darf weiterlaufen (1.3 = 0.3, Raeder rollen mit).
    Gibt den zurueckgelegten Weg in Metern zurueck: die Wurzel selbst nach vorn schieben (root.location.y += Weg).
    arms: 'auto' = schwingen, bei Pose push/rollator bleiben die Haende fest; 'keep' = nichts an den Armen aendern."""
    ro = O(char, "root"); sp = spec(char); l = sp["leg"]; gz = _ground(char); pose = ro.get("pose", "stand"); push = pose == "push"
    step = step or (.20 if char == "oma" else .30 if push else .38); lift = lift if lift is not None else (.035 if char == "oma" else .07); k = dict(frame=frame, blend=0)
    q = phase % 1.0; LL = l["L1"] + l["L2"]; hz = sp["hip"] - .006 - step * step / (8 * LL) - bob * .5 * math.cos(4 * math.pi * q) - (.045 if push else 0); hp = O(char, "hips")
    for i, v in enumerate((.012 * math.sin(2 * math.pi * q), 0.0, hz)): _put(hp, "location", v, frame, 0, i)
    t = O(char, "torso"); fw = {"push": 38, "rollator": 17}.get(pose, 4)
    _put(t, "rotation_euler", R_(-fw + 1.2 * math.cos(4 * math.pi * q)), frame, 0, 0); _put(t, "rotation_euler", R_(-1.8 * math.sin(2 * math.pi * q)), frame, 0, 1)
    back = -.20 if push else 0.0
    for s, off in (("L", 0.0), ("R", .5)):
        u = (q + off) % 1.0
        if u < .5: y = step * (.5 - 2 * u); z = 0; p = 0 if u < .38 else (u - .38) / .12 * .30
        else:
            w = (u - .5) * 2; e = w * w * (3 - 2 * w); y = step * (e - .5); z = lift * math.sin(math.pi * w) ** .9; p = .30 * (1 - w) - .22 * math.sin(math.pi * w * .5) * w
        a = p if not push else (p * 1.6 if p > 0 else p)
        place_foot(char, s, (SG[s] * l["hip"][0] * 1.02, y + back, gz + l["foot"] + z + max(0, a) * .10), (0, math.cos(a), -math.sin(a)), (0, 0, 1), (.04, 1, .1), **k)
    if arms == "auto":
        if push:
            A = sp["arm"]; L = A["L1"] + A["L2"]
            for s, g in SG.items():
                place_hand(char, s, (0, .22, .97), (0, 1, -.22), wrist=(g * A["shoulder"][0] * .92, ro.get("push_y", .7) - .012, gz + ro.get("push_h", 1.0) - .045), fist=0, flat=1, pole=(g * .6, -.2, -1), **k)
        elif pose == "rollator": _rollator_hands(char, **k)
        else:
            A = sp["arm"]; L = A["L1"] + A["L2"]
            for s, g in SG.items():
                sw = .5 * math.sin(2 * math.pi * q + (math.pi / 2 if s == "R" else -math.pi / 2)); S = _torso_mat(char) @ Vector((A["shoulder"][0] * g, A["shoulder"][1], A["shoulder"][2]))
                place_hand(char, s, (g * .03, .12 + sw, -1), (-g, .15, 0), wrist=S + Vector((g * .075, L * .95 * math.sin(sw), -L * .95 * math.cos(sw))), fist=.4, pole=(g * .3, -1, -.1), **k)
    if has(char, "skirt"): _key(char, "skirt", "stride", 1.0, frame, 0)
    dist = phase * 2 * step
    for w in ("FL", "FR", "BL", "BR"):
        n = f"rollator_wheel_{w}"
        if pose == "rollator" and n in bpy.data.objects: _put(bpy.data.objects[n], "rotation_euler", -dist / bpy.data.objects[n]["radius"], frame, 0, 0)
    return dist


# ------------------------------------------------------------------ Requisiten und Kontur
def lamp(on, frame=None, strength=30.0):
    """Omas Scheinwerfer: Leuchtstaerke des Materials 'oma_lamp' (True/False oder Zahl), mit frame harter Schnitt."""
    p = bpy.data.materials["oma_lamp"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; p.default_value = (strength if on is True else .35 if on is False else float(on))
    if frame is not None: p.keyframe_insert("default_value", frame=frame)


def give(prop, char, side="R", frame=None, loc=None, rot=(0, 0, 0)):
    """Requisit in die Hand legen (Constraint 'Child Of' auf <char>_grip_<side>); mit frame wird der Einfluss gekeyt (Schnitt)."""
    ob = bpy.data.objects[prop] if isinstance(prop, str) else prop; name = f"hand_{char}_{side}"; c = ob.constraints.get(name)
    if c is None:
        c = ob.constraints.new("CHILD_OF"); c.name = name; c.target = O(char, f"grip_{side}"); c.inverse_matrix = Matrix(); c.use_scale_x = c.use_scale_y = c.use_scale_z = False
        c.influence = 0
    if ob.hide_render: show(ob.name, True)
    if loc is None:
        loc = list(ob.get("hold", (0, 0, 0))); loc[0] *= SG[side]
    ob.location = loc; ob.rotation_euler = [R_(x) for x in rot]
    for q in ob.constraints:
        if q.type == "CHILD_OF" and (q == c or frame is not None): _put(q, "influence", 1.0 if q == c else 0.0, frame)
        elif q.type == "CHILD_OF": q.influence = 0
    if frame is not None:
        for q in ob.constraints:
            if q.type == "CHILD_OF":
                f = _fc(ob, q.path_from_id("influence"))
                for p in f.keyframe_points: p.interpolation = "CONSTANT"
    return ob


def show(names, visible, frame=None):
    """Objekte samt Kindern ein-/ausblenden (Render und Ansicht)."""
    for n in ([names] if isinstance(names, str) else names):
        ob = bpy.data.objects[n]
        for o in [ob, *ob.children_recursive]:
            o.hide_render = not visible; o.hide_viewport = False
            if frame is not None: o.keyframe_insert("hide_render", frame=frame)


def set_outline(char_or_objects, factor=1.0):
    """Konturstaerke anpassen (1 = gebaut fuer ca. 0.8 m Abstand; bei 3 m etwa 2, bei 10 m etwa 5)."""
    obs = list(bpy.data.collections[char_or_objects].all_objects) if isinstance(char_or_objects, str) else char_or_objects
    for o in obs:
        m = o.modifiers.get("ink") if o.type == "MESH" else None
        if m: m.thickness = o["ink"] * factor


def set_phone_screen(image_path):
    """Bild auf das Handydisplay legen (Hochformat ca. 9:19)."""
    im = bpy.data.images.load(image_path, check_existing=True)
    for n in bpy.data.materials["phone_screen"].node_tree.nodes:
        if n.type == "TEX_IMAGE": n.image = im
    return im
