"""DAS COLLIER – Teil 1: angekündigter Diebstahl (Gentleman-Dieb-Motiv nach den gemeinfreien Leblanc-Romanen,
eigene Geschichte). Schauplätze: Visitenkarte, Vitrine mit dem „Nachtauge“, Auktionshaus außen/innen,
Versteck mit Bauplan-Tisch, Panzerwagen am Lieferhof.

Usage: python3 ep3.py <plate|all> [profile]
"""
import math
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/First-/.claude/skills/cinematic-video-director/scripts")
import blender_kit as K  # noqa: E402
import bpy  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("CVD_OUT", HERE / "plates"))
OVERSCAN = 1.2
FONTS = Path("/home/user/First-/video-production/assets/fonts")


# ---------------------------------------------------------------- Helfer
def cube(loc, scale, m, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = scale
    if bevel:
        bv = o.modifiers.new("b", "BEVEL")
        bv.width = bevel
        bv.segments = 3
    K.assign(o, m)
    return o


def cyl(loc, r, h, m, rot=(0, 0, 0), verts=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    K.assign(o, m)
    return o


def text(body, loc, size, m, font="Cinzel.ttf", rot=(0, 0, 0), align="CENTER", extrude=0.0):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.data.body = body
    o.data.font = bpy.data.fonts.load(str(FONTS / font), check_existing=True)
    o.data.size = size
    o.data.align_x = align
    o.data.align_y = "CENTER"
    o.data.extrude = extrude
    K.assign(o, m)
    return o


def spot(loc, target, power, size_deg=30, blend=0.4, color=(1, 1, 1), soft=0.05):
    bpy.ops.object.light_add(type="SPOT", location=loc)
    L = bpy.context.object
    L.data.energy = power
    L.data.spot_size = math.radians(size_deg)
    L.data.spot_blend = blend
    L.data.color = color
    L.data.shadow_soft_size = soft
    K.look_at(L, target)
    return L


def glass(name="glass", color=(1, 1, 1), ior=1.5, rough=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = K.mat(name, color, rough)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = ior
    return m


GOLD = None


def gold():
    return K.mat("gold", (1.0, 0.72, 0.32), 0.28, metal=1.0)


# ---------------------------------------------------------------- 1) Visitenkarte
def card_table():
    K.reset()
    K.world_night((0.002, 0.002, 0.003), 1.0)
    wood = K.mat("wood_dark", (0.045, 0.022, 0.012), 0.32, coat=0.6)
    cube((0, 0, -0.02), (2.0, 2.0, 0.04), wood)
    card = K.mat("card_ivory", (0.80, 0.76, 0.66), 0.55)
    c = cube((0, 0, 0.0004), (0.128, 0.082, 0.0008), card, rot=(0, 0, math.radians(-7)))
    g = gold()
    rz = math.radians(-7)
    text("FREITAG  ·  23 UHR", (0.0, 0.016, 0.0009), 0.0085, g, rot=(0, 0, rz), extrude=0.00008)
    text("Ich hole das Nachtauge.", (0.0, -0.006, 0.0009), 0.0098, g, font="CormorantSC-SemiBold.ttf", rot=(0, 0, rz),
         extrude=0.00008)
    # Zeichen der Crew: drei Dreiecke (Origami-Motiv) als Signatur
    for k, dx in enumerate((-0.01, 0.0, 0.01)):
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.0045, depth=0.0002,
                                        location=(dx * math.cos(rz) + 0.03 * math.sin(rz), -0.027 + dx * math.sin(rz), 0.0009),
                                        rotation=(0, 0, rz + math.pi / 2))
        K.assign(bpy.context.object, g)
    # Wachssiegel über der Kartenkante
    wax = K.mat("wax_red", (0.32, 0.015, 0.012), 0.35, coat=0.4)
    s = cyl((0.058, -0.03, 0.002), 0.0115, 0.004, wax, verts=48)
    bv = s.modifiers.new("b", "BEVEL"); bv.width = 0.0012; bv.segments = 3
    for k in range(9):  # ausgelaufene Ränder
        a = k / 9 * 2 * math.pi
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0035, location=(0.058 + math.cos(a) * 0.012, -0.03 + math.sin(a) * 0.012, 0.0012))
        o = bpy.context.object
        o.scale = (1.0, 1.0, 0.35)
        K.assign(o, wax)
    # Füller
    ink = K.mat("pen_black", (0.008, 0.008, 0.01), 0.15, coat=1.0)
    pen = cyl((-0.06, -0.075, 0.0065), 0.0065, 0.14, ink, rot=(0, math.radians(90), math.radians(24)))
    cyl((-0.06 + 0.045 * math.cos(math.radians(24)), -0.075 + 0.045 * math.sin(math.radians(24)), 0.0068), 0.0068, 0.02, g,
        rot=(0, math.radians(90), math.radians(24)))
    # Licht: warme Schreibtischlampe von links oben, kühles Kantenlicht von hinten
    spot((-0.35, 0.18, 0.55), (0, 0, 0), 55, size_deg=48, blend=0.7, color=(1.0, 0.78, 0.52), soft=0.08)
    K.area((0.25, 0.5, 0.35), (0, 0, 0), power=4, size=0.4, color=(0.55, 0.7, 1.0))
    return c


# ---------------------------------------------------------------- 2) Vitrine mit dem „Nachtauge“
def necklace(cx=0.0, cy=0.0, cz=1.32):
    """Kette aus Platin-Gliedern und Brillanten, U-förmig um die Büste, Tropfen-Anhänger mit blauem Diamanten."""
    plat = K.mat("platinum", (0.85, 0.86, 0.9), 0.12, metal=1.0)
    dia = glass("diamond", (1.0, 1.0, 1.0), ior=2.42)
    blue = glass("blue_diamond", (0.12, 0.3, 1.0), ior=2.42)
    bb = blue.node_tree.nodes["Principled BSDF"]       # „Nachtauge“: der Stein glimmt von innen
    bb.inputs["Emission Color"].default_value = (0.1, 0.35, 1.0, 1)
    bb.inputs["Emission Strength"].default_value = 0.7
    n = 46
    for k in range(n):
        u = k / (n - 1)
        a = math.pi * (0.08 + 0.84 * u)        # vorne um den Hals
        x = cx + math.cos(a) * 0.075
        y = cy - math.sin(a) * 0.06
        z = cz - math.sin(a) * 0.055
        if k % 2:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.0062, location=(x, y, z))
            o = bpy.context.object
            K.assign(o, dia)
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0042, location=(x, y, z), segments=12, ring_count=8)
            K.assign(bpy.context.object, plat)
    # Anhänger: Fassung + facettierter Tropfen
    bpy.ops.mesh.primitive_torus_add(major_radius=0.016, minor_radius=0.0022, location=(cx, cy - 0.064, cz - 0.09),
                                     rotation=(math.radians(90), 0, 0))
    ring = bpy.context.object
    ring.scale = (1.0, 1.35, 1.0)
    K.assign(ring, plat)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, location=(cx, cy - 0.066, cz - 0.09), segments=10, ring_count=7)
    gem = bpy.context.object
    gem.scale = (0.85, 0.6, 1.3)
    K.assign(gem, blue)
    for k in range(10):  # Kranz kleiner Brillanten um den Anhänger
        a = k / 10 * 2 * math.pi
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.0035,
                                              location=(cx + math.cos(a) * 0.0175, cy - 0.07, cz - 0.09 + math.sin(a) * 0.024))
        K.assign(bpy.context.object, dia)
    return gem


def vitrine(x=0.0, y=0.0, lasers=False, room=True, top_light=90):
    black = K.mat("plinth", (0.012, 0.012, 0.014), 0.55)
    brass = K.mat("brass", (0.8, 0.55, 0.25), 0.3, metal=1.0)
    if room:
        cube((0, 4, -0.01), (30, 30, 0.02), K.mat("stone_polish", (0.02, 0.02, 0.022), 0.12, coat=0.4))
        cube((0, 4.5, 3), (30, 0.2, 6), K.mat("wall_dark", (0.012, 0.014, 0.018), 0.8))
    cube((x, y, 0.5), (0.62, 0.62, 1.0), black, bevel=0.01)
    cube((x, y - 0.312, 0.82), (0.2, 0.004, 0.05), brass)                   # Messingschild
    text("NACHTAUGE", (x, y - 0.316, 0.82), 0.018, K.mat("engrave", (0.05, 0.035, 0.015), 0.5),
         rot=(math.radians(90), 0, 0))
    velvet = K.mat("velvet_navy", (0.01, 0.014, 0.05), 0.95)
    for mm in (velvet, black):  # Samt/Sockel matt: der 4-%-Glanz machte sie unter dem Spot grau
        mm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.04
    cube((x, y, 1.02), (0.5, 0.5, 0.04), velvet)
    # Büste: Hals + Schulteransatz
    cyl((x, y + 0.03, 1.27), 0.055, 0.42, velvet)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(x, y + 0.03, 1.1))
    sh = bpy.context.object
    sh.scale = (1.0, 0.45, 0.42)
    K.assign(sh, velvet)
    gem = necklace(x, y + 0.03, 1.33)
    # Glaskasten
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 1.32))
    gb = bpy.context.object
    gb.scale = (0.52, 0.52, 0.56)
    import bmesh  # Deckel entfernen: die Deckfläche spiegelte den Spot als weißes Rechteck ins Bild
    bm = bmesh.new()
    bm.from_mesh(gb.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9], context="FACES")
    bm.to_mesh(gb.data)
    bm.free()
    sol = gb.modifiers.new("s", "SOLIDIFY")
    sol.thickness = 0.012
    K.assign(gb, glass("vitrine_glass", (0.96, 0.98, 1.0), ior=1.04))  # dünnes Glas: kaum Brechung
    gb.visible_shadow = False   # ohne Kaustik blockiert Glas sonst das Spotlicht komplett
    # Licht: enger Spot von oben, Funkel-Kicker von vorn, Kante von hinten
    spot((x, y - 0.1, 3.2), (x, y, 1.25), top_light, size_deg=16, blend=0.35, color=(1.0, 0.96, 0.9), soft=0.02)
    spot((x + 0.9, y - 1.6, 1.1), (x, y, 1.25), 14, size_deg=12, blend=0.5, color=(0.7, 0.8, 1.0), soft=0.01)
    K.area((x - 0.6, y + 1.2, 2.0), (x, y, 1.2), power=25, size=0.6, color=(0.6, 0.7, 1.0))
    # Funkel-Karten: kleine helle Flächen, nur in Spiegelungen/Brillanten sichtbar
    for dx, dz, pw in ((-0.5, 1.7, 30), (0.55, 1.5, 22), (0.0, 0.95, 12)):
        L = K.area((x + dx, y - 0.9, dz), (x, y, 1.25), power=pw, size=0.25, color=(1.0, 0.97, 0.92))
        L.visible_diffuse = False   # nur Glanz/Brillanz, hellt Samt und Sockel nicht auf
        L["glint"] = True
    if lasers:
        red = K.mat("laser", (1.0, 0.02, 0.02), 0.3, emit=40)
        for k in range(7):
            z = 0.12 + k * 0.17
            ang = math.radians(-14 + k * 5)
            o = cyl((x, y - 0.9, z), 0.0016, 4.5, red, rot=(0, math.radians(90), ang), verts=8)
        for k in range(4):
            K.point((x + (k - 1.5) * 0.9, y - 0.9, 0.12 + k * 0.3), power=4, color=(1.0, 0.05, 0.03))
    return gem


def vitrine_scene(lasers=False):
    K.reset()
    K.world_night((0.001, 0.0015, 0.003), 1.0)
    return vitrine(lasers=lasers)


# ---------------------------------------------------------------- 3) Auktionshaus außen (Nacht, Regen)
def auction_ext():
    K.reset()
    K.world_night((0.004, 0.006, 0.018), 1.0)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -10, 0))
    g = bpy.context.object
    g.scale = (80, 60, 1)
    K.assign(g, K.wet_asphalt_material(wetness=0.95))
    stone = K.mat("sandstone", (0.32, 0.27, 0.2), 0.75)
    dark = K.mat("facade_dark", (0.1, 0.085, 0.065), 0.8)
    # Gehweg + Treppe
    cube((0, 1.5, 0.08), (40, 6, 0.16), K.mat("sidewalk", (0.09, 0.09, 0.1), 0.6))
    for k in range(4):
        cube((0, 4.2 + k * 0.45, 0.16 + k * 0.17 + 0.085), (13 - k * 0.6, 0.45 + (3 - k) * 0.0, 0.17), stone)
    base_y = 6.5
    cube((0, base_y + 6, 8), (30, 12, 16), dark)                         # Baukörper
    cube((0, base_y + 0.2, 0.9), (30, 0.6, 1.8), stone)                   # Sockel
    # Säulenportikus
    for k in range(6):
        x = -6.25 + k * 2.5
        c = cyl((x, base_y - 0.6, 4.6), 0.42, 7.6, stone, verts=24)
        cube((x, base_y - 0.6, 8.55), (1.1, 1.1, 0.3), stone)
        cube((x, base_y - 0.6, 0.95), (1.1, 1.1, 0.3), stone)
    cube((0, base_y - 0.6, 9.1), (16.5, 1.6, 0.9), stone)                 # Gebälk
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=8.8, depth=1.6, location=(0, base_y - 0.6, 10.6),
                                    rotation=(math.radians(90), math.radians(90), 0))
    ped = bpy.context.object
    ped.scale = (0.32, 1.0, 1.0)
    K.assign(ped, stone)
    text("HALVORSEN", (0, base_y - 1.42, 9.1), 0.62, gold(), rot=(math.radians(90), 0, 0), extrude=0.03)
    # Fenster: warm erleuchtet in zwei Reihen hinter den Säulen und seitlich
    warm = K.mat("win_warm", (1.0, 0.72, 0.42), 0.4, emit=6)
    for row, z in enumerate((3.2, 6.4)):
        for x in (-11.5, -9.5, 9.5, 11.5):
            cube((x, base_y - 0.02, z), (1.1, 0.05, 1.9), warm)
        for x in (-5.0, -2.5, 2.5, 5.0):
            cube((x, base_y + 0.0, z), (1.0, 0.05, 1.9), warm if row == 0 else K.mat("win_dim", (1.0, 0.7, 0.4), 0.4, emit=1.5))
    # Eingangstür (hohes Portal, Licht dahinter)
    cube((0, base_y + 0.0, 2.2), (2.4, 0.06, 4.0), K.mat("door_glow", (1.0, 0.8, 0.55), 0.3, emit=9))
    # Banner zwischen den Säulen: blaues Collier-Plakat
    banner = K.mat("banner_blue", (0.02, 0.06, 0.22), 0.7)
    for x in (-3.75, 3.75):
        cube((x, base_y - 1.1, 5.2), (1.5, 0.03, 4.6), banner)
        text("DAS", (x, base_y - 1.13, 6.6), 0.32, K.mat("banner_txt", (0.9, 0.9, 0.95), 0.4, emit=0.6),
             rot=(math.radians(90), 0, 0))
        text("NACHTAUGE", (x, base_y - 1.13, 6.15), 0.22, K.mat("banner_txt", (0.9, 0.9, 0.95), 0.4, emit=0.6),
             rot=(math.radians(90), 0, 0))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(x, base_y - 1.16, 4.9), segments=10, ring_count=7)
        d = bpy.context.object
        d.scale = (0.8, 0.3, 1.2)
        K.assign(d, K.mat("banner_gem", (0.3, 0.55, 1.0), 0.2, emit=3))
    # Bodenstrahler auf die Säulen
    for k in range(6):
        x = -6.25 + k * 2.5
        spot((x, base_y - 2.1, 0.3), (x, base_y - 0.6, 6.0), 900, size_deg=22, blend=0.6, color=(1.0, 0.78, 0.5), soft=0.1)
    for sx in (-1, 1):
        for y in (-8, -20):
            K.streetlight(sx * 9.0, y, h=6.5, color=(1.0, 0.66, 0.35), power=1100, side=-sx)
    # Regenpfützen-Licht: ein kühler Himmelsschimmer
    K.area((0, -30, 25), (0, 0, 0), power=3000, size=20, color=(0.35, 0.45, 0.8))


# ---------------------------------------------------------------- 4) Auktionssaal innen (nachts, leer)
def auction_int():
    K.reset()
    K.world_night((0.001, 0.0012, 0.002), 1.0)
    parquet = K.mat("parquet", (0.07, 0.04, 0.022), 0.3, coat=0.5)
    cube((0, 4, -0.01), (20, 28, 0.02), parquet)
    wall = K.mat("wall_green", (0.015, 0.032, 0.028), 0.85)
    for sx in (-1, 1):
        cube((sx * 8, 4, 4), (0.2, 28, 8), wall)
    cube((0, 13, 4), (16, 0.2, 8), wall)
    # Bühne + Pult
    cube((0, 10.5, 0.3), (12, 4, 0.6), K.mat("stage", (0.03, 0.016, 0.01), 0.4, coat=0.4))
    cube((-3.6, 9.6, 1.15), (0.9, 0.6, 1.1), K.mat("lectern", (0.05, 0.026, 0.014), 0.35, coat=0.5), bevel=0.03)
    text("H", (-3.6, 9.29, 1.35), 0.32, gold(), rot=(math.radians(90), 0, 0))
    # Vitrine auf der Bühne (eigene Funktion, ohne Raum)
    bpy.ops.object.empty_add(location=(0, 0, 0))
    vitrine(x=0.0, y=10.4, room=False, top_light=400)
    for o in bpy.data.objects:  # Vitrine steht auf der Bühne (0,6 m höher)
        if o.type in ("MESH", "FONT", "LIGHT") and 9.8 < o.location.y < 11.6 and abs(o.location.x) < 1.6 and o.location.z > 0.05:
            if o.name.startswith(("Cube", "Cylinder", "Sphere", "Ico", "Torus", "Text", "Spot", "Area", "Point")):
                pass
    # Stuhlreihen (verlinkte Kopien)
    chair_m = K.mat("chair", (0.12, 0.02, 0.025), 0.6)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    seat = bpy.context.object
    seat.scale = (0.5, 0.5, 0.08)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.23, 0.42))
    back = bpy.context.object
    back.scale = (0.5, 0.06, 0.75)
    for o in (seat, back):
        o.select_set(True)
    bpy.context.view_layer.objects.active = seat
    bpy.ops.object.join()
    chair = bpy.context.object
    K.assign(chair, chair_m)
    chair.location = (99, 99, 0)
    for r in range(8):
        for c in range(10):
            if c in (4, 5):
                continue  # Mittelgang
            o = chair.copy()
            bpy.context.collection.objects.link(o)
            o.location = (-4.5 + c * 1.0, -4.0 + r * 1.3, 0.48)
    # Kronleuchter aus, nur Notlicht + Spot auf der Vitrine
    for x in (-3.5, 3.5):
        for y in (-1, 5):
            for k in range(8):
                a = k / 8 * 2 * math.pi
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.06,
                                                      location=(x + math.cos(a) * 0.5, y + math.sin(a) * 0.5, 6.2 - (k % 2) * 0.25))
                K.assign(bpy.context.object, glass("crystal", (1, 1, 1), 1.6))
    green = K.mat("exit_green", (0.1, 1.0, 0.35), 0.3, emit=12)
    for x in (-7.85, 7.85):
        cube((x, -6, 2.6), (0.05, 0.6, 0.25), green)
        K.point((x * 0.98, -6, 2.6), power=6, color=(0.2, 1.0, 0.4))
    K.area((0, -12, 6), (0, 6, 1), power=400, size=6, color=(0.35, 0.45, 0.8))  # Mondlicht durch die Tür
    moon = K.mat("window_moon", (0.5, 0.62, 1.0), 0.3, emit=3.0)
    for y in (-3, 1.5, 6):
        cube((-7.88, y, 4.5), (0.04, 1.6, 3.6), moon)
        K.area((-7.5, y, 4.5), (0, y + 1, 0.5), power=350, size=1.6, color=(0.45, 0.55, 1.0))
    spot((0, 4.0, 7.5), (0, 10.4, 1.6), 2500, size_deg=14, blend=0.4, color=(1.0, 0.95, 0.88), soft=0.05)
    spot((-3.6, 6.5, 6.5), (-3.6, 9.6, 1.4), 600, size_deg=12, blend=0.5, color=(1.0, 0.85, 0.6))
    # Bühne heben: Vitrine-Teile, die auf y≈10,4 stehen, um 0,6 m anheben
    for o in bpy.data.objects:
        if o.type in ("MESH", "FONT") and abs(o.location.x) < 0.7 and 10.0 < o.location.y < 10.9 and o.parent is None:
            o.location.z += 0.6
        if o.type == "LIGHT" and abs(o.location.x) < 1.6 and 8.6 < o.location.y < 11.8:
            o.location.z += 0.6


# ---------------------------------------------------------------- 5) Versteck: Bauplan-Tisch
def blueprint_texture():
    """Grundriss des Auktionshauses als Leuchtzeichnung (auch Vorlage für das HUD)."""
    from PIL import Image, ImageDraw, ImageFont
    p = HERE / "textures" / "blueprint.png"
    if p.exists():
        return p
    p.parent.mkdir(parents=True, exist_ok=True)
    W, H = 2048, 1400
    im = Image.new("RGB", (W, H), (4, 22, 40))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 64):
        d.line((x, 0, x, H), fill=(10, 45, 70), width=1)
    for y in range(0, H, 64):
        d.line((0, y, W, y), fill=(10, 45, 70), width=1)
    c = (120, 220, 255)
    d.rectangle((180, 160, 1860, 1240), outline=c, width=8)                 # Außenmauer
    d.rectangle((640, 300, 1400, 1000), outline=c, width=6)                 # Saal
    d.rectangle((900, 420, 1140, 560), outline=(255, 210, 120), width=6)    # Bühne
    d.ellipse((990, 460, 1050, 520), outline=(255, 90, 90), width=6)        # Vitrine
    for x0 in (180, 1400):
        d.rectangle((x0, 160, x0 + 460, 700), outline=c, width=5)
    d.rectangle((1400, 860, 1860, 1240), outline=c, width=5)                # Lieferhof
    d.line((1630, 1240, 1630, 1330), fill=(255, 210, 120), width=8)
    f = ImageFont.truetype(str(FONTS / "ShareTechMono-Regular.ttf"), 44)
    for txt, xy in (("SAAL", (1020, 940)), ("BUEHNE", (1020, 600)), ("LIEFERHOF", (1630, 1180)), ("ARCHIV", (410, 650)),
                    ("BUERO", (1630, 650))):
        d.text(xy, txt, font=f, fill=c, anchor="mm")
    rnd = random.Random(3)
    for _ in range(12):  # Wachen
        x, y = rnd.randint(240, 1800), rnd.randint(220, 1180)
        d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=(255, 210, 120), width=5)
    for x in range(680, 1380, 70):  # Drucksensoren
        for y in range(620, 980, 70):
            d.point((x, y), fill=(255, 90, 90))
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(200, 70, 70))
    im.save(p)
    return p


def hideout(chars=("kuno", "sol", "mara")):
    K.reset()
    K.world_night((0.0015, 0.002, 0.004), 1.0)
    cube((0, 0, -0.01), (20, 20, 0.02), K.mat("concrete", (0.045, 0.045, 0.048), 0.85))
    cube((0, 3.2, 3), (12, 0.3, 6), K.mat("brick_dark", (0.05, 0.028, 0.02), 0.9))
    # Tisch
    wood = K.mat("table_wood", (0.06, 0.035, 0.02), 0.45)
    cube((0, 0, 0.88), (2.2, 1.3, 0.06), wood, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cube((sx * 1.0, sy * 0.55, 0.43), (0.07, 0.07, 0.86), wood)
    # Bauplan (leuchtend)
    bp = blueprint_texture()
    m = bpy.data.materials.new("blueprint")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(bp))
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 2.2
    b.inputs["Roughness"].default_value = 0.6
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.02, 0.912))
    pl = bpy.context.object
    pl.scale = (1.5, 1.02, 1)
    pl.data.materials.append(m)
    # Karte + Kartenstapel auf dem Tisch
    cube((0.62, -0.38, 0.915), (0.13, 0.08, 0.002), K.mat("card_ivory", (0.80, 0.76, 0.66), 0.55), rot=(0, 0, 0.3))
    # Hängelampe
    cyl((0, -0.05, 2.35), 0.22, 0.22, K.mat("lampshade", (0.02, 0.02, 0.02), 0.4, metal=0.6), verts=32)
    cyl((0, -0.05, 2.9), 0.006, 1.0, K.mat("cable", (0.01, 0.01, 0.01), 0.5))
    spot((0, -0.05, 2.2), (0, -0.05, 0.9), 260, size_deg=70, blend=0.5, color=(1.0, 0.78, 0.5), soft=0.1)
    K.point((0, -0.05, 2.25), power=4, color=(1.0, 0.75, 0.45))
    # Bauplan-Schein von unten (cyan) auf die Masken
    K.area((0, -0.02, 0.95), (0, -0.02, 2.0), power=40, size=1.4, color=(0.35, 0.8, 1.0))
    K.area((-3, -3, 2.5), (0, 0, 1.4), power=60, size=2, color=(0.45, 0.55, 0.9))
    K.area((0, 3.0, 2.8), (0, 0.6, 1.5), power=80, size=3, color=(0.5, 0.6, 1.0))        # Kante von hinten
    K.area((1.9, -1.3, 1.6), (1.45, 0.35, 1.55), power=25, size=2.5, color=(1.0, 0.88, 0.75))  # Chrom-Spiegelfläche
    K.area((-2.6, -0.6, 2.0), (-1.45, 0.35, 1.55), power=35, size=0.9, color=(1.0, 0.8, 0.6))
    # Crew um den Tisch (Gesichter zur Kamera = -Y)
    pos = {"kuno": ((0.0, 0.95, 0), 0.0, "ready", "origami"),
           "sol": ((-1.25, 0.25, 0), math.radians(-55), "stand", "signal"),
           "mara": ((1.25, 0.25, 0), math.radians(55), "ready", "chrome")}
    for nm in chars:
        loc, rz, pose, mask = pos[nm]
        K.figure(name=nm, loc=loc, rot_z=rz, pose=pose, mask=mask)


def hide_cu(who):
    """Kamera-Spezifikation für Nahaufnahmen am Tisch (Maske im Bauplan-Licht)."""
    loc = {"kuno": (0.0, 0.95), "sol": (-1.25, 0.25), "mara": (1.25, 0.25)}[who]
    rz = {"kuno": 0.0, "sol": math.radians(-55), "mara": math.radians(55)}[who]
    # Kamera 1,15 m vor der Figur (in deren Blickrichtung -Y, gedreht), leicht von unten
    fx, fy = math.sin(rz), -math.cos(rz)
    side = 0.22 if who != "mara" else -0.22
    cam = (loc[0] + fx * 1.15 + math.cos(rz) * side, loc[1] + fy * 1.15 + math.sin(rz) * side, 1.45)
    return dict(fn=hideout, args=dict(), cam=(cam, (loc[0], loc[1], 1.55), 45), dof=1.15)


# ---------------------------------------------------------------- 6) Panzerwagen am Lieferhof
def transport():
    K.reset()
    K.world_night((0.003, 0.005, 0.015), 1.0)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    g = bpy.context.object
    g.scale = (60, 60, 1)
    K.assign(g, K.wet_asphalt_material(wetness=0.95))
    wall = K.mat("yard_wall", (0.09, 0.085, 0.08), 0.85)
    cube((0, 6, 5), (30, 0.4, 10), wall)
    cube((-3.5, 5.78, 2.0), (4.2, 0.05, 4.0), K.mat("dock_door_lit", (1.0, 0.85, 0.6), 0.3, emit=5))
    cube((-3.5, 5.0, 0.6), (5.5, 1.6, 1.2), K.mat("dock", (0.12, 0.12, 0.13), 0.7))
    cube((-3.5, 5.7, 4.3), (4.6, 0.3, 0.3), K.mat("dock_lamp", (1.0, 0.9, 0.7), 0.3, emit=12))
    spot((-3.5, 4.8, 4.2), (-3.5, 2.0, 0), 1800, size_deg=70, blend=0.6, color=(1.0, 0.82, 0.55), soft=0.2)
    # Panzerwagen: Fahrerhaus + Kofferaufbau
    body = K.mat("armor_grey", (0.06, 0.065, 0.07), 0.35, metal=0.4, coat=0.6)
    vx, vy = 0.4, 1.4
    cube((vx, vy + 0.6, 1.55), (2.4, 4.6, 2.4), body, bevel=0.08)
    cube((vx, vy - 2.5, 1.2), (2.3, 1.8, 1.7), body, bevel=0.12)
    cube((vx, vy - 3.41, 1.55), (2.0, 0.03, 0.65), K.mat("van_glass", (0.01, 0.012, 0.015), 0.05, coat=1.0))
    stripe = K.mat("van_stripe", (0.7, 0.55, 0.2), 0.4, metal=0.5)
    for sx in (-1, 1):
        cube((vx + sx * 1.205, vy + 0.6, 1.2), (0.01, 4.6, 0.12), stripe)
    tire = K.mat("tire", (0.015, 0.015, 0.015), 0.8)
    for sx in (-1, 1):
        for yy in (vy - 2.6, vy + 1.9):
            cyl((vx + sx * 1.05, yy, 0.45), 0.45, 0.35, tire, rot=(0, math.radians(90), 0))
    for sx in (-0.75, 0.75):
        spot((vx + sx, vy - 3.45, 0.85), (vx + sx * 1.5, vy - 20, 0.3), 2600, size_deg=45, blend=0.5, color=(0.9, 0.94, 1.0))
        cube((vx + sx, vy - 3.42, 0.85), (0.32, 0.03, 0.16), K.mat("van_head", (0.9, 0.95, 1.0), 0.2, emit=20))
    # Zwei Begleitstreifen mit Blaulicht
    pol = K.mat("pol", (0.12, 0.13, 0.15), 0.3, metal=0.3, coat=0.6)
    blue = K.mat("pol_blue", (0.1, 0.3, 1.0), 0.3, emit=25)
    for k, (x, y) in enumerate(((-3.4, -5.0), (3.8, -7.5))):
        o = cube((x, y, 0.75), (1.9, 4.6, 1.3), pol, bevel=0.25)
        o.rotation_euler.z = math.radians(8 if k else -10)
        cube((x, y, 1.5), (1.3, 0.3, 0.14), blue)
        K.point((x, y, 2.4), power=9000, color=(0.15, 0.3, 1.0))
    K.area((0, -25, 20), (0, 0, 0), power=250, size=20, color=(0.35, 0.45, 0.8))


# ---------------------------------------------------------------- Plate-Liste
PLATES = {
    "card_table": dict(fn=card_table, args={}, cam=((0.02, -0.3, 0.27), (0.0, -0.004, 0.0), 58), dof=0.38),
    "card_close": dict(fn=card_table, args={}, cam=((0.012, -0.075, 0.13), (0.0, 0.006, 0.0), 50), dof=0.155, fstop=7.0),
    "vitrine_hero": dict(fn=vitrine_scene, args={}, cam=((0.0, -1.45, 1.38), (0.0, 0.0, 1.22), 50), dof=1.45),
    "vitrine_macro": dict(fn=vitrine_scene, args={}, cam=((0.05, -0.55, 1.26), (0.0, -0.04, 1.24), 90), dof=0.53),
    "vitrine_laser": dict(fn=vitrine_scene, args=dict(lasers=True), cam=((1.1, -3.4, 0.55), (0.0, 0.0, 1.0), 35), dof=3.5),
    "auction_ext": dict(fn=auction_ext, args={}, cam=((1.5, -16.0, 1.3), (0.0, 4.0, 6.5), 24)),
    "auction_int": dict(fn=auction_int, args={}, cam=((0.0, -9.0, 2.0), (0.0, 9.0, 1.6), 30)),
    "hideout_wide": dict(fn=hideout, args={}, cam=((0.15, -2.7, 2.3), (0.0, 0.3, 1.15), 20)),
    "hideout_kuno": hide_cu("kuno"),
    "hideout_sol": hide_cu("sol"),
    "hideout_mara": hide_cu("mara"),
    "transport": dict(fn=transport, args={}, cam=((-5.5, -13.0, 1.3), (0.4, 0.5, 1.5), 32)),
}


def hide_lights_from_camera():
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.visible_camera = False
            o.visible_transmission = False   # sonst sieht man Lichtquellen durch Glas hindurch
    for o in bpy.data.objects:  # Glas/Kristall: kein Schattenwurf (ohne Kaustik sonst schwarz)
        if o.type == "MESH" and o.active_material and o.active_material.name in ("vitrine_glass", "crystal", "diamond", "blue_diamond"):
            o.visible_shadow = False


def render(name, profile):
    out = OUT / f"{name}.png"
    if out.exists() and not os.environ.get("CVD_FORCE"):
        print("skip", name)
        return
    spec = PLATES[name]
    spec["fn"](**spec["args"])
    hide_lights_from_camera()
    loc, tgt, lens = spec["cam"]
    K.camera(loc, tgt, lens=lens, dof_dist=spec.get("dof"), fstop=spec.get("fstop", 2.8))
    K.setup_render(profile, overscan=OVERSCAN)
    K.render_still(out)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    which = argv[0] if argv else "all"
    prof = argv[1] if len(argv) > 1 else "still"
    for n in (list(PLATES) if which == "all" else which.split(",")):
        render(n, prof)
