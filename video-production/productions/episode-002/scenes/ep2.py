"""Episode 2 – Flucht durchs Tor, Regenjagd, Cockpit, Brücke.

Usage: blender -b -P ep2.py -- <plate|all> [profile]   oder  python3 ep2.py <plate|all> [profile]
Hallen-Plates nutzen build() aus Episode 1 (gleiche Halle = Kontinuität).
"""
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/First-/.claude/skills/cinematic-video-director/scripts")
sys.path.insert(0, "/home/user/First-/video-production/productions/episode-001/scenes")
import blender_kit as K  # noqa: E402
import bpy  # noqa: E402
import hall  # noqa: E402

OUT = Path(os.environ.get("CVD_OUT", Path(__file__).resolve().parent / "plates"))
OVERSCAN = 1.2
FONT_LOGO = "/home/user/First-/video-production/assets/fonts/Rajdhani-Bold.ttf"


# ---------------------------------------------------------------- Halle: Torflucht
def gate_scene(car_y, gate_h=4.65, light_scale=0.35):
    car = hall.build(head_on=True, police=True, gate_h=gate_h)
    car.location.y = car_y
    # Blaulicht draußen dämpfen (sonst überstrahlt der Boden), Polizei bleibt als Farbakzent
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.location.y < -17:
            o.data.energy *= light_scale
    # Funken an der Torunterkante (kleine emissive Splitter), nur wenn der Wagen unter dem Tor ist
    if car_y < -12:
        spark = K.mat("spark", (1.0, 0.38, 0.06), 0.3, emit=14)
        import random
        rnd = random.Random(4)
        for _ in range(40):
            x = rnd.uniform(-0.9, 0.9)
            y = -16.2 - rnd.uniform(0, 1.2)
            z = 1.3 - rnd.uniform(0, 0.5) * (abs(y + 16.2))
            bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=rnd.uniform(0.05, 0.18), location=(x, y, max(0.05, z)),
                                                rotation=(rnd.uniform(0.6, 1.4), 0, rnd.uniform(-0.6, 0.6)))
            K.assign(bpy.context.object, spark)
        K.point((0, -16.4, 1.25), power=60, color=(1.0, 0.55, 0.2))
    return car


# ---------------------------------------------------------------- Straße
def street(police=0, bridge=False, car_rot=0.0, car_loc=(0, 0, 0), police_y=16.0):
    K.reset()
    K.world_night((0.004, 0.006, 0.02), 1.0)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    g = bpy.context.object
    g.scale = (14 if bridge else 60, 260, 1)
    K.assign(g, K.wet_asphalt_material(wetness=0.95))
    # Mittelstreifen (gestrichelt)
    paint = K.mat("lane", (0.8, 0.8, 0.75), 0.5)
    for y in range(-120, 120, 6):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y, 0.003))
        o = bpy.context.object
        o.scale = (0.12, 3.0, 1)
        K.assign(o, paint)
    if bridge:
        rail = K.mat("rail", (0.25, 0.26, 0.28), 0.35, metal=0.8)
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 6.6, 0, 1.0))
            o = bpy.context.object
            o.scale = (0.08, 260, 0.08)
            K.assign(o, rail)
            for y in range(-120, 120, 2):
                bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 6.6, y, 0.5))
                o = bpy.context.object
                o.scale = (0.05, 0.05, 1.0)
                K.assign(o, rail)
            for y in range(-110, 120, 22):
                K.streetlight(sx * 6.9, y, h=8.0, color=(1.0, 0.78, 0.55), power=1100, side=-sx)
        # Stadt in der Ferne (Fensterlichter)
        import random
        rnd = random.Random(7)
        for k in range(160):
            x = rnd.uniform(-120, 120)
            if abs(x) < 20:
                continue
            y = rnd.uniform(60, 200)
            h = rnd.uniform(6, 40)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h / 2 - 6))
            o = bpy.context.object
            o.scale = (rnd.uniform(4, 10), rnd.uniform(4, 10), h)
            K.assign(o, K.mat("city_dark", (0.02, 0.022, 0.03), 0.8))
            for _ in range(3):
                bpy.ops.mesh.primitive_cube_add(size=1, location=(x + rnd.uniform(-2, 2), y - o.scale.y / 2 - 0.05, rnd.uniform(-4, h - 7)))
                w = bpy.context.object
                w.scale = (0.8, 0.05, 0.5)
                K.assign(w, K.mat("city_win", (1.0, 0.75, 0.45), 0.4, emit=12))
    else:
        bld = K.mat("building", (0.07, 0.072, 0.08), 0.8)
        win_on = K.mat("win_on", (1.0, 0.78, 0.5), 0.4, emit=5)
        win_cool = K.mat("win_cool", (0.6, 0.75, 1.0), 0.4, emit=4)
        import random
        rnd = random.Random(3)
        for sx in (-1, 1):
            y = -120
            while y < 120:
                d = rnd.uniform(8, 16)
                h = rnd.uniform(9, 22)
                bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 13.5, y + d / 2, h / 2))
                o = bpy.context.object
                o.scale = (6, d - 0.6, h)
                K.assign(o, bld)
                for fz in range(1, int(h / 3.2)):
                    for fy in range(int(d / 2.4)):
                        if rnd.random() < 0.22:
                            bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 10.45, y + 1.2 + fy * 2.4, fz * 3.2))
                            w = bpy.context.object
                            w.scale = (0.05, 1.1, 1.3)
                            K.assign(w, win_on if rnd.random() < 0.7 else win_cool)
                y += d
            # Gehweg
            bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 8.5, 0, 0.08))
            o = bpy.context.object
            o.scale = (3.5, 260, 0.16)
            K.assign(o, K.mat("sidewalk", (0.09, 0.09, 0.1), 0.6))
            for y in range(-110, 120, 18):
                K.streetlight(sx * 7.2, y + (9 if sx > 0 else 0), h=7.0, color=(1.0, 0.62, 0.3), power=1300, side=-sx)
    car = K.import_car("onyx", loc=car_loc, rot_z=car_rot, paint=(0.008, 0.009, 0.011), lights_on=True,
                       headlight_power=2200, tail_power=40, head_emit=14.0, tail_emit=6.0)
    if bridge:  # Kantenlicht über dem Wagen, sonst verschwindet der schwarze Lack
        K.area((car_loc[0] - 2.5, car_loc[1] - 1, 4.5), car_loc, power=500, size=3, color=(0.6, 0.72, 1.0))
    if police:
        # Streifenwagen-Silhouetten mit Lichtbalken
        for k, x in enumerate((-1.8, 1.9)):
            yy = police_y + k * 7
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, yy, 0.75))
            o = bpy.context.object
            o.scale = (1.9, 4.6, 1.3)
            bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.25; bv.segments = 4
            K.assign(o, K.mat("pol", (0.12, 0.13, 0.15), 0.3, metal=0.3, coat=0.6))
            blue = K.mat("pol_blue", (0.1, 0.3, 1.0), 0.3, emit=(25 if police > 1 else 3))
            red = K.mat("pol_red", (1.0, 0.08, 0.05), 0.3, emit=(4 if police > 1 else 25))
            for dx, m in ((-0.45, blue), (0.45, red)):
                bpy.ops.mesh.primitive_cube_add(size=1, location=(x + dx, yy, 1.5))
                lb = bpy.context.object
                lb.scale = (0.7, 0.3, 0.14)
                K.assign(lb, m)
            K.point((x, yy, 2.4), power=(40000 if police > 1 else 2500), color=(0.15, 0.3, 1.0))
            K.point((x + 0.5, yy, 2.4), power=(3000 if police > 1 else 15000), color=(1.0, 0.1, 0.06))
            K.point((x, yy - 2.5, 0.7), power=150, color=(1.0, 0.95, 0.85))  # Scheinwerfer
    return car


# ---------------------------------------------------------------- Cockpit
POSE_WHEEL = {"wr_l": (0.19, -0.4, 1.12), "wr_r": (-0.19, -0.4, 1.12), "el_l": (0.27, -0.18, 1.02), "el_r": (-0.27, -0.18, 1.02)}


def cockpit(who, red=False):
    K.reset()
    K.world_night((0.002, 0.003, 0.008), 1.0)
    masks = {"sol": "signal", "kuno": "origami", "mara": "chrome"}
    pose = POSE_WHEEL if who == "sol" else ("ready" if who == "kuno" else "stand")
    K.figure(name=who, loc=(0, 0, 0), rot_z=0.0, pose=pose, mask=masks[who])
    # Armaturenbrett + Lenkrad
    dash = K.mat("dash", (0.015, 0.015, 0.018), 0.5)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.75, 1.0))
    o = bpy.context.object
    o.scale = (1.6, 0.5, 0.18)
    K.assign(o, dash)
    col = (1.0, 0.08, 0.05) if red else (0.2, 0.85, 1.0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.52, 1.1))
    o = bpy.context.object
    o.scale = (1.0, 0.02, 0.04)
    K.assign(o, K.mat("dash_strip_r" if red else "dash_strip", col, 0.3, emit=25))
    if who == "sol":
        bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.022, location=(0, -0.45, 1.15), rotation=(1.2, 0, 0))
        K.assign(bpy.context.object, K.mat("wheel", (0.02, 0.02, 0.022), 0.4))
    # Dachrahmen/A-Säulen als dunkle Silhouette
    pil = K.mat("pillar", (0.01, 0.01, 0.012), 0.6)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 0.78, -0.75, 1.55), rotation=(0.5, 0, 0))
        o = bpy.context.object
        o.scale = (0.08, 0.08, 1.0)
        K.assign(o, pil)
    # Licht: Display von unten-vorn
    K.area((0, -0.6, 1.15), (0, 0, 1.6), power=(1.4 if red else 0.7), size=0.5, color=col)
    # vorbeiziehendes Straßenlicht (warm) von der Seite + kühles Kantenlicht
    K.area((1.4, -0.3, 2.0), (0, 0, 1.6), power=6, size=0.8, color=(1.0, 0.62, 0.3))
    K.area((-1.0, 1.0, 2.0), (0, 0, 1.6), power=3, size=0.6, color=(0.5, 0.65, 1.0))
    # unscharfe Lichter hinter der Heckscheibe (Bokeh)
    import random
    rnd = random.Random({"sol": 1, "kuno": 2, "mara": 3}[who])
    for _ in range(14):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rnd.uniform(0.06, 0.15), location=(rnd.uniform(-4, 4), rnd.uniform(6, 14), rnd.uniform(0.8, 3.5)))
        c = [(1.0, 0.6, 0.3), (0.5, 0.7, 1.0), (1.0, 0.1, 0.08)][rnd.randrange(3)] if red else [(1.0, 0.6, 0.3), (0.5, 0.7, 1.0)][rnd.randrange(2)]
        K.assign(bpy.context.object, K.mat(f"bok_{c}", c, 0.4, emit=30))


def cp(who, red=False, side=0.32):
    return dict(fn=cockpit, args=dict(who=who, red=red), cam=((side, -0.95, 1.62), (0, 0, 1.6), 40), dof=0.95)


PLATES = {
    "gate_charge": dict(fn=gate_scene, args=dict(car_y=-8.5), cam=((-1.3, 0.8, 1.05), (0.0, -16.0, 0.9), 32)),
    "gate_under": dict(fn=gate_scene, args=dict(car_y=-14.4, light_scale=0.05), cam=((1.6, -21.5, 0.3), (0.0, -15.6, 0.75), 32)),
    "street_chase": dict(fn=street, args=dict(), cam=((1.7, -5.4, 0.42), (0.0, -0.6, 0.62), 26)),
    "street_side": dict(fn=street, args=dict(), cam=((6.3, -0.4, 0.8), (0.0, -0.4, 0.62), 24)),
    "street_police": dict(fn=street, args=dict(police=1), cam=((-1.6, -13.5, 1.15), (0.0, 2.0, 0.8), 42)),
    "street_police_on": dict(fn=street, args=dict(police=2), cam=((-1.6, -13.5, 1.15), (0.0, 2.0, 0.8), 42)),
    "bridge_stop": dict(fn=street, args=dict(bridge=True, car_rot=0.18, police=1, police_y=26), cam=((-3.6, -8.6, 2.6), (0.0, 0.8, 0.5), 30)),
    "bridge_stop_on": dict(fn=street, args=dict(bridge=True, car_rot=0.18, police=2, police_y=26), cam=((-3.6, -8.6, 2.6), (0.0, 0.8, 0.5), 30)),
    "cockpit_sol": cp("sol"),
    "cockpit_sol_red": cp("sol", True),
    "cockpit_kuno": cp("kuno", side=-0.32),
    "cockpit_kuno_red": dict(cp("kuno", True, side=-0.32)),
    "cockpit_mara": cp("mara"),
    "cockpit_mara_red": cp("mara", True),
}


# ---------------------------------------------------------------- Fahrten (echte Bewegung)
# Wagen fährt Richtung -Y (Front zeigt nach -Y). Kamera fährt mit (Tracking) oder steht (Launch).
# Räder drehen passend zur Geschwindigkeit, Motion Blur zieht Asphalt, Mittelstreifen und Lichter.
WHEEL_R = 0.38


def _drive_profile(kind, t, dur):
    """Weg s(t) in m (positiv = vorwärts) und Geschwindigkeit v(t) in m/s."""
    if kind == "cruise":           # konstante Hatz
        v = 24.0
        return v * t, v
    if kind == "brake":            # 24 m/s -> 4 m/s, Gewicht nach vorn
        v0, v1 = 24.0, 4.0
        a = (v0 - v1) / dur
        return v0 * t - 0.5 * a * t * t, v0 - a * t
    if kind == "launch":           # steht 2,4 s (Gasstöße), dann voller Start
        t0 = 2.4
        if t < t0:
            return 0.0, 0.0
        a = 3.4   # Wagen erreicht das Tor (y=-16) gegen Ende von s03
        return 0.5 * a * (t - t0) ** 2, a * (t - t0)
    if kind == "burst":            # schießt mit 15 m/s unter dem Tor durch
        return 15.0 * t, 15.0
    raise ValueError(kind)


DRIVES = {
    # name: Szene, Kamera relativ zum Wagen (track) oder fest, Fahrprofil, Dauer
    "drive_chase": dict(fn=street, args=dict(), cam=((1.7, -5.4, 0.42), (0.0, -0.6, 0.62), 26), track=True, kind="cruise", dur=7.0),
    "drive_side": dict(fn=street, args=dict(), cam=((6.3, -0.4, 0.8), (0.0, -0.4, 0.62), 24), track=True, kind="cruise", dur=2.4),
    "drive_brake": dict(fn=street, args=dict(), cam=((6.3, -0.4, 0.8), (0.0, -0.4, 0.62), 24), track=True, kind="brake", dur=2.8),
    "drive_police": dict(fn=street, args=dict(police=2), cam=((-1.6, -13.5, 1.15), (0.0, 2.0, 0.8), 42), track=True, kind="cruise", dur=3.8, police=True),
    "drive_gate": dict(fn=gate_scene, args=dict(car_y=-8.5), cam=((-1.3, 0.8, 1.05), (0.0, -16.0, 0.9), 32), track=False, kind="launch", dur=6.0),
}


def render_drive(name, profile="anim", fps=30):
    spec = DRIVES[name]
    outdir = OUT / name
    outdir.mkdir(parents=True, exist_ok=True)
    frames = int(round(spec["dur"] * fps))
    todo = [f for f in range(frames) if not (outdir / f"f_{f + 1:04d}.png").exists() or os.environ.get("CVD_FORCE")]
    if not todo:
        print("skip", name)
        return
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    car = spec["fn"](**spec["args"])
    loc, tgt, lens = spec["cam"]
    cam = K.camera(loc, tgt, lens=lens)
    car0, cam0 = car.location.copy(), cam.location.copy()
    wheels = K.car_wheels(car)
    sc = bpy.context.scene
    K.setup_render(profile, overscan=1.0)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    sc.render.fps = fps
    import random
    rnd = random.Random(11)
    # Polizei-Blitzer: Lichter/Emitter einsammeln
    own = set(car.children_recursive)
    lights = [o for o in bpy.data.objects if o.type == "LIGHT" and o not in own]
    blues = [o for o in lights if o.data.color[2] > 0.9 and o.data.color[0] < 0.3]
    reds = [o for o in lights if o.data.color[0] > 0.9 and o.data.color[1] < 0.2]
    mb, mr = bpy.data.materials.get("pol_blue"), bpy.data.materials.get("pol_red")
    # Keyframes für alle Frames (+1 Puffer für den Shutter)
    ang = 0.0
    for f in range(frames + 1):
        t = f / fps
        sdist, v = _drive_profile(spec["kind"], t, spec["dur"])
        # Federung: leichtes Wippen + Nicken beim Bremsen/Anfahren
        bob = 0.006 * math.sin(t * 13.0) + 0.004 * math.sin(t * 29.0 + 1.3) if v > 1 else 0.003 * math.sin(t * 40.0)
        pitch = {"brake": -0.012, "launch": 0.01 if v > 0 else 0.0}.get(spec["kind"], 0.0)
        car.location = (car0.x, car0.y - sdist, car0.z + bob)
        car.rotation_euler.x = pitch
        car.keyframe_insert("location", frame=f + 1)
        car.keyframe_insert("rotation_euler", frame=f + 1)
        if spec["track"]:
            sh = 0.012 * (math.sin(t * 17.0) + 0.6 * math.sin(t * 31.0 + 0.7))  # Kamerawagen-Vibration
            cam.location = (cam0.x + sh * 0.5, cam0.y - sdist, cam0.z + sh)
        else:
            cam.location = cam0
        cam.keyframe_insert("location", frame=f + 1)
        if f > 0:
            ang += v / fps / WHEEL_R
        K.spin_wheels(wheels, ang, f + 1, car)
    K.linear_keys([car, cam] + [o for g, _ in wheels for o in g])
    for f in todo:
        t = f / fps
        sc.frame_set(f + 1)
        if spec.get("police"):
            ph = int(t * 6) % 2  # 3 Hz Wechselblitz
            for L in blues:
                L.data.energy = 40000 if ph == 0 else 1500
            for L in reds:
                L.data.energy = 30000 if ph == 1 else 1500
            if mb and mr:
                mb.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 25 if ph == 0 else 2
                mr.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 25 if ph == 1 else 2
        K.render_still(outdir / f"f_{f + 1:04d}.png", depth=False)


def render(name, profile):
    out = OUT / f"{name}.png"
    if out.exists() and not os.environ.get("CVD_FORCE"):
        print("skip", name)
        return
    spec = PLATES[name]
    spec["fn"](**spec["args"])
    loc, tgt, lens = spec["cam"]
    K.camera(loc, tgt, lens=lens, dof_dist=spec.get("dof"))
    K.setup_render(profile, overscan=OVERSCAN)
    K.render_still(out)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    which = argv[0] if argv else "all"
    prof = argv[1] if len(argv) > 1 else "still"
    names = list(PLATES) if which == "all" else which.split(",")
    for n in names:
        if n in DRIVES:
            render_drive(n, prof if len(argv) > 1 else "anim")
        else:
            render(n, prof)
