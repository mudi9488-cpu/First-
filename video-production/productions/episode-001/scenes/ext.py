"""VANTEK-Werk außen (Nacht, Regen) – Plates + animierter Crew-Walk.

Usage: python3 ext.py <plate|all> [profile]
Animierte Plates (crew_walk) werden als Bildfolge <name>/f_0001.png ... gerendert.
"""
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/First-/.claude/skills/cinematic-video-director/scripts")
import blender_kit as K  # noqa: E402
import bpy  # noqa: E402

OUT = Path(os.environ.get("CVD_OUT", Path(__file__).resolve().parent / "plates"))
BANNER = Path(__file__).resolve().parent / "textures/banner.png"
FONT_LOGO = "/home/user/First-/video-production/assets/fonts/Rajdhani-Bold.ttf"
OVERSCAN = 1.2


def image_material(name, path, emit=2.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path))
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = 0.4
    return m


def fence(x0, x1, y, h=2.6):
    post = K.mat("fencepost", (0.08, 0.085, 0.09), 0.4, metal=0.7)
    mesh = K.mat("fencemesh", (0.12, 0.13, 0.14), 0.5, metal=0.6)
    x = x0
    while x <= x1:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=h, location=(x, y, h / 2))
        K.assign(bpy.context.object, post)
        x += 3.0
    # Maschendraht als Gitter aus dünnen Stäben (nur waagerecht + senkrecht, grob)
    for z in [0.3 * k for k in range(1, int(h / 0.3))]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=x1 - x0, location=((x0 + x1) / 2, y, z), rotation=(0, math.pi / 2, 0))
        K.assign(bpy.context.object, mesh)
    xx = x0
    while xx <= x1:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=h, location=(xx, y, h / 2))
        K.assign(bpy.context.object, mesh)
        xx += 0.3


def build(crew=None, wet=True, key=None):
    K.reset()
    K.world_night((0.004, 0.007, 0.024), 1.0)
    # Boden: nasser Asphalt
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 10, 0))
    g = bpy.context.object
    g.scale = (80, 90, 1)
    K.assign(g, K.wet_asphalt_material(wetness=0.9 if wet else 0.5))
    # Werkhalle (lang, flach, Fensterband) – Fassade bei y=24, Front zeigt -Y
    fac = K.mat("hall_facade", (0.16, 0.165, 0.18), 0.7)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 32, 6))
    o = bpy.context.object
    o.scale = (60, 16, 12)
    K.assign(o, fac)
    band_lit = K.mat("band_lit", (0.85, 0.9, 1.0), 0.3, emit=3.0)
    band_dark = K.mat("band_dark", (0.02, 0.025, 0.035), 0.1)
    for k in range(-14, 15):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(k * 2.0, 23.95, 9.2))
        o = bpy.context.object
        o.scale = (1.6, 0.1, 1.4)
        K.assign(o, band_lit if (k * 7) % 5 in (0, 3) else band_dark)
    # Hallentor 4 (geschlossen) + Nummer
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 23.9, 3.2))
    o = bpy.context.object
    o.scale = (7, 0.2, 6.4)
    K.assign(o, K.mat("gate", (0.12, 0.125, 0.13), 0.45, metal=0.6))
    bpy.ops.object.text_add(location=(-6.2, 23.8, 5.2), rotation=(math.pi / 2, 0, 0))
    t = bpy.context.object
    t.data.body = "4"
    t.data.size = 3.2
    t.data.font = bpy.data.fonts.load("/home/user/First-/video-production/assets/fonts/BarlowCondensed-SemiBold.ttf")
    K.assign(t, K.mat("wallpaint", (0.78, 0.78, 0.75), 0.8))
    # Logo-Leuchtschrift auf dem Dach
    bpy.ops.object.text_add(location=(8.0, 23.8, 12.6), rotation=(math.pi / 2, 0, 0))
    t = bpy.context.object
    t.data.body = "VANTEK"
    t.data.size = 2.0
    t.data.align_x = "CENTER"
    t.data.font = bpy.data.fonts.load(FONT_LOGO)
    K.assign(t, K.mat("logo", (0.95, 0.12, 0.1), 0.4, emit=8))
    # Banner "Weltpremiere morgen"
    if BANNER.exists():
        bpy.ops.mesh.primitive_plane_add(size=1, location=(10.5, 23.8, 4.8), rotation=(math.pi / 2, 0, 0))
        o = bpy.context.object
        o.scale = (8.0, 3.0, 1)
        K.assign(o, image_material("banner", BANNER, 1.6))
    # Zaun mit Tor-Lücke vorne (y=6)
    fence(-30, -3.5, 6.0)
    fence(3.5, 30, 6.0)
    # Pförtnerhäuschen
    bpy.ops.mesh.primitive_cube_add(size=1, location=(6.5, 4.0, 1.4))
    o = bpy.context.object
    o.scale = (3, 2.4, 2.8)
    K.assign(o, K.mat("booth", (0.22, 0.22, 0.24), 0.6))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(5.0, 4.0, 1.6))
    o = bpy.context.object
    o.scale = (0.05, 1.8, 0.9)
    K.assign(o, K.mat("booth_win", (0.9, 0.95, 1.0), 0.2, emit=4.0))
    # Natriumdampf-Laternen + kühles Flutlicht an der Halle
    for x in (-14, -4, 9, 19):
        K.streetlight(x, 7.0, h=7.5, color=(1.0, 0.62, 0.3), power=1400, side=1)
    for x in (-18, -6, 6, 18):
        K.area((x, 22.5, 11), (x, 18, 0), power=700, size=1.2, color=(0.7, 0.8, 1.0))
    # Straße vor dem Zaun: Bordstein
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 5.0, 0.07))
    o = bpy.context.object
    o.scale = (80, 0.3, 0.14)
    K.assign(o, K.mat("curb", (0.1, 0.1, 0.11), 0.5))
    # parkender Lieferwagen links (Silhouette)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-9, 2.0, 1.25))
    o = bpy.context.object
    o.scale = (2.0, 5.2, 2.2)
    bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.15; bv.segments = 4
    K.assign(o, K.mat("van", (0.2, 0.21, 0.23), 0.3, metal=0.4, coat=0.5))
    for c in (crew or []):
        K.figure(**c)
    if key:  # Close-up: weiches Führungslicht (Laterne von vorn-seitlich) + kühles Kantenlicht
        (fx, fy), side = key
        K.area((fx + side * 1.1, fy - 1.6, 2.3), (fx, fy, 1.6), power=26, size=1.0, color=(1.0, 0.8, 0.62))
        K.area((fx - side * 0.9, fy + 1.2, 2.2), (fx, fy, 1.6), power=30, size=0.6, color=(0.55, 0.7, 1.0))


CREW_GATE = [dict(name="kuno", loc=(-0.9, 3.0, 0), rot_z=0.15, pose="stand", mask="origami"),
             dict(name="sol", loc=(0.4, 2.4, 0), rot_z=-0.1, pose="ready", mask="signal"),
             dict(name="mara", loc=(1.5, 3.3, 0), rot_z=-0.25, pose="bag", mask="chrome", bag=True)]

PLATES = {
    "ext_factory": dict(build=dict(), cam=((-3.5, -9.0, 1.5), (2.0, 18, 4.6), 30)),
    "cu_kuno_ext": dict(build=dict(crew=CREW_GATE, key=((-0.9, 3.0), 1)), cam=((-0.55, 1.45, 1.68), (-0.9, 3.0, 1.62), 55)),
    "cu_sol_ext": dict(build=dict(crew=CREW_GATE, key=((0.4, 2.4), -1)), cam=((0.55, 0.95, 1.62), (0.4, 2.4, 1.62), 55)),
    "cu_mara_ext": dict(build=dict(crew=CREW_GATE, key=((1.5, 3.3), -1)), cam=((1.15, 1.8, 1.6), (1.5, 3.3, 1.62), 55)),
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


def render_walk(profile, frames=96, fps=30):
    """Animierter Shot: Crew läuft aus der Tiefe auf die Kamera zu (echte 3D-Bewegung)."""
    outdir = OUT / "crew_walk"
    outdir.mkdir(parents=True, exist_ok=True)
    build(crew=[])
    start = [9.0, 8.2, 9.6]
    crew = [K.figure("kuno", loc=(-1.0, start[0], 0), mask="origami"),
            K.figure("sol", loc=(0.3, start[1], 0), mask="signal", pose="ready"),
            K.figure("mara", loc=(1.5, start[2], 0), mask="chrome", bag=True, pose="bag")]
    cam = K.camera((0.6, -2.5, 1.2), (0.2, 12, 1.3), lens=45)
    K.setup_render(profile, overscan=1.0)
    speed = 1.45  # m/s
    for f in range(frames):
        t = f / fps
        out = outdir / f"f_{f + 1:04d}.png"
        if out.exists() and not os.environ.get("CVD_FORCE"):
            continue
        for k, root in enumerate(crew):
            body = bpy.data.objects[root["body"]]
            phase = (t * 1.0 + k * 0.33) % 1.0
            K.set_pose(body, K.walk_pose(phase))
            root.location.y = start[k] - speed * t
        # Kamera fährt langsam zurück (Dolly-Out) – Crew wächst trotzdem im Bild
        cam.location.y = -2.5 - 0.35 * t
        bpy.context.view_layer.update()
        K.render_still(out, depth=(f == 0))


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    prof = sys.argv[2] if len(sys.argv) > 2 else "still"
    if which in ("crew_walk",):
        render_walk(prof)
    else:
        names = list(PLATES) if which == "all" else which.split(",")
        for n in names:
            render(n, prof)
