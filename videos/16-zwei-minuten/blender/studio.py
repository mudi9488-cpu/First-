"""Preview studio: dusk sky, low warm sun, dark glossy ground, camera helpers."""
import math
import bpy
from mathutils import Vector


def nodes(tree):
    return tree.nodes, tree.links


def setup(sun_az=200, sun_el=9, w=640, h=480, spp=24, sun=3.2, sky=1.0):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = spp
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.02
    s.cycles.max_bounces = 7
    s.cycles.transparent_max_bounces = 14
    s.cycles.glossy_bounces = 5
    s.cycles.diffuse_bounces = 3
    s.cycles.transmission_bounces = 6
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.cycles.sample_clamp_indirect = 6
    s.render.resolution_x, s.render.resolution_y = w, h
    s.view_settings.view_transform = 'AgX'
    try:
        s.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    wd = bpy.data.worlds.new('dusk')
    s.world = wd
    wd.use_nodes = True
    N, L = nodes(wd.node_tree)
    N.clear()
    out = N.new('ShaderNodeOutputWorld')
    bg = N.new('ShaderNodeBackground')
    L.new(bg.outputs[0], out.inputs[0])
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    pts = [(0.0, (.03, .028, .03)), (0.495, (.05, .04, .04)), (0.5, (1.0, .52, .26)), (0.53, (.95, .55, .38)),
           (0.58, (.62, .47, .46)), (0.68, (.22, .40, .50)), (1.0, (.03, .13, .24))]
    while len(cr.elements) < len(pts):
        cr.elements.new(0.5)
    for e, (p, c) in zip(cr.elements, pts):
        e.position = p
        e.color = (*c, 1)
    mr = N.new('ShaderNodeMath')
    mr.operation = 'MULTIPLY_ADD'
    mr.inputs[1].default_value = 0.5
    mr.inputs[2].default_value = 0.5
    L.new(sep.outputs['Z'], mr.inputs[0])
    L.new(mr.outputs[0], ramp.inputs[0])
    # tree line
    at = N.new('ShaderNodeVectorMath')
    at.operation = 'MULTIPLY'
    at.inputs[1].default_value = (26, 26, 5)
    L.new(tc.outputs['Generated'], at.inputs[0])
    ns = N.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = 1.6
    ns.inputs['Detail'].default_value = 5
    L.new(at.outputs[0], ns.inputs['Vector'])
    hh = N.new('ShaderNodeMath')
    hh.operation = 'MULTIPLY_ADD'
    hh.inputs[1].default_value = 0.13
    hh.inputs[2].default_value = 0.015
    L.new(ns.outputs[0], hh.inputs[0])
    lt = N.new('ShaderNodeMath')
    lt.operation = 'LESS_THAN'
    L.new(sep.outputs['Z'], lt.inputs[0])
    L.new(hh.outputs[0], lt.inputs[1])
    mix = N.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    L.new(lt.outputs[0], mix.inputs['Factor'])
    L.new(ramp.outputs[0], mix.inputs[6])
    mix.inputs[7].default_value = (.035, .028, .02, 1)
    # sun glow
    az, el = math.radians(sun_az), math.radians(sun_el)
    sd = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    dot = N.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = sd
    L.new(tc.outputs['Generated'], dot.inputs[0])
    pw = N.new('ShaderNodeMath')
    pw.operation = 'POWER'
    pw.use_clamp = True
    pw.inputs[1].default_value = 24
    L.new(dot.outputs['Value'], pw.inputs[0])
    gl = N.new('ShaderNodeMix')
    gl.data_type = 'RGBA'
    gl.blend_type = 'ADD'
    gl.inputs[7].default_value = (2.2, 1.1, .42, 1)
    L.new(pw.outputs[0], gl.inputs['Factor'])
    L.new(mix.outputs[2], gl.inputs[6])
    L.new(gl.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = sky
    ld = bpy.data.lights.new('sun', 'SUN')
    ld.energy = sun
    ld.angle = math.radians(2.5)
    ld.color = (1, .66, .38)
    lo = bpy.data.objects.new('sun', ld)
    lo.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
    s.collection.objects.link(lo)
    # ground
    me = bpy.data.meshes.new('ground')
    r = 90
    me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)])
    go = bpy.data.objects.new('ground', me)
    m = bpy.data.materials.new('ground')
    m.use_nodes = True
    N, L = nodes(m.node_tree)
    b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = (.018, .018, .02, 1)
    ns = N.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = 1.3
    ns.inputs['Detail'].default_value = 4
    mp = N.new('ShaderNodeMapRange')
    mp.inputs[1].default_value = .35
    mp.inputs[2].default_value = .7
    mp.inputs[3].default_value = .12
    mp.inputs[4].default_value = .34
    tc = N.new('ShaderNodeTexCoord')
    L.new(tc.outputs['Object'], ns.inputs['Vector'])
    L.new(ns.outputs[0], mp.inputs[0])
    L.new(mp.outputs[0], b.inputs['Roughness'])
    me.materials.append(m)
    s.collection.objects.link(go)
    cd = bpy.data.cameras.new('cam')
    co = bpy.data.objects.new('cam', cd)
    s.collection.objects.link(co)
    s.camera = co
    return s


def shot(path, eye, look, lens=60, spp=None, res=None, dof=None, clip=0.02):
    s = bpy.context.scene
    c = s.camera
    c.location = eye
    c.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    c.data.lens = lens
    c.data.clip_start = clip
    if spp:
        s.cycles.samples = spp
    if res:
        s.render.resolution_x, s.render.resolution_y = res
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


VIEWS = {
    'side': ((-13.5, 0.0, 1.25), (0, 0, .70), 88),
    'front': ((0, 11, 1.0), (0, 0, .75), 100),
    'rearv': ((0, -11, 1.0), (0, 0, .75), 100),
    'f34': ((-4.6, 6.1, 1.35), (-.05, .15, .66), 50),
    'r34': ((-4.4, -6.1, 1.6), (0, -.15, .68), 50),
    'top': ((-.01, .0, 14), (0, 0, 0), 88),
}
