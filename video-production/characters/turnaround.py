import sys, math
sys.path.insert(0, "/home/user/First-/.claude/skills/cinematic-video-director/scripts")
import blender_kit as K
mask = sys.argv[-2]; prof = sys.argv[-1]
K.reset(); K.world_night((0.01, 0.012, 0.03))
import bpy
bpy.ops.mesh.primitive_plane_add(size=30); K.assign(bpy.context.object, K.wet_asphalt_material())
K.figure("f", loc=(0, 0, 0), pose="ready", mask=mask)
K.area((-2.0, -2.5, 2.4), (0, 0, 1.6), power=120, size=2.5, color=(1.0, 0.92, 0.85))
K.area((1.5, 2.5, 2.5), (0, 0, 1.6), power=400, size=2, color=(0.45, 0.6, 1.0))
K.point((0.0, -0.6, 2.4), power=12, color=(1, 1, 1))
K.camera((0.25, -1.35, 1.72), (0, 0, 1.62), lens=50)
K.setup_render(prof)
K.render_still(f"/home/user/First-/video-production/characters/renders/cu_{mask}.png", depth=False)
