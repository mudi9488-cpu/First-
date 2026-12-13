"""Testhalle 4 (VANTEK-Werk) – alle Innen-Plates für Episode 1.

Usage: python3 hall.py <plate|all> [profile]   (profile: draft|still|hero, Default still)
Plates landen in ../scenes/plates/<name>.png (+ _depth.npy). Bereits vorhandene werden übersprungen,
außer CVD_FORCE=1 ist gesetzt.
"""
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/First-/.claude/skills/cinematic-video-director/scripts")
import blender_kit as K  # noqa: E402
import bpy  # noqa: E402

OUT = Path(os.environ.get("CVD_OUT", Path(__file__).resolve().parent / "plates"))
FONT_STENCIL = "/home/user/First-/video-production/assets/fonts/BarlowCondensed-SemiBold.ttf"
FONT_LOGO = "/home/user/First-/video-production/assets/fonts/Rajdhani-Bold.ttf"
OVERSCAN = 1.2


def text_obj(txt, loc, rot, size, font, material, extrude=0.0):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.object
    t.data.body = txt
    t.data.font = bpy.data.fonts.load(font)
    t.data.size = size
    t.data.align_x = "CENTER"
    t.data.extrude = extrude
    K.assign(t, material)
    return t


def floor_material():
    m = bpy.data.materials.new("concrete_polished")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.2
    n.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.035, 0.036, 0.04, 1)
    ramp.color_ramp.elements[1].color = (0.075, 0.075, 0.08, 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["To Min"].default_value = 0.12
    r.inputs["To Max"].default_value = 0.32
    nt.links.new(n.outputs["Fac"], r.inputs["Value"])
    nt.links.new(r.outputs["Result"], b.inputs["Roughness"])
    return m


def build(covered=False, head_on=False, police=False, gate_h=6.0, crew=None, mara_at=None, laser=False):
    K.reset()
    K.world_night((0.002, 0.003, 0.008), 1.0)
    # Boden
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -2, 0))
    fl = bpy.context.object
    fl.scale = (26, 40, 1)
    K.assign(fl, floor_material())
    # gelbe Sicherheitslinien um die Präsentationsfläche
    ym = K.mat("safety", (0.75, 0.55, 0.05), 0.5)
    for (x, y, sx, sy) in [(0, -3.6, 4.6, 0.08), (0, 3.2, 4.6, 0.08), (-2.3, -0.2, 0.08, 6.8), (2.3, -0.2, 0.08, 6.8)]:
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, 0.002))
        o = bpy.context.object
        o.scale = (sx, sy, 1)
        K.assign(o, ym)
    # Wände: dunkle Lamellen
    wall = K.mat("wall", (0.045, 0.047, 0.055), 0.7)
    slat = K.mat("slat", (0.07, 0.072, 0.08), 0.45, metal=0.3)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 12, -2, 5))
        o = bpy.context.object
        o.scale = (0.3, 40, 10)
        K.assign(o, wall)
        for k in range(-20, 18):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 11.8, k * 1.0, 4))
            o = bpy.context.object
            o.scale = (0.12, 0.18, 8)
            K.assign(o, slat)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 14, 5))
    o = bpy.context.object
    o.scale = (24, 0.3, 10)
    K.assign(o, wall)
    # Decke
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -2, 9), rotation=(math.pi, 0, 0))
    o = bpy.context.object
    o.scale = (26, 40, 1)
    K.assign(o, K.mat("ceiling", (0.02, 0.02, 0.025), 0.9))
    # Riesige "4" + Logo an der Rückwand
    paint = K.mat("wallpaint", (0.75, 0.75, 0.72), 0.8)
    text_obj("4", (5.5, 13.8, 0.3), (math.pi / 2, 0, 0), 7.0, FONT_STENCIL, paint)
    text_obj("VANTEK", (-4.0, 13.8, 5.2), (math.pi / 2, 0, 0), 1.1, FONT_LOGO,
             K.mat("logo", (0.9, 0.12, 0.1), 0.4, emit=3.5))
    # Lichtband an der Decke über dem Auto (Präsentations-Licht)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 8.9), rotation=(math.pi, 0, 0))
    o = bpy.context.object
    o.scale = (3.2, 6.5, 1)
    K.assign(o, K.mat("softbox", (0.9, 0.93, 1.0), 0.5, emit=2.2))
    K.area((0, 0, 8.7), (0, 0, 0), power=1600, size=5, color=(0.85, 0.9, 1.0))
    # seitliche Streiflichter (kühl) für Lackkanten
    K.area((-7, -3, 3.5), (0, 0, 0.6), power=350, size=6, color=(0.5, 0.62, 1.0))
    K.area((7, 2, 3.0), (0, 0, 0.6), power=220, size=6, color=(0.75, 0.8, 1.0))
    # Notausgang-Schild (grün) – kleiner Farbakzent
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-11.7, -10, 3.2))
    o = bpy.context.object
    o.scale = (0.05, 0.9, 0.35)
    K.assign(o, K.mat("exit", (0.1, 1.0, 0.35), 0.4, emit=6))
    # Rolltor (vorne, y=-16)
    gate_wall(police, gate_h)
    # Auto
    car = K.import_car("onyx", loc=(0, 0, 0), rot_z=0.0, paint=(0.008, 0.009, 0.011),
                       lights_on=head_on, headlight_power=1800, tail_power=25,
                       head_emit=(14.0 if head_on else 0.4), tail_emit=(6.0 if head_on else 0.0))
    if covered:
        cover(car)
    if laser:  # Laser nur in den Einbruchs-Shots (vor dem Abschalten)
        lasers()
    for c in (crew or []):
        K.figure(**c)
    return car


def gate_wall(police, gate_h):
    wall = K.mat("wall", (0.045, 0.047, 0.055), 0.7)
    for x, w in ((-8.5, 7), (8.5, 7)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -16, 5))
        o = bpy.context.object
        o.scale = (w, 0.3, 10)
        K.assign(o, wall)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -16, 8.0))
    o = bpy.context.object
    o.scale = (10, 0.3, 4)
    K.assign(o, wall)
    # Fensterband über dem Tor
    glass = K.mat("gate_glass_blue" if police else "gate_glass",
                  (0.25, 0.45, 1.0) if police else (0.05, 0.06, 0.09), 0.2, emit=(18 if police else 0.3))
    for k in range(5):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-3.2 + k * 1.6, -15.84, 6.6))
        o = bpy.context.object
        o.scale = (1.3, 0.05, 0.6)
        K.assign(o, glass)
    # Torlamellen (geschlossen bis gate_h von oben gesehen)
    slat = K.mat("gate", (0.12, 0.125, 0.13), 0.45, metal=0.6)
    n = int(gate_h / 0.3)
    for k in range(n):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -16, 6.0 - 0.15 - k * 0.3))
        o = bpy.context.object
        o.scale = (6.2, 0.18, 0.27)
        K.assign(o, slat)
    if police:
        # Blaulicht draußen: durch Fenster + Spalt unter dem Tor
        for x in (-2.5, 2.5):
            K.area((x, -19, 4), (0, -10, 1), power=9000, size=2, color=(0.1, 0.25, 1.0))
        K.area((0, -18, 0.6), (0, -8, 0), power=4000, size=5, color=(0.15, 0.3, 1.0))
        K.point((-4, -18, 1.5), power=3000, color=(1.0, 0.1, 0.1))


def cover(car):
    """Abdeckplane: Quader auf Autoform geschrumpft + Falten."""
    mn, mx = K.bbox(car)
    tgt_parts = [o for o in car.children_recursive if o.type == "MESH" and "Wheel" not in o.name]
    bpy.ops.object.select_all(action="DESELECT")
    dup = []
    for o in tgt_parts:
        c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); dup.append(c)
    for c in dup:
        c.select_set(True)
    bpy.context.view_layer.objects.active = dup[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.join()
    target = bpy.context.object
    target.hide_render = True
    ctr = (mn + mx) / 2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(ctr.x, ctr.y, (mn.z + mx.z) / 2 + 0.1))
    cv = bpy.context.object
    cv.scale = ((mx.x - mn.x) * 0.92, (mx.y - mn.y) * 1.06, (mx.z - mn.z) * 1.1)
    bpy.ops.object.transform_apply(scale=True)
    sub = cv.modifiers.new("sub", "SUBSURF"); sub.levels = 5; sub.render_levels = 5; sub.subdivision_type = "SIMPLE"
    sw = cv.modifiers.new("wrap", "SHRINKWRAP"); sw.target = target; sw.wrap_method = "NEAREST_SURFACEPOINT"; sw.offset = 0.05
    tex = bpy.data.textures.new("folds", "CLOUDS"); tex.noise_scale = 0.35
    d = cv.modifiers.new("folds", "DISPLACE"); d.texture = tex; d.strength = 0.06
    sm = cv.modifiers.new("smooth", "CORRECTIVE_SMOOTH"); sm.iterations = 6
    bpy.ops.object.shade_smooth()
    K.assign(cv, K.mat("cover", (0.13, 0.13, 0.14), 0.75, sheen=0.8))
    # Auto-Lichter bleiben unter der Plane unsichtbar
    for o in car.children_recursive:
        if o.type == "MESH":
            o.hide_render = True


def lasers():
    red = K.mat("laser", (1.0, 0.05, 0.03), 0.3, emit=40)
    for (x0, y0, x1, y1, z) in [(-6, -5.5, 6, -4.3, 0.35), (-6, -4.0, 6, -6.0, 0.55), (-6, -7.0, 6, -6.2, 0.25)]:
        L = math.hypot(x1 - x0, y1 - y0)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=L, location=((x0 + x1) / 2, (y0 + y1) / 2, z),
                                            rotation=(0, math.pi / 2, math.atan2(y1 - y0, x1 - x0)))
        K.assign(bpy.context.object, red)
        for (x, y) in ((x0, y0), (x1, y1)):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0.4))
            o = bpy.context.object
            o.scale = (0.12, 0.12, 0.8)
            K.assign(o, K.mat("post", (0.03, 0.03, 0.035), 0.4, metal=0.5))


# ---------------------------------------------------------------- Figuren-Aufstellungen
def crew_entry():
    return [dict(name="kuno", loc=(-2.0, -14.6, 0), rot_z=math.pi, pose="stand", mask="origami"),
            dict(name="sol", loc=(-1.1, -14.1, 0), rot_z=math.pi + 0.2, pose="ready", mask="signal"),
            dict(name="mara", loc=(-2.9, -13.9, 0), rot_z=math.pi - 0.2, pose="bag", mask="chrome", bag=True)]


PLATES = {
    "hall_cover_wide": dict(build=dict(covered=True, laser=True), cam=((3.6, -10.5, 1.5), (0, 0, 0.9), 28)),
    "hall_cover_close": dict(build=dict(covered=True, laser=True), cam=((1.4, -5.6, 0.85), (0, -1.0, 0.75), 38)),
    "car_reveal": dict(build=dict(), cam=((2.3, -5.6, 0.5), (0.1, -0.6, 0.65), 30)),
    "car_wheel": dict(build=dict(), cam=((3.3, -3.2, 0.45), (1.1, -1.5, 0.42), 45)),
    "car_side": dict(build=dict(), cam=((7.2, -0.2, 0.85), (0, -0.2, 0.62), 40)),
    "car_side_lit": dict(build=dict(head_on=True), cam=((7.2, -0.2, 0.85), (0, -0.2, 0.62), 40)),
    "car_eye": dict(build=dict(), cam=((1.7, -3.9, 0.78), (0.72, -2.3, 0.66), 70)),
    "car_wake": dict(build=dict(crew=[dict(name="mara", loc=(0.15, -3.4, 0), rot_z=math.pi, pose="stand", mask="chrome")]),
                     cam=((0.9, -8.2, 1.25), (0, -1.5, 0.9), 36)),
    "car_wake_on": dict(build=dict(head_on=True, crew=[dict(name="mara", loc=(0.15, -3.4, 0), rot_z=math.pi, pose="stand", mask="chrome")]),
                        cam=((0.9, -8.2, 1.25), (0, -1.5, 0.9), 36)),
    "mara_approach": dict(build=dict(crew=[dict(name="mara", loc=(-0.3, -4.6, 0), rot_z=math.pi - 0.15, pose="stand", mask="chrome"),
                                           dict(name="kuno", loc=(-2.8, -1.2, 0), rot_z=-0.9, pose="stand", mask="origami"),
                                           dict(name="sol", loc=(-3.4, -2.4, 0), rot_z=-1.1, pose="ready", mask="signal")]),
                          cam=((-1.6, -8.6, 1.35), (-0.4, -2.8, 1.0), 34)),
    "crew_by_car": dict(build=dict(crew=[dict(name="sol", loc=(-1.9, -3.0, 0), rot_z=-0.6, pose="ready", mask="signal"),
                                         dict(name="kuno", loc=(-1.0, -3.7, 0), rot_z=-1.9, pose="stand", mask="origami"),
                                         dict(name="mara", loc=(-3.4, -4.6, 0), rot_z=-0.3, pose="bag", mask="chrome", bag=True)]),
                        cam=((-4.0, -7.4, 1.6), (-1.4, -2.8, 1.25), 36)),
    "cu_sol_hall": dict(build=dict(crew=[dict(name="sol", loc=(-1.4, -3.4, 0), rot_z=-0.25, pose="ready", mask="signal")]),
                        cam=((-1.05, -4.85, 1.66), (-1.4, -3.4, 1.62), 52)),
    "cu_mara_hall": dict(build=dict(head_on=True, crew=[dict(name="mara", loc=(0.15, -3.4, 0), rot_z=math.pi, pose="stand", mask="chrome")]),
                         cam=((0.45, -1.9, 1.55), (0.15, -3.4, 1.62), 55)),
    "laser_floor": dict(build=dict(covered=True, laser=True, crew=[dict(name="sol", loc=(-0.3, -5.6, 0), rot_z=math.pi + 0.1, pose="ready", mask="signal")]),
                        cam=((0.9, -8.8, 0.22), (-0.2, -4.8, 0.32), 30)),
    "hall_door": dict(build=dict(covered=True, laser=True, police=False, crew=crew_entry()), cam=((1.8, -3.5, 1.4), (-2.0, -15.0, 1.5), 30)),
    "hall_police": dict(build=dict(gate_h=3.2, crew=[dict(name="mara", loc=(1.6, -3.0, 0), rot_z=0.0, pose="stand", mask="chrome"),
                                                     dict(name="sol", loc=(-1.8, -2.6, 0), rot_z=0.2, pose="ready", mask="signal"),
                                                     dict(name="kuno", loc=(-2.6, -0.8, 0), rot_z=0.4, pose="stand", mask="origami")]),
                        cam=((-4.2, 7.2, 3.0), (0, -14.0, 1.6), 26)),
    "hall_police_on": dict(build=dict(gate_h=3.2, police=True, crew=[dict(name="mara", loc=(1.6, -3.0, 0), rot_z=0.0, pose="stand", mask="chrome"),
                                                                    dict(name="sol", loc=(-1.8, -2.6, 0), rot_z=0.2, pose="ready", mask="signal"),
                                                                    dict(name="kuno", loc=(-2.6, -0.8, 0), rot_z=0.4, pose="stand", mask="origami")]),
                           cam=((-4.2, 7.2, 3.0), (0, -14.0, 1.6), 26)),
    "final_ab": dict(build=dict(head_on=True, gate_h=2.6, crew=[dict(name="kuno", loc=(-2.0, -1.5, 0), rot_z=0.0, pose="stand", mask="origami"),
                                                               dict(name="sol", loc=(2.0, -1.2, 0), rot_z=0.0, pose="ready", mask="signal"),
                                                               dict(name="mara", loc=(-0.2, -3.3, 0), rot_z=0.0, pose="stand", mask="chrome")]),
                     cam=((0.0, 8.5, 1.45), (0, -14.0, 1.6), 30)),
    "final_ab_on": dict(build=dict(head_on=True, gate_h=2.6, police=True, crew=[dict(name="kuno", loc=(-2.0, -1.5, 0), rot_z=0.0, pose="stand", mask="origami"),
                                                                             dict(name="sol", loc=(2.0, -1.2, 0), rot_z=0.0, pose="ready", mask="signal"),
                                                                             dict(name="mara", loc=(-0.2, -3.3, 0), rot_z=0.0, pose="stand", mask="chrome")]),
                        cam=((0.0, 8.5, 1.45), (0, -14.0, 1.6), 30)),
}


def render(name, profile):
    out = OUT / f"{name}.png"
    if out.exists() and not os.environ.get("CVD_FORCE"):
        print("skip", name)
        return
    spec = PLATES[name]
    build(**spec["build"])
    loc, tgt, lens = spec["cam"]
    K.camera(loc, tgt, lens=lens)
    K.setup_render(profile, overscan=OVERSCAN)
    K.render_still(out)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    prof = sys.argv[2] if len(sys.argv) > 2 else "still"
    names = list(PLATES) if which == "all" else which.split(",")
    for n in names:
        render(n, prof)
