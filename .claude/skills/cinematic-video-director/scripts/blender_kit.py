"""Blender-Baukasten (bpy, headless, CPU-Cycles) für den Nacht-Heist-Look.

Wird von Szenen-Skripten importiert:  import blender_kit as K
Alle Maße in Metern, Z nach oben, Kamera schaut standardmäßig entlang +Y.

Bausteine
- reset(), world_night()
- street(), building(), building_row(), streetlight(), bollard()
- figure(): stilisierte Figur (Skin-Modifier) mit Kapuzenpulli + Maske (MASKS)
- import_car(): Prototyp-Auto (CarConcept.glb, CC-BY 4.0) mit Lackfarbe, Licht
- camera(), look_at(), light_*()
- setup_render(): Cycles-Profil (draft/still/hero) + Passes (Z, Mist)
- render_still(): rendert PNG + EXR-Tiefe (für 2,5D-Kamera und Tiefenunschärfe im Post)

Die Figuren/Masken sind eigene Entwürfe (keine Kopie der Referenzfiguren).
"""
import math
import os
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- Grundlagen

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    return sc


def mat(name, color=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, emit=0.0, emit_color=None,
        coat=0.0, sheen=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.03
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = (*(emit_color or color), 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def assign(obj, m):
    obj.data.materials.clear()
    obj.data.materials.append(m)
    return obj


def link(obj, coll="Scene"):
    return obj


def world_night(color=(0.004, 0.007, 0.022), strength=1.0, fog=0.0):
    w = bpy.data.worlds.new("night")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength
    if fog > 0:
        nt = w.node_tree
        vol = nt.nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Density"].default_value = fog
        vol.inputs["Anisotropy"].default_value = 0.6
        nt.links.new(vol.outputs[0], nt.nodes["World Output"].inputs["Volume"])
    return w


# ---------------------------------------------------------------- Umgebung

def wet_asphalt_material(name="asphalt_wet", wetness=0.85):
    """Dunkler Asphalt mit Pfützen (Rauheit über Noise moduliert) -> Spiegelungen wie in der Referenz."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.018, 0.018, 0.021, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (0.04, 0.04, 0.04, 1)      # Pfütze: fast Spiegel
    ramp.color_ramp.elements[1].position = 0.6
    r = 0.55 - 0.4 * wetness
    ramp.color_ramp.elements[1].color = (r, r, r, 1)                # nasser Asphalt
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 60
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def street(length=200, width=14, sidewalk=3.0, lane_marks=True):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, length / 2 - 20, 0))
    road = bpy.context.object
    road.scale = (width, length, 1)
    road.name = "road"
    assign(road, wet_asphalt_material())
    for side in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(side * (width / 2 + sidewalk / 2), length / 2 - 20, 0.07))
        sw = bpy.context.object
        sw.scale = (sidewalk, length, 0.14)
        assign(sw, mat("sidewalk", (0.06, 0.06, 0.065), 0.35))
    if lane_marks:
        m = mat("lane", (0.6, 0.6, 0.55), 0.4)
        for y in range(-20, length - 20, 9):
            bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y, 0.004))
            o = bpy.context.object
            o.scale = (0.14, 4.0, 1)
            assign(o, m)
    return road


def building(x, y, w=12, d=10, floors=6, floor_h=3.2, facing=1, lit_ratio=0.28, seed=0,
             facade=(0.55, 0.55, 0.57), warm=(1.0, 0.82, 0.62), win_emit=4.0, ground_floor=None):
    """Kubus mit Fensterraster (Fenster = flache, eingesetzte Quader; zufällig beleuchtet).

    facing=+1: Fassade zeigt nach +X (Gebäude links der Straße), -1: nach -X.
    ground_floor: optional dict(color, emit, text) für ein Ladenlokal im EG.
    """
    import random
    rnd = random.Random(seed)
    h = floors * floor_h
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h / 2))
    b = bpy.context.object
    b.scale = (d, w, h)
    assign(b, mat(f"facade_{facade}", facade, 0.8))
    fx = x + facing * (d / 2 + 0.01)
    dark = mat("win_dark", (0.01, 0.012, 0.02), 0.08)
    lit = mat(f"win_lit_{win_emit}", warm, 0.3, emit=win_emit)
    cool = mat(f"win_cool_{win_emit}", (0.75, 0.82, 1.0), 0.3, emit=win_emit * 0.7)
    cols = max(2, int(w / 3.0))
    start_floor = 1 if ground_floor else 0
    for f in range(start_floor, floors):
        for c in range(cols):
            wy = y - w / 2 + (c + 0.5) * w / cols
            wz = f * floor_h + floor_h * 0.55
            bpy.ops.mesh.primitive_cube_add(size=1, location=(fx - facing * 0.05, wy, wz))
            o = bpy.context.object
            o.scale = (0.12, 1.25, 1.55)
            v = rnd.random()
            assign(o, lit if v < lit_ratio else (cool if v < lit_ratio + 0.06 else dark))
    if ground_floor:
        g = ground_floor
        bpy.ops.mesh.primitive_cube_add(size=1, location=(fx - facing * 0.05, y, 1.6))
        o = bpy.context.object
        o.scale = (0.12, w * 0.8, 2.6)
        assign(o, mat(f"shop_{g.get('name','x')}", g.get("color", (0.9, 0.9, 0.95)), 0.2,
                      emit=g.get("emit", 3.0)))
    return b


def building_row(side, y0=-10, y1=150, setback=10.5, seed=1, **kw):
    import random
    rnd = random.Random(seed)
    y = y0
    out = []
    k = 0
    while y < y1:
        w = rnd.choice([10, 12, 14, 16])
        floors = rnd.choice([5, 6, 6, 7, 8])
        d = 12
        x = side * (setback + d / 2)
        tone = rnd.choice([(0.52, 0.52, 0.55), (0.6, 0.59, 0.58), (0.42, 0.43, 0.47), (0.66, 0.66, 0.68)])
        out.append(building(x, y + w / 2, w=w, d=d, floors=floors, facing=-side, seed=seed * 100 + k,
                            facade=tone, **kw))
        y += w + rnd.choice([0, 0, 1.5])
        k += 1
    return out


def streetlight(x, y, h=6.5, color=(1.0, 0.85, 0.65), power=900, arm=1.4, side=1):
    m = mat("pole", (0.05, 0.05, 0.055), 0.4, metal=0.6)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=h, location=(x, y, h / 2))
    assign(bpy.context.object, m)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x - side * arm / 2, y, h))
    o = bpy.context.object
    o.scale = (arm, 0.12, 0.08)
    assign(o, m)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x - side * arm, y, h - 0.06))
    o = bpy.context.object
    o.scale = (0.5, 0.22, 0.06)
    assign(o, mat("lamp_head", color, 0.3, emit=25))
    bpy.ops.object.light_add(type="SPOT", location=(x - side * arm, y, h - 0.15))
    L = bpy.context.object
    L.data.energy = power
    L.data.color = color
    L.data.spot_size = math.radians(120)
    L.data.spot_blend = 0.8
    L.data.shadow_soft_size = 0.3
    return L


# ---------------------------------------------------------------- Figuren

SKELETON = {
    # Name: (x, y, z, radius)   Stand-Pose, Blick nach -Y (zur Kamera, wenn Kamera bei -Y steht)
    "pelvis": (0, 0, 0.98, 0.17), "spine": (0, 0, 1.18, 0.19), "chest": (0, 0, 1.38, 0.21),
    "neck": (0, 0, 1.55, 0.075),
    "sh_l": (0.21, 0, 1.47, 0.085), "el_l": (0.27, 0.02, 1.18, 0.07), "wr_l": (0.29, -0.02, 0.92, 0.055),
    "sh_r": (-0.21, 0, 1.47, 0.085), "el_r": (-0.27, 0.02, 1.18, 0.07), "wr_r": (-0.29, -0.02, 0.92, 0.055),
    "hip_l": (0.1, 0, 0.92, 0.1), "kn_l": (0.11, -0.01, 0.52, 0.085), "an_l": (0.11, 0.02, 0.1, 0.07), "to_l": (0.11, -0.13, 0.05, 0.06),
    "hip_r": (-0.1, 0, 0.92, 0.1), "kn_r": (-0.11, -0.01, 0.52, 0.085), "an_r": (-0.11, 0.02, 0.1, 0.07), "to_r": (-0.11, -0.13, 0.05, 0.06),
}
BONES = [("pelvis", "spine"), ("spine", "chest"), ("chest", "neck"), ("chest", "sh_l"), ("sh_l", "el_l"),
         ("el_l", "wr_l"), ("chest", "sh_r"), ("sh_r", "el_r"), ("el_r", "wr_r"), ("pelvis", "hip_l"),
         ("hip_l", "kn_l"), ("kn_l", "an_l"), ("an_l", "to_l"), ("pelvis", "hip_r"), ("hip_r", "kn_r"),
         ("kn_r", "an_r"), ("an_r", "to_r")]

POSES = {
    "stand": {},
    "ready": {"wr_l": (0.24, -0.12, 1.0), "wr_r": (-0.24, -0.12, 1.0), "el_l": (0.29, -0.02, 1.2), "el_r": (-0.29, -0.02, 1.2)},
    "point": {"el_r": (-0.3, -0.25, 1.38), "wr_r": (-0.32, -0.55, 1.42)},
    "crouch": {"pelvis": (0, 0.05, 0.62), "spine": (0, -0.05, 0.82), "chest": (0, -0.15, 1.0), "neck": (0, -0.2, 1.15),
               "sh_l": (0.21, -0.15, 1.08), "sh_r": (-0.21, -0.15, 1.08), "el_l": (0.27, -0.35, 0.85),
               "el_r": (-0.27, -0.35, 0.85), "wr_l": (0.2, -0.55, 0.7), "wr_r": (-0.2, -0.55, 0.7),
               "hip_l": (0.11, 0.05, 0.58), "hip_r": (-0.11, 0.05, 0.58), "kn_l": (0.14, -0.4, 0.5),
               "kn_r": (-0.14, -0.35, 0.45), "an_l": (0.12, -0.05, 0.1), "an_r": (-0.12, 0.05, 0.1),
               "to_l": (0.12, -0.18, 0.04), "to_r": (-0.12, -0.08, 0.04)},
    "bag": {"wr_r": (-0.33, 0.0, 0.9), "el_r": (-0.3, 0.02, 1.17)},
}


def walk_pose(phase, stride=0.32, lift=0.12):
    """Gehzyklus (phase 0..1) als Gelenk-Offsets – für animierte Figuren pro Frame."""
    s = math.sin(phase * 2 * math.pi)
    c = math.cos(phase * 2 * math.pi)
    p = {}
    for side, sg in (("l", 1), ("r", -1)):
        ss = s * sg
        x = 0.11 * (1 if side == "l" else -1)
        p[f"kn_{side}"] = (x, -ss * stride * 0.6, 0.52 + max(0, -ss) * lift * 0.5)
        p[f"an_{side}"] = (x, -ss * stride, 0.1 + max(0, c * sg) * lift)
        p[f"to_{side}"] = (x, -ss * stride - 0.15, 0.05 + max(0, c * sg) * lift)
        ax = 0.29 * (1 if side == "l" else -1)
        p[f"wr_{side}"] = (ax, ss * stride * 0.7, 0.93)
        p[f"el_{side}"] = (ax * 0.93, ss * stride * 0.35, 1.18)
    bob = abs(c) * 0.03
    for k in ("pelvis", "spine", "chest", "neck", "sh_l", "sh_r", "hip_l", "hip_r"):
        x, y, z, _ = SKELETON[k]
        p[k] = (x, y, z + bob)
    return p


def _mesh_from_skeleton(name, pose):
    names = list(SKELETON)
    verts = []
    for n in names:
        x, y, z, _ = SKELETON[n]
        verts.append(pose.get(n, (x, y, z)))
    edges = [(names.index(a), names.index(b)) for a, b in BONES]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, edges, [])
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob, names


def set_pose(body, pose):
    """Gelenkpositionen eines vorhandenen Körpers ändern (für Animation frameweise)."""
    names = body["joint_names"]
    for k, n in enumerate(names):
        x, y, z, _ = SKELETON[n]
        body.data.vertices[k].co = pose.get(n, (x, y, z))


MASKS = {
    # Eigene Masken-Entwürfe – jede Figur = eine ikonische, im Dunkeln lesbare Farbe/Form
    "origami": {"color": (0.92, 0.91, 0.88), "rough": 0.45, "facet": True, "eyes": "triangle", "eye_emit": 0.0},
    "signal": {"color": (0.95, 0.28, 0.03), "rough": 0.9, "facet": False, "eyes": "led", "eye_emit": 18.0,
               "eye_color": (0.1, 0.95, 1.0), "knit": True},
    # v2: rough 0.06 spiegelte nur das schwarze Kapuzeninnere ("schwarzer Bildschirm") -> gebürstetes Chrom fängt
    # Lichter als Fläche + schwach leuchtende Schlitzaugen
    "chrome": {"color": (0.9, 0.9, 0.92), "rough": 0.2, "metal": 1.0, "facet": False, "eyes": "slit", "eye_emit": 2.5,
               "eye_color": (0.75, 0.88, 1.0)},
}


def figure(name="crew", loc=(0, 0, 0), rot_z=0.0, pose="stand", mask="origami", hoodie=(0.012, 0.012, 0.015),
           scale=1.0, bag=False):
    p = dict(POSES.get(pose, {})) if isinstance(pose, str) else dict(pose)
    body, names = _mesh_from_skeleton(name + "_body", p)
    body["joint_names"] = names
    sk = body.modifiers.new("skin", "SKIN")
    sk.use_smooth_shade = True
    for k, n in enumerate(names):
        r = SKELETON[n][3]
        body.data.skin_vertices[0].data[k].radius = (r, r * 0.85)
    body.data.skin_vertices[0].data[0].use_root = True
    sub = body.modifiers.new("sub", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    assign(body, mat(f"hoodie_{hoodie}", hoodie, 0.85, sheen=0.4))
    # Kopf + Kapuze (Kugel mit Gesichtsöffnung, Materialdicke, fällt auf die Schultern)
    hx, hy, hz = p.get("neck", SKELETON["neck"][:3])
    hood = _hood(name + "_hood", (hx, hy, hz), hoodie)
    M = MASKS[mask]
    mk, eyes = _mask(name, mask, M, (hx, hy, hz))
    parts = [hood, mk] + eyes
    if bag:
        wr = p.get("wr_r", SKELETON["wr_r"][:3])
        bpy.ops.mesh.primitive_cube_add(size=1, location=(wr[0] - 0.05, wr[1], wr[2] - 0.2))
        bg = bpy.context.object
        bg.scale = (0.18, 0.5, 0.3)
        bv = bg.modifiers.new("bev", "BEVEL")
        bv.width = 0.05
        bv.segments = 3
        assign(bg, mat("duffel", (0.03, 0.03, 0.035), 0.7, sheen=0.3))
        parts.append(bg)
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    for o in [body] + parts:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    root.scale = (scale, scale, scale)
    root["body"] = body.name
    return root


def _hood(name, neck, color):
    import bmesh
    hx, hy, hz = neck
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(0, 0, 0), segments=32, ring_count=20)
    hood = bpy.context.object
    hood.name = name
    bm = bmesh.new(); bm.from_mesh(hood.data)
    # Gesichtsöffnung vorne (-Y) ausschneiden: ovale Region
    kill = [f for f in bm.faces if f.calc_center_median().y < -0.07 and
            (f.calc_center_median().x / 0.1) ** 2 + ((f.calc_center_median().z + 0.005) / 0.125) ** 2 < 1.0]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    # Hinterkopf etwas länger (Kapuzenspitze) und unten zum Nacken hin weiten
    for v in bm.verts:
        if v.co.y > 0.05 and v.co.z > 0.02:
            v.co.y += 0.03 * (v.co.z / 0.16)
        if v.co.z < -0.08:
            v.co.x *= 1.25; v.co.y *= 1.15
    bm.to_mesh(hood.data); bm.free()
    hood.scale = (1.0, 1.05, 1.12)
    hood.location = (hx, hy + 0.02, hz + 0.17)
    so = hood.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.025; so.offset = 1
    sub = hood.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    bpy.ops.object.shade_smooth()
    assign(hood, mat(f"hoodie_{color}", color, 0.85, sheen=0.4))
    # Kragen/Schulter-Übergang
    bpy.ops.mesh.primitive_torus_add(major_radius=0.125, minor_radius=0.034, location=(hx, hy + 0.015, hz + 0.0))
    col = bpy.context.object
    col.scale = (1.15, 1.0, 0.8)
    bpy.ops.object.shade_smooth()
    assign(col, mat(f"hoodie_{color}", color, 0.85, sheen=0.4))
    col.parent = hood
    col.matrix_parent_inverse = hood.matrix_world.inverted()
    return hood


def _mask(name, kind, M, neck):
    hx, hy, hz = neck
    c = (hx, hy - 0.05, hz + 0.165)
    if M["facet"]:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.118, location=c)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.118, location=c, segments=40, ring_count=24)
        bpy.ops.object.shade_smooth()
    mk = bpy.context.object
    mk.name = name + "_mask"
    mk.scale = (0.92, 0.72, 1.14)
    assign(mk, _mask_material(kind, M))
    eyes = []
    ez = hz + 0.19
    fy = hy - 0.05 - 0.118 * 0.72 - 0.002
    for sx in (-1, 1):
        ex = hx + sx * 0.043
        if M["eyes"] == "triangle":
            # flaches Dreieck, Spitze zur Nase -> grimmig-ruhiger Ausdruck
            me = bpy.data.meshes.new("tri")
            me.from_pydata([(-0.026 * sx, 0, 0.012), (0.026 * sx, 0, 0.012), (-0.018 * sx, 0, -0.016)], [], [(0, 1, 2)])
            o = bpy.data.objects.new(name + "_eye", me); bpy.context.collection.objects.link(o)
            o.location = (ex, fy + 0.012, ez)
            assign(o, mat("eye_black", (0.003, 0.003, 0.003), 0.6))
        elif M["eyes"] == "led":
            bpy.ops.mesh.primitive_cube_add(size=1, location=(ex, fy + 0.006, ez))
            o = bpy.context.object; o.scale = (0.036, 0.01, 0.012)
            assign(o, mat("eye_led", M["eye_color"], 0.3, emit=M["eye_emit"]))
        else:
            bpy.ops.mesh.primitive_cube_add(size=1, location=(ex, fy + 0.01, ez))
            o = bpy.context.object; o.scale = (0.05, 0.012, 0.007)
            if M.get("eye_emit", 0) > 0:
                assign(o, mat("eye_slit", M.get("eye_color", (1, 1, 1)), 0.3, emit=M["eye_emit"]))
            else:
                assign(o, mat("eye_black", (0.003, 0.003, 0.003), 0.6))
        eyes.append(o)
    if kind == "signal":     # schwarzes Visier-Band hinter den LED-Augen
        bpy.ops.mesh.primitive_cylinder_add(radius=0.116, depth=0.045, location=(hx, hy - 0.048, ez), vertices=48)
        band = bpy.context.object
        band.scale = (0.94, 0.74, 1.0)
        bpy.ops.object.shade_smooth()
        assign(band, mat("visor", (0.01, 0.01, 0.012), 0.15, coat=1.0))
        eyes.append(band)
    if kind == "origami":    # Faltlinie mittig
        bpy.ops.mesh.primitive_cube_add(size=1, location=(hx, fy + 0.012, hz + 0.15))
        o = bpy.context.object; o.scale = (0.003, 0.004, 0.19)
        assign(o, mat("fold", (0.35, 0.3, 0.25), 0.6))
        eyes.append(o)
    return mk, eyes


def _mask_material(kind, M):
    m = bpy.data.materials.get("mask_" + kind)
    if m:
        return m
    m = mat("mask_" + kind, M["color"], M["rough"], metal=M.get("metal", 0.0))
    if M.get("knit"):      # Strickrippen per Bump
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"; wv.bands_direction = "X"
        wv.inputs["Scale"].default_value = 90; wv.inputs["Distortion"].default_value = 1.5
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6
        nt.links.new(wv.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        b.inputs["Sheen Weight"].default_value = 0.6
    return m


# ---------------------------------------------------------------- Fahrzeuge

CAR_GLB = ROOT.parent.parent.parent / "video-production/assets/models/third-party/CarConcept.glb"


def import_car(name="proto", loc=(0, 0, 0), rot_z=0.0, paint=(0.02, 0.02, 0.022), lights_on=True,
               headlight_power=2500, tail_power=40, head_emit=None, tail_emit=None, drl_color=(0.75, 0.9, 1.0)):
    """Importiert CarConcept.glb (Eric Chadwick / DGG, CC-BY 4.0) und lackiert es um.
    Khronos-Logos werden durch Lack ersetzt (kein Fremd-Branding im Bild)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(CAR_GLB))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    paint_m = mat(f"paint_{paint}", paint, 0.25, metal=0.6, coat=1.0)
    for o in new:
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            mn = (slot.material.name if slot.material else "").lower()
            if any(k in mn for k in ("paint", "body", "logo", "khronos", "decal", "material_2")):
                slot.material = paint_m
            elif mn == "license":
                slot.material = mat("plate_blank", (0.02, 0.02, 0.025), 0.4)
            elif mn == "headlight" and head_emit is not None:
                slot.material = mat(f"headlight_{head_emit}", drl_color, 0.1, emit=head_emit)
            elif mn in ("brakelight", "signallight") and tail_emit is not None:
                slot.material = mat(f"tail_{tail_emit}", (1.0, 0.03, 0.02), 0.2, emit=tail_emit)
    # Erden: tiefster Reifenpunkt exakt auf loc.z (gemessen an den Vertices, nicht an der Bounding-Box).
    # Früher +0.16 m angehoben -> Wagen schwebte 16 cm über dem Asphalt (Lesson Episode 002).
    root.location = (0, 0, 0)
    root.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    zmin = min((o.matrix_world @ v.co).z for o in new if o.type == "MESH" for v in o.data.vertices)
    root.location = (loc[0], loc[1], loc[2] - zmin)
    root.rotation_euler = (0, 0, rot_z)
    bpy.context.view_layer.update()
    if lights_on:
        car_lights(root, headlight_power, tail_power)
    return root


def car_wheels(root):
    """Drehbare Radteile (Reifen, Felge, Bremsscheibe) je Rad; Bremssättel/-beläge bleiben stehen.
    Rückgabe: Liste von (objekte, achsmitte_im_root_raum)."""
    rims = [o for o in root.children_recursive if o.type == "MESH" and o.name.endswith("Rim")]
    out = []
    for rim in rims:
        c = rim.matrix_world.translation
        grp = [o for o in root.children_recursive if o.type == "MESH" and "BrakePad" not in o.name
               and (o.matrix_world.translation - c).length < 0.05]
        out.append((grp, root.matrix_world.inverted() @ c))
    return out


def spin_wheels(wheels, angle, frame, root):
    """Setzt alle Räder auf Drehwinkel (rad, um die Fahrzeug-X-Achse) und keyt sie für Motion Blur."""
    for grp, c in wheels:
        rot_root = Matrix.Translation(c) @ Matrix.Rotation(-angle, 4, "X") @ Matrix.Translation(-c)
        for o in grp:
            if "m0" not in o:
                o["m0"] = [list(r) for r in o.matrix_basis]
                # Root-Raum -> Eltern-Raum des Objekts (konstant, auch wenn der Wagen fährt)
                pr = (o.parent.matrix_world.inverted() @ root.matrix_world) if o.parent else root.matrix_world
                o["pr"] = [list(r) for r in pr]
                o.rotation_mode = "QUATERNION"
            pr = Matrix(o["pr"])
            o.matrix_basis = pr @ rot_root @ pr.inverted() @ Matrix(o["m0"])
            o.keyframe_insert("location", frame=frame)
            o.keyframe_insert("rotation_quaternion", frame=frame)


def linear_keys(objs):
    """Alle Keyframes linear interpolieren (sonst zieht Bezier die Motion-Blur-Streifen krumm)."""
    for o in objs:
        ad = o.animation_data
        if ad and ad.action:
            fcs = list(getattr(ad.action, "fcurves", []) or [])
            for layer in getattr(ad.action, "layers", []):  # Blender ≥ 4.4: geschichtete Actions
                for strip in layer.strips:
                    for cb in getattr(strip, "channelbags", []):
                        fcs += list(cb.fcurves)
            for fc in fcs:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def bbox(root):
    pts = []
    for o in root.children_recursive:
        if o.type == "MESH":
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def car_lights(root, head=2500, tail=40, forward=None):
    """Scheinwerfer (Spots) + Rücklichter (Flächen) an den Bounding-Box-Enden."""
    mn, mx = bbox(root)
    rz = root.rotation_euler.z
    fwd = forward or Vector((math.sin(rz), -math.cos(rz), 0))  # Modellfront = -Y
    c = (mn + mx) / 2
    half = max(mx.x - mn.x, mx.y - mn.y) / 2 * 0.98
    side = Vector((fwd.y, -fwd.x, 0))
    out = []
    for sg in (-1, 1):
        p = c + fwd * half + side * sg * 0.62
        p.z = mn.z + 0.65
        bpy.ops.object.light_add(type="SPOT", location=p)
        L = bpy.context.object
        L.data.energy = head
        L.data.color = (0.88, 0.93, 1.0)
        L.data.spot_size = math.radians(55)
        L.data.spot_blend = 0.6
        L.data.shadow_soft_size = 0.05
        L.rotation_euler = (math.radians(86), 0, rz + math.pi)  # Spot zeigt lokal -Z; X-86° -> +Y; +pi -> Modellfront -Y
        out.append(L)
        q = c - fwd * half + side * sg * 0.6
        q.z = mn.z + 0.8
        bpy.ops.object.light_add(type="POINT", location=q)
        T = bpy.context.object
        T.data.energy = tail
        T.data.color = (1.0, 0.04, 0.02)
        T.data.shadow_soft_size = 0.1
        out.append(T)
    # An den Wagen hängen: fährt/verschiebt man den Wagen, wandern Lichtkegel und Rücklichter mit
    # (vorher blieben sie am Startpunkt stehen -> Lichtfleck in der Halle, kein Fahrlicht in Fahrten).
    bpy.context.view_layer.update()
    inv = root.matrix_world.inverted()
    for L in out:
        L.parent = root
        L.matrix_parent_inverse = inv
    return out


# ---------------------------------------------------------------- Kamera & Licht

def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=35, dof_dist=None, fstop=2.8, sensor=36):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    look_at(cam, target)
    cam.data.lens = lens
    cam.data.sensor_width = sensor
    bpy.context.scene.camera = cam
    if dof_dist:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = dof_dist
        cam.data.dof.aperture_fstop = fstop
    return cam


def area(loc, target, power=500, size=4, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.data.energy = power
    L.data.size = size
    L.data.color = color
    look_at(L, target)
    return L


def point(loc, power=100, color=(1, 1, 1), radius=0.1):
    bpy.ops.object.light_add(type="POINT", location=loc)
    L = bpy.context.object
    L.data.energy = power
    L.data.color = color
    L.data.shadow_soft_size = radius
    return L


# ---------------------------------------------------------------- Rendern

PROFILES = {
    "draft": {"samples": 8, "percent": 50},
    "anim": {"samples": 14, "percent": 67},
    "still": {"samples": 40, "percent": 100},
    "hero": {"samples": 96, "percent": 100},
}


def setup_render(profile="still", width=1080, height=1920, overscan=1.0, passes=True):
    sc = bpy.context.scene
    pr = PROFILES[profile]
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device = "CPU"
    c.samples = int(os.environ.get("CVD_SAMPLES", pr["samples"]))
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.04
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 4
    c.diffuse_bounces = 2
    c.glossy_bounces = 3
    c.transmission_bounces = 3
    c.volume_bounces = 0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 1.0
    sc.render.use_persistent_data = True
    sc.render.resolution_x = int(width * overscan)
    sc.render.resolution_y = int(height * overscan)
    sc.render.resolution_percentage = int(os.environ.get("CVD_PERCENT", pr["percent"]))
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "16"
    sc.render.film_transparent = False
    if passes:
        vl = sc.view_layers[0]
        vl.use_pass_z = True
    return sc


def render_still(out_png, depth=True):
    """Rendert das Bild; mit depth=True zusätzlich <name>_depth.npy (Kameradistanz in m, float16)."""
    sc = bpy.context.scene
    out_png = str(out_png)
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    if depth:
        sc.use_nodes = True
        nt = sc.compositing_node_group if hasattr(sc, "compositing_node_group") and sc.compositing_node_group else None
        _setup_depth_output(sc, out_png)
    sc.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    if depth:
        _convert_depth(out_png)
    return out_png


def _setup_depth_output(sc, out_png):
    """Z-Pass als OpenEXR neben das PNG schreiben (Compositor File Output)."""
    tree = None
    if hasattr(sc, "compositing_node_group"):          # Blender ≥ 5
        if sc.compositing_node_group is None:
            sc.compositing_node_group = bpy.data.node_groups.new("comp", "CompositorNodeTree")
        tree = sc.compositing_node_group
    else:
        sc.use_nodes = True
        tree = sc.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers")
    fo = tree.nodes.new("CompositorNodeOutputFile")
    base = Path(out_png).with_suffix("")
    if hasattr(fo, "directory"):
        fo.directory = str(base.parent)
        fo.file_name = base.name + "_depth"
    else:
        fo.base_path = str(base.parent)
    fo.format.file_format = "OPEN_EXR_MULTILAYER"
    fo.format.color_depth = "32"
    try:
        fo.file_output_items.clear()
        item = fo.file_output_items.new("FLOAT", "depth")
        tree.links.new(rl.outputs["Depth"], fo.inputs[item.name])
    except AttributeError:
        fo.file_slots[0].path = base.name + "_depth"
        tree.links.new(rl.outputs["Depth"], fo.inputs[0])
    # Bild-Ausgang (Pflicht in Blender 5: Group Output; älter: Composite)
    try:
        go = tree.nodes.new("NodeGroupOutput")
        if not tree.interface.items_tree:
            tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        tree.links.new(rl.outputs["Image"], go.inputs[0])
    except Exception:
        comp = tree.nodes.new("CompositorNodeComposite")
        tree.links.new(rl.outputs["Image"], comp.inputs[0])


def _convert_depth(out_png):
    import glob
    import numpy as np
    base = Path(out_png).with_suffix("")
    cands = sorted(glob.glob(str(base) + "_depth*.exr")) + sorted(glob.glob(str(base.parent / (base.name + "_depth*")) + "/*.exr"))
    if not cands:
        print("WARN: kein Tiefen-EXR gefunden")
        return
    import OpenEXR
    with OpenEXR.File(cands[-1]) as f:
        ch = f.channels()
        key = next(k for k in ch if "depth" in k.lower() or k.lower().endswith(".v") or k.lower() == "v")
        px = np.asarray(ch[key].pixels, dtype=np.float32)
        if px.ndim == 3:
            px = px[..., 0]
    np.save(str(base) + "_depth.npy", np.minimum(px, 1e4).astype(np.float16))
    for c in cands:
        try:
            os.remove(c)
        except OSError:
            pass
